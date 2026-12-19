#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""check_consistency.py — CANON 정본 위반 검사기 (표준 라이브러리만).

정본: `docs/CANON.md` (수치 단일 출처). 이 스크립트는 정본 문서와, 정본이
직접 인용하는 회계 문서(`docs/consistency/{ARITHMETIC,MEASUREMENTS}.md`)를
검사한다. 일반 리서치 문서는 대상이 아니다 — 그 문서들은 `docs/CONSISTENCY/
CONTRADICTIONS.md` 가 감사하는 *원천*이며, 정본 준수 의무가 없다. `--files`
로 추가 대상을 지정하면 같은 내용 규칙이 그 파일에도 적용된다.

규칙 (R1~R12 = CONTRADICTIONS.md 의 D1~D12)
  R1  (D1)  CANON 과 다른 값          — 정본 표의 대표값이 확정값(GOLDEN)과 다르다
  R2  (D2)  tok/s 기준 라벨 없음       — tok/s 수치 행에 단일/decode/prefill/end-to-end/합산/스트림당 라벨이 없다
  R3  (D3)  TTFT 조건 없음             — TTFT 수치 행의 조건 칸에 동시성/프롬프트/콜드·웜/캐시/유휴가 없다
  R4  (D4)  출처 없는 수치             — 수치 행의 출처 칸이 비었거나 출처 토큰이 없다
  R5  (D5)  파일:줄 인용 불일치         — file:line / 약칭:줄 인용이 파일·줄 범위를 벗어난다
  R6  (D6)  ARITHMETIC 검산 불일치      — ARITHMETIC.md 수식을 재계산해 기대값·허용오차와 대조한다
  R7  (D7)  계산을 실측처럼             — [실측] 태그 행에 계산 근거(×,÷,ARITH,계산/역산/추정/예측)가 있다
  R8  (D8)  14.4 GiB 초과인데 가능      — 수용 주장 행의 값 칸 GiB 총량이 14.4 GiB 를 넘는다
  R9  (D9)  타 하드웨어 수치에 '우리'   — 외부(E###/외부/인용) 값에 우리 실측 단정이 붙고 완화 표현이 없다
  R10 (D10) 확정값 외 값               — 정본 밖 수치를 확정값처럼 쓴다 (정정 이력 절은 제외)
  R11 (D11) 한 파일 내 두 값            — 같은 ID 가 한 파일에서 서로 다른 대표값으로 두 번 나온다 (정정 이력 절은 제외)
  R12 (D12) CONFLICTS 미언급            — [계산] 행의 출처에 ARITH/RES:C##/CONFLICTS 같은 모순·산술 기록이 없다

사용:
  python infra/scripts/check_consistency.py                 # 전체 검사 (위반 0 → exit 0)
  python infra/scripts/check_consistency.py --list-metrics   # 정본 지표 목록
  python infra/scripts/check_consistency.py --citations      # 인용 해석 결과
  python infra/scripts/check_consistency.py --arithmetic     # ARITHMETIC 재계산만
  python infra/scripts/check_consistency.py --json           # 기계 판독 JSON
  python infra/scripts/check_consistency.py --rules R1,R6    # 규칙 선택
  python infra/scripts/check_consistency.py --root <DIR>     # 다른 루트(임시 사본)에서 검사
  python infra/scripts/check_consistency.py --files a.md,b.md

종료 코드: 위반 0 → 0, 위반 ≥1 → 1, 파일/파싱 오류 → 2.
금지: `.env` 를 읽지 않는다. 문서 파일을 쓰지 않는다. 표준 라이브러리만 쓴다.
"""

from __future__ import annotations

import argparse
import ast
import json
import os
import re
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

CANON = "docs/CANON.md"
ARITH = "docs/consistency/ARITHMETIC.md"
MEASURE = "docs/consistency/MEASUREMENTS.md"

# 기본 검사 대상. R5 는 CANON + ARITH + MEASURE, R6 은 ARITH, 나머지는 CANON.
CONTENT_FILES = [CANON]
CITATION_FILES = [CANON, ARITH, MEASURE]

BUDGET_GIB = 14.4  # GPU_MEM_UTIL 0.90 × 16 GiB. CONTRADICTIONS D8 기준.

REPORT_PREFIX = "§｜"  # 표시용 구분자

# ---------------------------------------------------------------------------
# 확정값 스냅샷 (GOLDEN)
#   docs/CANON.md §1 의 값 칸에서 2026-11-28 에 채취한 수치 집합이다.
#   정본이 의도적으로 바뀌면 이 표도 같은 커밋에서 갱신한다(그 전까지는 드리프트로 본다).
#   R1 은 각 행의 '대표값'(값 칸 첫 수치), R10 은 값 칸의 모든 수치를 이 집합과 대조한다.
# ---------------------------------------------------------------------------
GOLDEN = {
    "TP-01": ["60"],
    "TP-02": ["36", "64"],
    "TP-03": ["5.2"],
    "TP-04": ["2500", "2760"],
    "TP-05": ["1126.76", "1127"],
    "TP-06": ["27.31"],
    "TP-07": ["28.89"],
    "TP-08": ["59.2"],
    "TP-09": ["87.02", "88.2", "60", "1.47"],
    "TP-10": ["25", "35"],
    "TP-11": ["5.25", "5.56"],
    "L-01": ["21416", "90", "114"],
    "L-02": ["27301", "27302"],
    "L-03": ["21445", "21447"],
    "L-04": ["739", "3048", "6354"],
    "L-05": [],
    "L-06": ["21500"],
    "L-07": ["21426", "126", "253", "21259"],
    "L-08": ["25.63", "27.48", "24", "5", "17.25", "19.83", "2", "5"],
    "L-09": ["21422", "21438", "16"],
    "L-10": ["5325", "75"],
    "L-11": ["10650", "50"],
    "L-12": ["3048", "91", "97.01"],
    "L-13": ["38533", "4552", "88.19"],
    "L-14": ["350", "1.643", "20", "0.094"],
    "M-01": ["16311", "806"],
    "M-02": ["61", "261", "572", "501"],
    "M-03": ["2.00"],  # 값 칸 표기: 2.00배
    "M-04": ["159.54", "160"],
    "M-05": ["163840", "164880", "1040", "0.63"],
    "M-06": ["14.01", "14.4"],
    "D-01": ["212"],
    "D-02": ["107", "55", "29", "2", "12", "7"],
    "D-03": ["25"],
    "D-04": ["61"],
    "D-05": ["15"],
    "D-06": ["5245", "218.54", "219"],
    "D-07": ["86078", "9.826"],
    "MS-01": [],
    "MS-02": [],
    "MS-03": [],
}

ID_RE = re.compile(r"^(TP|L|M|D|MS)-\d{2}$")
NUM_RE = re.compile(r"(?<![A-Za-z0-9_.])\d[\d,]*(?:\.\d+)?")
UNIT_NUM_RE = re.compile(
    r"(?<![A-Za-z0-9_.])\d[\d,]*(?:\.\d+)?\s*(?:tok/s|tokens/s|GiB|MiB|GB|ms|초|분|시간|토큰|%|배|s|x)"
)

PROV_TAG_RE = re.compile(r"\[(실측|계산|인용|미측정)")
MEASURED_TAG_RE = re.compile(r"\[실측")
CALC_TAG_RE = re.compile(r"\[계산")
HISTORY_HEADING = "## 정정 이력"

TOKS_LABELS = (
    "단일", "decode", "디코드", "prefill", "프리필", "end-to-end", "e2e",
    "합산", "스트림당", "동시", "ITL", "문서 표기",
)
TTFT_CONDITIONS = ("동시", "스트림", "프롬프트", "토큰", "콜드", "웜", "캐시", "유휴")
CALC_EVIDENCE = re.compile(r"계산|역산|산출|추정|예측|×|÷|ARITH:")
SOURCE_TOKEN = re.compile(r"[A-Z][A-Z0-9]{1,12}:[A-Z]?\d|E\d{3}|C\d{2}|A\d{2}|§")
CONFLICT_SOURCE = re.compile(r"ARITH:A\d{2}|RES:C\d{2}|CONFLICT|CONTRADICTION")
VALUE_UNIT_RE = re.compile(
    r"(?<![A-Za-z0-9_.])(\d[\d,]*(?:\.\d+)?)\s*(tok/s|tokens/s|ms|GiB|MiB|GB|%|배)"
)
FIT_CLAIM = re.compile(r"들어|가능|수용|fit|여유")
EXTERNAL = re.compile(r"\bE\d{3}\b|외부|타 하드웨어|다른 GPU|다른 환경|논문")
OWN_CLAIM = re.compile(r"우리|이 카드|RTX 5060|본 환경")
MEAS_VERB = re.compile(r"실측|측정|달성|기록|관측|나왔다")
HEDGE = re.compile(r"아님|아니다|외부|전이|가정|미측정|불가|인용")
GIB = re.compile(r"(\d[\d,]*(?:\.\d+)?)\s*GiB")

ALIAS_HINT = {
    "JOURNAL": "docs/JOURNAL.md",
    "PHASE3": "infra/PHASE3-RESULT.md",
    "REPORT": "docs/research/2026-11-speed/REPORT.md",
    "MASTER": "docs/research/2026-11-speed/MASTER.md",
    "MATRIX": "docs/research/2026-11-speed/MATRIX.md",
    "EVIDENCE": "docs/research/2026-11-speed/EVIDENCE.md",
    "W02": "docs/research/2026-11-speed/W02-ttft.md",
    "README": "docs/research/2026-11-speed/README.md",
    "RES": "docs/consistency/RESOLUTION.md",
    "ARITH": "docs/consistency/ARITHMETIC.md",
    "MEASURE": "docs/consistency/MEASUREMENTS.md",
    "CONFLICTS": "docs/research/2026-11-speed/CONFLICTS.md",
}

ALLOWED_AST = {
    ast.Expression, ast.BinOp, ast.UnaryOp, ast.Constant,
    ast.Add, ast.Sub, ast.Mult, ast.Div, ast.USub, ast.UAdd,
}


# ---------------------------------------------------------------------------
# 기반 유틸
# ---------------------------------------------------------------------------
def _utf8_stdout() -> None:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
        except Exception:
            pass


def norm_num(raw: str) -> str:
    """'1,126.76' → '1126.76', '2.00' → '2.0' 처럼 비교 가능한 문자열로 만든다."""
    s = raw.replace(",", "").strip()
    try:
        f = float(s)
    except ValueError:
        return s
    if f == int(f):
        return str(int(f))
    return repr(round(f, 10)).rstrip("0").rstrip(".")


def nums_in(text: str) -> list[str]:
    return [norm_num(m.group(0)) for m in NUM_RE.finditer(text or "")]


def gibs_in(text: str) -> list[float]:
    out = []
    for m in GIB.finditer(text or ""):
        try:
            out.append(float(m.group(1).replace(",", "")))
        except ValueError:
            pass
    return out


def split_cells(line: str) -> list[str] | None:
    s = line.strip()
    if not s.startswith("|") or not s.endswith("|"):
        return None
    return [c.strip() for c in s.strip("|").split("|")]


def is_separator(cells: list[str]) -> bool:
    return all(set(c.replace("|", "").strip()) <= set("-: ") for c in cells)


def read_lines(path: str) -> list[str]:
    with open(path, "r", encoding="utf-8-sig", errors="replace") as fh:
        return fh.read().splitlines()


def rel(root: str, path: str) -> str:
    try:
        return os.path.relpath(path, root).replace("\\", "/")
    except ValueError:
        return path


# ---------------------------------------------------------------------------
# 문서 모델
# ---------------------------------------------------------------------------
class Doc:
    def __init__(self, root: str, relpath: str):
        self.root = root
        self.relpath = relpath
        self.path = os.path.join(root, relpath)
        self.lines = read_lines(self.path)
        self.sections = self._sections()

    def _sections(self) -> list[str]:
        cur = ""
        out = []
        for line in self.lines:
            if line.startswith("## "):
                cur = line.strip()
            out.append(cur)
        return out

    def in_history(self, lineno: int) -> bool:
        """1-based lineno 이 '## 정정 이력' 절 안인가."""
        return self.sections[lineno - 1].strip() == HISTORY_HEADING if 0 < lineno <= len(self.lines) else False

    def table_rows(self, section_filter=None):
        """(lineno, cells, section) 를 돌려준다. 구분선·헤더는 건너뛴다."""
        for idx, line in enumerate(self.lines, 1):
            cells = split_cells(line)
            if not cells or is_separator(cells):
                continue
            sec = self.sections[idx - 1]
            if section_filter is not None and not section_filter(sec):
                continue
            yield idx, cells, sec


def load_canon(root: str) -> Doc:
    return Doc(root, CANON)


def canon_records(doc: Doc):
    """§1 정본 표의 행만 (lineno, cells) 로 돌려준다."""
    for lineno, cells, sec in doc.table_rows(lambda s: "정본 표" in s):
        if len(cells) >= 6 and ID_RE.match(cells[0]):
            yield lineno, cells


def canon_alias_map(doc: Doc) -> dict[str, str]:
    """CANON 약칭 표에서 별칭 → 경로를 읽는다. 실패하면 ALIAS_HINT 를 쓴다."""
    aliases = dict(ALIAS_HINT)
    for _, cells, sec in doc.table_rows(lambda s: "약칭" in s):
        if len(cells) < 2:
            continue
        names = re.findall(r"`([A-Za-z0-9]+)`", cells[0])
        path = cells[1].strip("` ")
        if names and path:
            for n in names:
                aliases[n] = path
    return aliases


# ---------------------------------------------------------------------------
# 산술식 평가 (ARITHMETIC.md 재계산)
# ---------------------------------------------------------------------------
def _safe_eval(expr: str) -> float:
    tree = ast.parse(expr, mode="eval")
    for node in ast.walk(tree):
        if type(node) not in ALLOWED_AST:
            raise ValueError("허용되지 않은 식: %r" % expr)
    return float(eval(compile(tree, "<arith>", "eval"), {"__builtins__": {}}, {}))


def sanitize_expr(part: str) -> str:
    s = part.split("(조건")[0]
    s = s.replace("−", "-").replace("—", "-").replace("–", "-")
    # 단위 토큰을 먼저 지운다('tok/s', 'ms/토큰', 'h/일' 처럼 슬래시를 포함한 단위 포함).
    # 연산자 '/' 는 앞뒤가 공백/괄호/숫자이므로 이 단계에서 지워지지 않는다.
    s = re.sub(r"[A-Za-z가-힣]+(?:/[A-Za-z가-힣]+)*", " ", s)
    s = s.replace("×", "*").replace("÷", "/")
    s = s.replace(",", "")
    s = re.sub(r"\s+", "", s)
    return s


def eval_formula(formula: str) -> list[float]:
    """수식 칸 → 계산값 목록. ';' 는 다중 결과, ' vs ' 는 [좌, 차, 차/우*100]."""
    body = formula.split("(조건")[0]
    results: list[float] = []
    for part in body.split(";"):
        part = part.strip()
        if not part:
            continue
        if " vs " in part:
            left, right = part.split(" vs ", 1)
            a = _safe_eval(sanitize_expr(left))
            b = _safe_eval(sanitize_expr(right))
            results.extend([a, abs(b - a), (abs(b - a) / b * 100.0) if b else 0.0])
        else:
            results.append(_safe_eval(sanitize_expr(part)))
    return results


def expected_numbers(cell: str) -> list[float]:
    text = cell.replace("−", "-").replace("—", "-").replace(",", "")
    return [float(m.group(0)) for m in re.finditer(r"-?\d+(?:\.\d+)?", text)]


def tolerances(cell: str) -> list[float]:
    out = [float(m.group(1)) for m in re.finditer(r"±\s*(\d+(?:\.\d+)?)", cell)]
    return out or [0.0]


def arith_rows(doc: Doc):
    for lineno, cells, sec in doc.table_rows(lambda s: "재계산 표" in s):
        if len(cells) >= 4 and re.match(r"^A\d{2}$", cells[0]):
            yield lineno, cells


# ---------------------------------------------------------------------------
# 검사 엔진
# ---------------------------------------------------------------------------
class Checker:
    def __init__(self, root: str, files: list[str] | None = None):
        self.root = root
        self.files = list(files or [])
        self.violations: list[dict] = []
        self.canon = Doc(root, CANON)
        self.aliases = canon_alias_map(self.canon)
        self.golden = {k: [norm_num(v) for v in vals] for k, vals in GOLDEN.items()}
        self.golden_union = {v for vals in self.golden.values() for v in vals}
        self.basename_index = self._index_basenames()
        self._seen = set()

    def _index_basenames(self) -> dict[str, list[str]]:
        """docs/·infra/ 아래 파일의 basename → 상대경로 목록. 내용은 읽지 않는다."""
        index: dict[str, list[str]] = {}
        for top in ("docs", "infra"):
            base = os.path.join(self.root, top)
            if not os.path.isdir(base):
                continue
            for dirpath, _dirnames, filenames in os.walk(base):
                for name in filenames:
                    if name == ".env":  # 비밀 파일은 색인조차 하지 않는다
                        continue
                    full = os.path.join(dirpath, name)
                    index.setdefault(name, []).append(rel(self.root, full))
        return index

    # -- 보고 ---------------------------------------------------------------
    def add(self, rule: str, doc: Doc | None, lineno: int, detail: str):
        key = (rule, doc.relpath if doc else "-", lineno, detail)
        if key in self._seen:
            return
        self._seen.add(key)
        self.violations.append({
            "rule": rule,
            "file": doc.relpath if doc else "-",
            "line": lineno,
            "detail": detail,
        })

    # -- R1: CANON 과 다른 값 ----------------------------------------------
    def r1(self, doc: Doc):
        for lineno, cells in canon_records(doc):
            ident, value = cells[0], cells[2]
            want = self.golden.get(ident, [])
            got = nums_in(value)
            if not want or not got:
                continue
            if got[0] != want[0] and got[0] not in want:
                self.add("R1", doc, lineno,
                         "%s 대표값 %s 이 확정값 %s 과 다름" % (ident, got[0], "/".join(want)))

    # -- R2: tok/s 기준 라벨 없음 ------------------------------------------
    def r2(self, doc: Doc, rows):
        for lineno, cells in rows:
            if not any("tok/s" in c or "tokens/s" in c for c in cells):
                continue
            label_area = " ".join(cells[1:4])
            if not any(lbl in label_area for lbl in TOKS_LABELS):
                self.add("R2", doc, lineno,
                         "tok/s 수치에 기준 라벨(단일/decode/prefill/end-to-end/합산/스트림당) 없음: %s"
                         % cells[0])

    # -- R3: TTFT 조건 없음 ------------------------------------------------
    def r3(self, doc: Doc, rows):
        for lineno, cells in rows:
            joined = " ".join(cells)
            if "TTFT" not in joined:
                continue
            if not any(nums_in(c) for c in cells[2:4]):
                continue  # 미측정·무수치 행은 조건 의무 없음
            cond = cells[4] if len(cells) >= 6 else " ".join(cells)
            if not any(m in cond for m in TTFT_CONDITIONS):
                self.add("R3", doc, lineno,
                         "TTFT 수치에 조건(동시성/프롬프트/콜드·웜/캐시/유휴) 없음: %s" % cells[0])

    # -- R4: 출처 없는 수치 ------------------------------------------------
    def r4(self, doc: Doc, rows, canon_mode: bool):
        for lineno, cells in rows:
            if not any(UNIT_NUM_RE.search(c) for c in cells[1:5]):
                continue
            if canon_mode and len(cells) >= 6:
                source = cells[5]
            else:
                source = cells[-1]
            if not source or not SOURCE_TOKEN.search(source):
                self.add("R4", doc, lineno,
                         "수치 행에 출처(file:line/E###/C##/A##/§) 없음: %s" % cells[0])

    # -- R6: ARITHMETIC 재계산 ---------------------------------------------
    def r6(self) -> dict:
        report = {}
        try:
            doc = Doc(self.root, ARITH)
        except FileNotFoundError:
            self.add("R6", None, 0, "ARITHMETIC.md 없음")
            return report
        for lineno, cells in arith_rows(doc):
            ident, formula, expected_cell, tol_cell = cells[0], cells[1], cells[2], cells[3]
            try:
                computed = eval_formula(formula)
                expected = expected_numbers(expected_cell)
            except Exception as exc:  # 파싱 불가도 위반으로 남긴다
                self.add("R6", doc, lineno, "%s 수식 해석 실패: %s" % (ident, exc))
                report[ident] = {"ok": False, "reason": "parse"}
                continue
            if not expected:
                self.add("R6", doc, lineno, "%s 기대값 없음" % ident)
                report[ident] = {"ok": False, "reason": "no_expected"}
                continue

            # '%' 기대값은 단일식 결과를 백분율로 환산한다('vs' 3값 결과는 이미 %).
            if "%" in expected_cell and len(computed) == 1:
                computed = [computed[0] * 100.0]

            tols = tolerances(tol_cell)
            pairs = list(zip(computed, expected))
            bad = []
            for i, (comp, exp) in enumerate(pairs):
                tol = tols[i] if i < len(tols) else tols[-1]
                if abs(comp - exp) > tol + 1e-9:
                    bad.append((comp, exp, tol))
            report[ident] = {
                "ok": not bad,
                "computed": computed,
                "expected": expected,
                "tolerance": tols,
            }
            if bad:
                self.add("R6", doc, lineno,
                         "%s 재계산 불일치: %s" % (
                             ident,
                             "; ".join("계산 %.6g ≠ 기대 %.6g (허용 ±%.6g)" % b for b in bad)))
        return report

    # -- R7: 계산을 실측처럼 -----------------------------------------------
    def r7(self, doc: Doc, rows):
        for lineno, cells in rows:
            joined = " ".join(cells)
            if not MEASURED_TAG_RE.search(joined):
                continue
            if CALC_EVIDENCE.search(" ".join(cells[2:4] + cells[5:6])):
                self.add("R7", doc, lineno,
                         "[실측] 태그인데 계산 근거가 있음: %s" % cells[0])

    # -- R8: 14.4 GiB 초과인데 수용 ---------------------------------------
    def r8(self, doc: Doc, rows):
        for lineno, cells in rows:
            joined = " ".join(cells)
            if not FIT_CLAIM.search(joined):
                continue
            total = gibs_in(cells[2]) or gibs_in(joined)
            if total and max(total) > BUDGET_GIB:
                self.add("R8", doc, lineno,
                         "값 %.2f GiB > 예산 %.1f GiB 인데 수용을 주장: %s"
                         % (max(total), BUDGET_GIB, cells[0]))

    # -- R9: 외부 수치에 '우리' 실측 단정 ----------------------------------
    def r9(self, doc: Doc, rows):
        for lineno, cells in rows:
            joined = " ".join(cells)
            if not EXTERNAL.search(joined):
                continue
            if not (OWN_CLAIM.search(joined) and MEAS_VERB.search(joined)):
                continue
            if HEDGE.search(joined):
                continue
            self.add("R9", doc, lineno,
                     "외부 수치에 우리 실측 단정(완화 표현 없음): %s" % joined[:120])

    # -- R10: 확정값 외 값 -------------------------------------------------
    def r10(self, doc: Doc):
        # (a) 정본 표 값 칸: 행별 GOLDEN
        for lineno, cells in canon_records(doc):
            ident = cells[0]
            want = set(self.golden.get(ident, []))
            for n in nums_in(cells[2]):
                if n not in want:
                    self.add("R10", doc, lineno,
                             "%s 값 칸 수치 %s 이 확정값 집합에 없음" % (ident, n))
        # (b) 자유 줄(표 밖)의 값 단위 수치만 본다. 인용 줄번호·조건 토큰수는 값이 아니다.
        #     '## 정정 이력' 절은 이전값 보존 구역이므로 제외한다(R10 제외 요구).
        for lineno, line in enumerate(doc.lines, 1):
            if doc.in_history(lineno):
                continue
            if split_cells(line) is not None:
                continue  # 표는 (a)와 행 단위 규칙에서 처리
            if not PROV_TAG_RE.search(line):
                continue
            for m in VALUE_UNIT_RE.finditer(line):
                n = norm_num(m.group(1))
                if n not in self.golden_union:
                    self.add("R10", doc, lineno,
                             "확정값 밖 수치 %s%s 을 provenance 와 함께 사용" % (n, m.group(2)))

    # -- R11: 한 파일 내 두 값 ---------------------------------------------
    def r11(self, doc: Doc):
        seen: dict[str, tuple[str, int]] = {}
        for lineno, cells in canon_records(doc):
            ident = cells[0]
            got = nums_in(cells[2])
            primary = got[0] if got else ""
            if not primary:
                continue
            if ident in seen and seen[ident][0] != primary:
                self.add("R11", doc, lineno,
                         "%s 가 %d행(%s)과 다른 값 %s 로 중복 기재"
                         % (ident, seen[ident][1], seen[ident][0], primary))
            else:
                seen.setdefault(ident, (primary, lineno))

    # -- R12: 계산 행의 모순 기록 미언급 -----------------------------------
    def r12(self, doc: Doc):
        for lineno, cells in canon_records(doc):
            if not CALC_TAG_RE.search(cells[2]):
                continue
            source = cells[5] if len(cells) >= 6 else ""
            if not CONFLICT_SOURCE.search(source):
                self.add("R12", doc, lineno,
                         "%s 는 [계산] 인데 출처에 ARITH/RES:C##/CONFLICTS 없음" % cells[0])

    # -- R5: file:line 인용 해석 -------------------------------------------
    def r5(self, docs: list[Doc]) -> list[dict]:
        results: list[dict] = []
        alias_re = re.compile(
            r"(?<![A-Za-z0-9_])(" + "|".join(sorted(map(re.escape, self.aliases), key=len, reverse=True))
            + r"):([0-9][0-9,\-:\s]*)"
        )
        path_re = re.compile(
            r"`([A-Za-z0-9_./\\-]+\.(?:md|py|yml|yaml|json|example|txt))\s*:\s*([0-9][0-9,\-\s]*)`"
        )
        lengths: dict[str, int] = {}

        def resolve(target: str) -> str | None:
            # 1) 루트 상대 경로 그대로
            if os.path.isfile(os.path.join(self.root, target)):
                return target
            # 2) 백틱 안 basename(MATRIX.md:18 등) → 저장소 안 유일 파일로 해석
            base = os.path.basename(target.replace("\\", "/"))
            cands = sorted({p for p in self.basename_index.get(base, [])})
            if len(cands) == 1:
                return cands[0]
            return None

        def check(target: str, numbers: list[int], doc: Doc, lineno: int, raw: str):
            resolved = resolve(target)
            if resolved is None:
                self.add("R5", doc, lineno, "인용 대상 파일 없음: %s (%s)" % (target, raw))
                results.append({"file": doc.relpath, "line": lineno, "cite": raw, "ok": False})
                return
            if resolved not in lengths:
                lengths[resolved] = len(read_lines(os.path.join(self.root, resolved)))
            limit = lengths[resolved]
            bad = [n for n in numbers if n < 1 or n > limit]
            ok = not bad
            if not ok:
                self.add("R5", doc, lineno,
                         "%s 인용 줄 %s 이 범위(1..%d) 밖" % (resolved, bad, limit))
            results.append({"file": doc.relpath, "line": lineno, "cite": raw, "ok": ok})

        for doc in docs:
            for lineno, line in enumerate(doc.lines, 1):
                for m in alias_re.finditer(line):
                    target = self.aliases[m.group(1)]
                    numbers = [int(x) for x in re.findall(r"\d+", m.group(2))]
                    check(target, numbers, doc, lineno, m.group(0).strip())
                for m in path_re.finditer(line):
                    target = m.group(1).replace("\\", "/")
                    numbers = [int(x) for x in re.findall(r"\d+", m.group(2))]
                    check(target, numbers, doc, lineno, m.group(0).strip("`"))
        return results

    # -- 전체 실행 ----------------------------------------------------------
    def run(self, rules: set[str] | None = None) -> dict:
        want = rules or {"R%d" % i for i in range(1, 13)}
        content_docs = [self.canon]
        for extra in self.files:
            if os.path.isfile(os.path.join(self.root, extra)):
                content_docs.append(Doc(self.root, extra))
            else:
                self.add("R5", None, 0, "검사 대상 파일 없음: %s" % extra)

        arith_report = {}
        if "R6" in want:
            arith_report = self.r6()

        for doc in content_docs:
            canon_mode = doc.relpath == CANON
            rows = list(canon_records(doc)) if canon_mode else list(
                (ln, cells) for ln, cells, _ in doc.table_rows() if ID_RE.match(cells[0]) or "tok/s" in " ".join(cells)
            )
            if "R1" in want and canon_mode:
                self.r1(doc)
            if "R2" in want:
                self.r2(doc, rows)
            if "R3" in want:
                self.r3(doc, rows)
            if "R4" in want:
                self.r4(doc, rows, canon_mode)
            if "R7" in want:
                self.r7(doc, rows)
            if "R8" in want:
                self.r8(doc, rows)
            if "R9" in want:
                self.r9(doc, rows)
            if "R10" in want and canon_mode:
                self.r10(doc)
            if "R11" in want and canon_mode:
                self.r11(doc)
            if "R12" in want and canon_mode:
                self.r12(doc)

        citations = []
        if "R5" in want:
            cit_docs = [Doc(self.root, p) for p in CITATION_FILES + self.files
                        if os.path.isfile(os.path.join(self.root, p))]
            citations = self.r5(cit_docs)

        counts: dict[str, int] = {}
        for v in self.violations:
            counts[v["rule"]] = counts.get(v["rule"], 0) + 1
        return {
            "root": self.root,
            "rules": sorted(want, key=lambda r: int(r[1:])),
            "counts": dict(sorted(counts.items(), key=lambda kv: int(kv[0][1:]))),
            "total": len(self.violations),
            "violations": self.violations,
            "arithmetic": arith_report,
            "citations": citations,
        }


# ---------------------------------------------------------------------------
# 출력
# ---------------------------------------------------------------------------
def print_metrics(checker: Checker) -> int:
    print("| ID | 지표 | 확정값(스냅샷) |")
    print("|---|---|---|")
    for lineno, cells in canon_records(checker.canon):
        print("| %s | %s | %s |" % (cells[0], cells[1], " / ".join(GOLDEN.get(cells[0], [])) or "미측정"))
    print()
    print("총 %d행 (GOLDEN 스냅샷)" % len(GOLDEN))
    return 0


def print_arithmetic(checker: Checker) -> int:
    report = checker.r6()
    bad = 0
    print("| ID | 계산값 | 기대값 | 허용오차 | 판정 |")
    print("|---|---|---|---|---|")
    for ident in sorted(report, key=lambda x: x):
        row = report[ident]
        comp = ", ".join("%.6g" % v for v in row.get("computed", []))
        exp = ", ".join("%.6g" % v for v in row.get("expected", []))
        tol = ", ".join("%g" % v for v in row.get("tolerance", []))
        ok = row.get("ok", False)
        if not ok:
            bad += 1
        print("| %s | %s | %s | %s | %s |" % (ident, comp, exp, tol, "PASS" if ok else "FAIL"))
    print()
    total = len(report)
    print("RESULT: %s (%d/%d PASS)" % ("OK" if bad == 0 else "FAIL", total - bad, total))
    return 0 if bad == 0 else 1


def print_citations(result: dict) -> int:
    cites = result["citations"]
    bad = [c for c in cites if not c["ok"]]
    print("| 파일 | 줄 | 인용 | 판정 |")
    print("|---|---|---|---|")
    for c in cites:
        print("| %s | %d | %s | %s |" % (c["file"], c["line"], c["cite"], "OK" if c["ok"] else "FAIL"))
    print()
    print("RESULT: %s (인용 %d건, 불일치 %d건)" % ("OK" if not bad else "FAIL", len(cites), len(bad)))
    return 0 if not bad else 1


def print_human(result: dict) -> None:
    print("검사 루트: %s" % result["root"])
    print("규칙: %s" % ", ".join(result["rules"]))
    print()
    if not result["violations"]:
        print("위반 0건.")
        return
    print("| 규칙 | 파일:줄 | 내용 |")
    print("|---|---|---|")
    for v in result["violations"]:
        print("| %s | %s:%d | %s |" % (v["rule"], v["file"], v["line"], v["detail"]))
    print()
    print("규칙별 집계: %s" % ", ".join("%s=%d" % kv for kv in result["counts"].items()))


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------
def parse_rules(text: str | None) -> set[str] | None:
    if not text:
        return None
    out = set()
    for part in text.split(","):
        p = part.strip().upper()
        if not p:
            continue
        if not re.fullmatch(r"R\d{1,2}", p) or not (1 <= int(p[1:]) <= 12):
            raise ValueError("알 수 없는 규칙: %s" % p)
        out.add(p)
    return out or None


def main(argv: list[str]) -> int:
    _utf8_stdout()
    ap = argparse.ArgumentParser(description="CANON 정본 위반 검사기")
    ap.add_argument("--root", default=REPO_ROOT, help="검사 루트 (기본: 저장소 루트)")
    ap.add_argument("--files", default="", help="추가 검사 대상 (쉼표 구분, 루트 상대 경로)")
    ap.add_argument("--rules", default="", help="검사할 규칙 (예: R1,R6)")
    ap.add_argument("--list-metrics", action="store_true", help="정본 지표 목록 출력")
    ap.add_argument("--citations", action="store_true", help="인용 해석 결과 출력")
    ap.add_argument("--arithmetic", action="store_true", help="ARITHMETIC 재계산만 실행")
    ap.add_argument("--json", action="store_true", help="JSON 출력")
    args = ap.parse_args(argv[1:])

    root = os.path.abspath(args.root)
    if not os.path.isfile(os.path.join(root, CANON)):
        print("[오류] 정본 파일이 없습니다: %s" % os.path.join(root, CANON))
        return 2

    try:
        rules = parse_rules(args.rules)
    except ValueError as exc:
        print("[오류] %s" % exc)
        return 2

    files = [f.strip() for f in args.files.split(",") if f.strip()]
    checker = Checker(root, files)

    try:
        if args.list_metrics:
            return print_metrics(checker)
        if args.arithmetic:
            return print_arithmetic(checker)
        result = checker.run(rules)
    except FileNotFoundError as exc:
        print("[오류] 파일을 찾을 수 없습니다: %s" % exc)
        return 2
    except Exception as exc:  # 파싱 실패는 조용히 넘기지 않는다
        print("[오류] 검사 중 예외: %s: %s" % (type(exc).__name__, exc))
        return 2

    if args.citations:
        return print_citations(result)

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print_human(result)
        print()
        print("RESULT: %s (%d violations)" % ("OK" if result["total"] == 0 else "FAIL", result["total"]))
    return 0 if result["total"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
