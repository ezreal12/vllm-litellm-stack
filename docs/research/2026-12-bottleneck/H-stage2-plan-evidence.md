# H — Stage 2 계획 증거 (ID4–ID10)

- run: `run_inst_af82cb368efc40538611_64` (task w0 · wave 1 · profile write)
- 작성일: 2026-12-03
- 성격: **읽기 전용 계획 증거**. 서버 설정 변경·재기동·docker·HTTP·`opencode.db`·`infra/.env` 접근·실험 실행 **0건**.
- 범위: ID4–ID10의 원문 정의, `path:line` 근거, 기존 기준선, 수치 임계, 라이선스/KV 제약, ID8–ID10 차단 요인.
- 이 문서는 판정서가 아니다. **PASS/FAIL/BLOCKED는 Verifier-Team-Member가 원자료를 직접 읽고 판정한다.** 작업자 자기보고는 증거가 아니다.
- 기계가 읽는 원자료: `docs/research/2026-12-bottleneck/data/stage2/plan/stage2-plan-evidence.json`

## 0. 증거 규칙

1. 모든 수치는 `path:line`을 붙였다. 측정하지 않은 값은 **미측정**으로 쓴다.
2. 기존 수치의 원자료는 대부분 Markdown·verdict 파일이며 JSON이 아니다. JSON이 있는 유일한 분포 수치는 `data/opencode_distribution.json`을 별도로 적었다.
3. `7%`(APC)는 문서에 명시된 임계다. `10%`(compaction)는 이 계획이 정한 합격선이며 **C-compaction.md에 `10%`라는 문자가 있는 것은 아니다**. §5에서 구분한다.
4. 이 문서는 운영 기본값(model, util, KV dtype, slots, batch)을 바꾸지 않는다.

## 1. ID4–ID10 원문 정의

원문: `docs/JOURNAL.md:192-201` (§5.2 실행 승인 후 = ID4–ID7, §5.3 조건부 = ID8–ID10).

| ID | 원문 정의 (그대로) | 출처 |
|---|---|---|
| 4 | APC 적중률·TTFT 측정: 공유 prefix 8k/12k/16k에서 `prefix_cache_hits/queries`, TTFT, KV 사용량. | `docs/JOURNAL.md:192` |
| 5 | compaction on/off: 16 vs 8, 입력 토큰·TTFT·`tool_calls` 보존·품질. | `docs/JOURNAL.md:193` |
| 6 | 5×15k·util 0.70 확인: free 3,697 MiB, TTFT가 여전히 21초대인지. | `docs/JOURNAL.md:194` |
| 7 | 3B/4B 모델 평가: Coder-3B(비상업), Qwen3-4B, Phi-4-mini의 prefill TTFT와 tool_calls 형식. | `docs/JOURNAL.md:195` |
| 8 | FP8/NVFP4 커널 스모크: vLLM 0.11.0이 sm_120 경로를 실제로 타는지. | `docs/JOURNAL.md:199` |
| 9 | KV 오프로드: 네이티브 경로가 생기면. | `docs/JOURNAL.md:200` |
| 10 | TP=2/GPU: 요구가 5×32k로 확정될 때만. | `docs/JOURNAL.md:201` |

참고: Stage 1 완료 문서도 같은 매핑을 기록한다 — `docs/research/2026-12-bottleneck/H-stage1-completion.md:101`.

## 2. 수치 임계 요약

| ID | 지표 | 합격선(계획) | 기존 기준선 | 임계 출처 | 상태 |
|---|---|---|---|---|---|
| 4 | `prefix_cache_hits` 증가 + TTFT p95 | 동일 고정 prefix 반복 시 hits 증가 **그리고** 5×15k TTFT p95 **≤ 20,000 ms**(≈7% 감소) | 5동시 15k급 **21,300–21,400 ms** | `A-requirements.md:65,81`, `G-decisions.md:48` | 미측정 |
| 5 | prompt_tokens p50 절감 + `tool_calls` 보존 + 품질 | 입력 토큰 **≥10% 절감**, tool_calls 보존, 품질 비악화 | on **8,962** vs off **10,106** = **−11.3%**; complete p50 Δ+0.522%(노이즈); TTFT p50 Δ−3.628% | `C-compaction.md:51-53` (10%는 이 계획의 합격선, §5) | 토큰만 측정, 품질·tool_calls 미측정 |
| 6 | 5×15k·util 0.70 | 5스트림 모두 200, TTFT p95 ≤ 25,000 ms(D01), free ≥ 1,024 MiB, kv usage ≤ 0.85 | util 0.70 KV **105,232** tokens, free **3,697 MiB** (C01, 3동시 24k); 5×15k 필요 **76,800** tokens(프롬프트만, 산술) | `A-baseline.md:25-26`, `A-requirements.md:37,41-47`, `infra/README.md:230,232-234` | 미측정 |
| 7 | 3B/4B prefill TTFT + tool_calls | baseline 대비 prefill TTFT 개선 + tool_calls JSON 유효 + 라이선스 적합 | §6 표 | `D-models.md:25-31,41-47,69` | 미측정 |
| 8 | sm_120 FP8/NVFP4 경로 | 기동 성공 + 로그상 sm_120 경로 + 스모크 HTTP 200/유효 출력 | 경로 **미확인**; FP8 KV 30k 하드검색 **82% vs BF16 88%** | `JOURNAL.md:100,199,205`, `D-kv-compression.md:40,71` | 차단 요인 존재(Verifier 판정 대기) |
| 9 | KV 오프로드 | 네이티브 경로 존재 + TTFT 비용이 SLO 안 | 0.11.0은 커넥터 경로만; PCIe 5.0 64GB/s ≈ HBM 2%; 50GB 회수 800ms vs 15ms | `D-kv-compression.md:31,54,64,70,92` | 차단 요인 존재(Verifier 판정 대기) |
| 10 | TP=2/GPU | TP=2 healthy + 5×32k 적재 + TTFT/큐 SLO | 단일 16GB, 5×32k KV **8.75 GiB**(M7); 5×32k TTFT **49.39–49.40 s**, 큐 **57.5/105/105 s** | `A-baseline.md:29`, `D-models.md:42,49`, `infra/README.md:326-329` | 차단 요인 존재(Verifier 판정 대기) |

### 2-1. 7% 산술 (ID4)

- 21,300 → 20,000 ms = 1,300 ms = **6.10%**
- 21,400 → 20,000 ms = 1,400 ms = **6.54%**
- 7% of 21,300 = 1,491 ms → 19,809 ms; 7% of 21,400 = 1,498 ms → 19,902 ms.
- 즉 7%는 필요 하한 6.1–6.5%에 여유를 둔 계획 임계다. 출처 문장: “20s 를 채택하려면 prefill/큐를 약 7% 이상 줄여야 한다” (`A-requirements.md:65`).

## 3. 기존 기준선 (A-baseline 재정리)

작성 원칙: 새 측정 없음. 조건이 다른 값을 한 행에 합치지 않는다.

| # | 워크로드 | 모델·설정 | 동시 | TTFT | 큐 p95 | ITL p95 | KV | 부하 후 free | 출처 |
|---|---|---|---:|---|---|---|---|---|---|
| B1 | 단일 웜 512/256 | C01, util0.70, seqs3, 16-bit | 1 | 144.152 / 156.278 / 154.779 ms (중앙 154.779) | — | — | 105,232 tokens | 3,697 MiB | `A-baseline.md:25` |
| B2 | 3동시 24k nominal | C01, util0.70, seqs3, 16-bit | 3 | 약 5.8 s | — | 21.341 / 21.231 / 21.219 ms (중앙 21.231) | 105,232 tokens | 3,697 MiB | `A-baseline.md:26` |
| B3 | 5동시 24k nominal → 실토큰 14,924 | Instruct, util0.90, seqs5, batch2048 | 5 | **21.3–21.4 s** | 5 s | 26.758 ms | kv peak 0.0911(비율) | 미측정 | `A-baseline.md:27`; `JOURNAL.md:1700-1705` |
| B4 | 5동시 24k nominal (Q4) | Instruct, util0.90 | 5 | 29,928.65 ms (p50) | — | 27.14 ms | 165,456 tokens (boot) | **306 MiB** | `A-baseline.md:28` |
| B5 | 5동시 32k 실토큰 32,103 | Instruct, util0.90 | 5 | **49.39 / 49.40 / 49.40 s** (p50) | **57.5 / 105 / 105 s** | 1,187.8 / 1,186.0 / 1,189.4 ms | kv usage 0.8666 / 0.9038 / 0.9721 | — | `A-baseline.md:29` |
| B6 | 5동시 24k, fp8 KV | C01, util0.55, fp8 | 5 | 7,489.61 / 423.73 / 450.28 ms | — | 21.78 / 21.32 / 21.67 ms | 120,976 tokens | 6,017 MiB | `A-baseline.md:30` |
| B7 | 5동시 24k, ngram off | C01, util0.55, 16-bit | 5 | 5,613 / 5,460 / 5,524 ms | — | 26.27 / 26.27 / 26.35 ms | — | 6,021 MiB | `A-baseline.md:31` |
| B8 | util 사다리 3동시 24k | C01, util0.60/0.65/0.70, seqs3 | 3 | — | — | — | 75,392 / 90,304 / 105,232 tokens | 5,321 / 4,481 / 3,697 MiB | `A-baseline.md:32` |

분포 기준선(별도 JSON):

| 항목 | 값 | 원자료 |
|---|---:|---|
| opencode 전체 DB 프롬프트 p50 | 1,066.0 tokens | `data/opencode_distribution.json:36` (`H-opencode-distribution.md:36`) |
| opencode 전체 DB 프롬프트 p95 | **16,204.5 tokens** | `data/opencode_distribution.json:37` |
| total_requests / total_sessions | 22,511 / 772 | `data/opencode_distribution.json:34-35` |
| D01 목표 p95 | 15,360 tokens | `JOURNAL.md:185`, `H-opencode-distribution.md:10` |

주의: B1·B2는 C01(Coder), B3~B5는 Instruct다. 같은 열에 있어도 같은 모델의 연속 측정이 아니다 (`A-baseline.md:49`). B3의 “24k”는 명목값이고 실토큰은 14,924다 (`A-baseline.md:50`).

## 4. ID별 상세

### ID4 — APC 적중률·TTFT

- 정의 출처: `JOURNAL.md:192`.
- 측정 대상: 공유 prefix 8k/12k/16k, `vllm:prefix_cache_hits`/`vllm:prefix_cache_queries`, TTFT, KV 사용량 (`B-apc.md:69-74,90`).
- 기존 기준선: 콜드 1라운드 TTFT p95 **5,830.36 ms**, 웜 2–3라운드 약 **487 ms**, 약 12배 차이 (`B-apc.md:82`, 원문 `docs/perf-baseline-2026-11-30.md:65`). 이는 APC가 prefill TTFT를 크게 줄일 수 있음을 보여주는 기존 측정이지, ID4의 5×15k 측정은 아니다.
- 합격선: `prefix_cache_hits` 절대 증가 **그리고** 5×15k TTFT p95 ≤ 20,000 ms. 7% 임계는 §2-1.
- 판정 함정: `queries`는 전체 프롬프트 토큰, `hits`는 full block·`num_tokens-1` 상한을 받아 적중률이 구조적으로 100%에 닿지 않는다 (`B-apc.md:74`). 적중률만으로 판정하지 않는다. `hits`는 증가하는데 TTFT가 안 줄면 APC를 TTFT 레버로 쓰면 안 된다 (`B-apc.md:107`).
- 원복: APC는 V1 기본 on이라 설정 변경이 없다. 실험에서 `--no-enable-prefix-caching`을 켰다면 그 플래그만 제거하고 재기동한다.
- 차단/미측정: APC 효능은 Stage 2 ID4 전까지 미확인 (`H-stage1-completion.md:132`). 실행 승인·부하·메트릭 수집이 필요하다.

### ID5 — compaction on/off

- 정의 출처: `JOURNAL.md:193`.
- 코드 기본값: 최근 non-system **16**메시지, 요약 **240자** (`C-compaction.md:24-27`). 정책 문서는 N=8이라 불일치 (`C-compaction.md:60-62`).
- 기존 측정: prompt_tokens p50 **8,962(on) vs 10,106(off) = −11.3%** (`C-compaction.md:51`). complete p50 Δ**+0.522%**(노이즈), TTFT p50 Δ**−3.628%** (`C-compaction.md:52-53`). 효과는 입력 토큰 절감이지 지연 개선이 아니다 (`C-compaction.md:55`).
- 합격선(계획): 입력 토큰 **≥10% 절감** + `tool_calls` 보존 + 품질 비악화. 10%의 출처 구분은 §5.
- 미측정: 에이전트 과제 정답률·툴 호출 정확도·편집 정확도는 on/off 비교가 없다 (`C-compaction.md:68`). `_flatten`이 content만 봐서 오래된 tool call이 요약에서 빠질 수 있다 (`C-compaction.md:70`).
- 원복/운영 위험: 훅은 컨테이너 쓰기 레이어에 `docker cp`로 들어가 있어 `--force-recreate` 후 사라질 수 있다 (`C-compaction.md:45`). 실험 후 `HISTORY_MAX_MESSAGES`를 16으로 되돌리고 훅 존재를 로그 1줄로 확인한다.
- 차단: 품질·tool_calls 미측정. 8로 낮추려면 과제 세트 비교가 선행되어야 한다 (`C-compaction.md:81`).

### ID6 — 5×15k·util 0.70

- 정의 출처: `JOURNAL.md:194`.
- 기준선: util 0.70 KV **105,232** tokens, 5동시 부하 후 free **3,697 MiB** (C01, 3동시 24k) (`A-baseline.md:25-26`). util 0.90 KV **165,456** tokens (`A-requirements.md:19,37`; `JOURNAL.md:91`).
- 산술: 5×15k 프롬프트 KV = 5 × 15,360 = **76,800** tokens. util 0.70 105,232 − 76,800 = **+28,432** tokens 여유(프롬프트만). 디코드 KV를 더하면 여유가 줄어든다 (`A-requirements.md:48`).
- 합격선: 5스트림 모두 200, TTFT p95 ≤ **25,000 ms**(D01), free ≥ **1,024 MiB**, kv usage ≤ **0.85** (`infra/README.md:230,232-234`; D01 `JOURNAL.md:185`).
- 미측정: 5×15k 정확 토큰 TTFT, util 0.70에서 5동시 15k. 가장 가까운 기존 측정은 5동시 실토큰 14,924·util 0.90의 21.3–21.4s다 (`A-baseline.md:27,64`).
- 원복: util 0.70으로 바꿨다면 원래 **0.90**으로 되돌리고 재기동한다. `docker compose ps`로 healthy 확인 후 `python infra/scripts/phase2_check.py` exit 0을 확인한다.
- 차단: 실행 승인 + util 변경/원복 절차.

### ID7 — 3B/4B 모델 평가

- 정의 출처: `JOURNAL.md:195`.
- 후보와 제약은 §6. 핵심: **파라미터가 작다고 KV가 작지 않다.** M2 Qwen3-4B(4.0B)는 144 KiB/token으로 M7 Qwen2.5-7B(7.61B, 56 KiB/token)의 **2.57배**다 (`D-models.md:85-88`).
- 합격선: baseline 대비 prefill TTFT 개선 + tool_calls JSON 유효 + 라이선스 적합. 수치 TTFT 기준은 후보별 측정 전이라 **미측정**이다.
- 라이선스: M1 Coder-3B는 **비상업** (`D-models.md:69`), M2 Apache-2.0, M3 MIT, M4 Gemma Terms. 상업 사용이 전제면 M1은 탈락한다.
- 차단: 모델 교체는 이번 작업에서 결정하지 않는다(D06 보류). M2/M3/M4는 bf16 KV만으로 5×32k 14.4GB 예산을 넘고, fp8 KV는 기각됐다. M4 SWA 실효 KV, M5 Llama config(401)는 미확인 (`D-models.md:75-79`).

### ID8 — FP8/NVFP4 커널 스모크

- 정의 출처: `JOURNAL.md:199`.
- 기준선: sm_120 전용 커널은 존재하나 vLLM 0.11.0 실제 경로는 **미확인** (`JOURNAL.md:100`). FP8 KV 30k 하드검색 **82% vs BF16 88%** (`D-kv-compression.md:40`). fp8 KV는 품질 **24/30→8/30**으로 이미 기각(D03) (`JOURNAL.md:205`).
- 합격선: 기동 성공 + 기동 로그의 sm_120 경로 + 스모크 HTTP 200·유효 출력. 성능 수치는 미측정이므로 숫자 임계를 만들지 않는다.
- 원복: 실험 플래그(KV dtype 등)를 원래 값으로 되돌리고 재기동, `docker compose ps`, `phase2_check.py` 확인.
- 차단: D03 기각, U04 미확인, 서버 변경·재기동 필요, 이 Task 실행 금지. 상세 §7. (정식 BLOCKED 판정은 Verifier-Team-Member가 한다.)

### ID9 — KV 오프로드

- 정의 출처: `JOURNAL.md:200`.
- 기준선: vLLM 0.11.0은 `OffloadingConnector`/LMCache 커넥터 경로만 있고 “설정만 켜는” 네이티브 KV 오프로드는 없다 (`D-kv-compression.md:31,64`). PCIe 5.0 64 GB/s는 HBM의 약 2%, 50GB KV 회수는 HBM 15ms vs CPU DRAM 800ms (`D-kv-compression.md:54,92`).
- 합격선: 네이티브 경로 존재 + TTFT 비용이 SLO 안. 이 카드·이 PCIe 링크에서 TTFT는 **미측정**이다.
- 차단: 네이티브 경로 부재, PCIe 병목, 실행 승인 없음. 상세 §7. (정식 BLOCKED 판정은 Verifier-Team-Member가 한다.)

### ID10 — TP=2/GPU

- 정의 출처: `JOURNAL.md:201`.
- 기준선: 단일 16GB GPU, 5×32k KV **8.75 GiB**(M7, 56 KiB/token × 163,840) (`D-models.md:42,49`). 5×32k TTFT **49.39–49.40 s**, 큐 p95 **57.5/105/105 s** (`A-baseline.md:29`).
- 합격선: TP=2 healthy + 5×32k KV 적재 + TTFT/큐 SLO. 측정 전이므로 숫자 판정은 **미측정**이다.
- 차단: 5×32k 기본 약속 제외(D02, `JOURNAL.md:207`), GPU 2장 구매 미결정, WSL2/vLLM TP 경로 미검증 (`infra/README.md:326-329`). 상세 §7. (정식 BLOCKED 판정은 Verifier-Team-Member가 한다.)

## 5. 7%와 10%의 출처 구분

| 임계 | 값 | 출처 | 성격 |
|---|---:|---|---|
| APC TTFT 개선 | **≥7%** | `A-requirements.md:65,81` (“약 7% 이상”), `G-decisions.md:48` (U02 “7% 개선 경로”) | 문서에 명시된 계획 임계 |
| compaction 입력 토큰 절감 | **≥10%** | 이 계획 문서. 근거 측정은 `C-compaction.md:51`의 **−11.3%** | **이 계획이 정한 합격선**; C-compaction.md에 `10%` 문자가 있는 것은 아니다 |

- compaction 10%는 “측정된 −11.3%를 합격/불합격으로 가르는 선”으로 채택했다. 10%를 넘는 측정이 이미 1건 있지만, 그 측정은 16을 넘는 세션에서만 나온 값이고 품질·tool_calls는 미측정이다 (`C-compaction.md:51,68,94`).
- APC 7%는 20s SLO를 유지할 때 필요한 하한(6.1–6.5%)에 여유를 둔 값이다. 25s SLO(D01)를 쓰면 7%는 필수가 아니며, ID4의 합격선은 “TTFT p95 ≤ 25,000 ms”로 완화해 기록할 수 있다. 어느 SLO를 쓸지는 D01 결정에 달려 있다 (`JOURNAL.md:185-186`).

## 6. 모델 라이선스·KV 제약

| # | 모델 | 파라미터 | KV/token(bf16) | 5×32k KV | 라이선스 | tool_calls 근거 | 출처 |
|---|---|---|---:|---:|---|---|---|
| M1 | Qwen2.5-Coder-3B-Instruct | 3.09B | 36 KiB | 5.625 GiB | **Qwen Research(비상업)** | 카드 명시 없음 → 미확인 | `D-models.md:25,41,69` |
| M2 | Qwen3-4B | 4.0B | 144 KiB | 22.5 GiB | Apache-2.0 | 카드가 tool calling 명시 | `D-models.md:26,45` |
| M3 | Phi-4-mini-instruct | 3.8B | 128 KiB | 20.0 GiB | MIT | Tool-enabled function-calling 명시 | `D-models.md:27,43` |
| M4 | Gemma-3-4B-IT | 4.30B | 136 KiB(full-attn 상한) | 21.25 GiB | Gemma Terms | 카드 수치 없음 → 미확인 | `D-models.md:28,44` |
| M5 | Llama-3.2-3B-Instruct | 3.21B | **미확인**(config 401) | 미확인 | Llama 3.2 Community | 단일 tool call 제약 | `D-models.md:29,47,75` |
| M7 | Qwen2.5-7B-Instruct(현 baseline) | 7.61B | 56 KiB | **8.75 GiB** | Apache-2.0 | JSON·구조화 출력 강조, tool-call 명시 미확인 | `D-models.md:31,42,49` |

- 14.4GB = `gpu-memory-utilization 0.90 × 16GB` (`D-models.md:50`). M2~M4는 bf16 KV만으로 이 예산을 넘는다. 가중치를 0으로 놔도 안 들어간다 (`D-models.md:51`).
- 5×32k를 bf16 KV로 유지할 수 있는 후보는 M1(비상업)과 M7(현행)뿐이다 (`D-models.md:64`).
- fp8 KV를 쓰면 KV가 절반이 되지만, fp8 KV는 품질 24/30→8/30으로 기각됐다 (`JOURNAL.md:205`). 따라서 “fp8로 3B/4B를 넣는다”는 이번 작업의 선택지가 아니다.
- M4의 136 KiB는 전 구간 full attention 가정 상한이며, `sliding_window_pattern:6` 때문에 실효값이 아니다 (`D-models.md:35`).

## 7. ID8–ID10 차단 요인

> 이 절은 **차단 요인 기록**이다. 작업자가 BLOCKED 판정을 내리는 것이 아니며, 정식 PASS/FAIL/BLOCKED 판정은 Verifier-Team-Member가 원자료를 직접 읽고 한다.

| ID | 차단 사유 | 근거 | 해제 조건 |
|---|---|---|---|
| 8 | fp8 KV 기각(D03), sm_120 실제 경로 미확인(U04), 서버 플래그 변경·재기동 필요, 이 Task 실행 금지 | `JOURNAL.md:100,199,205`; `G-decisions.md:50`; `D-kv-compression.md:71` | 사용자 실행 승인 + 실험 플래그/격리 + 원복 절차 + 30k 하드검색 품질 가드레일 |
| 9 | 네이티브 KV 오프로드 경로 없음(커넥터만), PCIe 병목, TTFT 미측정, 실행 금지 | `JOURNAL.md:200`; `D-kv-compression.md:31,54,64,70,92` | vLLM 네이티브 경로 등장 + 실행 승인 + 원복/측정 계획 |
| 10 | 5×32k 요구 미확정(D02 제외), GPU 2장 구매 미결정, WSL2/vLLM TP 미검증 | `JOURNAL.md:201,207`; `G-decisions.md:32`; `infra/README.md:326-329` | 5×32k 요구 확정 + 구매 승인 + TP=2 선검증(1·4단계) + 원복 절차 |

공통 차단: 이 Task는 **서버 변경·실험 금지**다(시작 메시지). 사용자 지시로 `5×32k 기본 약속`, `fp8 KV 채택`, `TP=2 구매`, `모델 교체`는 이번 작업에서 결정하지 않는다. 따라서 ID8·ID10은 기술적 차단 이전에 **결정 범위 차단**이다.

## 8. 원복·검증 절차 (서버 변경 실험용)

이 Task는 서버를 바꾸지 않았으므로 아래를 실행하지 않았다. Stage 2에서 서버를 바꾸는 실험(ID4 플래그, ID5 env, ID6 util, ID8 dtype, ID10 TP)을 할 때 **같은 Task 안에** 다음을 넣는다.

1. **변경 전**: `docker compose config`와 `docker compose ps`를 파일로 남긴다. 비밀값은 출력하지 않는다. 변경 대상 값의 현재 값을 기록한다(키 값은 기록 금지).
2. **실험**: 한 번에 한 변수만 바꾼다(util, KV dtype, TP, compaction env).
3. **원복**: 변경 값을 원래 값으로 되돌리고 `docker compose up -d`.
4. **확인**: `docker compose ps`에서 `vllm` healthy, `litellm` Up, `prometheus` Up. 이어서 `python infra/scripts/phase2_check.py`를 실행해 exit 0을 확인한다.
5. **범위 확인**: `git diff -- infra`가 비어 있음을 확인한다. 커밋·푸시·강제 리셋·볼륨 삭제는 하지 않는다.

현재 Task의 범위 증거:

```
git status --porcelain -- infra
(출력 없음)
```

즉 이 Task는 `infra/`를 바꾸지 않았다. `infra/scripts/phase2_check.py`는 존재한다(`glob` 확인). `docker compose ps`는 서버 변경이 없으므로 이 Task에서 실행하지 않았다.

## 9. 미측정 목록 (숫자를 만들지 않는다)

- 5×15k 정확 토큰의 TTFT p95: **미측정** (가장 가까운 값은 실토큰 14,924).
- util 0.70에서 5동시 15k의 free·KV peak: **미측정**.
- APC 8k/12k/16k의 실제 `prefix_cache_hits`와 TTFT p95: **미측정**.
- compaction on/off의 에이전트 과제 품질·tool_calls 보존: **미측정**.
- sm_120에서 FP8/NVFP4 커널 경로의 실제 기동·품질: **미측정**.
- KV 오프로드의 이 카드/PCIe에서 TTFT: **미측정**.
- TP=2의 기동·5×32k 적재·TTFT/큐: **미측정**.
- 3B/4B 후보의 prefill TTFT·tool_calls 성공률: **미측정**.

## 10. 한계·반증

- **모집단 불일치**: 분포 p95 16,204.5는 `all_projects` 전체 DB이고 D01의 5동시 제품 워크로드와 같지 않다 (`H-opencode-distribution.md:101`). 이 값을 제품 p95로 단정하지 않는다.
- **모델 이질성**: B1·B2는 C01, B3~B5는 Instruct다 (`A-baseline.md:49`).
- **큐 p95 정밀도**: 5s/30s/105s는 Prometheus 히스토그램 상한 버킷 추정이 섞여 있다 (`A-baseline.md:72`).
- **free 시점**: B4의 306 MiB는 부하 종료 후 56.2초 시점이다 (`A-baseline.md:51`).
- **반증 가능성**: (a) ID4에서 `prefix_cache_hits`가 증가하지 않거나 TTFT가 20,000 ms를 넘으면 APC 7% 가설은 반증된다. (b) ID5에서 입력 토큰 절감이 10% 미만이거나 tool_calls가 누락되면 compaction 합격선은 반증된다. (c) ID6에서 free가 1,024 MiB 미만이면 5×15k·util 0.70은 실패다. (d) ID10에서 TP=2가 기동하지 않거나 5×32k KV가 적재되지 않으면 TP=2 경로는 반증된다.
- **판정 권한**: 위 반증 결과를 이 문서가 PASS/FAIL로 쓰지 않는다. Verifier-Team-Member가 원자료를 직접 읽고 판정한다.

## 11. 원자료·연결 문서

- ID 정의: `docs/JOURNAL.md:192-201`
- 요구·SLO: `docs/research/2026-12-bottleneck/A-requirements.md:60-66,81`
- 기준선: `docs/research/2026-12-bottleneck/A-baseline.md:23-32,57-66`
- APC: `docs/research/2026-12-bottleneck/B-apc.md:69-74,82,90,107`
- compaction: `docs/research/2026-12-bottleneck/C-compaction.md:24-27,45,51-55,60-62,68-73`
- 모델: `docs/research/2026-12-bottleneck/D-models.md:25-31,41-50,64,69,75-79`
- KV 압축·오프로드: `docs/research/2026-12-bottleneck/D-kv-compression.md:26-36,48-54,64-71,90-96`
- 결정·미해결: `docs/research/2026-12-bottleneck/G-decisions.md:26-35,47-58`
- 운영 판정선: `infra/README.md:224-234,326-329`
- 분포 JSON: `docs/research/2026-12-bottleneck/data/opencode_distribution.json:35-37`
- 계획 증거 JSON: `docs/research/2026-12-bottleneck/data/stage2/plan/stage2-plan-evidence.json`
