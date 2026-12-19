#!/usr/bin/env python3
"""Generate infra/.env from infra/.env.example.

Reads the example file, keeps every comment and default value as-is, and fills
only the variables whose value is empty and whose name contains KEY or SECRET
with a fresh random token. Standard library only.

Exit codes:
    0  success (preview printed for --dry-run, or file written)
    1  error (missing example file, existing .env without --force, I/O failure)
"""

from __future__ import annotations

import argparse
import re
import secrets
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
INFRA_DIR = SCRIPT_DIR.parent
EXAMPLE_PATH = INFRA_DIR / ".env.example"
ENV_PATH = INFRA_DIR / ".env"

ASSIGNMENT = re.compile(r"^(?P<name>[A-Za-z_][A-Za-z0-9_]*)=(?P<value>.*)$")
SECRET_HINTS = ("KEY", "SECRET")
TOKEN_BYTES = 32


def is_secret_name(name: str) -> bool:
    upper = name.upper()
    return any(hint in upper for hint in SECRET_HINTS)


def generate_token() -> str:
    return secrets.token_urlsafe(TOKEN_BYTES)


def build_env_text(source: str) -> tuple[str, list[str]]:
    """Return the rendered text and the names of the variables that were filled."""
    output_lines: list[str] = []
    filled: list[str] = []

    for line in source.splitlines():
        match = ASSIGNMENT.match(line)
        if match is not None:
            name = match.group("name")
            value = match.group("value")
            if value.strip() == "" and is_secret_name(name):
                output_lines.append(f"{name}={generate_token()}")
                filled.append(name)
                continue
        output_lines.append(line)

    trailing_newline = "\n" if source.endswith("\n") or source == "" else ""
    return "\n".join(output_lines) + trailing_newline, filled


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Create infra/.env from infra/.env.example, filling empty "
            "KEY/SECRET variables with random tokens."
        )
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="print the result without writing infra/.env",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="overwrite infra/.env if it already exists",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    if not EXAMPLE_PATH.is_file():
        print(f"error: example file not found: {EXAMPLE_PATH}", file=sys.stderr)
        return 1

    if ENV_PATH.exists() and not args.force:
        print(
            f"error: {ENV_PATH} already exists; re-run with --force to overwrite",
            file=sys.stderr,
        )
        return 1

    try:
        source = EXAMPLE_PATH.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"error: cannot read {EXAMPLE_PATH}: {exc}", file=sys.stderr)
        return 1

    rendered, filled = build_env_text(source)

    if args.dry_run:
        print(rendered, end="")
        names = ", ".join(filled) if filled else "(none)"
        print(f"# dry-run: would write {ENV_PATH}", file=sys.stderr)
        print(f"# dry-run: generated values for: {names}", file=sys.stderr)
        return 0

    try:
        ENV_PATH.write_text(rendered, encoding="utf-8", newline="")
    except OSError as exc:
        print(f"error: cannot write {ENV_PATH}: {exc}", file=sys.stderr)
        return 1

    names = ", ".join(filled) if filled else "(none)"
    print(f"wrote {ENV_PATH}")
    print(f"generated values for: {names}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
