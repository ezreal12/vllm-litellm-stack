#!/usr/bin/env python3
"""Keep the local vLLM stack warm.

The first request after roughly a minute of idle takes about 21 seconds on this
host, while a request after 5-35 seconds of idle takes 0.1-0.3 seconds. The
delay happens with the GPU at 6-9% utilization and 17 W, so it is idle resume,
not compute.

Usage:
    python warmup.py --once             one request, then exit
    python warmup.py                    request every --interval seconds
    python warmup.py --interval 30
    python warmup.py --base-url http://127.0.0.1:14000/v1 --once
    python warmup.py --nonce <tag> --once

The base URL defaults to http://127.0.0.1:14000/v1 (LiteLLM gateway).
'localhost' is rejected so a request cannot silently resolve to ::1.

Exit codes:
    0  the last request succeeded
    1  a request failed
    2  --base-url is invalid
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request

INFRA_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_MODEL = "local-7b"
FILLER = "word " * 512
DEFAULT_BASE_URL = "http://127.0.0.1:14000/v1"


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
    """Validate and normalize an OpenAI-compatible base URL.

    'localhost' is rejected on purpose: it can resolve to ::1, while every
    measurement in this stack is pinned to IPv4 127.0.0.1.
    """
    url = (value or "").strip().rstrip("/")
    if not url:
        raise ValueError("--base-url is empty")
    lowered = url.lower()
    if "localhost" in lowered:
        raise ValueError("--base-url must not use 'localhost'; use http://127.0.0.1:<port>/v1")
    if not (lowered.startswith("http://") or lowered.startswith("https://")):
        raise ValueError("--base-url must start with http:// or https://")
    return url


def chat_url(base):
    return base + "/chat/completions"


def send_once(model, api_key, timeout, url, nonce=None):
    content = FILLER if not nonce else "nonce=%s\n%s" % (nonce, FILLER)
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": content}],
        "max_tokens": 8,
        "temperature": 0,
        "stream": False,
    }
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
        return False, exc.code, "HTTPError %s" % exc.code
    except Exception as exc:
        return False, 0, "%s: %s" % (type(exc).__name__, exc)
    elapsed_ms = int((time.monotonic() - started) * 1000)
    if status != 200:
        return False, elapsed_ms, "status=%s" % status
    try:
        json.loads(raw)
    except ValueError:
        return False, elapsed_ms, "response is not JSON"
    return True, elapsed_ms, "ok"


def main(argv=None):
    parser = argparse.ArgumentParser(description="Send periodic requests so vLLM stays warm.")
    parser.add_argument("--model", default=os.environ.get("MODEL_NAME") or DEFAULT_MODEL)
    parser.add_argument("--api-key", default=env_value("LITELLM_MASTER_KEY"))
    parser.add_argument("--interval", type=int, default=45, help="seconds between warmup requests")
    parser.add_argument("--timeout", type=int, default=300)
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL, help="OpenAI-compatible base URL; 'localhost' is rejected")
    parser.add_argument("--nonce", default=None, help="tag prepended to the prompt so each round is a fresh request")
    parser.add_argument("--once", action="store_true", help="send one request and exit")
    args = parser.parse_args(argv)
    try:
        base = normalize_base_url(args.base_url)
    except ValueError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 2
    url = chat_url(base)

    if not args.api_key:
        print("warn: LITELLM_MASTER_KEY is not set; the request will be rejected by the gateway", file=sys.stderr)

    if args.once:
        ok, elapsed_ms, detail = send_once(args.model, args.api_key, args.timeout, url, args.nonce)
        print("warmup once: %s in %d ms (%s) url=%s%s" % (
            "ok" if ok else "FAIL",
            elapsed_ms,
            detail,
            url,
            "" if not args.nonce else " nonce=%s" % args.nonce,
        ))
        return 0 if ok else 1

    failures = 0
    try:
        while True:
            ok, elapsed_ms, detail = send_once(args.model, args.api_key, args.timeout, url, args.nonce)
            stamp = time.strftime("%H:%M:%S")
            print("[%s] %s in %d ms (%s)" % (stamp, "ok" if ok else "FAIL", elapsed_ms, detail), flush=True)
            if not ok:
                failures += 1
                if failures >= 3:
                    print("three consecutive failures; stopping", file=sys.stderr)
                    return 1
            else:
                failures = 0
            time.sleep(max(1, args.interval))
    except KeyboardInterrupt:
        print("stopped")
        return 0


if __name__ == "__main__":
    sys.exit(main())
