#!/usr/bin/env python3
"""Stage 2 ID5 - history-compaction probe (host side, standard library only).

Purpose
  Before the real on/off matrix, confirm four facts against the live stack:
    1. a non-streaming chat completion returns a `usage` block (authoritative
       prompt_tokens, not chars/4);
    2. a streaming request with `stream_options.include_usage` delivers a final
       usage chunk through LiteLLM (so we can measure TTFT and prompt_tokens in
       one call);
    3. a 22-message conversation containing early assistant `tool_calls` and
       `tool` results is accepted, and (read from the litellm log) whether the
       HistoryCompactor callback fires on it;
    4. whether the served model accepts a needle-sized (~33k token) prompt.

Secrets
  The master/vLLM keys are loaded from infra/.env into os.environ only (the same
  pattern infra/scripts/phase2_check.py uses). No key is ever printed; only a
  boolean presence flag is emitted.

Usage
  python probe_comp.py --out docs/research/2026-12-bottleneck/data/stage2/compaction/probe.json
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
# docs/research/2026-12-bottleneck/data/stage2/compaction -> repo root
REPO_ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", "..", ".."))
INFRA_DIR = os.path.join(REPO_ROOT, "infra")
HARNESS_DIR = os.path.join(REPO_ROOT, ".opencode", "state", "agentic-r5", "harness")


def _read_env_file() -> dict:
    values: dict = {}
    try:
        with open(os.path.join(INFRA_DIR, ".env"), "r", encoding="utf-8") as fh:
            lines = fh.readlines()
    except OSError:
        return values
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        if key.startswith("export "):
            key = key[len("export "):].strip()
        if not key:
            continue
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
            value = value[1:-1]
        if value:
            values[key] = value
    return values


def _load_env() -> None:
    for key, value in _read_env_file().items():
        if key not in os.environ:
            os.environ[key] = value


_load_env()
LITELLM_PORT = os.environ.get("LITELLM_PORT") or "4000"
MODEL = os.environ.get("MODEL_NAME") or "local-7b"
BASE = "http://127.0.0.1:%s" % LITELLM_PORT
KEY = os.environ.get("LITELLM_MASTER_KEY") or ""


def post(path: str, payload: dict, stream: bool = False, timeout: int = 240):
    data = json.dumps(payload).encode()
    req = urllib.request.Request(BASE + path, data=data, method="POST")
    req.add_header("Content-Type", "application/json")
    if KEY:
        req.add_header("Authorization", "Bearer " + KEY)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            if not stream:
                return r.status, r.read().decode("utf-8", "replace")
            return r.status, "".join(raw.decode("utf-8", "replace") for raw in r)
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")[:800]
    except Exception as e:  # noqa: BLE001
        return None, "%s: %s" % (type(e).__name__, e)


def parse_stream(text: str):
    usage = None
    content = []
    finish = None
    nlines = 0
    first_token_ms = None
    t0 = time.perf_counter()
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("data:"):
            continue
        p = line[5:].strip()
        if p == "[DONE]":
            break
        try:
            o = json.loads(p)
        except Exception:  # noqa: BLE001
            continue
        nlines += 1
        if isinstance(o.get("usage"), dict):
            usage = o["usage"]
        for ch in o.get("choices") or []:
            d = ch.get("delta") or {}
            if d.get("content"):
                if first_token_ms is None:
                    first_token_ms = (time.perf_counter() - t0) * 1000.0
                content.append(d["content"])
            if ch.get("finish_reason"):
                finish = ch["finish_reason"]
    return usage, "".join(content)[:120], finish, nlines, first_token_ms


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(HERE, "probe.json"))
    args = ap.parse_args()

    out = {
        "schema": "stage2-compaction-probe/v1",
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "base": BASE,
        "model": MODEL,
        "key_present": bool(KEY),
        "command": " ".join([sys.executable] + sys.argv),
    }
    print("BASE", BASE, "MODEL", MODEL, "KEY", "SET" if KEY else "UNSET")

    st, body = post("/v1/chat/completions", {
        "model": MODEL,
        "messages": [{"role": "user", "content": "Reply with the single word: ok"}],
        "max_tokens": 8, "temperature": 0,
    })
    out["nonstream_status"] = st
    try:
        j = json.loads(body)
        out["nonstream_usage"] = j.get("usage")
        out["nonstream_content"] = (j["choices"][0]["message"]["content"] or "")[:40]
    except Exception:  # noqa: BLE001
        out["nonstream_body_head"] = body[:200]
    print("NONSTREAM status", st, "usage", out.get("nonstream_usage"))

    st, body = post("/v1/chat/completions", {
        "model": MODEL,
        "messages": [{"role": "user", "content": "Count 1 to 5 separated by commas."}],
        "max_tokens": 32, "temperature": 0, "stream": True,
        "stream_options": {"include_usage": True},
    }, stream=True)
    out["stream_status"] = st
    u, c, f, n, ttft = parse_stream(body) if st == 200 else (None, "", "", 0, None)
    out["stream_usage"] = u
    out["stream_finish"] = f
    out["stream_lines"] = n
    out["stream_ttft_ms"] = round(ttft, 2) if ttft is not None else None
    out["stream_content"] = c
    print("STREAM status", st, "usage", u, "finish", f, "lines", n, "ttft_ms", out["stream_ttft_ms"])

    msgs = [{"role": "system", "content": "You are an agent. Use tools when asked."}]
    for i in range(10):
        msgs.append({"role": "user", "content": "Step %d: call get_order for id %d." % (i, 1000 + i)})
        msgs.append({"role": "assistant", "content": None, "tool_calls": [
            {"id": "call_%d" % i, "type": "function",
             "function": {"name": "get_order", "arguments": json.dumps({"order_id": 1000 + i})}}
        ]})
        msgs.append({"role": "tool", "tool_call_id": "call_%d" % i,
                     "content": json.dumps({"order_id": 1000 + i, "status": "shipped"})})
    msgs.append({"role": "user", "content": "What is the status of order 1000? Reply with the status only."})
    out["msg22_n_messages"] = len(msgs)
    print("22MSG n_messages", len(msgs))
    st, body = post("/v1/chat/completions", {
        "model": MODEL, "messages": msgs, "max_tokens": 16, "temperature": 0,
    })
    out["msg22_status"] = st
    try:
        j = json.loads(body)
        out["msg22_usage"] = j.get("usage")
        out["msg22_content"] = (j["choices"][0]["message"]["content"] or "")[:80]
    except Exception:  # noqa: BLE001
        out["msg22_body_head"] = body[:300]
    print("22MSG status", st, "usage", out.get("msg22_usage"), "content", repr(out.get("msg22_content")))

    try:
        cfg = json.load(open(os.path.join(HARNESS_DIR, "items_needle.json"), encoding="utf-8"))
        unit = cfg["filler_unit"]
        tgt = cfg["target_chars"]
        filler = (unit * (int(tgt / len(unit)) + 1))[:tgt]
        it = cfg["items"][0]
        prompt = it["needle"] + "\n\n" + filler + "\n\nQuestion: " + it["question"]
        out["needle_chars"] = len(prompt)
        st, body = post("/v1/chat/completions", {
            "model": MODEL,
            "messages": [{"role": "system", "content": "Answer only."},
                         {"role": "user", "content": prompt}],
            "max_tokens": 16, "temperature": 0,
        })
        out["needle_status"] = st
        try:
            j = json.loads(body)
            out["needle_usage"] = j.get("usage")
            out["needle_content"] = (j["choices"][0]["message"]["content"] or "")[:60]
        except Exception:  # noqa: BLE001
            out["needle_body_head"] = body[:300]
        print("NEEDLE status", st, "usage", out.get("needle_usage"))
    except Exception as e:  # noqa: BLE001
        out["needle_error"] = "%s: %s" % (type(e).__name__, e)
        print("NEEDLE probe error", out["needle_error"])

    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print("WROTE", args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
