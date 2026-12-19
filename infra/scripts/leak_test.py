#!/usr/bin/env python3
"""Residual in-flight slot test for the LiteLLM per-model concurrency cap.

Procedure (one cycle, repeated N times):
    1. send exactly ``cap`` requests at once        -> all ``cap`` must be 200
    2. stay idle for ``--idle`` seconds (default 60)
    3. send exactly ``cap`` requests at once again  -> all ``cap`` must be 200

If step 3 produces a 429, the deployment's in-flight counter was not returned to
zero after the first batch: a slot leaked. The 429 body carries
"already has max_parallel_requests=N requests in flight", so the residual is read
straight out of the gateway's own accounting.

Usage:
    python leak_test.py --cap 3 --cycles 3 --idle 60 --out ../../.opencode/state/p1/r1/leak_test.json

Standard library only, http://127.0.0.1:<port> only, the key is never printed.

Exit codes:
    0  no cycle leaked (every batch returned cap successes)
    1  at least one batch showed a residual slot
    2  bad arguments / gateway never became ready
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import threading
import time
import urllib.error
import urllib.request

INFRA_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_BASE_URL = "http://127.0.0.1:14000/v1"
DEFAULT_MODEL = "local-7b"
PROMPT = "List the integers from 1 to 40, comma separated, then stop."
IN_FLIGHT_RE = re.compile(r"already has (\d+) requests in flight")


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


def send(url, payload, api_key, timeout):
    body = json.dumps(payload).encode("utf-8")
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = "Bearer " + api_key
    request = urllib.request.Request(url, data=body, headers=headers, method="POST")
    started = time.monotonic()
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            response.read()
            status, text = response.status, ""
    except urllib.error.HTTPError as exc:
        try:
            text = exc.read()[:400].decode("utf-8", "replace")
        except OSError:
            text = ""
        status = exc.code
    except Exception as exc:  # noqa: BLE001
        return {
            "status": None,
            "elapsed_ms": int((time.monotonic() - started) * 1000),
            "detail": "%s: %s" % (type(exc).__name__, exc),
            "reported_in_flight": None,
        }
    text = " ".join(text.split())
    matched = IN_FLIGHT_RE.search(text)
    return {
        "status": status,
        "elapsed_ms": int((time.monotonic() - started) * 1000),
        "detail": text[:300],
        "reported_in_flight": int(matched.group(1)) if matched else None,
    }


def batch(url, payload, api_key, timeout, count):
    results = [None] * count
    barrier = threading.Barrier(count)

    def worker(slot):
        barrier.wait()
        results[slot] = send(url, payload, api_key, timeout)

    threads = [threading.Thread(target=worker, args=(i,), daemon=True) for i in range(count)]
    started = time.monotonic()
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout + 60)
    wall_ms = int((time.monotonic() - started) * 1000)

    for slot, item in enumerate(results):
        if item is None:
            results[slot] = {"status": None, "elapsed_ms": None, "detail": "thread did not finish", "reported_in_flight": None}
    statuses = [item["status"] for item in results]
    reported = [item["reported_in_flight"] for item in results if item.get("reported_in_flight")]
    return {
        "sent": count,
        "statuses": statuses,
        "ok": sum(1 for status in statuses if status == 200),
        "got_429": sum(1 for status in statuses if status == 429),
        "reported_in_flight_max": max(reported) if reported else None,
        "wall_ms": wall_ms,
        "requests": results,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description="Residual in-flight slot test for the LiteLLM cap.")
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL)
    parser.add_argument("--model", default=os.environ.get("MODEL_NAME") or DEFAULT_MODEL)
    parser.add_argument("--cap", type=int, default=3, help="max_parallel_requests currently loaded by the container")
    parser.add_argument("--cycles", type=int, default=3)
    parser.add_argument("--idle", type=float, default=60.0, help="seconds of silence between the two batches of a cycle")
    parser.add_argument("--timeout", type=int, default=300)
    parser.add_argument("--ready-timeout", type=int, default=240)
    parser.add_argument("--note", default="")
    parser.add_argument("--out", default=None)
    args = parser.parse_args(argv)

    try:
        base = normalize_base_url(args.base_url)
    except ValueError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 2
    if args.cap < 1 or args.cycles < 1:
        print("error: --cap >= 1 and --cycles >= 1 are required", file=sys.stderr)
        return 2

    api_key = env_value("LITELLM_MASTER_KEY")
    if not api_key:
        print("error: LITELLM_MASTER_KEY is not set (env or infra/.env)", file=sys.stderr)
        return 2

    ready, detail = wait_for_ready(base, args.ready_timeout)
    if not ready:
        print("error: gateway not ready: %s" % detail, file=sys.stderr)
        return 2
    print("ready: %s" % detail)

    url = base + "/chat/completions"
    payload = {
        "model": args.model,
        "messages": [{"role": "user", "content": PROMPT}],
        "max_tokens": 64,
        "temperature": 0,
        "stream": False,
    }

    cycles = []
    for index in range(args.cycles):
        first = batch(url, payload, api_key, args.timeout, args.cap)
        print("cycle %d first  sent=%d ok=%d 429=%d wall=%dms" % (index + 1, first["sent"], first["ok"], first["got_429"], first["wall_ms"]))
        time.sleep(args.idle)
        second = batch(url, payload, api_key, args.timeout, args.cap)
        print("cycle %d second sent=%d ok=%d 429=%d wall=%dms in_flight_max=%s" % (
            index + 1, second["sent"], second["ok"], second["got_429"], second["wall_ms"], second["reported_in_flight_max"]))
        cycles.append({
            "cycle": index + 1,
            "idle_s": args.idle,
            "first_batch": first,
            "second_batch": second,
            "leak": second["ok"] < args.cap,
        })

    leaked = [item for item in cycles if item["leak"]]
    report = {
        "probe": "residual in-flight slot test (leak test)",
        "procedure": "send exactly cap concurrent -> idle N s -> send exactly cap concurrent; repeat per cycle",
        "cap": args.cap,
        "cycles_requested": args.cycles,
        "idle_s": args.idle,
        "url": url,
        "model": args.model,
        "note": args.note,
        "started_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "leak_detected": bool(leaked),
        "leaking_cycles": [item["cycle"] for item in leaked],
        "summary": {
            "first_batch_ok": [item["first_batch"]["ok"] for item in cycles],
            "second_batch_ok": [item["second_batch"]["ok"] for item in cycles],
            "reported_in_flight_max": [item["second_batch"]["reported_in_flight_max"] for item in cycles],
        },
        "cycles": cycles,
        "secrets": "read from env/.env by key name only; no key value is recorded here",
    }

    out_path = os.path.abspath(args.out or os.path.join(os.path.dirname(os.path.abspath(__file__)), "leak_test.json"))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=2)
        fh.write("\n")

    print("leak_detected=%s leaking_cycles=%s" % (report["leak_detected"], report["leaking_cycles"]))
    print("wrote %s" % out_path)
    return 1 if leaked else 0


if __name__ == "__main__":
    sys.exit(main())
