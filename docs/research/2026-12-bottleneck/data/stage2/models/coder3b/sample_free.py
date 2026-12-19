#!/usr/bin/env python3
"""Sample GPU memory.free right now and again after a delay, write JSON."""
import json
import subprocess
import sys
import time


def sample():
    out = subprocess.check_output([
        "nvidia-smi",
        "--query-gpu=memory.total,memory.used,memory.free,utilization.gpu,temperature.gpu,power.draw",
        "--format=csv,noheader,nounits",
    ], text=True).strip()
    parts = [p.strip() for p in out.split(",")]
    return {
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "memory_total_mib": int(float(parts[0])),
        "memory_used_mib": int(float(parts[1])),
        "memory_free_mib": int(float(parts[2])),
        "utilization_gpu_pct": float(parts[3]),
        "temperature_c": int(float(parts[4])) if parts[4] else None,
        "power_draw_w": float(parts[5]) if parts[5] else None,
    }


def main():
    label = sys.argv[1] if len(sys.argv) > 1 else "free"
    out_path = sys.argv[2] if len(sys.argv) > 2 else None
    now = sample()
    time.sleep(10)
    after10 = sample()
    rec = {"label": label, "immediate": now, "after_10s": after10}
    if out_path:
        with open(out_path, "w", encoding="utf-8") as fh:
            json.dump(rec, fh, ensure_ascii=False, indent=2)
    print(json.dumps(rec, ensure_ascii=False))


if __name__ == "__main__":
    main()
