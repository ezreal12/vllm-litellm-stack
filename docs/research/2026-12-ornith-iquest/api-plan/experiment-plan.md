# 실험 계획 — baseline / Ornith / IQuest, 동시성 1–5 × 컨텍스트 8K/15K/32K × 양자화

- 작성: 2026-12-04 (task w5, wave 1, profile write)
- 범위: 16GB 단일 GPU(RTX 5060 Ti, sm_120), vLLM, 3모델, 동시성 1/2/3/4/5, 컨텍스트 8K/15K/32K, 양자화 BF16/FP8/AWQ/GPTQ/GGUF, 3회 반복.
- 전제: 이 문서는 **실행 계획**이다. GPU 실험·모델 로드·서버 기동을 새로 하지 않았다. 계획의 수치는 1차 문서, 저장소 파일, 이 턴의 읽기 전용 명령 출력, 그리고 명시한 산술이다.
- 표기: `[URL]`=이 턴에 fetch한 1차 문서, `[파일:줄]`=저장소 문서, `[CMD]`=이 턴의 명령 출력, `계산`=산술, `미확인`=근거 없음.

## 0. 한 줄 결론

**현 vLLM 0.11.0으로는 Ornith(qwen3_5)와 IQuest(iquestcoder)를 로드할 수 없다** `[CMD]`. 따라서 실험은 (A) baseline 3-arm 즉시 실행, (B) 엔진 업그레이드 후 Ornith/IQuest 3-arm, 두 단계로 나눈다. 16GB에서 BF16 arm은 세 모델 모두 성립하지 않는다(§3). 실험의 본체는 **4-bit/8-bit 양자화 arm + 동시성×컨텍스트 matrix**이며, 모든 실행은 GPU 직렬 큐로 1개씩 처리한다.

---

## 1. 목표와 가설

| ID | 가설 | 판정 지표 | 성공 기준 |
|---|---|---|---|
| H1 | Ornith/IQuest 4-bit는 baseline AWQ보다 같은 조건에서 TTFT/ITL이 나쁘지 않다 | TTFT p95, ITL p95, tok/s | baseline 대비 +5% 이내(악화 없음) |
| H2 | 5동시·32K에서 4-bit 후보가 free ≥1GiB, preempt 0으로 적재된다 | VRAM free, preempt, KV peak | free ≥1024MiB, preempt 0, KV peak ≤0.85 |
| H3 | 두 신모델은 native tool_calls와 `finish_reason:"tool_calls"`를 낸다 | conformance P4/P5 | tool_calls ≥1, args JSON 유효, finish_reason 일치 |
| H4 | 15K/5동시에서 D01 TTFT p95 ≤25s를 만족한다 | TTFT p95 | ≤25,000ms |
| H5 | 8K/5동시가 15K/5동시보다 TTFT가 낮다 | TTFT p95 차이 | 8K < 15K, 5% 초과 차이 |

H1~H5는 **실행 전 가설**이다. 결과가 없으므로 이 문서에서 성공/실패를 주장하지 않는다.

---

## 2. 고정 요구(D01)와 실험 변수

D01 고정값: `5동시, 프롬프트 p95 15,360 토큰, 출력 p95 1,024 토큰, TTFT p95 25초, 5개 모두 동시 생성` `[파일 docs/JOURNAL.md:384]`.

| 변수 | 값 | 비고 |
|---|---|---|
| 동시성 | 1, 2, 3, 4, 5 | 5가 D01 상한 |
| 컨텍스트 | 8,192 / 15,360 / 32,768 토큰 | 15K는 D01 p95, 32K는 현재 운영 상한 |
| 출력 | `max_tokens=1024` (p95), smoke는 256 | D01 출력 p95 |
| 샘플링 | `temperature=0`, `seed=42`, `top_p=1.0` | 재현성 |
| 스트림 | `stream=true`, `stream_options.include_usage=true` | opencode 기본과 일치 `[파일 C-compat.md:57]` |
| 워밍업 | 매 run 전 1회, 집계 제외 | prefix cache·콜드 클럭 흡수 |
| 캐시 | 비교 회차 사이 vLLM 재시작으로 APC 초기화 | `[파일 infra/README.md:188]` 취지 |
| 회차 | 3회, 중앙값 판정, 순서 `new→old→new` | `[파일 docs/perf-measurement-runbook.md:16]` |
| 노이즈 | 절대값 5% 미만은 판정 아님 | `[파일 docs/perf-measurement-runbook.md:17]` |

---

## 3. 모델 arm과 양자화 feasibility

### 3.1 모델 arm

| Arm | 모델 | 파라미터/구조 | 라이선스 | 현재 엔진 |
|---|---|---|---|---|
| **M0** | `Qwen/Qwen2.5-Coder-7B-Instruct-AWQ` | 7.6B, 28층, 4 KV heads, 32K | Apache-2.0 | **가능** (현 프로덕션) |
| **M1** | `ornith-ai/Ornith-1.0-9B` | 9B dense, `qwen3_5`, 128K/256K 계열 | MIT | **불가** (vLLM ≥0.19.1) |
| **M2** | `IQuestLab/IQuest-Coder-V1-7B-Instruct` | 7B, 14층, 40Q/8KV, 128K | Modified MIT(UI 표시 조건) | **불가** (custom code/PR) |

근거: M0 `[파일 infra/docker-compose.yml:23]`; M1 `[URL Ornith]`, `[파일 docs/2026-12-coding-agent-llm-shortlist.md:63-84]`; M2 `[URL IQuest]`, `[파일 docs/2026-12-coding-agent-llm-shortlist.md:109-129]`, `[파일 docs/2026-12-coding-agent-llm-shortlist.md:44]`.

> **M1/M2 엔진 게이트**: vLLM 0.11.0 이미지의 `vllm/model_executor/models/`에 `qwen3_5`와 `iquestcoder`가 없다 `[CMD]`. Ornith 카드는 vLLM ≥0.19.1을 요구하고 `[URL Ornith]`, IQuest 카드는 custom modeling code와 vLLM PR 31575를 안내한다 `[URL IQuest]`. **엔진 업그레이드/패치 전에는 M1/M2의 모든 셀이 BLOCKED다.**

### 3.2 양자화 feasibility (16GB, 0.90 util = 14.4GB 예산)

예산: `0.90 × 16GiB = 14.4GiB` `[파일 docs/research/2026-12-bottleneck/D-quant.md:42]`.

| Arm | BF16 | FP8 | AWQ (W4A16) | GPTQ (W4A16) | GGUF Q4 |
|---|---|---|---|---|---|
| **M0 baseline** | **불가**: 7.6B×2 ≈15.2GB weights > 16GB `계산` | **32K/5 불가**: 8.71GB weights + 8.81GiB KV = 17.52GB `[파일 D-quant.md:43-44]` | **가능(현행)**: 5.45GB + 8.81GiB ≈14.26GB `[파일 D-quant.md:41-42]` | **조건부**: 동급 W4A16 ≈5.45GB, 공식 GPTQ 체크포인트 확인 필요 `[파일 D-quant.md:27,96]` | **조건부/비권장**: vLLM 0.11.0에서 "highly experimental and under-optimized" `[파일 D-quant.md:32,69]` |
| **M1 Ornith-9B** | **불가**: 카드 bf16 ≈19GB `[URL Ornith]` | **조건부**: ~9.5GB weights + hybrid KV 미확인 `계산`/`미확인` | **조건부**: ~5–6GB weights + hybrid KV 미확인, 4-bit 체크포인트 필요 `계산`/`미확인` | **조건부**: AWQ와 동급, 체크포인트 필요 `미확인` | **불가(현 엔진)**: qwen3_5 미지원 `[CMD]`, GGUF는 vLLM에서 실험적 `[파일 D-quant.md:32]` |
| **M2 IQuest-7B** | **불가**: 7B×2 ≈14–16GB + 5×15K KV 4.10GiB ≈18–20GB `계산` | **15K 조건부**: ~7.6GB + 4.10GiB ≈11.7GB; **32K/5 불가**: +8.75GiB ≈16.35GB `계산` | **32K/5 조건부**: ~4.3GB + 8.75GiB ≈13.05GB `계산`; 15K는 ~8.4GB `계산` | **조건부**: AWQ와 동급 `계산`/`미확인` | **불가(현 엔진)**: custom arch 미지원 `[CMD]` |

- IQuest 7B의 KV/token은 **56KiB**다. `2 × 14 × 8 × 128 × 2 = 57,344 B` `[파일 docs/2026-12-coding-agent-llm-shortlist.md:121-122]`. 5×15K ≈4.10GiB, 5×32K ≈8.75GiB `계산`.
- Ornith는 hybrid attention이라 단순 KV/token 계산이 성립하지 않는다. 기동 로그의 `GPU KV cache size`로만 확정한다 `[파일 docs/2026-12-coding-agent-llm-shortlist.md:326]`.
- **BF16은 세 모델 모두 16GB에서 불가**하다. "BF16 arm"은 실험 셀로 등록하되, 결과는 `BLOCKED(capacity)`로 기록한다. 실행해서 OOM을 보는 것은 낭비다.
- FP8은 sm_120 커널이 vLLM 0.11.0 문서에 열거되지 않았다 `[파일 D-quant.md:29,34]`. FP8 셀은 "엔진 업그레이드 후 재평가" 조건부다.

### 3.3 arm 채택 규칙

1. M0는 **AWQ만** 본 matrix에 넣는다. GPTQ/GGUF는 별도 스크리닝 셀에서 체크포인트가 확인될 때만 승격한다.
2. M1/M2는 **4-bit(AWQ 또는 GPTQ) 1개**를 기본 arm으로 한다. 8-bit는 15K 이하 조건에서만 별도 arm으로 둔다.
3. BF16/FP8/GGUF는 **feasibility 셀**로만 등록하고, 로드 실패 시 `BLOCKED`로 종료한다. 3회 반복하지 않는다.
4. 양자화 체크포인트가 공식 배포되지 않은 경우, 임의 변환을 실험 중에 만들지 않는다. 별도 작업으로 분리한다.

---

## 4. 실험 셀 설계

### 4.1 셀 ID

```text
<model>-<quant>-c<ctxK>-n<conc>-r<rep>
예: m2-awq-c32-n5-r1
```

- `model`: `m0|m1|m2`
- `quant`: `bf16|fp8|awq|gptq|gguf`
- `ctxK`: `8|15|32` (8,192 / 15,360 / 32,768)
- `conc`: `1..5`
- `rep`: `1..3`

### 4.2 단계별 셀

| 단계 | 목적 | 셀 | 반복 | 예상 셀 수 |
|---|---|---|---|---|
| **S0 preflight** | 엔진 로드·parser·health | `m0/m1/m2-<quant>-c15-n1` (로드만) | 1 | 3–6 |
| **S1 quant screen** | 양자화 포맷별 적재/속도 스크리닝 | 각 모델의 feasible quant × `c15-n1` | 1 | 6–10 |
| **S2 main matrix** | 컨텍스트×동시성 | 모델별 선택 quant × 3 ctx × 5 conc | 3 | 45/모델 |
| **S3 confirmation** | 최종 후보 32K/5, 15K/5 재확인 | 상위 2개 arm × 2 셀 | 3 | 4–8 |
| **S4 tool conformance** | tool_calls/finish_reason | 모델별 1셀(P4/P5) | 3 | 3 |

**S2가 본체다.** 모델 3개 × 15 셀 × 3회 = **135 runs**. S0/S1/S4를 더하면 약 **150–160 runs**다.

### 4.3 S2 matrix (모델별)

| 컨텍스트 \ 동시성 | n1 | n2 | n3 | n4 | n5 |
|---|---:|---:|---:|---:|---:|
| 8K | c8n1 | c8n2 | c8n3 | c8n4 | c8n5 |
| 15K | c15n1 | c15n2 | c15n3 | c15n4 | c15n5 |
| 32K | c32n1 | c32n2 | c32n3 | c32n4 | c32n5 |

각 셀은 3회 반복한다. **총 15셀 × 3회 = 45 runs/모델.**

### 4.4 프롬프트 구성

- 고정 prefix: 시스템 프롬프트 + tool schema(고정) + 안정적인 지시문. prefix cache가 의도대로 동작하게 한다 `[파일 infra/README.md:304]`.
- 가변 middle: 회차별 nonce를 포함한 코드 컨텍스트. nonce는 캐시 재사용을 막는다 `[파일 docs/perf-measurement-runbook.md:15]`.
- 길이: 토크나이저로 목표 토큰(8,192/15,360/32,768)에 맞춘다. 목표 ±2% 이내.
- 출력: `max_tokens=1024`, `temperature=0`, `seed=42`, `stream=true`.
- 도구: `read_file` 1개(최소 schema). tool conformance 셀에서만 `tool_choice:"auto"`를 쓴다. 성능 셀은 tool을 호출하지 않는 일반 텍스트 프롬프트로 고정해 tool 품질 변수를 분리한다.

---

## 5. 측정 지표와 판정 기준

| 지표 | 정의 | 수집 | 판정 기준 | 근거 |
|---|---|---|---|---|
| success | HTTP 200 + 비어 있지 않은 `choices` | 클라이언트 | **100%** (재시도 성공은 실패) | `[파일 infra/README.md:231]` |
| TTFT p95 | 요청 시작→첫 토큰 | 클라이언트/`vllm:time_to_first_token_seconds` | **≤25,000ms** (D01) | `[파일 docs/JOURNAL.md:384]` |
| ITL p95 | 연속 토큰 간격 p95 | 클라이언트/`vllm:inter_token_latency_seconds` | **≤50ms** | `[파일 infra/README.md:230]`, `[파일 CANON.md:43]` |
| tok/s (stream) | 출력 토큰/(end−start), TTFT 포함 | 클라이언트 | 각 스트림 **≥10** | `[파일 infra/README.md:229]` |
| tok/s (total) | 전체 토큰/(가장 늦은 end−가장 이른 start) | 클라이언트 | 비교용, 절대 임계 없음 | `[파일 docs/perf-measurement-runbook.md:43]` |
| VRAM free | 부하 종료 10초 후 `nvidia-smi` free | nvidia-smi | **≥1,024MiB** (hard abort <512) | `[파일 infra/README.md:233]`, `[파일 docs/perf-measurement-runbook.md:63]` |
| VRAM used peak | 부하 중 최대 used | nvidia-smi 1Hz | ≤16,000MiB | `[파일 infra/scripts/phase2_check.py:149]` |
| KV peak | `vllm:kv_cache_usage_perc` 최대 | Prometheus/1Hz | ≤0.85 목표 | `[파일 infra/README.md:234]`, `[파일 B-metrics.md:68]` |
| queue p95 | `vllm:request_queue_time_seconds` p95 | Prometheus | ≤200ms (진단) | `[파일 infra/README.md:235]`, `[파일 B-metrics.md:40]` |
| preempt | preemption 횟수 | vLLM 로그/Prometheus | **0** (steady state) | `[파일 infra/README.md:290]` |
| prefix cache | queries/hits | `vllm:prefix_cache_*` | 절대량 기록, 비율 단독 판정 금지 | `[파일 B-metrics.md:80]`, `[파일 B-metrics.md:82]` |
| finish_reason | stop/length/tool_calls 분포 | 응답 JSON | tool 셀은 `tool_calls` | `[파일 C-compat.md:54]` |
| tool conformance | tool_calls≥1 + args JSON 유효 | probe | 100% | §tool-api P4/P5 |

**주의:** `kv_cache_usage_perc`는 KV 블록 풀 사용률이지 VRAM free가 아니다 `[파일 B-metrics.md:68]`. 두 값을 같은 것으로 쓰지 않는다.

---

## 6. 반복·통계 규칙

1. **3회 반복, 중앙값 판정.** 평균을 쓰지 않는다 `[파일 docs/perf-measurement-runbook.md:16]`.
2. 순서는 `new→old→new`를 포함한다. 드리프트를 분리하기 위해서다 `[파일 docs/perf-measurement-runbook.md:16]`.
3. 각 회차마다 `phase2_check.py`를 함께 돌린다 `[파일 docs/perf-measurement-runbook.md:16]`. 단, 실험 컨테이너는 프로덕션 스크립트의 포트/이름과 다르므로 **해당 run의 endpoint를 가리키는 사본**을 쓴다.
4. p95는 **run 단위**로 계산하고, 3회 run-level p95의 중앙값을 표에 넣는다. 5스트림×3회=15표본으로 p95를 계산하면 꼬리 추정이 불안정하다는 한계를 명시한다.
5. 절대값 5% 미만 차이는 `NOISE`로 기록한다 `[파일 docs/perf-measurement-runbook.md:17]`.
6. 실패·무효 회차도 삭제하지 않고 `ABORTED`/`INVALID` 사유와 함께 남긴다.

---

## 7. 중단 조건

### 7.1 셀 중단(hard)

아래 중 하나면 그 셀의 남은 반복을 중단하고 `ABORTED`로 기록한다.

| # | 조건 | 측정 |
|---|---|---|
| A1 | 모델 로드 실패/OOM | vLLM 로그 `OutOfMemory`, exit≠0 |
| A2 | `/health` 200 미달 900초 초과 | health probe |
| A3 | 시작 전 `nvidia-smi` free <512MiB | preflight |
| A4 | success <100% (5동시 전건 200 미만) | 클라이언트 |
| A5 | TTFT p95 >25,000ms (D01) | 1회차 |
| A6 | ITL p95 >50ms | 1회차 |
| A7 | steady state preempt >0 | 로그/Prometheus |
| A8 | GPU temp >85°C 또는 throttle | nvidia-smi |
| A9 | 5xx/연결 오류 >0 | 클라이언트 |
| A10 | VRAM free <512MiB (부하 종료 10초 후) | nvidia-smi |

> A5/A6은 "성능 실험"에서 1회차에 D01/게이트를 크게 위반하면 3회를 채우지 않고 중단한다. 단, **원인 분석을 위해 1회차 원자료는 반드시 보존**한다.

### 7.2 arm 중단

- 같은 arm에서 연속 3셀 A1~A10 발생.
- 모델 로드 2회 연속 실패.
- 엔진이 모델 아키텍처를 지원하지 않음(현재 M1/M2).

### 7.3 캠페인 중단

- GPU/driver reset, Xid 오류, ECC 오류.
- 다른 vLLM 컨테이너가 동시에 running.
- 프로덕션 `infra/docker-compose.yml`/`infra/.env` 변경 흔적.
- 비밀값이 로그에 나타남.
- 사용자/감독자의 stop 지시.

### 7.4 소프트 중단(재시도)

- 5% 미만 노이즈: 1회 추가 후 중앙값 재계산.
- p95가 p50보다 작거나 비정상: 원자료 검증 후 재실행.
- prefix cache가 의도와 다르게 적중: nonce 재생성.

---

## 8. GPU 직렬 큐

**A안 고정: 한 번에 한 모델만 GPU에 올린다.** 상세 절차는 `docs/research/2026-12-ornith-iquest/api-plan/gpu-queue.md`에 있다. 요약:

1. 큐 잠금 획득.
2. 프로덕션 vLLM 중지(승인된 유지보수 창).
3. `docker ps`에 vLLM 0개 + `nvidia-smi` free ≥15,000MiB 확인.
4. 실험 컨테이너 1개 기동(임시 compose, 프로젝트 이름 분리, 127.0.0.1 바인드).
5. healthy + warmup + 측정.
6. 컨테이너 중지.
7. `docker ps` 0개 + free 복귀 확인.
8. 잠금 해제.

**금지:** 두 vLLM 동시 기동, 프로덕션 compose/.env 수정, 포트 0.0.0.0 공개, 측정 중 다른 모델 로드.

---

## 9. 원자료 스키마

상세는 `docs/research/2026-12-ornith-iquest/api-plan/evidence-schema.md`. 각 run은 아래 4개 필수 파일을 남긴다.

| 파일 | 내용 |
|---|---|
| `command.json` | 실행 명령, 시작/종료, exit code, git commit, image, model revision, config hash |
| `metrics.json` | 요청별 TTFT/ITL/tok/s, 집계 p50/p95, success/failed, VRAM/KV/queue/preempt, finish_reason/tool_calls |
| `vllm.log` | 엔진 원문 로그(기동 인자, `GPU KV cache size`, preempt, error) |
| `nvidia-smi.csv` | 1Hz GPU 샘플(memory.used/free, util, temp, power, clock, throttle) |

선택: `stream.jsonl`(chunk 원문), `stdout.txt`, `stderr.txt`, `checksums.sha256`.

---

## 10. 실행 순서와 시간 예산

| 단계 | 내용 | 예상 시간 |
|---|---|---|
| S0 | 엔진 게이트 확인, baseline 로드, M1/M2 BLOCKED 확인 | 30–60분 |
| S1 | 양자화 스크리닝(6–10셀) | 1–2시간 |
| S2 | 135 runs × 평균 2분 | 4.5–6시간 |
| S3 | 확인 4–8 runs | 30–60분 |
| S4 | tool conformance 3 runs | 15–30분 |
| 합계 | 모델 스왑·warmup·재시도 포함 | **8–12시간(직렬)** |

- 32K/5 run은 2–4분, 8K/1 run은 20–40초로 가정한다. 실제 값은 첫 10 run으로 보정한다.
- 모델 스왑은 2–4분(볼륨 캐시 상태에 따라 다름) `[파일 docs/perf-baseline-2026-11-30.md:43]`의 healthy 42초를 참고하되, 새 모델은 더 길 수 있다.
- **하루에 끝내지 않는다.** 중간 state를 `.opencode/state/ornith-iquest/w5/`에 남기고 재개한다.

---

## 11. 산출물과 판정표

각 단계 종료 시:

1. `metrics.json` 원자료 경로와 함께 `summary.md`를 쓴다.
2. §5 표를 채워 PASS/FAIL/NOISE/BLOCKED를 기록한다.
3. H1~H5에 대해 `지지/반박/판정불가`를 쓴다.
4. 실패한 셀은 §7 사유 코드(A1~A10)를 붙인다.
5. 최종 보고서에는 **baseline 대비 상대값**과 **D01 절대값**을 분리해 쓴다.

---

## 12. 타당성 위협

- **단일 GPU·단일 드라이버**: 드라이버 610.88, cc 12.0 `[CMD]`. 다른 드라이버와 비교하지 않는다.
- **WDDM/데스크톱 VRAM 공유**: 브라우저 탭이 free를 흔든다. 측정 전 데스크톱 부하를 고정한다 `[파일 infra/README.md:29]`.
- **prefix cache**: 콜드/웜 TTFT가 12배 차이 난다 `[파일 docs/perf-baseline-2026-11-30.md:67]`. 캐시 상태를 반드시 기록한다.
- **vLLM 버전**: baseline은 0.11.0, M1은 ≥0.19.1, M2는 PR/custom. **엔진 버전이 다르면 동일 조건 비교가 아니다.** 버전을 표에 명시한다.
- **모델 카드 벤치마크**: 서로 다른 harness/context/sampling이다 `[파일 docs/2026-12-coding-agent-llm-shortlist.md:8]`. 카드 점수로 채택하지 않는다.
- **tool 품질 vs 성능**: 성능 셀은 tool을 호출하지 않게 고정하고, tool 셀은 별도로 둔다.
- **소표본 p95**: 5스트림×3회는 꼬리 추정에 약하다. p95와 함께 p50/min/max를 남긴다.

---

## 13. 출처

- `[URL]` Ornith-1.0-9B — https://huggingface.co/ornith-ai/Ornith-1.0-9B
- `[URL]` IQuest-Coder-V1-7B-Instruct — https://huggingface.co/IQuestLab/IQuest-Coder-V1-7B-Instruct
- `[파일]` `infra/docker-compose.yml:14-47`
- `[파일]` `infra/README.md:12,29,188,229-235,290,304`
- `[파일]` `docs/JOURNAL.md:384`
- `[파일]` `docs/perf-measurement-runbook.md:15-18,43,63`
- `[파일]` `docs/perf-baseline-2026-11-30.md:43,67`
- `[파일]` `docs/CANON.md:43`
- `[파일]` `docs/research/2026-12-bottleneck/D-quant.md:27,29,32,34,41-44,69,96`
- `[파일]` `docs/research/2026-12-bottleneck/B-metrics.md:40,68,80,82`
- `[파일]` `docs/research/2026-12-bottleneck/C-compat.md:54,57`
- `[파일]` `docs/2026-12-coding-agent-llm-shortlist.md:8,44,63-84,103,109-129,121-122,326`
- `[CMD]` vLLM 0.11.0 이미지의 모델 디렉토리에 `qwen3_5`/`iquestcoder` 없음; `qwen3_coder`/`qwen3_xml` parser 등록 확인
