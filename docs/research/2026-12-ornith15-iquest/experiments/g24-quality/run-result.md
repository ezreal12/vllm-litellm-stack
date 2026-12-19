# G24 quality run result

- 날짜: 2026-12-09 (KST)
- 구성: SGLang v0.5.9 + IQuest-Coder-V1-14B-Instruct-int4, mem-fraction-static 0.85, port 18014, model `iquest14` (g21 compose 재사용)
- 실행: `run-quality.ps1` 1회 (`powershell -NoProfile -ExecutionPolicy Bypass -File`), try/finally 구조
- 품질 러너: `python g24-quality/run_quality.py --base-url http://127.0.0.1:18014/v1 --model=iquest14 --quality-json docs\research\2026-12-ornith-iquest\experiments\iquest-r3\raw\quality-coding.json --out-dir docs\research\2026-12-ornith15-iquest\experiments\g24-quality\out --ignore-eos --max-tokens=1024`

## 결과 표

| 항목 | 결과 | 근거 |
|---|---|---|
| 12 응답 파일 수 | 12 (`response-01..12.json`) | `out/` 목록, `raw/result-quality.json` `response_files=12` |
| summary.json 존재 | true (summary.md도 존재) | `out/summary.json`, `out/summary.md` |
| rubric pass 수 | 3/12 (PASS: py_regex_email, py_wordcount, rust_parse) | `out/summary.md` `passed: 3`, `raw/result-quality.json` `rubric_passed=3` |
| finally prod_recovered | true | `raw/result-quality.json` `prod_recovered=true` (`prod_healthy=true`, `prod_health_code=200`, `vllm_count=1`) |
| vLLM 수 | 1 (`local-llm-vllm`, healthy) | `raw/docker-ps-post.txt` |
| /health 코드 | 200 | `raw/result-quality.json` `prod_health_code="200"` |

## 참고

- 실험 서버 health 200 도달: 230 s (10 s x 60 poll 중). `/v1/models` 에서 `iquest14` 확인.
- 품질 러너 exit=0, 소요 249.1 s.
- 9개 FAIL 은 모두 `--ignore-eos` 에서 `finish_reason=length` 인 상태의 기계 rubric 실패다(`no_line_repeated_10x` 9건, `last_code_fence_closed` 3건). 의미론적 정확성 판정이 아니다.
- finally 순서: compose down → `docker start local-llm-vllm` → healthy(5 s x 60) → /health=200 → docker ps → nvidia-smi. 모두 성공.
- 원자료: `raw/quality-run.stdout.txt`, `raw/compose-up.log`, `raw/compose-down.log`, `raw/result-quality.json`, `raw/docker-ps-post.txt`, `raw/nvidia-smi-post.csv`
