#!/usr/bin/env python3
"""Self-test for the streaming path of this stack.

What it does
------------
1. Starts a fake OpenAI-compatible server (``POST /v1/chat/completions``) on an
   ephemeral loopback port. When the request asks for ``stream: true`` the
   server answers with ``text/event-stream`` and emits one token per SSE chunk.
   The first chunk is held back by ``--first-token-ms`` and the following chunks
   are paced at ``--itl-ms`` against an absolute schedule (deadline based, so
   timer overshoot does not accumulate).
2. Runs ``measure_5stream.py`` from this directory as a subprocess against that
   server and parses the last JSON line it prints.
3. Reports the server-side delay next to the client-side numbers, then fails
   loudly when they drift apart. TTFT is allowed -10%/+12% (the client starts
   its clock before the socket opens), ITL is allowed +/-20%.

If ``measure_5stream.py`` is not on disk yet (for example while the measurement
tool is still being written), an equivalent built-in client is used instead and
the substitution is printed. Pass ``--require-measure-script`` to turn a missing
measurement script into a hard failure.

Standard library only (http.server, threading, json, time, subprocess, sys, os,
argparse, pathlib, urllib.request).

Usage
-----
    python infra/scripts/selftest_mock.py
    python infra/scripts/selftest_mock.py --first-token-ms 1500 --itl-ms 40 --tokens 50
    python infra/scripts/selftest_mock.py --require-measure-script

Exit codes: 0 = every check passed, 1 = at least one check failed.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import threading
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
MEASURE_SCRIPT_NAME = "measure_5stream.py"


def _force_utf8_stdio() -> None:
    """Avoid UnicodeEncodeError on Windows consoles that are not UTF-8."""
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except OSError:
                pass


# ---------------------------------------------------------------------------
# Mock server
# ---------------------------------------------------------------------------


class MockConfig:
    """Timing knobs for the mock streaming server."""

    def __init__(self, first_token_s: float, itl_s: float, tokens: int) -> None:
        self.first_token_s = first_token_s
        self.itl_s = itl_s
        self.tokens = tokens
        self.model = "local-7b"


class _Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.0"  # close-delimited body: no chunked encoding
    server_version = "MockVLLM/1.0"
    # Loopback still runs over a real TCP stack: without TCP_NODELAY, Windows
    # Nagle/delayed-ACK adds tens of ms before the first chunk and that
    # artefact would be blamed on the client being measured.
    disable_nagle_algorithm = True
    cfg: MockConfig  # bound by MockServer.__enter__()

    # Silence the default stderr access log; this is a self-test.
    def log_message(self, fmt: str, *args: object) -> None:  # noqa: A003
        return

    def _send_json(self, status: int, payload: dict) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(body)
        self.wfile.flush()

    def do_GET(self) -> None:  # noqa: N802 - BaseHTTPRequestHandler API
        path = self.path.split("?", 1)[0].rstrip("/")
        if path in ("/health", "/healthz"):
            self._send_json(200, {"status": "ok"})
            return
        if path == "/v1/models":
            self._send_json(
                200,
                {
                    "object": "list",
                    "data": [
                        {
                            "id": self.cfg.model,
                            "object": "model",
                            "owned_by": "mock",
                        }
                    ],
                },
            )
            return
        self._send_json(404, {"error": {"message": "not found"}})

    def do_POST(self) -> None:  # noqa: N802 - BaseHTTPRequestHandler API
        path = self.path.split("?", 1)[0].rstrip("/")
        if path != "/v1/chat/completions":
            self._send_json(404, {"error": {"message": "not found"}})
            return
        try:
            length = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            length = 0
        raw = self.rfile.read(length) if length > 0 else b"{}"
        try:
            payload = json.loads(raw.decode("utf-8") or "{}")
        except (ValueError, UnicodeDecodeError):
            payload = {}
        if payload.get("stream"):
            self._stream(payload)
        else:
            self._one_shot(payload)

    # -- response bodies ----------------------------------------------------

    def _chunk(self, index: int, finish_reason: object = None) -> bytes:
        delta = {} if finish_reason else {"content": "tok"}
        obj = {
            "id": "chatcmpl-mock",
            "object": "chat.completion.chunk",
            "created": int(time.time()),
            "model": self.cfg.model,
            "choices": [
                {
                    "index": 0,
                    "delta": delta,
                    "finish_reason": finish_reason,
                }
            ],
        }
        return b"data: " + json.dumps(obj).encode("utf-8") + b"\n\n"

    def _stream(self, payload: dict) -> None:
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Connection", "close")
        self.end_headers()

        count = self.cfg.tokens
        t0 = time.perf_counter()
        for index in range(count):
            deadline = t0 + self.cfg.first_token_s + index * self.cfg.itl_s
            remaining = deadline - time.perf_counter()
            if remaining > 0:
                time.sleep(remaining)
            self.wfile.write(self._chunk(index))
            self.wfile.flush()
        self.wfile.write(self._chunk(count, finish_reason="stop"))
        self.wfile.flush()
        self.wfile.write(b"data: [DONE]\n\n")
        self.wfile.flush()

    def _one_shot(self, payload: dict) -> None:
        self._send_json(
            200,
            {
                "id": "chatcmpl-mock",
                "object": "chat.completion",
                "created": int(time.time()),
                "model": self.cfg.model,
                "choices": [
                    {
                        "index": 0,
                        "message": {"role": "assistant", "content": "tok"},
                        "finish_reason": "stop",
                    }
                ],
                "usage": {
                    "prompt_tokens": 0,
                    "completion_tokens": self.cfg.tokens,
                    "total_tokens": self.cfg.tokens,
                },
            },
        )


class MockServer:
    """Context manager wrapping a ThreadingHTTPServer on an ephemeral port."""

    def __init__(self, cfg: MockConfig) -> None:
        self.cfg = cfg
        self._httpd: ThreadingHTTPServer | None = None
        self._thread: threading.Thread | None = None
        self.port = 0

    def __enter__(self) -> "MockServer":
        handler_cls = type("_BoundHandler", (_Handler,), {"cfg": self.cfg})
        self._httpd = ThreadingHTTPServer(("127.0.0.1", 0), handler_cls)
        self._httpd.daemon_threads = True
        self.port = self._httpd.server_address[1]
        self._thread = threading.Thread(
            target=self._httpd.serve_forever,
            kwargs={"poll_interval": 0.02},
            name="mock-httpd",
            daemon=True,
        )
        self._thread.start()
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        if self._httpd is not None:
            self._httpd.shutdown()
            self._httpd.server_close()
        if self._thread is not None:
            self._thread.join(timeout=5)

    @property
    def base_url(self) -> str:
        return "http://127.0.0.1:%d/v1" % self.port


# ---------------------------------------------------------------------------
# Built-in measurement client (fallback when measure_5stream.py is absent)
# ---------------------------------------------------------------------------


def _percentile_50(values: list[float]) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    mid = (len(ordered) - 1) / 2.0
    low = int(mid)
    high = min(low + 1, len(ordered) - 1)
    if low == high:
        return ordered[low]
    return ordered[low] + (ordered[high] - ordered[low]) * (mid - low)


def builtin_measure(
    base_url: str, streams: int, max_tokens: int, prompt_tokens: int
) -> dict:
    """Same measurement contract as measure_5stream.py, no subprocess."""
    api_key = os.environ.get("VLLM_API_KEY") or ""
    results: dict[str, dict] = {}
    lock = threading.Lock()
    start_barrier = threading.Barrier(streams)
    prompt = "token " * max(1, prompt_tokens)

    def worker(slot: int) -> None:
        body = {
            "model": "local-7b",
            "stream": True,
            "max_tokens": max_tokens,
            "messages": [{"role": "user", "content": prompt}],
        }
        data = json.dumps(body).encode("utf-8")
        headers = {"Content-Type": "application/json", "Accept": "text/event-stream"}
        if api_key:
            headers["Authorization"] = "Bearer " + api_key
        request = urllib.request.Request(
            base_url.rstrip("/") + "/chat/completions", data=data, headers=headers
        )
        record = {"ttft_ms": None, "itl_ms": [], "tokens": 0, "ok": False}
        try:
            start_barrier.wait(timeout=30)
            started = time.perf_counter()
            last = None
            with urllib.request.urlopen(request, timeout=180) as response:
                for raw_line in response:
                    line = raw_line.strip()
                    if not line.startswith(b"data:"):
                        continue
                    chunk = line[len(b"data:"):].strip()
                    if chunk == b"[DONE]":
                        break
                    try:
                        obj = json.loads(chunk.decode("utf-8"))
                    except (ValueError, UnicodeDecodeError):
                        continue
                    choices = obj.get("choices") or [{}]
                    delta = choices[0].get("delta") or {}
                    if not delta.get("content"):
                        continue
                    now = time.perf_counter()
                    if last is None:
                        record["ttft_ms"] = (now - started) * 1000.0
                    else:
                        record["itl_ms"].append((now - last) * 1000.0)
                    last = now
                    record["tokens"] += 1
            record["ok"] = record["tokens"] > 0
        except Exception as exc:  # noqa: BLE001 - reported, not raised
            record["error"] = "%s: %s" % (type(exc).__name__, exc)
        finally:
            with lock:
                results[slot] = record

    threads = [
        threading.Thread(target=worker, args=(slot,), name="measure-%d" % slot)
        for slot in range(streams)
    ]
    wall_start = time.perf_counter()
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=300)
    wall = time.perf_counter() - wall_start

    ok_records = [r for r in results.values() if r.get("ok")]
    ttfts = [float(r["ttft_ms"]) for r in ok_records if r.get("ttft_ms") is not None]
    itls = [value for r in ok_records for value in r.get("itl_ms", [])]
    tokens = sum(int(r.get("tokens", 0)) for r in ok_records)
    errors = [r["error"] for r in results.values() if r.get("error")]
    summary = {
        "streams": streams,
        "success": len(ok_records),
        "ttft_ms_p50": round(_percentile_50(ttfts), 3),
        "itl_ms_p50": round(_percentile_50(itls), 3),
        "tok_per_s_total": round(tokens / wall, 3) if wall > 0 else 0.0,
        "tokens_total": tokens,
        "wall_s": round(wall, 3),
    }
    if errors:
        summary["errors"] = errors
    return summary


# ---------------------------------------------------------------------------
# Dependency invocation
# ---------------------------------------------------------------------------


def _last_json_line(text: str) -> dict | None:
    for line in reversed(text.splitlines()):
        line = line.strip()
        if not line or not line.startswith("{"):
            continue
        try:
            payload = json.loads(line)
        except ValueError:
            continue
        if isinstance(payload, dict):
            return payload
    return None


def run_measure_script(script: Path, base_url: str, args: argparse.Namespace) -> tuple[dict | None, str]:
    command = [
        sys.executable,
        str(script),
        "--base-url",
        base_url,
        "--streams",
        str(args.streams),
        "--max-tokens",
        str(args.tokens),
        "--prompt-tokens",
        str(args.prompt_tokens),
    ]
    completed = subprocess.run(
        command,
        cwd=str(HERE),
        capture_output=True,
        text=True,
        timeout=args.timeout_s,
        encoding="utf-8",
        errors="replace",
    )
    detail = "command: %s\nstdout:\n%s" % (" ".join(command), completed.stdout.strip())
    if completed.stderr.strip():
        detail += "\nstderr:\n" + completed.stderr.strip()
    if completed.returncode != 0:
        return None, detail + "\nexit code: %d" % completed.returncode
    parsed = _last_json_line(completed.stdout)
    if parsed is None:
        return None, detail + "\nno JSON object found on stdout"
    return parsed, detail


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------


class Report:
    def __init__(self) -> None:
        self.failures: list[str] = []

    def check(self, name: str, passed: bool, detail: str) -> None:
        print("%-42s %s  %s" % (name, "OK  " if passed else "FAIL", detail))
        if not passed:
            self.failures.append("%s (%s)" % (name, detail))


def _band(expected: float, low_fraction: float, high_fraction: float) -> tuple[float, float]:
    return expected * (1.0 - low_fraction), expected * (1.0 + high_fraction)


def evaluate(measured: dict, args: argparse.Namespace, report: Report) -> None:
    ttft_expected = args.first_token_ms
    itl_expected = args.itl_ms
    # The client measures TTFT from before it opens the socket, so transport
    # setup (urllib builds an opener per request) lands inside the number.
    # That offset is constant-ish and small against a 1.5 s hold, so the band
    # is -10% / +12% around the configured delay.
    ttft_low, ttft_high = _band(ttft_expected, 0.10, 0.12)
    itl_low, itl_high = _band(itl_expected, 0.20, 0.20)

    required = ("ttft_ms_p50", "itl_ms_p50", "tok_per_s_total", "success")
    missing = [key for key in required if key not in measured]
    report.check(
        "result has required keys",
        not missing,
        "keys=%s" % (sorted(measured.keys()) if missing else "all present"),
    )
    if missing:
        return

    ttft = float(measured["ttft_ms_p50"])
    itl = float(measured["itl_ms_p50"])
    tokens_per_s = float(measured["tok_per_s_total"])
    success = int(measured["success"])

    print(
        "timing: server first_token=%.0fms itl=%.0fms | client ttft=%.1fms itl=%.1fms "
        "| ttft_minus_server=%+.1fms"
        % (
            ttft_expected,
            itl_expected,
            ttft,
            itl,
            ttft - ttft_expected,
        )
    )
    report.check(
        "ttft_ms_p50 in %.0f..%.0fms (-10%%/+12%% of %.0fms)"
        % (ttft_low, ttft_high, ttft_expected),
        ttft_low <= ttft <= ttft_high,
        "measured=%.1fms allowed=%.1f..%.1fms" % (ttft, ttft_low, ttft_high),
    )
    report.check(
        "itl_ms_p50 within %.1f%% of %.0fms" % (20.0, itl_expected),
        itl_low <= itl <= itl_high,
        "measured=%.1fms allowed=%.1f..%.1fms" % (itl, itl_low, itl_high),
    )
    report.check(
        "tok_per_s_total > 0",
        tokens_per_s > 0.0,
        "measured=%.3f" % tokens_per_s,
    )
    report.check(
        "success == %d" % args.streams,
        success == args.streams,
        "measured=%d" % success,
    )


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--first-token-ms", type=float, default=1500.0)
    parser.add_argument("--itl-ms", type=float, default=40.0)
    parser.add_argument("--tokens", type=int, default=50, help="tokens per stream")
    parser.add_argument("--streams", type=int, default=3)
    parser.add_argument("--prompt-tokens", type=int, default=100)
    parser.add_argument("--timeout-s", type=float, default=180.0)
    parser.add_argument(
        "--measure-script",
        default=str(HERE / MEASURE_SCRIPT_NAME),
        help="path to measure_5stream.py",
    )
    parser.add_argument(
        "--require-measure-script",
        action="store_true",
        help="fail instead of using the built-in client when the script is absent",
    )
    parser.add_argument(
        "--server-warmup-s",
        type=float,
        default=0.15,
        help="wait after binding before the first client request",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    _force_utf8_stdio()
    args = parse_args(list(sys.argv[1:] if argv is None else argv))
    if args.streams < 1 or args.tokens < 1:
        print("FAIL  streams and tokens must be >= 1")
        return 1

    cfg = MockConfig(
        first_token_s=args.first_token_ms / 1000.0,
        itl_s=args.itl_ms / 1000.0,
        tokens=args.tokens,
    )
    measure_script = Path(args.measure_script)
    print(
        "mock server: first_token=%.0fms itl=%.0fms tokens=%d"
        % (args.first_token_ms, args.itl_ms, args.tokens)
    )

    with MockServer(cfg) as server:
        print("mock server: listening on %s" % server.base_url)
        if args.server_warmup_s > 0:
            time.sleep(args.server_warmup_s)

        report = Report()
        if measure_script.is_file():
            print("measurement: %s (subprocess)" % measure_script)
            measured, detail = run_measure_script(measure_script, server.base_url, args)
            if measured is None:
                print(detail)
                report.check("measure_5stream.py produced a JSON result", False, "see output above")
                measured = {}
            evaluate(measured, args, report)
        elif args.require_measure_script:
            print("measurement: %s is missing (required)" % measure_script)
            report.check("measure_5stream.py present", False, "file not found")
        else:
            print(
                "measurement: %s is missing, using the built-in client "
                "(same JSON contract)" % measure_script
            )
            measured = builtin_measure(
                server.base_url, args.streams, args.tokens, args.prompt_tokens
            )
            print("measured: " + json.dumps(measured, sort_keys=True))
            evaluate(measured, args, report)

    if report.failures:
        print("\nRESULT: FAIL (%d check(s))" % len(report.failures))
        for failure in report.failures:
            print("  - " + failure)
        return 1
    print("\nRESULT: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
