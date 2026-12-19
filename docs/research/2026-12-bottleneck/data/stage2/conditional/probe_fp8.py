"""ID8 probe: wait for an FP8-KV vLLM container, then run 3 short prompts.

Writes id8_outputs.json. Uses only stdlib urllib; no API key (probe container
was booted without --api-key). Never reads infra/.env.
"""
import json
import time
import urllib.error
import urllib.request
import uuid

BASE = "http://127.0.0.1:18001"
OUT = r"docs\research\2026-12-bottleneck\data\stage2\conditional\id8_outputs.json"

PROMPTS = [
    {"id": "p1", "prompt": "Reply with exactly one word: OK"},
    {"id": "p2", "prompt": "What is 2+2? Answer with only the number."},
    {"id": "p3", "prompt": "Name one primary color. One word only."},
]


def get(path, timeout=5):
    req = urllib.request.Request(BASE + path)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read()


def wait_health(deadline_s=420):
    start = time.time()
    last = "not-called"
    while time.time() - start < deadline_s:
        try:
            status, body = get("/health", timeout=3)
            last = f"status={status} body={body[:80]!r}"
            if status == 200:
                return True, round(time.time() - start, 2), last
        except Exception as exc:  # connection refused while starting
            last = f"{type(exc).__name__}: {exc}"
        time.sleep(3)
    return False, round(time.time() - start, 2), last


def chat(prompt, max_tokens=32):
    payload = {
        "model": "local-7b",
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": max_tokens,
        "temperature": 0,
    }
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        BASE + "/v1/chat/completions",
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            status = r.status
            body = r.read()
        elapsed = round(time.time() - t0, 3)
        parsed = json.loads(body)
        content = parsed["choices"][0]["message"].get("content") or ""
        usage = parsed.get("usage", {})
        return {
            "status": status,
            "latency_s": elapsed,
            "content": content,
            "content_repr": repr(content),
            "valid_utf8": True,
            "non_empty": bool(content.strip()),
            "usage": usage,
        }
    except urllib.error.HTTPError as exc:
        return {
            "status": exc.code,
            "latency_s": round(time.time() - t0, 3),
            "error_body": exc.read().decode("utf-8", "replace")[:2000],
        }
    except Exception as exc:
        return {"status": None, "latency_s": round(time.time() - t0, 3),
                "error": f"{type(exc).__name__}: {exc}"}


def main():
    ok, elapsed, last = wait_health()
    result = {
        "probe": "ID8 fp8 kv cache smoke",
        "base_url": BASE,
        "probe_id": str(uuid.uuid4()),
        "started_at_unix": round(time.time(), 3),
        "health_ok": ok,
        "health_wait_s": elapsed,
        "health_last": last,
        "prompts": [],
    }
    if ok:
        for p in PROMPTS:
            r = chat(p["prompt"])
            r["id"] = p["id"]
            r["prompt"] = p["prompt"]
            result["prompts"].append(r)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(result, fh, ensure_ascii=False, indent=2)
    print(json.dumps({
        "health_ok": ok,
        "health_wait_s": elapsed,
        "prompt_statuses": [p.get("status") for p in result["prompts"]],
        "valid": [p.get("non_empty") for p in result["prompts"]],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
