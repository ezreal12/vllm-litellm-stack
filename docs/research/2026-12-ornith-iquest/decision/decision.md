# 결정 기록 — Ornith / IQuest 도입 여부와 최대 동시성

- 최초 작성: 2026-12-04 (KST), task w7, run `run_inst_af82cb368efc40538611_65`
- 갱신: 2026-12-04 (KST), task **w4**, run `run_inst_af82cb368efc40538611_67` — r3 감사 + Ornith r3·IQuest r3 실험 원자료 반영(최종).
- 입력: `experiments/ornith-r3/`, `experiments/iquest-r3/`, `audit-r3/c16-audit-r3.md`, 이전 r2 원자료.
- 결정 권한: 이 문서는 연구·검증 결과를 종합한 **권고 결정**이다. 프로덕션 변경은 별도 승인 없이 하지 않는다.
- 표기: `[raw:경로:줄]`=이 턴에 읽은 원자료, `[파일:줄]`=문서, `계산`=산술, `미확인`=근거 없음, `BLOCKED`=제약으로 실행 불가.

## 0. 결정 요약

| 결정 | 내용 | 상태 |
|---|---|---|
| **D-1 실험 형태** | **A안 고정**: 한 번에 한 모델만 GPU에 올리고, vLLM 컨테이너 0/1개, 종료 후 `docker ps`+`nvidia-smi`로 VRAM 반환 확인 | **확정** |
| **D-2 오늘의 프로덕션** | `local-7b`(Qwen2.5-Coder-7B-Instruct-AWQ, vLLM 0.11.0) 유지. Ornith/IQuest로 교체하지 않는다 | **확정** |
| **D-3 Ornith-9B** | r3에서 **4-bit(bnb NF4) 5×15K 5/5 용량 성공**. 그러나 TTFT p95 28.2s·free 169–187MiB로 **D01 FAIL** → **NO-GO(D01)** | **NO-GO today / D01 FAIL** |
| **D-4 IQuest-7B** | r3에서도 14B만 측정. 7B는 별도 run 필요 | **NO-GO today / 미측정** |
| **D-5 IQuest-14B** | int4+FP8 KV로 **5×15K 5/5 용량 성공**, 그러나 batch/util 재시도에서도 TTFT p95 57.8–58.1s·free 170–188MiB로 **D01 FAIL** → **조건부 GO(용량) / D01 NO-GO** | **조건부 GO(용량) / D01 NO-GO** |
| **D-6 실험 판정** | C12=**PASS(용량)/FAIL(D01)**, C13=**PASS(용량)/FAIL(D01)**, C14=**PASS(tool·objective)/BLOCKED(semantic·baseline)**, C16=**PASS** | **원자료 기준** |

## 1. 왜 A안인가

- 16GB 단일 GPU에서 두 모델을 동시에 상주시키면 KV·가중치가 겹쳐 OOM 또는 preempt가 발생한다. baseline만 해도 5×32K AWQ가 14.26GB로 util 0.90 예산 14.4GB에 "간신히" 들어간다 `[파일 docs/research/2026-12-bottleneck/D-quant.md:40-44]`.
- 모델 스왑은 컨테이너 교체로 하고, 스왑 사이에 free를 확인해야 이전 모델의 VRAM 누수가 다음 측정을 오염시키지 않는다 `[파일 api-plan/gpu-queue.md:38-42]`.
- 프로덕션 파일을 건드리지 않는 임시 compose/project 분리가 전제다 `[파일 api-plan/gpu-queue.md:12-21]`. r3 두 실험 모두 임시 `-p ornith-r3`/`-p iquest-r3`로만 했고 `infra/`는 수정하지 않았다.

## 2. 모델별 5동시 가능/불가

**예산 기준 — 값이 서로 다르므로 섞지 않는다.**

| 기준 | 값 | 의미 |
|---|---:|---|
| 16GB 이론 총량 | 16,311MiB = 15.93GiB | `nvidia-smi` 총량 |
| util 0.90 (명목 16GiB) | 14.40GiB | `D-quant.md` 명목 예산 |
| **util 0.90 예산(실측 총량)** | 0.90 × 16,311 = 14,680MiB = **14.33GiB** | vLLM이 실제로 잡는 운용 예산 |
| **idle free(부하 전)** | 15,004MiB = **14.65GiB** | 16GB 카드의 부하 전 이론 가용. util 0.90 예산과 **다른 값** |
| WDDM-safe 상한 | **12.8–13.3GiB** | 14.33 − (1.0~1.5) |

### 2.1 baseline — Qwen2.5-Coder-7B-Instruct-AWQ

| 항목 | 값 | 근거 |
|---|---|---|
| KV/token | 56KiB (57,344B) | `[파일 docs/research/16gb-agents/B02-capacity.md:88]` |
| 5×15K KV | 4.1016GiB | `계산: 57,344×76,800` |
| 5×15K 총량 | **≈9.2GiB** (KV 4.1016 + AWQ 5.45GB=5.08GiB) | `계산`, `[파일 D-quant.md:41-42]` |
| 5×15K 실측 | 성공 15/15, free 3,480MiB(util 0.70) | `[파일 docs/JOURNAL.md:362]` |
| D01 TTFT | p95 **28,698.31ms > 25,000ms FAIL** | `[파일 docs/JOURNAL.md:362,379]` |

- **5동시 가능(용량)**. "5동시가 뜬다"와 "D01을 만족한다"는 별개이며, 현재 baseline은 **뜨지만 KPI 미달**이다.

### 2.2 Ornith-1.0-9B — 4-bit 5/5 용량 성공 / D01 FAIL

| 항목 | 값 | 근거 |
|---|---|---|
| 구조 | Qwen3.5 32층 = full 8 + linear 24, 4 KV heads, head_dim 256 | `[파일 models/ornith/native-ornith-arch.md:13-23]` |
| KV/token | full **32KiB** + 시퀀스당 state 49.1MiB | `[파일 arch:118-152]` |
| 5×15K KV+state | 2.5836GiB | `[파일 arch:154-173]` |
| 4-bit weights | **하한 4.38 / 현실 7.22 / 최대 ~8.0 GiB** | `[파일 arch:195,198,199]` |
| 엔진 | vLLM 0.19.1 + `--quantization bitsandbytes`(in-flight NF4) | `[raw:experiments/ornith-r3/raw/vllm-ornith-r3-healthy.log:20,43,44]` |
| 실측 로드/KV | 모델 **7.8GiB**, KV **3.74GiB/60,192tok/10.50x** | `[raw:...:44,68,70,88]` |
| parser | vLLM `qwen3_xml` + `qwen3` reasoning | `[raw:...:20]`, `[파일 arch:280-291]` |

**r3 실측** — 구성 `16384/5/batched 8192/util 0.90/fp8 KV` `[raw:experiments/ornith-r3/raw/perf-summary.json]`:

| 5동시 run | 성공 | TTFT p95 (ms) | ITL p95 (ms) | free min (MiB) | preempt |
|---|---:|---:|---:|---:|---:|
| r1 | 5/5 | 28,238.5 | 88.22 | 169 | 0 |
| r2 | 5/5 | 28,216.5 | 88.15 | 187 | 0 |
| r3 | 5/5 | 28,212.8 | 87.85 | 187 | 0 |

- **5동시 가능? 가능(용량)**. 15/15 완료, preempt 0. 그러나 **TTFT p95 28.2s·free 169–187MiB로 D01 FAIL**.
- **출력 한계**: `max_tokens=1024` 상한, 실제 완료 440–904tok(조기 `stop`). 출력 p95 1,024 강제 측정 아님.
- **지시 #276 추가 1회**(batched 16384/util 0.87): 5/5이나 TTFT p95 ~100s, free 57–75MiB → 실패, 최종 구성 아님 `[raw:experiments/ornith-r3/raw/d276/perf-c5-r1..r3.json]`.
- **go/no-go**: **D01 기준 NO-GO**. 4-bit 용량 경로는 열렸으나 지연·free 게이트 미달.

### 2.3 IQuest-Coder-V1-7B-Instruct — 미측정

| 항목 | 값 | 근거 |
|---|---|---|
| KV/token | 56KiB (14층, 40Q/8KV, head 128) | `[파일 native-quant-kernels.md:73]` |
| 5×15K KV | 4.1016GiB | `계산` |
| 4-bit weights | 3.26GiB 명목 (BF16 13.04GiB) | `[파일 native-quant-kernels.md:86]` |
| 5×15K 총량 | 8.4–8.9GiB (런타임 1.0–1.5 포함) | `계산` |
| 엔진 | vLLM 0.11.0에 `iquestcoder` 없음. PR #31575 `fe86be6` 이후 필요 | `[파일 models/iquest/native-iquest-runtime.md:85-87]` |

- **계산상 조건부 가능**. r3는 **14B만** 측정 → **미측정**. **현재 NO-GO(미측정)**.

### 2.4 IQuest-Coder-V1-14B-Instruct — 5/5 용량 성공 / D01 FAIL

| 항목 | 계산/문서 | 실측(r3) | 근거 |
|---|---|---|---|
| KV/token | 112KiB | FP8 KV 사용 | `[파일 models/iquest/native-iquest-arch.md:72-97]` |
| 5×15K KV(BF16) | 8.2031GiB | — | `[파일 arch:83-88]` |
| weights | 6.52GiB 명목 | **int4 로드 8.1GiB** | `[raw:experiments/iquest-r3/raw/vllm-startup-r3.log:37]` |
| 5×15K 합(BF16 KV) | 14.72GiB > 14.33·14.65 | — | `계산` |
| 5×15K FP8 KV | 10.62GiB(계산) | **5/5 성공** | `[raw:experiments/iquest-r3/raw/perf-summary.json]` |
| TTFT p95 | — | **57,799.4–58,057.5ms FAIL** | 〃 |
| ITL p95 | — | 32.56–32.75ms | 〃 |
| preempt | — | **1/rep** | 〃 |
| KV 사용률 max | — | 0.9996–1.0000 | 〃 |
| free min | — | **170–188MiB < 1,024MiB** | 〃 |

- 구성: `16384/5/batched 8192/util 0.87/fp8 KV/compressed-tensors/int4` `[raw:experiments/iquest-r3/raw/vllm-startup-r3.log:21,48,60,61]`.
- **5동시 가능? 가능(용량)**. 15/15 완료. 그러나 **TTFT p95 57.8–58.1s·free 170–188MiB로 D01 FAIL**.
- **배치 튜닝 무효**: batched 16384 1회는 5/5이나 TTFT p95 **207,462.5ms**, KV 2.67GiB/49,952tok, free 58MiB로 더 나빠졌다 `[raw:experiments/iquest-r3/raw/b16384/perf-c5-r1.json]`, `[raw:.../vllm-startup-b16384.log:48,50,51]`.
- **한계**: int4는 커뮤니티 `xhxlb` 체크포인트(공식 4-bit·정확도 보증 **미확인**). 1차 시도는 template 오버헤드로 400(0/5) 후 counted 15,306으로 재측정(D01 대비 −0.15%, 보수적).
- **go/no-go**: **D01 기준 NO-GO**. "용량 성공"과 "지연/게이트 통과"를 분리 표기한다.

## 3. tool_calls / 품질 (C14)

- **Ornith**: 단일 tool 프로브 `read_file` → `finish=tool_calls`, args JSON 유효 **1/1 PASS** `[raw:experiments/ornith-r3/raw/tool-probe.json]`. 5종 세트·quality는 **미측정**.
- **IQuest**: tool 5/5 PASS(`ok_count=5/5`, 5개 도구 각 `tool_calls`+유효 JSON) `[raw:experiments/iquest-r3/raw/tool-probes-5.json]`; coding objective check **12/12 PASS** `[raw:experiments/iquest-r3/raw/quality-coding.json]`.
- **BLOCKED**: 의미론적 정확도, 난이도, baseline(Coder-7B) 우열. 프로덕션 18000·litellm 14000 모두 **401**, 비밀값 열람 금지 `[raw:experiments/iquest-r3/raw/32-baseline-access.txt]`.
- **미시험**: multi-turn `role:"tool"` roundtrip, streaming `delta.tool_calls`, `parallel_tool_calls`, `tool_choice` required/none, 오류 경로.

## 4. 병목 순위

1. **TTFT/prefill** — IQuest ~1,530 tok/s 고정 `[raw:experiments/iquest-r3/raw/vllm-run-r3.log]`, Ornith p95 28.2s, baseline 28.7s. **모델을 바꿔도 자동 해결되지 않는 공통 병목**. batch/util로 개선되지 않음(16384에서 악화).
2. **VRAM free** — util 0.87/0.90에서 부하 중 170–188MiB. WDDM 데스크톱 공유 + CUDA graph/activation이 겹친다. util 하향은 KV pool 축소로 TTFT를 악화시킨다.
3. **4-bit 체크포인트·양자화 경로** — Ornith는 bnb in-flight NF4로 성공했으나 정확도 미검증. IQuest는 커뮤니티 int4로 성공했으나 공식·품질 미확인 `[파일 native-quant-kernels.md:10-14]`.
4. **엔진 아키텍처 지원** — vLLM 0.11.0은 `qwen3_5`/`iquestcoder`를 모른다 `[파일 api-plan/tool-api.md:108-114]`. 0.19.1에서 두 arch 인식·기동 확인.
5. **Tool parser 정합** — Ornith `qwen3_xml`, IQuest `qwen3_coder`. 단일 턴은 통과, multi-turn/streaming 미시험.

## 5. Go/No-Go 게이트

| 게이트 | 통과 조건 | 현재 |
|---|---|---|
| G1 엔진 | 실험 이미지에서 arch 인식 + `/health` 200 + `/v1/models` 1개 | **Ornith·IQuest 모두 충족**(0.19.1) |
| G2 체크포인트 | 4-bit 실제 크기 확인 + 기동 로그 `quantization` 확인 | Ornith bnb NF4 7.8GiB, IQuest int4 8.1GiB 확인. 공식 4-bit·정확도 **미확인** |
| G3 용량 | 5×15K 부하 후 free ≥1,024MiB, preempt 0 | **둘 다 FAIL**: Ornith free 169–187MiB, IQuest free 170–188MiB·preempt 1/rep |
| G4 성능 | TTFT p95 ≤25,000ms, ITL p95 ≤50ms | ITL은 둘 다 PASS(87.9/32.7ms), **TTFT 둘 다 FAIL**(28.2s/57.8s); baseline도 FAIL |
| G5 Tool | P4/P5에서 tool_calls ≥1, args JSON 유효, finish_reason `tool_calls` | **단일 턴 PASS**(Ornith 1/1, IQuest 5/5); multi-turn/streaming 미시험 |

**G1만 두 모델 모두 충족한다. G3·G4를 통과하기 전에는 "5동시 가능/D01 충족"을 제품 주장으로 쓰지 않는다.**

## 6. 실험 상태와 프로덕션 복구

- **Ornith r3(w1)**: 4-bit bnb NF4 bring-up 성공(7.8GiB/KV 3.74GiB). 5×15K 15/15, TTFT p95 28.2s FAIL, free 169–187MiB FAIL → **C12 PASS(용량)/FAIL(D01)**. 프로덕션 `09:22:17 healthy(t=30s)`/`/health=200`, 최종 15,136/915MiB `[raw:experiments/ornith-r3/raw/health-poll-prod-r3.log:1-4]`, `[raw:.../restore-vllm-r3.log]`.
- **IQuest r3(w2)**: batched 8192/util 0.87 → 15/15, TTFT p95 57.8–58.1s FAIL, free 170–188MiB FAIL, preempt 1/rep → **C13 PASS(용량)/FAIL(D01)**. b16384 1회 207s로 악화. 프로덕션 cycle1 `10:04:05 healthy(t=30s)` `[raw:.../prod-restore-health-r3.log]`, cycle2 `10:13:27 healthy(t=20s)` `[raw:.../prod-restore-health-r3b.log:3-4]`, 최종 `10:14:00 Up 51s(healthy)` 15,094/957MiB `[raw:experiments/iquest-r3/raw/41-prod-final-r3b.txt:3-9]`.
- 현재 running vLLM은 프로덕션 1개뿐, 실험 컨테이너는 제거됨 `[raw:experiments/iquest-r3/raw/41-prod-final-r3b.txt:1-20]`.
- **C14**: Ornith tool 1/1, IQuest tool 5/5·quality 12/12, semantic/baseline **BLOCKED**.
- **C16**: 소유 문서(README, `decision/**`) 상충 0. `audit-r3` R1–R9 전건 해소, 범위 밖 2건은 정본 대체.
- 원자료가 없는 항목은 여전히 **미확인**이며, 이 문서는 실험 성공을 과장하지 않는다.

## 7. 이 결정을 바꾸는 조건

1. prefill 병목을 2.3× 이상 개선(TTFT p95 ≤25s)하고 free ≥1GiB를 확보하면 → D-3/D-5를 D01 GO로 승격.
2. 공식 4-bit 체크포인트가 확인되고 정확도 게이트를 통과하면 → G2 통과.
3. tool multi-turn/streaming/parallel과 semantic 품질이 통과하면 → C14의 BLOCKED을 해소.
4. baseline 키 사용이 허가되어 동일 프롬프트 비교가 가능하면 → IQuest의 제품 후보 지위 재평가.
5. 24GB GPU 또는 TP=2가 승인되면 → 14B/32K/5 경로 재평가(`options.md`).
6. IQuest-7B를 측정해 5×15K/D01을 확인하면 → D-4 갱신.

## 8. 출처

- `[파일] docs/JOURNAL.md:362,379,384`
- `[파일] docs/research/2026-12-bottleneck/D-quant.md:40-44`
- `[파일] docs/research/2026-12-ornith-iquest/models/ornith/native-ornith-arch.md:13-23,118-207,271-291`
- `[파일] docs/research/2026-12-ornith-iquest/models/iquest/native-iquest-arch.md:72-104`
- `[파일] docs/research/2026-12-ornith-iquest/models/iquest/native-iquest-runtime.md:85-87`
- `[파일] docs/research/2026-12-ornith-iquest/engines/alternatives/native-quant-kernels.md:10-14,70-90`
- `[파일] docs/research/2026-12-ornith-iquest/api-plan/tool-api.md:105-114`
- `[파일] docs/research/2026-12-ornith-iquest/api-plan/gpu-queue.md:12-21,38-42`
- `[파일] docs/research/2026-12-ornith-iquest/audit-r3/c16-audit-r3.md`
- `[raw] experiments/ornith-r3/raw/vllm-ornith-r3-healthy.log:20,30,43,44,68,70,88`
- `[raw] experiments/ornith-r3/raw/perf-summary.json`
- `[raw] experiments/ornith-r3/raw/tool-probe.json`
- `[raw] experiments/ornith-r3/raw/d276/perf-c5-r1..r3.json`
- `[raw] experiments/ornith-r3/raw/restore-vllm-r3.log`
- `[raw] experiments/ornith-r3/raw/health-poll-prod-r3.log:1-4`
- `[raw] experiments/iquest-r3/raw/vllm-startup-r3.log:21,34,35,37,48,60,61`
- `[raw] experiments/iquest-r3/raw/perf-summary.json`
- `[raw] experiments/iquest-r3/raw/b16384/perf-c5-r1.json`
- `[raw] experiments/iquest-r3/raw/b16384/vllm-startup-b16384.log:48,50,51`
- `[raw] experiments/iquest-r3/raw/tool-probes-5.json`
- `[raw] experiments/iquest-r3/raw/quality-coding.json`
- `[raw] experiments/iquest-r3/raw/32-baseline-access.txt`
- `[raw] experiments/iquest-r3/raw/41-prod-final-r3b.txt:1-20`
- `[raw] experiments/iquest-r3/raw/prod-restore-health-r3b.log:3-4`
- `[raw] experiments/iquest-r3/raw/31-prod-final.txt:3-11`
