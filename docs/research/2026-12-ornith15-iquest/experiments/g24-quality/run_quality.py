#!/usr/bin/env python3
"""Run coding-quality prompts against an OpenAI-compatible chat endpoint.

Reads a quality JSON file (a mapping id -> item, or a list of items, where an
item carries ``prompt`` or ``messages``), optionally calls
``{base-url}/chat/completions`` for every item, applies a small rubric, and
writes per-item ``response-NN.json`` files plus ``summary.json`` /
``summary.md`` into ``--out-dir``.

``--dry-run`` performs no network calls: it only prints the item ids and
prompt lengths and exits.

An API key is optional (``--api-key`` or the ``OPENAI_API_KEY`` environment
variable). It is sent as a Bearer header when present and never printed.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

DEFAULT_MAX_TOKENS = 1024
DEFAULT_TIMEOUT = 600.0
DEFAULT_BASE_URL = "http://127.0.0.1:8000"
REPEAT_LIMIT = 10
LIST_KEYS = ("items", "cases", "prompts", "examples", "data")

RUBRIC_KEYS = (
    "non_empty",
    "has_code_fence",
    "last_code_fence_closed",
    "no_line_repeated_10x",
    "finish_reason_recorded",
)


# --------------------------------------------------------------------------
# input loading
# --------------------------------------------------------------------------

def load_items(path: str) -> list[dict]:
    """Return ``[{"id": str, "item": dict}, ...]`` from a quality JSON file."""
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)

    entries: list[dict] = []

    def add(item_id: object, item: object, index: int) -> None:
        if not isinstance(item, dict):
            item = {"prompt": str(item)}
        entries.append({"id": str(item_id) if item_id else f"item-{index:02d}", "item": item})

    if isinstance(data, list):
        for i, item in enumerate(data, 1):
            item_id = item.get("id") if isinstance(item, dict) else None
            add(item_id, item, i)
        return entries

    if isinstance(data, dict):
        list_key = next((k for k in LIST_KEYS if isinstance(data.get(k), list)), None)
        if list_key is not None:
            for i, item in enumerate(data[list_key], 1):
                item_id = item.get("id") if isinstance(item, dict) else None
                add(item_id, item, i)
            return entries
        for i, (key, item) in enumerate(data.items(), 1):
            add(key, item, i)
        return entries

    raise SystemExit(f"unsupported quality JSON root: {type(data).__name__}")


def prompt_text(item: dict) -> str:
    """Flatten an item's ``messages`` (or ``prompt``) into plain text."""
    messages = item.get("messages")
    if isinstance(messages, list):
        parts: list[str] = []
        for msg in messages:
            content = msg.get("content") if isinstance(msg, dict) else None
            if isinstance(content, str):
                parts.append(content)
            elif isinstance(content, list):
                for part in content:
                    if isinstance(part, dict) and isinstance(part.get("text"), str):
                        parts.append(part["text"])
        return "\n".join(parts)
    prompt = item.get("prompt")
    if isinstance(prompt, str):
        return prompt
    return json.dumps(item, ensure_ascii=False)


def build_messages(item: dict) -> list[dict]:
    messages = item.get("messages")
    if isinstance(messages, list) and messages:
        return messages
    return [{"role": "user", "content": prompt_text(item)}]


# --------------------------------------------------------------------------
# rubric
# --------------------------------------------------------------------------

def apply_rubric(text: str | None, finish_reason: str | None) -> dict:
    """Small deterministic rubric for a coding answer."""
    body = text or ""
    counts: dict[str, int] = {}
    for line in body.splitlines():
        stripped = line.strip()
        if stripped:
            counts[stripped] = counts.get(stripped, 0) + 1
    max_repeat = max(counts.values()) if counts else 0
    fences = body.count("```")

    checks = {
        "non_empty": bool(body.strip()),
        "has_code_fence": fences >= 1,
        "last_code_fence_closed": fences % 2 == 0,
        "no_line_repeated_10x": max_repeat < REPEAT_LIMIT,
        "finish_reason_recorded": bool(finish_reason),
    }
    return {
        "checks": checks,
        "pass": all(checks.values()),
        "details": {
            "chars": len(body),
            "code_fences": fences,
            "max_line_repeat": max_repeat,
        },
    }


# --------------------------------------------------------------------------
# chat call
# --------------------------------------------------------------------------

def redact_url(url: str) -> str:
    """Hide any userinfo embedded in a URL (never echo credentials)."""
    return re.sub(r"(//)[^/@\s]+@", r"\1***@", url)


def call_chat(
    base_url: str,
    model: str,
    messages: list[dict],
    api_key: str | None,
    max_tokens: int,
    ignore_eos: bool,
    timeout: float,
) -> dict:
    url = base_url.rstrip("/") + "/chat/completions"
    payload = {
        "model": model,
        "messages": messages,
        "stream": False,
        "temperature": 0,
        "max_tokens": max_tokens,
    }
    if ignore_eos:
        payload["ignore_eos"] = True

    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    started = time.time()
    with urllib.request.urlopen(request, timeout=timeout) as response:
        body = response.read().decode("utf-8")
    elapsed_ms = round((time.time() - started) * 1000.0, 1)

    parsed = json.loads(body)
    choice = (parsed.get("choices") or [{}])[0] or {}
    message = choice.get("message") or {}
    text = message.get("content")
    if text is None:
        text = choice.get("text")
    return {
        "text": text or "",
        "finish_reason": choice.get("finish_reason"),
        "usage": parsed.get("usage"),
        "elapsed_ms": elapsed_ms,
    }


# --------------------------------------------------------------------------
# output
# --------------------------------------------------------------------------

def write_summary(out_dir: str, model: str, base_url: str, results: list[dict]) -> None:
    passed = sum(1 for r in results if r["pass"])
    summary = {
        "model": model,
        "base_url": redact_url(base_url),
        "total": len(results),
        "passed": passed,
        "failed": len(results) - passed,
        "items": results,
    }
    with open(os.path.join(out_dir, "summary.json"), "w", encoding="utf-8") as fh:
        json.dump(summary, fh, ensure_ascii=False, indent=2)

    lines = [
        f"# Quality summary: {model or '(no model)'}",
        "",
        f"- endpoint: `{redact_url(base_url)}`",
        f"- total: {len(results)}",
        f"- passed: {passed}",
        f"- failed: {len(results) - passed}",
        "",
        "| # | id | pass | finish_reason | failed checks |",
        "|---:|---|---|---|---|",
    ]
    for result in results:
        failed = ", ".join(
            key for key, ok in (result.get("checks") or {}).items() if not ok
        ) or "-"
        lines.append(
            f"| {result['index']:02d} | {result['id']} | "
            f"{'PASS' if result['pass'] else 'FAIL'} | "
            f"{result.get('finish_reason') or '-'} | {failed} |"
        )
    with open(os.path.join(out_dir, "summary.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")


# --------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------

def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run coding-quality prompts against an OpenAI-compatible server."
    )
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL)
    parser.add_argument("--model", default="")
    parser.add_argument("--quality-json", required=True)
    parser.add_argument("--out-dir", default="quality-out")
    parser.add_argument("--ignore-eos", action="store_true")
    parser.add_argument("--max-tokens", type=int, default=DEFAULT_MAX_TOKENS)
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT)
    parser.add_argument(
        "--api-key",
        default=None,
        help="Optional API key; falls back to OPENAI_API_KEY. Never printed.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    api_key = args.api_key or os.environ.get("OPENAI_API_KEY") or None

    items = load_items(args.quality_json)
    if args.limit and args.limit > 0:
        items = items[: args.limit]

    if args.dry_run:
        print(f"dry-run: {len(items)} items from {args.quality_json} (no API calls)")
        for index, entry in enumerate(items, 1):
            print(f"{index:02d} {entry['id']} prompt_chars={len(prompt_text(entry['item']))}")
        return 0

    if not args.model:
        raise SystemExit("--model is required unless --dry-run")

    os.makedirs(args.out_dir, exist_ok=True)
    print(f"endpoint: {redact_url(args.base_url)} model: {args.model} items: {len(items)}")

    results: list[dict] = []
    for index, entry in enumerate(items, 1):
        item_id = entry["id"]
        item = entry["item"]
        record: dict = {
            "index": index,
            "id": item_id,
            "prompt_chars": len(prompt_text(item)),
            "text": "",
            "finish_reason": None,
            "usage": None,
            "elapsed_ms": None,
            "error": None,
        }
        try:
            reply = call_chat(
                base_url=args.base_url,
                model=args.model,
                messages=build_messages(item),
                api_key=api_key,
                max_tokens=args.max_tokens,
                ignore_eos=args.ignore_eos,
                timeout=args.timeout,
            )
            record.update(reply)
        except urllib.error.HTTPError as exc:
            record["error"] = f"HTTPError {exc.code}"
        except urllib.error.URLError as exc:
            record["error"] = f"URLError {exc.reason}"
        except (TimeoutError, OSError) as exc:
            record["error"] = f"OSError {exc}"
        except json.JSONDecodeError:
            record["error"] = "invalid JSON response"

        rubric = apply_rubric(record["text"], record["finish_reason"])
        record["checks"] = rubric["checks"]
        record["pass"] = rubric["pass"] and record["error"] is None
        record["details"] = rubric["details"]

        response_path = os.path.join(args.out_dir, f"response-{index:02d}.json")
        with open(response_path, "w", encoding="utf-8") as fh:
            json.dump(record, fh, ensure_ascii=False, indent=2)

        status = "PASS" if record["pass"] else "FAIL"
        suffix = f" error={record['error']}" if record["error"] else ""
        print(f"{index:02d} {item_id} {status}{suffix}")
        results.append(record)

    write_summary(args.out_dir, args.model, args.base_url, results)
    passed = sum(1 for r in results if r["pass"])
    print(f"summary: {passed}/{len(results)} passed -> {os.path.join(args.out_dir, 'summary.json')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
