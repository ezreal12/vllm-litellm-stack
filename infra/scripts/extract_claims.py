#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""수치 클레임 추출기 (표준 라이브러리만).

대상: 38개 내용 문서에서 각 줄의 `숫자+단위` 패턴을 찾아
      (지표, 값, 단위, 조건, 파일:줄, provenance) 6요소로 기록한다.

사용법:
  python infra/scripts/extract_claims.py --check      # 추출 결과 JSON 출력, exit 0
  python infra/scripts/extract_claims.py --inventory  # docs/consistency/INVENTORY.md 재생성
  python infra/scripts/extract_claims.py --scaffold   # 검증 체크리스트 19개 생성
  python infra/scripts/extract_claims.py              # 전체 검사(위반 시 exit 1)

provenance 는 실측/계산/인용 중 하나로 추정하고 근거가 약하면 '불명'으로 쓴다.
"""

import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

INVENTORY = "docs/consistency/INVENTORY.md"
STATE_DIR = ".opencode/state/verifier-team-vs-consistency"
VERIFY_COUNT = 19

FILES = [
    "docs/JOURNAL.md",
    "docs/research/16gb-agents/INDEX.md",
    "docs/research/16gb-agents/B01-workload.md",
    "docs/research/16gb-agents/B02-capacity.md",
    "docs/research/16gb-agents/B03-training.md",
    "docs/research/16gb-agents/B04-quantization.md",
    "docs/research/16gb-agents/B05-engines.md",
    "docs/research/16gb-agents/B06-fork.md",
    "docs/research/16gb-agents/B07-offload.md",
    "docs/research/16gb-agents/B08-policy.md",
    "docs/research/16gb-agents/B09-agent-opt.md",
    "docs/research/16gb-agents/B10-eval.md",
    "docs/research/16gb-agents/B11-ops.md",
    "docs/research/16gb-agents/B12-security.md",
    "docs/research/16gb-agents/B13-alternatives.md",
    "docs/research/16gb-agents/B14-decision.md",
    "docs/research/16gb-agents/calc/concurrency.md",
    "docs/research/16gb-agents/calc/kv-budget.md",
    "docs/research/16gb-agents/calc/quant-bytes.md",
    "docs/research/2026-11-speed/W01-engine.md",
    "docs/research/2026-11-speed/W02-ttft.md",
    "docs/research/2026-11-speed/W03-engines.md",
    "docs/research/2026-11-speed/W04-serving.md",
    "docs/research/2026-11-speed/W05-quant.md",
    "docs/research/2026-11-speed/W06-models.md",
    "docs/research/2026-11-speed/W07-training.md",
    "docs/research/2026-11-speed/W08-platform.md",
    "docs/research/2026-11-speed/W09-workload.md",
    "docs/research/2026-11-speed/MATRIX.md",
    "docs/research/2026-11-speed/EVIDENCE.md",
    "docs/research/2026-11-speed/CONFLICTS.md",
    "docs/research/2026-11-speed/MASTER.md",
    "docs/research/2026-11-speed/README.md",
    "docs/research/2026-11-speed/REPORT.md",
    "infra/README.md",
    "infra/PHASE2-RUNBOOK.md",
    "infra/PHASE3-RESULT.md",
    "infra/INSTALL-OPTIONS.md",
]

# 단위 목록(길이 내림차순으로 먼저 매칭). 과제 명세의 단위 집합만 쓴다.
UNITS = [
    ("tok/s", r"tok/s"),
    ("tokens/s", r"tokens/s"),
    ("GiB", r"GiB"),
    ("MiB", r"MiB"),
    ("GB", r"GB"),
    ("ms", r"ms"),
    ("시간", r"시간"),
    ("초", r"초"),
    ("분", r"분"),
    ("토큰", r"토큰"),
    ("%", r"%"),
    ("배", r"배"),
    ("s", r"s(?![A-Za-z])"),
    ("x", r"x(?![A-Za-z])"),
]
UNIT_VALUES = {u for u, _ in UNITS}
UNIT_PATTERN = "|".join("(?:%s)" % p for _, p in UNITS)

# 숫자: 천단위 콤마 또는 소수. 앞에 영숫자/점이 붙은 것은 제외(버전·ID 오탐 방지).
NUM = r"(?<![A-Za-z0-9_.])(?:\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)"
CLAIM_RE = re.compile(NUM + r"\s*(?P<unit>" + UNIT_PATTERN + r")")

PROVENANCE_VALUES = {"실측", "계산", "인용", "불명"}

ASSERT_RE = re.compile(r"(이다|한다|된다|없다|아니다|확정|반드시|금지|필수|불가)")


def read_text(path):
    full = os.path.join(ROOT, path)
    with open(full, "r", encoding="utf-8-sig", errors="replace") as fh:
        return fh.read()


def normalize_number(raw):
    s = raw.replace(",", "")
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return s


def estimate_metric(prefix):
    prefix = re.sub(r"[\s\|:=~<>≤≥+\-]+$", "", prefix).strip()
    if not prefix:
        return "미상"
    segments = [seg.strip() for seg in prefix.split("|") if seg.strip()]
    if segments:
        prefix = segments[-1]
    prefix = re.sub(r"^[\-\*\u2022\d\.\)\]\s]+", "", prefix)
    tokens = [t for t in prefix.split() if re.search(r"[A-Za-z가-힣]", t)]
    if not tokens:
        return "미상"
    metric = " ".join(tokens[-4:])
    metric = metric.strip(":=,;")
    return metric or "미상"


def estimate_condition(line, start, end):
    paren = re.findall(r"[\(（]([^\)）]{1,50})[\)）]", line)
    if paren:
        return paren[-1].strip()
    bracket = re.findall(r"[\[［]([^\]］]{1,50})[\]］]", line)
    if bracket:
        return bracket[-1].strip()
    return "미상"


def estimate_provenance(line, relpath):
    posix = relpath.replace("\\", "/")
    if re.search(r"실측|측정|계측|관측|로그|실행 결과|실험 결과|observed|measured|bench", line, re.IGNORECASE):
        return "실측"
    if re.search(r"계산|산출|추정|추산|계상|환산|calc", line, re.IGNORECASE):
        return "계산"
    if re.search(r"인용|출처|문서|명시|발표|보고서|README|E\d{3}|arxiv|논문|공식", line, re.IGNORECASE):
        return "인용"
    if "/calc/" in posix:
        return "계산"
    if posix.endswith("docs/JOURNAL.md") or posix.endswith("infra/PHASE3-RESULT.md"):
        return "실측"
    if posix.endswith("EVIDENCE.md") or posix.endswith("infra/README.md") or posix.endswith("infra/INSTALL-OPTIONS.md"):
        return "인용"
    return "불명"


def extract_file(relpath):
    text = read_text(relpath)
    claims = []
    assertions = []
    for lineno, line in enumerate(text.splitlines(), 1):
        for m in CLAIM_RE.finditer(line):
            unit = m.group("unit")
            value = normalize_number(m.group(0)[: m.start("unit") - m.start()].strip())
            claims.append(
                {
                    "metric": estimate_metric(line[: m.start()]),
                    "value": value,
                    "unit": unit,
                    "condition": estimate_condition(line, m.start(), m.end()),
                    "file": relpath,
                    "line": lineno,
                    "location": "%s:%d" % (relpath, lineno),
                    "provenance": estimate_provenance(line, relpath),
                }
            )
        stripped = line.strip()
        if stripped and not stripped.startswith("#") and ASSERT_RE.search(stripped):
            assertions.append({"file": relpath, "line": lineno, "text": stripped})
    return claims, assertions


def extract_all():
    result = {"files": [], "total_claims": 0, "total_assertions": 0}
    per_file = {}
    for relpath in FILES:
        claims, assertions = extract_file(relpath)
        per_file[relpath] = claims
        result["files"].append(
            {
                "file": relpath,
                "claim_count": len(claims),
                "assertion_count": len(assertions),
            }
        )
        result["total_claims"] += len(claims)
        result["total_assertions"] += len(assertions)
    result["claims"] = per_file
    return result


def sanitize_cell(text):
    text = str(text).replace("|", "¦").replace("\r", " ").replace("\n", " ")
    return re.sub(r"\s+", " ", text).strip() or "미상"


def build_inventory(data):
    out = []
    out.append("# 수치 클레임 인벤토리")
    out.append("")
    out.append("생성 도구: `infra/scripts/extract_claims.py` (표준 라이브러리만 사용)")
    out.append("대상: 38개 문서")
    out.append("추출 방식: 각 줄의 `숫자+단위` 패턴. 단위 집합 = ms, s, 초, 토큰, tok/s, GiB, GB, MiB, %, x, 배, 분, 시간.")
    out.append("provenance 추정: 줄의 근거 표현과 파일 성격으로 `실측`/`계산`/`인용` 을 추정하고 근거가 약하면 `불명`.")
    out.append("")
    out.append("## 요약")
    out.append("")
    out.append("- 총 수치 클레임: %d" % data["total_claims"])
    out.append("- 총 단정 후보 문장: %d" % data["total_assertions"])
    out.append("- 대상 파일 수: %d" % len(FILES))
    out.append("")
    out.append("## 파일별 클레임")
    out.append("")
    for relpath in FILES:
        claims = data["claims"][relpath]
        out.append("### %s" % relpath)
        out.append("")
        out.append("| 지표 | 값 | 단위 | 조건 | 파일:줄 | provenance |")
        out.append("|---|---|---|---|---|---|")
        if not claims:
            out.append(
                "| (수치 클레임 없음) | - | - | 미상 | %s:1 | 불명 |" % relpath
            )
        else:
            for c in claims:
                out.append(
                    "| %s | %s | %s | %s | %s | %s |"
                    % (
                        sanitize_cell(c["metric"]),
                        sanitize_cell(c["value"]),
                        sanitize_cell(c["unit"]),
                        sanitize_cell(c["condition"]),
                        sanitize_cell(c["location"]),
                        sanitize_cell(c["provenance"]),
                    )
                )
        out.append("")
    out.append("## 파일별 클레임 개수 집계")
    out.append("")
    out.append("| 파일 | 클레임 수 |")
    out.append("|---|---|")
    for relpath in FILES:
        out.append("| %s | %d |" % (relpath, len(data["claims"][relpath])))
    out.append("| 합계 | %d |" % data["total_claims"])
    out.append("")
    out.append("## 정정 이력")
    out.append("")
    out.append(
        "- 2026-11-28: 최초 생성. 기존 측정 기록(JOURNAL.md, PHASE3-RESULT.md)은 덮어쓰지 않고 그대로 추출만 했다."
    )
    out.append("")
    return "\n".join(out)


def write_inventory(data):
    target = os.path.join(ROOT, INVENTORY)
    os.makedirs(os.path.dirname(target), exist_ok=True)
    with open(target, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(build_inventory(data))


def scaffold_verify():
    target_dir = os.path.join(ROOT, STATE_DIR)
    os.makedirs(target_dir, exist_ok=True)
    for idx in range(1, VERIFY_COUNT + 1):
        path = os.path.join(target_dir, "verify-%02d.md" % idx)
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("# verify-%02d\n" % idx)
    return VERIFY_COUNT


def full_check():
    problems = []
    for relpath in FILES:
        if not os.path.isfile(os.path.join(ROOT, relpath)):
            problems.append("누락 파일: %s" % relpath)

    inv_path = os.path.join(ROOT, INVENTORY)
    if not os.path.isfile(inv_path):
        problems.append("누락 파일: %s" % INVENTORY)
    else:
        with open(inv_path, "r", encoding="utf-8", errors="replace") as fh:
            inv = fh.read()
        header = "| 지표 | 값 | 단위 | 조건 | 파일:줄 | provenance |"
        if header not in inv:
            problems.append("INVENTORY.md 헤더 불일치")
        for relpath in FILES:
            if relpath not in inv:
                problems.append("INVENTORY.md 에 경로 없음: %s" % relpath)
        in_claims = False
        for line in inv.splitlines():
            if line == header:
                in_claims = True
                continue
            if in_claims:
                if not line.startswith("|"):
                    in_claims = False
                    continue
                if set(line.replace("|", "").strip()) <= set("-: "):
                    continue
                cells = [c.strip() for c in line.strip().strip("|").split("|")]
                if len(cells) != 6:
                    problems.append("INVENTORY.md 6열 아님: %s" % line[:80])
                    continue
                unit, prov = cells[2], cells[5]
                if unit not in UNIT_VALUES and unit != "-":
                    problems.append("INVENTORY.md 단위 위반(%s): %s" % (unit, line[:80]))
                if prov not in PROVENANCE_VALUES:
                    problems.append("INVENTORY.md provenance 위반(%s): %s" % (prov, line[:80]))

    for idx in range(1, VERIFY_COUNT + 1):
        path = os.path.join(ROOT, STATE_DIR, "verify-%02d.md" % idx)
        if not os.path.isfile(path):
            problems.append("누락 체크리스트: %s" % path)
            continue
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            first = fh.readline().strip()
        if first != "# verify-%02d" % idx:
            problems.append("체크리스트 첫 줄 불일치: %s" % path)

    if problems:
        for msg in problems:
            print("FAIL: %s" % msg)
        print("RESULT: FAIL (%d violations)" % len(problems))
        return 1
    print("RESULT: OK (38 files, 19 checklists, inventory valid)")
    return 0


def main(argv):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

    args = set(argv[1:])
    if "--check" in args:
        data = extract_all()
        json.dump(data, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
        return 0
    if "--inventory" in args:
        data = extract_all()
        write_inventory(data)
        print("WROTE %s (%d claims)" % (INVENTORY, data["total_claims"]))
        return 0
    if "--scaffold" in args:
        n = scaffold_verify()
        print("WROTE %d checklists under %s" % (n, STATE_DIR))
        return 0
    return full_check()


if __name__ == "__main__":
    sys.exit(main(sys.argv))
