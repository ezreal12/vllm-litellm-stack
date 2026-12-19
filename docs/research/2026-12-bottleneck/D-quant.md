# D-quant — 가중치 양자화 7방식: 정확도·커널·sm_120·vLLM 0.11.0

- 작성: 2026-12-02 (task w4, wave 1)
- 기준: vLLM **v0.11.0**, RTX 5060 Ti 16GB(sm_120), 5동시·32k.
- 실행 금지: 양자화·커널 실행·벤치마크를 하지 않았다. 아래 수치는 논문/공식 문서 값이며 우리 GPU 실측이 아니다.
- 표기: `[S#]`=1차 출처, `[파일:줄]`=기존 리서치, `미확인`=근거 없음.

## 1. 질문

sm_120(Blackwell 소비자) + vLLM 0.11.0 조합에서 **5×32k KV를 유지하면서** 쓸 수 있는 가중치 양자화 방식은 무엇인가? 정확도 근거, 커널, sm_120 지원, vLLM 0.11.0 지원을 함께 본다.

## 2. 방법

1. vLLM v0.11.0 공식 문서의 지원표·FP8·INT8·KV·ModelOpt 페이지를 fetch했다 [S07].
2. vLLM main 문서는 **delta만** 확인했다 [S08]. 0.11.0 판정에 main 기능을 섞지 않는다.
3. 정확도 근거는 AWQ/GPTQ/SmoothQuant/QServe 원 논문 초록에서 인용했다 [S09].
4. NVFP4는 NVIDIA 1차 블로그 [S10]로 형식·정확도를 확인했다.
5. 메모리 산수는 기존 `W05-quant.md`의 계산을 file:line으로 재인용하고 새 수치를 만들지 않았다 [W05:14-18, 76-77].

## 3. 근거

### 3-1. 방식 비교 표

| 방식 | 정확도 근거 | 커널 | sm_120 | vLLM 0.11.0 | 출처 |
|---|---|---|---|---|---|
| AWQ (W4A16) | "Protecting only 1% salient weights can greatly reduce quantization error." | AWQ / Marlin | **실증**: 우리 baseline이 Qwen2.5-7B-AWQ로 동작 [JOURNAL:370] | ✅ Turing+ ([S07] 지원표) | [S09 P1], [S07], [JOURNAL:370] |
| GPTQ (W4A16) | "reducing the bitwidth down to 3 or 4 bits per weight, with negligible accuracy degradation" | GPTQ / Marlin | **미확인**: Marlin은 Ampere+ 표기, sm_120 열 없음 [S07] | ✅ Turing+ | [S09 P2], [S07] |
| SmoothQuant (INT8 W8A8) | "up to 1.56x speedup and 2x memory reduction ... with negligible loss in accuracy" | INT8 W8A8 | **조건부**: INT8은 "Blackwell" 명시 [S07 7-3], 소비자 sm_120 개별 확인은 미확인 | ✅ (SmoothQuantModifier + W8A8) | [S09 P3], [S07] |
| FP8 W8A8 | "2x reduction in model memory ... up to a 1.6x improvement in throughput with minimal impact on accuracy" | FP8 / Marlin | **미확인**: "compute capability > 8.9 (Ada, Hopper)"만 명시, sm_120 미열거 [S07 7-2] | ✅ Ada/Hopper 공식 | [S07] |
| NVFP4 (W4A4/W4A16) | "1% or less accuracy degradation versus FP8 on DeepSeek-R1-0528 benchmarks" | Blackwell FP4 Tensor Core / Humming(main) | **미확인**: Blackwell 아키텍처 명시 [S10], 소비자 sm_120 FP4 경로 미확인 | **0.11.0 문서 없음**; main에 NVFP4 경로(delta) [S08] | [S10], [S08] |
| QServe (W4A8KV4) | "W4A8KV4 ... SmoothAttention ... 4-bit KV" | QServe/omniserve 전용 | **미확인** | **없음** (자체 서빙 라이브러리) | [S09 P4] |
| GGUF Q4_K_M (W4) | 4bit급, Qwen 공식 per-quant 수치 미확인 [W05:33] | llama.cpp CUDA | **미확인** (CUDA 경로 존재, sm_120 명시 없음) | △ "highly experimental and under-optimized" [W05:17, 46] | [W05:17,33,46], [S07] |

- `sm_120` 열이 vLLM 0.11.0 지원표에 **없다**. 표는 Volta~Hopper(SM 9.0)에서 끝난다 [S07 7-1]. 따라서 "표에 있으니 지원"이 아니라 "표에 없으니 미확인"이 맞다.
- 예외: AWQ는 우리가 같은 카드에서 이미 돌리고 있다 [JOURNAL:370]. 문서 공백과 무관하게 **경로 자체는 실증**됐다.
- INT8은 지원 문구에 "Blackwell"이 들어간 유일한 8-bit 항목이다 [S07 7-3]. 다만 소비자 Blackwell(sm_120) 개별 검증은 아니다.

### 3-2. 메모리 산수 — 8-bit은 왜 5×32k에서 탈락하는가

- KV 고정: 5×32,768 = 163,840 토큰, 실제 할당 164,880 토큰 = **8.81 GiB** [JOURNAL:153].
- AWQ 가중치: 비임베딩 6.53B×0.5B ≈ 3.27GB + 임베딩 FP16 ≈ 2.18GB = **≈5.45GB** [W05:76].
- AWQ + KV = 5.45 + 8.81 ≈ **14.26GB**. 0.90×16=14.4GB에 간신히 들어간다 [W05:76].
- 8-bit(FP8/INT8/SmoothQuant): 비임베딩 6.53B×1B ≈ 6.53GB + 임베딩 2.18GB = **≈8.71GB** [W05:77].
- 8.71 + 8.81 = **17.52GB** → 14.4GB 초과. **기동 불가** [W05:77].
- 8-bit을 쓰려면 슬롯을 5→3으로 줄여 KV를 ≈5.3GiB로 낮춰야 14.0GB가 된다 [W05:77]. 그러면 "5동시" 요구가 깨진다.

### 3-3. 정확도 근거의 성격

- AWQ: 활성 분포로 salient 채널을 골라 스케일을 올리는 weight-only 4bit. 백프로파게이션·재구성 없이 일반화한다 [S09 P1].
- GPTQ: 2차 근사 Hessian 기반 one-shot. 175B를 A100 약 4 GPU-hour에 3~4bit로 만든다 [S09 P2].
- SmoothQuant: 활성 outlier를 가중치로 옮겨 W8A8을 성립시킨다. INT8 경로는 vLLM에서 `SmoothQuantModifier + GPTQModifier(scheme="W8A8")`로 적용한다 [S07 7-3].
- FP8: E4M3/E5M2. vLLM 문서는 "minimal impact on accuracy"라고만 쓰고, 50만 회 평가의 "effectively lossless" 같은 강한 표현은 이번에 fetch한 0.11.0 페이지에는 없다 [S07 7-2].
- NVFP4: 4bit E2M1 + 16값당 E4M3 스케일 + 텐서당 FP32 스케일. FP8 대비 1% 이하 정확도 저하 주장 [S10].
- QServe: W4A8KV4. 기존 INT4의 dequant 오버헤드 20~90%를 문제로 지적하고, 4bit KV에는 SmoothAttention을 붙인다 [S09 P4].

## 4. 우리 환경 적용

| 시나리오 | 성립하는 방식 | 근거 |
|---|---|---|
| 5동시·32k 고정 (현재 요구) | **AWQ 유지** | 8-bit은 17.52GB로 초과 [W05:77]. AWQ만 14.26GB [W05:76] |
| 5동시·32k + 상업 라이선스 | AWQ + Apache-2.0 모델 | D-models 참조 |
| 3동시로 축소 | INT8/SmoothQuant 또는 FP8 후보 | KV ≈5.3GiB + 8.71GB ≈14.0GB [W05:77]. sm_120 커널은 미확인 |
| 5동시·32k + NVFP4 | **불가(현재)** | vLLM 0.11.0 문서에 NVFP4 없음 [S07], sm_120 FP4 경로 미확인 [S10] |
| QServe | **불가(현재)** | vLLM 경로 아님, 자체 omniserve [S09 P4] |

- **결론: 5×32k가 고정인 동안 가중치 양자화 선택지는 사실상 AWQ 하나다.** 이유는 정확도가 아니라 메모리 산수다.
- 3동시 시나리오로 요구가 바뀌면 INT8이 FP8보다 먼저다. INT8 문서가 "Blackwell"을 명시해 sm_120 근거가 상대적으로 강하다 [S07 7-3].
- NVFP4는 **버전을 명시해야 하는 주장**이다. "vLLM이 NVFP4를 지원한다"는 0.11.0에서는 거짓이고, main에서도 compute capability 10.0+ 조건이 붙는다 [S08]. RTX 5060 Ti가 그 경로를 타는지는 별도 확인이 필요하다.
- GGUF는 vLLM 0.11.0에서 "highly experimental and under-optimized"이며 단일 파일만 지원한다 [W05:17,46]. 속도 후보로 쓰지 않는다.

## 5. 한계

1. **sm_120 커널 실측 0건.** 이 문서의 "미확인"은 문서 공백 때문이지, 동작 실패를 관측한 것이 아니다.
2. **정확도 수치는 전부 다른 GPU·다른 하네스**다. 우리 코딩/툴콜 태스크의 % 델타가 아니다.
3. **FP8 KV와 FP8 가중치를 혼동하지 않았다.** FP8 W8A8(가중치+활성)과 FP8 KV 캐시는 별개다. KV는 D-kv-compression에서 다룬다.
4. **NVFP4의 소비자 Blackwell 지원 여부**는 NVIDIA 블로그만으로 확정할 수 없다. 데이터센터 Blackwell 설명이 중심이다.
5. **QServe 수치는 자체 서빙 라이브러리 기준**이라 vLLM과 직접 비교할 수 없다.

## 6. 반증

**반증 대상: "양자화는 항상 메모리를 줄인다."**

- 8-bit W8A8은 **가중치 기준**으로는 16bit 대비 절반이지만, 우리 구성에서는 가중치가 5.45→8.71GB로 **커진다**. KV 8.81GiB가 고정이므로 총량은 14.26→17.52GB로 증가해 기동이 실패한다 [W05:77, W05:100].
- "양자화=메모리 절감" 공식은 **KV가 지배적인 환경에서 역효과**다. 이 반증은 기존 `W05-quant.md:100`과 같은 결론이다.

**두 번째 반증: "연속 배칭에는 W8A8이 최적이다."**

- 문헌은 "W8A8 dominates in asynchronous continuous batching"라고 한다 [W05:86]. 그러나 그 결론은 VRAM이 충분한 서버 전제다. 우리는 8-bit로 가는 순간 5×32k가 깨진다. **메모리 제약이 이론적 최적 포맷보다 상위 제약**이다 [W05:87].

**세 번째 반증: "sm_120은 8.9보다 크니 FP8이 된다."**

- compute capability 숫자 비교는 문서의 공식 지원 열거를 대체하지 못한다. vLLM 0.11.0 FP8 문서는 "Ada Lovelace, Hopper"만 열거하고 sm_120을 넣지 않는다 [S07 7-2]. 숫자만 보고 "지원"이라고 쓰면 근거 없는 단정이다.

## 7. 결정 영향

1. **5×32k 요구가 유지되는 한 AWQ를 교체하지 않는다.** GPTQ는 같은 W4A16이라 VRAM·품질이 동급이고 교체 실익이 없다 [W05:29, W05:58].
2. **3동시 이하로 요구가 완화될 때만 INT8/SmoothQuant를 1순위로 검증**한다. FP8은 그 다음이다. 둘 다 sm_120 커널 확인이 선행 조건이다.
3. **NVFP4는 0.11.0 계획에서 제외**한다. vLLM 버전을 올리는 별도 결정이 먼저다. 올리더라도 compute capability 10.0+ 조건과 소비자 카드 경로를 확인해야 한다 [S08].
4. **QServe는 vLLM 스택 밖**이므로 서빙 엔진 교체 결정과 함께 다룬다. 지금 단계에서 도입 후보로 올리지 않는다.
5. **다음 검증:** (a) 3동시·32k에서 INT8 W8A8 기동 및 TTFT/ITL, (b) sm_120에서 FP8 W8A8 커널 에러 여부, (c) NVFP4는 vLLM 버전 상향 후. 모두 **실행 승인 후** 수행한다.
