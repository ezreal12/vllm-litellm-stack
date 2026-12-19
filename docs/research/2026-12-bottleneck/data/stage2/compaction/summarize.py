#!/usr/bin/env python3
"""Summarize the three matrix JSONs (off/on16/on8) into one compact table.

TTFT p95 is reported twice: over all samples, and over "warm" samples (the first
repeat is often a cold clock / cold prefix cache). Small prompts make TTFT a weak
signal here; prompt_tokens is the primary compaction effect.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def pct(vals, q):
    vals = sorted(v for v in vals if isinstance(v, (int, float)))
    if not vals:
        return None
    k = max(1, math.ceil(q * len(vals))) - 1
    return round(vals[min(k, len(vals) - 1)], 2)


def warm(vals):
    return vals[1:] if len(vals) > 1 else vals


def load(name):
    return json.load(open(os.path.join(HERE, name), encoding="utf-8"))


summary = {"schema": "stage2-compaction-summary/v1", "settings": {}}
for setting in ("off", "on16", "on8"):
    m = load("matrix_%s.json" % setting)
    rounds = m["rounds"]
    fx_pt = [r["fixture"]["prompt_tokens"] for r in rounds]
    fx_tt = [r["fixture"]["ttft_ms"] for r in rounds]
    tc_pt = [i["prompt_tokens"] for r in rounds for i in r["toolcall"]]
    tc_tt = [i["ttft_ms"] for r in rounds for i in r["toolcall"]]
    mt_pt = [i["prompt_tokens"] for r in rounds for i in r["multiturn"]]
    mt_tt = [i["ttft_ms"] for r in rounds for i in r["multiturn"]]
    tc_q = [sum(1 for i in r["toolcall"] if i["correct"]) for r in rounds]
    mt_q = [sum(1 for i in r["multiturn"] if i["correct"]) for r in rounds]
    needle = {}
    for r in rounds:
        for i in r["needle"]:
            needle[str(i["status"])] = needle.get(str(i["status"]), 0) + 1
    # warm: exclude repeat 0 for fixture; for items exclude the first repeat's samples
    tc_tt_warm = [i["ttft_ms"] for r in rounds[1:] for i in r["toolcall"]]
    mt_tt_warm = [i["ttft_ms"] for r in rounds[1:] for i in r["multiturn"]]
    summary["settings"][setting] = {
        "container_config": m["config_container"],
        "git_sha": m["git_sha"],
        "script_sha256": m["script_sha256"],
        "fixture": {
            "prompt_tokens": fx_pt,
            "prompt_tokens_mean": round(sum(fx_pt) / len(fx_pt), 1),
            "ttft_ms": fx_tt,
            "ttft_p50_ms": pct(fx_tt, 0.50),
            "ttft_p95_ms_all": pct(fx_tt, 0.95),
            "ttft_p95_ms_warm": pct(warm(fx_tt), 0.95),
            "canary_pass": sum(1 for r in rounds if r["fixture"]["canary_pass"]),
            "canary_total": len(rounds),
        },
        "toolcall": {
            "prompt_tokens_mean": round(sum(tc_pt) / len(tc_pt), 1),
            "ttft_p95_ms_all": pct(tc_tt, 0.95),
            "ttft_p95_ms_warm": pct(tc_tt_warm, 0.95),
            "quality_per_round": ["%d/6" % q for q in tc_q],
        },
        "multiturn": {
            "prompt_tokens_mean": round(sum(mt_pt) / len(mt_pt), 1),
            "ttft_p95_ms_all": pct(mt_tt, 0.95),
            "ttft_p95_ms_warm": pct(mt_tt_warm, 0.95),
            "quality_per_round": ["%d/4" % q for q in mt_q],
        },
        "needle_status_counts": needle,
    }

# before/after fix evidence
for label, name in (("unit_before", "unit_toolcall_preserve_BEFORE_FIX.json"),
                    ("unit_after", "unit_toolcall_preserve.json")):
    try:
        d = load(name)
        summary[label] = {
            "pass": d.get("pass"),
            "results": [{"max_messages": r["max_messages"],
                         "canary_in_summary": r["canary_in_summary"],
                         "tool_name_in_summary": r["tool_name_in_summary"],
                         "pass": r["pass"]} for r in d.get("results", [])],
        }
    except FileNotFoundError:
        summary[label] = None
for label in ("before_fix", "after_fix"):
    try:
        d = load("canary_%s.json" % label)
        summary["e2e_%s" % label] = {"status": d["status"], "prompt_tokens": d["prompt_tokens"],
                                     "canary_pass": d["canary_pass"], "content": d["content"]}
    except FileNotFoundError:
        summary["e2e_%s" % label] = None

open(os.path.join(HERE, "summary.json"), "w", encoding="utf-8").write(
    json.dumps(summary, ensure_ascii=False, indent=2))
print(json.dumps(summary, ensure_ascii=False, indent=2))
