#!/usr/bin/env python3
"""Build experiment_summary.json for Stage 2 ID7 (Coder-3B) from raw JSONs."""
import hashlib
import json
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = HERE
while REPO and not os.path.isdir(os.path.join(REPO, "infra", "scripts")):
    parent = os.path.dirname(REPO)
    if parent == REPO:
        break
    REPO = parent


def load(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as fh:
        return json.load(fh)


def pct(values, p):
    vals = sorted(values)
    if not vals:
        return None
    if len(vals) == 1:
        return vals[0]
    rank = (len(vals) - 1) * p
    lo = int(rank)
    hi = min(lo + 1, len(vals) - 1)
    frac = rank - lo
    return vals[lo] + (vals[hi] - vals[lo]) * frac


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def stat(doc):
    vals = []
    for run in doc.get("runs", []):
        vals.extend(run.get("ttft_values_ms") or [])
    runs = doc.get("runs", [])
    return {
        "success": doc.get("aggregate", {}).get("success_total"),
        "total": doc.get("aggregate", {}).get("streams_total"),
        "success_rate": doc.get("aggregate", {}).get("success_rate"),
        "prompt_tokens_actual_min": min(r["prompt_tokens_actual"] for r in runs),
        "prompt_tokens_actual_max": max(r["prompt_tokens_actual"] for r in runs),
        "ttft_ms_values": [round(v, 2) for v in vals],
        "ttft_ms_p50": round(pct(vals, 0.50), 2),
        "ttft_ms_p95": round(pct(vals, 0.95), 2),
        "itl_ms_p95_max": round(max(r["itl_ms_p95"] for r in runs), 2),
        "tok_per_s_total_min": round(min(r["tok_per_s_total"] for r in runs), 2),
        "tok_per_s_total_max": round(max(r["tok_per_s_total"] for r in runs), 2),
        "kv_cache_usage_peak_max": round(max(r["kv_cache_usage_peak"] for r in runs), 4),
        "prefix_cache_hit_ratio_warm": doc.get("aggregate", {}).get("warm_prefix_cache_hit_ratio"),
    }


def gpu():
    out = subprocess.check_output([
        "nvidia-smi", "--query-gpu=name,memory.total,memory.free,memory.used,driver_version,compute_cap",
        "--format=csv,noheader,nounits"], text=True).strip()
    parts = [p.strip() for p in out.split(",")]
    return {"name": parts[0], "memory_total_mib": int(float(parts[1])),
            "memory_free_mib": int(float(parts[2])), "memory_used_mib": int(float(parts[3])),
            "driver_version": parts[4], "compute_cap": parts[5]}


def main():
    d8 = load("coder3b_8k.json")
    d15 = load("coder3b_15k.json")
    d5 = load("coder3b_5x15k.json")
    d7 = load("baseline7b_15k.json")
    tc = load("tool_calls_probe.json")
    boot = load("boot_facts.json")
    free = load("free_after_5x15k.json")

    files = [f for f in sorted(os.listdir(HERE))
             if f.endswith(".json") and f != "experiment_summary.json"]
    summary = {
        "schema": "stage2-id7-coder3b-summary/v1",
        "task": "w5a · wave 5 · Stage 2 ID7 M1",
        "run": "run_inst_af82cb368efc40538611_64",
        "captured_at": subprocess.check_output(
            ["python", "-c", "import time;print(time.strftime('%Y-%m-%dT%H:%M:%S%z'))"],
            text=True).strip(),
        "git_sha": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip(),
        "gpu": gpu(),
        "image": {"tag": boot["image"], "id": boot["image_id"]},
        "container": {"name": boot["container"], "port_host": 18001,
                      "state_after_restore": "stopped (logs preserved)",
                      "removed": False},
        "license": {
            "model": "Qwen/Qwen2.5-Coder-3B-Instruct",
            "license": "Qwen Research License (non-commercial)",
            "commercial_use": False,
            "sources": [
                "https://huggingface.co/Qwen/Qwen2.5-Coder-3B-Instruct/raw/main/README.md (fetched 2026-12-03)",
                "https://huggingface.co/Qwen/Qwen2.5-Coder-3B-Instruct/raw/main/LICENSE (fetched 2026-12-03)",
                "docs/research/2026-12-bottleneck/D-models.md:25,69",
            ],
            "verbatim": "FOR NON-COMMERCIAL PURPOSES ONLY",
        },
        "boot": boot,
        "measurements": {
            "coder3b_8k": stat(d8),
            "coder3b_15k": stat(d15),
            "coder3b_5x15k_seqs1": stat(d5),
            "baseline7b_15k_apc_on": stat(d7),
        },
        "tool_calls": {
            "probe": "probe_native_coder3b.py (adapted from .opencode/state/agentic-r8/c01/tools/probe_native.py)",
            "model": "local-coder3b",
            "http_status": tc["direct"].get("tools_status"),
            "native_tool_calls": tc["direct"].get("tools_tool_calls"),
            "names": tc["direct"].get("tools_names"),
            "content_head": tc["direct"].get("tools_content_head"),
            "native_ok": tc["direct_native_tools_ok"],
            "note": "Coder-3B printed a JSON tool call as content text; the hermes parser did not emit message.tool_calls.",
        },
        "five_x_15k_feasibility": {
            "measured_run": "coder3b_5x15k.json (max-num-seqs=1, so requests serialized)",
            "success": "5/5",
            "ttft_ms_p95_measured": stat(d5)["ttft_ms_p95"],
            "kv_peak_measured_pct": stat(d5)["kv_cache_usage_peak_max"],
            "free_after_load_mib": free["after_10s"]["memory_free_mib"],
            "vllm_reported_max_concurrency_32k": boot["max_concurrency_32k"],
            "kv_arithmetic": {
                "kv_per_token_kib": 36,
                "five_by_15307_tokens_gib": round(5 * 15307 * 36 / 1024 / 1024, 3),
                "weights_gib": boot["model_loading_gib"],
                "total_gib": round(5 * 15307 * 36 / 1024 / 1024 + boot["model_loading_gib"], 3),
                "budget_gib": round(0.90 * 16311 / 1024, 3),
                "fits": True,
            },
            "note": "5 concurrent requests were accepted and completed 5/5; because max-num-seqs=1 they ran one at a time (serialized TTFT). The KV arithmetic and vLLM's 7.40x concurrency statement cover 5 simultaneous sequences.",
        },
        "baseline_comparison": {
            "canon_l04": {"prompt_tokens": 16039, "ttft_ms": 6354,
                          "source": "docs/CANON.md:39 (L-04)"},
            "direct_7b_15k_this_run": {
                "prompt_tokens": stat(d7)["prompt_tokens_actual_min"],
                "cold_ttft_ms": stat(d7)["ttft_ms_values"][0],
                "warm_ttft_ms_p50": round(pct([r["ttft_values_ms"][0] for r in d7["runs"][1:]], 0.50), 2),
                "warm_ttft_ms_p95": round(pct([r["ttft_values_ms"][0] for r in d7["runs"][1:]], 0.95), 2),
                "warm_success": len(d7["runs"]) - 1,
                "apc_on": True,
            },
            "coder3b_15k_cold_ttft_ms_p50": stat(d15)["ttft_ms_p50"],
            "ratio_7b_cold_over_coder3b_p50": round(stat(d7)["ttft_ms_values"][0] / stat(d15)["ttft_ms_p50"], 3),
        },
        "restore": {
            "compose_ps": "compose_ps_final.log",
            "phase2_check": "phase2_check_final.log",
            "phase2_result": "OK (10 pass, 0 fail, 0 skip)",
            "vllm_health": "healthy",
        },
        "unmeasured": [
            "5x15k with max-num-seqs=5 (only seqs=1 serialized run measured)",
            "output p95 1,024 tokens (all runs used max_tokens=256)",
            "5x32k, fp8 KV, TP=2, production model replacement (out of scope, not decided)",
        ],
        "security": {
            "infra_env_printed": False,
            "api_key_written": False,
            "boot_log_key_redacted": True,
            "note": "vLLM v0.11.0 prints --api-key in its non-default args line; captured logs are redacted.",
        },
        "file_sha256": {name: sha(os.path.join(HERE, name)) for name in files},
    }
    out = os.path.join(HERE, "experiment_summary.json")
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(summary, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    print(json.dumps(summary["measurements"], ensure_ascii=False, indent=2))
    print("wrote", out)


if __name__ == "__main__":
    main()
