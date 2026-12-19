#!/usr/bin/env python3
"""Read-only prompt-token distribution extractor for opencode.db.

Design constraints
------------------
* The database is opened with a read-only SQLite URI (``?mode=ro``) and
  ``PRAGMA query_only=ON``.  This script never writes, vacuums, or changes
  journal/WAL state.
* The schema is introspected at runtime.  It works with either a structured
  messages table (explicit role / prompt-token columns) or opencode's JSON
  ``data`` column (``{"role": "assistant", "tokens": {"input": N}}``).
* Requests are deduplicated by message id.
* ``--self-test`` builds synthetic SQLite fixtures in a temporary directory and
  validates bucket/percentile math without touching the real database.

Usage
-----
    python opencode_distribution.py --db path/to/opencode.db --format json
    python opencode_distribution.py --db path/to/opencode.db --format text
    python opencode_distribution.py --self-test
    python opencode_distribution.py --verify-json path/to/result.json
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sqlite3
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

# (label, inclusive min, inclusive max).  None means unbounded on that side.
BUCKETS: List[Tuple[str, Optional[int], Optional[int]]] = [
    ("<=2048", None, 2048),
    ("2049-8191", 2049, 8191),
    ("8192-15359", 8192, 15359),
    ("15360-32767", 15360, 32767),
    (">=32768", 32768, None),
]

MESSAGE_TABLE_CANDIDATES = ("message", "messages", "chat_message", "chat_messages")
ROLE_CANDIDATES = ("role", "type", "message_role", "message_type")
TOKEN_CANDIDATES = (
    "prompt_tokens",
    "prompttokens",
    "input_tokens",
    "inputtokens",
    "prompt_token_count",
    "input_token_count",
    "input",
)
ID_CANDIDATES = ("id", "message_id", "messageid", "uuid")
SESSION_CANDIDATES = (
    "session_id",
    "sessionid",
    "session",
    "conversation_id",
    "thread_id",
)
TIME_CANDIDATES = (
    "time_created",
    "timeupdated",
    "time_updated",
    "created_at",
    "createdat",
    "timestamp",
    "ts",
    "created",
)
DATA_CANDIDATES = ("data", "json", "payload")

ASSISTANT_ROLES = {"assistant", "model", "ai"}


# --------------------------------------------------------------------------
# SQLite helpers
# --------------------------------------------------------------------------
def quote_ident(name: str) -> str:
    return '"' + str(name).replace('"', '""') + '"'


def connect_readonly(db_path: str) -> sqlite3.Connection:
    """Open ``db_path`` read-only.  Raises FileNotFoundError if missing."""
    p = Path(db_path).expanduser()
    if not p.exists():
        raise FileNotFoundError(f"database not found: {p}")
    uri = p.resolve().as_uri() + "?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    conn.execute("PRAGMA query_only=ON")
    return conn


def table_columns(conn: sqlite3.Connection, table: str) -> List[str]:
    rows = conn.execute(f"PRAGMA table_info({quote_ident(table)})").fetchall()
    return [str(r[1]) for r in rows]


def list_tables(conn: sqlite3.Connection) -> List[str]:
    rows = conn.execute(
        "SELECT name FROM sqlite_master WHERE type IN ('table','view')"
    ).fetchall()
    return [str(r[0]) for r in rows if not str(r[0]).startswith("sqlite_")]


def pick_column(columns: Sequence[str], candidates: Sequence[str]) -> Optional[str]:
    lower = {str(c).lower(): str(c) for c in columns}
    for cand in candidates:
        if cand in lower:
            return lower[cand]
    return None


def pick_message_table(conn: sqlite3.Connection) -> Optional[str]:
    tables = list_tables(conn)
    lower = {t.lower(): t for t in tables}
    for cand in MESSAGE_TABLE_CANDIDATES:
        if cand in lower:
            return lower[cand]

    # Heuristic fallback: score tables that look like message stores.
    best: Optional[str] = None
    best_score = 0
    for table in tables:
        try:
            cols = {c.lower() for c in table_columns(conn, table)}
        except sqlite3.DatabaseError:
            continue
        score = 0
        if any(c in cols for c in ROLE_CANDIDATES):
            score += 1
        if any(c in cols for c in TOKEN_CANDIDATES):
            score += 2
        if any(c in cols for c in DATA_CANDIDATES):
            score += 2
        if any(c in cols for c in SESSION_CANDIDATES):
            score += 1
        if score > best_score:
            best = table
            best_score = score
    return best if best_score >= 3 else None


# --------------------------------------------------------------------------
# Value extraction helpers
# --------------------------------------------------------------------------
def pick_value(*values: Any) -> Any:
    for v in values:
        if v is not None:
            return v
    return None


def as_int(value: Any) -> Optional[int]:
    """Best-effort conversion to a non-negative integer token count."""
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value if value >= 0 else None
    if isinstance(value, float):
        if math.isnan(value) or math.isinf(value):
            return None
        ivalue = int(value)
        return ivalue if ivalue >= 0 else None
    if isinstance(value, (bytes, bytearray)):
        try:
            value = value.decode("utf-8", "replace")
        except Exception:
            return None
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return None
        try:
            return as_int(float(text))
        except (TypeError, ValueError):
            return None
    return None


def normalize_role(value: Any) -> Optional[str]:
    if value is None:
        return None
    return str(value).strip().lower()


def parse_json_cell(value: Any) -> Any:
    if value is None:
        return None
    if isinstance(value, (bytes, bytearray)):
        value = value.decode("utf-8", "replace")
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return None
        return json.loads(text)
    if isinstance(value, (dict, list)):
        return value
    return None


def tokens_from_json(obj: Any) -> Optional[int]:
    if not isinstance(obj, dict):
        return None
    for key in ("tokens", "usage", "token_usage", "tokenUsage"):
        container = obj.get(key)
        if isinstance(container, dict):
            for field in (
                "input",
                "prompt_tokens",
                "promptTokens",
                "input_tokens",
                "inputTokens",
            ):
                if container.get(field) is not None:
                    return as_int(container.get(field))
    for field in (
        "prompt_tokens",
        "promptTokens",
        "input_tokens",
        "inputTokens",
    ):
        if obj.get(field) is not None:
            return as_int(obj.get(field))
    return None


def json_field(obj: Any, *paths: str) -> Any:
    """Read the first present dotted path from a dict."""
    if not isinstance(obj, dict):
        return None
    for path in paths:
        cur: Any = obj
        ok = True
        for part in path.split("."):
            if isinstance(cur, dict) and part in cur:
                cur = cur[part]
            else:
                ok = False
                break
        if ok and cur is not None:
            return cur
    return None


def normalize_epoch(value: Any) -> Optional[float]:
    """Normalize seconds/ms/us epoch values to float seconds."""
    if value is None:
        return None
    try:
        ts = float(value)
    except (TypeError, ValueError):
        return None
    if ts <= 0:
        return None
    if ts > 1e14:  # microseconds
        ts /= 1_000_000.0
    elif ts > 1e11:  # milliseconds
        ts /= 1_000.0
    return ts


def iso_utc(ts: Optional[float]) -> Optional[str]:
    if ts is None:
        return None
    try:
        return datetime.fromtimestamp(ts, tz=timezone.utc).isoformat()
    except (OverflowError, OSError, ValueError):
        return None


def percentile(sorted_values: Sequence[int], pct: float) -> Optional[float]:
    """Linear-interpolation percentile (numpy's default method)."""
    n = len(sorted_values)
    if n == 0:
        return None
    if n == 1:
        return float(sorted_values[0])
    rank = (n - 1) * (pct / 100.0)
    lower = int(math.floor(rank))
    upper = int(math.ceil(rank))
    if lower == upper:
        return float(sorted_values[lower])
    weight = rank - lower
    return float(
        sorted_values[lower]
        + (sorted_values[upper] - sorted_values[lower]) * weight
    )


def bucket_index(value: int) -> int:
    for idx, (_label, low, high) in enumerate(BUCKETS):
        if (low is None or value >= low) and (high is None or value <= high):
            return idx
    return len(BUCKETS) - 1


def bucket_label(value: int) -> str:
    return BUCKETS[bucket_index(value)][0]


def compute_bucket_rows(values_sorted: Sequence[int]) -> List[Dict[str, Any]]:
    """Build the five bucket rows from an already sorted value list."""
    total_requests = len(values_sorted)
    rows: List[Dict[str, Any]] = []
    for idx, (label, low, high) in enumerate(BUCKETS):
        in_bucket = [v for v in values_sorted if bucket_index(v) == idx]
        count = len(in_bucket)
        pct = round((count / total_requests * 100.0), 2) if total_requests else 0.0
        rows.append(
            {
                "label": label,
                "min": low,
                "max": high,
                "count": count,
                "percentage": pct,
                "p50": percentile(in_bucket, 50) if in_bucket else None,
                "p95": percentile(in_bucket, 95) if in_bucket else None,
            }
        )
    return rows


# --------------------------------------------------------------------------
# Optional project filter
# --------------------------------------------------------------------------
def project_session_ids(conn: sqlite3.Connection, substring: str) -> set:
    """Return session ids whose stored JSON/metadata contains ``substring``.

    Best effort: opencode stores session metadata in a ``session`` table, but
    its exact shape can vary.  We scan every text/JSON column and match the
    substring case-insensitively.
    """
    needle = substring.lower()
    tables = {t.lower(): t for t in list_tables(conn)}
    session_table = tables.get("session") or tables.get("sessions")
    if not session_table:
        raise RuntimeError(
            f"--project-substring {substring!r}: no session table found; "
            "cannot filter by project."
        )
    cols = table_columns(conn, session_table)
    id_col = pick_column(cols, ("id", "session_id", "sessionid", "uuid"))
    if not id_col:
        raise RuntimeError(
            f"--project-substring {substring!r}: session table has no id column."
        )
    matched = set()
    cursor = conn.execute(f"SELECT * FROM {quote_ident(session_table)}")
    names = [d[0] for d in cursor.description]
    for raw in cursor:
        rec = dict(zip(names, raw))
        if needle in json.dumps(rec, default=str).lower():
            sid = rec.get(id_col)
            if sid is not None:
                matched.add(str(sid))
    return matched


# --------------------------------------------------------------------------
# Core analysis
# --------------------------------------------------------------------------
def analyze(
    conn: sqlite3.Connection,
    db_path: str,
    project_substring: Optional[str] = None,
) -> Dict[str, Any]:
    warnings: List[str] = []
    stats = {
        "rows_scanned": 0,
        "duplicate_ids_skipped": 0,
        "excluded_no_token": 0,
        "zero_token_requests": 0,
        "json_parse_errors": 0,
        "unknown_role_counted": 0,
        "non_assistant_skipped": 0,
    }

    table = pick_message_table(conn)
    if not table:
        raise RuntimeError(
            "no message-like table found (looked for message/messages and "
            "token+role or data columns)."
        )
    cols = table_columns(conn, table)
    data_col = pick_column(cols, DATA_CANDIDATES)
    role_col = pick_column(cols, ROLE_CANDIDATES)
    token_col = pick_column(cols, TOKEN_CANDIDATES)
    id_col = pick_column(cols, ID_CANDIDATES)
    session_col = pick_column(cols, SESSION_CANDIDATES)
    time_col = pick_column(cols, TIME_CANDIDATES)

    if not data_col and not token_col:
        raise RuntimeError(
            f"table {table!r} has neither a JSON data column nor a prompt-token "
            f"column. columns={cols}"
        )
    if data_col and role_col is None and token_col is None:
        warnings.append(
            "table has a JSON data column but no explicit role/token columns; "
            "role and tokens will be read from JSON."
        )

    filter_sessions: Optional[set] = None
    if project_substring:
        filter_sessions = project_session_ids(conn, project_substring)
        if not filter_sessions:
            warnings.append(
                f"--project-substring {project_substring!r} matched no sessions."
            )

    # Select everything plus rowid for a stable fallback id.
    try:
        cursor = conn.execute(f"SELECT rowid AS __rowid__, * FROM {quote_ident(table)}")
    except sqlite3.OperationalError:
        cursor = conn.execute(f"SELECT * FROM {quote_ident(table)}")
    names = [d[0] for d in cursor.description]

    seen_ids: Dict[str, int] = {}
    values: List[int] = []
    session_ids: set = set()
    epoch_values: List[float] = []

    for raw in cursor:
        stats["rows_scanned"] += 1
        rec = dict(zip(names, raw))

        data_obj = None
        if data_col and rec.get(data_col):
            try:
                data_obj = parse_json_cell(rec[data_col])
            except (json.JSONDecodeError, TypeError, ValueError):
                stats["json_parse_errors"] += 1

        role = normalize_role(
            pick_value(
                rec.get(role_col) if role_col else None,
                json_field(data_obj, "role", "type", "message.role"),
            )
        )

        if role is not None and role not in ASSISTANT_ROLES:
            stats["non_assistant_skipped"] += 1
            continue

        token = as_int(rec.get(token_col)) if token_col else None
        if token is None:
            token = tokens_from_json(data_obj)
        if token is None:
            if role is None:
                # Could be an unrelated row; count as excluded rather than error.
                stats["excluded_no_token"] += 1
            else:
                stats["excluded_no_token"] += 1
            continue

        if role is None:
            stats["unknown_role_counted"] += 1
        if token == 0:
            stats["zero_token_requests"] += 1

        raw_id = pick_value(
            rec.get(id_col) if id_col else None,
            json_field(data_obj, "id", "messageID", "message_id"),
        )
        rowid = rec.get("__rowid__")
        message_key = str(raw_id) if raw_id is not None else f"rowid:{rowid}"

        if message_key in seen_ids:
            stats["duplicate_ids_skipped"] += 1
            continue
        seen_ids[message_key] = token

        raw_session = pick_value(
            rec.get(session_col) if session_col else None,
            json_field(
                data_obj,
                "sessionID",
                "sessionId",
                "session_id",
                "session.id",
            ),
        )
        session_key = str(raw_session) if raw_session is not None else f"unknown:{message_key}"

        if filter_sessions is not None and session_key not in filter_sessions:
            continue

        raw_time = pick_value(
            rec.get(time_col) if time_col else None,
            json_field(data_obj, "time.created", "time.createdAt", "time_created", "createdAt", "created"),
        )
        ts = normalize_epoch(raw_time)
        if ts is not None:
            epoch_values.append(ts)

        values.append(token)
        session_ids.add(session_key)

    values.sort()
    total_requests = len(values)
    total_sessions = len(session_ids)

    bucket_rows = compute_bucket_rows(values)

    date_min = min(epoch_values) if epoch_values else None
    date_max = max(epoch_values) if epoch_values else None

    if total_requests == 0:
        warnings.append("no assistant requests with a numeric prompt-token count were found.")
    if not epoch_values:
        warnings.append("no parseable timestamps; date_range is null.")

    result: Dict[str, Any] = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "status": "ok" if total_requests else "empty",
        "db_path": str(Path(db_path).resolve()),
        "data_source": "opencode.db (SQLite) opened read-only via ?mode=ro + PRAGMA query_only=ON",
        "scope": {
            "mode": "all_projects",
            "description": (
                "entire opencode.db (all sessions/projects)"
                if not project_substring
                else f"session metadata contains {project_substring!r}"
            ),
            "project_substring": project_substring,
        },
        "schema": {
            "table": table,
            "columns": cols,
            "mode": "json_data" if data_col else "structured_columns",
            "role_field": role_col,
            "token_field": token_col,
            "id_field": id_col,
            "session_field": session_col,
            "time_field": time_col,
            "data_field": data_col,
        },
        "date_range": {
            "min": iso_utc(date_min),
            "max": iso_utc(date_max),
            "min_epoch": date_min,
            "max_epoch": date_max,
        },
        "total_sessions": total_sessions,
        "total_requests": total_requests,
        "p50": percentile(values, 50),
        "p95": percentile(values, 95),
        "buckets": bucket_rows,
        "recompute": {
            "request_values": list(values),
            "session_ids": sorted(str(s) for s in session_ids),
        },
        "method": {
            "unit": "assistant message prompt/input tokens (one request per deduplicated assistant message)",
            "dedup_key": "message id (rowid fallback)",
            "percentile": "linear interpolation on sorted values (numpy 'linear' method)",
            "buckets": "inclusive integer ranges: <=2048, 2049-8191, 8192-15359, 15360-32767, >=32768",
        },
        "stats": stats,
        "warnings": warnings,
    }
    return result


def verify_payload(obj: Dict[str, Any]) -> Dict[str, Any]:
    """Recompute the aggregate summary from the embedded raw values.

    Returns ``{ok, checks, mismatches, recomputed}``.  ``ok`` is True only
    when every recomputed value equals the value stored in ``obj``.
    """
    mismatches: List[str] = []
    checks = 0
    recomputed: Dict[str, Any] = {}

    rec = obj.get("recompute") if isinstance(obj, dict) else None
    if not isinstance(rec, dict):
        return {
            "ok": False,
            "checks": 0,
            "mismatches": ["missing 'recompute' block (request_values/session_ids)"],
            "recomputed": recomputed,
        }

    raw_values = rec.get("request_values")
    raw_sessions = rec.get("session_ids")
    if not isinstance(raw_values, list) or not isinstance(raw_sessions, list):
        return {
            "ok": False,
            "checks": 0,
            "mismatches": ["'recompute' block malformed (need lists)"],
            "recomputed": recomputed,
        }

    try:
        values = sorted(int(v) for v in raw_values)
    except (TypeError, ValueError) as exc:
        return {
            "ok": False,
            "checks": 0,
            "mismatches": [f"request_values not integers: {exc}"],
            "recomputed": recomputed,
        }
    sessions = [str(s) for s in raw_sessions]

    exp_total_requests = len(values)
    exp_total_sessions = len(set(sessions))
    exp_buckets = compute_bucket_rows(values)
    exp_p50 = percentile(values, 50)
    exp_p95 = percentile(values, 95)

    def cmp_int(name: str, exp: int, got: Any) -> None:
        nonlocal checks
        checks += 1
        if exp != got:
            mismatches.append(f"{name}: expected {exp} got {got}")

    def cmp_float(name: str, exp: Optional[float], got: Any) -> None:
        nonlocal checks
        checks += 1
        if exp is None and got is None:
            return
        if got is None or exp is None:
            mismatches.append(f"{name}: expected {exp} got {got}")
            return
        try:
            if abs(float(exp) - float(got)) > 1e-9:
                mismatches.append(f"{name}: expected {exp} got {got}")
        except (TypeError, ValueError):
            mismatches.append(f"{name}: expected {exp} got non-numeric {got}")

    cmp_int("total_requests", exp_total_requests, obj.get("total_requests"))
    cmp_int("total_sessions", exp_total_sessions, obj.get("total_sessions"))
    cmp_float("p50", exp_p50, obj.get("p50"))
    cmp_float("p95", exp_p95, obj.get("p95"))

    stored_buckets = obj.get("buckets")
    if not isinstance(stored_buckets, list) or len(stored_buckets) != len(exp_buckets):
        checks += 1
        got_len = len(stored_buckets) if isinstance(stored_buckets, list) else None
        mismatches.append(f"buckets: expected {len(exp_buckets)} got {got_len}")
    else:
        for i, (exp_b, got_b) in enumerate(zip(exp_buckets, stored_buckets)):
            got_b = got_b if isinstance(got_b, dict) else {}
            cmp_int(f"buckets[{i}].count", exp_b["count"], got_b.get("count"))
            cmp_float(f"buckets[{i}].percentage", exp_b["percentage"], got_b.get("percentage"))
            cmp_float(f"buckets[{i}].p50", exp_b["p50"], got_b.get("p50"))
            cmp_float(f"buckets[{i}].p95", exp_b["p95"], got_b.get("p95"))
            checks += 1
            if exp_b["label"] != got_b.get("label"):
                mismatches.append(
                    f"buckets[{i}].label: expected {exp_b['label']} got {got_b.get('label')}"
                )

    recomputed = {
        "total_sessions": exp_total_sessions,
        "total_requests": exp_total_requests,
        "p50": exp_p50,
        "p95": exp_p95,
        "buckets": [
            {"label": b["label"], "count": b["count"], "percentage": b["percentage"]}
            for b in exp_buckets
        ],
    }
    return {"ok": not mismatches, "checks": checks, "mismatches": mismatches, "recomputed": recomputed}


def verify_json(path: str) -> int:
    p = Path(path).expanduser()
    if not p.exists():
        print(json.dumps({"status": "error", "error": f"json not found: {p}"}, ensure_ascii=False, indent=2))
        return 2
    try:
        obj = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"status": "error", "error": str(exc), "json_path": str(p)}, ensure_ascii=False, indent=2))
        return 2
    verdict = verify_payload(obj)
    out = {
        "status": "ok" if verdict["ok"] else "mismatch",
        "json_path": str(p.resolve()),
        "checks": verdict["checks"],
        "mismatches": verdict["mismatches"],
        "recomputed": verdict["recomputed"],
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0 if verdict["ok"] else 1


# --------------------------------------------------------------------------
# Self-test
# --------------------------------------------------------------------------
def _assert(cond: bool, message: str) -> None:
    if not cond:
        raise AssertionError(message)


def run_self_test() -> int:
    checks = 0

    with tempfile.TemporaryDirectory(prefix="opencode-dist-selftest-") as tmp:
        # Fixture 1: opencode-style JSON data column.
        db1 = os.path.join(tmp, "json.db")
        conn = sqlite3.connect(db1)
        conn.execute(
            "CREATE TABLE message (id TEXT, session_id TEXT, "
            "time_created INTEGER, time_updated INTEGER, data TEXT)"
        )
        rows = [
            ("m1", "s1", 1700000000000, {"role": "assistant", "tokens": {"input": 1000}}),
            ("m2", "s1", 1700000001000, {"role": "assistant", "tokens": {"input": 3000}}),
            ("m3", "s2", 1700000002000, {"role": "assistant", "tokens": {"input": 9000}}),
            ("m4", "s2", 1700000003000, {"role": "assistant", "tokens": {"input": 16000}}),
            ("m5", "s3", 1700000004000, {"role": "assistant", "tokens": {"input": 40000}}),
            ("m6", "s3", 1700000005000, {"role": "user"}),
            ("m7", "s1", 1700000006000, {"role": "assistant"}),  # no token
            ("m2", "s1", 1700000007000, {"role": "assistant", "tokens": {"input": 3000}}),  # dup
        ]
        for mid, sid, ts, payload in rows:
            conn.execute(
                "INSERT INTO message VALUES (?,?,?,?,?)",
                (mid, sid, ts, ts, json.dumps(payload)),
            )
        conn.commit()
        conn.close()

        ro = connect_readonly(db1)
        # A read-only connection must reject writes.
        try:
            ro.execute("CREATE TABLE should_fail (x INTEGER)")
            raise AssertionError("read-only connection accepted a write")
        except sqlite3.OperationalError:
            checks += 1
        result = analyze(ro, db1)
        ro.close()

        _assert(result["total_sessions"] == 3, f"sessions={result['total_sessions']}")
        checks += 1
        _assert(result["total_requests"] == 5, f"requests={result['total_requests']}")
        checks += 1
        _assert(
            [b["count"] for b in result["buckets"]] == [1, 1, 1, 1, 1],
            f"buckets={[b['count'] for b in result['buckets']]}",
        )
        checks += 1
        _assert(result["p50"] == 9000.0, f"p50={result['p50']}")
        checks += 1
        _assert(
            abs(result["p95"] - 35200.0) < 0.01,
            f"p95={result['p95']}",
        )
        checks += 1
        _assert(result["stats"]["duplicate_ids_skipped"] == 1, "duplicate not skipped")
        checks += 1
        _assert(result["stats"]["non_assistant_skipped"] == 1, "user row not skipped")
        checks += 1
        _assert(result["stats"]["excluded_no_token"] == 1, "missing token not excluded")
        checks += 1
        _assert(
            result["date_range"]["min"] == "2023-11-14T22:13:20+00:00",
            f"date_min={result['date_range']['min']}",
        )
        checks += 1

        # Fixture 1 result must pass the JSON verifier; tampering must fail.
        good = verify_payload(json.loads(json.dumps(result)))
        _assert(good["ok"], f"verify_payload rejected valid result: {good['mismatches']}")
        checks += 1
        tampered = json.loads(json.dumps(result))
        tampered["p95"] = (tampered["p95"] or 0.0) + 1.0
        _assert(not verify_payload(tampered)["ok"], "tampered p95 was not detected")
        checks += 1

        # Fixture 2: structured columns.
        db2 = os.path.join(tmp, "columns.db")
        conn = sqlite3.connect(db2)
        conn.execute(
            "CREATE TABLE messages (id TEXT, session_id TEXT, role TEXT, "
            "prompt_tokens INTEGER, created_at INTEGER)"
        )
        conn.executemany(
            "INSERT INTO messages VALUES (?,?,?,?,?)",
            [
                ("a1", "x1", "assistant", 2048, 1700000000),
                ("a2", "x1", "assistant", 2049, 1700000001),
                ("a3", "x2", "assistant", 32768, 1700000002),
                ("a4", "x2", "user", 500, 1700000003),
            ],
        )
        conn.commit()
        conn.close()
        ro2 = connect_readonly(db2)
        result2 = analyze(ro2, db2)
        ro2.close()
        _assert(result2["total_requests"] == 3, "structured request count")
        checks += 1
        _assert(
            [b["count"] for b in result2["buckets"]] == [1, 1, 0, 0, 1],
            f"structured buckets={[b['count'] for b in result2['buckets']]}",
        )
        checks += 1
        _assert(result2["schema"]["mode"] == "structured_columns", "structured mode")
        checks += 1
        _assert(
            result2["date_range"]["min"] is not None,
            "structured date range missing",
        )
        checks += 1

    print(f"SELF-TEST OK: {checks} assertions passed")
    return 0


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------
def default_db_path() -> str:
    env = os.environ.get("OPENCODE_DB")
    if env:
        return env
    return str(Path.home() / ".local" / "share" / "opencode" / "opencode.db")


def print_text(result: Dict[str, Any]) -> None:
    print("opencode prompt-token distribution")
    print(f"  status          : {result['status']}")
    print(f"  db              : {result['db_path']}")
    print(f"  table           : {result['schema']['table']}")
    print(f"  scope           : {result['scope']['mode']}")
    print(f"  date range      : {result['date_range']['min']} .. {result['date_range']['max']}")
    print(f"  sessions        : {result['total_sessions']}")
    print(f"  requests        : {result['total_requests']}")
    print(f"  p50 / p95       : {result['p50']} / {result['p95']}")
    print("  buckets:")
    for bucket in result["buckets"]:
        print(
            f"    {bucket['label']:>12}  count={bucket['count']:<6} "
            f"pct={bucket['percentage']:<6} p50={bucket['p50']} p95={bucket['p95']}"
        )
    if result["warnings"]:
        print("  warnings:")
        for warning in result["warnings"]:
            print(f"    - {warning}")


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Read-only opencode.db prompt-token distribution extractor."
    )
    parser.add_argument(
        "--db",
        default=default_db_path(),
        help="path to opencode.db (default: $OPENCODE_DB or ~/.local/share/opencode/opencode.db)",
    )
    parser.add_argument(
        "--format",
        choices=("json", "text"),
        default="text",
        help="output format (default: text)",
    )
    parser.add_argument(
        "--project-substring",
        default=None,
        help="optional: only count sessions whose metadata contains this substring",
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="run synthetic fixtures and exit 0 on success",
    )
    parser.add_argument(
        "--verify-json",
        default=None,
        metavar="PATH",
        help="verify a JSON file produced by --format json against its embedded raw values",
    )
    args = parser.parse_args(argv)

    if args.self_test:
        try:
            return run_self_test()
        except AssertionError as exc:
            print(f"SELF-TEST FAILED: {exc}", file=sys.stderr)
            return 1

    if args.verify_json:
        return verify_json(args.verify_json)

    try:
        conn = connect_readonly(args.db)
    except (FileNotFoundError, sqlite3.Error) as exc:
        if args.format == "json":
            print(
                json.dumps(
                    {
                        "status": "error",
                        "error": str(exc),
                        "db_path": args.db,
                    },
                    ensure_ascii=False,
                    indent=2,
                )
            )
        else:
            print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    try:
        result = analyze(conn, args.db, project_substring=args.project_substring)
    except (sqlite3.Error, RuntimeError) as exc:
        if args.format == "json":
            print(
                json.dumps(
                    {"status": "error", "error": str(exc), "db_path": args.db},
                    ensure_ascii=False,
                    indent=2,
                )
            )
        else:
            print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    finally:
        conn.close()

    if args.format == "json":
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print_text(result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
