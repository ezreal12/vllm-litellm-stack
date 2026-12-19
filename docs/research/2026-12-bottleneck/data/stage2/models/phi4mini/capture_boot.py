#!/usr/bin/env python3
"""Capture ID7 Phi-4-mini boot facts from `docker logs`, with the API key redacted.

The vLLM v0.11.0 startup line prints the `--api-key` value in plaintext. This
script never prints or stores it: the `api_key` field is replaced with '***'
before anything is written. No docker exec is used to read the key.
"""
import hashlib
import json
import os
import re
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
CONTAINER = "local-llm-vllm-phi4mini"
REPO = HERE
while REPO and not os.path.isdir(os.path.join(REPO, "infra", "scripts")):
    parent = os.path.dirname(REPO)
    if parent == REPO:
        break
    REPO = parent

KEEP = (
    "non-default args",
    "Initializing a V1 LLM engine",
    "Available KV cache memory",
    "GPU KV cache size",
    "Maximum concurrency",
    "Model loading took",
    "Time spent downloading weights",
    "init engine",
    "tool choice has been enabled",
    "Using default chat sampling params",
    "Chunked prefill",
    "Starting vLLM API server",
    "Application startup complete",
    "Supported_tasks",
)

API_KEY_RE = re.compile(r"('api_key'\s*:\s*)\[[^\]]*\]")


def redact(text):
    text = API_KEY_RE.sub(r"\1['***']", text)
    text = re.sub(r'("api_key"\s*:\s*)"[^"]*"', r'\1"***"', text)
    return text


def call(cmd, cwd=None):
    return subprocess.check_output(cmd, cwd=cwd, text=True,
                                   stderr=subprocess.STDOUT).strip()


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    raw = subprocess.check_output(["docker", "logs", CONTAINER],
                                  text=True, stderr=subprocess.STDOUT)
    red = redact(raw)
    lines = [ln for ln in red.splitlines() if any(k in ln for k in KEEP)]
    txt_path = os.path.join(HERE, "boot_log_redacted.txt")
    with open(txt_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")

    def grab(pattern, default=None, cast=str):
        m = re.search(pattern, red)
        if not m:
            return default
        return cast(m.group(1))

    non_default = next((ln for ln in lines if "non-default args" in ln), "")

    facts = {
        "schema": "stage2-id7-phi4mini-boot/v1",
        "container": CONTAINER,
        "image": "vllm/vllm-openai:v0.11.0",
        "image_id": call(["docker", "inspect", CONTAINER, "--format", "{{.Image}}"]),
        "captured_at": call(["python", "-c", "import time;print(time.strftime('%Y-%m-%dT%H:%M:%S%z'))"]),
        "git_sha": call(["git", "rev-parse", "HEAD"], cwd=REPO),
        "model": grab(r"'model': '([^']+)'", "microsoft/Phi-4-mini-instruct"),
        "served_model_name": grab(r"'served_model_name': '([^']+)'", "local-phi4-mini"),
        "max_model_len": grab(r"'max_model_len': (\d+)", None, int),
        "max_num_seqs": grab(r"'max_num_seqs': (\d+)", None, int),
        "max_num_batched_tokens": grab(r"'max_num_batched_tokens': (\d+)", None, int),
        "gpu_memory_utilization": 0.90,
        "gpu_memory_utilization_note": "set in the override; equals the vLLM default so it may not be in non-default args",
        "dtype": grab(r"dtype=(torch\.[a-z0-9]+)", None),
        "kv_cache_dtype": grab(r"kv_cache_dtype=([a-z0-9]+)", None),
        "enable_prefix_caching": grab(r"enable_prefix_caching=(\w+)", None),
        "enable_auto_tool_choice": "enable_auto_tool_choice" in non_default,
        "tool_call_parser": grab(r"'tool_call_parser': '([^']+)'", None),
        "chat_template": grab(r"'chat_template': '([^']+)'", None),
        "structured_outputs_backend": grab(r"backend='([^']+)'", None),
        "available_kv_cache_memory": grab(r"Available KV cache memory: ([\d.]+) GiB", None, float),
        "gpu_kv_cache_tokens": grab(r"GPU KV cache size: ([\d,]+) tokens", None,
                                   lambda s: int(s.replace(",", ""))),
        "max_concurrency_32k": grab(r"Maximum concurrency for 32,768 tokens per request: ([\d.]+)x", None, float),
        "model_loading_gib": grab(r"Model loading took ([\d.]+) GiB", None, float),
        "weight_download_s": grab(r"Time spent downloading weights for [^:]+: ([\d.]+) seconds", None, float),
        "engine_init_s": grab(r"init engine \(profile, create kv cache, warmup model\) took ([\d.]+) seconds", None, float),
        "api_key_redacted": True,
        "non_default_args_redacted": redact(non_default).strip(),
        "harness": {
            "measure_5stream_v3_sha256": sha256_file(os.path.join(REPO, "infra", "scripts", "measure_5stream_v3.py")),
            "override_sha256": sha256_file(os.path.join(HERE, "override-phi4mini.yml")),
            "probe_sha256": sha256_file(os.path.join(HERE, "probe_native_phi4mini.py")),
            "chat_template_sha256": sha256_file(os.path.join(HERE, "tool_chat_template_phi4_mini.jinja")),
        },
    }
    out = os.path.join(HERE, "boot_facts.json")
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(facts, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    print(json.dumps({k: facts[k] for k in (
        "dtype", "kv_cache_dtype", "gpu_kv_cache_tokens", "available_kv_cache_memory",
        "max_concurrency_32k", "max_num_seqs", "tool_call_parser", "chat_template",
        "enable_auto_tool_choice", "weight_download_s", "model_loading_gib")},
        ensure_ascii=False))
    print("wrote", out, txt_path)


if __name__ == "__main__":
    main()
