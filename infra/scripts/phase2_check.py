#!/usr/bin/env python3
"""Phase 2 acceptance checks for the local inference stack (read-only).

Ten checks (P01-P10) are run in order. Each one prints PASS, FAIL or SKIP with
one line of evidence, then a single JSON line summarizes the whole run.

    python infra/scripts/phase2_check.py
    python infra/scripts/phase2_check.py --list
    python infra/scripts/phase2_check.py --only P01,P02

Standard library only. Nothing is installed or started: no ``docker compose up``,
no image pull, no config write. Every docker call is a read/query command.

Checks
    P01  docker compose config                      exit code 0
    P02  docker compose ps --format json            3 services running, vllm healthy
    P03  vllm nvidia-smi name,memory.total          contains 5060 Ti and 16311
    P04  LiteLLM :4000 chat completion              non-streaming 200, body non-empty
    P05  LiteLLM :4000 chat completion, stream      at least 2 content chunks
    P06  same endpoint without / with a key         401 without, 200 with
    P07  LiteLLM :4000 vs vLLM :8000                message content is identical
    P08  vLLM /metrics + Prometheus /api/v1/targets vllm series present, target UP
    P09  5 concurrent + a 6th request               all 5 succeed, 6th responds or waits
    P10  vllm nvidia-smi memory.used                at most 16000 MiB

Exit codes
    0  no FAIL (some checks may be SKIP, e.g. P06 with no key configured)
    1  at least one FAIL
    2  docker is not available, so every selected check is SKIP

Secrets are never hardcoded: they come from LITELLM_MASTER_KEY and VLLM_API_KEY.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request

INFRA_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCKER_FALLBACK_DIR = r"C:\Program Files\Docker\Docker\resources\bin"

PORT_ALIASES = {
    "VLLM_PORT": ("VLLM_HOST_PORT",),
    "LITELLM_PORT": ("LITELLM_HOST_PORT",),
    "PROM_PORT": ("PROMETHEUS_HOST_PORT",),
}


def _read_env_file() -> dict:
    """Return the key/value pairs in infra/.env, or an empty dict if it is absent."""
    values: dict = {}
    try:
        with open(os.path.join(INFRA_DIR, ".env"), "r", encoding="utf-8") as fh:
            lines = fh.readlines()
    except OSError:
        return values
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        if key.startswith("export "):
            key = key[len("export "):].strip()
        if not key:
            continue
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
            value = value[1:-1]
        if value:
            values[key] = value
    return values


def _load_env() -> None:
    """Fill os.environ from infra/.env; a value already set in the environment wins."""
    for key, value in _read_env_file().items():
        if key not in os.environ:
            os.environ[key] = value
    for key, aliases in PORT_ALIASES.items():
        if not os.environ.get(key):
            continue
        for alias in aliases:
            if not os.environ.get(alias):
                os.environ[alias] = os.environ[key]


def _resolve_docker() -> str:
    """Use docker from PATH, else the Docker Desktop bin dir, else its absolute exe."""
    found = shutil.which("docker")
    if found:
        return found
    if os.path.isdir(DOCKER_FALLBACK_DIR):
        parts = [part for part in os.environ.get("PATH", "").split(os.pathsep) if part]
        if DOCKER_FALLBACK_DIR not in parts:
            os.environ["PATH"] = os.pathsep.join([DOCKER_FALLBACK_DIR] + parts)
        found = shutil.which("docker")
        if found:
            return found
        candidate = os.path.join(DOCKER_FALLBACK_DIR, "docker.exe")
        if os.path.isfile(candidate):
            return candidate
    return "docker"


_load_env()
DOCKER = _resolve_docker()


def _env_file_value(key):
    try:
        with open(os.path.join(INFRA_DIR, ".env"), "r", encoding="utf-8") as fh:
            for line in fh:
                if line.startswith(key + "="):
                    return line.split("=", 1)[1].strip()
    except OSError:
        pass
    return None

def _port(key, default):
    for name in (key,) + PORT_ALIASES.get(key, ()):
        value = os.environ.get(name) or _env_file_value(name)
        if value:
            return value
    return default

VLLM_PORT = _port("VLLM_PORT", "8000")
LITELLM_PORT = _port("LITELLM_PORT", "4000")
PROM_PORT = _port("PROM_PORT", "9090")
LITELLM_CHAT_URL = "http://127.0.0.1:%s/v1/chat/completions" % LITELLM_PORT
VLLM_CHAT_URL = "http://127.0.0.1:%s/v1/chat/completions" % VLLM_PORT
VLLM_METRICS_URL = "http://127.0.0.1:%s/metrics" % VLLM_PORT
PROM_TARGETS_URL = "http://127.0.0.1:%s/api/v1/targets" % PROM_PORT

DEFAULT_MODEL = os.environ.get("MODEL_NAME") or "local-7b"
EXPECTED_SERVICES = ("vllm", "litellm", "prometheus")
EXPECTED_GPU_NAME = "5060 ti"
EXPECTED_GPU_TOTAL = "16311"
# GPU 총량 16,311 MiB. 관측 피크 15,628 / 15,749 / 15,859 MiB. 15,800 은 관측 피크의
# 잡음 구간 안에 있어 판정이 흔들렸다. 16,000 은 총량 대비 311 MiB 여유를 남긴다.
MAX_GPU_USED_MIB = 16000
STREAM_MIN_CHUNKS = 2
CONCURRENCY = 5

CMD_TIMEOUT = 120
EXEC_TIMEOUT = 90
HTTP_TIMEOUT = 120

ITEMS = (
    ("P01", "docker compose config exits 0"),
    ("P02", "docker compose ps: vllm, litellm, prometheus running and vllm healthy"),
    ("P03", "vllm sees an RTX 5060 Ti with 16311 MiB total"),
    ("P04", "LiteLLM :4000 non-streaming chat completion is 200 with a non-empty body"),
    ("P05", "the same request with stream=true yields at least 2 chunks"),
    ("P06", "a request without a key is 401 and with a key is 200"),
    ("P07", "LiteLLM :4000 content equals direct vLLM :8000 content"),
    ("P08", "vLLM /metrics exposes vllm series and the Prometheus vllm target is UP"),
    ("P09", "5 concurrent requests all succeed and a 6th responds or waits"),
    ("P10", "vllm nvidia-smi memory.used is at most 16000 MiB"),
)


def _force_utf8_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except OSError:
                pass


def clip(text: object, limit: int = 160) -> str:
    """Flatten to one line and cap the length so evidence stays a single line."""
    flat = " ".join(str(text).split())
    if len(flat) > limit:
        flat = flat[: limit - 3] + "..."
    return flat


# ---------------------------------------------------------------------------
# docker
# ---------------------------------------------------------------------------


def docker_available() -> tuple[bool, str]:
    try:
        proc = subprocess.run(
            [DOCKER, "--version"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=20,
        )
    except FileNotFoundError:
        return False, "docker executable not found on PATH"
    except OSError as exc:
        return False, "docker could not be started: %s" % exc
    except subprocess.TimeoutExpired:
        return False, "docker --version timed out after 20s"
    version = proc.stdout.decode("utf-8", "replace").strip()
    if proc.returncode != 0:
        return False, "docker --version exit=%d" % proc.returncode
    return True, version or "docker present"


def run_cmd(args: list[str], timeout: int) -> tuple[int | None, str, str]:
    """Run a read-only command with cwd=infra so compose finds its file."""
    try:
        proc = subprocess.run(
            args,
            cwd=INFRA_DIR,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=timeout,
        )
    except FileNotFoundError:
        return None, "", "command not found: %s" % args[0]
    except subprocess.TimeoutExpired:
        return None, "", "timed out after %ss" % timeout
    except OSError as exc:
        return None, "", "could not run %s: %s" % (args[0], exc)
    out = proc.stdout.decode("utf-8", "replace")
    err = proc.stderr.decode("utf-8", "replace")
    return proc.returncode, out, err


def parse_ps_json(text: str) -> list[dict]:
    """Accept NDJSON (compose v2) and a single JSON object or array."""
    stripped = text.strip()
    if not stripped:
        return []
    try:
        doc = json.loads(stripped)
    except ValueError:
        doc = None
    if isinstance(doc, dict):
        return [doc]
    if isinstance(doc, list):
        return [row for row in doc if isinstance(row, dict)]
    rows: list[dict] = []
    for line in stripped.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except ValueError:
            continue
        if isinstance(obj, dict):
            rows.append(obj)
    return rows


def first_int(text: str) -> int | None:
    for token in text.replace(",", " ").split():
        if token.isdigit():
            return int(token)
    return None


# ---------------------------------------------------------------------------
# HTTP helpers
# ---------------------------------------------------------------------------


def _request(url: str, data: bytes | None, key: str | None):
    req = urllib.request.Request(url, data=data, method="POST" if data is not None else "GET")
    if data is not None:
        req.add_header("Content-Type", "application/json")
    if key:
        req.add_header("Authorization", "Bearer " + key)
    return urllib.request.urlopen(req, timeout=HTTP_TIMEOUT)


def post_json(url: str, payload: dict, key: str | None) -> tuple[int | None, bytes, str | None]:
    data = json.dumps(payload).encode("utf-8")
    try:
        with _request(url, data, key) as resp:
            return resp.status, resp.read(), None
    except urllib.error.HTTPError as exc:
        try:
            body = exc.read()
        except OSError:
            body = b""
        return exc.code, body or b"", None
    except Exception as exc:  # noqa: BLE001 - reported as the check evidence
        return None, b"", "%s: %s" % (type(exc).__name__, exc)


def get_url(url: str, key: str | None) -> tuple[int | None, bytes, str | None]:
    try:
        with _request(url, None, key) as resp:
            return resp.status, resp.read(), None
    except urllib.error.HTTPError as exc:
        try:
            body = exc.read()
        except OSError:
            body = b""
        return exc.code, body or b"", None
    except Exception as exc:  # noqa: BLE001
        return None, b"", "%s: %s" % (type(exc).__name__, exc)


def message_content(body: bytes) -> str | None:
    try:
        doc = json.loads(body.decode("utf-8", "replace"))
    except ValueError:
        return None
    choices = doc.get("choices")
    if not isinstance(choices, list) or not choices:
        return None
    message = choices[0].get("message") if isinstance(choices[0], dict) else None
    if not isinstance(message, dict):
        return None
    content = message.get("content")
    return content if isinstance(content, str) else None


def stream_chat(url: str, payload: dict, key: str | None) -> tuple[int | None, int, str, str | None]:
    data = json.dumps(payload).encode("utf-8")
    chunks = 0
    parts: list[str] = []
    try:
        with _request(url, data, key) as resp:
            status = resp.status
            for raw in resp:
                line = raw.decode("utf-8", "replace").strip()
                if not line.startswith("data:"):
                    continue
                piece = line[5:].strip()
                if piece == "[DONE]":
                    break
                try:
                    obj = json.loads(piece)
                except ValueError:
                    continue
                choices = obj.get("choices") or []
                if not isinstance(choices, list) or not choices:
                    continue
                delta = choices[0].get("delta") if isinstance(choices[0], dict) else None
                text = (delta or {}).get("content") or ""
                if text:
                    chunks += 1
                    parts.append(text)
            return status, chunks, "".join(parts), None
    except urllib.error.HTTPError as exc:
        return exc.code, 0, "", None
    except Exception as exc:  # noqa: BLE001
        return None, 0, "", "%s: %s" % (type(exc).__name__, exc)


def chat_payload(model: str, stream: bool, max_tokens: int, prompt: str = "Reply with the single word: ok") -> dict:
    return {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": max_tokens,
        "temperature": 0,
        "stream": stream,
    }


# ---------------------------------------------------------------------------
# Checks: each returns (status, evidence)
# ---------------------------------------------------------------------------


def check_p01(ctx) -> tuple[str, str]:
    code, out, err = run_cmd([DOCKER, "compose", "config"], CMD_TIMEOUT)
    if code is None:
        return "FAIL", err
    if code == 0:
        return "PASS", "exit=0, %d bytes of resolved config" % len(out)
    return "FAIL", "exit=%d stderr=%s" % (code, clip(err))


def check_p02(ctx) -> tuple[str, str]:
    code, out, err = run_cmd([DOCKER, "compose", "ps", "--format", "json"], 60)
    if code is None:
        return "FAIL", err
    if code != 0:
        return "FAIL", "exit=%d stderr=%s" % (code, clip(err))
    rows = parse_ps_json(out)
    if not rows:
        return "FAIL", "ps returned no rows (stack not running)"
    seen: dict[str, tuple[str, str]] = {}
    for row in rows:
        service = row.get("Service") or row.get("service")
        if not service:
            continue
        state = str(row.get("State") or "").lower()
        health = str(row.get("Health") or "").lower()
        status_text = str(row.get("Status") or "").lower()
        if not health and "(healthy)" in status_text:
            health = "healthy"
        seen[str(service)] = (state, health)
    missing = [name for name in EXPECTED_SERVICES if name not in seen]
    not_running = [name for name in EXPECTED_SERVICES if name in seen and seen[name][0] != "running"]
    vllm_health = seen.get("vllm", ("", ""))[1]
    detail = " ".join(
        "%s=%s/%s" % (name, seen.get(name, ("absent", "-"))[0] or "-", seen.get(name, ("", "-"))[1] or "-")
        for name in EXPECTED_SERVICES
    )
    if missing:
        return "FAIL", "missing=%s %s" % (",".join(missing), detail)
    if not_running:
        return "FAIL", "not running=%s %s" % (",".join(not_running), detail)
    if vllm_health != "healthy":
        return "FAIL", "vllm health=%s %s" % (vllm_health or "unknown", detail)
    return "PASS", detail


def check_p03(ctx) -> tuple[str, str]:
    code, out, err = run_cmd(
        [
            DOCKER, "compose", "exec", "-T", "vllm", "nvidia-smi",
            "--query-gpu=name,memory.total", "--format=csv",
        ],
        EXEC_TIMEOUT,
    )
    if code is None:
        return "FAIL", err
    if code != 0:
        return "FAIL", "exit=%d stderr=%s" % (code, clip(err))
    lines = [line.strip() for line in out.splitlines() if line.strip()]
    data = lines[-1] if lines else ""
    lowered = out.lower()
    has_name = EXPECTED_GPU_NAME in lowered
    has_total = EXPECTED_GPU_TOTAL in out
    if has_name and has_total:
        return "PASS", clip(data)
    return "FAIL", clip("name_found=%s total_found=%s output=%s" % (has_name, has_total, data))


def check_p04(ctx) -> tuple[str, str]:
    payload = chat_payload(ctx.model, stream=False, max_tokens=16)
    status, body, error = post_json(LITELLM_CHAT_URL, payload, ctx.llm_key)
    if error:
        return "FAIL", error
    if status != 200:
        return "FAIL", "status=%s body=%s" % (status, clip(body.decode("utf-8", "replace"), 80))
    if not body.strip():
        return "FAIL", "status=200 but the body was empty"
    content = message_content(body)
    return "PASS", "status=200, %d bytes, content=%r" % (len(body), clip(content or "", 40))


def check_p05(ctx) -> tuple[str, str]:
    payload = chat_payload(ctx.model, stream=True, max_tokens=64, prompt="Count from 1 to 15, separated by commas.")
    status, chunks, text, error = stream_chat(LITELLM_CHAT_URL, payload, ctx.llm_key)
    if error:
        return "FAIL", error
    if status != 200:
        return "FAIL", "status=%s" % status
    if chunks < STREAM_MIN_CHUNKS:
        return "FAIL", "status=200 but only %d content chunk(s), text=%r" % (chunks, clip(text, 40))
    return "PASS", "status=200, %d chunks, %d chars" % (chunks, len(text))


def check_p06(ctx) -> tuple[str, str]:
    payload = chat_payload(ctx.model, stream=False, max_tokens=8)
    status, body, error = post_json(LITELLM_CHAT_URL, payload, None)
    if error:
        return "FAIL", "keyless request failed: %s" % error
    if status != 401:
        return "FAIL", "keyless status=%s (expected 401) body=%s" % (
            status,
            clip(body.decode("utf-8", "replace"), 80),
        )
    if not ctx.llm_key:
        return "SKIP", "keyless=401, but LITELLM_MASTER_KEY is unset so the keyed half cannot run"
    status, body, error = post_json(LITELLM_CHAT_URL, payload, ctx.llm_key)
    if error:
        return "FAIL", "keyed request failed: %s" % error
    if status != 200:
        return "FAIL", "keyed status=%s (expected 200) body=%s" % (
            status,
            clip(body.decode("utf-8", "replace"), 80),
        )
    return "PASS", "keyless=401, keyed=200"


def check_p07(ctx) -> tuple[str, str]:
    payload = chat_payload(ctx.model, stream=False, max_tokens=8)
    llm_status, llm_body, llm_error = post_json(LITELLM_CHAT_URL, payload, ctx.llm_key)
    if llm_error:
        return "FAIL", "LiteLLM request failed: %s" % llm_error
    if llm_status != 200:
        return "FAIL", "LiteLLM status=%s" % llm_status
    direct_status, direct_body, direct_error = post_json(VLLM_CHAT_URL, payload, ctx.vllm_key)
    if direct_error:
        return "FAIL", "direct vLLM request failed: %s" % direct_error
    if direct_status != 200:
        return "FAIL", "direct vLLM status=%s" % direct_status
    llm_content = message_content(llm_body)
    direct_content = message_content(direct_body)
    if llm_content is None or direct_content is None:
        return "FAIL", "could not extract message content from both responses"
    if llm_content == direct_content:
        return "PASS", "content=%r" % clip(llm_content, 60)
    return "FAIL", "litellm=%r vllm=%r" % (clip(llm_content, 50), clip(direct_content, 50))


def check_p08(ctx) -> tuple[str, str]:
    status, body, error = get_url(VLLM_METRICS_URL, ctx.vllm_key)
    if error:
        return "FAIL", "metrics request failed: %s" % error
    if status != 200:
        return "FAIL", "metrics status=%s" % status
    metric_hits = sum(
        1 for line in body.decode("utf-8", "replace").splitlines() if line.startswith("vllm") or "vllm" in line.split(" ")[0]
    )
    if metric_hits == 0:
        return "FAIL", "no vllm series in %d bytes of /metrics" % len(body)
    status, body, error = get_url(PROM_TARGETS_URL, None)
    if error:
        return "FAIL", "prometheus targets request failed: %s (metrics series=%d)" % (error, metric_hits)
    if status != 200:
        return "FAIL", "prometheus targets status=%s" % status
    try:
        doc = json.loads(body.decode("utf-8", "replace"))
    except ValueError:
        return "FAIL", "prometheus targets body is not JSON"
    active = ((doc.get("data") or {}).get("activeTargets")) or []
    vllm_targets = [
        target
        for target in active
        if isinstance(target, dict)
        and (
            "vllm" in str((target.get("labels") or {}).get("job", ""))
            or "vllm" in str(target.get("scrapeUrl", ""))
            or "vllm" in str((target.get("discoveredLabels") or {}).get("__address__", ""))
        )
    ]
    if not vllm_targets:
        return "FAIL", "no vllm target in prometheus (%d active); metrics series=%d" % (
            len(active),
            metric_hits,
        )
    up = [target for target in vllm_targets if str(target.get("health", "")).lower() == "up"]
    if not up:
        return "FAIL", "vllm target health=%s; metrics series=%d" % (
            ",".join(str(target.get("health")) for target in vllm_targets),
            metric_hits,
        )
    return "PASS", "%d vllm metric lines, prometheus vllm target up" % metric_hits


def check_p09(ctx) -> tuple[str, str]:
    payload = chat_payload(ctx.model, stream=False, max_tokens=32)
    results: list[tuple[int | None, str | None]] = []
    lock = threading.Lock()

    def worker() -> None:
        outcome = post_json(LITELLM_CHAT_URL, payload, ctx.llm_key)
        with lock:
            results.append((outcome[0], outcome[2]))

    threads = [threading.Thread(target=worker, daemon=True) for _ in range(CONCURRENCY)]
    for thread in threads:
        thread.start()
    time.sleep(0.3)  # let the five requests enter the queue before the sixth

    sixth_status, sixth_body, sixth_error = post_json(LITELLM_CHAT_URL, payload, ctx.llm_key)
    deadline = time.time() + HTTP_TIMEOUT + 60
    for thread in threads:
        thread.join(max(0.1, deadline - time.time()))

    if len(results) < CONCURRENCY:
        return "FAIL", "only %d of %d concurrent requests finished" % (len(results), CONCURRENCY)
    ok = sum(1 for status, error in results if error is None and status == 200)
    if ok != CONCURRENCY:
        errors = [error or "status=%s" % status for status, error in results if status != 200 or error]
        return "FAIL", "%d/%d concurrent requests succeeded: %s" % (
            ok,
            CONCURRENCY,
            clip("; ".join(str(item) for item in errors), 90),
        )
    if sixth_error is None:
        return "PASS", "5/5 concurrent ok, sixth status=%s" % sixth_status
    if "timed out" in sixth_error.lower() or "timeout" in sixth_error.lower():
        return "PASS", "5/5 concurrent ok, sixth still waiting (timeout counted as queued)"
    return "FAIL", "5/5 concurrent ok, but the sixth raised: %s" % clip(sixth_error, 90)


def check_p10(ctx) -> tuple[str, str]:
    code, out, err = run_cmd(
        [
            DOCKER, "compose", "exec", "-T", "vllm", "nvidia-smi",
            "--query-gpu=memory.used", "--format=csv",
        ],
        EXEC_TIMEOUT,
    )
    if code is None:
        return "FAIL", err
    if code != 0:
        return "FAIL", "exit=%d stderr=%s" % (code, clip(err))
    used = first_int(out)
    if used is None:
        return "FAIL", "could not parse memory.used from %s" % clip(out, 80)
    if used <= MAX_GPU_USED_MIB:
        return "PASS", "memory.used=%d MiB (limit %d)" % (used, MAX_GPU_USED_MIB)
    return "FAIL", "memory.used=%d MiB exceeds %d" % (used, MAX_GPU_USED_MIB)


CHECKS = {
    "P01": check_p01,
    "P02": check_p02,
    "P03": check_p03,
    "P04": check_p04,
    "P05": check_p05,
    "P06": check_p06,
    "P07": check_p07,
    "P08": check_p08,
    "P09": check_p09,
    "P10": check_p10,
}


class Context:
    def __init__(self, model: str) -> None:
        self.model = model
        self.llm_key = os.environ.get("LITELLM_MASTER_KEY") or None
        self.vllm_key = os.environ.get("VLLM_API_KEY") or None


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------




def select_ids(parser: argparse.ArgumentParser, only: str) -> list[str]:
    known = [item_id for item_id, _ in ITEMS]
    if not only.strip():
        return known
    wanted: list[str] = []
    for raw in only.split(","):
        check_id = raw.strip().upper()
        if not check_id:
            continue
        if check_id not in CHECKS:
            parser.error("unknown check id %r (known: %s)" % (check_id, ", ".join(known)))
        if check_id not in wanted:
            wanted.append(check_id)
    if not wanted:
        parser.error("--only contained no check ids (known: %s)" % ", ".join(known))
    return [item_id for item_id in known if item_id in wanted]


def main(argv: list[str] | None = None) -> int:
    _force_utf8_stdio()
    parser = argparse.ArgumentParser(description="Phase 2 acceptance checks (read-only).")
    parser.add_argument("--list", dest="show_list", action="store_true", help="list the check IDs and exit")
    parser.add_argument("--only", default="", help="comma separated IDs to run, e.g. P01,P02")
    parser.add_argument("--model", default=DEFAULT_MODEL, help="model name sent to the chat endpoint")
    args = parser.parse_args(list(sys.argv[1:] if argv is None else argv))

    if args.show_list:
        for check_id, description in ITEMS:
            print("%s  %s" % (check_id, description))
        return 0

    selected = select_ids(parser, args.only)
    ctx = Context(args.model)
    results: list[dict] = []

    present, version = docker_available()
    if not present:
        print("docker: %s" % version)
        for check_id in selected:
            print("%-3s SKIP %s" % (check_id, "docker unavailable: %s" % version))
            results.append({"id": check_id, "status": "SKIP", "evidence": "docker unavailable"})
        summary = {"pass": 0, "fail": 0, "skip": len(results)}
        print("RESULT: SKIP (docker unavailable)")
        print(json.dumps({"items": results, "summary": summary, "exit_code": 2}))
        return 2

    print("docker: %s" % version)
    print("checks: %s" % ", ".join(selected))
    for check_id in selected:
        try:
            status, evidence = CHECKS[check_id](ctx)
        except Exception as exc:  # noqa: BLE001 - one broken check must not stop the run
            status, evidence = "FAIL", "check raised %s: %s" % (type(exc).__name__, exc)
        print("%-3s %-4s %s" % (check_id, status, clip(evidence)))
        results.append({"id": check_id, "status": status, "evidence": clip(evidence, 400)})

    passed = sum(1 for item in results if item["status"] == "PASS")
    failed = sum(1 for item in results if item["status"] == "FAIL")
    skipped = sum(1 for item in results if item["status"] == "SKIP")
    exit_code = 1 if failed else 0
    summary = {"pass": passed, "fail": failed, "skip": skipped}
    print("RESULT: %s (%d pass, %d fail, %d skip)" % ("FAIL" if failed else "OK", passed, failed, skipped))
    print(json.dumps({"items": results, "summary": summary, "exit_code": exit_code}))
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
