#!/usr/bin/env python3
"""Produce a sanitized copy of the vLLM docker logs and verify no key remains.

The vLLM v0.11.0 boot log prints the serving key in its "non-default args" line
(``'api_key': ['<secret>']``). This script reads ``docker logs local-llm-vllm``
in memory, replaces key-shaped material, and writes ONLY the sanitized text.

It never prints, echoes, or writes the raw secret. Output is counts and paths.

Redactions:
  * ``--api-key <token>``            -> ``--api-key ***``
  * ``api_key:``/``api-key=``/``apikey:`` + value (quoted or bare) -> ``***``
  * ``Bearer <token>``               -> ``Bearer ***``
  * any 64-hex token                 -> ``***``

Verification (on the sanitized text and on every file under this directory):
  * ``--api-key`` followed by a non-``***`` token
  * ``api_key`` assignment with a non-``***`` value
  * any 64-hex token
  * ``Bearer`` followed by a non-``***`` token
All must be 0.
"""
import json
import os
import re
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
CONTAINER = "local-llm-vllm"
OUT = os.path.join(HERE, "vllm_boot_log_sanitized.log")
SELF = os.path.basename(__file__)

RE_CLI = re.compile(r"(--api-key[=\s]+)(\S+)", re.IGNORECASE)
RE_ASSIGN = re.compile(
    r"(api[_-]?key['\"]?\s*[:=]\s*\[?\s*['\"]?)([^\s'\"\]}]{6,})",
    re.IGNORECASE,
)
RE_BEARER = re.compile(r"(Bearer\s+)(\S+)", re.IGNORECASE)
RE_HEX64 = re.compile(r"\b[0-9a-fA-F]{64}\b")

# Residual detectors: require a LONG (>=16 key-char) token so code literals
# such as `--api-key="` or `--api-key <token>` do not false-positive.
RES_CLI = re.compile(
    r"--api-key[=\s]+(?!\*\*\*)([A-Za-z0-9_\-]{16,})", re.IGNORECASE)
RES_ASSIGN = re.compile(
    r"api[_-]?key['\"]?\s*[:=]\s*\[?\s*['\"]?(?!\*\*\*)([A-Za-z0-9_\-]{16,})",
    re.IGNORECASE,
)
RES_BEARER = re.compile(
    r"Bearer\s+(?!\*\*\*)([A-Za-z0-9_\-\.]{16,})", re.IGNORECASE)
RES_HEX64 = re.compile(r"\b[0-9a-fA-F]{64}\b")


def sanitize(text):
    counts = {"cli": 0, "assign": 0, "bearer": 0, "hex64": 0}
    text, n = RE_CLI.subn(r"\1***", text)
    counts["cli"] += n
    text, n = RE_ASSIGN.subn(r"\1***", text)
    counts["assign"] += n
    text, n = RE_BEARER.subn(r"\1***", text)
    counts["bearer"] += n
    text, n = RE_HEX64.subn("***", text)
    counts["hex64"] += n
    return text, counts


def residual_counts(text):
    # 64-hex strings in the measure/summary JSONs are `script_sha256`
    # provenance, not secrets. Strip those fields before the hex64 check.
    text_no_sha = re.sub(
        r"[\"']?[A-Za-z0-9_]*sha256[\"']?\s*[:=]\s*[\"']?[0-9a-fA-F]{64}[\"']?",
        "", text, flags=re.IGNORECASE)
    return {
        "cli_non_masked": len(RES_CLI.findall(text)),
        "api_key_non_masked": len(RES_ASSIGN.findall(text)),
        "bearer_non_masked": len(RES_BEARER.findall(text)),
        "hex64": len(RES_HEX64.findall(text_no_sha)),
    }


def main():
    proc = subprocess.run(
        ["docker", "logs", CONTAINER], capture_output=True, text=True,
        encoding="utf-8", errors="replace")
    raw = (proc.stdout or "") + (proc.stderr or "")
    sanitized, redactions = sanitize(raw)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(sanitized)

    # Scan the sanitized file plus every other readable file in this directory.
    scan = {}
    for name in sorted(os.listdir(HERE)):
        path = os.path.join(HERE, name)
        if not os.path.isfile(path) or name == SELF:
            continue
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as fh:
                body = fh.read()
        except OSError:
            continue
        scan[name] = residual_counts(body)

    result = {
        "container": CONTAINER,
        "raw_bytes": len(raw.encode("utf-8", "replace")),
        "sanitized_path": OUT,
        "sanitized_bytes": os.path.getsize(OUT),
        "redactions": redactions,
        "sanitized_file_residual": residual_counts(sanitized),
        "dir_scan_residual": scan,
        "dir_scan_all_zero": all(
            all(v == 0 for v in c.values()) for c in scan.values()),
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
