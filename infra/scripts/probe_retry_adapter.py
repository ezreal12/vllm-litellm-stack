#!/usr/bin/env python3
"""Measure three client-side policies against the LiteLLM per-model concurrency cap.

Policies (all use 8 concurrent callers, 3 rounds):
    fixed        retry 429 up to 3 times, fixed 200 ms backoff            (A)
    exponential  retry 429 up to 3 times, 200/400/800 ms backoff          (B)
    semaphore    client-side semaphore of ``--cap`` slots, no 429 retry   (C)

The gateway rejects overflow with 429 instead of queueing it, so what the caller
does with that 429 decides whether the run finishes. This probe exists to compare
those choices on the same traffic.

Usage:
    python probe_retry_adapter.py --policy fixed       --cap 3 --out a.json
    python probe_retry_adapter.py --policy exponential --cap 3 --out b.json
    python probe_retry_adapter.py --policy semaphore   --cap 3 --out c.json

Standard library only, http://127.0.0.1:<port> only ('localhost' rejected), the
key is read by name and never printed.

Exit codes:
    0  every request finished with 200
    1  at least one request still failed
    2  bad arguments / gateway never became ready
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
PROMPT = "List the integers from 1 to 40, comma separated, then stop."

MAX_RETRIES = 3
BACKOFF_MS = 200
CONCURRENCY = 8


def env_value(key, default=None):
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
    if "localhost" in url.lower():
        raise ValueError("--base-url must not use 'localhost'; use http://127.0.0.1:<port>/v1")
    if not (url.lower().startswith("http://") or url.lower().startswith("https://")):
        raise ValueError("--base-url must start with http:// or https://")
    return url


def wait_for_ready(base, timeout):
    url = (base[: -len("/v1")] if base.endswith("/v1") else base) + "/health/liveliness"
    deadline = time.monotonic() + timeout
    last = None
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=3) as response:
                if response.status == 200:
                    return True, url
        except Exception as exc:  # noqa: BLE001
            last = "%s: %s" % (type(exc).__name__, exc)
        time.sleep(2)
    return False, "%s (%s)" % (url, last)


def one_attempt(url, payload, api_key, timeout):
    body = json.dumps(payload).encode("utf-8")
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = "Bearer " + api_key
    request = urllib.request.Request(url, data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.status, response.read()
    except urllib.error.HTTPError as exc:
        try:
            raw = exc.read()
        except OSError:
            raw = b""
        return exc.code, raw
    except Exception as exc:  # noqa: BLE001
        return None, ("%s: %s" % (type(exc).__name__, exc)).encode("utf-8")


def with_retries(url, payload, api_key, timeout, max_retries, backoff_ms, backoff_mode):
    started = time.monotonic()
    attempts = 0
    statuses = []
    while True:
        attempts += 1
        status, raw = one_attempt(url, payload, api_key, timeout)
        statuses.append(status)
        if status == 200:
            return {
                "ok": True,
                "attempts": attempts,
                "retries": attempts - 1,
                "statuses": statuses,
                "elapsed_ms": int((time.monotonic() - started) * 1000),
                "wait_ms": 0,
            }
        if status != 429:
            detail = " ".join((raw or b"")[:200].decode("utf-8", "replace").split())
            return {
                "ok": False,
                "attempts": attempts,
                "retries": attempts - 1,
                "statuses": statuses,
                "elapsed_ms": int((time.monotonic() - started) * 1000),
                "wait_ms": 0,
                "error": "non_429_failure status=%s %s" % (status, detail),
            }
        if attempts > max_retries:
            return {
                "ok": False,
                "attempts": attempts,
                "retries": attempts - 1,
                "statuses": statuses,
                "elapsed_ms": int((time.monotonic() - started) * 1000),
                "wait_ms": 0,
                "error": "retry_budget_exhausted after %d attempts, all 429" % attempts,
            }
        delay_ms = backoff_ms * (2 ** (attempts - 1)) if backoff_mode == "exponential" else backoff_ms
        time.sleep(delay_ms / 1000.0)


def with_semaphore(url, payload, api_key, timeout, semaphore):
    """Wait for a client-side slot, then make exactly one attempt."""
    started = time.monotonic()
    semaphore.acquire()
    waited_ms = int((time.monotonic() - started) * 1000)
    try:
        status, raw = one_attempt(url, payload, api_key, timeout)
    finally:
        semaphore.release()
    elapsed_ms = int((time.monotonic() - started) * 1000)
    if status == 200:
        return {
            "ok": True,
            "attempts": 1,
            "retries": 0,
            "statuses": [status],
            "elapsed_ms": elapsed_ms,
            "wait_ms": waited_ms,
        }
    detail = " ".join((raw or b"")[:200].decode("utf-8", "replace").split())
    return {
        "ok": False,
        "attempts": 1,
        "retries": 0,
        "statuses": [status],
        "elapsed_ms": elapsed_ms,
        "wait_ms": waited_ms,
        "error": "status=%s (semaphore held a slot, so a 429 means residual capacity was lost) %s" % (status, detail),
    }


def percentile(values, pct):
    if not values:
        return None
    ordered = sorted(values)
    index = min(len(ordered) - 1, max(0, int(round((pct / 100.0) * (len(ordered) - 1)))))
    return ordered[index]


def run_round(index, url, payload, api_key, args):
    results = [None] * args.concurrency
    barrier = threading.Barrier(args.concurrency)
    semaphore = threading.Semaphore(args.cap) if args.policy == "semaphore" else None

    def worker(slot):
        barrier.wait()
        if args.policy == "semaphore":
            results[slot] = with_semaphore(url, payload, api_key, args.timeout, semaphore)
        else:
            results[slot] = with_retries(
                url, payload, api_key, args.timeout, args.max_retries, args.backoff_ms, args.backoff,
            )

    threads = [threading.Thread(target=worker, args=(i,), daemon=True) for i in range(args.concurrency)]
    started_at = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    wall_start = time.monotonic()
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(args.timeout * (args.max_retries + 1) + 60)
    wall_ms = int((time.monotonic() - wall_start) * 1000)
    for slot, item in enumerate(results):
        if item is None:
            results[slot] = {
                "ok": False, "attempts": None, "retries": None, "statuses": [],
                "elapsed_ms": None, "wait_ms": None, "error": "thread did not finish",
            }
    return {"round": index, "started_at": started_at, "wall_ms": wall_ms, "requests": results}


def main(argv=None):
    parser = argparse.ArgumentParser(description="Compare client policies against the LiteLLM concurrency cap.")
    parser.add_argument("--policy", choices=("fixed", "exponential", "semaphore"), default="fixed")
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL)
    parser.add_argument("--model", default=os.environ.get("MODEL_NAME") or DEFAULT_MODEL)
    parser.add_argument("--concurrency", type=int, default=CONCURRENCY)
    parser.add_argument("--rounds", type=int, default=3)
    parser.add_argument("--max-retries", type=int, default=MAX_RETRIES)
    parser.add_argument("--backoff-ms", type=int, default=BACKOFF_MS)
    parser.add_argument("--backoff", choices=("fixed", "exponential"), default=None)
    parser.add_argument("--timeout", type=int, default=300)
    parser.add_argument("--gap-ms", type=int, default=1000)
    parser.add_argument("--cap", type=int, default=3)
    parser.add_argument("--note", default="")
    parser.add_argument("--ready-timeout", type=int, default=180)
    parser.add_argument("--out", default=None)
    args = parser.parse_args(argv)
    if args.backoff is None:
        args.backoff = "exponential" if args.policy == "exponential" else "fixed"

    try:
        base = normalize_base_url(args.base_url)
    except ValueError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 2
    if args.concurrency < 2 or args.rounds < 1:
        print("error: --concurrency >= 2 and --rounds >= 1 are required", file=sys.stderr)
        return 2

    api_key = env_value("LITELLM_MASTER_KEY")
    if not api_key:
        print("error: LITELLM_MASTER_KEY is not set (env or infra/.env)", file=sys.stderr)
        return 2

    ready, detail = wait_for_ready(base, args.ready_timeout)
    if not ready:
        print("error: gateway not ready: %s" % detail, file=sys.stderr)
        return 2

    url = base + "/chat/completions"
    payload = {
        "model": args.model,
        "messages": [{"role": "user", "content": PROMPT}],
        "max_tokens": 64,
        "temperature": 0,
        "stream": False,
    }

    rounds = []
    for index in range(args.rounds):
        rounds.append(run_round(index, url, payload, api_key, args))
        if index + 1 < args.rounds:
            time.sleep(args.gap_ms / 1000.0)

    all_requests = [item for rnd in rounds for item in rnd["requests"]]
    ok = [item for item in all_requests if item.get("ok")]
    failures = [item for item in all_requests if not item.get("ok")]
    retry_distribution = {}
    for item in all_requests:
        key = "failed" if not item.get("ok") else "retries=%s" % item.get("retries")
        retry_distribution[key] = retry_distribution.get(key, 0) + 1
    ok_latencies = [item["elapsed_ms"] for item in ok if isinstance(item.get("elapsed_ms"), int)]
    waits = [item["wait_ms"] for item in all_requests if isinstance(item.get("wait_ms"), int)]
    total = len(all_requests)

    report = {
        "policy_id": args.policy,
        "policy": {
            "name": args.policy,
            "retry_on_429": args.policy != "semaphore",
            "max_retries": 0 if args.policy == "semaphore" else args.max_retries,
            "max_attempts": 1 if args.policy == "semaphore" else args.max_retries + 1,
            "backoff": (
                "client semaphore of %d slots; caller waits instead of receiving 429" % args.cap
                if args.policy == "semaphore"
                else ("%s %d ms" % (args.backoff, args.backoff_ms))
                if args.policy == "fixed"
                else "%d/%d/%d ms" % (args.backoff_ms, args.backoff_ms * 2, args.backoff_ms * 4)
            ),
        },
        "condition": {
            "cap_label": args.cap,
            "concurrency": args.concurrency,
            "rounds": args.rounds,
            "gap_ms_between_rounds": args.gap_ms,
            "url": url,
            "model": args.model,
            "note": args.note,
        },
        "measured_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "total_requests": total,
        "succeeded": len(ok),
        "failed": len(failures),
        "final_success_rate": round(len(ok) / total, 4) if total else None,
        "retry_count_distribution": dict(sorted(retry_distribution.items())),
        "latency_ms_successful": {
            "min": min(ok_latencies) if ok_latencies else None,
            "p50": percentile(ok_latencies, 50),
            "p95": percentile(ok_latencies, 95),
            "max": max(ok_latencies) if ok_latencies else None,
            "mean": int(statistics.fmean(ok_latencies)) if ok_latencies else None,
        },
        "over_2000ms_count": sum(1 for value in ok_latencies if value > 2000),
        "max_wait_ms": max(waits) if waits else None,
        "max_elapsed_ms": max(ok_latencies) if ok_latencies else None,
        "http_429_observed": sum(
            1 for item in all_requests for status in (item.get("statuses") or []) if status == 429
        ),
        "failures": failures,
        "rounds": rounds,
        "secrets": "read from env/.env by key name only; no key value is recorded here",
    }

    out_path = os.path.abspath(args.out or os.path.join(os.path.dirname(os.path.abspath(__file__)), "retry_gw8.json"))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=2)
        fh.write("\n")

    print("policy=%s requests=%d ok=%d failed=%d success_rate=%s" % (
        args.policy, total, len(ok), len(failures), report["final_success_rate"]))
    print("p50=%sms p95=%sms over2s=%d max_wait=%sms http429=%d" % (
        report["latency_ms_successful"]["p50"],
        report["latency_ms_successful"]["p95"],
        report["over_2000ms_count"],
        report["max_wait_ms"],
        report["http_429_observed"],
    ))
    print("wrote %s" % out_path)
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
