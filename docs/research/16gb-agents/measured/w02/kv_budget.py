"""KV cache budget calculator for 16GB-class GPU (RTX 5060 Ti 16GB).

Formula source: 2 * L * n_kv * d_h * bytes * T * B  (K and V stored separately)
MLA variant:     L * (kv_lora_rank + qk_rope_head_dim) * bytes * T * B
All model configs read from public HuggingFace config.json (see calc doc Sources).
"""
import json

KiB = 1024
MiB = 1024 ** 2
GiB = 1024 ** 3

# (name, layers, kv_heads, head_dim, sliding_window_or_None, kind)
MODELS = [
    ("Llama-3.1-8B",        32, 8, 128, None, "gqa"),
    ("Qwen2.5-7B",          28, 4, 128, None, "gqa"),
    ("Qwen2.5-14B",         48, 8, 128, None, "gqa"),
    ("Mistral-7B-v0.1",     32, 8, 128, 4096, "gqa_swa"),
    ("DeepSeek-V2-Lite",    27, None, None, None, "mla"),  # 512 + 64 = 576 elem
]
MLA_ELEMS = 512 + 64          # kv_lora_rank + qk_rope_head_dim
DTYPES = [("fp16/bf16", 2.0), ("fp8/int8", 1.0), ("q4 (4-bit)", 0.5)]

CONTEXTS = [32768, 65536, 131072]
AGENTS = 5

out = {"contexts": CONTEXTS, "agents": AGENTS, "models": []}


def per_token_bytes(layers, kv, dh, kind, bpe):
    if kind == "mla":
        return layers * MLA_ELEMS * bpe
    return 2 * layers * kv * dh * bpe


def eff_tokens(ctx, swa):
    """SWA caps the cache: a rolling buffer of window size stops growing."""
    if swa is not None:
        return min(ctx, swa)
    return ctx


for name, L, kv, dh, swa, kind in MODELS:
    entry = {"model": name, "layers": L, "kv_heads": kv, "head_dim": dh,
             "sliding_window": swa, "kind": kind, "per_token": {}, "totals": {}}
    for dname, bpe in DTYPES:
        ptb = per_token_bytes(L, kv, dh, kind, bpe)
        entry["per_token"][dname] = {
            "bytes": round(ptb),
            "KiB": round(ptb / KiB, 2),
            "MiB": round(ptb / MiB, 4),
        }
    # bf16 table at 3 contexts, single agent and 5 agents
    ptb = per_token_bytes(L, kv, dh, kind, 2.0)
    for ctx in CONTEXTS:
        t = eff_tokens(ctx, swa)
        one = ptb * t
        entry["totals"][str(ctx)] = {
            "effective_tokens": t,
            "one_agent_GiB": round(one / GiB, 3),
            "five_agents_GiB": round(one * AGENTS / GiB, 3),
            "five_agents_plus_8GiB_weights_GiB": round(one * AGENTS / GiB + 8.0, 3),
        }
    out["models"].append(entry)

# ---- measured VRAM budget on this PC (nvidia-smi, 2026-11-27) ----
TOTAL_MiB = 16311
RESERVED_MiB = 261
IDLE_USED_MiB = 1047
SMI_FREE_MiB = 15004      # nvidia-smi 'memory.free' as reported
assert abs((TOTAL_MiB - IDLE_USED_MiB) - SMI_FREE_MiB - RESERVED_MiB) <= 2, "reserved bookkeeping"
out["vram_budget"] = {
    "total_MiB": TOTAL_MiB,
    "driver_reserved_MiB": RESERVED_MiB,
    "idle_used_MiB": IDLE_USED_MiB,
    "smi_free_MiB": SMI_FREE_MiB,
    "total_minus_used_MiB": TOTAL_MiB - IDLE_USED_MiB,
    "usable_after_idle_GiB": round(SMI_FREE_MiB / 1024, 2),
    "pct_usable_of_nominal_16GB": round(SMI_FREE_MiB / (16 * 1024) * 100, 1),
    "pct_usable_of_reported_total": round(SMI_FREE_MiB / TOTAL_MiB * 100, 1),
    "desktop_overhead_MiB": IDLE_USED_MiB,
    "desktop_overhead_pct_of_total": round(IDLE_USED_MiB / TOTAL_MiB * 100, 1),
}

# ---- decode bandwidth bound: tok/s = BW / bytes_read_per_token ----
BW_GBps = 448.0  # GB/s, RTX 5060 Ti 16GB GDDR7 128-bit @ 28 Gbps
out["decode_bound"] = {}
for m in [4.0, 5.0, 8.03, 14.7]:
    for util in [0.70, 0.85]:
        out["decode_bound"][f"{m}B_q4_util{int(util*100)}"] = round(
            BW_GBps * util / m, 1)
for m, gb in [("Llama-3.1-8B Q4_K_M (5.3 GiB)", 5.3),
              ("Llama-3.1-8B Q6_K (~6.6 GiB)", 6.6),
              ("Qwen2.5-14B Q4_K_M (~9.0 GiB)", 9.0)]:
    out["decode_bound"][m] = {"weight_GiB": gb,
                              "bound_tok_per_s_at_448GBps": round(BW_GBps / gb, 1),
                              "bound_tok_per_s_at_70pct": round(BW_GBps * 0.70 / gb, 1)}

# ---- prefill FLOPs for 64k, Llama-3.1-8B ----
P = 8.03e9
L_, H, DH, T = 32, 32, 128, 65536
linear = 2 * P * T
attn_scores = 2 * L_ * H * DH * T * T
attn_av = 2 * L_ * H * DH * T * T
total = linear + attn_scores + attn_av
out["prefill_64k_llama31_8b"] = {
    "linear_TFLOP": round(linear / 1e12, 1),
    "attn_QK_TFLOP": round(attn_scores / 1e12, 1),
    "attn_AV_TFLOP": round(attn_av / 1e12, 1),
    "total_PFLOP": round(total / 1e15, 3),
    "attn_share_pct": round((attn_scores + attn_av) / total * 100, 1),
    "seconds_at_30_TFLOPS": round(total / 30e12, 1),
    "seconds_at_50_TFLOPS": round(total / 50e12, 1),
    "seconds_at_100_TFLOPS": round(total / 100e12, 1),
}

# linearity check: 64k vs 8k prefill FLOPs ratio
T8 = 8192
l8 = 2 * P * T8
a8 = 2 * (2 * L_ * H * DH * T8 * T8)
out["prefill_scaling"] = {
    "8k_total_PFLOP": round((l8 + a8) / 1e15, 4),
    "64k_total_PFLOP": round(total / 1e15, 4),
    "ratio_64k_over_8k": round(total / (l8 + a8), 2),
    "tokens_ratio": 8.0,
}

# ---- capacity verdict: how many 32k agents fit before weights ----
out["agents_32k_that_fit"] = {}
for e in out["models"]:
    one = e["totals"]["32768"]["one_agent_GiB"]
    if one > 0:
        out["agents_32k_that_fit"][e["model"]] = {
            "kv_per_agent_GiB": one,
            "agents_in_15.0GiB_kv_only": int(15.0 // one),
            "agents_in_10.0GiB_kv_only": int(10.0 // one),
        }

print(json.dumps(out, indent=2))
with open("docs/research/16gb-agents/measured/w02/kv_budget.json", "w") as f:
    json.dump(out, f, indent=2)
