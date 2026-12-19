"""Endpoint addressing probe for the APC run (SMOKE-ONLY helper, not ID4 data).

Compares 127.0.0.1 vs localhost for the LiteLLM gateway and for direct vLLM,
using the same streaming TTFT measurement. Secrets are read from infra/.env
through measure_5stream_v3's loader and never printed. Writes raw results to
endpoint-probe.json next to this file.
"""

import datetime
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = HERE
while REPO and not os.path.exists(os.path.join(REPO, "infra", "scripts", "measure_5stream_v3.py")):
    parent = os.path.dirname(REPO)
    if parent == REPO:
        break
    REPO = parent
sys.path.insert(0, os.path.join(REPO, "infra", "scripts"))

import measure_5stream_v3 as m  # noqa: E402  (reads ports/keys internally)


def gw_base(host):
    return "http://%s:%s/v1" % (host, m._env_value("LITELLM_PORT", "14000"))


def vllm_base(host):
    return "http://%s:%s/v1" % (host, m._env_value("VLLM_PORT", "8000"))


def stream_once(url, key, model, prompt, max_tokens=8, timeout=60):
    payload = {
        "model": model,
        "stream": True,
        "max_tokens": max_tokens,
        "messages": [{"role": "user", "content": prompt}],
    }
    body = json.dumps(payload).encode("utf-8")
    headers = {"Content-Type": "application/json", "Accept": "text/event-stream"}
    if key:
        headers["Authorization"] = "Bearer " + key
    request = urllib.request.Request(url, data=body, headers=headers, method="POST")
    started = time.perf_counter()
    first = None
    chunks = 0
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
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
                choices = chunk.get("choices") if isinstance(chunk, dict) else None
                if not choices:
                    continue
                delta = choices[0].get("delta") or {}
                if delta.get("content") or delta.get("reasoning_content"):
                    if first is None:
                        first = time.perf_counter()
                    chunks += 1
        end = time.perf_counter()
        return {
            "ok": chunks > 0,
            "ttft_ms": (first - started) * 1000.0 if first else None,
            "total_ms": (end - started) * 1000.0,
            "chunks": chunks,
            "error": None,
        }
    except urllib.error.HTTPError as exc:
        return {"ok": False, "ttft_ms": None,
                "total_ms": (time.perf_counter() - started) * 1000.0,
                "chunks": 0, "error": "HTTP %s" % exc.code}
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "ttft_ms": None,
                "total_ms": (time.perf_counter() - started) * 1000.0,
                "chunks": 0, "error": "%s: %s" % (type(exc).__name__, exc)}


def main():
    gw_key, _gw_name = m._default_api_key()
    vllm_key = (m._load_dotenv().get("VLLM_API_KEY") or "").strip() or gw_key
    model = "local-7b"
    prompt = "word " * 256

    targets = [
        ("gateway_127", gw_base("127.0.0.1"), gw_key),
        ("gateway_localhost", gw_base("localhost"), gw_key),
        ("vllm_127", vllm_base("127.0.0.1"), vllm_key),
        ("vllm_localhost", vllm_base("localhost"), vllm_key),
    ]
    results = []
    for label, base, key in targets:
        url = base.rstrip("/") + "/chat/completions"
        requests = []
        for i in range(2):
            outcome = stream_once(url, key, model, prompt + (" req=%d" % i))
            outcome["index"] = i
            requests.append(outcome)
            print("%s req%d ttft_ms=%s total_ms=%.1f ok=%s err=%s"
                  % (label, i, outcome["ttft_ms"], outcome["total_ms"],
                     outcome["ok"], outcome["error"]), flush=True)
        results.append({"label": label, "url": url, "requests": requests})

    payload = {
        "tool": "endpoint_probe",
        "timestamp": datetime.datetime.now().astimezone().isoformat(),
        "note": "streaming TTFT; two sequential requests per endpoint",
        "results": results,
    }
    out = os.path.join(HERE, "endpoint-probe.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=2)
    print("wrote", out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
