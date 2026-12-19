#!/usr/bin/env python3
"""Run measure_5stream_v3 directly against the vLLM server (bypassing LiteLLM).

Why this wrapper exists:
  * The parent directive asks for a direct vLLM :18000 measurement so the
    LiteLLM `max_parallel_requests=5` slot cap cannot inject a gateway 429.
  * measure_5stream_v3 sends /chat/completions with `args.api_key`. If base_url
    is the vLLM server, that key must be VLLM_API_KEY, not LITELLM_MASTER_KEY.
  * The vLLM key is read in-process from infra/.env via the harness's own
    _load_dotenv() and injected into the parsed argv ONLY inside this process.
    It is never written to disk, never passed on the shell command line, and
    the harness redacts it from every error string.

Usage (same flags as measure_5stream_v3, without --api-key):
  python run_direct_vllm.py --streams 5 --prompt-tokens 15360 --max-tokens 256 \
    --repeats 3 --no-cold-reset --base-url http://127.0.0.1:18000/v1 \
    --vllm-base-url http://127.0.0.1:18000 --model=local-7b --out <path>
"""
import os
import sys

_THIS = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.abspath(os.path.join(_THIS, "..", "..", "..", "..", "..", ".."))
_SCRIPTS = os.path.join(_REPO, "infra", "scripts")
sys.path.insert(0, _SCRIPTS)

import measure_5stream_v3 as m  # noqa: E402


def main():
    key = (m._load_dotenv().get("VLLM_API_KEY") or "").strip()
    if not key:
        sys.stderr.write("error: VLLM_API_KEY not found in infra/.env\n")
        return 2
    # Reject a LITELLM token accidentally passed in; direct mode needs vLLM's key.
    for arg in sys.argv[1:]:
        if arg == "--api-key" or arg.startswith("--api-key="):
            sys.stderr.write("error: do not pass --api-key to this wrapper\n")
            return 2
    argv = list(sys.argv[1:]) + ["--api-key", key]
    return m.main(argv)


if __name__ == "__main__":
    sys.exit(main())
