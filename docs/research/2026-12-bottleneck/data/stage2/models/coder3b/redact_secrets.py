#!/usr/bin/env python3
"""Redact secrets from every file under this directory without printing them.

Rules:
  * `--api-key <value>` / `--api-key=<value>` / JSON list form -> `--api-key ***`
  * `Bearer <token>` -> `Bearer ***`
  * `sk-...` -> `sk-***`
  * 64-hex values only in a key/token/secret context -> `***` (hashes kept)

Then a scan prints only counts/paths, never a matched value.
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))

API_FLAG = re.compile(r"(--(?:vllm-)?api-key)([\s\"',:=]{1,6})([A-Za-z0-9_\-\.]{16,})")
BEARER = re.compile(r"(Bearer\s+)([A-Za-z0-9_\-\.=]{8,})")
SK = re.compile(r"\bsk-[A-Za-z0-9_\-]{8,}")
HEXCTX = re.compile(
    r"(?i)((?:api[_-]?key|token|secret|authorization|bearer)[^\n]{0,40}?)\b[0-9a-f]{64}\b"
)

TEXT_EXT = {".json", ".txt", ".log", ".py", ".yml", ".yaml", ".md"}


def redact(text):
    text, n1 = API_FLAG.subn(r"\1\2***", text)
    text, n2 = BEARER.subn(r"\1***", text)
    text, n3 = SK.subn(r"sk-***", text)
    text, n4 = HEXCTX.subn(r"\1***", text)
    return text, {"api_flag": n1, "bearer": n2, "sk": n3, "hex_key": n4}


def scan(text):
    api = len(API_FLAG.findall(text))
    bearer = len(BEARER.findall(text))
    hexkey = len(HEXCTX.findall(text))
    return {"api_flag": api, "bearer": bearer, "hex_key": hexkey}


def main():
    changed = []
    for name in sorted(os.listdir(HERE)):
        path = os.path.join(HERE, name)
        if not os.path.isfile(path) or os.path.splitext(name)[1].lower() not in TEXT_EXT:
            continue
        with open(path, encoding="utf-8", errors="replace") as fh:
            text = fh.read()
        new, counts = redact(text)
        if new != text:
            with open(path, "w", encoding="utf-8", newline="") as fh:
                fh.write(new)
            changed.append((name, counts))

    print("changed_files=%d" % len(changed))
    for name, counts in changed:
        print("  %s %s" % (name, counts))

    remaining = []
    for name in sorted(os.listdir(HERE)):
        path = os.path.join(HERE, name)
        if not os.path.isfile(path) or os.path.splitext(name)[1].lower() not in TEXT_EXT:
            continue
        with open(path, encoding="utf-8", errors="replace") as fh:
            text = fh.read()
        got = scan(text)
        if any(got.values()):
            remaining.append((name, got))
    print("remaining_secret_patterns=%d" % len(remaining))
    for name, got in remaining:
        print("  %s %s" % (name, got))
    return 1 if remaining else 0


if __name__ == "__main__":
    raise SystemExit(main())
