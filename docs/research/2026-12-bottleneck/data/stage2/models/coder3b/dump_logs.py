#!/usr/bin/env python3
"""Save the ID7 container log with the API key redacted, then it is safe to
remove the temporary container. The key is never printed or stored."""
import os
import re
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
CONTAINER = "local-llm-vllm-coder3b"
API_KEY_RE = re.compile(r"('api_key'\s*:\s*)\[[^\]]*\]")


def main():
    raw = subprocess.check_output(["docker", "logs", CONTAINER],
                                  text=True, stderr=subprocess.STDOUT)
    red = API_KEY_RE.sub(r"\1['***']", raw)
    red = re.sub(r'("api_key"\s*:\s*)"[^"]*"', r'\1"***"', red)
    out = os.path.join(HERE, "container_log_full_redacted.txt")
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(red)
    print("wrote", out, "bytes=%d" % len(red.encode("utf-8")))


if __name__ == "__main__":
    main()
