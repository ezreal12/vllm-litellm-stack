#!/usr/bin/env python3
"""Native tool-call readiness probe for ID7 (Qwen3-4B), direct vLLM :18001.

The key is read from infra/.env in-process via measure_5stream_v3._load_dotenv(),
used in memory, and never printed or written to the report. No docker exec / no
shell key extraction.

Parser choice (checked, not assumed): the Qwen3-4B HF chat_template emits tool
calls as
    <tool_call>
    {"name": <function-name>, "arguments": <args-json-object>}
    </tool_call>
which is the Hermes format handled by vLLM 0.11.0's `hermes` parser. The
`qwen3_xml` parser expects <tool_call><function=...><parameter=...> XML and
`qwen3_coder` is the Qwen3-Coder format; neither matches Qwen3-4B.

Qwen3 defaults to thinking mode, and a long  thinking block can consume the
token budget before a tool call. Two tool modes are probed and both recorded:
  * thinking_default : no chat_template_kwargs (enable_thinking defaults true)
  * nothink_kwarg    : chat_template_kwargs={"enable_thinking": false}

Usage: python probe_native_qwen3_4b.py <out.json> <vllm_port>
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

MODEL = "local-qwen3-4b"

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


def post(url, payload, key, timeout=300):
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


def tools_call(base, key, label, chat_template_kwargs):
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": "You are a tool-using assistant. Use the provided tools."},
            {"role": "user", "content": "What is the weather in Seoul? Use the get_weather tool. /no_think"},
        ],
        "tools": TOOLS,
        "tool_choice": "auto",
        "temperature": 0,
        "seed": 1234,
        "max_tokens": 512,
        "stream": False,
    }
    if chat_template_kwargs is not None:
        payload["chat_template_kwargs"] = chat_template_kwargs
    rep = {"label": label}
    try:
        status, doc, ms = post(base.rstrip("/") + "/chat/completions", payload, key)
        msg = (doc.get("choices") or [{}])[0].get("message", {})
        tcs = msg.get("tool_calls") if isinstance(msg, dict) else None
        rep["status"] = status
        rep["ms"] = ms
        rep["tool_calls"] = len(tcs) if isinstance(tcs, list) else 0
        rep["names"] = [((c or {}).get("function") or {}).get("name")
                        for c in (tcs or []) if isinstance(c, dict)]
        rep["arguments"] = [((c or {}).get("function") or {}).get("arguments")
                            for c in (tcs or []) if isinstance(c, dict)]
        rep["content_head"] = (msg.get("content") or "")[:200] if isinstance(msg, dict) else None
        rep["reasoning_head"] = (msg.get("reasoning_content") or "")[:120] if isinstance(msg, dict) else None
    except Exception as exc:  # noqa: BLE001
        rep["error"] = redact("%s: %s" % (type(exc).__name__, exc))
    return rep


def main(path, vllm_port):
    key = (m._load_dotenv().get("VLLM_API_KEY") or "").strip()
    if not key:
        sys.stderr.write("error: VLLM_API_KEY not found in infra/.env\n")
        return 2
    base = "http://127.0.0.1:%s/v1" % vllm_port
    report = {
        "checked_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "base_url": base,
        "model": MODEL,
        "parser": "hermes",
    }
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
            "temperature": 0,
            "max_tokens": 32,
            "chat_template_kwargs": {"enable_thinking": False},
            "stream": False,
        }, key)
        msg = (doc.get("choices") or [{}])[0].get("message", {})
        report["chat_status"] = status
        report["chat_ms"] = ms
        report["chat_content_head"] = (msg.get("content") or "")[:60]
    except Exception as exc:  # noqa: BLE001
        report["chat_error"] = redact("%s: %s" % (type(exc).__name__, exc))

    report["tool_variants"] = [
        tools_call(base, key, "thinking_default", None),
        tools_call(base, key, "nothink_kwarg", {"enable_thinking": False}),
    ]
    report["native_tool_calls_max"] = max(
        (v.get("tool_calls") or 0) for v in report["tool_variants"])
    report["direct_native_tools_ok"] = report["native_tool_calls_max"] > 0
    report["ready"] = (report.get("models_status") == 200 and report.get("chat_status") == 200)

    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    print(json.dumps({
        "ready": report["ready"],
        "models_status": report.get("models_status"),
        "chat_status": report.get("chat_status"),
        "native_tool_calls_max": report["native_tool_calls_max"],
        "variants": [{"label": v.get("label"), "status": v.get("status"),
                      "tool_calls": v.get("tool_calls"), "names": v.get("names"),
                      "error": v.get("error")} for v in report["tool_variants"]],
    }, ensure_ascii=False))
    return 0 if report["ready"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
