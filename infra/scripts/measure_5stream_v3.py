#!/usr/bin/env python3
"""5-stream APC measurement v3 for an OpenAI-compatible chat endpoint.

This file is a COPY of measure_5stream.py with extra instrumentation. The
original measure_5stream.py is left untouched.

Extra measurements (on top of TTFT, ITL p50/p95, tok/s):
  - per-request actual prompt token count, read from the vLLM /tokenize endpoint
  - request_queue_time p95, read from the vLLM /metrics histogram
    (vllm:request_queue_time_seconds, returned as the p95 bucket upper bound)
  - kv_cache_usage peak, polled from the vLLM /metrics gauge
    (vllm:kv_cache_usage_perc, falling back to vllm:gpu_cache_usage_perc)
  - success count per repetition
  - N repetitions (default 3), each reported separately plus an aggregate

V3-specific hooks (Stage 2 / ID4):
  - fixed shared prefix + a short variable nonce tail per request, so repeated
    and concurrent requests reuse the same prefix-cache blocks
  - prefix_cache_hits / prefix_cache_queries counters as per-repeat deltas
    (vllm:prefix_cache_hits_total / vllm:prefix_cache_queries_total, with the
    non-_total names as a fallback)
  - a cold-cache reset (docker compose restart vllm) before a size is run,
    then an untimed prewarm so repeat 1 is cache-cold but clock-warm
  - one raw JSON record per size (command, timestamp, config, git_sha,
    script_sha256, TTFT p50/p95, ITL p95, hits/queries deltas, KV peak,
    success count, applied flags)

The /tokenize and /metrics endpoints live on the vLLM server itself (default
http://localhost:<VLLM_PORT>), not on the LiteLLM gateway that serves
/chat/completions. Pass --vllm-base-url / --vllm-api-key when they differ.

Standard library only (urllib.request, threading, json, time, argparse, math,
re). Fires N concurrent streaming /chat/completions requests per repetition.

Metrics
  TTFT   seconds from request send to the first streamed token, in ms.
  ITL    gap between consecutive streamed chunks that carried a token, ms.
  tok/s  per stream: tokens / (end - start), end-to-end (TTFT included).
         total: sum(tokens) / (latest end - earliest start).

Exit codes
  0  every stream succeeded in every repetition
  1  at least one stream failed (connection error or non-200 response)
  2  invalid arguments

Secrets are never hardcoded: the bearer token comes from --api-key, from the
LITELLM_MASTER_KEY environment variable, or as a last resort from infra/.env
(LITELLM_MASTER_KEY, then VLLM_API_KEY). The vLLM token for /tokenize and
/metrics comes from --vllm-api-key, VLLM_API_KEY env, infra/.env VLLM_API_KEY,
or falls back to the gateway token. The token is masked in every error string;
raw prompts and headers are never printed.
"""

import argparse
import json
import math
import os
import re
import sys
import threading
import time
import urllib.error
import urllib.request
import datetime
import hashlib
import secrets
import subprocess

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


# 127.0.0.1, never localhost: localhost can resolve to ::1 and stalls
# (~21 s) before falling back to IPv4 (see infra/scripts/warmup.py).
DEFAULT_BASE_URL = "http://127.0.0.1:%s/v1" % _env_value("LITELLM_PORT", "14000")
DEFAULT_VLLM_BASE_URL = "http://127.0.0.1:%s" % _env_value("VLLM_PORT", "8000")
DEFAULT_MODEL = "local-7b"
DEFAULT_STREAMS = 5
DEFAULT_PROMPT_TOKENS = 24000
DEFAULT_MAX_TOKENS = 256
DEFAULT_TIMEOUT = 300
DEFAULT_REPEATS = 3

METRICS_PATH = "/metrics"
TOKENIZE_PATH = "/tokenize"
KV_USAGE_METRICS = ("vllm:kv_cache_usage_perc", "vllm:gpu_cache_usage_perc")
QUEUE_TIME_METRIC = "vllm:request_queue_time_seconds"
PREFIX_HITS_METRICS = ("vllm:prefix_cache_hits_total", "vllm:prefix_cache_hits")
PREFIX_QUERIES_METRICS = ("vllm:prefix_cache_queries_total", "vllm:prefix_cache_queries")
DEFAULT_VLLM_CONTAINER = "local-llm-vllm"
DEFAULT_VLLM_SERVICE = "vllm"
DEFAULT_RESET_TIMEOUT = 600
DEFAULT_APC_OUT_DIR = os.path.join(
    os.path.dirname(_INFRA_DIR), "docs", "research", "2026-12-bottleneck",
    "data", "stage2", "apc")

# Roughly 18 tokens per sentence; used only to size the synthetic prompt.
FILLER_SENTENCE = (
    "The measurement harness records the arrival time of every token and "
    "summarizes the distribution for later analysis. "
)
CHARS_PER_TOKEN = 4


def build_prefix_chars(target_chars):
    """Build the fixed shared prefix string of roughly `target_chars` chars."""
    target_chars = max(1, int(target_chars))
    repeats = max(1, (target_chars // len(FILLER_SENTENCE)) + 1)
    body = FILLER_SENTENCE * repeats
    return (
        "Read the following text and continue it with one more paragraph "
        "in the same style.\n\n"
        + body
        + "\n"
    )


def build_prefix(prompt_tokens):
    """Build the fixed shared prefix of roughly `prompt_tokens` tokens.

    The same string is reused across every stream and every repeat for a size
    so the vLLM prefix cache can serve the common blocks. The 4-chars/token
    factor is only a first guess; calibrate_prefix() corrects the actual size.
    """
    return build_prefix_chars(int(prompt_tokens) * CHARS_PER_TOKEN)


def calibrate_prefix(args, target_tokens):
    """Resize the shared prefix until /tokenize reports ~target_tokens.

    Returns (prefix_text, actual_token_count). The prefix stays byte-identical
    across streams/repeats; only its length is chosen here. Tokenization does
    not touch the KV cache, so this does not warm the prefix cache."""
    if args.skip_tokenize:
        return build_prefix(target_tokens), None
    chars_per_token = 6.4
    best_text = None
    best_count = None
    for _ in range(8):
        text = build_prefix_chars(int(target_tokens * chars_per_token))
        count = tokenize_count(args, text)
        if not count or count <= 0:
            break
        if best_count is None or abs(count - target_tokens) < abs(best_count - target_tokens):
            best_text, best_count = text, count
        if abs(count - target_tokens) <= max(8, int(target_tokens * 0.02)):
            break
        chars_per_token = chars_per_token * (float(target_tokens) / count)
    if best_text is None:
        best_text = build_prefix(target_tokens)
        best_count = tokenize_count(args, best_text)
    return best_text, best_count


def build_request_prompt(prefix, nonce):
    """Fixed shared prefix plus a short variable tail so requests differ."""
    return prefix + "\n\nrequest_id: %s\nContinuation:\n" % nonce


def build_prompt(prompt_tokens):
    """Backward-compatible single-prompt builder (fixed prefix + random tail)."""
    return build_request_prompt(build_prefix(prompt_tokens), secrets.token_hex(8))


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
        "prompt_tokens_actual": None,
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


def _http_json(url, payload, api_key, timeout):
    """POST a JSON payload, return (parsed_json_or_None, error_or_None)."""
    body = json.dumps(payload).encode("utf-8")
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = "Bearer " + api_key
    request = urllib.request.Request(url, data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            raw = response.read()
        return json.loads(raw.decode("utf-8", "replace")), None
    except urllib.error.HTTPError as exc:
        return None, "HTTP %s" % exc.code
    except urllib.error.URLError as exc:
        return None, "connection error: %s" % (exc.reason,)
    except (OSError, ValueError) as exc:
        return None, "error: %s" % (exc,)


def tokenize_count(args, text):
    """Actual prompt token count from POST {vllm}/tokenize; None on failure."""
    if args.skip_tokenize:
        return None
    url = args.vllm_base_url.rstrip("/") + args.tokenize_path
    payload = {"model": args.model, "prompt": text}
    data, _err = _http_json(url, payload, args.vllm_api_key, args.timeout)
    if not isinstance(data, dict):
        return None
    count = data.get("count")
    if isinstance(count, int) and count >= 0:
        return count
    return None


def fetch_metrics(args):
    """GET {vllm}/metrics, return (text_or_None, error_or_None)."""
    url = args.vllm_base_url.rstrip("/") + args.metrics_path
    headers = {}
    if args.vllm_api_key:
        headers["Authorization"] = "Bearer " + args.vllm_api_key
    request = urllib.request.Request(url, headers=headers, method="GET")
    try:
        with urllib.request.urlopen(request, timeout=args.timeout) as response:
            return response.read().decode("utf-8", "replace"), None
    except urllib.error.HTTPError as exc:
        return None, "HTTP %s" % exc.code
    except urllib.error.URLError as exc:
        return None, "connection error: %s" % (exc.reason,)
    except (OSError, ValueError) as exc:
        return None, "error: %s" % (exc,)


def parse_gauge(text, names):
    """Max value of the first matching gauge (any label set); None if absent."""
    if not text:
        return None
    best = None
    for line in text.splitlines():
        if not line or line.startswith("#"):
            continue
        for name in names:
            if line.startswith(name):
                rest = line[len(name):]
                if rest[:1] not in (" ", "{"):
                    continue
                try:
                    value = float(line.rsplit(None, 1)[1])
                except (IndexError, ValueError):
                    continue
                if best is None or value > best:
                    best = value
    return best


def parse_counter_sum(text, names):
    """Sum a counter family across label sets; None if the family is absent.

    Prefix-cache counters may appear per engine/label; the total is their sum.
    """
    if not text:
        return None
    total = None
    for line in text.splitlines():
        if not line or line.startswith("#"):
            continue
        for name in names:
            if line.startswith(name):
                rest = line[len(name):]
                if rest[:1] not in (" ", "{"):
                    continue
                try:
                    value = float(line.rsplit(None, 1)[1])
                except (IndexError, ValueError):
                    continue
                total = value if total is None else total + value
                break
    return total


def snapshot_prefix_counters(args):
    """Return (hits, queries) prefix-cache counters, or (None, None)."""
    if args.skip_metrics:
        return None, None
    text, _err = fetch_metrics(args)
    if not text:
        return None, None
    return (
        parse_counter_sum(text, PREFIX_HITS_METRICS),
        parse_counter_sum(text, PREFIX_QUERIES_METRICS),
    )


def _docker_inspect_health(container):
    try:
        out = subprocess.check_output(
            ["docker", "inspect", "--format",
             "{{if .State.Health}}{{.State.Health.Status}}{{else}}{{.State.Status}}{{end}}",
             container],
            stderr=subprocess.DEVNULL, text=True)
        return out.strip()
    except Exception:
        return "unknown"


def reset_vllm_cache(args):
    """Cold-cache reset: restart vLLM and wait for healthy.

    No engine flags are changed; the restart discards the KV / prefix cache.
    Returns a dict describing the reset."""
    info = {
        "performed": bool(args.cold_reset),
        "service": args.vllm_service,
        "container": args.vllm_container,
        "command": "docker compose restart %s" % args.vllm_service,
        "duration_s": None,
        "exit_code": None,
        "health": None,
        "error": None,
    }
    if not args.cold_reset:
        info["health"] = _docker_inspect_health(args.vllm_container)
        return info
    started = time.perf_counter()
    try:
        proc = subprocess.run(
            ["docker", "compose", "restart", args.vllm_service],
            cwd=args.infra_dir, capture_output=True, text=True)
        info["exit_code"] = proc.returncode
        if proc.returncode != 0:
            info["error"] = (proc.stderr or proc.stdout or "").strip()[:300]
            info["duration_s"] = time.perf_counter() - started
            return info
    except Exception as exc:  # surface the exact reason
        info["error"] = "restart failed: %s" % (exc,)
        info["duration_s"] = time.perf_counter() - started
        return info
    deadline = time.time() + args.reset_timeout
    health = "unknown"
    while time.time() < deadline:
        health = _docker_inspect_health(args.vllm_container)
        if health == "healthy":
            break
        time.sleep(3)
    info["health"] = health
    info["duration_s"] = time.perf_counter() - started
    return info


def prewarm(args):
    """Absorb clock cold-start with an untimed request unrelated to the prefix."""
    url = args.base_url.rstrip("/") + "/chat/completions"
    payload = {
        "model": args.model,
        "stream": False,
        "max_tokens": 8,
        "messages": [{"role": "user",
                      "content": "clock warmup " + secrets.token_hex(6)}],
    }
    body = json.dumps(payload).encode("utf-8")
    headers = {"Content-Type": "application/json"}
    if args.api_key:
        headers["Authorization"] = "Bearer " + args.api_key
    request = urllib.request.Request(url, data=body, headers=headers, method="POST")
    for attempt in range(6):
        try:
            with urllib.request.urlopen(request, timeout=min(args.timeout, 120)) as resp:
                raw = resp.read(1000)
            data = json.loads(raw.decode("utf-8", "replace"))
            choices = data.get("choices") if isinstance(data, dict) else None
            if choices:
                return {"ok": True, "attempt": attempt + 1}
        except Exception:  # noqa: BLE001 - retry until the clock is warm
            time.sleep(5)
    return {"ok": False, "attempt": 6, "error": "prewarm failed"}


def _git_sha(repo_root):
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=repo_root,
            stderr=subprocess.DEVNULL, text=True).strip()
    except Exception:
        return None


def _sha256_file(path):
    try:
        digest = hashlib.sha256()
        with open(path, "rb") as fh:
            for block in iter(lambda: fh.read(65536), b""):
                digest.update(block)
        return digest.hexdigest()
    except OSError:
        return None


def histogram_p95(text, base_name):
    """p95 upper bucket bound of a Prometheus histogram; None if absent.

    Prometheus histograms are cumulative. This returns the `le` (upper bound)
    of the first bucket whose cumulative count reaches 95% of the total. This
    mirrors histogram_quantile(0.95, ...) as an upper-bound bucket estimate.
    """
    if not text:
        return None
    buckets = []
    for line in text.splitlines():
        if not line or line.startswith("#"):
            continue
        if not line.startswith(base_name + "_bucket"):
            continue
        match = re.search(r'le="([^"]+)"', line)
        if not match:
            continue
        try:
            cumulative = float(line.rsplit(None, 1)[1])
        except (IndexError, ValueError):
            continue
        le = match.group(1)
        bound = float("inf") if le == "+Inf" else float(le)
        buckets.append((bound, cumulative))
    if not buckets:
        return None
    buckets.sort()
    total = buckets[-1][1]
    if total <= 0:
        return None
    target = 0.95 * total
    for bound, cumulative in buckets:
        if cumulative >= target:
            return None if math.isinf(bound) else bound
    last = buckets[-1][0]
    return None if math.isinf(last) else last


class KvPeakPoller(threading.Thread):
    """Poll the KV-cache usage gauge in the background; record the peak."""

    def __init__(self, args):
        super().__init__(daemon=True, name="kv-peak-poller")
        self.args = args
        self.peak = None
        self._stop_event = threading.Event()

    def run(self):
        while not self._stop_event.is_set():
            text, _err = fetch_metrics(self.args)
            if text:
                value = parse_gauge(text, KV_USAGE_METRICS)
                if value is not None:
                    self.peak = value if self.peak is None else max(self.peak, value)
            self._stop_event.wait(0.5)

    def stop(self):
        self._stop_event.set()


def run_stream(index, args, prompt, results):
    """Perform one streaming request and store its timing record."""
    record = new_record(index)
    results[index] = record
    record["prompt_tokens_actual"] = tokenize_count(args, prompt)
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
        "prompt_tokens_actual": record.get("prompt_tokens_actual"),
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

    prompt_counts = [
        record.get("prompt_tokens_actual")
        for record in records
        if record.get("prompt_tokens_actual")
    ]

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
        "prompt_tokens_actual": prompt_counts[0] if prompt_counts else None,
        "ttft_ms_p50": percentile(ttfts, 50),
        "ttft_ms_p95": percentile(ttfts, 95),
        "itl_ms_p50": percentile(all_intervals, 50),
        "itl_ms_p95": percentile(all_intervals, 95),
        "tok_per_s_stream_max": max(rates) if rates else None,
        "tok_per_s_stream_min": min(rates) if rates else None,
        "tok_per_s_total": total_rate,
        "request_queue_time_p95_s": None,
        "kv_cache_usage_peak": None,
    }
    return stats, summary


def fmt(value, digits=2):
    if value is None:
        return "n/a"
    return ("%." + str(digits) + "f") % value


def print_report(run_index, stats, summary):
    print("===== run %d/%d ====="
          % (run_index + 1, summary.get("repeats", run_index + 1)))
    for item in stats:
        if item["ok"]:
            print(
                "[stream %d] ok  TTFT=%sms  ITL p50=%sms p95=%sms  "
                "tok/s=%s  tokens=%d  prompt_tokens=%s"
                % (
                    item["stream"],
                    fmt(item["ttft_ms"]),
                    fmt(item["itl_p50_ms"]),
                    fmt(item["itl_p95_ms"]),
                    fmt(item["tok_per_s"]),
                    item["tokens"],
                    item["prompt_tokens_actual"] if item["prompt_tokens_actual"] is not None else "n/a",
                )
            )
        else:
            print(
                "[stream %d] FAIL  %s"
                % (item["stream"], item["error"] or "unknown error")
            )

    print("")
    print("streams=%d success=%d failed=%d prompt_tokens_actual=%s"
          % (summary["streams"], summary["success"], summary["failed"],
             summary.get("prompt_tokens_actual")
             if summary.get("prompt_tokens_actual") is not None else "n/a"))
    print("TTFT  p50=%sms p95=%sms"
          % (fmt(summary["ttft_ms_p50"]), fmt(summary["ttft_ms_p95"])))
    print("ITL   p50=%sms p95=%sms"
          % (fmt(summary["itl_ms_p50"]), fmt(summary["itl_ms_p95"])))
    print("queue_time p95=%ss  kv_cache_usage_peak=%s"
          % (fmt(summary.get("request_queue_time_p95_s")),
             fmt(summary.get("kv_cache_usage_peak"), 4)))
    print("tok/s stream max=%s min=%s total=%s"
          % (
              fmt(summary["tok_per_s_stream_max"]),
              fmt(summary["tok_per_s_stream_min"]),
              fmt(summary["tok_per_s_total"]),
          ))
    print("")


def aggregate_runs(summaries):
    """Roll up the per-run summaries into one cross-run aggregate."""
    if not summaries:
        return {}
    def collect(key):
        return [s[key] for s in summaries if s.get(key) is not None]
    total_streams = sum(s["streams"] for s in summaries)
    total_success = sum(s["success"] for s in summaries)
    ttft95 = collect("ttft_ms_p95")
    itl95 = collect("itl_ms_p95")
    queue95 = collect("request_queue_time_p95_s")
    kvpeak = collect("kv_cache_usage_peak")
    totals = collect("tok_per_s_total")
    return {
        "repeats": len(summaries),
        "streams_total": total_streams,
        "success_total": total_success,
        "failed_total": total_streams - total_success,
        "success_rate": (total_success / total_streams) if total_streams else None,
        "ttft_ms_p95_min": min(ttft95) if ttft95 else None,
        "ttft_ms_p95_max": max(ttft95) if ttft95 else None,
        "itl_ms_p95_min": min(itl95) if itl95 else None,
        "itl_ms_p95_max": max(itl95) if itl95 else None,
        "request_queue_time_p95_s_max": max(queue95) if queue95 else None,
        "kv_cache_usage_peak_max": max(kvpeak) if kvpeak else None,
        "tok_per_s_total_min": min(totals) if totals else None,
        "tok_per_s_total_max": max(totals) if totals else None,
    }


def build_parser():
    parser = argparse.ArgumentParser(
        description="Measure TTFT, ITL and throughput with concurrent "
                    "streaming chat requests (v2: adds /tokenize, queue-time "
                    "p95, kv-cache peak, success count, N repetitions).",
    )
    parser.add_argument(
        "--base-url",
        default=DEFAULT_BASE_URL,
        help="OpenAI-compatible chat base URL (default: %(default)s)",
    )
    parser.add_argument(
        "--vllm-base-url",
        default=DEFAULT_VLLM_BASE_URL,
        help="vLLM server root for /tokenize and /metrics "
             "(default: %(default)s)",
    )
    parser.add_argument(
        "--api-key",
        default=None,
        help="Gateway bearer token; defaults to the LITELLM_MASTER_KEY env var, "
             "then LITELLM_MASTER_KEY/VLLM_API_KEY in infra/.env",
    )
    parser.add_argument(
        "--vllm-api-key",
        default=None,
        help="vLLM bearer token for /tokenize and /metrics; defaults to the "
             "VLLM_API_KEY env var, then infra/.env VLLM_API_KEY, then --api-key",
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
    parser.add_argument(
        "--repeats",
        type=int,
        default=DEFAULT_REPEATS,
        help="number of full 5-stream repetitions to run (default: %(default)s)",
    )
    parser.add_argument(
        "--metrics-path",
        default=METRICS_PATH,
        help="vLLM metrics path (default: %(default)s)",
    )
    parser.add_argument(
        "--tokenize-path",
        default=TOKENIZE_PATH,
        help="vLLM tokenize path (default: %(default)s)",
    )
    parser.add_argument(
        "--skip-tokenize",
        action="store_true",
        help="do not call the vLLM /tokenize endpoint",
    )
    parser.add_argument(
        "--skip-metrics",
        action="store_true",
        help="do not scrape vLLM /metrics (queue-time p95 and kv peak stay null)",
    )
    parser.add_argument(
        "--cold-reset", dest="cold_reset", action="store_true", default=True,
        help="restart vLLM before the run to clear the prefix/KV cache (default: on)",
    )
    parser.add_argument(
        "--no-cold-reset", dest="cold_reset", action="store_false",
        help="skip the restart (cache may already be warm)",
    )
    parser.add_argument(
        "--reset-timeout", type=float, default=DEFAULT_RESET_TIMEOUT,
        help="seconds to wait for vLLM healthy after restart (default: %(default)s)",
    )
    parser.add_argument(
        "--vllm-service", default=DEFAULT_VLLM_SERVICE,
        help="compose service to restart (default: %(default)s)",
    )
    parser.add_argument(
        "--vllm-container", default=DEFAULT_VLLM_CONTAINER,
        help="container to health-check (default: %(default)s)",
    )
    parser.add_argument(
        "--out", default=None,
        help="raw JSON output path; else a timestamped file under --out-dir",
    )
    parser.add_argument(
        "--out-dir", default=DEFAULT_APC_OUT_DIR,
        help="directory for the raw JSON (default: %(default)s)",
    )
    parser.add_argument(
        "--skip-prewarm", action="store_true",
        help="skip the untimed clock prewarm after the reset",
    )
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    args.infra_dir = _INFRA_DIR
    args.repo_root = os.path.dirname(_INFRA_DIR)

    if args.streams < 1:
        parser.error("--streams must be at least 1")
    if args.prompt_tokens < 1:
        parser.error("--prompt-tokens must be at least 1")
    if args.max_tokens < 1:
        parser.error("--max-tokens must be at least 1")
    if args.timeout <= 0:
        parser.error("--timeout must be positive")
    if args.repeats < 1:
        parser.error("--repeats must be at least 1")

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
            "warning: no gateway API key from --api-key, LITELLM_MASTER_KEY or "
            "%s; sending requests without an Authorization header\n" % _ENV_PATH
        )

    if args.vllm_api_key:
        args.vllm_api_key = args.vllm_api_key.strip()
    else:
        vllm_env = os.environ.get("VLLM_API_KEY", "").strip()
        if vllm_env:
            args.vllm_api_key = vllm_env
        else:
            vllm_dotenv = _load_dotenv().get("VLLM_API_KEY")
            args.vllm_api_key = vllm_dotenv.strip() if vllm_dotenv else args.api_key

    summaries = []

    reset_info = reset_vllm_cache(args)
    print("reset: %s" % json.dumps(reset_info))
    if reset_info.get("performed") and reset_info.get("health") != "healthy":
        sys.stderr.write(
            "error: vLLM did not become healthy after reset (%s); refusing to "
            "measure\n" % reset_info.get("health"))
        return 1

    prewarm_info = {"ok": None, "skipped": True}
    if not args.skip_prewarm:
        time.sleep(2)
        prewarm_info = prewarm(args)
        prewarm_info["skipped"] = False
    print("prewarm: %s" % json.dumps(prewarm_info))

    prompt_prefix, prefix_tokens_actual = calibrate_prefix(args, args.prompt_tokens)
    print("prefix: target_tokens=%s actual_tokens=%s"
          % (args.prompt_tokens, prefix_tokens_actual))
    for run_index in range(args.repeats):
        hits_before, queries_before = snapshot_prefix_counters(args)
        poller = None
        if not args.skip_metrics:
            poller = KvPeakPoller(args)
            poller.start()

        results = [None] * args.streams
        threads = []
        for index in range(args.streams):
            nonce = "%s-r%d-s%d-%s" % (
                secrets.token_hex(4), run_index, index, secrets.token_hex(3))
            prompt = build_request_prompt(prompt_prefix, nonce)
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

        if poller is not None:
            time.sleep(0.3)
            poller.stop()
            poller.join(timeout=2.0)

        hits_after, queries_after = snapshot_prefix_counters(args)
        records = [record if record is not None else new_record(i)
                   for i, record in enumerate(results)]
        stats, summary = aggregate(records, args)
        summary["run_index"] = run_index
        summary["repeats"] = args.repeats
        summary["cold"] = (run_index == 0)
        summary["prompt_prefix_tokens_actual"] = prefix_tokens_actual
        summary["ttft_values_ms"] = [
            item["ttft_ms"] for item in stats if item["ttft_ms"] is not None]

        if poller is not None:
            summary["kv_cache_usage_peak"] = poller.peak

        if not args.skip_metrics:
            text, _err = fetch_metrics(args)
            if text:
                summary["request_queue_time_p95_s"] = histogram_p95(
                    text, QUEUE_TIME_METRIC
                )
                if summary["kv_cache_usage_peak"] is None:
                    summary["kv_cache_usage_peak"] = parse_gauge(
                        text, KV_USAGE_METRICS
                    )

        hits_delta = None
        queries_delta = None
        hit_ratio = None
        if hits_before is not None and hits_after is not None:
            hits_delta = hits_after - hits_before
        if queries_before is not None and queries_after is not None:
            queries_delta = queries_after - queries_before
        if hits_delta is not None and queries_delta:
            hit_ratio = hits_delta / queries_delta
        summary["prefix_cache_hits_delta"] = hits_delta
        summary["prefix_cache_queries_delta"] = queries_delta
        summary["prefix_cache_hit_ratio"] = hit_ratio

        print_report(run_index, stats, summary)
        print(json.dumps(summary))
        summaries.append(summary)

    rollup = aggregate_runs(summaries)
    cold = summaries[0] if summaries else None
    warm = summaries[1:]
    warm_ttft_pool = []
    for item in warm:
        warm_ttft_pool.extend(item.get("ttft_values_ms") or [])
    warm_ttft_p95 = percentile(warm_ttft_pool, 95)
    cold_ttft_p95 = cold.get("ttft_ms_p95") if cold else None
    improvement_pct = None
    if cold_ttft_p95 and warm_ttft_p95 is not None and cold_ttft_p95 > 0:
        improvement_pct = (cold_ttft_p95 - warm_ttft_p95) / cold_ttft_p95 * 100.0
    warm_hits = [r.get("prefix_cache_hits_delta") for r in warm]
    warm_queries = [r.get("prefix_cache_queries_delta") for r in warm]
    warm_hits_sum = (sum(v for v in warm_hits if v is not None)
                     if any(v is not None for v in warm_hits) else None)
    warm_queries_sum = (sum(v for v in warm_queries if v is not None)
                        if any(v is not None for v in warm_queries) else None)
    warm_hit_ratio = (warm_hits_sum / warm_queries_sum
                      if warm_hits_sum is not None and warm_queries_sum else None)
    is_threshold_size = (args.prompt_tokens == 16384)
    pass_7pct = bool(improvement_pct is not None and improvement_pct >= 7.0)
    pass_hits = bool(warm_hits_sum is not None and warm_hits_sum > 0)
    pass_16k_abs = bool(is_threshold_size and warm_ttft_p95 is not None
                        and warm_ttft_p95 <= 20000.0)
    rollup["cold_ttft_ms_p95"] = cold_ttft_p95
    rollup["warm_ttft_ms_p95"] = warm_ttft_p95
    rollup["ttft_improvement_pct"] = improvement_pct
    rollup["warm_prefix_cache_hits_delta"] = warm_hits_sum
    rollup["warm_prefix_cache_queries_delta"] = warm_queries_sum
    rollup["warm_prefix_cache_hit_ratio"] = warm_hit_ratio
    rollup["thresholds"] = {
        "target_size": 16384,
        "improvement_pct_required": 7.0,
        "warm_ttft_p95_abs_ms": 20000.0,
        "is_threshold_size": is_threshold_size,
    }
    rollup["pass_7pct"] = pass_7pct
    rollup["pass_hits"] = pass_hits
    rollup["pass_16k_absolute"] = pass_16k_abs

    print("===== aggregate over %d runs =====" % args.repeats)
    print("success_total=%d/%d  success_rate=%s"
          % (rollup["success_total"], rollup["streams_total"],
             fmt(rollup["success_rate"], 4)))
    print("cold TTFT p95=%sms  warm TTFT p95=%sms  improvement=%s%%"
          % (fmt(cold_ttft_p95), fmt(warm_ttft_p95), fmt(improvement_pct)))
    print("warm prefix hits=%s queries=%s ratio=%s"
          % (fmt(warm_hits_sum, 0), fmt(warm_queries_sum, 0),
             fmt(warm_hit_ratio, 4)))
    print("ITL p95 min=%sms max=%sms"
          % (fmt(rollup["itl_ms_p95_min"]), fmt(rollup["itl_ms_p95_max"])))
    print("queue_time p95 max=%ss  kv_cache_usage_peak max=%s"
          % (fmt(rollup["request_queue_time_p95_s_max"]),
             fmt(rollup["kv_cache_usage_peak_max"], 4)))

    script_path = os.path.abspath(__file__)
    payload = {
        "tool": "measure_5stream_v3",
        "timestamp": datetime.datetime.now().astimezone().isoformat(),
        "command": " ".join(sys.argv),
        "git_sha": _git_sha(args.repo_root),
        "script_path": script_path,
        "script_sha256": _sha256_file(script_path),
        "config": {
            "base_url": args.base_url,
            "vllm_base_url": args.vllm_base_url,
            "model": args.model,
            "streams": args.streams,
            "prompt_tokens_nominal": args.prompt_tokens,
            "prompt_prefix_tokens_actual": prefix_tokens_actual,
            "max_tokens": args.max_tokens,
            "repeats": args.repeats,
            "cold_reset": args.cold_reset,
            "timeout_s": args.timeout,
        },
        "applied_flags": {
            "changed_engine_flags": [],
            "prefix_caching": "engine default (enable_prefix_caching not set or changed)",
            "kv_cache_dtype": "engine default (not changed)",
            "model": args.model,
            "note": "No serving flags were modified; the cache is cleared only "
                    "by restarting the vLLM container.",
        },
        "reset": reset_info,
        "prewarm": prewarm_info,
        "runs": summaries,
        "aggregate": rollup,
    }
    out_path = args.out
    if not out_path:
        stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        out_path = os.path.join(
            args.out_dir, "apc_%d_%s.json" % (args.prompt_tokens, stamp))
    try:
        os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
        with open(out_path, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, ensure_ascii=False, indent=2)
        print("raw_json=%s" % out_path)
    except OSError as exc:
        sys.stderr.write("error: could not write raw JSON to %s: %s\n"
                         % (out_path, exc))
    print(json.dumps({"runs": summaries, "aggregate": rollup}))

    return 1 if rollup.get("failed_total", 0) > 0 else 0


if __name__ == "__main__":
    sys.exit(main())
