# Ornith / IQuest 16GB 통합 조사 — 문서 지도와 C1~C16 매핑

- 최초 작성: 2026-12-04 (KST), task w7 (wave 1, profile write), run `run_inst_af82cb368efc40538611_65`
- 갱신: 2026-12-04 (KST), task **w4 (wave 3, profile write)**, run `run_inst_af82cb368efc40538611_67` — r3 감사(`audit-r3/c16-audit-r3.md`), Ornith r3(`experiments/ornith-r3/`), IQuest r3(`experiments/iquest-r3/`)를 반영한 **최종본**.
- 범위: 16GB 단일 GPU(RTX 5060 Ti, sm_120)에서 baseline `Qwen2.5-Coder-7B-Instruct-AWQ`, `ornith-ai/Ornith-1.0-9B`, `IQuestLab/IQuest-Coder-V1-7B/14B-Instruct`의 적재·동시성·엔진·tool API·통합 결정.
- 표기: `[raw:경로:줄]`=이 턴에 직접 읽은 원자료, `[파일:줄]`=이 턴에 읽은 문서, `계산`=산술, `미확인`=근거 없음, `BLOCKED`=제약으로 실행 불가.
- **모든 실험 수치는 원자료에서만 인용한다. 실행하지 않은 값은 '미확인'이며 성공으로 추측하지 않는다.**

## 0. 결론 요약

1. **오늘의 프로덕션은 그대로 `local-7b`(Qwen2.5-Coder-7B-Instruct-AWQ, vLLM 0.11.0)다.** Ornith r3·IQuest r3 두 cycle 모두 종료 후 `local-llm-vllm`을 재기동해 `healthy`+`/health=200`을 확인했다: Ornith `09:22:47` 15,136/915 MiB `[raw:experiments/ornith-r3/raw/restore-vllm-r3.log]`, `[raw:experiments/ornith-r3/raw/health-poll-prod-r3.log:1-4]`; IQuest `10:14:00` 15,094/957 MiB `[raw:experiments/iquest-r3/raw/41-prod-final-r3b.txt:3-9]`, `[raw:experiments/iquest-r3/raw/prod-restore-health-r3b.log:3-4]`.
2. **Ornith-9B 4-bit(in-flight bitsandbytes NF4) 5×15K 5동시 = 5/5 PASS(15/15), D01 FAIL.** 모델 로드 7.8 GiB, KV 3.74 GiB(60,192 tok, 10.50x) `[raw:experiments/ornith-r3/raw/vllm-ornith-r3-healthy.log:43,44,68,70,88]`. 5동시 3회 모두 5/5, preempt 0, **TTFT p95 28,212.8–28,238.5 ms(>25s FAIL)**, **free min 169–187 MiB(<1GiB FAIL)** `[raw:experiments/ornith-r3/raw/perf-summary.json]`.
3. **IQuest-14B(int4 + FP8 KV) batch/util 재시도 5×15K 5동시 = 5/5 PASS(15/15), D01 FAIL.** batched 8192/util 0.87: model load 8.1 GiB, KV 4.17 GiB(78,048 tok, 4.76x) `[raw:experiments/iquest-r3/raw/vllm-startup-r3.log:37,48,60,61]`; 3회 모두 5/5, **TTFT p95 57,799.4–58,057.5 ms FAIL**, **free 170–188 MiB FAIL**, preempt 1/rep `[raw:experiments/iquest-r3/raw/perf-summary.json]`. batched 16384 1회는 TTFT p95 207,462.5 ms로 더 나빠졌다 `[raw:experiments/iquest-r3/raw/b16384/perf-c5-r1.json]`.
4. **tool_calls/품질**: Ornith 단일 tool 프로브 1/1 PASS `[raw:experiments/ornith-r3/raw/tool-probe.json]`; IQuest tool 5/5 PASS, coding objective check 12/12 PASS `[raw:experiments/iquest-r3/raw/tool-probes-5.json]`, `[raw:experiments/iquest-r3/raw/quality-coding.json]`. 의미론적 품질·baseline 비교는 **BLOCKED**(프로덕션/litellm 401, 비밀값 열람 금지) `[raw:experiments/iquest-r3/raw/32-baseline-access.txt]`.
5. **최종 판정: C12=PASS(용량)/FAIL(D01), C13=PASS(용량)/FAIL(D01), C14=PASS(tool·objective)/BLOCKED(semantic·baseline), C16=PASS(소유 문서 상충 0).** **D01은 두 모델 모두 FAIL**이다. 어떤 수치도 "D01 통과"로 읽지 않는다.

## 1. 문서 지도

| 영역 | 문서 | 내용 | 상태 |
|---|---|---|---|
| Ornith 아키텍처 | `models/ornith/native-ornith-arch.md` | Qwen3.5 32층(8 full + 24 linear), 32 KiB/token, 5×15K KV+state 2.58 GiB, 4-bit 가중치 **하한 4.38 / 현실 7.22 / 최대 ~8.0 GiB** | 완료 |
| Ornith 런타임 | `models/ornith/native-ornith-runtime.md` | vLLM ≥0.19.1/SGLang ≥0.5.9, 16GB 판정, 기동·검증 절차 | 완료(레시피) |
| IQuest 아키텍처 | `models/iquest/native-iquest-arch.md` | 14B 28층·40Q/8KV·128K, 112 KiB/token, 5×15K 8.20 GiB | 완료 |
| IQuest 런타임 | `models/iquest/native-iquest-runtime.md` | custom code/auto_map, vLLM PR #31575, SGLang #16574, 16GB 조건표 | 완료 |
| vLLM 코어 | `engines/vllm/native-vllm-core.md`, `native-vllm-support.md`, `native-vllm-upgrade.md` | 요청 생명주기·스케줄러·KV / 모델 지원·sm_120 커널 / 0.11→0.19·0.20 업그레이드·롤백 | 완료 |
| 대안 엔진 | `engines/alternatives/native-sglang.md` | SGLang ≥0.5.9, RadixAttention, 5×15K, sm_120 fallback | 완료 |
| 대안 엔진 | `engines/alternatives/native-engines-alt.md` | TensorRT-LLM/llama.cpp/LMDeploy 비교 | 완료 |
| 양자화/커널 | `engines/alternatives/native-quant-kernels.md` | AWQ/GPTQ/FP8/NVFP4/GGUF, KV FP8, sm_120 커널 | 완료 |
| 실험 계획 | `api-plan/experiment-plan.md` | arm·matrix·지표·중단 조건·시간 예산 | 완료 |
| GPU 직렬화 | `api-plan/gpu-queue.md` | A안 잠금·상태기계·임시 compose·복구 | 완료 |
| 관측 | `api-plan/observability.md` | TTFT/ITL/VRAM/KV/queue/preempt/tool 지표 | 완료 |
| 원자료 스키마 | `api-plan/evidence-schema.md` | run별 4파일 스키마 | 완료 |
| Tool/API | `api-plan/tool-api.md` | OpenAI 표면, parser matrix, conformance probe | 완료 |
| **r3 감사** | `audit-r3/c16-audit-r3.md` | C16 잔여 모순 R1–R9와 수정 문구 | 완료 |
| **Ornith r3 실험** | `experiments/ornith-r3/bringup-ornith-r3.md`, `concurrency-ornith-r3.md`, `raw/` | 4-bit bnb bring-up, 5×15K×3, tool 프로브, prod 복구 | **5/5 PASS / D01 FAIL** |
| **IQuest r3 실험** | `experiments/iquest-r3/concurrency-iquest-r3.md`, `tool-quality-r3.md`, `raw/` | batch/util 5×15K×3, b16384 1회, tool 5/5·quality 12/12, prod 복구 | **5/5 PASS / D01 FAIL** |
| (이전) 실험 원자료 | `experiments/ornith/raw/`, `experiments/iquest/raw/` | r2 FP8 Ornith(1.00x) 및 r2 int4 IQuest(53.9s) 기록 | 참고(r3가 대체) |
| 결정/통합 | `decision/decision.md`, `decision/integration-plan.md`, `decision/options.md` | 이 조사의 결정 산출물 | 완료(D-1~D-6 갱신) |

## 2. C1~C16 매핑

판정은 `PASS`(문서·근거 충족), `PARTIAL`(일부만), `PENDING`(실행 대기), `BLOCKED`(실행 불가·원자료 없음), `FAIL`(실행했으나 기준 미달)로 구분한다.

| # | 조건 | 어디서 다루나 | 판정 | 근거·비고 |
|---|---|---|---|---|
| C1 | 범위/합격선 | `api-plan/experiment-plan.md` §2·§5, `docs/JOURNAL.md:384` | **PASS(정의)** | D01: 5동시·15,360·1,024·TTFT p95 25s. baseline 실측 TTFT도 FAIL `[파일 docs/JOURNAL.md:362]` |
| C2 | Ornith arch | `models/ornith/native-ornith-arch.md` | **PASS** | 9.41B, full 8 + linear 24, **32 KiB/token**, 5×15K KV+state 2.5836GiB `[파일:118-173]` |
| C3 | Ornith runtime | `models/ornith/native-ornith-runtime.md` | **PASS(레시피)/실측 확인** | vLLM 0.19.1 + `--quantization bitsandbytes`로 기동·5/5 확인 `[raw:experiments/ornith-r3/raw/vllm-ornith-r3-healthy.log:20,43-44]` |
| C4 | IQuest arch | `models/iquest/native-iquest-arch.md` | **PASS** | 14B 28층/5120/40Q/8KV/128K, 112KiB/token, 5×15K 8.20GiB `[파일:29,72-97]` |
| C5 | IQuest runtime | `models/iquest/native-iquest-runtime.md` | **PASS** | custom code·auto_map·PR #31575; 0.19.1에서 `compressed-tensors` int4 기동 `[raw:experiments/iquest-r3/raw/vllm-startup-r3.log:21,34,37]` |
| C6 | vLLM core | `engines/vllm/native-vllm-core.md`, `native-vllm-support.md`, `native-vllm-upgrade.md` | **PASS** | 3문서: 요청 생명주기·스케줄러·KV, 지원 버전/커널, 업그레이드·롤백 |
| C7 | vLLM support/upgrade | `api-plan/tool-api.md` §3, Ornith arch §6 | **PASS(부분)** | 0.11.0에 `qwen3_5`/`iquestcoder` 없음 `[파일 tool-api.md:108-114]`; 0.19.1에서 두 arch 인식·기동 확인 |
| C8 | alt engines | `engines/alternatives/native-sglang.md`, `native-engines-alt.md` | **PASS** | SGLang 공식 레시피, TRT/LMDeploy arch 없음 `[파일 native-engines-alt.md:10-13]` |
| C9 | quant/kernels | `engines/alternatives/native-quant-kernels.md` | **PASS** | 공식 AWQ/GPTQ/FP8 미확인, bnb NF4 in-flight 실측 7.8 GiB `[raw:experiments/ornith-r3/raw/vllm-ornith-r3-healthy.log:44]` |
| C10 | tool/API | `api-plan/tool-api.md` | **PASS(계약)** | parser matrix·probe P1–P10 `[파일:262-279]`; live는 C14에서 부분 확인 |
| C11 | experiment plan | `api-plan/experiment-plan.md`, `gpu-queue.md`, `observability.md`, `evidence-schema.md` | **PASS** | 135 runs matrix, A1–A10 중단, 4파일 원자료 |
| C12 | Ornith 5×15K 5동시 | `experiments/ornith-r3/concurrency-ornith-r3.md` | **PASS(용량)/FAIL(D01)** | 15/15, preempt 0, TTFT p95 28,212.8–28,238.5ms FAIL, free 169–187MiB FAIL `[raw:experiments/ornith-r3/raw/perf-summary.json]` |
| C13 | IQuest 5×15K 5동시 | `experiments/iquest-r3/concurrency-iquest-r3.md` | **PASS(용량)/FAIL(D01)** | 15/15, preempt 1/rep, TTFT p95 57,799.4–58,057.5ms FAIL, free 170–188MiB FAIL `[raw:experiments/iquest-r3/raw/perf-summary.json]` |
| C14 | tool_calls/quality | `experiments/ornith-r3/`, `experiments/iquest-r3/tool-quality-r3.md` | **PASS(tool·objective)/BLOCKED(semantic·baseline)** | Ornith tool 1/1 `[raw:.../ornith-r3/raw/tool-probe.json]`; IQuest tool 5/5, quality 12/12 `[raw:.../iquest-r3/raw/tool-probes-5.json]`, `[raw:.../quality-coding.json]`; baseline 401 `[raw:.../32-baseline-access.txt]` |
| C15 | decision/integration/rollback | `decision/decision.md`, `decision/integration-plan.md`, `decision/options.md` | **PASS** | 이 조사 산출물 |
| C16 | 출처/원자료/상충 0 | 이 문서 §1·§5 | **PASS** | 소유 문서 상충 0. r3 잔여 R1–R9 전건 해소(§5); 범위 밖 2건은 정본 대체 |

## 3. 모델별 16GB 용량 한눈표

**예산 기준 — 서로 다른 값이므로 섞지 않는다.**

| 기준 | 값 | 의미 |
|---|---:|---|
| 16GB 이론 총량 | 16,311MiB = 15.93GiB | `nvidia-smi` 총량 |
| util 0.90 (명목 16GiB) | 0.90 × 16GiB = 14.40GiB | `D-quant.md` 명목 예산 |
| **util 0.90 예산(실측 총량)** | 0.90 × 16,311MiB = 14,680MiB = **14.33GiB** | vLLM이 실제로 잡는 운용 예산 |
| **idle free(부하 전)** | 15,004MiB = **14.65GiB** | 16GB 카드의 부하 전 이론 가용. util 0.90 예산과 **다른 값** |
| WDDM-safe 상한 | 14.33 − (1.0~1.5) = **12.8–13.3GiB** | 데스크톱 VRAM 공유 고려 |

아래 표의 `합`은 **런타임 제외**이며, 판정은 WDDM-safe 12.8–13.3GiB와 대조한다.

| 모델 | KV/token | 5×15K KV | 4-bit weights | 합(런타임 제외) | 판정 |
|---|---:|---:|---:|---:|---|
| baseline Qwen2.5-Coder-7B AWQ | 56KiB | 4.1016GiB | 5.45GB(=5.08GiB) | **≈9.2GiB** | 현행 운용, D01 TTFT FAIL `[파일 docs/JOURNAL.md:362]` |
| Ornith-9B | 32KiB(full) + state | 2.5836GiB(KV+state) | **하한 4.38 / 현실 7.22 / 최대 ~8.0GiB** | ≈9.8GiB(7.22 기준) | **4-bit 계산상 가능**; bnb NF4 실측 로드 7.8GiB `[raw:experiments/ornith-r3/raw/vllm-ornith-r3-healthy.log:44]` |
| IQuest-7B | 56KiB | 4.1016GiB | 3.26GiB | ≈7.4GiB | **4-bit 계산상 가능**, 체크포인트·엔진 미확인, r3 미측정 |
| IQuest-14B | 112KiB | 8.2031GiB(BF16) | 6.52GiB(명목) | 14.72GiB(BF16) | **BF16 KV 계산상 불가**(14.72 > 14.33·14.65). **실측 int4+FP8 KV는 5/5 성립** |

### 3.1 계산 vs 실측 (5×15K 5동시)

| 모델/구성 | 5×15K 5동시 | 최대 동시성 | TTFT p95 | ITL p95 | free min | preempt | 원자료 |
|---|---|---|---|---|---|---|---|
| **Ornith-9B** (v0.19.1, bnb NF4, 16384, batched 8192, util 0.90, fp8 KV) | **5/5 PASS(15/15)** | vLLM 보고 **10.50x@16,384** | **28,212.8–28,238.5ms FAIL** | 87.85–88.22ms | **169–187MiB FAIL** | **0** | `experiments/ornith-r3/raw/perf-summary.json`, `vllm-ornith-r3-healthy.log:68,70,88` |
| **IQuest-14B** (v0.19.1, xhxlb int4 + FP8 KV, 16384, batched 8192, util 0.87) | **5/5 PASS(15/15)** | vLLM 보고 **4.76x@16,384**; 실측 5(상한) | **57,799.4–58,057.5ms FAIL** | 32.56–32.75ms | **170–188MiB FAIL** | **1/rep** | `experiments/iquest-r3/raw/perf-summary.json`, `vllm-startup-r3.log:48,60,61` |

## 4. A안 불변 조건

1. 한 번에 한 모델만 GPU에 올린다. Ornith와 IQuest를 동시에 상주시키지 않는다.
2. vLLM 컨테이너는 0개 또는 1개다. 2개가 보이면 측정을 중단한다 `[파일 api-plan/gpu-queue.md:12-21]`.
3. `infra/docker-compose.yml`, `infra/.env`, `infra/litellm/config.yaml`을 수정하지 않는다. 실험은 임시 project/compose로만 한다.
4. 모델 교체는 컨테이너 교체다. 같은 컨테이너에서 모델만 바꾸지 않는다.
5. 실험 포트는 `127.0.0.1`만 쓴다. 모델군별 localhost 포트 1개: **Ornith 18001(r2)/18003(r3), IQuest 18002(r2)/18004(r3)** `[raw:experiments/ornith-r3/raw/vllm-ornith-r3-healthy.log:20]`, `[raw:experiments/iquest-r3/raw/10-compose-up-r3.log]`.
6. 비밀값을 읽거나 출력하지 않는다. 실험 서버는 localhost 전용·API key 없이 띄운다.
7. 각 run은 `command.json`/`metrics.json`/`vllm.log`/`nvidia-smi.csv`를 남긴다 `[파일 experiment-plan.md:228-235]`. r3는 perf JSON·`nvidia-smi-c*.csv`·`metrics-c*.json`·`vllm-*.log`로 기록했다.

## 5. 상충·공백 등록부 (r3 감사 R1–R9 해소)

`audit-r3/c16-audit-r3.md`가 확정한 R1–R9를 이번 task에서 다음과 같이 정리했다. **소유 문서(README, `decision/**`) 내 미해결 상충은 0이다.**

| # | 상충 | 정정 | 상태 |
|---|---|---|---|
| R1 | `integration-plan.md` §4 규칙 3이 raw compose parser를 구(舊) 값으로 서술 | raw compose `:28-29`는 **`qwen3_xml`**로 확인. 문구를 해소로 정정 | **해소** |
| R2 | `integration-plan.md` §10 항목 3이 parser·포트를 "수정 필요"로 서술 | parser `qwen3_xml`, publish `127.0.0.1:18001:8000`(localhost 전용). 컨테이너 내부 `--host 0.0.0.0`은 호스트 노출 아님. "추가 수정 불필요"로 정정 | **해소** |
| R3 | weights `8.0` vs `7.22` 표기 | 정본을 **하한 4.38 / 현실 7.22 / 최대 ~8.0 GiB** 3단으로 통일. `native-ornith-arch.md:195,198,199`와 일치하며 `runtime.md:52`의 `7.22 (범위 4.38–8.0)`과 의미 충돌 없음 | **해소(3단 표기)** |
| R4 | 실험 포트 `18001` 단일 vs `18001/18002` | **Ornith 18001, IQuest 18002**(r3 실측 18003/18004). §4.5와 `integration-plan.md` §1 규칙 4·§4 profile 동기화 | **해소** |
| R5 | C12/C13 원자료 "없음·전체 BLOCKED" | 원자료 존재: Ornith r3 5/5, IQuest r3 5/5. C12/C13 = **PASS(용량)/FAIL(D01)**. `integration-plan.md` §10 항목 4 정정 | **해소** |
| R6 | baseline 모델명 `Qwen2.5-7B` vs `Qwen2.5-Coder-7B` | 정본은 **`Qwen2.5-Coder-7B-Instruct-AWQ`**(`infra/docker-compose.yml:24`, `native-sglang.md:108`). `native-sglang.md:21`은 오기이며 KV 56KiB 동일 → 결론 영향 0. 원 파일은 쓰기 범위 밖이라 정본 명시로 무효화 | **해소(정본 대체)** |
| R7 | 임시 compose 경로 `ornith-iquest/w5` vs 실제 | 실제: `.opencode/state/ornith-iquest-r3/w1/compose-exp-ornith-r3.yml`, `.../w2/compose-exp-iquest-r3*.yml`(이전 r2는 `ornith-iquest-r2/w{2,3}`). `integration-plan.md` §4·§5.2–5.3 정정 | **해소** |
| R8 | raw compose `--quantization fp8` vs "Ornith 4-bit" 전제 | r3 실험은 `--quantization bitsandbytes`(in-flight NF4)로 수행 `[raw:experiments/ornith-r3/raw/vllm-ornith-r3-healthy.log:20,43]`. raw compose는 r2 기록이며 r3 정본과 분리 표기 | **해소(분리)** |
| R9 | C16 PASS 주장 vs 잔여 | 소유 문서 기준 C16 **PASS**(상충 0)로 유지. 범위 밖 2건(R3 원문, R6 원문)은 정본 대체로 의미 충돌 제거 | **해소** |

### 5.1 참고 표기

| # | 사항 | 근거 | 처리 |
|---|---|---|---|
| K3 | `native-sglang.md:21`의 baseline 명 `Qwen2.5-7B` | 같은 파일 `:108`은 `Qwen2.5-Coder-7B`로 정확 | 오기. 원 파일은 타 task 소관, 결론 영향 0 |
| N2 | 이전 실험 문서의 raw 줄번호 드리프트 | r2 로그 인용 줄번호가 현재 파일과 어긋남 | 이 문서는 **현재 확인한 줄번호**로 인용. 원 문서는 쓰기 범위 밖 |
| N4 | C14 의미론적 품질·baseline 비교 | 401 + 비밀값 열람 금지 | **BLOCKED**. `quality-coding.json`에 프롬프트·응답 보존 |

## 6. Ornith-9B 4-bit 실험 결과 (r3, w1) — 5/5 PASS, D01 FAIL

- 구성: `vllm/vllm-openai:v0.19.1` + Ornith-1.0-9B, `--quantization bitsandbytes`(in-flight NF4), `--max-model-len 16384`, `--max-num-seqs 5`, `--max-num-batched-tokens 8192`, `--gpu-memory-utilization 0.90`, `--kv-cache-dtype fp8`, prefix caching, `qwen3_xml`/`qwen3`, `127.0.0.1:18003`.
- 4-bit 적용 근거: 로그 `Loading weights with BitsAndBytes quantization` `[raw:experiments/ornith-r3/raw/vllm-ornith-r3-healthy.log:43]`, `load_format=bitsandbytes` `[raw:...:30]`, 모델 로드 **7.8 GiB** `[raw:...:44]`.
- KV: **3.74 GiB / 60,192 tokens / 10.50x@16,384** `[raw:...:68,70,88]`. healthy t=172s `[raw:experiments/ornith-r3/raw/health-poll-ornith-r3.log]`.
- tool_calls: 단일 프로브 `read_file`, `finish=tool_calls`, args JSON 유효 `[raw:experiments/ornith-r3/raw/tool-probe.json]`.

| 5동시 run | 성공 | TTFT p95 (ms) | ITL p95 (ms) | tok/s(wall) | KV max | waiting max | preempt | free min (MiB) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| r1 | 5/5 | 28,238.5 | 88.22 | 33.96 | 0.40 | 4 | 0 | 169 |
| r2 | 5/5 | 28,216.5 | 88.15 | 35.94 | 0.40 | 4 | 0 | 187 |
| r3 | 5/5 | 28,212.8 | 87.85 | 33.55 | 0.40 | 4 | 0 | 187 |

- `[raw:experiments/ornith-r3/raw/perf-summary.json]`. 1스트림 참고: TTFT 5,868–6,227ms, ITL p95 18.1ms.
- **한계**: `max_tokens=1024` 상한이었으나 모델이 조기 `stop`해 실제 완료는 440–904 tok/stream. 출력 p95 1,024 강제 측정은 아니다.
- 지시 #276 추가 1회(batched 16384/util 0.87): 5/5이나 TTFT p95 ~100s, free 57–75MiB → 실패, 최종 구성 아님 `[raw:experiments/ornith-r3/raw/d276/perf-c5-r1..r3.json]`.

## 7. IQuest-14B batch/util 실험 결과 (r3, w2) — 5/5 PASS, D01 FAIL

- 구성(정본): `vllm/vllm-openai:v0.19.1` + `xhxlb/IQuest-Coder-V1-14B-Instruct-int4`(compressed-tensors W4A16, 디스크 9.7 GB), `--max-model-len 16384 --max-num-seqs 5 --max-num-batched-tokens 8192 --gpu-memory-utilization 0.87 --quantization compressed-tensors --kv-cache-dtype fp8 --enable-prefix-caching --enable-auto-tool-choice --tool-call-parser qwen3_coder`, `127.0.0.1:18004`.
- 기동: healthy t=81s, `/health=200` `[raw:experiments/iquest-r3/raw/health-poll-r3.log:9]`; model load 8.1 GiB, KV 4.17 GiB/78,048 tok/4.76x `[raw:experiments/iquest-r3/raw/vllm-startup-r3.log:37,48,60,61]`, attention `FLASHINFER` `[raw:...:35]`.
- baseline 비교: 18000·14000 `/v1/models` 모두 **401** `[raw:experiments/iquest-r3/raw/32-baseline-access.txt]` → 비밀값 열람 금지로 **BLOCKED**.

| 5동시 run | 성공 | prompt(usage) | completion | TTFT p95 (ms) | ITL p95 (ms) | tok/s(wall) | KV max | waiting | preempt(누적) | free min (MiB) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| r1 | 5/5 | 15,337 | 5,120 | 58,057.5 | 32.75 | 46.80 | 0.9996 | 3 | 1 | 170 |
| r2 | 5/5 | 15,335 | 5,100 | 57,829.4 | 32.56 | 46.95 | 1.0000 | 3 | 2 | 188 |
| r3 | 5/5 | 15,335 | 5,053 | 57,799.4 | 32.70 | 46.97 | 1.0000 | 3 | 3 | 170 |

- `[raw:experiments/iquest-r3/raw/perf-summary.json]`. 정합성 `계산`: 5×(15,335+1,024)=81,795 > 78,048 토큰(4.8% 초과) → 매 rep preempt 1회.
- **D01 대조**: 동시성 5 PASS, 프롬프트 15,335–15,337(PASS 근사, −0.15%), 출력 1,024 PASS, 성공률 15/15 PASS, **TTFT p95 57.8–58.1s FAIL(2.31–2.32×)**, **free 170–188MiB FAIL**.
- batched 16384 1회: 5/5이나 TTFT p95 **207,462.5ms**, KV 0.9805, running max 3/waiting 2, free min 58MiB, preempt 0 → **불리** `[raw:experiments/iquest-r3/raw/b16384/perf-c5-r1.json]`, `[raw:.../b16384/vllm-startup-b16384.log:48,50,51]`.
- **tool/품질**: tool 5/5(`ok_count=5/5`, 각 `finish_reason=tool_calls`, args 유효 JSON) `[raw:experiments/iquest-r3/raw/tool-probes-5.json]`; coding objective check **12/12** `[raw:experiments/iquest-r3/raw/quality-coding.json]`. 의미론적 정확도·난이도·baseline 우열은 **미확인**. multi-turn tool roundtrip·streaming `delta.tool_calls`·`parallel_tool_calls`는 **미시험**.
- 1차 시도(프롬프트 counted 15,352): chat template 오버헤드로 `16,385 > 16,384` → 5/5 HTTP 400. counted 15,306으로 낮춰 재측정 `[raw:experiments/iquest-r3/raw/concurrency-iquest-r3.md:89]`; D01 대비 0.15% 가벼워 TTFT FAIL은 보수적.

## 8. 프로덕션 복구 (healthy 확인)

- **Ornith r3 cycle**: teardown `09:21:44` → `docker start local-llm-vllm` → `09:22:17` **healthy t=30s**/`/health=200` `[raw:experiments/ornith-r3/raw/health-poll-prod-r3.log:1-4]`; 최종 `09:22:47` `Up 56 seconds (healthy)`, 15,136/915 MiB `[raw:experiments/ornith-r3/raw/restore-vllm-r3.log]`.
- **IQuest r3 cycle 1**: `10:03:29` teardown+start → `10:04:05` healthy t=30s, `/health=200`, 15,109/942 MiB `[raw:experiments/iquest-r3/raw/31-prod-final.txt:3-11]`, `[raw:.../prod-restore-health-r3.log]`.
- **IQuest r3 cycle 2 (b16384)**: `10:13:07` teardown+start → `10:13:27` healthy t=20s, `/health=200` `[raw:experiments/iquest-r3/raw/prod-restore-health-r3b.log:3-4]`; 최종 `10:14:00` `Up 51 seconds (healthy)`, 15,094/957 MiB `[raw:experiments/iquest-r3/raw/41-prod-final-r3b.txt:3-9]`.
- 현재 running vLLM은 **프로덕션 1개뿐**이며 IQuest 다운로더는 Exited(0) `[raw:experiments/iquest-r3/raw/41-prod-final-r3b.txt:1-20]`.
- `infra/docker-compose.yml`·`infra/.env`는 수정하지 않았다. 실험은 `.opencode/state/ornith-iquest-r3/w{1,2}/`의 임시 compose + `-p ornith-r3`/`-p iquest-r3`로만 했다. `docker stop`/`docker start`만 사용.
- A안(동시 vLLM ≤1) 준수: 두 cycle 모두 stop→up→down→start 순서로 전이했고, 실험 중 running vLLM은 항상 0 또는 1개였다 `[raw:experiments/ornith-r3/raw/bringup-ornith-r3.md §2]`, `[raw:experiments/iquest-r3/raw/concurrency-iquest-r3.md §2]`.

## 9. D01 최종 판정

D01 = 5동시, 프롬프트 p95 15,360, 출력 p95 1,024, TTFT p95 ≤25,000ms, free ≥1GiB.

| 모델 | 동시성 | 프롬프트 | 출력 | 성공률 | TTFT p95 | free | preempt | **D01** |
|---|---|---|---|---|---|---|---|---|
| Ornith-9B 4-bit(bnb) | 5 PASS | 15,346–15,348 PASS | 상한 1,024(실제 440–904) | 15/15 PASS | **28.2s FAIL** | **169–187MiB FAIL** | 0 | **FAIL** |
| IQuest-14B int4 | 5 PASS | 15,335–15,337 PASS(근사) | 1,024 PASS | 15/15 PASS | **57.8–58.1s FAIL** | **170–188MiB FAIL** | 1/rep | **FAIL** |
| baseline Coder-7B AWQ | 5 PASS | (기존) | (기존) | 15/15 | **28.7s FAIL** | 3,480MiB(util0.70) | — | **FAIL** |

- **어떤 모델도 D01을 통과하지 못했다.** 병목은 KV 용량이 아니라 **prefill 처리량(~1,530 tok/s)** 과 WDDM 환경의 free 여유다 `[raw:experiments/iquest-r3/raw/vllm-run-r3.log]`, `[raw:experiments/ornith-r3/raw/perf-summary.json]`.

## 10. 다음 단계

1. **D01 TTFT**: 두 모델 모두 FAIL. prefill 병목(~1,530 tok/s)을 2.3× 개선하거나, 더 강한 GPU/더 작은 모델/엔진 병렬화가 필요하다. batch/util 튜닝만으로는 도달 불가(IQuest b16384 207s로 악화).
2. **free ≥1GiB**: util 0.87/0.90에서 부하 중 170–188MiB. 데스크톱 VRAM 회수 또는 util 하향이 필요하나 KV pool이 줄어 TTFT가 악화되는 트레이드오프.
3. **C14 semantic/baseline**: API key 사용이 허가되면 동일 12개 프롬프트로 baseline을 측정해 우열을 판정한다. 현재는 BLOCKED.
4. **IQuest-7B**: r3에서도 14B만 측정. 7B는 별도 run 필요.
5. **Ornith 품질**: bnb NF4 정확도 손실은 미측정. 공식/검증 4-bit 체크포인트가 확인되면 재측정.
