# H — Stage 2 커버리지 매트릭스 (ID4–ID10 × 필수 지표)

- run: `run_inst_af82cb368efc40538611_64`
- task: w7 · wave 9 · profile write
- 작성일: 2026-12-03
- 목적: 각 ID가 **요구한 지표를 실제로 측정했는지** 한 표로 드러낸다. 값이 없으면 숫자를 만들지 않고 `미측정`, 지표 자체가 해당 실험에 없으면 `N/A(사유)`로 쓴다.
- 판정 권한: PASS/FAIL/BLOCKED는 Verifier-Team-Member가 원자료를 직접 읽고 판정한다. 이 표는 커버리지 사실 기록이다.

## 1. 매트릭스

| ID | 성공/에러 | TTFT | ITL p95 | tok/s | KV 사용/풀 | free MiB | tool_calls | 품질/정확도 | 라이선스 | D01 TTFT ≤25s | 원복 확인 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **4** APC | 사이즈별 **15/15** | cold→warm p95: 8k 2,927.70→185.44; 12k 4,559.17→253.49; **16k 6,415.74→241.42 ms** | 22.20–26.82 ms | 미측정(문서 미기재) | 16k peak **0.1042**; hits Δ 163,040 | 미측정(APC 축 아님) | N/A(도구 호출 실험 아님) | N/A(품질 축 아님) | N/A | N/A(공유 prefix 마이크로벤치, 5×15k 제품 혼합 아님) | PASS — vllm healthy + phase2 **10/10** |
| **5** compaction | 3설정 × 3회 완료; needle 3 × 400(BLOCKED) | p95(all) OFF→ON8: fixture 825.75→614.68; toolcall 280.6→194.72; multiturn 231.58→126.23 ms | 미측정(소형 프롬프트, 판별 지표 아님) | 미측정 | N/A(컴팩션 축 아님) | N/A(컴팩션 축 아님) | **18/18** (+canary 3/3, 단위 PASS) | **10/10 ×3** | N/A | N/A(소형 프롬프트, D01 부하 아님) | PASS — vllm healthy + phase2 **10/10** |
| **6** util 0.70 | **15/15** (0.70·0.90 각) | p95 worst **28,698.31 vs 28,666.25 ms** (+0.11%) | **782.25 vs 767.31 ms** | 합계 23.96–27.27 vs 25.60–26.47 | peak **73.59% vs 47.03%**; 풀 105,232 vs 164,880 tok | **3,480 vs 176** | N/A(용량 실험) | N/A(품질 축 아님) | N/A | **FAIL** — 28,698 > 25,000 ms | PASS — 0.90 원복 + phase2 **10/10** |
| **7** 3B/4B | 후보별 **5/5** (15k) | cold p95: Coder **2,990.76**; Qwen3 **4,436.12**; Phi **3,541.76**; 7B **5,796.01 ms** | Coder 22.21; Qwen3 30.20; Phi 36.74 ms | Coder 30.57–30.99; Qwen3 21.39–33.56; Phi 20.12–27.60 | 5×15k 산술: Coder 8.42/14.34; Qwen3 18.07/14.34; Phi 16.512/14.336 GiB | 338 / 376 / 368 | **0 / 1 / 1** | N/A(품질 벤치 아님; tool_calls 프로브만) | 비상업 / Apache-2.0 / MIT | N/A(1스트림, 5동시 아님) | PASS — 메인 7B 원복 + phase2 **10/10** |
| **8** fp8 KV | **3/3** HTTP 200·유효 | N/A(스모크; TTFT 분해 미측정) | N/A | N/A | fp8 **8.81 GiB / 329,760 tok** | N/A(스모크) | N/A | 미측정(정확도 미측정) | N/A | N/A(스모크) | PASS — 본 스택 원복 + phase2 **10/10** |
| **9** KV 오프로드 | N/A(플래그 부재로 기동 안 함) | 미측정(경로 없음) | 미측정 | 미측정 | N/A | N/A | N/A | N/A | N/A | N/A | N/A — 서버 변경 없음 |
| **10** TP=2 | N/A(GPU 1장으로 기동 불가) | 미측정 | 미측정 | 미측정 | N/A | N/A | N/A | N/A | N/A | N/A(TP=2 미기동) | N/A — 서버 변경 없음 |

### 1b. 추가 지표 — queue p95 · prefix queries/hits · NVLink (빈 셀 금지)

| ID | queue p95 | prefix queries / hits | NVLink |
|---|---|---|---|
| **4** | **10.0 s** (16k; 8k 2.5, 12k 5.0) | **163,426 / 163,040** (16k warm; 8k 82,071/81,760, 12k 122,750/122,400) | N/A(1 GPU) |
| **5** | 미측정(`matrix_*.json`에 queue 필드 없음; 소형 프롬프트) | 미측정(`matrix_*.json`에 prefix 필드 없음; APC 축 아님) | N/A(1 GPU) |
| **6** | **30.0 s** (버킷 상한, 3회 동일) | N/A(APC off — hits/queries delta 0) | N/A(1 GPU) |
| **7** | N/A(단일 스트림, 큐 경합 없음; 관측 0.3 s) | Coder **0 / 0**(APC off); Qwen3 **61,254 / 61,120**; Phi **61,253 / 61,120** | N/A(1 GPU) |
| **8** | 미측정(스모크 3요청, 큐 축 아님) | N/A(스모크, 적중 미측정) | N/A(1 GPU) |
| **9** | N/A(네이티브 경로 부재로 미기동) | N/A(실험 미기동) | N/A(1 GPU) |
| **10** | N/A(TP=2 미기동) | N/A(TP=2 미기동) | N/A(1 GPU) |

※ `N/A(1 GPU)` 근거: `data/stage2/preflight/preflight-raw.json`의 `gpu.count=1`(RTX 5060 Ti 1장). NVLink는 2 GPU 이상에서만 성립한다.
※ ID4·ID6·ID7 값 출처: `apc/apc_16384.json`(`request_queue_time_p95_s_max`, `warm_prefix_cache_*_delta`), `util070/util070_15k_apcoff.json`(`request_queue_time_p95_s=30.0`, prefix delta 0), `models/{coder3b,qwen3-4b,phi4mini}/*_15k.json`.

## 2. ID별 필수 지표 충족 판정

> queue p95 · prefix queries/hits · NVLink 세 지표는 §1b에서 ID4–ID10 전부 채웠다(빈 셀 없음). 이 표의 `미측정`/`N/A`는 사유를 함께 적었고, 숫자를 만들지 않았다.

| ID | 계획이 요구한 지표 | 측정됨 | 빠진 것(사유) |
|---|---|---|---|
| 4 | `prefix_cache_hits/queries`, TTFT, KV 사용량 (8k/12k/16k) | hits/queries, TTFT p50/p95, ITL p95, KV peak | tok/s·free는 APC 판정 축이 아님(미측정). D01 5×15k는 별도 ID6 |
| 5 | 입력 토큰, TTFT, `tool_calls` 보존, 품질 (16 vs 8) | prompt_tokens, TTFT p95, tool_calls, 품질, canary | needle 3은 33,192 tok > 32,768 → 400 BLOCKED. tok/s·KV 미측정 |
| 6 | 5스트림 성공, TTFT, free, KV usage (util 0.70) | 성공, TTFT p95, ITL, tok/s, KV peak/풀, free, queue | 출력 p95 1,024 조건 미측정(max_tokens 256). APC-on disjoint 15k 미측정 |
| 7 | prefill TTFT, tool_calls 형식, 라이선스 | 15k cold/warm TTFT, ITL, tok/s, tool_calls, 라이선스, boot, 5×15k 적재 | seqs=5 동시 TTFT·KV peak 미측정(seqs=1 직렬). tool_calls 반복 성공률 미측정 |
| 8 | 기동 성공, sm_120 경로, 스모크 200/유효 | 부팅, fp8 KV, Triton V1, health 200, 3/3 유효 | 정확도·TTFT/ITL 이득 미측정(스모크) |
| 9 | 네이티브 경로 존재 + TTFT가 SLO 안 | 플래그 부재 확인 | 경로 부재로 TTFT 미측정 |
| 10 | TP=2 healthy + 5×32k 적재 + TTFT/큐 SLO | GPU 1장 확인 | GPU 부재로 기동·적재·TTFT 미측정 |

## 3. N/A 사유 범례

- **N/A(도구 호출 실험 아님)**: ID4는 prefix 캐시·TTFT 실험이라 tool_calls를 요구하지 않는다.
- **N/A(품질 축 아님)**: ID4·ID6은 성능·용량 실험이라 품질 벤치가 없다.
- **N/A(컴팩션 축 아님)**: ID5는 소형 프롬프트 입력 토큰·품질 축이라 KV/free를 재지 않는다.
- **N/A(용량 실험)**: ID6은 5×15k 적재·TTFT 축이라 tool_calls를 요구하지 않는다.
- **N/A(1스트림)**: ID7은 단일 스트림 prefill 비교라 D01 5동시 TTFT 조건이 아니다.
- **N/A(스모크)**: ID8은 fp8 KV 경로 기동·유효 출력만 확인했다.
- **N/A(플래그 부재/GPU 부재)**: ID9·ID10은 실험 자체가 성립하지 않아 지표가 없다.
- **미측정**: 지표가 요구됐지만 이번에 재지 않았다. 숫자를 만들지 않는다.

## 4. 원자료 경로

- ID4: `docs/research/2026-12-bottleneck/data/stage2/apc/apc_{8192,12288,16384}.json`
- ID5: `docs/research/2026-12-bottleneck/data/stage2/compaction/matrix_{off,on16,on8}.json`, `summary.json`, `unit_toolcall_preserve*.json`, `canary_*.json`
- ID6: `docs/research/2026-12-bottleneck/data/stage2/util070/{util070_15k_apcoff,util070_apcoff_free10s,util090_baseline_15k_apcoff,util090_apcoff_free10s}.json`, `experiment_summary.json`
- ID7: `docs/research/2026-12-bottleneck/data/stage2/models/{coder3b,qwen3-4b,phi4mini}/{*_15k.json,boot_facts.json,tool_calls_probe.json,experiment_summary.json,free_after_5x15k.json}`
- ID8–ID10: `docs/research/2026-12-bottleneck/data/stage2/conditional/`
- NVLink/GPU 수: `docs/research/2026-12-bottleneck/data/stage2/preflight/preflight-raw.json` (`gpu.count=1`, RTX 5060 Ti 1장), `data/stage2/conditional/id10_nvidia_smi_L.txt`.
