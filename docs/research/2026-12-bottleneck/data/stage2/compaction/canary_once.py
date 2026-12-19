#!/usr/bin/env python3
"""One-shot E2E canary: send the 22-message fixture and report whether the model
recovers ALPHA-7 (which exists only in an early assistant tool_calls argument).

Used to compare the pre-fix module (tool_calls dropped) against the fixed module
on the same live container configuration. Reads the key from env / infra/.env in
process; never prints it.
"""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", "..", ".."))
INFRA_DIR = os.path.join(REPO_ROOT, "infra")


def _read_env_file() -> dict:
    values = {}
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
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
            value = value[1:-1]
        if key and value:
            values[key] = value
    return values


for _k, _v in _read_env_file().items():
    if _k not in os.environ:
        os.environ[_k] = _v

PORT = os.environ.get("LITELLM_PORT") or "4000"
MODEL = os.environ.get("MODEL_NAME") or "local-7b"
KEY = os.environ.get("LITELLM_MASTER_KEY") or ""
BASE = "http://127.0.0.1:%s" % PORT


def main() -> int:
    label = sys.argv[1] if len(sys.argv) > 1 else "run"
    fixture = json.load(open(os.path.join(HERE, "fixture_22msg.json"), encoding="utf-8"))
    payload = {
        "model": MODEL,
        "messages": fixture["messages"],
        "temperature": 0,
        "n": 1,
        "max_tokens": 16,
        "stream": True,
        "stream_options": {"include_usage": True},
    }
    req = urllib.request.Request(BASE + "/v1/chat/completions",
                                 data=json.dumps(payload).encode(), method="POST")
    req.add_header("Content-Type", "application/json")
    if KEY:
        req.add_header("Authorization", "Bearer " + KEY)
    prompt_tokens = None
    content = []
    status = None
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            status = r.status
            for raw in r:
                line = raw.decode("utf-8", "replace").strip()
                if not line.startswith("data:"):
                    continue
                p = line[5:].strip()
                if p == "[DONE]":
                    break
                try:
                    o = json.loads(p)
                except ValueError:
                    continue
                if isinstance(o.get("usage"), dict):
                    prompt_tokens = o["usage"].get("prompt_tokens")
                for ch in o.get("choices") or []:
                    d = ch.get("delta") or {}
                    if d.get("content"):
                        content.append(d["content"])
    except urllib.error.HTTPError as e:
        status = e.code
    text = "".join(content)
    canary = fixture["canary"].upper() in text.upper()
    rec = {
        "label": label,
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "status": status,
        "prompt_tokens": prompt_tokens,
        "content": text,
        "canary": fixture["canary"],
        "canary_pass": canary,
    }
    print(json.dumps(rec, ensure_ascii=False))
    with open(os.path.join(HERE, "canary_%s.json" % label), "w", encoding="utf-8") as f:
        json.dump(rec, f, ensure_ascii=False, indent=2)
    return 0 if canary else 1


if __name__ == "__main__":
    sys.exit(main())
