#!/usr/bin/env python3
"""Collapse the two Stage-2 ID6 arms into one compact summary JSON.

Inputs (all in this directory):
  util070_15k_apcoff.json          measure_5stream_v3 raw JSON, util 0.70, APC off
  util090_baseline_15k_apcoff.json measure_5stream_v3 raw JSON, util 0.90, APC off
  util070_apcoff_free10s.json      nvidia-smi free (immediate + after 10 s)
  util090_apcoff_free10s.json      nvidia-smi free (immediate + after 10 s)

Pool sizes are the boot-log values (KV cache size lines), not derived:
  util 0.70 -> 105,232 tokens   (Available KV cache memory 5.62 GiB)
  util 0.90 -> 164,880 tokens   (Available KV cache memory 8.81 GiB)
Idle free values are the nvidia-smi samples taken right after each boot, before
the load (util 0.70: 3,898 MiB; util 0.90: 594 MiB).
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def load(name):
    with open(os.path.join(HERE, name), "r", encoding="utf-8") as fh:
        return json.load(fh)


def arm(arm_name, measure_file, free_file, pool_tokens, idle_free):
    d = load(measure_file)
    free = load(free_file)
    agg = d["aggregate"]
    runs = d["runs"]
    peak_frac = agg["kv_cache_usage_peak_max"]
    return {
        "arm": arm_name,
        "measure_json": measure_file,
        "free_json": free_file,
        "timestamp": d["timestamp"],
        "command": d["command"],
        "git_sha": d["git_sha"],
        "script_path": d.get("script_path"),
        "script_sha256": d["script_sha256"],
        "config": d["config"],
        "applied_flags_note": d.get("applied_flags"),
        "pool_kv_tokens": pool_tokens,
        "idle_free_mib": idle_free,
        "success_total": agg["success_total"],
        "streams_total": agg["streams_total"],
        "success_rate": agg["success_rate"],
        "prompt_tokens_actual_per_run": [r["prompt_tokens_actual"] for r in runs],
        "ttft_ms_p50_runs": [r["ttft_ms_p50"] for r in runs],
        "ttft_ms_p95_runs": [r["ttft_ms_p95"] for r in runs],
        "ttft_ms_p95_worst": max(r["ttft_ms_p95"] for r in runs),
        "itl_ms_p95_runs": [r["itl_ms_p95"] for r in runs],
        "itl_ms_p95_worst": max(r["itl_ms_p95"] for r in runs),
        "kv_cache_usage_peak_frac_runs": [r["kv_cache_usage_peak"] for r in runs],
        "kv_cache_usage_peak_frac_worst": peak_frac,
        "kv_peak_tokens_worst": round(peak_frac * pool_tokens),
        "queue_time_p95_s_runs": [r["request_queue_time_p95_s"] for r in runs],
        "tok_per_s_total_runs": [r["tok_per_s_total"] for r in runs],
        "tok_per_s_stream_min_runs": [r["tok_per_s_stream_min"] for r in runs],
        "prefix_cache_hits_delta_runs": [r.get("prefix_cache_hits_delta") for r in runs],
        "prefix_cache_queries_delta_runs": [r.get("prefix_cache_queries_delta") for r in runs],
        "free_immediate_mib": free["immediate"]["memory_free_mib"],
        "free_after_10s_mib": free["after_10s"]["memory_free_mib"],
        "free_sample_timestamps": [free["immediate"]["timestamp"],
                                   free["after_10s"]["timestamp"]],
    }


def main():
    a070 = arm("util0.70_apcoff", "util070_15k_apcoff.json",
               "util070_apcoff_free10s.json", 105232, 3898)
    a090 = arm("util0.90_apcoff", "util090_baseline_15k_apcoff.json",
               "util090_apcoff_free10s.json", 164880, 594)

    claim_free = 3697
    summary = {
        "experiment": "Stage 2 ID6 - 5x15k at GPU_MEM_UTIL=0.70",
        "harness": "infra/scripts/measure_5stream_v3.py via "
                   "data/stage2/util070/run_direct_vllm.py (direct vLLM :18000)",
        "control": "prefix caching disabled in BOTH arms so the harness's fixed "
                   "shared prefix is not deduped; this emulates 5 disjoint 15k "
                   "prompts (the 5x15k worst case, plan arithmetic 5x15360=76800 tokens)",
        "prompt_tokens_nominal": 15360,
        "actual_prompt_tokens_per_stream": a070["prompt_tokens_actual_per_run"],
        "max_tokens": a070["max_tokens"] if "max_tokens" in a070 else
                      a070["config"]["max_tokens"],
        "repeats": a070["config"]["repeats"],
        "arms": {"util0.70": a070, "util0.90": a090},
        "free_3697_claim_check": {
            "claim_free_mib": claim_free,
            "observed_util070_free_after_10s_mib": a070["free_after_10s_mib"],
            "delta_mib": a070["free_after_10s_mib"] - claim_free,
            "delta_pct": round((a070["free_after_10s_mib"] - claim_free)
                               / claim_free * 100.0, 1),
            "claim_context": "C01 3-concurrent 24k, util0.70 (A-baseline.md:25-26); "
                             "this run is 5-concurrent 15k APC-off",
            "gate_free_ge_1024": a070["free_after_10s_mib"] >= 1024,
        },
        "delta_util070_minus_util090": {
            "ttft_ms_p95_worst": round(a070["ttft_ms_p95_worst"]
                                       - a090["ttft_ms_p95_worst"], 1),
            "itl_ms_p95_worst": round(a070["itl_ms_p95_worst"]
                                      - a090["itl_ms_p95_worst"], 1),
            "free_after_10s_mib": a070["free_after_10s_mib"]
                                  - a090["free_after_10s_mib"],
            "kv_peak_tokens_worst": a070["kv_peak_tokens_worst"]
                                    - a090["kv_peak_tokens_worst"],
        },
    }
    out = os.path.join(HERE, "experiment_summary.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(summary, fh, ensure_ascii=False, indent=2)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
