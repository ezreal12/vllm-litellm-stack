#!/usr/bin/env python3
"""APC/shared-prefix fixed-byte contract checker.

Reads docs/research/2026-12-bottleneck/prefix-manifest.json, recomputes the
canonical bytes and SHA-256 of every block and of the fixed region, and
verifies them against the values stored in the manifest.

Canonical form: UTF-8 without BOM, LF, compact JSON with sorted keys and no
trailing whitespace (json.dumps ensure_ascii=False, sort_keys=True,
separators=(",", ":")).

--self-test runs two cases:
  positive: recomputed fixed-region hash equals the worked-example hash
  negative: injecting a forbidden dynamic field changes the hash
On success it prints exactly two lines and exits 0:

    positive: match
    negative: changed

--emit prints the recomputed hashes and canonical bytes as JSON so the
manifest can be regenerated without hand-editing a digest.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

MANIFEST_PATH = Path(__file__).resolve().parents[1] / "prefix-manifest.json"

FORBIDDEN_FIXED_FIELDS = ("session_id", "timestamp", "nonce", "request_id", "model_name")


def canonical_bytes(value) -> bytes:
    """UTF-8, no BOM, compact JSON, sorted keys, no trailing whitespace."""
    text = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return text.encode("utf-8")


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def block_bytes(block_id: str, content) -> bytes:
    return canonical_bytes({"block": block_id, "content": content})


def worked_example_bytes(manifest: dict) -> bytes:
    return canonical_bytes(manifest["worked_example"]["input"])


def load_manifest(path: Path = MANIFEST_PATH) -> dict:
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def compute(manifest: dict) -> dict:
    order = manifest["order"]
    blocks = manifest["blocks"]
    ids = [b["id"] for b in blocks]
    if ids != order:
        raise SystemExit("manifest order and block ids disagree")
    fixed_ids = manifest["fixed_blocks"]
    if fixed_ids != order[: len(fixed_ids)]:
        raise SystemExit("fixed_blocks must be a prefix of order")

    per_block = {b["id"]: sha256_hex(block_bytes(b["id"], b["example"])) for b in blocks}

    example_input = manifest["worked_example"]["input"]
    input_ids = [item["block"] for item in example_input]
    if input_ids != fixed_ids:
        raise SystemExit("worked_example.input blocks must equal fixed_blocks in order")
    for item in example_input:
        block = next(b for b in blocks if b["id"] == item["block"])
        if item["content"] != block["example"]:
            raise SystemExit(f"worked_example content for {item['block']} disagrees with blocks[].example")

    fixed = worked_example_bytes(manifest)
    return {
        "blocks": per_block,
        "fixed_region_bytes": fixed,
        "fixed_region_sha256": sha256_hex(fixed),
    }


def emit(manifest: dict) -> int:
    result = compute(manifest)
    out = {
        "blocks": [
            {"id": b["id"], "role": b.get("role"), "sha256": result["blocks"][b["id"]]}
            for b in manifest["blocks"]
        ],
        "fixed_region_sha256": result["fixed_region_sha256"],
        "worked_example_canonical_bytes": result["fixed_region_bytes"].decode("utf-8"),
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


def verify(manifest: dict) -> None:
    result = compute(manifest)
    for b in manifest["blocks"]:
        expected = b.get("sha256")
        actual = result["blocks"][b["id"]]
        if expected != actual:
            raise SystemExit(f"block {b['id']} sha256 mismatch: manifest={expected!r} computed={actual!r}")
    if manifest.get("fixed_region_sha256") != result["fixed_region_sha256"]:
        raise SystemExit(
            "fixed_region_sha256 mismatch: "
            f"manifest={manifest.get('fixed_region_sha256')!r} computed={result['fixed_region_sha256']!r}"
        )
    example = manifest["worked_example"]
    if example.get("sha256") != result["fixed_region_sha256"]:
        raise SystemExit("worked example sha256 does not equal fixed region sha256")
    if example.get("canonical_bytes") != result["fixed_region_bytes"].decode("utf-8"):
        raise SystemExit("worked example canonical_bytes does not match recomputation")
    fixed_text = result["fixed_region_bytes"].decode("utf-8")
    for field in FORBIDDEN_FIXED_FIELDS:
        if '"' + field + '"' in fixed_text:
            raise SystemExit(f"forbidden dynamic field present in fixed region: {field}")


def self_test(manifest: dict) -> int:
    result = compute(manifest)
    example_hash = manifest["worked_example"]["sha256"]

    # positive: recomputation matches the worked example
    if result["fixed_region_sha256"] != example_hash:
        raise SystemExit("positive case failed: recomputed hash != worked example hash")
    print("positive: match")

    # negative: inject a forbidden dynamic field into the fixed region; the hash must change
    mutated_input = [dict(item) for item in manifest["worked_example"]["input"]]
    mutated_input[0]["content"] = {
        "system_prompt": mutated_input[0]["content"],
        "session_id": "deadbeef",
    }
    mutated = dict(manifest)
    mutated["worked_example"] = dict(manifest["worked_example"], input=mutated_input)
    mutated_hash = sha256_hex(worked_example_bytes(mutated))
    if mutated_hash == example_hash:
        raise SystemExit("negative case failed: hash did not change")
    print("negative: changed")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="APC/shared-prefix fixed-byte contract checker")
    parser.add_argument("--self-test", action="store_true", help="run positive/negative self test")
    parser.add_argument("--emit", action="store_true", help="print recomputed hashes as JSON")
    parser.add_argument("--manifest", type=Path, default=MANIFEST_PATH)
    args = parser.parse_args(argv)

    manifest = load_manifest(args.manifest)
    if args.emit:
        return emit(manifest)

    verify(manifest)
    if args.self_test:
        return self_test(manifest)
    print("verify: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
