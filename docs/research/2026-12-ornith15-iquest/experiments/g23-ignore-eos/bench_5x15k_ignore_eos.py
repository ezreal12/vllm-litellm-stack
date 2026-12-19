#!/usr/bin/env python3
"""5x15K / 5-session benchmark harness for an OpenAI-compatible endpoint.

Purpose
-------
Measure the D01 shape (5 concurrent sessions, ~15,360-token prompts, up to
1,024 output tokens) on a single 16 GB GPU. It supports two prompt layouts and
a cold/warm label so prefix-cache effects are visible:

  shared-prefix  one fixed prefix string reused by every stream (prefix cache
                 can serve the common blocks; a short per-request nonce tail is
                 appended so requests are distinct)
  unique-prefix  every stream gets its own freshly generated body, so the
                 prefix cache cannot serve it

Collected metrics
-----------------
  TTFT        ms from request send to the first streamed chunk carrying a token
  ITL         ms gap between consecutive token-bearing chunks (p50/p95)
  tok/s       per stream (tokens / end-to-end) and wall total
  prefill/s   prompt tokens per second of prefill (metric-derived when the
              vLLM counters are present, else a client-side estimate)
  KV          peak `vllm:kv_cache_usage_perc` gauge during the rep
  waiting     peak `vllm:num_requests_waiting` gauge during the rep
  preempt     `vllm:num_preemptions_total` counter delta during the rep
  free        `nvidia-smi` memory.free minimum during the rep and after

Outputs (JSON + CSV, written under --out-dir)
---------------------------------------------
  <label>.json               full schema (config, runs, aggregate, d01)
  <label>-requests.csv       one row per (rep, stream)
  <label>-summary.csv        one row per rep
  nvidia-smi.csv            1 Hz GPU samples (fixed header)
  <label>-stream.jsonl       optional chunk trace (--trace)

Design rules
------------
  * Standard library only.
  * 127.0.0.1 only; the default base URL never uses `localhost`.
  * No bearer token is hardcoded or printed. Real experiment servers are
    loopback-only and keyless; `--api-key`/env exists only for gateways.
  * This harness never stops or starts the production vLLM container. The A-an
    single-GPU wrapper (stop prod -> run experiment -> start prod -> /health=200
    -> docker ps vLLM<=1) lives outside and is documented in bench-spec.md.
  * `--selftest` starts an in-process mock OpenAI/vLLM server and runs a tiny
    shared-prefix and unique-prefix cell against it. It touches no model and no
    GPU compute; it only proves the pipeline end to end.

Exit codes
  0  every stream succeeded (or the selftest passed)
  1  at least one stream failed, or the selftest failed
  2  invalid arguments
"""

from __future__ import annotations

import argparse
import csv
import datetime
import hashlib
import json
import math
import os
import re
import secrets
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# ---------------------------------------------------------------------------
# Fixed D01 thresholds (docs/JOURNAL.md:384)
# ---------------------------------------------------------------------------
D01 = {
    "streams": 5,
    "prompt_tokens": 15360,
    "output_tokens": 1024,
    "ttft_ms_p95": 25000.0,
    "free_mib": 1024,
}

DEFAULT_BASE_URL = "http://127.0.0.1:18001/v1"
DEFAULT_VLLM_BASE_URL = "http://127.0.0.1:18001"
DEFAULT_MODEL = "local-7b"
DEFAULT_STREAMS = 5
DEFAULT_PROMPT_TOKENS = 15360
DEFAULT_MAX_TOKENS = 1024
DEFAULT_REPS = 3
DEFAULT_TIMEOUT = 600.0

METRICS_PATH = "/metrics"
TOKENIZE_PATH = "/tokenize"
KV_GAUGES = ("vllm:kv_cache_usage_perc", "vllm:gpu_cache_usage_perc")
WAITING_GAUGES = ("vllm:num_requests_waiting",)
PREEMPT_COUNTERS = ("vllm:num_preemptions_total", "vllm:preemptions_total")
PREFILL_TIME_SUM = ("vllm:request_prefill_time_seconds_sum",)
PROMPT_TOKENS_SUM = ("vllm:request_prompt_tokens_sum",)
PREFIX_HITS = ("vllm:prefix_cache_hits_total", "vllm:prefix_cache_hits")
PREFIX_QUERIES = ("vllm:prefix_cache_queries_total", "vllm:prefix_cache_queries")
QUEUE_TIME_HIST = "vllm:request_queue_time_seconds"

FILLER_SENTENCE = (
    "The benchmark records the arrival time of every streamed chunk and "
    "summarizes the distribution for later analysis. "
)
CHARS_PER_TOKEN_GUESS = 4.0

NVIDIA_QUERY = (
    "timestamp,index,name,memory.total,memory.used,memory.free,"
    "utilization.gpu,temperature.gpu,power.draw,clocks.sm,"
    "clocks_throttle_reasons.active"
)
NVIDIA_HEADER = [
    "timestamp_utc", "index", "name", "memory_total_mib", "memory_used_mib",
    "memory_free_mib", "utilization_gpu_pct", "temperature_gpu_c",
    "power_draw_w", "clocks_sm_mhz", "throttle_reasons",
]


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------
def force_utf8_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except OSError:
                pass


def utc_now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def percentile(values, pct):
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


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8", "replace")).hexdigest()


def sha256_file(path: str):
    try:
        digest = hashlib.sha256()
        with open(path, "rb") as fh:
            for block in iter(lambda: fh.read(65536), b""):
                digest.update(block)
        return digest.hexdigest()
    except OSError:
        return None


def build_prefix_chars(target_chars: int) -> str:
    target_chars = max(1, int(target_chars))
    repeats = max(1, (target_chars // len(FILLER_SENTENCE)) + 1)
    body = FILLER_SENTENCE * repeats
    return (
        "Read the following text and continue it with one more paragraph "
        "in the same style.\n\n" + body + "\n"
    )


def build_unique_body(target_chars: int) -> str:
    """Fresh random-ish body of roughly target_chars; unique per request."""
    target_chars = max(1, int(target_chars))
    words = ["alpha", "bravo", "charlie", "delta", "echo", "foxtrot",
             "golf", "hotel", "india", "juliet", "kilo", "lima"]
    pieces = []
    size = 0
    while size < target_chars:
        piece = "%s-%s " % (secrets.choice(words), secrets.token_hex(3))
        pieces.append(piece)
        size += len(piece)
    return (
        "Read the following unique text and continue it in the same style.\n\n"
        + "".join(pieces) + "\n"
    )


def build_request_prompt(prefix: str, nonce: str) -> str:
    return prefix + "\n\nrequest_id: %s\nContinuation:\n" % nonce


# ---------------------------------------------------------------------------
# HTTP helpers
# ---------------------------------------------------------------------------
def _headers(api_key):
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = "Bearer " + api_key
    return headers


def http_post_json(url, payload, api_key, timeout):
    body = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        url, data=body, headers=_headers(api_key), method="POST")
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


def http_get_text(url, api_key, timeout):
    request = urllib.request.Request(url, headers=_headers(api_key), method="GET")
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.read().decode("utf-8", "replace"), None
    except urllib.error.HTTPError as exc:
        return None, "HTTP %s" % exc.code
    except urllib.error.URLError as exc:
        return None, "connection error: %s" % (exc.reason,)
    except (OSError, ValueError) as exc:
        return None, "error: %s" % (exc,)


def tokenize_count(vllm_base_url, model, text, timeout, path=TOKENIZE_PATH):
    url = vllm_base_url.rstrip("/") + path
    data, _err = http_post_json(
        url, {"model": model, "prompt": text}, None, timeout)
    if isinstance(data, dict):
        count = data.get("count")
        if isinstance(count, int) and count >= 0:
            return count
    return None


def calibrate_prefix(vllm_base_url, model, target_tokens, timeout):
    """Tokenize-calibrate the shared prefix to ~target_tokens.

    The filler sentence tokenizes in ~27-token steps, so a coarse pass
    targets target-80 and a fine pass pads with single-token words to land
    within a few tokens of the requested size.
    """
    coarse_target = max(1, target_tokens - 80)
    chars_per_token = 6.4
    best_text = None
    best_count = None
    for _ in range(8):
        text = build_prefix_chars(int(coarse_target * chars_per_token))
        count = tokenize_count(vllm_base_url, model, text, timeout)
        if not count or count <= 0:
            break
        if best_count is None or abs(count - coarse_target) < abs(best_count - coarse_target):
            best_text, best_count = text, count
        if abs(count - coarse_target) <= 2:
            break
        chars_per_token = chars_per_token * (float(coarse_target) / count)
    if best_text is None:
        best_text = build_prefix_chars(int(coarse_target * CHARS_PER_TOKEN_GUESS))
        best_count = tokenize_count(vllm_base_url, model, best_text, timeout)
    if best_text is not None and best_count is not None:
        guard = 0
        while best_count < target_tokens and guard < 240:
            cand = best_text + " the"
            c2 = tokenize_count(vllm_base_url, model, cand, timeout)
            if c2 is None or c2 <= best_count:
                break
            best_text, best_count = cand, c2
            guard += 1
    return best_text, best_count


# ---------------------------------------------------------------------------
# Prometheus text parsing
# ---------------------------------------------------------------------------
def parse_gauge_max(text, names):
    best = None
    if not text:
        return None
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
                best = value if best is None else max(best, value)
    return best


def parse_counter_sum(text, names):
    total = None
    if not text:
        return None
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


def histogram_p95(text, base_name):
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


def fetch_metrics(vllm_base_url, timeout):
    return http_get_text(vllm_base_url.rstrip("/") + METRICS_PATH, None, timeout)


# ---------------------------------------------------------------------------
# Background samplers
# ---------------------------------------------------------------------------
class MetricsPoller(threading.Thread):
    """Poll /metrics during a rep; track KV/waiting peak and preempt delta."""

    def __init__(self, vllm_base_url, timeout, interval=0.5):
        super().__init__(daemon=True, name="metrics-poller")
        self.vllm_base_url = vllm_base_url
        self.timeout = timeout
        self.interval = interval
        self.kv_peak = None
        self.waiting_peak = None
        self.preempt_first = None
        self.preempt_last = None
        self.prefill_time_first = None
        self.prefill_time_last = None
        self.prompt_tokens_first = None
        self.prompt_tokens_last = None
        self.samples = 0
        self._stop_event = threading.Event()

    def _sample(self):
        text, _err = fetch_metrics(self.vllm_base_url, self.timeout)
        if not text:
            return
        self.samples += 1
        kv = parse_gauge_max(text, KV_GAUGES)
        if kv is not None:
            self.kv_peak = kv if self.kv_peak is None else max(self.kv_peak, kv)
        waiting = parse_gauge_max(text, WAITING_GAUGES)
        if waiting is not None:
            self.waiting_peak = (waiting if self.waiting_peak is None
                                 else max(self.waiting_peak, waiting))
        preempt = parse_counter_sum(text, PREEMPT_COUNTERS)
        if preempt is not None:
            if self.preempt_first is None:
                self.preempt_first = preempt
            self.preempt_last = preempt
        ptime = parse_counter_sum(text, PREFILL_TIME_SUM)
        if ptime is not None:
            if self.prefill_time_first is None:
                self.prefill_time_first = ptime
            self.prefill_time_last = ptime
        ptok = parse_counter_sum(text, PROMPT_TOKENS_SUM)
        if ptok is not None:
            if self.prompt_tokens_first is None:
                self.prompt_tokens_first = ptok
            self.prompt_tokens_last = ptok

    def run(self):
        self._sample()  # baseline snapshot
        while not self._stop_event.is_set():
            self._stop_event.wait(self.interval)
            if self._stop_event.is_set():
                break
            self._sample()

    def stop(self):
        self._stop_event.set()

    def preempt_delta(self):
        if self.preempt_first is None or self.preempt_last is None:
            return None
        return self.preempt_last - self.preempt_first

    def prefill_tok_s(self):
        if (self.prefill_time_first is None or self.prefill_time_last is None
                or self.prompt_tokens_first is None
                or self.prompt_tokens_last is None):
            return None
        dt = self.prefill_time_last - self.prefill_time_first
        dtok = self.prompt_tokens_last - self.prompt_tokens_first
        if dt <= 0 or dtok <= 0:
            return None
        return dtok / dt


class GpuSampler(threading.Thread):
    """1 Hz read-only nvidia-smi sampler that writes a fixed-header CSV."""

    def __init__(self, csv_path, interval=1.0, enabled=True):
        super().__init__(daemon=True, name="gpu-sampler")
        self.csv_path = csv_path
        self.interval = interval
        self.enabled = enabled
        self.sampled = False
        self.rows = 0
        self.free_min = None
        self.error = None
        self._stop_event = threading.Event()
        self._lock = threading.Lock()

    def _query(self):
        command = ["nvidia-smi", "--query-gpu=" + NVIDIA_QUERY,
                   "--format=csv,noheader,nounits"]
        proc = subprocess.run(command, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=15)
        if proc.returncode != 0:
            raise RuntimeError((proc.stderr or "nvidia-smi failed").strip()[:200])
        return proc.stdout

    def _parse_line(self, line):
        parts = [part.strip() for part in line.split(",")]
        if len(parts) < len(NVIDIA_HEADER):
            return None
        # Replace the throttle-reason commas that slipped in, if any, by
        # joining the tail back into the last column.
        if len(parts) > len(NVIDIA_HEADER):
            parts = parts[:len(NVIDIA_HEADER) - 1] + [
                ";".join(parts[len(NVIDIA_HEADER) - 1:])]
        try:
            free = float(parts[5])
        except ValueError:
            free = None
        return parts, free

    def run(self):
        if not self.enabled:
            self.error = "disabled"
            return
        try:
            self._query()
        except Exception as exc:  # noqa: BLE001 - surface as a recorded error
            self.error = "nvidia-smi unavailable: %s" % (exc,)
            return
        self.sampled = True
        append = os.path.exists(self.csv_path) and os.path.getsize(self.csv_path) > 0
        with open(self.csv_path, "a" if append else "w", encoding="utf-8", newline="\n") as fh:
            writer = csv.writer(fh)
            if not append:
                writer.writerow(NVIDIA_HEADER)
            while not self._stop_event.is_set():
                try:
                    out = self._query()
                except Exception as exc:  # noqa: BLE001
                    self.error = "query failed: %s" % (exc,)
                    break
                for line in out.splitlines():
                    if not line.strip():
                        continue
                    parsed = self._parse_line(line)
                    if not parsed:
                        continue
                    parts, free = parsed
                    writer.writerow(parts)
                    with self._lock:
                        self.rows += 1
                        if free is not None:
                            self.free_min = (free if self.free_min is None
                                             else min(self.free_min, free))
                fh.flush()
                self._stop_event.wait(self.interval)

    def stop(self):
        self._stop_event.set()

    def free_now(self):
        if not self.sampled:
            return None
        try:
            out = self._query()
        except Exception:  # noqa: BLE001
            return None
        best = None
        for line in out.splitlines():
            parsed = self._parse_line(line)
            if parsed and parsed[1] is not None:
                best = parsed[1] if best is None else min(best, parsed[1])
        return best


# ---------------------------------------------------------------------------
# Streaming request
# ---------------------------------------------------------------------------
def count_tokens(chunk):
    choices = chunk.get("choices")
    if not isinstance(choices, list) or not choices:
        return 0
    first = choices[0]
    if not isinstance(first, dict):
        return 0
    delta = first.get("delta") or {}
    if not isinstance(delta, dict):
        return 0
    for key in ("content", "reasoning_content", "reasoning"):
        value = delta.get(key)
        if isinstance(value, str) and value:
            return 1
    return 0


def finish_reason_of(chunk):
    choices = chunk.get("choices")
    if isinstance(choices, list) and choices and isinstance(choices[0], dict):
        return choices[0].get("finish_reason")
    return None


def run_stream(index, args, prompt, prompt_tokens, results, trace=None):
    record = {
        "index": index,
        "ok": False,
        "status": None,
        "error": None,
        "prompt_tokens": prompt_tokens,
        "output_tokens": 0,
        "ttft_ms": None,
        "e2e_ms": None,
        "itl_ms": [],
        "tok_per_s": None,
        "finish_reason": None,
        "stream_chunks": 0,
        "first_token_at": None,
        "last_token_at": None,
    }
    url = args.base_url.rstrip("/") + "/chat/completions"
    payload = {
        "model": args.model,
        "stream": True,
        "max_tokens": args.max_tokens,
        "messages": [{"role": "user", "content": prompt}],
    }
    if getattr(args, "ignore_eos", False):
        payload["ignore_eos"] = True
    body = json.dumps(payload).encode("utf-8")
    headers = _headers(args.api_key)
    headers["Accept"] = "text/event-stream"
    request = urllib.request.Request(url, data=body, headers=headers, method="POST")

    start = None
    first = None
    last = None
    try:
        start = time.perf_counter()
        with urllib.request.urlopen(request, timeout=args.timeout) as response:
            record["status"] = getattr(response, "status", 200)
            if record["status"] != 200:
                record["error"] = "HTTP %s" % record["status"]
            else:
                while True:
                    raw = response.readline()
                    if not raw:
                        break
                    line = raw.decode("utf-8", "replace").strip()
                    if not line.startswith("data:"):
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
                    record["stream_chunks"] += 1
                    fr = finish_reason_of(chunk)
                    if fr:
                        record["finish_reason"] = fr
                    here = count_tokens(chunk)
                    if not here:
                        continue
                    now = time.perf_counter()
                    if first is None:
                        first = now
                        record["first_token_at"] = utc_now()
                    elif last is not None:
                        record["itl_ms"].append((now - last) * 1000.0)
                    record["output_tokens"] += 1
                    last = now
                    record["last_token_at"] = utc_now()
                    if trace is not None:
                        trace.append({
                            "t_ms": (now - start) * 1000.0,
                            "index": index,
                            "delta_content": "tok",
                            "finish_reason": fr,
                        })
        end = time.perf_counter()
        record["e2e_ms"] = (end - start) * 1000.0
        if first is not None:
            record["ttft_ms"] = (first - start) * 1000.0
        if record["error"] is None:
            if record["output_tokens"] > 0:
                record["ok"] = True
            else:
                record["error"] = "stream produced no tokens"
        if record["ok"] and start is not None and end > start:
            record["tok_per_s"] = record["output_tokens"] / (end - start)
    except urllib.error.HTTPError as exc:
        record["status"] = exc.code
        record["error"] = "HTTP %s" % exc.code
        record["e2e_ms"] = (time.perf_counter() - start) * 1000.0 if start else None
    except urllib.error.URLError as exc:
        record["error"] = "connection error: %s" % (exc.reason,)
        record["e2e_ms"] = (time.perf_counter() - start) * 1000.0 if start else None
    except (OSError, ValueError) as exc:
        record["error"] = "connection error: %s" % (exc,)
        record["e2e_ms"] = (time.perf_counter() - start) * 1000.0 if start else None
    subject = prompt_tokens
    if record["ok"] and record["ttft_ms"] and subject:
        record["prefill_tok_s_client"] = subject / (record["ttft_ms"] / 1000.0)
    results[index] = record


# ---------------------------------------------------------------------------
# One cell (a set of reps at one prompt mode / cache state)
# ---------------------------------------------------------------------------
def run_rep(rep_index, args, prefix_text, prefix_tokens, mode, cold, trace):
    rep_trace = [] if trace is not None else None
    results = [None] * args.streams
    threads = []
    for index in range(args.streams):
        nonce = "%s-r%d-s%d" % (secrets.token_hex(4), rep_index, index)
        if mode == "shared":
            prompt = build_request_prompt(prefix_text, nonce)
            prompt_tokens = prefix_tokens
        else:
            target_u = max(32, int(args.prompt_tokens - args.unique_overhead))
            head = "uniq-" + secrets.token_hex(10)
            body = head + " the" * max(0, target_u)
            cnt = tokenize_count(
                args.vllm_base_url, args.model,
                build_request_prompt(body, nonce), args.timeout)
            for _ in range(3):
                if cnt is None or cnt == target_u:
                    break
                delta = cnt - target_u
                if delta > 0:
                    body = body[:-4 * delta]
                else:
                    body = body + " the" * (-delta)
                cnt = tokenize_count(
                    args.vllm_base_url, args.model,
                    build_request_prompt(body, nonce), args.timeout)
            prompt = build_request_prompt(body, nonce)
            prompt_tokens = tokenize_count(
                args.vllm_base_url, args.model, prompt, args.timeout)
            if prompt_tokens is not None:
                prompt_tokens = prompt_tokens + int(round(args.unique_overhead))
        thread = threading.Thread(
            target=run_stream,
            args=(index, args, prompt, prompt_tokens, results, rep_trace),
            name="stream-%d" % index,
            daemon=True,
        )
        threads.append(thread)

    poller = MetricsPoller(args.vllm_base_url, args.timeout)
    poller.start()
    gpu = None
    if args.gpu_csv_path:
        gpu = GpuSampler(args.gpu_csv_path, enabled=not args.no_gpu)
        gpu.start()

    wall_start = time.perf_counter()
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    wall = time.perf_counter() - wall_start

    poller.stop()
    poller.join(timeout=5.0)
    if gpu is not None:
        gpu.stop()
        gpu.join(timeout=5.0)

    records = [r if r is not None else {
        "index": i, "ok": False, "status": None,
        "error": "thread did not return", "prompt_tokens": None,
        "output_tokens": 0, "ttft_ms": None, "e2e_ms": None,
        "itl_ms": [], "tok_per_s": None, "finish_reason": None,
        "stream_chunks": 0, "first_token_at": None, "last_token_at": None,
    } for i, r in enumerate(results)]

    summary = summarize_rep(records, poller, gpu, wall, args, prefix_tokens)
    summary["rep"] = rep_index
    summary["cold"] = cold
    summary["cache_state"] = "cold" if cold else "warm"
    summary["prompt_mode"] = mode
    summary["wall_s"] = wall
    if gpu is not None:
        summary["vram_free_min_mib"] = gpu.free_min
    else:
        summary["vram_free_min_mib"] = None
    d01 = evaluate_d01(summary, records)
    summary["d01"] = d01
    if rep_trace is not None:
        summary["trace"] = rep_trace
    return records, summary


def summarize_rep(records, poller, gpu, wall, args, prefix_tokens):
    ok = [r for r in records if r["ok"]]
    failed = [r for r in records if not r["ok"]]
    ttfts = [r["ttft_ms"] for r in ok if r["ttft_ms"] is not None]
    intervals = []
    for r in records:
        if r["ok"]:
            intervals.extend(r["itl_ms"])
    rates = [r["tok_per_s"] for r in ok if r["tok_per_s"] is not None]
    total_tokens = sum(r["output_tokens"] for r in ok)
    out_tokens = [r["output_tokens"] for r in ok]
    prompt_tokens = [r["prompt_tokens"] for r in records
                     if r.get("prompt_tokens")]
    finish_counts = {}
    for r in records:
        key = r.get("finish_reason") or "none"
        finish_counts[key] = finish_counts.get(key, 0) + 1

    metric_prefill = poller.prefill_tok_s() if poller else None
    client_prefill = [r.get("prefill_tok_s_client") for r in ok
                      if r.get("prefill_tok_s_client")]
    prefill_tok_s = metric_prefill
    if prefill_tok_s is None and client_prefill:
        prefill_tok_s = percentile(client_prefill, 50)

    summary = {
        "streams": args.streams,
        "success": len(ok),
        "failed": len(failed),
        "success_rate": (len(ok) / float(args.streams)) if args.streams else None,
        "prompt_tokens_nominal": args.prompt_tokens,
        "prompt_prefix_tokens_actual": prefix_tokens,
        "prompt_tokens_p50": percentile(prompt_tokens, 50),
        "output_tokens_p50": percentile(out_tokens, 50),
        "output_tokens_p95": percentile(out_tokens, 95),
        "ttft_ms_p50": percentile(ttfts, 50),
        "ttft_ms_p95": percentile(ttfts, 95),
        "ttft_ms_min": min(ttfts) if ttfts else None,
        "ttft_ms_max": max(ttfts) if ttfts else None,
        "itl_ms_p50": percentile(intervals, 50),
        "itl_ms_p95": percentile(intervals, 95),
        "tok_per_s_stream_min": min(rates) if rates else None,
        "tok_per_s_stream_max": max(rates) if rates else None,
        "tok_per_s_total": (total_tokens / wall) if wall > 0 else None,
        "prefill_tok_s": prefill_tok_s,
        "prefill_tok_s_source": ("metrics" if metric_prefill is not None
                                 else ("client" if prefill_tok_s is not None
                                       else None)),
        "queue_ms_p95": None,
        "kv_cache_usage_peak": poller.kv_peak if poller else None,
        "waiting_max": poller.waiting_peak if poller else None,
        "preempt_count": poller.preempt_delta() if poller else None,
        "vram_free_after_mib": gpu.free_now() if gpu else None,
        "finish_reason_counts": finish_counts,
        "http_5xx": sum(1 for r in records
                        if isinstance(r.get("status"), int) and r["status"] >= 500),
        "connection_errors": sum(1 for r in records if r.get("error")
                                 and str(r["error"]).startswith("connection")),
    }
    # Queue p95 from the histogram is cheap to add when metrics were sampled.
    if poller is not None:
        text, _err = fetch_metrics(args.vllm_base_url, args.timeout)
        q = histogram_p95(text, QUEUE_TIME_HIST)
        summary["queue_ms_p95"] = q * 1000.0 if q is not None else None
    return summary


def evaluate_d01(summary, records):
    ok = [r for r in records if r["ok"]]
    out_tokens = [r["output_tokens"] for r in ok]
    checks = {
        "concurrency": {
            "value": summary["streams"],
            "threshold": D01["streams"],
            "pass": summary["streams"] >= D01["streams"],
        },
        "prompt_tokens": {
            "value": summary.get("prompt_tokens_p50"),
            "threshold": D01["prompt_tokens"],
            "pass": summary.get("prompt_tokens_p50") is not None
            and summary["prompt_tokens_p50"] >= D01["prompt_tokens"] * 0.95,
        },
        "output_tokens": {
            "value": percentile(out_tokens, 95),
            "threshold": D01["output_tokens"],
            "pass": percentile(out_tokens, 95) is not None
            and percentile(out_tokens, 95) >= D01["output_tokens"] * 0.95,
        },
        "success": {
            "value": summary["success_rate"],
            "threshold": 1.0,
            "pass": summary["success_rate"] is not None
            and summary["success_rate"] >= 0.999,
        },
        "ttft_p95": {
            "value": summary.get("ttft_ms_p95"),
            "threshold": D01["ttft_ms_p95"],
            "pass": summary.get("ttft_ms_p95") is not None
            and summary["ttft_ms_p95"] <= D01["ttft_ms_p95"],
        },
        "free_mib": {
            "value": summary.get("vram_free_min_mib"),
            "threshold": D01["free_mib"],
            "pass": summary.get("vram_free_min_mib") is not None
            and summary["vram_free_min_mib"] >= D01["free_mib"],
        },
    }
    overall = all(item["pass"] for item in checks.values())
    return {"overall": overall, "checks": checks}


def aggregate(runs):
    if not runs:
        return {}
    def collect(key):
        return [r[key] for r in runs if r.get(key) is not None]
    ttft95 = collect("ttft_ms_p95")
    itl95 = collect("itl_ms_p95")
    totals = collect("tok_per_s_total")
    prefill = collect("prefill_tok_s")
    kv = collect("kv_cache_usage_peak")
    wait = collect("waiting_max")
    preempt = collect("preempt_count")
    free = collect("vram_free_min_mib")
    streams_total = sum(r["streams"] for r in runs)
    success_total = sum(r["success"] for r in runs)
    return {
        "reps": len(runs),
        "streams_total": streams_total,
        "success_total": success_total,
        "failed_total": streams_total - success_total,
        "success_rate": (success_total / float(streams_total)) if streams_total else None,
        "ttft_ms_p95_min": min(ttft95) if ttft95 else None,
        "ttft_ms_p95_max": max(ttft95) if ttft95 else None,
        "itl_ms_p95_min": min(itl95) if itl95 else None,
        "itl_ms_p95_max": max(itl95) if itl95 else None,
        "tok_per_s_total_min": min(totals) if totals else None,
        "tok_per_s_total_max": max(totals) if totals else None,
        "prefill_tok_s_min": min(prefill) if prefill else None,
        "prefill_tok_s_max": max(prefill) if prefill else None,
        "kv_cache_usage_peak_max": max(kv) if kv else None,
        "waiting_max_peak": max(wait) if wait else None,
        "preempt_count_max": max(preempt) if preempt else None,
        "vram_free_min_mib": min(free) if free else None,
        "d01_all_reps_pass": all(r.get("d01", {}).get("overall") for r in runs),
        "valid_reps": sum(1 for r in runs
                          if r.get("failed", 1) == 0
                          and r.get("d01", {}).get("checks", {})
                             .get("ttft_p95", {}).get("value") is not None),
    }


# ---------------------------------------------------------------------------
# Output writers
# ---------------------------------------------------------------------------
REQUEST_CSV_HEADER = [
    "rep", "index", "ok", "status", "prompt_tokens", "output_tokens",
    "ttft_ms", "e2e_ms", "itl_p50_ms", "itl_p95_ms", "tok_per_s",
    "prefill_tok_s_client", "finish_reason", "error",
]
SUMMARY_CSV_HEADER = [
    "rep", "cold", "cache_state", "prompt_mode", "streams", "success", "failed",
    "ttft_ms_p50", "ttft_ms_p95", "itl_ms_p50", "itl_ms_p95",
    "tok_per_s_total", "prefill_tok_s", "kv_cache_usage_peak", "waiting_max",
    "preempt_count", "vram_free_min_mib", "vram_free_after_mib",
    "d01_overall",
]


def write_outputs(payload, out_dir, label):
    os.makedirs(out_dir, exist_ok=True)
    json_path = os.path.join(out_dir, "%s.json" % label)
    requests_path = os.path.join(out_dir, "%s-requests.csv" % label)
    summary_path = os.path.join(out_dir, "%s-summary.csv" % label)
    stream_path = os.path.join(out_dir, "%s-stream.jsonl" % label)

    with open(json_path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=2)
        fh.write("\n")

    with open(requests_path, "w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(REQUEST_CSV_HEADER)
        for run in payload["runs"]:
            for req in run["requests"]:
                writer.writerow([
                    run["rep"], req["index"], req["ok"], req["status"],
                    req["prompt_tokens"], req["output_tokens"],
                    req["ttft_ms"], req["e2e_ms"],
                    percentile(req["itl_ms"], 50), percentile(req["itl_ms"], 95),
                    req["tok_per_s"], req.get("prefill_tok_s_client"),
                    req["finish_reason"], req["error"],
                ])

    with open(summary_path, "w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(SUMMARY_CSV_HEADER)
        for run in payload["runs"]:
            writer.writerow([
                run["rep"], run["cold"], run["cache_state"], run["prompt_mode"],
                run["streams"], run["success"], run["failed"],
                run["ttft_ms_p50"], run["ttft_ms_p95"],
                run["itl_ms_p50"], run["itl_ms_p95"],
                run["tok_per_s_total"], run["prefill_tok_s"],
                run["kv_cache_usage_peak"], run["waiting_max"],
                run["preempt_count"], run["vram_free_min_mib"],
                run["vram_free_after_mib"], run["d01"]["overall"],
            ])

    if payload.get("trace_enabled"):
        with open(stream_path, "w", encoding="utf-8", newline="\n") as fh:
            for run in payload["runs"]:
                for item in run.get("trace", []):
                    item = dict(item)
                    item["rep"] = run["rep"]
                    fh.write(json.dumps(item, ensure_ascii=False) + "\n")
    return {
        "json": json_path,
        "requests_csv": requests_path,
        "summary_csv": summary_path,
        "stream_jsonl": stream_path if payload.get("trace_enabled") else None,
    }


# ---------------------------------------------------------------------------
# Cell driver
# ---------------------------------------------------------------------------
def execute_cell(args, label, mode, out_dir, cold_mode, gpu_csv_path=None):
    args.base_url = args.base_url.rstrip("/")
    args.vllm_base_url = args.vllm_base_url.rstrip("/")
    args.prompt_mode = mode
    args.gpu_csv_path = gpu_csv_path

    prefix_text, prefix_tokens = None, None
    if mode == "shared":
        prefix_text, prefix_tokens = calibrate_prefix(
            args.vllm_base_url, args.model,
            max(1, int(args.prompt_tokens - args.shared_overhead)), args.timeout)
        if prefix_tokens is not None:
            prefix_tokens = prefix_tokens + int(round(args.shared_overhead))
        print("prefix: target=%s recorded=%s" % (args.prompt_tokens, prefix_tokens))

    trace = [] if args.trace else None
    runs = []
    for rep in range(args.reps):
        cold = bool(cold_mode == "cold" and rep == 0)
        if cold and args.cold_reset == "docker-restart" and args.vllm_container:
            print("cold reset: docker restart %s" % args.vllm_container)
            try:
                subprocess.run(["docker", "restart", args.vllm_container],
                               capture_output=True, text=True, timeout=600)
                time.sleep(5)
            except Exception as exc:  # noqa: BLE001
                print("cold reset failed: %s" % exc)
        records, summary = run_rep(
            rep, args, prefix_text, prefix_tokens, mode, cold, trace)
        summary["requests"] = records
        runs.append(summary)
        print("rep %d/%d mode=%s %s: success=%d/%d ttft_p95=%s itl_p95=%s "
              "tok/s=%s prefill=%s kv=%s wait=%s preempt=%s free=%s"
              % (rep + 1, args.reps, mode, summary["cache_state"],
                 summary["success"], summary["streams"],
                 fmt(summary["ttft_ms_p95"]), fmt(summary["itl_ms_p95"]),
                 fmt(summary["tok_per_s_total"]), fmt(summary["prefill_tok_s"]),
                 fmt(summary["kv_cache_usage_peak"], 4),
                 fmt(summary["waiting_max"], 0),
                 fmt(summary["preempt_count"], 0),
                 fmt(summary["vram_free_min_mib"], 0)))

    payload = {
        "schema_version": "1.0",
        "tool": "bench_5x15k",
        "label": label,
        "timestamp": utc_now(),
        "command": " ".join(sys.argv),
        "script_path": os.path.abspath(__file__),
        "script_sha256": sha256_file(os.path.abspath(__file__)),
        "config": {
            "base_url": args.base_url,
            "vllm_base_url": args.vllm_base_url,
            "model": args.model,
            "streams": args.streams,
            "prompt_tokens_nominal": args.prompt_tokens,
            "prompt_prefix_tokens_actual": prefix_tokens,
            "max_tokens": args.max_tokens,
            "reps": args.reps,
            "prompt_mode": mode,
            "cold_mode": cold_mode,
            "cold_reset": args.cold_reset,
            "timeout_s": args.timeout,
            "trace_enabled": bool(args.trace),
            "gpu_sampling": not args.no_gpu,
        },
        "runs": runs,
        "aggregate": aggregate(runs),
        "d01_thresholds": D01,
    }
    if trace is not None:
        payload["trace_enabled"] = True
    artifacts = write_outputs(payload, out_dir, label)
    artifacts["nvidia_smi_csv"] = gpu_csv_path if gpu_csv_path and os.path.exists(gpu_csv_path) else None
    payload["artifacts"] = artifacts
    # Rewrite the JSON now that artifacts are known.
    with open(artifacts["json"], "w", encoding="utf-8", newline="\n") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    return payload


def fmt(value, digits=2):
    if value is None:
        return "n/a"
    return ("%." + str(digits) + "f") % value


# ---------------------------------------------------------------------------
# In-process mock server for --selftest
# ---------------------------------------------------------------------------
class MockConfig:
    def __init__(self, first_token_s=0.05, itl_s=0.005, tokens=20):
        self.first_token_s = first_token_s
        self.itl_s = itl_s
        self.tokens = tokens
        self.model = "local-7b"
        self.state_lock = threading.Lock()
        self.requests = 0
        self.preempt = 0
        self.kv = 0.10

    def account_request(self):
        with self.state_lock:
            self.requests += 1
            # Make gauges move so peak/delta parsing is exercised.
            self.kv = min(0.99, 0.10 + 0.02 * self.requests)
            # One preemption per request proves counter-delta detection.
            self.preempt += 1
            return self.requests

    def metrics_text(self):
        with self.state_lock:
            req = self.requests
            kv = self.kv
            preempt = self.preempt
        waiting = 2 if req else 0
        return (
            "# HELP vllm:kv_cache_usage_perc mock\n"
            "vllm:kv_cache_usage_perc %0.4f\n"
            "vllm:num_requests_waiting %d\n"
            "vllm:num_preemptions_total %d\n"
            "vllm:request_prefill_time_seconds_sum %0.4f\n"
            "vllm:request_prompt_tokens_sum %d\n"
            "vllm:prefix_cache_hits_total %d\n"
            "vllm:prefix_cache_queries_total %d\n"
            'vllm:request_queue_time_seconds_bucket{le="0.01"} %d\n'
            'vllm:request_queue_time_seconds_bucket{le="0.05"} %d\n'
            'vllm:request_queue_time_seconds_bucket{le="0.10"} %d\n'
            'vllm:request_queue_time_seconds_bucket{le="+Inf"} %d\n'
            % (kv, waiting, preempt,
               req * 0.25, req * 15360,
               req * 100, req * 200,
               max(0, req - 1), max(0, req - 1), req, req)
        )


class MockHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.0"
    disable_nagle_algorithm = True
    cfg = None  # bound below

    def log_message(self, fmt, *args):  # noqa: A003
        return

    def _json(self, status, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(body)
        self.wfile.flush()

    def do_GET(self):  # noqa: N802
        path = self.path.split("?", 1)[0].rstrip("/")
        if path in ("/health", "/healthz"):
            self._json(200, {"status": "ok"})
            return
        if path == "/metrics":
            body = self.cfg.metrics_text().encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; version=0.0.4")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Connection", "close")
            self.end_headers()
            self.wfile.write(body)
            self.wfile.flush()
            return
        if path.endswith("/v1/models"):
            self._json(200, {"object": "list", "data": [
                {"id": self.cfg.model, "object": "model", "owned_by": "mock"}]})
            return
        self._json(404, {"error": {"message": "not found"}})

    def do_POST(self):  # noqa: N802
        path = self.path.split("?", 1)[0].rstrip("/")
        try:
            length = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            length = 0
        raw = self.rfile.read(length) if length > 0 else b"{}"
        try:
            payload = json.loads(raw.decode("utf-8") or "{}")
        except (ValueError, UnicodeDecodeError):
            payload = {}
        if path.endswith("/tokenize"):
            text = payload.get("prompt") or ""
            self._json(200, {"count": max(1, len(text) // 4)})
            return
        if path.endswith("/chat/completions"):
            if payload.get("stream"):
                self._stream(payload)
            else:
                self._json(200, {
                    "id": "chatcmpl-mock",
                    "object": "chat.completion",
                    "created": int(time.time()),
                    "model": self.cfg.model,
                    "choices": [{"index": 0, "finish_reason": "stop",
                                 "message": {"role": "assistant",
                                             "content": "tok"}}],
                    "usage": {"prompt_tokens": 0,
                              "completion_tokens": self.cfg.tokens,
                              "total_tokens": self.cfg.tokens},
                })
            return
        self._json(404, {"error": {"message": "not found"}})

    def _chunk(self, finish_reason=None):
        delta = {} if finish_reason else {"content": "tok"}
        obj = {
            "id": "chatcmpl-mock",
            "object": "chat.completion.chunk",
            "created": int(time.time()),
            "model": self.cfg.model,
            "choices": [{"index": 0, "delta": delta,
                         "finish_reason": finish_reason}],
        }
        return b"data: " + json.dumps(obj).encode("utf-8") + b"\n\n"

    def _stream(self, payload):
        self.cfg.account_request()
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Connection", "close")
        self.end_headers()
        count = min(int(payload.get("max_tokens") or self.cfg.tokens),
                    self.cfg.tokens)
        t0 = time.perf_counter()
        for index in range(count):
            deadline = t0 + self.cfg.first_token_s + index * self.cfg.itl_s
            remaining = deadline - time.perf_counter()
            if remaining > 0:
                time.sleep(remaining)
            self.wfile.write(self._chunk())
            self.wfile.flush()
        self.wfile.write(self._chunk(finish_reason="stop"))
        self.wfile.flush()
        self.wfile.write(b"data: [DONE]\n\n")
        self.wfile.flush()


class MockServer:
    def __init__(self, cfg):
        self.cfg = cfg
        self._httpd = None
        self._thread = None
        self.port = 0

    def __enter__(self):
        handler = type("_BoundMockHandler", (MockHandler,), {"cfg": self.cfg})
        self._httpd = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        self._httpd.daemon_threads = True
        self.port = self._httpd.server_address[1]
        self._thread = threading.Thread(
            target=self._httpd.serve_forever,
            kwargs={"poll_interval": 0.02}, daemon=True)
        self._thread.start()
        return self

    def __exit__(self, exc_type, exc, tb):
        if self._httpd is not None:
            self._httpd.shutdown()
            self._httpd.server_close()
        if self._thread is not None:
            self._thread.join(timeout=5)

    @property
    def base_url(self):
        return "http://127.0.0.1:%d/v1" % self.port

    @property
    def root_url(self):
        return "http://127.0.0.1:%d" % self.port


def run_selftest(args):
    """Tiny shared- and unique-prefix cell against the in-process mock."""
    out_dir = args.out_dir
    os.makedirs(out_dir, exist_ok=True)
    failures = []

    def check(name, passed, detail):
        print("%-46s %s  %s" % (name, "OK  " if passed else "FAIL", detail))
        if not passed:
            failures.append("%s (%s)" % (name, detail))

    cfg = MockConfig(first_token_s=0.05, itl_s=0.004, tokens=20)
    with MockServer(cfg) as server:
        time.sleep(0.1)
        selftest_args = argparse.Namespace(**vars(args))
        selftest_args.base_url = server.base_url
        selftest_args.vllm_base_url = server.root_url
        selftest_args.model = cfg.model
        selftest_args.streams = 2
        selftest_args.prompt_tokens = 64
        selftest_args.max_tokens = 20
        selftest_args.reps = 2
        selftest_args.timeout = 30.0
        selftest_args.api_key = None
        selftest_args.trace = True
        selftest_args.cold_reset = "none"
        selftest_args.vllm_container = None

        payloads = {}
        for mode in ("shared", "unique"):
            gpu_csv = os.path.join(out_dir, "nvidia-smi.csv")
            label = "selftest-%s" % mode
            print("\n--- selftest cell: %s ---" % mode)
            payloads[mode] = execute_cell(
                selftest_args, label, mode, out_dir,
                cold_mode="cold", gpu_csv_path=gpu_csv)

    # ---- validate shared-prefix cell ----
    for mode, payload in payloads.items():
        runs = payload["runs"]
        reqs = [r for run in runs for r in run["requests"]]
        ok_reqs = [r for r in reqs if r["ok"]]
        check("%s: json has schema_version" % mode,
              payload.get("schema_version") == "1.0",
              "schema_version=%s" % payload.get("schema_version"))
        check("%s: reps recorded" % mode, len(runs) == 2, "reps=%d" % len(runs))
        check("%s: all streams succeeded" % mode,
              len(ok_reqs) == len(reqs) and len(reqs) == 4,
              "ok=%d/%d" % (len(ok_reqs), len(reqs)))
        check("%s: cold/warm labels present" % mode,
              runs[0]["cache_state"] == "cold" and runs[1]["cache_state"] == "warm",
              "states=%s" % [r["cache_state"] for r in runs])
        ttft = runs[0].get("ttft_ms_p95")
        check("%s: TTFT p95 in 40..400ms" % mode,
              ttft is not None and 40.0 <= ttft <= 400.0,
              "ttft_ms_p95=%s" % fmt(ttft))
        itl = runs[0].get("itl_ms_p95")
        check("%s: ITL p95 in 1..60ms" % mode,
              itl is not None and 1.0 <= itl <= 60.0,
              "itl_ms_p95=%s" % fmt(itl))
        check("%s: tok/s total > 0" % mode,
              (runs[0].get("tok_per_s_total") or 0) > 0,
              "tok/s=%s" % fmt(runs[0].get("tok_per_s_total")))
        check("%s: prefill tok/s > 0" % mode,
              (runs[0].get("prefill_tok_s") or 0) > 0,
              "prefill=%s source=%s" % (fmt(runs[0].get("prefill_tok_s")),
                                        runs[0].get("prefill_tok_s_source")))
        kv = runs[0].get("kv_cache_usage_peak")
        check("%s: KV peak in 0..1" % mode,
              kv is not None and 0.0 <= kv <= 1.0, "kv=%s" % fmt(kv, 4))
        check("%s: waiting_max >= 0" % mode,
              runs[0].get("waiting_max") is not None
              and runs[0]["waiting_max"] >= 0,
              "waiting=%s" % fmt(runs[0].get("waiting_max"), 0))
        check("%s: preempt delta >= 0" % mode,
              runs[0].get("preempt_count") is not None
              and runs[0]["preempt_count"] >= 0,
              "preempt=%s" % fmt(runs[0].get("preempt_count"), 0))
        check("%s: D01 block present" % mode,
              isinstance(runs[0].get("d01"), dict)
              and "checks" in runs[0]["d01"],
              "overall=%s" % runs[0].get("d01", {}).get("overall"))

        artifacts = payload.get("artifacts") or {}
        for key in ("json", "requests_csv", "summary_csv"):
            path = artifacts.get(key)
            check("%s: artifact %s exists" % (mode, key),
                  path and os.path.exists(path), "path=%s" % path)
        req_csv = artifacts.get("requests_csv")
        if req_csv and os.path.exists(req_csv):
            with open(req_csv, encoding="utf-8") as fh:
                rows = list(csv.reader(fh))
            check("%s: requests.csv rows" % mode, len(rows) == 5,
                  "rows=%d (header+4)" % len(rows))
        sum_csv = artifacts.get("summary_csv")
        if sum_csv and os.path.exists(sum_csv):
            with open(sum_csv, encoding="utf-8") as fh:
                rows = list(csv.reader(fh))
            check("%s: summary.csv rows" % mode, len(rows) == 3,
                  "rows=%d (header+2)" % len(rows))

    gpu_csv = os.path.join(out_dir, "nvidia-smi.csv")
    if os.path.exists(gpu_csv):
        with open(gpu_csv, encoding="utf-8") as fh:
            header = fh.readline().strip().split(",")
        check("nvidia-smi.csv header", header == NVIDIA_HEADER,
              "columns=%d" % len(header))
    else:
        check("nvidia-smi.csv header", True,
              "not sampled (nvidia-smi unavailable or disabled)")

    print("\nRESULT: %s (%d failure(s))" % ("OK" if not failures else "FAIL",
                                            len(failures)))
    for failure in failures:
        print("  - " + failure)
    return 0 if not failures else 1


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
def build_parser():
    parser = argparse.ArgumentParser(
        description="5x15K / 5-session benchmark harness (JSON + CSV).")
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL,
                        help="OpenAI-compatible chat base URL (default: %(default)s)")
    parser.add_argument("--vllm-base-url", default=DEFAULT_VLLM_BASE_URL,
                        help="vLLM root for /tokenize and /metrics "
                             "(default: %(default)s)")
    parser.add_argument("--model", default=DEFAULT_MODEL,
                        help="model name sent to the endpoint (default: %(default)s)")
    parser.add_argument("--api-key", default=None,
                        help="optional bearer token for a gateway; the backend "
                             "experiment server is keyless by design")
    parser.add_argument("--streams", type=int, default=DEFAULT_STREAMS,
                        help="concurrent streams (default: %(default)s)")
    parser.add_argument("--prompt-tokens", type=int, default=DEFAULT_PROMPT_TOKENS,
                        help="nominal prompt size in tokens (default: %(default)s)")
    parser.add_argument("--shared-overhead", type=float, default=23.0,
                        help="measured usage.prompt_tokens - /tokenize(prefix); "
                             "added back so recorded prompt matches server input")
    parser.add_argument("--unique-overhead", type=float, default=9.0,
                        help="measured usage.prompt_tokens - /tokenize(full prompt)")
    parser.add_argument("--max-tokens", type=int, default=DEFAULT_MAX_TOKENS,
                        help="max_tokens per response (default: %(default)s)")
    parser.add_argument("--reps", type=int, default=DEFAULT_REPS,
                        help="repetitions (default: %(default)s)")
    parser.add_argument("--prompt-mode", choices=("shared", "unique"),
                        default="shared",
                        help="shared or unique prefix layout (default: %(default)s)")
    parser.add_argument("--cold-mode", choices=("cold", "warm"), default="cold",
                        help="label rep 1 cold and the rest warm, or all warm")
    parser.add_argument("--cold-reset", choices=("none", "docker-restart"),
                        default="none",
                        help="how to actually clear the cache for the cold rep; "
                             "never touches production unless it names its container")
    parser.add_argument("--vllm-container", default=None,
                        help="container to restart for --cold-reset docker-restart")
    parser.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT,
                        help="socket timeout seconds (default: %(default)s)")
    parser.add_argument("--out-dir", default=".opencode/state/verifier-team-ornith15-iquest",
                        help="output directory for JSON/CSV (default: %(default)s)")
    parser.add_argument("--label", default=None,
                        help="cell label used in output filenames")
    parser.add_argument("--trace", action="store_true",
                        help="also write a per-chunk stream.jsonl trace")
    parser.add_argument("--ignore-eos", action="store_true",
                        help="send ignore_eos=true in the chat payload so the server keeps generating past EOS")
    parser.add_argument("--no-gpu", action="store_true",
                        help="disable nvidia-smi sampling")
    parser.add_argument("--selftest", action="store_true",
                        help="run the in-process mock smoke test and exit")
    return parser


def main(argv=None):
    force_utf8_stdio()
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.streams < 1:
        parser.error("--streams must be >= 1")
    if args.prompt_tokens < 1:
        parser.error("--prompt-tokens must be >= 1")
    if args.max_tokens < 1:
        parser.error("--max-tokens must be >= 1")
    if args.reps < 1:
        parser.error("--reps must be >= 1")
    if args.timeout <= 0:
        parser.error("--timeout must be positive")
    if "localhost" in args.base_url.lower() or "localhost" in args.vllm_base_url.lower():
        parser.error("use 127.0.0.1, not localhost (IPv6 fallback stalls)")

    if args.selftest:
        return run_selftest(args)

    label = args.label or ("cell-s%d-p%d-%s" % (
        args.streams, args.prompt_tokens, args.prompt_mode))
    gpu_csv = os.path.join(args.out_dir, "nvidia-smi.csv")
    payload = execute_cell(args, label, args.prompt_mode, args.out_dir,
                           args.cold_mode, gpu_csv)
    agg = payload["aggregate"]
    print("\naggregate: success=%d/%d ttft_p95=%s..%s itl_p95=%s..%s "
          "prefill=%s..%s kv=%s free=%s d01_all=%s"
          % (agg["success_total"], agg["streams_total"],
             fmt(agg["ttft_ms_p95_min"]), fmt(agg["ttft_ms_p95_max"]),
             fmt(agg["itl_ms_p95_min"]), fmt(agg["itl_ms_p95_max"]),
             fmt(agg["prefill_tok_s_min"]), fmt(agg["prefill_tok_s_max"]),
             fmt(agg["kv_cache_usage_peak_max"], 4),
             fmt(agg["vram_free_min_mib"], 0), agg["d01_all_reps_pass"]))
    print("artifacts: %s" % json.dumps(payload["artifacts"], ensure_ascii=False))
    return 0 if agg["failed_total"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
