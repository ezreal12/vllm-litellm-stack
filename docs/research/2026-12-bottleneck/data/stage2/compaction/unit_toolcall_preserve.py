#!/usr/bin/env python3
"""Unit test: does HistoryCompactor._summarize preserve assistant tool_calls?

Runs on the host against the real repo module (its litellm import has a guard).
For HISTORY_MAX_MESSAGES in {16, 8}, compacts the 22-message fixture and reports
whether the canary token (which lives ONLY inside an early assistant tool_calls
argument) survives into the [history-summary] note.

Exit code 0 when both budgets preserve the canary AND the tool name; 1 otherwise.
This is the direct proof of the `_flatten ignores tool_calls` defect.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", "..", ".."))
MODULE_PATH = os.path.join(REPO_ROOT, "infra", "litellm", "history_compaction.py")
FIXTURE = os.path.join(HERE, "fixture_22msg.json")


def load_module(module_path):
    spec = importlib.util.spec_from_file_location("history_compaction_under_test", module_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)  # module-level instance reads env at import
    return mod


def summary_of(compactor, messages):
    kwargs = {"messages": messages}
    out = compactor._compact(kwargs)
    if out is None:
        return None
    for m in out["messages"]:
        c = m.get("content")
        if isinstance(c, str) and c.startswith("[history-summary]"):
            return c
    return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--module", default=MODULE_PATH)
    ap.add_argument("--out", default=os.path.join(HERE, "unit_toolcall_preserve.json"))
    args = ap.parse_args()
    module_path = os.path.abspath(args.module)
    fixture = json.load(open(FIXTURE, encoding="utf-8"))
    messages = fixture["messages"]
    canary = fixture["canary"]
    mod = load_module(module_path)
    results = []
    ok_all = True
    for max_messages in (16, 8):
        os.environ["HISTORY_COMPACTION_ENABLED"] = "1"
        os.environ["HISTORY_MAX_MESSAGES"] = str(max_messages)
        os.environ["HISTORY_SUMMARY_CHARS"] = "240"
        comp = mod.HistoryCompactor()
        summary = summary_of(comp, messages)
        body = [m for m in messages if m.get("role") != "system"]
        old_len = max(0, len(body) - max_messages)
        canary_in = bool(summary and canary in summary)
        name_in = bool(summary and "get_order" in summary)
        passed = canary_in and name_in
        ok_all = ok_all and passed
        results.append({
            "max_messages": max_messages,
            "n_messages": len(messages),
            "n_old_compacted": old_len,
            "summary_is_none": summary is None,
            "summary_len": len(summary) if summary else 0,
            "canary_in_summary": canary_in,
            "tool_name_in_summary": name_in,
            "pass": passed,
            "summary": summary,
        })
        print("MAX=%d old=%d canary_in=%s name_in=%s pass=%s"
              % (max_messages, old_len, canary_in, name_in, passed))

    out = {
        "schema": "stage2-compaction-unit/v1",
        "module": module_path,
        "fixture": FIXTURE,
        "canary": canary,
        "results": results,
        "pass": ok_all,
    }
    dest = os.path.abspath(args.out)
    with open(dest, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print("WROTE", dest, "PASS" if ok_all else "FAIL")
    return 0 if ok_all else 1
if __name__ == "__main__":
    sys.exit(main())
