# 게이트 5개 정의와 현재 기준선 (2026-11-agentic-ide)

이 문서는 조건 **C15**(게이트 5개 대조표)의 근거 문서다. 게이트 정의는 **완화하지 않는다.** 미달은 FAIL 로 남긴다(`docs/research/2026-11-agentic-ide/README.md:22`). 모든 판정 기준과 현재 기준선에 `file:line` 인용을 붙인다. 이 라운드에서 측정은 실행하지 않았고, "현재 기준선"은 **직전 라운드(2026-11-30)가 남긴 실측 기록**을 인용한 것이다.

## 0. 게이트 5개 요약

| # | 게이트 | 통과 기준 | 현재 기준선 | 현재 판정 | 근거 |
|---|---|---|---|---|---|
| G1 | phase2 | `phase2_check.py` 10/10, exit 0, FAIL 0 | exit 0, pass 10, fail 0, skip 0 | **PASS** | `docs/perf-baseline-2026-11-30.md:15` |
| G2 | 5동시 | 5동시 요청 100% 성공(실패 0) | 5/5 성공, 6번째 200 | **PASS** | `docs/perf-baseline-2026-11-30.md:28` |
| G3 | ITL | ITL p95 ≤ 50 ms | 27.44 ms (중앙값) | **PASS** | `docs/perf-baseline-2026-11-30.md:30` |
| G4 | 단일 TTFT | 단일 TTFT p95 ≤ 800 ms | 230.56 ms (중앙값) | **PASS** | `docs/perf-baseline-2026-11-30.md:31` |
| G5 | VRAM | 부하 후 VRAM free ≥ 1024 MiB | 282 MiB | **FAIL** | `docs/perf-baseline-2026-11-30.md:34` |

요약: 5개 중 4개 PASS, **G5 만 FAIL**. G5 는 완화하지 않고 FAIL 로 남긴다.

## 1. G1 — phase2 수용 검사

- **정의**: 로컬 스택의 10개 수용 검사(P01~P10)가 모두 통과하고 종료 코드가 0 이어야 한다. FAIL 이 1건이라도 있으면 불합격. 각 검사는 PASS/FAIL/SKIP 중 하나를 출력하고 마지막에 한 줄 JSON 으로 요약한다(`infra/scripts/phase2_check.py:4-5`).
- **측정 명령**:
  ```
  python infra/scripts/phase2_check.py
  ```
  (`infra/scripts/phase2_check.py:7-9`). 10개 검사 목록은 `phase2_check.py:15-24`.
- **판정 기준**:
  - 종료 코드 0 = FAIL 없음(일부 SKIP 허용) / 1 = FAIL 1건 이상 / 2 = docker 미가용으로 전부 SKIP (`infra/scripts/phase2_check.py:26-29`).
  - 구현상 `exit_code = 1 if failed else 0` (`infra/scripts/phase2_check.py:700`).
  - 게이트는 **10/10 통과, exit 0, FAIL 0건**(`docs/research/2026-11-agentic-ide/README.md:26`).
- **현재 기준선**: exit 0, pass 10, fail 0, skip 0 (`docs/perf-baseline-2026-11-30.md:15`). 산출물 `.opencode/state/perf/layer1/phase2_full.json`.
- **주의**: SKIP 은 통과가 아니다. SKIP 이 포함되고 FAIL 0 이면 exit 0 이지만, 게이트 문구는 "10/10 통과"이므로 SKIP 이 있는 실행은 10/10 이 아니다. 현재 기준선은 skip 0 이므로 해당 없음.

## 2. G2 — 5동시 요청 성공률

- **정의**: 5개 동시 요청이 모두 성공(HTTP 200 + 비어 있지 않은 `choices`)해야 한다. 실패 스트림 1건이라도 있으면 FAIL.
- **측정 명령**: phase2 의 P09 가 5동시 + 6번째 요청을 검사한다.
  - 검사 내용 `P09`: 5개 동시 전부 성공하고 6번째가 응답하거나 대기 (`infra/scripts/phase2_check.py:166`).
  - 동시 수 상수 `CONCURRENCY = 5` (`infra/scripts/phase2_check.py:151`).
  - 실패 판정: 5개 중 200 이 아닌 것이 있으면 FAIL (`infra/scripts/phase2_check.py:578-585`).
  - 별도 5스트림 측정 스크립트: `infra/scripts/measure_5stream.py` 경로는 `infra/README.md:26` 이 가리키나, 이 문서 작성 시점에 실행하지 않았다.
- **판정 기준**: 5동시 성공률 **100%**. 재시도로 성공한 요청은 실패로 센다(`infra/README.md:230`).
- **현재 기준선**: 5x24k 5/5 전 라운드 성공 (`docs/perf-baseline-2026-11-30.md:28`); P09 "5/5 concurrent ok, sixth status=200" (`docs/perf-baseline-2026-11-30.md:16`).
- **보조 관측**: 20동시는 5 성공/15개 429(`429_max_parallel_requests`) (`docs/perf-baseline-2026-11-30.md:19`). 이는 G2 대상이 아니라 용량 관측이다.

## 3. G3 — ITL p95

- **정의**: 토큰 간 지연(Inter-Token Latency)의 p95 가 50 ms 이하여야 한다. 5동시 묶음 전체에서 계산한다.
- **측정 명령**: 5스트림 측정 후 요청별 `(e2e − TTFT) ÷ (출력 토큰 수 − 1)` 를 모아 p95 를 계산한다(`infra/README.md:229`). 5동시 측정 스크립트는 `infra/README.md:177` 이 설명한다.
  - 참고로 TTFT p95 는 Prometheus 로도 조회 가능하다: `histogram_quantile(0.95,sum(rate(vllm:time_to_first_token_seconds_bucket[5m]))by(le))` (`infra/README.md:201`). ITL 은 이 지표가 아니라 위 계산식으로 얻는다.
- **판정 기준**: ITL p95 ≤ 50 ms (`infra/README.md:229`; `docs/research/2026-11-agentic-ide/README.md:28`). 사전 등록 임계와 동일: `"r3_itl_p95_standard_max_ms": 50` (`.opencode/state/p1/precommit.json:17`).
- **현재 기준선**: 3회 값 27.14 / 27.44 / 28.88, 중앙값 **27.44 ms**, 임계 50 (`docs/perf-baseline-2026-11-30.md:30`). 산출물 `stream5_24k_r1..r3.json`.
- **여유**: 임계 대비 22.56 ms. ITL 을 늘리는 기법(chunked prefill, 교차 배칭)은 이 여유를 먼저 확인해야 한다.

## 4. G4 — 단일 스트림 TTFT p95

- **정의**: 단일 스트림(동시성 1)에서 프롬프트 512 / 출력 256 조건의 TTFT p95 가 800 ms 이하여야 한다. 워밍업 요청은 제외한다.
- **측정 명령**: 단일 요청 TTFT 분포의 p95 (`infra/README.md:231`). TTFT 분포는 `single_512` 계열 측정 산출물에 남는다.
- **판정 기준**: TTFT p95 ≤ 800 ms (프롬프트 512 / 출력 256, 동시성 1, 워밍업 제외) (`infra/README.md:231`; `docs/research/2026-11-agentic-ide/README.md:29`). 이 임계는 목표 3(웜 1000 ms)보다 엄격하다.
- **현재 기준선**: 3회 값 170.64 / 230.56 / 272.79, 중앙값 **230.56 ms**, 임계 800 (`docs/perf-baseline-2026-11-30.md:31`). 산출물 `single_512_r1..r3.json`.
- **주의**: 재기동 첫 요청(워밍업 없음) TTFT 중앙값 2609.68 ms 는 **조건이 다르므로** G4 에 넣지 않는다(`docs/perf-baseline-2026-11-30.md:33`, 조건 불일치로 "해당 없음" 표기). 워밍업 없는 실행에 워밍업-온 게이트를 적용하지 않는다.

## 5. G5 — 부하 후 VRAM 여유

- **정의**: 부하가 끝난 뒤 GPU 여유 메모리(VRAM free)가 1024 MiB 이상이어야 한다. 추가 부하를 받을 여유를 보는 항목이다.
- **측정 명령**:
  ```
  nvidia-smi --query-gpu=memory.free --format=csv
  ```
  부하 종료 10초 후 측정(`infra/README.md:232`).
- **판정 기준**: VRAM free ≥ 1024 MiB (`infra/README.md:232`; `docs/research/2026-11-agentic-ide/README.md:30`).
- **현재 기준선**: **free 282 MiB → FAIL** (`docs/perf-baseline-2026-11-30.md:34`). 산출물 `vram_after.json`.
- **혼동 주의 — 서로 다른 두 임계**:
  - **G5(이 게이트)** = 부하 후 **free ≥ 1024 MiB** (`infra/README.md:232`).
  - **P10(phase2 검사)** = **memory.used ≤ 16000 MiB** (`infra/scripts/phase2_check.py:149` `MAX_GPU_USED_MIB = 16000`; 사전 등록 `"d3_vram_p10_max_mib": 16000` `.opencode/state/p1/precommit.json:21`).
  - 둘은 다른 지표다. 현재 used 15769 MiB 는 P10 을 **PASS**(`docs/perf-baseline-2026-11-30.md:35`)하지만, free 282 MiB 는 G5 를 **FAIL** 시킨다. 이 모순은 아래 §7 에 적는다. **두 값을 하나의 판정으로 합치지 않는다.**

## 6. 게이트가 아닌 진단 지표 (참고)

`infra/README.md:224` 는 1~5번을 합격 조건, 6~7번을 진단 지표로 둔다. 아래는 게이트가 아니므로 통과/실패 판정에 쓰지 않는다.

| 지표 | 기준 | 근거 |
|---|---|---|
| 스트림당 출력 처리량 | 10 tok/s 이상 (각 스트림) | `infra/README.md:228` (CANON C22 목표) |
| `kv_cache_usage_perc` | 0.85 이하 (부하 중 최대) | `infra/README.md:233` |
| 큐 대기 p95 | 200 ms 이하 | `infra/README.md:234` |

참고 실측: 5x24k 스트림 최저 32.82 tok/s(`docs/perf-baseline-2026-11-30.md:29`).

## 7. 판정 규칙과 알려진 모순

- **판정 규칙**: 1~5번 중 하나라도 미달이면 불합격. 미달 항목은 원인을 좁힌 뒤, 설정을 바꿨다면 캐시를 비우고 다시 측정한다(`infra/README.md:236`). 게이트 임계·측정 조건을 낮춰 재해석하지 않는다(`docs/research/2026-11-agentic-ide/README.md:22`).
- **모순 (미해결)**: VRAM free 282 MiB 는 1024 임계를 밑돌아 FAIL 인데, memory.used 15769 MiB 는 16000 임계를 통과한다. `GPU_MEM_UTIL 0.90` 이 KV 캐시 쪽으로 여유를 미리 예약하기 때문에 생기는 현상이며, 10초 유휴 한 번의 값으로는 예약분과 실제 누수를 구분할 수 없다(`docs/perf-baseline-2026-11-30.md:59`). 구분 방법은 유휴 상태의 `vllm:kv_cache_usage_perc` 와 엔진 정지 후 `nvidia-smi` free 비교다(`docs/perf-baseline-2026-11-30.md:118`).
- **결론**: 이 모순이 풀리기 전까지 G5 는 **FAIL 로 유지**한다. 해석으로 PASS 로 바꾸지 않는다.

## 8. 게이트 ↔ 근거 파일 대조

| 게이트 | 통과 기준 출처 | 측정 수단 출처 | 기준선 출처 |
|---|---|---|---|
| G1 | `README.md:26` | `infra/scripts/phase2_check.py:15-24`, `:26-29`, `:700` | `docs/perf-baseline-2026-11-30.md:15` |
| G2 | `README.md:27`, `infra/README.md:230` | `infra/scripts/phase2_check.py:151`, `:166`, `:578-585` | `docs/perf-baseline-2026-11-30.md:28`, `:16` |
| G3 | `README.md:28`, `infra/README.md:229`, `.opencode/state/p1/precommit.json:17` | `infra/README.md:177`, `:229` | `docs/perf-baseline-2026-11-30.md:30` |
| G4 | `README.md:29`, `infra/README.md:231` | `infra/README.md:231` | `docs/perf-baseline-2026-11-30.md:31` |
| G5 | `README.md:30`, `infra/README.md:232` | `infra/README.md:232` | `docs/perf-baseline-2026-11-30.md:34` |

## 정정 이력

| 날짜 | 내용 | 근거 |
|---|---|---|
| 2026-11-30 | 최초 작성 — 게이트 G1~G5 정의·측정 명령·판정 기준·기준선. G5 만 FAIL 유지. 측정 미수행 | task w3 (run_inst_af82cb368efc40538611_36) |
