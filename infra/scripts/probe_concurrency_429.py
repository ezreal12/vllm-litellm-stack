#!/usr/bin/env python3
"""Probe the LiteLLM per-model concurrency cap: send N simultaneous requests and count 429s.

Purpose (R1): prove that the model-level cap in ``infra/litellm/config.yaml``
(``litellm_params.max_parallel_requests``) actually rejects the overflow with
HTTP 429 instead of queueing it.

Usage:
    python probe_concurrency_429.py                    # 20 concurrent, writes the JSON next to this file
    python probe_concurrency_429.py --concurrency 20 --out ../../.opencode/state/p1/r1/429_probe.json

Constraints honoured:
    * Every URL is http://127.0.0.1:<port>/... -- 'localhost' is rejected, like warmup.py.
    * Standard library only.
    * The master key is read from LITELLM_MASTER_KEY or from infra/.env and is never printed.
      Only key NAMES are ever written out.

Exit codes:
    0  the probe ran and at least one 429 was observed
    1  the probe ran but no 429 was observed (the cap is not being enforced)
    2  bad arguments / bad base URL
"""

from __future__ import annotations

import argparse
import json
import os
import statistics
import sys
import threading
import time
import urllib.error
import urllib.request

INFRA_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_BASE_URL = "http://127.0.0.1:14000/v1"
DEFAULT_MODEL = "local-7b"
# Long enough that three requests keep all three slots busy while the rest arrive,
# short enough that the whole probe finishes in seconds on a 7B AWQ model.
PROMPT = "List the integers from 1 to 40, comma separated, then stop."


def env_value(key, default=None):
    """Environment first, then infra/.env. The value is never logged."""
    value = os.environ.get(key)
    if value:
        return value
    try:
        with open(os.path.join(INFRA_DIR, ".env"), "r", encoding="utf-8") as fh:
            for line in fh:
                if line.startswith(key + "="):
                    return line.split("=", 1)[1].strip()
    except OSError:
        pass
    return default


def normalize_base_url(value):
    url = (value or "").strip().rstrip("/")
    if not url:
        raise ValueError("--base-url is empty")
    if "localhost" in url.lower():
        raise ValueError("--base-url must not use 'localhost'; use http://127.0.0.1:<port>/v1")
    if not (url.lower().startswith("http://") or url.lower().startswith("https://")):
        raise ValueError("--base-url must start with http:// or https://")
    return url


def build_payload(model):
    return {
        "model": model,
        "messages": [{"role": "user", "content": PROMPT}],
        "max_tokens": 64,
        "temperature": 0,
        "stream": False,
    }


def wait_for_ready(base, timeout):
    """Block until the gateway answers /health/liveliness with 200.

    A restart takes ~40-60 s here; probing earlier records transport errors that
    have nothing to do with the concurrency cap (observed twice on 2026-11-30).
    """
    url = base[: -len("/v1")] + "/health/liveliness" if base.endswith("/v1") else base + "/health/liveliness"
    deadline = time.monotonic() + timeout
    last = None
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=3) as response:
                if response.status == 200:
                    return True, url, int(timeout - (deadline - time.monotonic()))
        except Exception as exc:  # noqa: BLE001 - retried until the deadline
            last = "%s: %s" % (type(exc).__name__, exc)
        time.sleep(2)
    return False, url, last


def classify(status, body):
    """Name the 429 cause so the result is attributable, not just a status code."""
    text = (body or b"").decode("utf-8", "replace")
    lowered = text.lower()
    if status == 429:
        if "max_parallel_requests" in lowered:
            return "429_max_parallel_requests"
        if "no deployments available" in lowered:
            return "429_no_deployments_available"
        if "rate limit" in lowered or "ratelimit" in lowered:
            return "429_other_rate_limit"
        return "429_unclassified"
    if status == 200:
        return "200_ok"
    return "%s_other" % status


def send(url, payload, api_key, timeout):
    body = json.dumps(payload).encode("utf-8")
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = "Bearer " + api_key
    request = urllib.request.Request(url, data=body, headers=headers, method="POST")
    started = time.monotonic()
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            raw = response.read()
            status = response.status
    except urllib.error.HTTPError as exc:
        try:
            raw = exc.read()
        except OSError:
            raw = b""
        status = exc.code
    except Exception as exc:  # noqa: BLE001 - the failure is the measurement
        return {
            "status": None,
            "elapsed_ms": int((time.monotonic() - started) * 1000),
            "class": "transport_error",
            "detail": "%s: %s" % (type(exc).__name__, exc),
        }
    elapsed_ms = int((time.monotonic() - started) * 1000)
    detail = (raw or b"")[:400].decode("utf-8", "replace")
    detail = " ".join(detail.split())
    return {
        "status": status,
        "elapsed_ms": elapsed_ms,
        "class": classify(status, raw),
        "detail": detail,
    }


def _group_latencies(results):
    grouped = {}
    for item in results:
        value = item.get("elapsed_ms")
        if not isinstance(value, int):
            continue
        grouped.setdefault(str(item["status"]), []).append(value)
    return grouped


def percentile(values, pct):
    if not values:
        return None
    ordered = sorted(values)
    index = min(len(ordered) - 1, max(0, int(round((pct / 100.0) * (len(ordered) - 1)))))
    return ordered[index]


def main(argv=None):
    parser = argparse.ArgumentParser(description="Count 429s from the LiteLLM per-model concurrency cap.")
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL)
    parser.add_argument("--model", default=os.environ.get("MODEL_NAME") or DEFAULT_MODEL)
    parser.add_argument("--concurrency", type=int, default=20)
    parser.add_argument("--timeout", type=int, default=300)
    parser.add_argument("--out", default=None, help="path of the JSON result file")
    parser.add_argument("--cap", type=int, default=3, help="the max_parallel_requests value currently loaded in litellm (label only)")
    parser.add_argument("--ready-timeout", type=int, default=180, help="seconds to wait for /health/liveliness before probing")
    parser.add_argument("--no-wait", action="store_true", help="skip the readiness wait (only when the gateway is known warm)")
    args = parser.parse_args(argv)

    try:
        base = normalize_base_url(args.base_url)
    except ValueError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 2
    if args.concurrency < 2:
        print("error: --concurrency must be at least 2", file=sys.stderr)
        return 2

    if not args.no_wait:
        ready, ready_url, waited = wait_for_ready(base, args.ready_timeout)
        if not ready:
            print("error: gateway not ready after %ss at %s (%s)" % (args.ready_timeout, ready_url, waited), file=sys.stderr)
            return 2
        print("ready: %s (waited %ss)" % (ready_url, waited))

    api_key = env_value("LITELLM_MASTER_KEY")
    if not api_key:
        print("error: LITELLM_MASTER_KEY is not set (env or infra/.env)", file=sys.stderr)
        return 2
    url = base + "/chat/completions"
    payload = build_payload(args.model)

    results = [None] * args.concurrency
    barrier = threading.Barrier(args.concurrency)

    def worker(index):
        barrier.wait()
        results[index] = send(url, payload, api_key, args.timeout)

    threads = [threading.Thread(target=worker, args=(i,), daemon=True) for i in range(args.concurrency)]
    started_at = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    wall_start = time.monotonic()
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(args.timeout + 60)
    wall_ms = int((time.monotonic() - wall_start) * 1000)
    finished_at = time.strftime("%Y-%m-%dT%H:%M:%S%z")

    for index, item in enumerate(results):
        if item is None:
            results[index] = {
                "status": None,
                "elapsed_ms": None,
                "class": "thread_did_not_finish",
                "detail": "worker still running after the join deadline",
            }

    status_counts = {}
    class_counts = {}
    for item in results:
        key = str(item["status"])
        status_counts[key] = status_counts.get(key, 0) + 1
        class_counts[item["class"]] = class_counts.get(item["class"], 0) + 1

    latencies = [item["elapsed_ms"] for item in results if isinstance(item.get("elapsed_ms"), int)]
    http_429 = sum(1 for item in results if item["status"] == 429)

    report = {
        "probe": "litellm per-model concurrency cap",
        "condition": "litellm_params.max_parallel_requests=%d on model_name %s (values as loaded by the container)" % (args.cap, args.model),
        "url": url,
        "model": args.model,
        "concurrency": args.concurrency,
        "started_at": started_at,
        "finished_at": finished_at,
        "wall_ms": wall_ms,
        "status_counts": status_counts,
        "class_counts": class_counts,
        "http_429_count": http_429,
        "http_200_count": sum(1 for item in results if item["status"] == 200),
        "latency_ms": {
            "min": min(latencies) if latencies else None,
            "p50": percentile(latencies, 50),
            "p95": percentile(latencies, 95),
            "max": max(latencies) if latencies else None,
            "mean": int(statistics.fmean(latencies)) if latencies else None,
        },
        "latency_ms_by_status": {
            str(status): {
                "count": len(values),
                "min": min(values) if values else None,
                "p50": percentile(values, 50),
                "p95": percentile(values, 95),
                "max": max(values) if values else None,
            }
            for status, values in _group_latencies(results).items()
        },
        "secrets": "read from env/.env by key name only; no key value is recorded here",
        "requests": [
            {
                "index": index,
                "status": item["status"],
                "class": item["class"],
                "elapsed_ms": item["elapsed_ms"],
                "detail": item["detail"],
            }
            for index, item in enumerate(results)
        ],
    }

    out_path = args.out or os.path.join(os.path.dirname(os.path.abspath(__file__)), "429_probe.json")
    out_path = os.path.abspath(out_path)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=2)
        fh.write("\n")

    print("concurrency=%d statuses=%s" % (args.concurrency, json.dumps(status_counts, sort_keys=True)))
    print("http_429=%d http_200=%d wall_ms=%d" % (http_429, report["http_200_count"], wall_ms))
    print("wrote %s" % out_path)
    return 0 if http_429 >= 1 else 1


if __name__ == "__main__":
    sys.exit(main())
