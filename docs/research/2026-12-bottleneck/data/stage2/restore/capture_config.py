#!/usr/bin/env python3
"""Capture the live inference stack config with secrets redacted.

Read-only. Never prints or stores API key values:
  - docker inspect Cmd flags whose name looks sensitive -> "[REDACTED]"
  - only environment variable *names* are recorded, never values
  - /v1/models is queried from inside the vllm container using the container's
    own VLLM_API_KEY, so the key is referenced via env, never printed.

Outputs one JSON document (stdout + optional --out file).
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import os

INFRA_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", "..", "..", "infra"))

SENSITIVE = ("api-key", "apikey", "secret", "password", "passwd")
REDACTED = "[REDACTED]"


def run(args: list[str], timeout: int = 120, cwd: str | None = None):
    try:
        proc = subprocess.run(args, capture_output=True, text=True, timeout=timeout, cwd=cwd)
        return proc.returncode, proc.stdout, proc.stderr
    except FileNotFoundError:
        return None, "", "not found: %s" % args[0]
    except subprocess.TimeoutExpired:
        return None, "", "timed out: %s" % " ".join(args)
    except OSError as exc:
        return None, "", "os error: %s" % exc


def is_sensitive(name: str) -> bool:
    low = name.lower()
    return any(word in low for word in SENSITIVE)


def parse_cmd(cmd: list[str]) -> list[list[str | None]]:
    out: list[list[str | None]] = []
    i = 0
    while i < len(cmd):
        tok = cmd[i]
        if tok.startswith("--"):
            if "=" in tok:
                key, value = tok.split("=", 1)
                out.append([key, REDACTED if is_sensitive(key) else value])
                i += 1
                continue
            if i + 1 < len(cmd) and not cmd[i + 1].startswith("--"):
                value = cmd[i + 1]
                out.append([tok, REDACTED if is_sensitive(tok) else value])
                i += 2
                continue
            out.append([tok, None])
            i += 1
            continue
        out.append([tok, None])
        i += 1
    return out


def inspect_container(name: str) -> dict:
    code, out, err = run(["docker", "inspect", name])
    if code != 0:
        return {"container": name, "error": (err or out).strip()[:300]}
    doc = json.loads(out)[0]
    state = doc.get("State") or {}
    health = (state.get("Health") or {}).get("Status") if isinstance(state.get("Health"), dict) else None
    env = doc.get("Config", {}).get("Env") or []
    return {
        "container": name,
        "image": doc.get("Config", {}).get("Image"),
        "image_id": (doc.get("Image") or "")[:19],
        "created": doc.get("Created"),
        "started_at": state.get("StartedAt"),
        "status": state.get("Status"),
        "health": health,
        "restart_policy": (doc.get("HostConfig", {}).get("RestartPolicy") or {}).get("Name"),
        "mounts": [
            {"type": m.get("Type"), "name": m.get("Name"), "dest": m.get("Destination")}
            for m in (doc.get("Mounts") or [])
        ],
        "env_keys": sorted({e.split("=", 1)[0] for e in env}),
        "command_flags": parse_cmd(doc.get("Config", {}).get("Cmd") or []),
    }


def models_snapshot() -> dict:
    """Query vLLM /v1/models from inside the container using its own env key."""
    code, out, err = run(
        [
            "docker", "exec", "local-llm-vllm", "python3", "-c",
            "import os,json,urllib.request as u;"
            "r=u.Request('http://127.0.0.1:8000/v1/models',"
            "headers={'Authorization':'Bearer '+os.environ.get('VLLM_API_KEY','')});"
            "print(u.urlopen(r,timeout=20).read().decode())",
        ]
    )
    if code != 0:
        return {"error": (err or out).strip()[:300]}
    try:
        return json.loads(out)
    except ValueError:
        return {"raw": out.strip()[:500]}


def compose_ps() -> dict:
    code, out, err = run(["docker", "compose", "ps", "--format", "json"], timeout=90, cwd=INFRA_DIR)
    rows = []
    if code == 0:
        for line in out.splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except ValueError:
                continue
            rows.append(
                {
                    "Service": obj.get("Service") or obj.get("service"),
                    "State": obj.get("State") or obj.get("state"),
                    "Health": obj.get("Health") or obj.get("health"),
                    "Status": obj.get("Status") or obj.get("status"),
                }
            )
        return {"rows": rows}
    return {"error": (err or out).strip()[:300]}


def extract_flags(flags: list[list[str | None]]) -> dict:
    result: dict = {}
    for item in flags:
        name, value = item[0], item[1]
        if name and name.startswith("--"):
            result[name] = value
    return result


def compare(observed: dict, expected: dict) -> list[dict]:
    checks = []
    for key, want in expected.items():
        have = observed.get(key)
        checks.append({"key": key, "expected": want, "observed": have, "match": have == want})
    return checks


EXPECTED_FLAGS = {
    "--model": "Qwen/Qwen2.5-7B-Instruct-AWQ",
    "--served-model-name": "local-7b",
    "--max-model-len": "32768",
    "--max-num-seqs": "5",
    "--max-num-batched-tokens": "2048",
    "--gpu-memory-utilization": "0.90",
}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="")
    args = parser.parse_args()

    vllm = inspect_container("local-llm-vllm")
    litellm = inspect_container("local-llm-litellm")
    prom = inspect_container("local-llm-prometheus")
    flags = extract_flags(vllm.get("command_flags") or [])
    kv_dtype = flags.get("--kv-cache-dtype")
    observed = dict(flags)
    observed["--kv-cache-dtype"] = kv_dtype  # None => engine default (16-bit/auto)
    checks = compare(observed, EXPECTED_FLAGS)
    checks.append(
        {
            "key": "--kv-cache-dtype",
            "expected": None,
            "observed": kv_dtype,
            "match": kv_dtype is None,
            "note": "unset => engine default 16-bit (bf16/auto); fp8 not adopted",
        }
    )

    snapshot = {
        "captured_command": "python docs/research/2026-12-bottleneck/data/stage2/restore/capture_config.py",
        "containers": {"vllm": vllm, "litellm": litellm, "prometheus": prom},
        "vllm_effective_flags": flags,
        "vllm_models": models_snapshot(),
        "compose_ps": compose_ps(),
        "expected_flag_checks": checks,
        "all_expected_match": all(c["match"] for c in checks),
        "secrets": "redacted; env names only; no key values stored or printed",
    }
    text = json.dumps(snapshot, indent=2, ensure_ascii=False)
    print(text)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
    return 0 if snapshot["all_expected_match"] else 3


if __name__ == "__main__":
    sys.exit(main())
