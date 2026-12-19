#!/usr/bin/env python3
"""Static checks for the local inference stack configuration.

Reads and validates:

    infra/docker-compose.yml
    infra/litellm/config.yaml
    infra/prometheus/prometheus.yml

The YAML files are parsed with ``yaml.safe_load`` when PyYAML happens to be
installed; otherwise the same checks run on a line-oriented scan, so the script
never requires a third-party package. ``--no-yaml`` forces the fallback path so
both code paths can be exercised on a machine that does have PyYAML.

``${VAR}`` / ``${VAR:-default}`` placeholders in the compose file are resolved
from ``infra/.env`` when it exists, then from ``infra/.env.example``. No secret
value is read for comparison and no secret is printed.

Usage
-----
    python infra/scripts/check_config.py
    python infra/scripts/check_config.py --root infra
    python infra/scripts/check_config.py --no-yaml --verbose

Exit codes: 0 = every item OK, 1 = at least one item FAIL.
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

try:  # optional: the checks must also work without PyYAML
    import yaml  # type: ignore
except Exception:  # noqa: BLE001 - any import failure means "not available"
    yaml = None  # type: ignore

DEFAULT_ROOT = Path(__file__).resolve().parent.parent

EXPECTED_SERVICES = ("vllm", "litellm", "prometheus")
EXPECTED_MAX_MODEL_LEN = 32768
EXPECTED_MAX_NUM_SEQS = 5
EXPECTED_GPU_MEM_UTIL = 0.90
EXPECTED_VOLUME_COUNT = 2
EXPECTED_API_BASE = "http://vllm:8000/v1"
EXPECTED_SCRAPE_TARGET = "vllm:8000"
EXPECTED_METRICS_PATH = "/metrics"

PLACEHOLDER = re.compile(r"\$\{([A-Za-z_][A-Za-z0-9_]*)(?::-([^}]*))?\}")

FLAG_MAX_MODEL_LEN = "--max-model-len"
FLAG_MAX_NUM_SEQS = "--max-num-seqs"
FLAG_GPU_MEM_UTIL = "--gpu-memory-utilization"


def _force_utf8_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except OSError:
                pass


# ---------------------------------------------------------------------------
# Reporting
# ---------------------------------------------------------------------------


class Report:
    def __init__(self, verbose: bool = False) -> None:
        self.verbose = verbose
        self.failures: list[str] = []
        self.total = 0

    def check(self, label: str, passed: bool, detail: str) -> None:
        self.total += 1
        print("%-60s %s  %s" % (label, "OK  " if passed else "FAIL", detail))
        if not passed:
            self.failures.append("%s: %s" % (label, detail))

    def note(self, text: str) -> None:
        if self.verbose:
            print("     . " + text)


# ---------------------------------------------------------------------------
# Environment substitution
# ---------------------------------------------------------------------------


def load_env(root: Path) -> dict[str, str]:
    """Values from .env.example, overridden by .env when present."""
    values: dict[str, str] = {}
    for name in (".env.example", ".env"):
        path = root / name
        if not path.is_file():
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except OSError:
            continue
        for raw in text.splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            key = key.strip()
            if key.startswith("export "):
                key = key[len("export "):].strip()
            if not key:
                continue
            value = value.strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
                value = value[1:-1]
            values[key] = value
    return values


def substitute(text: str, env: dict[str, str], report: Report, label: str) -> str:
    """Expand ${VAR} placeholders.

    Keys that are still unset (empty secret values in .env.example, for
    example) are only noted: the value-level checks below catch anything that
    actually matters, and an unset secret must not fail this script.
    """
    unresolved: list[str] = []

    def replace(match: re.Match[str]) -> str:
        key = match.group(1)
        default = match.group(2)
        if key in env and env[key] != "":
            return env[key]
        if default is not None:
            return default
        unresolved.append(key)
        return match.group(0)

    result = PLACEHOLDER.sub(replace, text)
    if unresolved:
        report.note(
            "%s: unset placeholders left as-is: %s"
            % (label, ", ".join(sorted(set(unresolved)))),
        )
    return result


# ---------------------------------------------------------------------------
# YAML helpers
# ---------------------------------------------------------------------------


def read_text(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8")
    except OSError:
        return None


def parse_yaml(text: str) -> dict | None:
    if yaml is None:
        return None
    try:
        loaded = yaml.safe_load(text)
    except Exception:  # noqa: BLE001 - malformed YAML is reported by the checks
        return None
    return loaded if isinstance(loaded, dict) else None


def block_lines(text: str, key: str, indent: int = 0) -> list[str]:
    """Lines of the YAML block that starts with ``key:`` at the given indent."""
    lines = text.splitlines()
    prefix = " " * indent + key + ":"
    start = None
    for index, line in enumerate(lines):
        if line.rstrip() == prefix.rstrip():
            start = index
            break
    if start is None:
        return []
    collected = [lines[start]]
    for line in lines[start + 1:]:
        stripped = line.strip()
        if not stripped:
            collected.append(line)
            continue
        current_indent = len(line) - len(line.lstrip(" "))
        if current_indent <= indent:
            break
        collected.append(line)
    return collected


def child_keys(lines: list[str], indent: int = 2) -> list[str]:
    keys: list[str] = []
    prefix = " " * indent
    for line in lines[1:]:
        if not line.startswith(prefix):
            continue
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if len(line) - len(line.lstrip(" ")) != indent:
            continue
        match = re.match(r"^([A-Za-z0-9_.\-]+):", stripped)
        if match:
            keys.append(match.group(1))
    return keys


def _strip_comment(line: str) -> str:
    in_single = False
    in_double = False
    for index, char in enumerate(line):
        if char == "'" and not in_double:
            in_single = not in_single
        elif char == '"' and not in_single:
            in_double = not in_double
        elif char == "#" and not in_single and not in_double:
            if index == 0 or line[index - 1] in (" ", "\t"):
                return line[:index]
    return line


def tokenize(lines: list[str]) -> list[str]:
    tokens: list[str] = []
    for line in lines:
        cleaned = _strip_comment(line)
        for raw in cleaned.split():
            token = raw.strip().strip(",")
            if len(token) >= 2 and token[0] == token[-1] and token[0] in ("'", '"'):
                token = token[1:-1]
            if not token or token in ("-", "[", "]", "{}", ":", "|", ">-", ">", "|-"):
                continue
            tokens.append(token)
    return tokens


def find_flag_value(tokens: list[str], flag: str) -> str | None:
    for index, token in enumerate(tokens):
        if token == flag:
            if index + 1 < len(tokens):
                return tokens[index + 1]
            return None
        if token.startswith(flag + "="):
            return token[len(flag) + 1:]
    return None


def as_int(value: str | None) -> int | None:
    if value is None:
        return None
    try:
        return int(str(value).strip().strip("'\""))
    except ValueError:
        return None


def as_float(value: str | None) -> float | None:
    if value is None:
        return None
    try:
        return float(str(value).strip().strip("'\""))
    except ValueError:
        return None


# ---------------------------------------------------------------------------
# Compose checks
# ---------------------------------------------------------------------------


def compose_service_block(text: str, service: str) -> list[str]:
    services = block_lines(text, "services", 0)
    if not services:
        return []
    prefix = "  " + service + ":"
    start = None
    for index, line in enumerate(services):
        if line.rstrip() == prefix:
            start = index
            break
    if start is None:
        return []
    collected = [services[start]]
    for line in services[start + 1:]:
        stripped = line.strip()
        if not stripped:
            collected.append(line)
            continue
        if len(line) - len(line.lstrip(" ")) <= 2:
            break
        collected.append(line)
    return collected


def check_compose(
    report: Report,
    compose_text: str | None,
    compose_data: dict | None,
    env: dict[str, str],
) -> None:
    if compose_text is None:
        report.check("compose: docker-compose.yml readable", False, "file missing or unreadable")
        return
    report.check("compose: docker-compose.yml readable", True, "%d bytes" % len(compose_text))

    resolved = substitute(compose_text, env, report, "compose")
    data = compose_data
    if data is not None:
        data = _resolve_tree(data, env)

    # 1. three services -----------------------------------------------------
    if data is not None and isinstance(data.get("services"), dict):
        names = list(data["services"].keys())
    else:
        names = child_keys(block_lines(resolved, "services", 0), 2)
    missing = [name for name in EXPECTED_SERVICES if name not in names]
    report.check(
        "compose: services vllm/litellm/prometheus",
        not missing,
        "found=%s" % (names if names else "none")
        + ("" if not missing else " missing=%s" % ",".join(missing)),
    )

    # 2. nvidia GPU reservation on vllm -------------------------------------
    gpu_ok = False
    gpu_detail = "no nvidia reservation found"
    if data is not None:
        vllm = ((data.get("services") or {}).get("vllm") or {})
        devices = (
            ((vllm.get("deploy") or {}).get("resources") or {})
            .get("reservations", {})
            .get("devices")
        )
        if isinstance(devices, list):
            for device in devices:
                if not isinstance(device, dict):
                    continue
                driver = str(device.get("driver") or "")
                caps = [str(cap) for cap in (device.get("capabilities") or [])]
                if driver == "nvidia" and "gpu" in caps:
                    gpu_ok = True
                    gpu_detail = "driver=%s capabilities=%s" % (driver, caps)
                    break
        if not gpu_ok:
            gpu_detail = "deploy.resources.reservations.devices has no nvidia/gpu entry"
    else:
        vllm_block = compose_service_block(resolved, "vllm")
        has_driver = bool(re.search(r"driver:\s*nvidia\b", "\n".join(vllm_block)))
        has_cap = bool(re.search(r"-\s*gpu\b", "\n".join(vllm_block)))
        gpu_ok = has_driver and has_cap
        gpu_detail = "driver:nvidia=%s capabilities:gpu=%s" % (has_driver, has_cap)
    report.check("compose: vllm reserves an nvidia GPU", gpu_ok, gpu_detail)

    # 3-5. vLLM flags -------------------------------------------------------
    if data is not None:
        vllm = ((data.get("services") or {}).get("vllm") or {})
        command = vllm.get("command")
        if isinstance(command, str):
            flag_tokens = tokenize([command])
        elif isinstance(command, list):
            flag_tokens = tokenize([str(item) for item in command])
        else:
            flag_tokens = []
    else:
        flag_tokens = tokenize(compose_service_block(resolved, "vllm"))

    max_len = as_int(find_flag_value(flag_tokens, FLAG_MAX_MODEL_LEN))
    report.check(
        "compose: vllm --max-model-len %d" % EXPECTED_MAX_MODEL_LEN,
        max_len == EXPECTED_MAX_MODEL_LEN,
        "found=%s" % ("missing" if max_len is None else max_len),
    )

    max_seqs = as_int(find_flag_value(flag_tokens, FLAG_MAX_NUM_SEQS))
    report.check(
        "compose: vllm --max-num-seqs %d" % EXPECTED_MAX_NUM_SEQS,
        max_seqs == EXPECTED_MAX_NUM_SEQS,
        "found=%s" % ("missing" if max_seqs is None else max_seqs),
    )

    raw_util = find_flag_value(flag_tokens, FLAG_GPU_MEM_UTIL)
    util = as_float(raw_util)
    report.check(
        "compose: vllm --gpu-memory-utilization %.2f" % EXPECTED_GPU_MEM_UTIL,
        util is not None and abs(util - EXPECTED_GPU_MEM_UTIL) < 1e-6,
        "found=%s" % ("missing" if raw_util is None else raw_util),
    )

    # 6. exactly two top-level volumes --------------------------------------
    if data is not None and isinstance(data.get("volumes"), dict):
        volume_keys = list(data["volumes"].keys())
    else:
        volume_keys = child_keys(block_lines(resolved, "volumes", 0), 2)
    report.check(
        "compose: %d top-level named volumes" % EXPECTED_VOLUME_COUNT,
        len(volume_keys) == EXPECTED_VOLUME_COUNT,
        "found=%d %s" % (len(volume_keys), volume_keys),
    )

    # Windows host bind mounts for model weights are not allowed.
    windows_bind = re.search(r"(?m)^\s*-\s*['\"]?[A-Za-z]:[\\/]", resolved)
    report.check(
        "compose: no Windows host bind mount",
        windows_bind is None,
        "none" if windows_bind is None else "found: " + windows_bind.group(0).strip(),
    )


def _resolve_tree(node: object, env: dict[str, str]) -> object:
    if isinstance(node, dict):
        return {key: _resolve_tree(value, env) for key, value in node.items()}
    if isinstance(node, list):
        return [_resolve_tree(value, env) for value in node]
    if isinstance(node, str):
        def replace(match: re.Match[str]) -> str:
            key = match.group(1)
            default = match.group(2)
            if key in env and env[key] != "":
                return env[key]
            return default if default is not None else match.group(0)

        return PLACEHOLDER.sub(replace, node)
    return node


# ---------------------------------------------------------------------------
# LiteLLM checks
# ---------------------------------------------------------------------------


def check_litellm(report: Report, text: str | None, data: dict | None) -> None:
    if text is None:
        report.check("litellm: config.yaml readable", False, "file missing or unreadable")
        return
    report.check("litellm: config.yaml readable", True, "%d bytes" % len(text))

    api_bases: list[str] = []
    if data is not None:
        model_list = data.get("model_list")
        if isinstance(model_list, list):
            for entry in model_list:
                if not isinstance(entry, dict):
                    continue
                params = entry.get("litellm_params") or {}
                base = params.get("api_base")
                if base:
                    api_bases.append(str(base).strip())
    else:
        api_bases = [
            match.group(1).strip().strip("'\"")
            for match in re.finditer(r"(?m)^\s*api_base:\s*(\S+)", text)
        ]

    report.check(
        "litellm: model api_base %s" % EXPECTED_API_BASE,
        EXPECTED_API_BASE in api_bases,
        "found=%s" % (api_bases if api_bases else "none"),
    )

    inline_secret = re.search(r"(?m)^\s*(api_key|master_key):\s*(?!os\.environ/)(\S+)", text)
    report.check(
        "litellm: secrets referenced via os.environ",
        inline_secret is None,
        "ok" if inline_secret is None else "inline value on line: " + inline_secret.group(0).strip(),
    )


# ---------------------------------------------------------------------------
# Prometheus checks
# ---------------------------------------------------------------------------


def check_prometheus(report: Report, text: str | None, data: dict | None) -> None:
    if text is None:
        report.check("prometheus: prometheus.yml readable", False, "file missing or unreadable")
        return
    report.check("prometheus: prometheus.yml readable", True, "%d bytes" % len(text))

    target_ok = False
    metrics_ok = False
    job_detail = "job vllm not found"

    if data is not None:
        scrape_configs = data.get("scrape_configs")
        if isinstance(scrape_configs, list):
            for job in scrape_configs:
                if not isinstance(job, dict):
                    continue
                if str(job.get("job_name", "")) != "vllm":
                    continue
                metrics_path = str(job.get("metrics_path") or "/metrics")
                targets: list[str] = []
                for config in job.get("static_configs") or []:
                    if not isinstance(config, dict):
                        continue
                    for target in config.get("targets") or []:
                        targets.append(str(target))
                target_ok = any(EXPECTED_SCRAPE_TARGET in target for target in targets)
                metrics_ok = metrics_path == EXPECTED_METRICS_PATH
                job_detail = "metrics_path=%s targets=%s" % (metrics_path, targets)
                break
    else:
        job_block = _prometheus_job_block(text, "vllm")
        if job_block:
            job_text = "\n".join(job_block)
            target_ok = EXPECTED_SCRAPE_TARGET in job_text
            metrics_match = re.search(r"metrics_path:\s*(\S+)", job_text)
            metrics_ok = bool(metrics_match) and metrics_match.group(1).strip().strip("'\"") == EXPECTED_METRICS_PATH
            job_detail = "metrics_path=%s target_present=%s" % (
                metrics_match.group(1) if metrics_match else "default /metrics",
                target_ok,
            )

    report.check(
        "prometheus: scrape target %s" % EXPECTED_SCRAPE_TARGET,
        target_ok,
        job_detail,
    )
    report.check(
        "prometheus: metrics_path %s" % EXPECTED_METRICS_PATH,
        metrics_ok,
        job_detail,
    )


def _prometheus_job_block(text: str, job_name: str) -> list[str]:
    marker = re.compile(r"^\s*-\s*job_name:\s*['\"]?%s['\"]?\s*$" % re.escape(job_name))
    lines = text.splitlines()
    start = None
    for index, line in enumerate(lines):
        if marker.match(_strip_comment(line).rstrip()):
            start = index
            break
    if start is None:
        return []
    base_indent = len(lines[start]) - len(lines[start].lstrip(" "))
    collected = [lines[start]]
    for line in lines[start + 1:]:
        if not line.strip():
            collected.append(line)
            continue
        indent = len(line) - len(line.lstrip(" "))
        if indent <= base_indent and re.match(r"^\s*-\s*job_name:", line):
            break
        collected.append(line)
    return collected


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", default=str(DEFAULT_ROOT), help="infra directory")
    parser.add_argument("--no-yaml", action="store_true", help="force the line-based scan")
    parser.add_argument("--verbose", action="store_true")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    _force_utf8_stdio()
    args = parse_args(list(sys.argv[1:] if argv is None else argv))
    root = Path(args.root).resolve()
    report = Report(verbose=args.verbose)

    use_yaml = yaml is not None and not args.no_yaml
    mode = "yaml.safe_load" if use_yaml else "line scan"
    print("checking %s (parser: %s)" % (root, mode))
    print("")

    env = load_env(root)
    report.note("env keys: %s" % ", ".join(sorted(env.keys())))

    compose_path = root / "docker-compose.yml"
    compose_text = read_text(compose_path)
    compose_data = parse_yaml(compose_text) if (use_yaml and compose_text) else None
    if use_yaml and compose_text is not None and compose_data is None:
        print("note: %s did not parse as a YAML mapping, falling back to line scan" % compose_path)
    check_compose(report, compose_text, compose_data, env)

    print("")
    litellm_path = root / "litellm" / "config.yaml"
    litellm_text = read_text(litellm_path)
    litellm_data = parse_yaml(litellm_text) if (use_yaml and litellm_text) else None
    check_litellm(report, litellm_text, litellm_data)

    print("")
    prom_path = root / "prometheus" / "prometheus.yml"
    prom_text = read_text(prom_path)
    prom_data = parse_yaml(prom_text) if (use_yaml and prom_text) else None
    check_prometheus(report, prom_text, prom_data)

    print("")
    if report.failures:
        print("RESULT: FAIL (%d of %d checks)" % (len(report.failures), report.total))
        for failure in report.failures:
            print("  - " + failure)
        return 1
    print("RESULT: OK (%d checks)" % report.total)
    return 0


if __name__ == "__main__":
    sys.exit(main())
