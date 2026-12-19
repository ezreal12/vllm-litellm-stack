#!/usr/bin/env python3
"""Run measure_5stream_v3 against the ID7 direct vLLM endpoint (:18001).

The vLLM key is read in-process from infra/.env via the harness's own
`_load_dotenv()` and injected into the parsed argv ONLY inside this process.
It is never written to disk, never passed on the shell command line, and the
harness redacts it from every error string. The key is never printed.

Usage (same flags as measure_5stream_v3, without --api-key):
  python run_direct_vllm.py --streams 1 --prompt-tokens 15360 --max-tokens 256 \
    --repeats 5 --no-cold-reset --vllm-container=local-llm-vllm-coder3b \
    --base-url=http://127.0.0.1:18001/v1 --vllm-base-url=http://127.0.0.1:18001 \
    --model=local-coder3b --out=<path>
"""
import os
import sys

_THIS = os.path.dirname(os.path.abspath(__file__))


def _repo_root(start):
    cur = start
    while cur and not os.path.isdir(os.path.join(cur, "infra", "scripts")):
        parent = os.path.dirname(cur)
        if parent == cur:
            break
        cur = parent
    return cur


_SCRIPTS = os.path.join(_repo_root(_THIS), "infra", "scripts")
sys.path.insert(0, _SCRIPTS)

import measure_5stream_v3 as m  # noqa: E402


def main():
    key = (m._load_dotenv().get("VLLM_API_KEY") or "").strip()
    if not key:
        sys.stderr.write("error: VLLM_API_KEY not found in infra/.env\n")
        return 2
    for arg in sys.argv[1:]:
        if arg == "--api-key" or arg.startswith("--api-key="):
            sys.stderr.write("error: do not pass --api-key to this wrapper\n")
            return 2
    argv = list(sys.argv[1:]) + ["--api-key", key, "--vllm-api-key", key]
    return m.main(argv)


if __name__ == "__main__":
    sys.exit(main())
