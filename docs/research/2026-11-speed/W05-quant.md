# W05 — 모델 양자화가 속도·품질에 주는 영향

- 작성일: 2026-11-28
- 대상: AWQ(현재 사용), GPTQ, FP8(W8A8), INT4 W4A16, 3bit, GGUF Q4_K_M, SmoothQuant
- 우리 조건: vLLM 0.11.0 / Qwen/Qwen2.5-7B-Instruct-AWQ / 32k ctx / 5 slots / RTX 5060 Ti 16GB / Windows 11 + WSL2 / GPU_MEM_UTIL 0.90
- 우리 baseline: TTFT 21,300 ms(실측, CANON L-06), 단일 스트림 ≈60 tok/s(인용, CANON TP-01; 정의·조건 미표기), 5동시 합산 59.2 tok/s(미측정, CANON TP-08), 5동시 24k 합산 27.31 tok/s(실측, CANON TP-06)·2k 28.89(CANON TP-07). 구 29.6~34.9는 V11 문서 기재값
- 근거 번호: E076~E090 (15건). 1차 자료만 사용(arXiv 원문, HF model card, vLLM 공식 문서). 접근일 전부 2026-11-28.
- 표기 원칙: `측정`=우리 GPU 실측, `논문`=원 논문이 다른 하드웨어에서 보고한 값, `파생`=가중치 바이트 계산, `미확인`=근거 없음. 인용문은 원문 그대로.

## 결론 먼저

**우리 카드(16GB)·5×32k·GPU_MEM_UTIL 0.90 조건에서는 AWQ(W4A16)를 유지하는 것이 유일하게 성립하는 선택이다.** 이유는 품질이 아니라 **메모리 산수**다.

- 8-bit 계열(FP8 W8A8 / INT8 W8A8 / SmoothQuant)은 가중치가 **≈8.7 GB**로 커진다(7.61B 중 비임베딩 6.53B×1B + 비양자화 임베딩 ≈2.18GB; E083/E086 파라미터 수 기반 파생). 우리 KV 캐시는 5×32,768=163,840 토큰을 담느라 **8.81 GiB**(로컬 vLLM 로그 164,880 토큰)를 이미 쓰고, AWQ 가중치 ≈5.5GB와 합치면 0.90×16GB=14.4GB 한도에 **0.2GB 여유로 겨우 들어간다**. 여기에 3.2GB를 더하면 **5×32k는 물리적으로 불가능**하다.
- 따라서 FP8/INT8의 "throughput 최대 1.6x"(E088)·"lossless"(E081)라는 매력은 **우리 슬롯·컨텍스트를 깎아야만** 얻을 수 있다. 5동시를 유지하려면 8-bit은 후보가 아니다.
- **3bit(GGUF Q3_K_M, 3.81GB, E085)** 는 가중치를 ≈1.7GB(−31%) 줄여 슬롯/컨텍스트 여유를 만들 수 있는 유일한 방향이나, 품질 수치가 문헌 간 불일치라(E077 vs E080) **미확정**이다.
- **GGUF를 vLLM에서 돌리는 것은 공식적으로 "highly experimental and under-optimized"(E090)** 이므로 속도 후보로는 부적격이다. GGUF의 강점(작은 파일)은 llama.cpp에서만 유효하다.
- **5동시(continuous batching) 워크로드의 최적 포맷은 W8A8**이라는 것이 50만 회 평가 연구의 결론(E081)이지만, 우리는 메모리 때문에 그 결론을 적용할 수 없다. **메모리가 1차 제약이면 이론적 최적 포맷은 무의미하다.**

---

## 양자화 비교 표

tok/s는 `측정/논문/파생/미확인`을 명시한다. 논문 수치는 전부 **다른 GPU·다른 하네스**에서 나온 값이며 방식 간 직접 비교가 아니다(W03와 동일 원칙). VRAM은 7.61B(E083) 기준 가중치 메모리.

| 방식 | tok/s | VRAM | 품질 delta | vLLM 지원 | AWQ 대비 | 판정 |
|---|---|---|---|---|---|---|
| **AWQ (현재)** | **60 (문서 표기, CANON TP-01 인용) / 59.2 (미측정, CANON TP-08)** | ≈5.5 GB (파생: 6.53B×0.5B + 임베딩 FP16 2.18GB) | W4A16급, "rivaling 8-bit"(E081) → ≈0~3%. 1% salient만 보호로 오차 대폭 감소(E076) | ✅ Turing+ (E087). sm_120은 표 미기재이나 **우리 baseline이 곧 실증** | 기준 1.00x | **유지 (강력)** — 유일하게 5×32k 성립 |
| **GPTQ** | 미확인(우리 GPU) / 논문 A100 3.25x·A6000 4.5x vs FP16 (E077) | ≈5.5 GB (파생, AWQ와 동급 W4A16) | 4bit "negligible accuracy degradation"(E077) → W4A16급 ≈0~3% | ✅ Turing+ (E087), Marlin Ampere+ | ≈1.0x (동급 계열, 속도차 근거 없음) | **대안** — AWQ와 사실상 동급, 굳이 교체할 근거 없음 |
| **FP8 (W8A8)** | 미확인(우리 GPU) / 논문 최대 1.6x throughput·메모리 2x(E088) | ≈8.7 GB (파생) → **+58%** | "effectively lossless across all model scales"(E081) → **≈0%** | △ 공식 "CC>8.9 (Ada, Hopper)"(E088) — **sm_120 미기재 = 미확인** | VRAM +3.2GB(불리), compute 1.6x(유리) | **탈락(우리 조건)** — 5×32k 메모리 초과 |
| **INT4 W4A16 (일반/RTN)** | 미확인(우리 GPU) / AWQ·GPTQ의 상위 scheme | ≈3.8~5.5 GB (파생) | "rivaling 8-bit"(E081) → ≈0~3% | ✅ INT4 W4A16 경로 존재(E087) | ≈1.0x (AWQ가 이 scheme의 한 구현) | **동급** — AWQ가 이미 이 계열의 우수 구현 |
| **3bit** | 미확인(우리 GPU). 대역폭 비례상 Q4보다 약간 빠를 것으로 추정하나 **미측정** | GGUF Q3_K_M **3.81 GB**(E085) → AWQ 대비 **−31%** | **미확정**: GPTQ는 3bit도 "negligible"(E077) 주장하나, 3.5만 실험 스케일링 연구는 "4-bit is almost universally optimal"(E080) → 3bit는 그 아래. 문헌 불일치 | △ vLLM은 3bit 네이티브 경로 없음 → GGUF Q3_K_M 경유만(E087/E090) | VRAM −31%(유일한 여유 확보 방향) | **조건부** — 품질 확인 전 채택 금지 |
| **GGUF Q4_K_M** | 미확인(vLLM). vLLM에서 "under-optimized"(E090) → 속도 후보 부적격 | **4.68 GB**(E085) → **−15%** | 4bit급, Qwen 공식 per-quant 수치 **미확인**(카드가 링크만 제공, E085) | △ 단일 파일만, "highly experimental"(E090) | VRAM −15%, 속도 열위(E090) | **탈락(vLLM)** — llama.cpp 전용으로만 유효 |
| **SmoothQuant (INT8 W8A8)** | 미확인(우리 GPU) / 논문 최대 1.56x·메모리 2x(E078) | ≈8.7 GB (파생) → **+58%** | "negligible loss in accuracy"(E078) ≈ INT8급 1~3%(E081) | ✅ INT8 W8A8로 적용(SmoothQuantModifier), **Blackwell 명시 지원**(E089) | VRAM +3.2GB(불리), 1.56x(유리) | **탈락(우리 조건)** — 메모리 초과, 단 sm_120 호환성은 FP8보다 확실 |
관점: 이론, 실측, 경제성

범례: `측정`=우리 환경, `논문`=원 논문 다른 HW, `파생`=바이트 계산, `미확인`=근거 없음.

### 각 방식 메모

- **AWQ**: "Protecting only 1% salient weights can greatly reduce quantization error"(E076). 활성값 분포로 salient 채널을 골라 스케일을 올리는 weight-only 4bit. 원 논문은 HF FP16 대비 "more than 3x speedup"(E076)를 TinyChat에서 보고. 우리 환경의 단일 스트림 값은 **문서 표기 60 tok/s(CANON TP-01, 인용; 조건 미표기)**이며, 16GB 카드에서 5×32k를 유지한 상태라는 점이 중요하다.
- **GPTQ**: 2차(근사 Hessian) 정보 기반 one-shot. 175B를 A100 약 4 GPU-hour에 3~4bit로, "negligible accuracy degradation", A100 3.25x·A6000 4.5x(E077). Qwen은 4bit GPTQ 공식 카드를 제공(E084). AWQ와 같은 W4A16 scheme이라 VRAM·품질이 사실상 동급 — **교체 실익 없음**.
- **FP8 W8A8**: E4M3/E5M2 8bit 부동소수, 16bit와 "effectively matching the result quality"(E079). vLLM은 "2x reduction in model memory"·"up to a 1.6x improvement in throughput"(E088), 50만 회 평가에서 "effectively lossless"(E081). **문제는 메모리**: 가중치가 2배로 커져 우리 16GB에서 5×32k와 공존 불가.
- **INT4 W4A16**: AWQ·GPTQ가 모두 이 scheme의 구현이다. 즉 "INT4 W4A16 일반"은 별도 후보라기보다 **AWQ가 이미 선택한 계열**이다(E081의 W4A16 긍정 평가가 곧 AWQ의 근거).
- **3bit**: 파일 크기 이득은 확실하다(Q3_K_M 3.81GB, E085). 그러나 품질은 **논문 간 불일치** — GPTQ는 "3 or 4 bits ... negligible"(E077), Dettmers&Zettlemoyer는 3.5만 실험으로 "4-bit is almost universally optimal"(E080). **우리 태스크(코딩/추론)에서의 3bit 품질 delta는 미확인**이며, 별도 측정 없이 채택하면 안 된다.
- **GGUF Q4_K_M**: llama.cpp 생태계의 표준 4bit. 파일 4.68GB(E085). 그러나 **vLLM의 GGUF는 "highly experimental and under-optimized"**(E090)이고 단일 파일만 지원 — vLLM 속도 후보로는 쓰면 안 된다.
- **SmoothQuant**: 활성 outlier를 가중치로 이동시켜 W8A8을 성립시키는 PTQ(E078). vLLM에서는 `SmoothQuantModifier + W8A8`로 INT8 경로에 얹는다(E089). **INT8이 Blackwell(sm_120 포함)을 명시 지원**(E089)한다는 점은 FP8보다 우리 GPU 호환성이 확실하다는 뜻이나, 역시 메모리 2배 문제로 5×32k 불가.

---

## 품질-속도 파레토 (우리 16GB·5×32k 기준)

"더 빠르지만 품질이 얼마나 떨어지는가"를 숫자로 적는다. 속도는 우리 조건에서 **유효하게 돌릴 수 있는지**를 1차 게이트로 둔다.

| 후보 | 유효 VRAM(가중치+KV 8.81GiB) | 5×32k 성립 | 속도 기대(우리 GPU) | 품질 손실 | 파레토 판정 |
|---|---|---|---|---|---|
| AWQ (W4A16) | ≈5.5 + 8.81 = **14.3 GB** | ✅ (0.2GB 여유) | 60 tok/s(CANON TP-01, 인용) | ≈0~3% | **파레토 전선(현재점)** |
| GPTQ (W4A16) | ≈5.5 + 8.81 = 14.3 GB | ✅ | AWQ 동급(미확인) | ≈0~3% | 전선 위(동급, 이동 무의미) |
| 3bit (GGUF Q3_K_M) | 3.81 + 8.81 = **12.6 GB** | ✅ (여유 +1.7GB) | 미확인(대역폭상 소폭↑ 추정) | **미확정**(E077 vs E080) | **조건부 전선 후보** — 품질 측정 시 |
| GGUF Q4_K_M (vLLM) | 4.68 + 8.81 = 13.5 GB | ✅ | vLLM에서 열위(E090) | 4bit급(미확인) | 비파레토(같은 품질 더 느림) |
| FP8 W8A8 | 8.7 + 8.81 = **17.5 GB** | ❌ 초과 | 1.6x(논문), 단 슬롯↓ 필요 | ≈0% | **비파레토(우리 조건)** |
| INT8/SmoothQuant | 8.7 + 8.81 = 17.5 GB | ❌ 초과 | 1.56x(논문), 슬롯↓ 필요 | 1~3% | 비파레토(우리 조건) |

해석:
- **품질 최고점(FP8, ≈0%)은 우리 메모리에서 도달 불가**다. 8-bit을 쓰려면 슬롯을 5→3으로 줄이거나 ctx를 32k→20k대로 낮춰야 하고, 그러면 "5동시·32k"라는 요구 자체가 깨진다.
- **같은 W4A16 안에서(AWQ↔GPTQ)는 품질·VRAM이 동급**이라 파레토 이동이 없다. 교체 비용만 발생.
- **유일한 실질 이동 후보는 3bit** — VRAM을 1.7GB 비워 슬롯을 6으로 늘리거나 KV 여유를 만들 수 있다. 대가는 **미확정 품질**이며, 이는 우리 코딩/추론 태스크에서 직접 측정해야 결정된다.
- 속도만 보면 8-bit(1.56~1.6x)가 가장 빠르지만, **우리 병목은 가중치 대역폭이 아니라 prefill+KV**이므로(W05 baseline: 5동시가 단일의 0.99배로 평탄 = 배칭 포화가 아니라 prefill/KV 지배), W8A8의 compute 이득이 TTFT 21.3s를 실제로 줄일지는 **미확인**이다.

---

## 우리 환경 적용성

### 1) 메모리 산수가 결론을 지배한다
- 필요 KV: 5×32,768 = 163,840 토큰. 로컬 vLLM 로그상 실제 할당 **164,880 토큰 = 8.81 GiB**(여유 1,040토큰=0.6%).
- AWQ 가중치 파생: 비임베딩 6.53B×0.5B≈3.27GB + 임베딩/lm_head FP16 ≈2.18GB(2×152,064×3,584×2B) ≈ **5.45GB**. + KV 8.81GiB ≈ 14.26GB → 0.90×16=14.4GB에 **간신히** 들어간다. 이것이 baseline이 성립하는 이유다.
- 8-bit(FP8·INT8·SmoothQuant): 비임베딩 6.53B×1B≈6.53GB + 임베딩 2.18GB ≈ **8.71GB**. + KV 8.81 = 17.5GB → **14.4GB 초과, 기동 불가**. 슬롯을 5→3으로 줄여 KV를 ≈5.3GiB로 낮춰야 14.0GB로 성립.

### 2) vLLM 0.11.0 지원 매트릭스의 함정 (sm_120)
- 공식 지원표(E087): AWQ·GPTQ는 Turing(SM 7.5)+, Marlin(GPTQ/AWQ/FP8)은 Ampere+. **RTX 5060 Ti의 sm_120(Blackwell)은 표의 열에 없다.**
- FP8 문서는 "compute capability > 8.9 (Ada Lovelace, Hopper)"(E088)만 명시 — sm_120은 수치상 8.9 초과지만 **공식 명시 대상이 아니라 미확인**. (Blackwell consumer에서 FP8 커널이 vLLM 0.11.0에 있는지는 문서로 확정 불가.)
- INT8 문서는 "Turing, Ampere, Ada Lovelace, Hopper, **Blackwell**"(E089)로 **Blackwell을 명시** — 8-bit를 굳이 쓴다면 INT8/SmoothQuant가 FP8보다 호환성이 확실하다.
- AWQ는 우리가 이미 vLLM 0.11.0 + sm_120에서 문서 표기 60 tok/s(CANON TP-01)로 돌리고 있으므로 **경로 자체는 실증됨**(문서 표의 공백과 무관).

### 3) 5동시(continuous batching)에 대한 정면 반론
- 50만 회 평가(E081): "W4A16 is the most cost-efficient for synchronous setups, while **W8A8 dominates in asynchronous continuous batching**." 즉 5슬롯 연속 배칭은 명목상 W8A8 우위 영역이다.
- 그러나 이 결론은 **VRAM이 충분한 서버** 전제다. 우리는 8-bit로 가는 순간 5×32k가 깨지므로, **"이론적 최적 포맷"보다 "메모리 제약"이 상위 제약**이다. 5동시를 유지하는 한 W8A8은 실행 불가 선택지다.
- 대안: 슬롯을 5→3으로 낮춰도 되는 워크로드라면 FP8/INT8이 TTFT·처리량에서 이길 수 있다(**미확인, 측정 필요**). 슬롯 요구가 고정이면 AWQ 유지가 답.

### 4) 실행 권고(측정 우선순위)
1. **AWQ 유지** — 5×32k·5슬롯 요구가 고정인 동안 유일 성립.
2. **3bit 실측 1건** — GGUF Q3_K_M을 llama.cpp로(또는 vLLM GGUF 경유) 코딩/추론 소표본 평가. 품질 손실이 허용 범위면 VRAM −1.7GB로 슬롯 확장 여지.
3. **FP8/INT8은 슬롯 축소 시나리오에서만** 시험. INT8이 sm_120 명시 지원(E089)이라 FP8보다 먼저.
4. GPTQ는 **교체 실익 없음**(동급) — 검증 비용만 소모.

---

## 실패·역효과

- **8-bit의 메모리 역효과(가장 큰 함정)**: FP8/INT8은 "메모리 2x 절감"(E088/E078)을 광고하지만, 이는 **가중치 대비**다. 우리처럼 KV가 지배적인(8.81GiB) 구성에서는 가중치를 2배로 키우면 총량이 오히려 14.3→17.5GB로 **증가**해 기동 자체가 실패한다. "양자화=메모리 절감" 공식을 KV 지배 환경에 그대로 적용하면 역효과.
- **GGUF를 vLLM에서 쓰는 역효과**: "highly experimental and under-optimized ... might be incompatible with other features"(E090). 단일 파일만 지원(E090)이라 Qwen2.5-7B GGUF의 분할 파일(q4_k_m 2분할, E085)을 그대로 못 쓴다 → merge 필요. 속도·기능 손실 위험이 커 **vLLM GGUF는 후보 부적격**.
- **3bit 품질 문헌 불일치**: GPTQ "3 or 4 bits negligible"(E077) vs 4-bit 최적론(E080). 어느 쪽도 우리 태스크(코딩/추론)의 % 델타를 주지 않는다 → **미확인 상태로 채택 금지**.
- **Marlin/커널 미스매치 위험**: E087의 Marlin(GPTQ/AWQ/FP8)은 Ampere+ 요구, sm_120은 표에 없음. AWQ는 실증됐으나 **FP8 Marlin 경로가 sm_120에서 컴파일/동작하는지는 미확인** — 시도 시 커널 에러 가능.
- **Qwen AWQ 카드의 표기 오류(주의)**: E083 카드 본문에 "quantized 4-bit instruction-tuned **72B** Qwen2.5 model"이라 적혀 있으나 같은 카드의 "Number of Parameters: 7.61B"와 모순. 카드 텍스트를 그대로 신뢰하지 말고 파라미터 수(7.61B)를 기준으로 삼아야 한다 — 문서 자체의 역효과 사례.
- **측정 편향**: 논문의 3x/3.25x/4.5x/1.56x/1.6x는 전부 다른 GPU·하네스다. 우리 16GB·sm_120·5동시에 그대로 이식하면 과대평가된다. **방식 간 tok/s 직접 비교는 이 문서에서 하지 않았다**(의도적). [E076, E077, E078, E088]

---

## 출처

7필드(유형·제목·저자/소유자·게시일 또는 commit hash·접근일·URL·인용문 1줄). 접근일 전부 2026-11-28. 인용문은 원문 그대로.

**E076**
- 유형: arXiv 논문 (MLSys 2024 Best Paper)
- 제목: AWQ: Activation-aware Weight Quantization for LLM Compression and Acceleration
- 저자/소유자: Ji Lin, Jiaming Tang, Haotian Tang, Shang Yang, Wei-Ming Chen, Wei-Chen Wang, Guangxuan Xiao, Xingyu Dang, Chuang Gan, Song Han
- 게시일: v1 2023-06-01, v6 2026-04-25 (arXiv:2306.00978)
- 접근일: 2026-11-28
- URL: https://arxiv.org/abs/2306.00978
- 인용문: "AWQ finds that not all weights in an LLM are equally important. Protecting only 1% salient weights can greatly reduce quantization error."

**E077**
- 유형: arXiv 논문 (ICLR 2023)
- 제목: GPTQ: Accurate Post-Training Quantization for Generative Pre-trained Transformers
- 저자/소유자: Elias Frantar, Saleh Ashkboos, Torsten Hoefler, Dan Alistarh
- 게시일: v1 2022-10-31, v2 2023-03-22 (arXiv:2210.17323)
- 접근일: 2026-11-28
- URL: https://arxiv.org/abs/2210.17323
- 인용문: "reducing the bitwidth down to 3 or 4 bits per weight, with negligible accuracy degradation relative to the uncompressed baseline."

**E078**
- 유형: arXiv 논문 (ICML 2023)
- 제목: SmoothQuant: Accurate and Efficient Post-Training Quantization for Large Language Models
- 저자/소유자: Guangxuan Xiao, Ji Lin, Mickael Seznec, Hao Wu, Julien Demouth, Song Han
- 게시일: v1 2022-11-18, v7 2024-03-29 (arXiv:2211.10438)
- 접근일: 2026-11-28
- URL: https://arxiv.org/abs/2211.10438
- 인용문: "We demonstrate up to 1.56x speedup and 2x memory reduction for LLMs with negligible loss in accuracy."

**E079**
- 유형: arXiv 논문
- 제목: FP8 Formats for Deep Learning
- 저자/소유자: Paulius Micikevicius, Dusan Stosic, Neil Burgess, Marius Cornea, Pradeep Dubey, Richard Grisenthwaite, Sangwon Ha, Alexander Heinecke, Patrick Judd, John Kamalu, Naveen Mellempudi, Stuart Oberman, Mohammad Shoeybi, Michael Siu, Hao Wu
- 게시일: v1 2022-09-12, v2 2022-09-29 (arXiv:2209.05433)
- 접근일: 2026-11-28
- URL: https://arxiv.org/abs/2209.05433
- 인용문: "We demonstrate the efficacy of the FP8 format on a variety of image and language tasks, effectively matching the result quality achieved by 16-bit training sessions."

**E080**
- 유형: arXiv 논문
- 제목: The case for 4-bit precision: k-bit Inference Scaling Laws
- 저자/소유자: Tim Dettmers, Luke Zettlemoyer
- 게시일: v1 2022-12-19, v2 2023-02-28 (arXiv:2212.09720)
- 접근일: 2026-11-28
- URL: https://arxiv.org/abs/2212.09720
- 인용문: "Overall, our findings show that {4-bit} precision is almost universally optimal for total model bits and zero-shot accuracy."

**E081**
- 유형: arXiv 논문 (ACL 2025)
- 제목: "Give Me BF16 or Give Me Death"? Accuracy-Performance Trade-Offs in LLM Quantization
- 저자/소유자: Eldar Kurtic, Alexandre Marques, Shubhra Pandit, Mark Kurtz, Dan Alistarh
- 게시일: v1 2024-11-04, v4 2026-05-26 (arXiv:2411.02355)
- 접근일: 2026-11-28
- URL: https://arxiv.org/abs/2411.02355
- 인용문: "W4A16 is the most cost-efficient for synchronous setups, while W8A8 dominates in asynchronous continuous batching."

**E082**
- 유형: arXiv 논문 (ICLR 2024)
- 제목: OmniQuant: Omnidirectionally Calibrated Quantization for Large Language Models
- 저자/소유자: Wenqi Shao, Mengzhao Chen, Zhaoyang Zhang, Peng Xu, Lirui Zhao, Zhiqian Li, Kaipeng Zhang, Peng Gao, Yu Qiao, Ping Luo
- 게시일: v1 2023-08-25, v3 2024-03-18 (arXiv:2308.13137)
- 접근일: 2026-11-28
- URL: https://arxiv.org/abs/2308.13137
- 인용문: "Extensive experiments validate OmniQuant's superior performance across diverse quantization configurations such as W4A4 (4-bit weight, 4-bit activation), W6A6, W4A16, W3A16, and W2A16."

**E083**
- 유형: HF model card
- 제목: Qwen/Qwen2.5-7B-Instruct-AWQ
- 저자/소유자: Qwen (Alibaba Cloud)
- 게시일: 미확인(HF 카드에 게시일 미표기; base Qwen2.5 2024-09)
- 접근일: 2026-11-28
- URL: https://huggingface.co/Qwen/Qwen2.5-7B-Instruct-AWQ
- 인용문: "Number of Parameters: 7.61B ... Quantization: AWQ 4-bit"

**E084**
- 유형: HF model card
- 제목: Qwen/Qwen2.5-7B-Instruct-GPTQ-Int4
- 저자/소유자: Qwen (Alibaba Cloud)
- 게시일: 미확인(HF 카드에 게시일 미표기)
- 접근일: 2026-11-28
- URL: https://huggingface.co/Qwen/Qwen2.5-7B-Instruct-GPTQ-Int4
- 인용문: "Number of Parameters: 7.61B ... Quantization: GPTQ 4-bit"

**E085**
- 유형: HF model card
- 제목: Qwen/Qwen2.5-7B-Instruct-GGUF
- 저자/소유자: Qwen (Alibaba Cloud)
- 게시일: 미확인(HF 카드에 게시일 미표기)
- 접근일: 2026-11-28
- URL: https://huggingface.co/Qwen/Qwen2.5-7B-Instruct-GGUF
- 인용문: "4-bit  Q4_0  4.43 GB  Q4_K_M  4.68 GB ... 3-bit  Q3_K_M  3.81 GB"

**E086**
- 유형: HF model card
- 제목: Qwen/Qwen2.5-7B-Instruct-GPTQ-Int8
- 저자/소유자: Qwen (Alibaba Cloud)
- 게시일: 미확인(HF 카드에 게시일 미표기)
- 접근일: 2026-11-28
- URL: https://huggingface.co/Qwen/Qwen2.5-7B-Instruct-GPTQ-Int8
- 인용문: "This repo contains the GPTQ-quantized 8-bit instruction-tuned 7B Qwen2.5 model"

**E087**
- 유형: 공식 문서 (vLLM)
- 제목: vLLM v0.11.0 — Quantization (supported hardware)
- 저자/소유자: vllm-project
- 게시일: 2025-09-13 (페이지 표기)
- 접근일: 2026-11-28
- URL: https://docs.vllm.ai/en/v0.11.0/features/quantization/index.html
- 인용문: "AWQ | ❌ | ✅︎ | ✅︎ | ✅︎ | ✅︎ | ❌ | ✅︎ | ❌ | ✅︎ | ❌"

**E088**
- 유형: 공식 문서 (vLLM)
- 제목: vLLM v0.11.0 — FP8 W8A8
- 저자/소유자: vllm-project
- 게시일: 2025-08-22 (페이지 표기)
- 접근일: 2026-11-28
- URL: https://docs.vllm.ai/en/v0.11.0/features/quantization/fp8.html
- 인용문: "FP8 computation is supported on NVIDIA GPUs with compute capability > 8.9 (Ada Lovelace, Hopper)."

**E089**
- 유형: 공식 문서 (vLLM)
- 제목: vLLM v0.11.0 — INT8 W8A8
- 저자/소유자: vllm-project
- 게시일: 2025-08-22 (페이지 표기)
- 접근일: 2026-11-28
- URL: https://docs.vllm.ai/en/v0.11.0/features/quantization/int8.html
- 인용문: "INT8 computation is supported on NVIDIA GPUs with compute capability > 7.5 (Turing, Ampere, Ada Lovelace, Hopper, Blackwell)."

**E090**
- 유형: 공식 문서 (vLLM)
- 제목: vLLM v0.11.0 — GGUF
- 저자/소유자: vllm-project
- 게시일: 2025-07-08 (페이지 표기)
- 접근일: 2026-11-28
- URL: https://docs.vllm.ai/en/v0.11.0/features/quantization/gguf.html
- 인용문: "Please note that GGUF support in vLLM is highly experimental and under-optimized at the moment, it might be incompatible with other features."

---

### 미확인 목록 (사실로 쓰지 않음)
- FP8 W8A8의 **sm_120(RTX 5060 Ti Blackwell) 실제 동작 여부** — 문서는 CC>8.9만 명시, sm_120 미기재(E088).
- 3bit(Q3_K_M)의 **우리 코딩/추론 태스크 품질 delta %** — 문헌 불일치(E077 vs E080), 직접 측정 필요.
- GGUF Q4_K_M의 **Qwen 공식 per-quant 품질 수치** — 카드는 링크만 제공(E085).
- 각 방식의 **우리 GPU 실측 tok/s** — AWQ(60) 외 전부 미측정.
- W8A8이 TTFT 21.3초(콜드 L-07 + prefill TP-04 두 성분)를 실제로 줄이는지 — 미확인(측정 필요).

---

## 정정 이력

| 날짜 | 이전값 → 새값 | 근거 |
|---|---|---|
| 2026-11-28 | baseline 라벨: 60=TP-01(인용), 59.2=TP-08(미측정), 24k=TP-06(27.31 실측). 구 29.6~34.9는 V11 문서 기재값 | CANON §1 |
| 2026-11-28 | "60 (측정)/59.2 (측정)" → "60 (문서 표기, TP-01 인용)/59.2 (미측정, TP-08)" | CANON TP-01·TP-08 |
| 2026-11-28 | "TTFT 21.3s는 prefill-bound" → "콜드(L-07)+prefill(TP-04) 두 성분" | CANON L-07·TP-04 |
