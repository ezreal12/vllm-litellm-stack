#!/usr/bin/env python3
"""check_sources.py — EVIDENCE.md 의 URL 에 실제 HTTP 요청을 보내 상태 코드를 표로 출력한다.

사용:
    python infra/scripts/check_sources.py
    python infra/scripts/check_sources.py docs/research/2026-11-speed/EVIDENCE.md
    python infra/scripts/check_sources.py --timeout 20 --workers 4 <path>

동작:
  1. EVIDENCE.md 의 표에서 (E번호, URL) 쌍을 뽑는다.
  2. 각 URL 에 HEAD 를 보낸다. 실패(예외 또는 400 이상)면 GET 으로 재시도한다.
  3. 상태 코드를 표로 출력하고, 마지막에 총 건수 / 200 건수 / 실패 건수 / 실패 URL 목록을 요약한다.

제약:
  - 표준 라이브러리만 사용한다(외부 패키지 없음).
  - .env 를 읽지 않는다. 환경변수에서 인증 정보를 가져오지 않는다.
  - 응답 본문을 저장하지 않는다(GET 재시도 시 Range 헤더로 첫 바이트만 요청).

종료 코드: 실패가 0건이면 0, 1건 이상이면 1.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import re
import ssl
import sys
import urllib.error
import urllib.request

DEFAULT_EVIDENCE = "docs/research/2026-11-speed/EVIDENCE.md"
DEFAULT_TIMEOUT = 15  # 초
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) check_sources/1.0"

URL_RE = re.compile(r"https?://[^\s|)\]<>\"']+")


def _utf8_stdout() -> None:
    """콘솔 코드페이지가 cp949 여도 한글이 깨지지 않게 한다."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
        except Exception:
            pass


def parse_evidence(path: str):
    """(id, url) 목록을 반환한다. 표의 첫 칸을 id 로, 행 안의 첫 URL 을 주소로 쓴다."""
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        lines = fh.read().splitlines()

    rows = []
    seen = set()
    for raw in lines:
        line = raw.strip()
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) < 2:
            continue
        ident = cells[0]
        if not re.fullmatch(r"E\d{3}|S-[A-Z]", ident):
            continue  # 헤더 행·구분 행·다른 표는 건너뛴다
        match = URL_RE.search(line)
        if not match:
            continue
        url = match.group(0).rstrip(".,;")
        key = (ident, url)
        if key in seen:
            continue
        seen.add(key)
        rows.append((ident, url))
    return rows


def _request(url: str, method: str, timeout: int, insecure: bool):
    """단일 요청. (status, error) 를 돌려준다."""
    headers = {"User-Agent": UA, "Accept": "*/*"}
    if method == "HEAD":
        headers["Accept-Encoding"] = "identity"
    else:
        headers["Range"] = "bytes=0-0"

    req = urllib.request.Request(url, headers=headers, method=method)
    context = None
    if insecure and url.lower().startswith("https"):
        context = ssl.create_default_context()
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE

    try:
        with urllib.request.urlopen(req, timeout=timeout, context=context) as resp:
            return int(getattr(resp, "status", resp.getcode())), None
    except urllib.error.HTTPError as exc:
        return int(exc.code), f"HTTP {exc.code}"
    except urllib.error.URLError as exc:
        return None, f"URLError: {exc.reason}"
    except Exception as exc:  # timeout, ssl, connection reset 등
        return None, f"{type(exc).__name__}: {exc}"


def check_one(ident: str, url: str, timeout: int, insecure: bool):
    """HEAD → (실패 시) GET 순으로 시도한다."""
    status, err = _request(url, "HEAD", timeout, insecure)
    if status is not None and 200 <= status < 400:
        return ident, url, status, "HEAD", None
    status2, err2 = _request(url, "GET", timeout, insecure)
    if status2 is not None:
        return ident, url, status2, "GET", err2 if status2 >= 400 else None
    return ident, url, None, "GET", err2 or err


def main() -> int:
    _utf8_stdout()

    ap = argparse.ArgumentParser(description="EVIDENCE.md 의 URL 상태 코드를 확인한다.")
    ap.add_argument("evidence", nargs="?", default=DEFAULT_EVIDENCE, help=f"EVIDENCE.md 경로 (기본: {DEFAULT_EVIDENCE})")
    ap.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT, help=f"요청 타임아웃 초 (기본: {DEFAULT_TIMEOUT})")
    ap.add_argument("--workers", type=int, default=8, help="동시 요청 수 (기본: 8)")
    ap.add_argument("--insecure", action="store_true", help="TLS 인증서 검증을 끈다(로컬 프록시 등)")
    args = ap.parse_args()

    try:
        rows = parse_evidence(args.evidence)
    except FileNotFoundError:
        print(f"[오류] 파일을 찾을 수 없습니다: {args.evidence}")
        return 1

    if not rows:
        print(f"[오류] 표에서 URL 을 찾지 못했습니다: {args.evidence}")
        return 1

    print(f"대상: {args.evidence}")
    print(f"URL {len(rows)}건 · 타임아웃 {args.timeout}s · 동시 {args.workers}")
    print()

    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        futures = [pool.submit(check_one, i, u, args.timeout, args.insecure) for i, u in rows]
        for fut in futures:
            results.append(fut.result())

    width = max(len(r[1]) for r in results)
    width = min(width, 100)

    print("| ID    | 상태 | 방법 | 결과 | URL")
    print("|-------|------|------|------|----")
    failures = []
    for ident, url, status, method, err in results:
        shown = url if len(url) <= width else url[: width - 3] + "..."
        if status is None:
            verdict = "실패"
            failures.append((ident, url, err or "no status"))
        elif 200 <= status < 400:
            verdict = "OK"
        else:
            verdict = "실패"
            failures.append((ident, url, err or f"HTTP {status}"))
        label = str(status) if status is not None else "-"
        print(f"| {ident:<5} | {label:>4} | {method:<4} | {verdict:<4} | {shown}")

    total = len(results)
    ok200 = sum(1 for r in results if r[2] == 200)
    ok_any = sum(1 for r in results if r[2] is not None and 200 <= r[2] < 400)
    fail = len(failures)

    print()
    print("=== 요약 ===")
    print(f"총 건수      : {total}")
    print(f"200 건수     : {ok200}")
    print(f"2xx/3xx 건수 : {ok_any}")
    print(f"실패 건수    : {fail}")
    if failures:
        print("실패 URL 목록:")
        for ident, url, err in failures:
            print(f"  - {ident}: {url}  ({err})")
    else:
        print("실패 URL 목록: 없음")

    return 0 if fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
