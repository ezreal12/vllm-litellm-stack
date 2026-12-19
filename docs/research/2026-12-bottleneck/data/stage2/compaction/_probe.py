#!/usr/bin/env python3
"""Container-side probe for Stage2 ID5 history compaction.

Checks, in order:
  1. non-stream chat completion + usage
  2. stream with stream_options.include_usage -> does a final usage chunk arrive?
  3. a 22-message conversation (tool_calls + tool results early) -> does the
     compaction callback fire? (proof line is read from the litellm log separately)
  4. needle-sized (~33k token) prompt -> does the served model accept it?

Reads LITELLM_MASTER_KEY from the container environment only. Never prints it.
"""
import json
import os
import sys
import urllib.error
import urllib.request

BASE = os.environ.get("PROBE_BASE", "http://127.0.0.1:4000")
KEY = os.environ.get("LITELLM_MASTER_KEY") or ""
MODEL = os.environ.get("PROBE_MODEL", "local-7b")


def post(path, payload, stream=False, timeout=240):
    data = json.dumps(payload).encode()
    req = urllib.request.Request(BASE + path, data=data, method="POST")
    req.add_header("Content-Type", "application/json")
    if KEY:
        req.add_header("Authorization", "Bearer " + KEY)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            if not stream:
                return r.status, r.read().decode("utf-8", "replace")
            return r.status, "".join(
                raw.decode("utf-8", "replace") for raw in r
            )
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")[:800]
    except Exception as e:  # noqa: BLE001
        return None, "%s: %s" % (type(e).__name__, e)


def parse_stream_usage(text):
    usage = None
    content = []
    finish = None
    nlines = 0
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
                content.append(d["content"])
            if ch.get("finish_reason"):
                finish = ch["finish_reason"]
    return usage, "".join(content)[:100], finish, nlines


def main():
    out = {"base": BASE, "model": MODEL, "key_present": bool(KEY)}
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
    u, c, f, n = parse_stream_usage(body) if st == 200 else (None, "", "", 0)
    out["stream_usage"] = u
    out["stream_finish"] = f
    out["stream_lines"] = n
    out["stream_content"] = c
    print("STREAM status", st, "usage", u, "finish", f, "lines", n)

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

    here = os.path.dirname(os.path.abspath(__file__))
    try:
        cfg = json.load(open(os.path.join(here, "items_needle.json"), encoding="utf-8"))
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

    with open("/tmp/probe_out.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print("WROTE /tmp/probe_out.json")


if __name__ == "__main__":
    main()
