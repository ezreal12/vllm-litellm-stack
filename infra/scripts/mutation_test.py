#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""mutation_test.py — check_consistency.py 의 R1~R12 변이 검출 시험 (표준 라이브러리만).

방식:
  1. 저장소의 검사 대상 문서·인용 대상을 임시 디렉터리에 복사한다(`infra/.env` 는 복사하지 않는다).
  2. 원본 사본에 대해 check_consistency.py 를 돌려 '기준선 위반 0' 을 확인한다.
  3. R1~R12 각각에 대해 위반 1개를 주입하고, 해당 규칙으로 다시 검사해 검출되는지 본다.
     (매 변이는 사본을 원상복구한 뒤 하나씩 주입한다.)
  4. '변이ID: 검출/미검출' 을 출력하고 12/12 이면 exit 0, 아니면 exit 1.
  5. 원본 파일은 읽기만 한다. 종료 시 원본 SHA-256 이 시작 시점과 같은지 확인한다.

사용:
  python infra/scripts/mutation_test.py
  python infra/scripts/mutation_test.py --keep   # 임시 디렉터리를 지우지 않는다
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHECKER = os.path.join(REPO_ROOT, "infra", "scripts", "check_consistency.py")

# 임시 사본에 옮길 파일 (docs/ 는 트리 전체, infra/ 는 인용·검사에 필요한 것만)
COPY_DOCS = "docs"
COPY_INFRA_FILES = [
    "infra/PHASE3-RESULT.md",
    "infra/README.md",
    "infra/docker-compose.yml",
    "infra/.env.example",
    "infra/scripts/measure_5stream.py",
    "infra/scripts/warmup.py",
]

# (변이ID, 대상 파일, [(old, new, count), ...])
# count 0 은 'old 를 앵커로 new 를 삽입' 이 아니라, 단순 치환 횟수다(1 = 첫 1회).
MUTATIONS = [
    (
        "R1",
        "docs/CANON.md",
        [("27.31 tok/s [실측]", "27.13 tok/s [실측]", 1)],
    ),
    (
        "R2",
        "docs/CANON.md",
        [
            ("5동시 합산 tok/s (24k×5)", "처리량 (24k×5)", 1),
            ("5스트림 합산 출력 tok/s", "출력 속도", 1),
        ],
    ),
    (
        "R3",
        "docs/CANON.md",
        [(
            "TTFT 분포 | 콜드·웜 미표기 / 동시성 5 / 프롬프트 24,000 토큰 / 캐시 미표기 |",
            "TTFT 분포 |  |",
            1,
        )],
    ),
    (
        "R4",
        "docs/CANON.md",
        [("캐시 미표기 | JOURNAL:166 · RES:C06 |", "캐시 미표기 |  |", 1)],
    ),
    (
        "R5",
        "docs/CANON.md",
        [("JOURNAL:166", "JOURNAL:99999", 1)],
    ),
    (
        "R6",
        "docs/consistency/ARITHMETIC.md",
        [("1,126.76 tok/s", "1,226.76 tok/s", 1)],
    ),
    (
        "R7",
        "docs/CANON.md",
        [("87.02 tok/s [계산]", "87.02 tok/s [실측]", 1)],
    ),
    (
        "R8",
        "docs/CANON.md",
        [("14.01 GiB / 14.4 GiB", "14.65 GiB / 14.4 GiB", 1)],
    ),
    (
        "R9",
        "docs/CANON.md",
        [(
            "\n## 2. 미측정 항목과 필요한 측정",
            "\n| TP-99 | 콜드 스타트 크기 | 5.69 s [실측] | E036 값을 우리 환경 실측으로 기록 | 동시성 1 | W02:65 |"
            "\n\n## 2. 미측정 항목과 필요한 측정",
            1,
        )],
    ),
    (
        "R10",
        "docs/CANON.md",
        [("27.31 tok/s [실측]", "27.31 tok/s [실측] (보정 33.33 tok/s)", 1)],
    ),
    (
        "R11",
        "docs/CANON.md",
        [(
            "\n## 2. 미측정 항목과 필요한 측정",
            "\n| TP-06 | 5동시 합산 tok/s (중복) | 28.5 tok/s [실측] | 중복 행 |"
            " 콜드·웜 미표기 / 동시성 5 / 프롬프트 24,000 토큰 / 캐시 미표기 | PHASE3:50 |"
            "\n\n## 2. 미측정 항목과 필요한 측정",
            1,
        )],
    ),
    (
        "R12",
        "docs/CANON.md",
        [("MASTER:27 · ARITH:A01", "MASTER:27", 1)],
    ),
]


def utf8_stdout() -> None:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
        except Exception:
            pass


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def source_files() -> list[str]:
    files = list(COPY_INFRA_FILES)
    for dirpath, _dirnames, filenames in os.walk(os.path.join(REPO_ROOT, COPY_DOCS)):
        for name in filenames:
            files.append(os.path.relpath(os.path.join(dirpath, name), REPO_ROOT).replace("\\", "/"))
    return sorted(set(files))


def build_temp_copy(root: str) -> None:
    """검사 대상만 임시 루트에 복사한다. infra/.env 는 절대 복사하지 않는다."""
    for relpath in source_files():
        src = os.path.join(REPO_ROOT, relpath)
        dst = os.path.join(root, relpath)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)


def restore(root: str, relpath: str) -> None:
    shutil.copy2(os.path.join(REPO_ROOT, relpath), os.path.join(root, relpath))


def apply_mutation(root: str, relpath: str, edits) -> None:
    path = os.path.join(root, relpath)
    with open(path, "r", encoding="utf-8-sig", errors="strict") as fh:
        text = fh.read()
    for old, new, count in edits:
        if old not in text:
            raise RuntimeError("변이 앵커 없음: %r (%s)" % (old, relpath))
        text = text.replace(old, new, count)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)


def run_checker(root: str, rules: str) -> tuple[int, dict | None]:
    cmd = [
        sys.executable, "-X", "utf8", CHECKER,
        "--root", root, "--rules", rules, "--json",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    data = None
    if proc.stdout.strip():
        try:
            data = json.loads(proc.stdout)
        except json.JSONDecodeError:
            data = None
    return proc.returncode, data


def main(argv: list[str]) -> int:
    utf8_stdout()
    keep = "--keep" in argv[1:]

    if not os.path.isfile(CHECKER):
        print("[오류] 검사기가 없습니다: %s" % CHECKER)
        return 2

    before = {p: sha256(os.path.join(REPO_ROOT, p)) for p in source_files()}

    tmp = tempfile.mkdtemp(prefix="canon-mutation-")
    print("임시 사본: %s" % tmp)
    print("원본 파일 %d개 SHA-256 기록" % len(before))
    print()

    try:
        build_temp_copy(tmp)

        rc, data = run_checker(tmp, "")
        baseline = 0 if data is None else data.get("total", -1)
        if rc != 0 or baseline != 0:
            print("기준선 실패: exit=%d total=%s" % (rc, baseline))
            if data:
                for v in data.get("violations", [])[:20]:
                    print("  - %s %s:%d %s" % (v["rule"], v["file"], v["line"], v["detail"]))
            return 1
        print("기준선: 위반 0 (exit 0)")
        print()

        detected = 0
        for rule, relpath, edits in MUTATIONS:
            restore(tmp, relpath)  # 이전 변이 원상복구
            try:
                apply_mutation(tmp, relpath, edits)
            except RuntimeError as exc:
                print("%s: 미검출 (주입 실패: %s)" % (rule, exc))
                restore(tmp, relpath)
                continue

            rc, data = run_checker(tmp, rule)
            count = -1 if data is None else data.get("counts", {}).get(rule, 0)
            hit = rc == 1 and count > 0
            detected += 1 if hit else 0
            print("%s: %s (%s)" % (rule, "검출" if hit else "미검출",
                                   "exit=%d, %d건" % (rc, count) if data else "JSON 파싱 실패"))
            restore(tmp, relpath)
        # 부정 통제: '## 정정 이력' 절 안의 값은 R10·R11 에서 제외돼야 한다.
        restore(tmp, "docs/CANON.md")
        apply_mutation(tmp, "docs/CANON.md", [(
            "## 정정 이력\n",
            "## 정정 이력\n\n33.33 tok/s [실측] (이전값 보존 구역)\n",
            1,
        )])
        rc, data = run_checker(tmp, "R10")
        excluded = data is not None and data.get("counts", {}).get("R10", 0) == 0
        print("R10 제외(정정 이력): %s" % ("통과" if excluded else "실패"))
        restore(tmp, "docs/CANON.md")

        print()
        print("RESULT: %d/%d" % (detected, len(MUTATIONS)))

        after = {p: sha256(os.path.join(REPO_ROOT, p)) for p in before}
        changed = [p for p in before if before[p] != after[p]]
        if changed:
            print("원본 변경 감지: %s" % ", ".join(changed))
            return 1
        print("원본 불변 확인: %d개 파일 SHA-256 동일" % len(before))

        return 0 if (detected == len(MUTATIONS) and excluded) else 1
    finally:
        if keep:
            print("임시 사본 유지: %s" % tmp)
        else:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
