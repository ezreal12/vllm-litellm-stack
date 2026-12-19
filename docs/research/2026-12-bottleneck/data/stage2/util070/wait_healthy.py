#!/usr/bin/env python3
"""Poll a docker container's health status until healthy or a timeout."""
import json
import subprocess
import sys
import time


def main():
    container = sys.argv[1] if len(sys.argv) > 1 else "local-llm-vllm"
    timeout = float(sys.argv[2]) if len(sys.argv) > 2 else 420.0
    started = time.time()
    health = "unknown"
    while time.time() - started < timeout:
        out = subprocess.run(
            ["docker", "inspect", "--format",
             "{{if .State.Health}}{{.State.Health.Status}}{{else}}{{.State.Status}}{{end}}",
             container],
            capture_output=True, text=True)
        health = out.stdout.strip()
        if health == "healthy":
            break
        time.sleep(5)
    print(json.dumps({"container": container, "health": health,
                      "wait_s": round(time.time() - started, 1)}))


if __name__ == "__main__":
    main()
