#!/usr/bin/env python3
"""5-stream load measurement for an OpenAI-compatible chat endpoint.

Standard library only (urllib.request, threading, json, time, argparse,
statistics). Fires N concurrent streaming /chat/completions requests and
reports TTFT, inter-token latency (ITL) and throughput.

Metrics
  TTFT   seconds from request send to the first streamed token, in ms.
  ITL    gap between consecutive streamed chunks that carried a token, ms.
  tok/s  per stream: tokens / (end - start), end-to-end (TTFT included).
         total: sum(tokens) / (latest end - earliest start), i.e. aggregate
         throughput over the whole wall-clock window.

Exit codes
  0  every stream succeeded
  1  at least one stream failed (connection error or non-200 response)
  2  invalid arguments

Secrets are never hardcoded: the bearer token comes from --api-key, from the
LITELLM_MASTER_KEY environment variable, or as a last resort from infra/.env
(LITELLM_MASTER_KEY, then VLLM_API_KEY). The gateway port also defaults to
LITELLM_PORT from infra/.env. Command-line flags always win over both.
"""

import argparse
import json
import os
import re
import sys
import threading
import time
import urllib.error
import urllib.request

_INFRA_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_ENV_PATH = os.path.join(_INFRA_DIR, ".env")
_DOTENV = None


def _load_dotenv():
    """Parse infra/.env once; a missing or unreadable file yields an empty map."""
    global _DOTENV
    if _DOTENV is None:
        values = {}
        try:
            with open(_ENV_PATH, "r", encoding="utf-8-sig") as fh:
                for line in fh:
                    line = line.strip()
                    if not line or line.startswith("#") or "=" not in line:
                        continue
                    key, value = line.split("=", 1)
                    values[key.strip()] = value.strip().strip('"').strip("'")
        except OSError:
            values = {}
        _DOTENV = values
    return _DOTENV


def _env_value(key, default):
    """Default for a setting: infra/.env first, then `default`."""
    value = _load_dotenv().get(key)
    return value if value else default


def _default_api_key():
    """First bearer token available in infra/.env, returned as (value, name)."""
    values = _load_dotenv()
    for key in ("LITELLM_MASTER_KEY", "VLLM_API_KEY"):
        value = values.get(key)
        if value:
            return value, key
    return None, None


DEFAULT_BASE_URL = "http://localhost:%s/v1" % _env_value("LITELLM_PORT", "14000")
DEFAULT_MODEL = "local-7b"
DEFAULT_STREAMS = 5
DEFAULT_PROMPT_TOKENS = 24000
DEFAULT_MAX_TOKENS = 256
DEFAULT_TIMEOUT = 300

# Roughly 18 tokens per sentence; used only to size the synthetic prompt.
FILLER_SENTENCE = (
    "The measurement harness records the arrival time of every token and "
    "summarizes the distribution for later analysis. "
)
CHARS_PER_TOKEN = 4


def build_prompt(prompt_tokens):
    """Build a synthetic prompt of roughly `prompt_tokens` tokens."""
    target_chars = max(1, int(prompt_tokens) * CHARS_PER_TOKEN)
    repeats = max(1, (target_chars // len(FILLER_SENTENCE)) + 1)
    body = FILLER_SENTENCE * repeats
    return (
        "Read the following text and continue it with one more paragraph "
        "in the same style.\n\n"
        + body
        + "\n\nContinuation:\n"
    )


def percentile(values, pct):
    """Linear-interpolated percentile; returns None for an empty input."""
    if not values:
        return None
    if len(values) == 1:
        return float(values[0])
    ordered = sorted(values)
    rank = (len(ordered) - 1) * (float(pct) / 100.0)
    low = int(rank)
    high = min(low + 1, len(ordered) - 1)
    weight = rank - low
    return ordered[low] * (1.0 - weight) + ordered[high] * weight


def count_tokens(chunk):
    """Count token-bearing deltas in one parsed SSE payload."""
    choices = chunk.get("choices")
    if not isinstance(choices, list) or not choices:
        return 0
    first = choices[0]
    if not isinstance(first, dict):
        return 0
    delta = first.get("delta")
    if not isinstance(delta, dict):
        return 0
    for key in ("content", "reasoning_content"):
        value = delta.get(key)
        if isinstance(value, str) and value:
            return 1
    return 0


def read_usage_tokens(chunk):
    """Extract completion_tokens from a usage block when the server sends one."""
    usage = chunk.get("usage")
    if not isinstance(usage, dict):
        return 0
    value = usage.get("completion_tokens")
    if isinstance(value, int) and value > 0:
        return value
    return 0


def new_record(index):
    return {
        "stream": index,
        "start": None,
        "first": None,
        "last": None,
        "end": None,
        "tokens": 0,
        "usage_tokens": 0,
        "intervals_ms": [],
        "ok": False,
        "error": None,
    }


_AUTH_LOCK = threading.Lock()
_AUTH_REPORTED = False


def _redact(text, secret):
    """Mask the bearer token and any key-like fragment before it is printed."""
    if not text:
        return text
    if secret:
        text = text.replace(secret, "***")
    return re.sub(r"(?i)(api[ _-]?key[^=:]{0,20}[=:]\s*)\S+", r"\1***", text)


def _report_auth_failure(args, code, detail):
    """Explain an auth rejection on stderr, once per run, without any secret."""
    global _AUTH_REPORTED
    with _AUTH_LOCK:
        if _AUTH_REPORTED:
            return
        _AUTH_REPORTED = True
    source = getattr(args, "api_key_source", None)
    lines = [
        "error: gateway rejected the request with HTTP %s (authentication)." % code,
        "  endpoint: %s" % args.base_url.rstrip("/"),
        "  token source: %s"
        % (source or "none - no Authorization header was sent"),
        "  cause: the bearer token presented to the gateway is missing or does "
        "not match the gateway master key.",
        "  check: pass --api-key, or export LITELLM_MASTER_KEY, or put "
        "LITELLM_MASTER_KEY in %s." % _ENV_PATH,
    ]
    if detail:
        lines.append(
            "  gateway response: %s" % detail[:300].replace("\n", " ")
        )
    sys.stderr.write("\n".join(lines) + "\n")


def run_stream(index, args, prompt, results):
    """Perform one streaming request and store its timing record."""
    record = new_record(index)
    results[index] = record
    url = args.base_url.rstrip("/") + "/chat/completions"
    payload = {
        "model": args.model,
        "stream": True,
        "max_tokens": args.max_tokens,
        "messages": [{"role": "user", "content": prompt}],
    }
    body = json.dumps(payload).encode("utf-8")
    headers = {
        "Content-Type": "application/json",
        "Accept": "text/event-stream",
    }
    if args.api_key:
        headers["Authorization"] = "Bearer " + args.api_key

    request = urllib.request.Request(url, data=body, headers=headers, method="POST")

    try:
        record["start"] = time.perf_counter()
        with urllib.request.urlopen(request, timeout=args.timeout) as response:
            status = getattr(response, "status", 200)
            if status != 200:
                record["error"] = "HTTP %s" % status
            else:
                while True:
                    raw = response.readline()
                    if not raw:
                        break
                    line = raw.decode("utf-8", "replace").strip()
                    if not line or not line.startswith("data:"):
                        continue
                    data = line[5:].strip()
                    if not data or data == "[DONE]":
                        continue
                    try:
                        chunk = json.loads(data)
                    except ValueError:
                        continue
                    if not isinstance(chunk, dict):
                        continue
                    record["usage_tokens"] = max(
                        record["usage_tokens"], read_usage_tokens(chunk)
                    )
                    here = count_tokens(chunk)
                    if not here:
                        continue
                    now = time.perf_counter()
                    if record["first"] is None:
                        record["first"] = now
                    elif record["last"] is not None:
                        record["intervals_ms"].append((now - record["last"]) * 1000.0)
                    record["tokens"] += here
                    record["last"] = now
        record["end"] = time.perf_counter()

        if record["error"] is None:
            if record["tokens"] == 0 and record["usage_tokens"] > 0:
                record["tokens"] = record["usage_tokens"]
            if record["tokens"] > 0:
                record["ok"] = True
            else:
                record["error"] = "stream produced no tokens"
    except urllib.error.HTTPError as exc:
        record["end"] = time.perf_counter()
        detail = ""
        try:
            detail = exc.read(400).decode("utf-8", "replace").strip()
        except Exception:
            detail = ""
        detail = _redact(detail, args.api_key)
        record["error"] = "HTTP %s %s" % (exc.code, detail[:200])
        if exc.code in (401, 403):
            _report_auth_failure(args, exc.code, detail)
    except urllib.error.URLError as exc:
        record["end"] = time.perf_counter()
        record["error"] = "connection error: %s" % (exc.reason,)
    except (OSError, ValueError) as exc:
        record["end"] = time.perf_counter()
        record["error"] = "connection error: %s" % (exc,)
    finally:
        if record["end"] is None:
            record["end"] = time.perf_counter()


def stream_stats(record):
    """Derive per-stream derived metrics."""
    stats = {
        "stream": record["stream"],
        "ok": record["ok"],
        "tokens": record["tokens"],
        "ttft_ms": None,
        "itl_p50_ms": None,
        "itl_p95_ms": None,
        "tok_per_s": None,
        "error": record["error"],
    }
    if record["first"] is not None and record["start"] is not None:
        stats["ttft_ms"] = (record["first"] - record["start"]) * 1000.0
    intervals = record["intervals_ms"]
    if intervals:
        stats["itl_p50_ms"] = percentile(intervals, 50)
        stats["itl_p95_ms"] = percentile(intervals, 95)
    if (
        record["ok"]
        and record["start"] is not None
        and record["end"] is not None
        and record["end"] > record["start"]
    ):
        stats["tok_per_s"] = record["tokens"] / (record["end"] - record["start"])
    return stats


def aggregate(records, args):
    """Combine per-stream records into the final JSON summary."""
    stats = [stream_stats(record) for record in records]
    ok_stats = [item for item in stats if item["ok"]]
    failed = [item for item in stats if not item["ok"]]

    ttfts = [item["ttft_ms"] for item in ok_stats if item["ttft_ms"] is not None]
    all_intervals = []
    for record in records:
        if record["ok"]:
            all_intervals.extend(record["intervals_ms"])

    rates = [item["tok_per_s"] for item in ok_stats if item["tok_per_s"] is not None]
    total_tokens = sum(item["tokens"] for item in ok_stats)
    starts = [r["start"] for r in records if r["start"] is not None]
    ends = [r["end"] for r in records if r["end"] is not None]
    window = (max(ends) - min(starts)) if starts and ends else 0.0
    total_rate = (total_tokens / window) if window > 0 else None

    summary = {
        "streams": args.streams,
        "success": len(ok_stats),
        "failed": len(failed),
        "ttft_ms_p50": percentile(ttfts, 50),
        "ttft_ms_p95": percentile(ttfts, 95),
        "itl_ms_p50": percentile(all_intervals, 50),
        "itl_ms_p95": percentile(all_intervals, 95),
        "tok_per_s_stream_max": max(rates) if rates else None,
        "tok_per_s_stream_min": min(rates) if rates else None,
        "tok_per_s_total": total_rate,
    }
    return stats, summary


def fmt(value, digits=2):
    if value is None:
        return "n/a"
    return ("%." + str(digits) + "f") % value


def print_report(stats, summary):
    for item in stats:
        if item["ok"]:
            print(
                "[stream %d] ok  TTFT=%sms  ITL p50=%sms p95=%sms  "
                "tok/s=%s  tokens=%d"
                % (
                    item["stream"],
                    fmt(item["ttft_ms"]),
                    fmt(item["itl_p50_ms"]),
                    fmt(item["itl_p95_ms"]),
                    fmt(item["tok_per_s"]),
                    item["tokens"],
                )
            )
        else:
            print(
                "[stream %d] FAIL  %s"
                % (item["stream"], item["error"] or "unknown error")
            )

    print("")
    print("streams=%d success=%d failed=%d"
          % (summary["streams"], summary["success"], summary["failed"]))
    print("TTFT  p50=%sms p95=%sms"
          % (fmt(summary["ttft_ms_p50"]), fmt(summary["ttft_ms_p95"])))
    print("ITL   p50=%sms p95=%sms"
          % (fmt(summary["itl_ms_p50"]), fmt(summary["itl_ms_p95"])))
    print("tok/s stream max=%s min=%s total=%s"
          % (
              fmt(summary["tok_per_s_stream_max"]),
              fmt(summary["tok_per_s_stream_min"]),
              fmt(summary["tok_per_s_total"]),
          ))
    print("")


def build_parser():
    parser = argparse.ArgumentParser(
        description="Measure TTFT, ITL and throughput with concurrent "
                    "streaming chat requests.",
    )
    parser.add_argument(
        "--base-url",
        default=DEFAULT_BASE_URL,
        help="OpenAI-compatible base URL (default: %(default)s)",
    )
    parser.add_argument(
        "--api-key",
        default=None,
        help="Bearer token; defaults to the LITELLM_MASTER_KEY env var, then "
             "LITELLM_MASTER_KEY/VLLM_API_KEY in infra/.env",
    )
    parser.add_argument(
        "--model",
        default=DEFAULT_MODEL,
        help="model name sent to the endpoint (default: %(default)s)",
    )
    parser.add_argument(
        "--streams",
        type=int,
        default=DEFAULT_STREAMS,
        help="number of concurrent streams (default: %(default)s)",
    )
    parser.add_argument(
        "--prompt-tokens",
        type=int,
        default=DEFAULT_PROMPT_TOKENS,
        help="approximate prompt size in tokens (default: %(default)s)",
    )
    parser.add_argument(
        "--max-tokens",
        type=int,
        default=DEFAULT_MAX_TOKENS,
        help="max_tokens per response (default: %(default)s)",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=DEFAULT_TIMEOUT,
        help="socket timeout in seconds (default: %(default)s)",
    )
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.streams < 1:
        parser.error("--streams must be at least 1")
    if args.prompt_tokens < 1:
        parser.error("--prompt-tokens must be at least 1")
    if args.max_tokens < 1:
        parser.error("--max-tokens must be at least 1")
    if args.timeout <= 0:
        parser.error("--timeout must be positive")

    if args.api_key:
        args.api_key = args.api_key.strip()
        args.api_key_source = "--api-key"
    else:
        env_key = os.environ.get("LITELLM_MASTER_KEY", "").strip()
        if env_key:
            args.api_key = env_key
            args.api_key_source = "LITELLM_MASTER_KEY environment variable"
        else:
            dotenv_key, dotenv_name = _default_api_key()
            args.api_key = dotenv_key
            args.api_key_source = dotenv_name
    if not args.api_key:
        args.api_key_source = None
        sys.stderr.write(
            "warning: no API key from --api-key, LITELLM_MASTER_KEY or %s; "
            "sending requests without an Authorization header\n" % _ENV_PATH
        )

    prompt = build_prompt(args.prompt_tokens)
    results = [None] * args.streams
    threads = []
    for index in range(args.streams):
        thread = threading.Thread(
            target=run_stream,
            args=(index, args, prompt, results),
            name="stream-%d" % index,
            daemon=True,
        )
        threads.append(thread)

    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    records = [record if record is not None else new_record(i)
               for i, record in enumerate(results)]
    stats, summary = aggregate(records, args)
    print_report(stats, summary)
    print(json.dumps(summary))

    return 1 if summary["failed"] > 0 else 0


if __name__ == "__main__":
    sys.exit(main())
