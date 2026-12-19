# 옵션 분석 — 24GB GPU, GPU 2장, FP8 KV, context 축소, 엔진 업그레이드 비용

- 작성: 2026-12-04 (KST), task w7
- 기준: `decision/decision.md`의 D-5(IQuest-14B D01 NO-GO)와 D-3/D-4(엔진·체크포인트 조건부).
- 모든 용량은 **계산**이며, 실제 성립은 기동 로그 `GPU KV cache size`와 `nvidia-smi`로 확정한다. `미확인`은 근거 없음.

## 0. 한눈 요약

| 옵션 | 해결하는 것 | 해결하지 못하는 것 | 비용 | 리스크 | 판정 |
|---|---|---|---|---|---|
| 24GB GPU 1장 | 14B 5×15K, Ornith/7B 5×32K 여유 | 엔진 arch, 4-bit 체크포인트, TTFT | GPU 구매·전원/케이스 | 중 | **가장 확실한 용량 해법** |
| GPU 2장 (TP=2) | 모델 1개를 2장에 분할해 KV·weights 분산 | 엔진/체크포인트, WSL2 TP 안정성 | GPU 1장 추가 | **높음** | 조건부 |
| GPU 2장 (모델 1개/장) | 두 모델 동시 상주 | 16GB/모델 용량 한계, A안 위반 | GPU 1장 추가 | 중 | **비권장** |
| FP8 KV | KV 절반: 14B 5×15K 가능 | 지연 개선, 품질 보증, hybrid 미확인 | 낮음 | 중~높음(품질) | **품질 게이트 후 조건부** |
| context 축소 | 14B 3~4동시/8K 적재 | D01 15,360 요구 | 낮음 | **제품 요구 변경** | 사용자 결정 필요 |
| 엔진 업그레이드 | Ornith/IQuest 로드 자체 | 4-bit/용량/TTFT | 중~높음 | 중 | **선행 필수** |

## 1. 24GB GPU 1장

### 1.1 전제

- 24GB class GPU를 가정한다(예: 24,576MiB). util 0.90 ≈ 22.1GiB, WDDM 여유 1–1.5GiB를 빼면 실사용 상한 ≈ **20.6–21.1GiB** `계산`.
- 16GB 비교 기준은 서로 다르다: util 0.90 실측 **14.33GiB**, idle free **14.65GiB**, WDDM-safe **12.8–13.3GiB**. 아래 24GB 판정은 20.6–21.1GiB 기준이다.
- 드라이버/CUDA/WSL2는 그대로 쓴다고 가정한다. 실제 호환성은 **미확인**.

### 1.2 용량 계산

| 모델/조건 | KV | weights | overhead | 합 | 20.6–21.1GiB 판정 |
|---|---:|---:|---:|---:|---|
| IQuest-14B 5×15K BF16 | 8.20GiB | 6.52GiB | 1.0–1.5 | 15.7–16.2GiB | **가능** |
| IQuest-14B 5×32K BF16 | 17.50GiB | 6.52GiB | 1.0–1.5 | 25.0–25.5GiB | **불가** |
| IQuest-14B 5×32K FP8 KV | 8.75GiB | 6.52GiB | 1.0–1.5 | 16.3–16.8GiB | **가능** |
| IQuest-7B 5×32K BF16 | 8.75GiB | 3.26GiB | 1.0–1.5 | 13.0–13.5GiB | **가능** |
| Ornith-9B 5×32K | 5.24GiB | 7.22GiB | 1.0–1.5 | 13.5–14.0GiB | **가능(16GB에서도 경계)** |
| baseline 5×32K AWQ | 8.81GiB | 5.45GB | 1.0–1.5 | ≈15.0GiB | **가능** |

근거: 14B KV `[파일 models/iquest/native-iquest-arch.md:83-88]`, 14B weights `[파일 arch:101-104]`, 7B KV/weights `[파일 engines/alternatives/native-quant-kernels.md:70-90]`, Ornith KV/weights `[파일 models/ornith/native-ornith-arch.md:154-207]`, baseline `[파일 docs/research/2026-12-bottleneck/D-quant.md:40-44]`.

### 1.3 평가

- **장점**: IQuest-14B 5×15K를 BF16 KV로, Ornith/7B 5×32K를 여유 있게 수용한다. FP8 KV 품질 게이트 없이 D01 용량 조건을 만족할 수 있는 유일한 단일 GPU 옵션이다.
- **단점**: 구매 비용·전원·케이스·냉각. **엔진 arch와 4-bit 체크포인트 문제는 그대로**다. baseline TTFT 28.7s도 그대로다.
- **판정**: 용량 병목에는 가장 확실. 그러나 "사면 Ornith/IQuest가 된다"는 뜻이 아니다.

## 2. GPU 2장

### 2.1 TP=2 (모델 1개를 2장에 분할)

- KV와 weights가 두 GPU에 샤딩된다고 가정하면 GPU당 필요량은 대략 절반이다.
- IQuest-14B 5×15K: GPU당 4.10GiB KV + 3.26GiB weights + 1.0–1.5 overhead ≈ **8.4–8.9GiB** → 16GB에 여유.
- IQuest-14B 5×32K: GPU당 8.75 + 3.26 + 1.5 ≈ **13.5GiB** → 16GB 경계, 24GB면 여유.
- **리스크**: WSL2에서 SGLang TP=2가 CUDA multicast 부재로 SIGFPE를 낸 사례가 있다 `[파일 engines/alternatives/native-sglang.md:139]`. vLLM TP 경로는 이 환경에서 검증 기록이 **미확인**이다. 또한 TP는 prefill/decode 동기화 비용을 추가한다.
- **비용**: GPU 1장 추가 + 전원. 소프트웨어 비용은 엔진 검증.
- **판정**: 용량은 해결되지만 안정성 검증 비용이 크다. 24GB 1장보다 리스크가 높다.

### 2.2 모델 1개/GPU (동시 상주)

- Ornith와 IQuest를 각각 다른 GPU에 올려 동시에 쓸 수 있다.
- 그러나 **A안(한 번에 한 모델) 위반**이고, 각 모델은 여전히 16GB 한계다. IQuest-14B 5×15K는 한 GPU에서 그대로 불가하다.
- 라우팅(LiteLLM 2백엔드), KV/큐 분리, 장애 격리 정책이 추가로 필요하다.
- **판정**: 이 task의 목표(단일 모델 5동시 검증)에는 **비권장**. 별도 제품 결정 사항이다.

## 3. FP8 KV

### 3.1 효과

KV를 정확히 절반으로 줄인다.

| 모델 | 5×15K BF16 | 5×15K FP8 |
|---|---:|---:|
| baseline / IQuest-7B | 4.1016GiB | 2.0508GiB |
| IQuest-14B | 8.2031GiB | 4.1016GiB |
| Ornith full KV | 2.3438GiB | 1.1719GiB (state 0.2399는 별도) |

근거: `[파일 native-quant-kernels.md:70-76]`, `[파일 models/ornith/native-ornith-arch.md:160-171]`.

- IQuest-14B 5×15K: 4.10 + 6.52 + 1.0–1.5 = **11.6–12.1GiB** → 16GB에서 가능.
- baseline 5×32K: KV 4.40GiB + 5.45GB → 여유가 크게 늘어난다.

### 3.2 한계

1. **지연 개선이 아니라 용량 수단**이다. vLLM 문서가 "no latency improvements"라고 명시한다 `[파일 native-quant-kernels.md:14]`.
2. **per-tensor scale**이라 레이어별 편차를 반영하지 못한다. 보정된 scale이 없으면 정확도 리스크가 크다 `[파일 native-quant-kernels.md:79]`.
3. repo에 FP8 KV 품질 붕괴 이력이 있다 `[파일 models/iquest/native-iquest-runtime.md:161]`. 동일 프롬프트셋 품질 비교가 선행되어야 한다.
4. sm_120 + 비-MLA는 Triton attention 경로다 `[파일 native-quant-kernels.md:29]`. Ornith hybrid KV에 FP8을 적용하는 경로는 **미확인**이다.
5. MLA 모델은 FP8 KV가 `NotImplementedError`다 `[파일 native-quant-kernels.md:31]`. 두 모델은 비-MLA라 해당 없음.

### 3.3 판정

- **가장 싼 용량 옵션**이지만, "품질 게이트 통과"가 조건이다. 성능 개선으로 기대하지 않는다.

## 4. Context 축소

### 4.1 IQuest-14B 대안표

| 조건 | KV | +weights 6.52 | +overhead 1.0–1.5 | 16GB 판정 |
|---|---:|---:|---:|---|
| 5×15K BF16 | 8.20 | 14.72 | 15.7–16.2 | **불가/경계 초과** |
| 4×15K BF16 | 6.72 | 13.24 | 14.2–14.7 | **경계** |
| 3×15K BF16 | 5.04 | 11.56 | 12.6–13.1 | **가능** |
| 5×8K BF16 | 4.48 | 11.00 | 12.0–12.5 | **가능** |
| 5×15K FP8 | 4.10 | 10.62 | 11.6–12.1 | **가능** |

근거: `[파일 models/iquest/native-iquest-runtime.md:151-158]`.

- IQuest-7B 5×8K: 2.19 + 3.26 + 1.5 ≈ 6.95GiB → 여유.
- Ornith 5×8K: 1.17 + 0.24 + 7.22 + 1.5 ≈ 10.1GiB → 여유.

### 4.2 평가

- **비용 0**(설정 변경만). 가장 빠른 실험 경로다.
- 그러나 D01은 `프롬프트 p95 15,360`을 고정한다 `[파일 docs/JOURNAL.md:384]`. 8K/3동시는 **D01 위반**이다. AGENTS.md 범위 규칙은 임계를 임의로 낮추지 말고 사용자에게 올리라고 요구한다.
- **판정**: 기술 실험으로는 즉시 가능. 제품 요구로 채택하려면 **사용자 결정**이 필요하다.

## 5. 엔진 업그레이드 비용

| 엔진 | 필요한 작업 | 비용 | 리스크 | 판정 |
|---|---|---|---|---|
| **vLLM ≥0.19.1** (Ornith) | 이미지 pin, pull, baseline 회귀(A/B), driver/CUDA 확인, rollback 태그 | **중** | 중: 0.11→0.19 커널·APC 변화, 기동 인자 변경 | **1순위** |
| **vLLM `fe86be6` 이후** (IQuest) | 포함 태그 확인, custom code, Transformers 정합, 4-bit 경로 | **중~높음** | 중~높음: custom arch 양자화 미확인 | **1순위(7B)** |
| **SGLang ≥0.5.9** | CUDA 13, FlashInfer/Triton, 별도 이미지, parser 차이(`qwen3_coder`) | **높음** | 높음: sm_120 공식 보증 없음, WSL2 TP 이슈 | 대안 |
| **TensorRT-LLM** | Ornith/IQuest arch 자체 구현(`Adding a New Model`) | **매우 높음** | 높음: 모델 미지원, Windows 불가 | **비권장** |
| **LMDeploy** | arch 구현 + tool parser 추가, KV quant sm_120 없음 | **높음** | 높음: 두 모델 미지원 | **비권장** |
| **llama.cpp + Ornith GGUF** | 공식 바이너리 + GGUF, tool template 검증 | **낮음** | 중: tool call generic handler, hybrid KV 미측정 | **스모크 후보** |

근거: vLLM 버전 `[파일 models/ornith/native-ornith-arch.md:271-277]`, IQuest PR `[파일 models/iquest/native-iquest-runtime.md:85-87]`, SGLang `[파일 engines/alternatives/native-sglang.md:130-139]`, TRT/LMDeploy `[파일 engines/alternatives/native-engines-alt.md:10-13,174-184]`, llama.cpp `[파일 native-engines-alt.md:70-109]`.

### 5.1 왜 엔진이 선행 조건인가

- vLLM 0.11.0에는 `qwen3_5`/`iquestcoder`가 없다 `[파일 api-plan/tool-api.md:108-114]`. 엔진 없이는 4-bit고 뭐고 로드 자체가 안 된다.
- w6이 0.19.1 이미지 pull에 성공했지만, 원자료가 아직 없다. pull 성공은 로드 성공이 아니다.

## 6. 조합 권고

| 목표 | 최소 비용 경로 | 견고한 경로 | 하지 말 것 |
|---|---|---|---|
| Ornith 5×15K 검증 | vLLM 0.19.1 + 4-bit + 현 16GB | 24GB + 4-bit | TRT-LLM 이식 |
| IQuest-7B 5×15K 검증 | vLLM `fe86be6`+ + 4-bit + 현 16GB | 24GB + 4-bit | LMDeploy 이식 |
| IQuest-14B 5×15K | FP8 KV + 품질 게이트 + 현 16GB | 24GB + BF16 KV | 16GB BF16 KV 5동시 |
| 5×32K 전 모델 | 모델별 24GB 또는 TP=2 | 24GB + FP8(14B) | 16GB 단일 GPU |
| D01 TTFT 개선 | 엔진/스케줄링/prefill 튜닝(별도 작업) | — | 모델 교체로 자동 해결 기대 |

## 7. 결정 트리거

1. **24GB GPU 예산이 승인되면** → IQuest-14B 5×15K BF16 실험을 1순위로.
2. **FP8 KV 품질 비교가 통과하면** → 16GB에서 14B 5×15K 재시도.
3. **TP=2 안정성이 검증되면** → 14B 5×32K까지 후보.
4. **D01 context를 낮추는 제품 결정이 나면** → 3~4동시/8K 즉시 실험.
5. **어느 경우든 엔진 업그레이드 없이는 시작할 수 없다.**

## 8. 출처

- `[파일] docs/JOURNAL.md:362,384`
- `[파일] docs/research/2026-12-bottleneck/D-quant.md:40-44`
- `[파일] docs/research/2026-12-ornith-iquest/models/ornith/native-ornith-arch.md:154-207,271-291`
- `[파일] docs/research/2026-12-ornith-iquest/models/ornith/native-ornith-runtime.md:199-213`
- `[파일] docs/research/2026-12-ornith-iquest/models/iquest/native-iquest-arch.md:83-104`
- `[파일] docs/research/2026-12-ornith-iquest/models/iquest/native-iquest-runtime.md:85-87,151-161`
- `[파일] docs/research/2026-12-ornith-iquest/engines/alternatives/native-quant-kernels.md:14,29-31,70-90`
- `[파일] docs/research/2026-12-ornith-iquest/engines/alternatives/native-sglang.md:130-139`
- `[파일] docs/research/2026-12-ornith-iquest/engines/alternatives/native-engines-alt.md:10-13,70-109,174-184`
- `[파일] docs/research/2026-12-ornith-iquest/api-plan/tool-api.md:108-114`
