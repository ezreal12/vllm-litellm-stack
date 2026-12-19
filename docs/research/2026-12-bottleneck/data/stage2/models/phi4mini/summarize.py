#!/usr/bin/env python3
"""Build experiment_summary.json for Stage 2 ID7 M3 (Phi-4-mini) from raw JSONs."""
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


def load(name, base=None):
    with open(os.path.join(base or HERE, name), encoding="utf-8") as fh:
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
    runs = doc.get("runs", [])
    cold = [v for r in runs if r.get("cold") for v in r["ttft_values_ms"]]
    warm = [v for r in runs if not r.get("cold") for v in r["ttft_values_ms"]]
    return {
        "success": doc.get("aggregate", {}).get("success_total"),
        "total": doc.get("aggregate", {}).get("streams_total"),
        "success_rate": doc.get("aggregate", {}).get("success_rate"),
        "prompt_tokens_actual_min": min(r["prompt_tokens_actual"] for r in runs),
        "prompt_tokens_actual_max": max(r["prompt_tokens_actual"] for r in runs),
        "ttft_ms_values": [round(v, 2) for v in (cold + warm)],
        "ttft_ms_p50": round(pct(cold + warm, 0.50), 2),
        "ttft_ms_p95": round(pct(cold + warm, 0.95), 2),
        "cold_ttft_ms": round(cold[0], 2) if cold else None,
        "warm_ttft_ms_p50": round(pct(warm, 0.50), 2) if warm else None,
        "warm_ttft_ms_p95": round(pct(warm, 0.95), 2) if warm else None,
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
    d8 = load("phi4mini_8k.json")
    d15 = load("phi4mini_15k.json")
    d5 = load("phi4mini_5x15k.json")
    d7 = load("baseline7b_15k.json", os.path.join(HERE, "..", "coder3b"))
    tc = load("tool_calls_probe.json")
    boot = load("boot_facts.json")
    free = load("free_after_5x15k.json")

    s8, s15, s5, s7 = stat(d8), stat(d15), stat(d5), stat(d7)

    kv_per_token_kib = 128
    five_tokens = 5 * 15307
    five_kv_gib = round(five_tokens * kv_per_token_kib / 1024 / 1024, 3)
    weights_gib = boot["model_loading_gib"]
    total_gib = round(five_kv_gib + weights_gib, 3)
    budget_gib = round(0.90 * gpu()["memory_total_mib"] / 1024, 3)
    concurrency_15k = round(boot["max_concurrency_32k"] * 32768 / 15307, 2)

    files = [f for f in sorted(os.listdir(HERE))
             if f.endswith(".json") and f != "experiment_summary.json"]
    summary = {
        "schema": "stage2-id7-phi4mini-summary/v1",
        "task": "w5c · wave 7 · Stage 2 ID7 M3",
        "run": "run_inst_af82cb368efc40538611_64",
        "captured_at": subprocess.check_output(
            ["python", "-c", "import time;print(time.strftime('%Y-%m-%dT%H:%M:%S%z'))"],
            text=True).strip(),
        "git_sha": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip(),
        "gpu": gpu(),
        "image": {"tag": boot["image"], "id": boot["image_id"]},
        "container": {"name": boot["container"], "port_host": 18002,
                      "state_after_restore": "stopped (logs preserved)",
                      "removed": False},
        "license": {
            "model": "microsoft/Phi-4-mini-instruct",
            "license": "MIT",
            "commercial_use": True,
            "sources": [
                "https://huggingface.co/microsoft/Phi-4-mini-instruct/raw/main/README.md (fetched 2026-12-03)",
                "docs/research/2026-12-bottleneck/sources/models/S03-phi-4-mini-instruct.md:16-17",
                "docs/research/2026-12-bottleneck/D-models.md",
            ],
            "verbatim": "license: mit / The model is licensed under the MIT license.",
        },
        "boot": boot,
        "parser": {
            "name": "phi4_mini_json",
            "evidence": "vllm/vllm-openai:v0.11.0 tool_parsers/phi4mini_tool_parser.py:23 registers it; line 53 regex functools\\[(.*?)\\]",
            "chat_template": "tool_chat_template_phi4_mini.jinja (vLLM examples, v0.11.0)",
            "why_not_hermes": "default HF Phi-4-mini chat_template only wraps tools in <|tool|>...</|tool|>; hermes expects <tool_call>...</tool_call>. The dedicated phi4_mini_json parser reads functools[...] which the vLLM phi4-mini example template instructs.",
        },
        "measurements": {
            "phi4mini_8k": s8,
            "phi4mini_15k": s15,
            "phi4mini_5x15k_seqs1": s5,
            "baseline7b_15k_apc_on": s7,
        },
        "tool_calls": {
            "probe": "probe_native_phi4mini.py",
            "model": "local-phi4-mini",
            "models_status": tc.get("models_status"),
            "chat_status": tc.get("chat_status"),
            "native_tool_calls_max": tc.get("native_tool_calls_max"),
            "variants": [{"label": v.get("label"), "status": v.get("status"),
                          "tool_calls": v.get("tool_calls"), "names": v.get("names"),
                          "finish_reason": v.get("finish_reason")}
                         for v in tc.get("tool_variants", [])],
            "native_ok": tc.get("direct_native_tools_ok"),
        },
        "five_x_15k_feasibility": {
            "measured_run": "phi4mini_5x15k.json (max-num-seqs=1, so requests serialized)",
            "success": "5/5",
            "ttft_ms_p95_measured": s5["ttft_ms_p95"],
            "kv_peak_measured_pct": s5["kv_cache_usage_peak_max"],
            "free_after_load_mib": free["after_10s"]["memory_free_mib"],
            "vllm_reported_max_concurrency_32k": boot["max_concurrency_32k"],
            "implied_max_concurrency_15k": concurrency_15k,
            "kv_arithmetic": {
                "kv_per_token_kib": kv_per_token_kib,
                "kv_per_token_kib_from_boot": round(
                    boot["available_kv_cache_memory"] * 1024 * 1024 / boot["gpu_kv_cache_tokens"], 2),
                "five_by_15307_tokens_gib": five_kv_gib,
                "weights_gib": weights_gib,
                "total_gib": total_gib,
                "budget_gib": budget_gib,
                "fits": total_gib <= budget_gib,
            },
            "note": "5 concurrent requests completed 5/5, but max-num-seqs=1 serialized them. KV arithmetic and the engine's 1.74x@32k concurrency statement (~3.7x@15k) show 5 simultaneous sequences do not fit the 0.90 budget.",
        },
        "baseline_comparison": {
            "canon_l04": {"prompt_tokens": 16039, "ttft_ms": 6354,
                          "source": "docs/CANON.md:39 (L-04, warm single, nonce cache avoidance)"},
            "direct_7b_15k_this_run": {
                "prompt_tokens": s7["prompt_tokens_actual_min"],
                "cold_ttft_ms": s7["cold_ttft_ms"],
                "warm_ttft_ms_p50": s7["warm_ttft_ms_p50"],
                "warm_ttft_ms_p95": s7["warm_ttft_ms_p95"],
                "apc_on": True,
            },
            "phi4mini_15k_cold_ttft_ms": s15["cold_ttft_ms"],
            "ratio_7b_cold_over_phi4mini": round(s7["cold_ttft_ms"] / s15["cold_ttft_ms"], 3),
            "ratio_canon_over_phi4mini": round(6354 / s15["cold_ttft_ms"], 3),
        },
        "restore": {
            "compose_ps": "compose_ps_final.log",
            "phase2_check": "phase2_check_final.log",
            "phase2_result": "OK (10 pass, 0 fail, 0 skip)",
            "vllm_health": "healthy",
            "vllm_health_wait_s": 40.8,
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
    print(json.dumps({
        "measurements": summary["measurements"],
        "five_x_15k_feasibility": summary["five_x_15k_feasibility"],
        "baseline_comparison": summary["baseline_comparison"],
        "tool_calls": summary["tool_calls"],
    }, ensure_ascii=False, indent=2))
    print("wrote", out)


if __name__ == "__main__":
    main()
