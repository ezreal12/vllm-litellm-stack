"""Compose the 3-rep g14 result from the three split --reps 1 JSONs.

Why split: bench_5x15k_fix.py has no inter-rep sleep, so a single --reps 3 call
cannot guarantee the required 60 s between reps (execute-commands.md S4 note).
Each rep was run as its own --reps 1 call with 60 s of idle in between, then this
script concatenates runs[] and recomputes the aggregate with the harness's own
aggregate() function, so no number is invented.

It also records the strict D01 axes exactly as the task defines them:
concurrency>=5, prompt>=14592, output p95>=972, success>=0.999,
TTFT p95<=25000, free>=1024.
"""
import datetime
import importlib.util
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
METRICS = os.path.join(HERE, "metrics")
BENCH = os.path.normpath(os.path.join(
    HERE, "..", "..", "..", "..", "..", "..",
    ".opencode", "state", "ornith15-iquest", "bench_5x15k_fix.py"))

spec = importlib.util.spec_from_file_location("bench5", BENCH)
bench = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bench)

REPS = ["g14-ornith-b4096-u085-r3-rep0",
        "g14-ornith-b4096-u085-r3-rep1",
        "g14-ornith-b4096-u085-r3-rep2"]

payloads = []
for label in REPS:
    path = os.path.join(METRICS, label + ".json")
    with open(path, encoding="utf-8") as fh:
        payloads.append(json.load(fh))

runs = []
for payload in payloads:
    runs.extend(payload["runs"])

STRICT = {
    "concurrency": lambda r: r["streams"] >= 5,
    "prompt_ge_14592": lambda r: (r.get("prompt_tokens_p50") or 0) >= 14592,
    "output_p95_ge_972": lambda r: (r.get("output_tokens_p95") or 0) >= 972,
    "success_ge_0999": lambda r: (r.get("success_rate") or 0) >= 0.999,
    "ttft_p95_le_25000": lambda r: (r.get("ttft_ms_p95") is not None
                                   and r["ttft_ms_p95"] <= 25000),
    "free_ge_1024": lambda r: (r.get("vram_free_min_mib") is not None
                              and r["vram_free_min_mib"] >= 1024),
}
strict_reps = []
for run in runs:
    axes = {name: bool(fn(run)) for name, fn in STRICT.items()}
    strict_reps.append({
        "rep": run["rep"],
        "source_label": REPS[run["rep"]],
        "cache_state": run["cache_state"],
        "streams": run["streams"],
        "success": run["success"],
        "prompt_tokens_p50": run.get("prompt_tokens_p50"),
        "output_tokens_p95": run.get("output_tokens_p95"),
        "success_rate": run.get("success_rate"),
        "ttft_ms_p95": run.get("ttft_ms_p95"),
        "vram_free_min_mib": run.get("vram_free_min_mib"),
        "axes": axes,
        "d01_strict": all(axes.values()),
        "d01_harness_overall": run.get("d01", {}).get("overall"),
        "d01_harness_checks": {k: v.get("pass") for k, v
                               in run.get("d01", {}).get("checks", {}).items()},
        "finish_reason_counts": run.get("finish_reason_counts"),
    })

base = dict(payloads[0])
base.update({
    "label": "g14-ornith-b4096-u085-r3",
    "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "command": ("composed by s4-compose.py from three --reps 1 calls "
                "(rep0 cold, rep1/rep2 warm, 60 s idle between): "
                + " ; ".join(p["command"] for p in payloads)),
    "composition_note": ("--reps 3 was split into three --reps 1 calls because "
                         "bench_5x15k_fix.py has no inter-rep sleep; runs[] are "
                         "the three source runs, aggregate is the harness's own "
                         "aggregate() over them."),
    "config": dict(payloads[0]["config"], reps=3),
    "runs": runs,
    "aggregate": bench.aggregate(runs),
    "source_jsons": [os.path.join(METRICS, label + ".json") for label in REPS],
    "d01_strict": {
        "thresholds": {
            "concurrency": ">= 5",
            "prompt_tokens_p50": ">= 14592",
            "output_tokens_p95": ">= 972",
            "success_rate": ">= 0.999",
            "ttft_ms_p95": "<= 25000",
            "vram_free_min_mib": ">= 1024",
        },
        "reps": strict_reps,
        "d01_all_reps_pass_strict": all(r["d01_strict"] for r in strict_reps),
    },
    "artifacts": {
        "json": os.path.join(METRICS, "g14-ornith-b4096-u085-r3.json"),
        "source_jsons": [os.path.join(METRICS, label + ".json")
                         for label in REPS],
        "source_nvidia_smi_csv": os.path.join(METRICS, "nvidia-smi.csv"),
    },
})
base.pop("trace_enabled", None)

out = os.path.join(METRICS, "g14-ornith-b4096-u085-r3.json")
with open(out, "w", encoding="utf-8", newline="\n") as fh:
    json.dump(base, fh, ensure_ascii=False, indent=2)
    fh.write("\n")

print("wrote", out)
print("aggregate.d01_all_reps_pass =", base["aggregate"]["d01_all_reps_pass"])
print("d01_all_reps_pass_strict   =", base["d01_strict"]["d01_all_reps_pass_strict"])
for row in strict_reps:
    print(row["rep"], row["cache_state"],
          "prompt=%.1f" % row["prompt_tokens_p50"],
          "out95=%.1f" % row["output_tokens_p95"],
          "succ=%.3f" % row["success_rate"],
          "ttft95=%.1f" % row["ttft_ms_p95"],
          "free=%s" % row["vram_free_min_mib"],
          "strict=%s" % row["d01_strict"],
          "harness=%s" % row["d01_harness_overall"],
          "finish=%s" % row["finish_reason_counts"])
