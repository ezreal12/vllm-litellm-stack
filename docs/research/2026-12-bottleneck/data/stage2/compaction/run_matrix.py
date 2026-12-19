#!/usr/bin/env python3
"""Stage 2 ID5 - history-compaction on/off matrix runner (host side, stdlib only).

One invocation = one container configuration (HISTORY_COMPACTION_ENABLED /
HISTORY_MAX_MESSAGES). It runs `--repeats` rounds of:

  A. the 22-message fixture as-is (canary ALPHA-7 lives only in an early
     assistant tool_calls argument) -> tests tool_calls preservation end-to-end.
  B. the 6 toolcall + 4 multiturn harness items with the 20-message fixture body
     prepended, so HISTORY_MAX_MESSAGES 16/8 actually compacts the history while
     the item's own final instruction stays in the verbatim window.
  C. the 3 needle items as-is (they are ~33k tokens and exceed the served
     max_model_len of 32768, so a 400 is expected and recorded, not hidden).

Every request streams with stream_options.include_usage=True, so prompt_tokens
comes from the vLLM usage block (authoritative), not chars/4. TTFT is measured
live (time to the first delta.content chunk).

Secrets: infra/.env is loaded into os.environ in-process (phase2_check pattern);
no key or .env content is printed or written.

Usage:
  python run_matrix.py --setting off --repeats 3 --out .../matrix_off.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", "..", ".."))
INFRA_DIR = os.path.join(REPO_ROOT, "infra")
HARNESS_DIR = os.path.join(REPO_ROOT, ".opencode", "state", "agentic-r5", "harness")
FIXTURE = os.path.join(HERE, "fixture_22msg.json")

sys.path.insert(0, HARNESS_DIR)
import run_toolcall as RT  # noqa: E402
import run_multiturn as MT  # noqa: E402
import run_needle as ND  # noqa: E402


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
PORT = os.environ.get("LITELLM_PORT") or "4000"
MODEL = os.environ.get("MODEL_NAME") or "local-7b"
BASE = "http://127.0.0.1:%s" % PORT
KEY = os.environ.get("LITELLM_MASTER_KEY") or ""

DOCKER = "docker"
CONTAINER = "local-llm-litellm"


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for buf in iter(lambda: f.read(65536), b""):
            h.update(buf)
    return h.hexdigest()


def git_sha() -> str:
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
    except Exception:  # noqa: BLE001
        return "unknown"


def container_config() -> dict:
    info = {}
    for key in ("HISTORY_COMPACTION_ENABLED", "HISTORY_MAX_MESSAGES", "HISTORY_SUMMARY_CHARS"):
        try:
            info[key] = subprocess.check_output(
                [DOCKER, "exec", CONTAINER, "printenv", key],
                text=True, stderr=subprocess.DEVNULL,
            ).strip()
        except Exception:  # noqa: BLE001
            info[key] = "unset"
    try:
        info["module_sha256"] = subprocess.check_output(
            [DOCKER, "exec", CONTAINER, "sha256sum", "/app/history_compaction.py"],
            text=True, stderr=subprocess.DEVNULL,
        ).split()[0]
    except Exception:  # noqa: BLE001
        info["module_sha256"] = "missing"
    return info


def stream_call(messages, max_tokens, timeout=300):
    payload = {
        "model": MODEL,
        "messages": messages,
        "temperature": 0,
        "n": 1,
        "max_tokens": max_tokens,
        "stream": True,
        "stream_options": {"include_usage": True},
    }
    data = json.dumps(payload).encode()
    req = urllib.request.Request(BASE + "/v1/chat/completions", data=data, method="POST")
    req.add_header("Content-Type", "application/json")
    if KEY:
        req.add_header("Authorization", "Bearer " + KEY)
    result = {
        "status": None, "ttft_ms": None, "total_ms": None,
        "prompt_tokens": None, "completion_tokens": None,
        "content": "", "finish_reason": None, "error": None, "chunks": 0,
    }
    t0 = time.perf_counter()
    first = None
    parts = []
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            result["status"] = r.status
            for raw in r:
                line = raw.decode("utf-8", "replace").strip()
                if not line.startswith("data:"):
                    continue
                piece = line[5:].strip()
                if piece == "[DONE]":
                    break
                try:
                    obj = json.loads(piece)
                except ValueError:
                    continue
                if isinstance(obj.get("usage"), dict):
                    u = obj["usage"]
                    result["prompt_tokens"] = u.get("prompt_tokens")
                    result["completion_tokens"] = u.get("completion_tokens")
                for ch in obj.get("choices") or []:
                    delta = ch.get("delta") or {}
                    if delta.get("content"):
                        if first is None:
                            first = time.perf_counter() - t0
                        parts.append(delta["content"])
                        result["chunks"] += 1
                    if ch.get("finish_reason"):
                        result["finish_reason"] = ch["finish_reason"]
    except urllib.error.HTTPError as e:
        result["status"] = e.code
        try:
            result["error"] = e.read().decode("utf-8", "replace")[:400]
        except OSError:
            result["error"] = "HTTP %s" % e.code
    except Exception as e:  # noqa: BLE001
        result["error"] = "%s: %s" % (type(e).__name__, e)
    result["total_ms"] = round((time.perf_counter() - t0) * 1000.0, 2)
    result["ttft_ms"] = round(first * 1000.0, 2) if first is not None else None
    result["content"] = "".join(parts)
    return result


def pct(values, q):
    vals = sorted(v for v in values if isinstance(v, (int, float)))
    if not vals:
        return None
    k = max(1, math.ceil(q * len(vals))) - 1
    return round(vals[min(k, len(vals) - 1)], 2)


def canary_pass(text: str, canary: str) -> bool:
    return canary.upper() in (text or "").upper()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--setting", required=True, choices=["off", "on16", "on8"])
    ap.add_argument("--repeats", type=int, default=3)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    fixture = json.load(open(FIXTURE, encoding="utf-8"))
    fixture_messages = fixture["messages"]
    canary = fixture["canary"]
    prefix = fixture_messages[1:-1]  # 20-message history body, no system, no canary question

    tool_data = json.load(open(os.path.join(HARNESS_DIR, "items_toolcall.json"), encoding="utf-8"))
    tool_contract = tool_data["output_contract"]
    tool_items = tool_data["items"]
    key_all = json.load(open(os.path.join(HARNESS_DIR, "answer_key_new.json"), encoding="utf-8"))

    mt_items = json.load(open(os.path.join(HARNESS_DIR, "items_multiturn.json"), encoding="utf-8"))["items"]
    needle_cfg = json.load(open(os.path.join(HARNESS_DIR, "items_needle.json"), encoding="utf-8"))

    out = {
        "schema": "stage2-compaction-matrix/v1",
        "setting": args.setting,
        "repeats": args.repeats,
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "command": " ".join([sys.executable] + sys.argv),
        "git_sha": git_sha(),
        "script_sha256": sha256_file(os.path.abspath(__file__)),
        "fixture_sha256": sha256_file(FIXTURE),
        "base_url": BASE,
        "model": MODEL,
        "key_present": bool(KEY),
        "config_container": container_config(),
        "prefixed_toolcall_multiturn": True,
        "rounds": [],
    }
    print("setting", args.setting, "container_config", out["config_container"])
    print("model", MODEL, "base", BASE, "key", "SET" if KEY else "UNSET")

    for rep in range(args.repeats):
        round_rec = {"repeat": rep, "fixture": None, "toolcall": [], "multiturn": [], "needle": []}

        # A. 22-message fixture as-is
        fx = stream_call(fixture_messages, max_tokens=16)
        fx["canary_pass"] = canary_pass(fx["content"], canary)
        round_rec["fixture"] = fx
        print("R%d fixture status=%s prompt_tokens=%s ttft=%s canary=%s"
              % (rep, fx["status"], fx["prompt_tokens"], fx["ttft_ms"], fx["canary_pass"]))

        # B1. toolcall items, prefixed with the 20-message history
        for it in tool_items:
            msgs = ([{"role": "system", "content": RT.SYSTEM_MESSAGE}]
                    + prefix
                    + [{"role": "user", "content": RT.compose_prompt(it, tool_contract)}])
            r = stream_call(msgs, max_tokens=RT.MAX_TOKENS)
            r["id"] = it["id"]
            r["correct"] = bool(r["status"] == 200 and RT.grade_call(it["expected"], r["content"]))
            round_rec["toolcall"].append(r)

        # B2. multiturn items, prefixed with the 20-message history
        for it in mt_items:
            key = key_all["multiturn"][it["id"]]
            msgs = ([{"role": "system", "content": MT.SYSTEM_MESSAGE}]
                    + prefix + MT.build_messages(it)[1:])
            r = stream_call(msgs, max_tokens=MT.MAX_TOKENS)
            r["id"] = it["id"]
            r["correct"] = bool(r["status"] == 200 and MT.grade(key["kind"], key["value"], r["content"]))
            round_rec["multiturn"].append(r)

        # C. needle items as-is (expected 400 over context); only probe once
        if rep == 0:
            for it in needle_cfg["items"]:
                prompt, _, _ = ND.build_prompt(it, needle_cfg)
                msgs = [{"role": "system", "content": ND.SYSTEM_MESSAGE},
                        {"role": "user", "content": prompt}]
                r = stream_call(msgs, max_tokens=ND.MAX_TOKENS, timeout=300)
                r["id"] = it["id"]
                r["prompt_chars"] = len(prompt)
                r["correct"] = bool(r["status"] == 200 and
                                    ND.grade_code(key_all["needle32k"][it["id"]]["value"], r["content"]))
                round_rec["needle"].append(r)

        out["rounds"].append(round_rec)

    def collect(axis, field):
        vals = []
        for rd in out["rounds"]:
            for r in rd[axis]:
                v = r.get(field)
                if isinstance(v, (int, float)):
                    vals.append(v)
        return vals

    fx_prompt = [rd["fixture"]["prompt_tokens"] for rd in out["rounds"] if isinstance(rd["fixture"]["prompt_tokens"], int)]
    fx_ttft = [rd["fixture"]["ttft_ms"] for rd in out["rounds"] if isinstance(rd["fixture"]["ttft_ms"], (int, float))]
    tc_prompt = collect("toolcall", "prompt_tokens")
    tc_ttft = collect("toolcall", "ttft_ms")
    mt_prompt = collect("multiturn", "prompt_tokens")
    mt_ttft = collect("multiturn", "ttft_ms")

    per_round_quality = []
    for rd in out["rounds"]:
        tc_ok = sum(1 for r in rd["toolcall"] if r["correct"])
        mt_ok = sum(1 for r in rd["multiturn"] if r["correct"])
        per_round_quality.append({
            "repeat": rd["repeat"],
            "toolcall": "%d/%d" % (tc_ok, len(rd["toolcall"])),
            "multiturn": "%d/%d" % (mt_ok, len(rd["multiturn"])),
            "measurable": "%d/%d" % (tc_ok + mt_ok, len(rd["toolcall"]) + len(rd["multiturn"])),
            "fixture_canary": rd["fixture"]["canary_pass"],
        })

    needle_status = {}
    for rd in out["rounds"]:
        for r in rd["needle"]:
            needle_status[str(r["status"])] = needle_status.get(str(r["status"]), 0) + 1

    out["aggregate"] = {
        "fixture": {
            "n": len(fx_prompt),
            "prompt_tokens": fx_prompt,
            "prompt_tokens_mean": round(sum(fx_prompt) / len(fx_prompt), 2) if fx_prompt else None,
            "ttft_ms": fx_ttft,
            "ttft_p50_ms": pct(fx_ttft, 0.50),
            "ttft_p95_ms": pct(fx_ttft, 0.95),
            "canary_pass": sum(1 for rd in out["rounds"] if rd["fixture"]["canary_pass"]),
            "canary_total": len(out["rounds"]),
        },
        "toolcall": {
            "n_samples": len(tc_ttft),
            "prompt_tokens_mean": round(sum(tc_prompt) / len(tc_prompt), 2) if tc_prompt else None,
            "ttft_p50_ms": pct(tc_ttft, 0.50),
            "ttft_p95_ms": pct(tc_ttft, 0.95),
            "quality_per_round": [q["toolcall"] for q in per_round_quality],
        },
        "multiturn": {
            "n_samples": len(mt_ttft),
            "prompt_tokens_mean": round(sum(mt_prompt) / len(mt_prompt), 2) if mt_prompt else None,
            "ttft_p50_ms": pct(mt_ttft, 0.50),
            "ttft_p95_ms": pct(mt_ttft, 0.95),
            "quality_per_round": [q["multiturn"] for q in per_round_quality],
        },
        "needle": {
            "status_counts": needle_status,
            "blocked_reason": "needle prompts are ~33k tokens > served max_model_len 32768 (HTTP 400)",
        },
        "quality_per_round": per_round_quality,
    }
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print("AGG", json.dumps(out["aggregate"], ensure_ascii=False))
    print("WROTE", args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
