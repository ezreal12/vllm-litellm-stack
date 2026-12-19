#!/usr/bin/env python3
"""Native tool-call readiness probe for ID7 (Coder-3B), direct vLLM :18001.

Requested form (parent directive #223): the key is read from infra/.env
in-process via measure_5stream_v3._load_dotenv(), used in memory, and never
printed or written to the report. No docker exec / shell key extraction.

The probe body mirrors the existing r8 probe
`.opencode/state/agentic-r8/c01/tools/probe_native.py`:
  * GET /v1/models -> 200
  * plain chat completion -> 200
  * tools + tool_choice=auto request -> count/names of message.tool_calls.

Usage: python probe_native_coder3b.py <out.json> <vllm_port>
"""
import json
import os
import sys
import time
import urllib.request

_THIS = os.path.dirname(os.path.abspath(__file__))


def _repo_root(start):
    cur = start
    while cur and not os.path.isdir(os.path.join(cur, "infra", "scripts")):
        parent = os.path.dirname(cur)
        if parent == cur:
            break
        cur = parent
    return cur


sys.path.insert(0, os.path.join(_repo_root(_THIS), "infra", "scripts"))
import measure_5stream_v3 as m  # noqa: E402

MODEL = "local-coder3b"

TOOLS = [{
    "type": "function",
    "function": {
        "name": "get_weather",
        "description": "Return the current weather for a city.",
        "parameters": {
            "type": "object",
            "properties": {"city": {"type": "string"}},
            "required": ["city"],
        },
    },
}]


def post(url, payload, key, timeout=180):
    headers = {"Content-Type": "application/json", "Accept": "application/json"}
    if key:
        headers["Authorization"] = "Bearer " + key
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read()
    return resp.status, json.loads(raw.decode("utf-8")), round((time.time() - t0) * 1000.0, 1)


def get(url, key, timeout=60):
    headers = {"Accept": "application/json"}
    if key:
        headers["Authorization"] = "Bearer " + key
    req = urllib.request.Request(url, headers=headers, method="GET")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.status, json.loads(resp.read().decode("utf-8"))


def redact(text):
    if not text:
        return text
    text = str(text)
    for token in ("sk-",):
        if token in text:
            text = text.split(token)[0] + token + "***"
    return text[:300]


def probe_endpoint(label, base, key):
    report = {"label": label, "base_url": base}
    try:
        status, doc = get(base.rstrip("/") + "/models", key)
        report["models_status"] = status
        report["model_ids"] = [x.get("id") for x in doc.get("data", [])]
    except Exception as exc:  # noqa: BLE001
        report["models_error"] = redact("%s: %s" % (type(exc).__name__, exc))

    try:
        status, doc, ms = post(base.rstrip("/") + "/chat/completions", {
            "model": MODEL,
            "messages": [{"role": "user", "content": "reply with the single word: ok"}],
            "temperature": 0, "max_tokens": 8, "stream": False,
        }, key)
        msg = (doc.get("choices") or [{}])[0].get("message", {})
        report["chat_status"] = status
        report["chat_ms"] = ms
        report["chat_content_head"] = (msg.get("content") or "")[:60]
    except Exception as exc:  # noqa: BLE001
        report["chat_error"] = redact("%s: %s" % (type(exc).__name__, exc))

    try:
        status, doc, ms = post(base.rstrip("/") + "/chat/completions", {
            "model": MODEL,
            "messages": [
                {"role": "system", "content": "You are a tool-using assistant. Use the provided tools."},
                {"role": "user", "content": "What is the weather in Seoul? Use the get_weather tool."},
            ],
            "tools": TOOLS,
            "tool_choice": "auto",
            "temperature": 0,
            "seed": 1234,
            "max_tokens": 300,
            "stream": False,
        }, key)
        msg = (doc.get("choices") or [{}])[0].get("message", {})
        tcs = msg.get("tool_calls") if isinstance(msg, dict) else None
        report["tools_status"] = status
        report["tools_ms"] = ms
        report["tools_tool_calls"] = len(tcs) if isinstance(tcs, list) else 0
        report["tools_names"] = [((c or {}).get("function") or {}).get("name")
                                 for c in (tcs or []) if isinstance(c, dict)]
        report["tools_arguments"] = [((c or {}).get("function") or {}).get("arguments")
                                     for c in (tcs or []) if isinstance(c, dict)]
        report["tools_content_head"] = (msg.get("content") or "")[:120] if isinstance(msg, dict) else None
    except Exception as exc:  # noqa: BLE001
        report["tools_error"] = redact("%s: %s" % (type(exc).__name__, exc))

    report["ready"] = (report.get("models_status") == 200 and report.get("chat_status") == 200)
    return report


def main(path, vllm_port):
    key = (m._load_dotenv().get("VLLM_API_KEY") or "").strip()
    if not key:
        sys.stderr.write("error: VLLM_API_KEY not found in infra/.env\n")
        return 2
    direct = probe_endpoint("direct_vllm_coder3b",
                            "http://127.0.0.1:%s/v1" % vllm_port, key)
    report = {
        "checked_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "direct": direct,
        "direct_native_tools_ok": (direct.get("tools_tool_calls") or 0) > 0,
        "ready": bool(direct.get("ready")),
    }
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    print(json.dumps({
        "ready": report["ready"],
        "models_status": direct.get("models_status"),
        "chat_status": direct.get("chat_status"),
        "tool_calls": direct.get("tools_tool_calls"),
        "tool_names": direct.get("tools_names"),
        "tool_arguments": direct.get("tools_arguments"),
    }, ensure_ascii=False))
    return 0 if report["ready"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
