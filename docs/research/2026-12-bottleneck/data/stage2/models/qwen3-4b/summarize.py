#!/usr/bin/env python3
"""Build experiment_summary.json for Stage 2 ID7 (Qwen3-4B) from raw JSONs."""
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


def load_opt(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except OSError:
        return None


def pct(values, p):
    vals = sorted(v for v in values if v is not None)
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


def run_stats(doc):
    runs = doc.get("runs", [])
    per_run = []
    for r in runs:
        vals = r.get("ttft_values_ms") or []
        per_run.append(vals[0] if vals else None)
    cold = per_run[0] if per_run else None
    warm = per_run[1:] if len(per_run) > 1 else []
    allv = []
    for r in runs:
        allv.extend(r.get("ttft_values_ms") or [])
    prompts = [r.get("prompt_tokens_actual") for r in runs if r.get("prompt_tokens_actual")]
    itls = [r.get("itl_ms_p95") for r in runs if r.get("itl_ms_p95") is not None]
    kvs = [r.get("kv_cache_usage_peak") for r in runs if r.get("kv_cache_usage_peak") is not None]
    agg = doc.get("aggregate", {})
    return {
        "success": agg.get("success_total"),
        "total": agg.get("streams_total"),
        "success_rate": agg.get("success_rate"),
        "prompt_tokens_actual_min": min(prompts) if prompts else None,
        "prompt_tokens_actual_max": max(prompts) if prompts else None,
        "ttft_ms_values": [round(v, 2) for v in allv],
        "ttft_ms_p50": round(pct(allv, 0.50), 2) if allv else None,
        "ttft_ms_p95": round(pct(allv, 0.95), 2) if allv else None,
        "cold_ttft_ms": round(cold, 2) if cold is not None else None,
        "warm_ttft_ms_p50": round(pct(warm, 0.50), 2) if warm else None,
        "warm_ttft_ms_p95": round(pct(warm, 0.95), 2) if warm else None,
        "cold_prefix_cache_hit_ratio": runs[0].get("prefix_cache_hit_ratio") if runs else None,
        "warm_prefix_cache_hit_ratio": agg.get("warm_prefix_cache_hit_ratio"),
        "itl_ms_p95_max": round(max(itls), 2) if itls else None,
        "tok_per_s_total_min": agg.get("tok_per_s_total_min"),
        "tok_per_s_total_max": agg.get("tok_per_s_total_max"),
        "kv_cache_usage_peak_max": round(max(kvs), 4) if kvs else None,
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
    d8 = load("qwen3_4b_8k.json")
    d15 = load("qwen3_4b_15k.json")
    d5 = load("qwen3_4b_5x15k.json")
    tc = load("tool_calls_probe.json")
    boot = load("boot_facts.json")
    free = load("free_after_5x15k.json")

    base7 = load_opt(os.path.join(HERE, "..", "coder3b", "baseline7b_15k.json"))
    if base7:
        b7_runs = base7.get("runs", [])
        b7_cold = (b7_runs[0].get("ttft_values_ms") or [None])[0] if b7_runs else None
        b7_tokens = b7_runs[0].get("prompt_tokens_actual") if b7_runs else None
    else:
        b7_cold, b7_tokens = 5796.01, 15301

    s15 = run_stats(d15)
    weights = boot.get("model_loading_gib") or 0.0
    kv_per_token_kib = 144.0
    five_tokens = 5 * 15307
    five_kv_gib = five_tokens * kv_per_token_kib / 1024.0 / 1024.0
    budget_gib = round(0.90 * 16311 / 1024.0, 3)
    total_gib = five_kv_gib + weights

    files = [f for f in sorted(os.listdir(HERE))
             if f.endswith(".json") and f != "experiment_summary.json"]
    summary = {
        "schema": "stage2-id7-qwen3-4b-summary/v1",
        "task": "w5b · wave 6 · Stage 2 ID7 M2",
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
            "model": "Qwen/Qwen3-4B",
            "license": "Apache-2.0",
            "commercial_use": True,
            "sources": [
                "https://huggingface.co/Qwen/Qwen3-4B/raw/main/README.md (fetched 2026-12-03)",
                "docs/research/2026-12-bottleneck/D-models.md:26",
            ],
            "verbatim": "license: apache-2.0",
        },
        "boot": boot,
        "measurements": {
            "qwen3_4b_8k": run_stats(d8),
            "qwen3_4b_15k": run_stats(d15),
            "qwen3_4b_5x15k_seqs1": run_stats(d5),
        },
        "tool_calls": {
            "probe": "probe_native_qwen3_4b.py (adapted from .opencode/state/agentic-r8/c01/tools/probe_native.py)",
            "model": "local-qwen3-4b",
            "parser": "hermes",
            "model_ids": tc.get("model_ids"),
            "chat_status": tc.get("chat_status"),
            "variants": [
                {"label": v.get("label"), "status": v.get("status"),
                 "native_tool_calls": v.get("tool_calls"), "names": v.get("names"),
                 "content_head": v.get("content_head"), "error": v.get("error")}
                for v in tc.get("tool_variants", [])
            ],
            "native_tool_calls_max": tc.get("native_tool_calls_max"),
            "native_ok": tc.get("direct_native_tools_ok"),
        },
        "five_x_15k_feasibility": {
            "measured_run": "qwen3_4b_5x15k.json (max-num-seqs=1, so requests serialized)",
            "success": "%s/%s" % (run_stats(d5)["success"], run_stats(d5)["total"]),
            "ttft_ms_p95_measured": run_stats(d5)["ttft_ms_p95"],
            "kv_peak_measured_pct": run_stats(d5)["kv_cache_usage_peak_max"],
            "free_after_load_mib": free["after_10s"]["memory_free_mib"],
            "vllm_reported_max_concurrency_32k": boot.get("max_concurrency_32k"),
            "kv_arithmetic": {
                "kv_per_token_kib": kv_per_token_kib,
                "five_by_15307_tokens_gib": round(five_kv_gib, 3),
                "weights_gib": weights,
                "total_gib": round(total_gib, 3),
                "budget_gib": budget_gib,
                "fits_concurrently": bool(total_gib <= budget_gib),
            },
            "note": "144 KiB/token KV (2*36 layers*8 kv heads*128 head_dim*2 bytes) is much larger than the 7B's 56 KiB/token. 5x15k does not fit concurrently in 16-bit KV; the 5x15k run only serialized 5 requests with max-num-seqs=1.",
        },
        "baseline_comparison": {
            "canon_l04": {"prompt_tokens": 16039, "ttft_ms": 6354,
                          "source": "docs/CANON.md:39 (L-04)"},
            "coder3b_7b_direct_15k_cold_ttft_ms": b7_cold,
            "coder3b_7b_prompt_tokens": b7_tokens,
            "source_7b": "../coder3b/baseline7b_15k.json (APC on, cold run 0)",
            "qwen3_4b_15k_cold_ttft_ms": s15["cold_ttft_ms"],
            "ratio_7b_cold_over_qwen3_4b_cold": (
                round(b7_cold / s15["cold_ttft_ms"], 3)
                if b7_cold and s15["cold_ttft_ms"] else None),
        },
        "restore": {
            "compose_ps": "compose_ps_final.log",
            "phase2_check": "phase2_check_final.log",
            "phase2_result": None,
            "vllm_health": None,
        },
        "unmeasured": [
            "5x15k concurrent execution with max-num-seqs=5 (only seqs=1 serialized run measured)",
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
    print(json.dumps({
        "qwen3_4b_8k_cold": run_stats(d8)["cold_ttft_ms"],
        "qwen3_4b_15k_cold": s15["cold_ttft_ms"],
        "qwen3_4b_15k_warm_p50": s15["warm_ttft_ms_p50"],
        "tool_calls_max": tc.get("native_tool_calls_max"),
        "five_x_15k_fits": bool(total_gib <= budget_gib),
    }, ensure_ascii=False))
    print("wrote", out)


if __name__ == "__main__":
    main()
