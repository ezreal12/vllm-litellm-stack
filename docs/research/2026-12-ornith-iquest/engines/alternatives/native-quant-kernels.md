# Quantization / Kernel Matrix — AWQ·GPTQ·FP8·NVFP4·GGUF Q4, KV 16-bit/FP8 (Ornith·IQuest, sm_120)

- 작성: 2026-12-04 (KST)
- 대상: SGLang, TensorRT-LLM, llama.cpp, LMDeploy (+ 기준선 vLLM 0.11.0)에서 Ornith-1.0-9B / IQuest-Coder-V1-7B·14B를 16GB·5×15K로 올릴 때의 양자화·KV·커널 선택지.
- 원칙: 공식 문서/소스/이슈에 근거를 붙인다. 실행하지 않은 값은 **계산** 또는 **미확인**으로 표시한다.
- baseline KV 정정: Qwen2.5-Coder-7B는 **56 KiB/token**(57,344 B = 2×28×4×128×2, `docs/research/16gb-agents/B02-capacity.md:88`). 5×15,360 = 76,800 token → **4.1016 GiB**.

## 0. 결론 요약

1. **Ornith/IQuest 모두 공식 AWQ/GPTQ/FP8/NVFP4 체크포인트가 확인되지 않았다.** Ornith 카드는 GGUF만 제시하고, IQuest 카드는 vLLM PR만 제시한다. 따라서 "4-bit로 올린다"는 것은 **GGUF(Ornith)** 또는 **직접 양자화(IQuest)** 를 뜻한다.
2. **sm_120에서 가장 성숙한 4-bit 경로는 llama.cpp GGUF Q4다.** CUDA 13.3 Windows 바이너리가 공식 배포되고(`B05-engines.md:87`), `-hf` 기본 quant가 Q4_K_M이다(fetch 2026-12-04, llama.cpp server README). 단 tool call 품질과 KV 양자화의 trade-off가 있다.
3. **TensorRT-LLM의 NVFP4/FP8은 sm_120 매트릭스에 있지만 모델이 없다.** `Blackwell(sm120)` 행은 NVFP4/MXFP4/FP8(per tensor)/FP8 KV를 Y로 적지만, Ornith/IQuest arch가 지원 표에 없어 실제 경로가 없다(2026-12-04 fetch).
4. **LMDeploy는 KV quant 지원 GPU 목록이 Hopper에서 끝난다.** sm_120이 없고, tool parser도 `qwen3_coder`가 없다. 16GB에서 LMDeploy로 이 두 모델을 쓰는 경로는 사실상 없다.
5. **KV FP8은 "지연 개선"이 아니라 "용량 2배" 수단이다.** vLLM 문서가 "no latency improvements ... does not yet include fused dequantization and attention"라고 명시한다(`docs/research/2026-12-bottleneck/B-quant-kernels.md` S16). SGLang도 per-tensor scale만 권고한다.

## 1. 기준선: vLLM 0.11.0에서 확인된 커널 사실

대안 엔진을 비교하기 전에, 현재 운용 중인 vLLM 0.11.0의 사실을 고정한다. 이 값들은 `docs/research/2026-12-bottleneck/B-quant-kernels.md`(2026-12-02, vLLM `b8b302c`)에서 소스로 확인된 것이다.

| 항목 | vLLM 0.11.0 사실 | 근거 |
|---|---|---|
| AWQ Marlin 선택 | `AWQMarlinConfig.get_min_capability() = 80`, `check_marlin_supported()` | B-quant-kernels §3.1 |
| Marlin 커널 arch | `MARLIN_ARCHS "8.0;8.7;9.0+PTX"` — **12.0 SASS 없음** | B-quant-kernels S5 |
| sm_120 AWQ 동작 | 9.0 PTX를 드라이버가 JIT하는 경로로 **추정**(소스 보장 아님) | B-quant-kernels §3.1 |
| FP8 W8A8 | `SCALED_MM_ARCHS "12.0;12.0a"` + `scaled_mm_*_sm120_fp8.cu` → **sm120 네이티브 커널 존재** | B-quant-kernels S8 |
| FP8 공식 문서 | "only Hopper and Ada Lovelace GPUs are officially supported for W8A8" | B-quant-kernels S9 |
| NVFP4 | `FP4_ARCHS "12.0;12.0a"` + `nvfp4_scaled_mm_sm120_kernels.cu` → **sm120 커널 존재** | B-quant-kernels S10 |
| NVFP4 품질 리스크 | ModelOpt NVFP4가 SM120에서 invalid UTF-8을 낸 보고, `marlin`만 정상 | B-quant-kernels S13 (#54150) |
| KV fp8 백엔드 | sm_120 + fp8 KV → `TRITON_ATTN`(FA3+SM90 아님) | B-quant-kernels S17 |
| KV fp8 효과 | "approximately double the amount of space", "no latency improvements" | B-quant-kernels S16 |
| MLA + fp8 KV | `NotImplementedError` (기존 측정 `gaps.md:211`) | B-quant-kernels §3.4 |

- **baseline은 AWQ 체크포인트**이므로 AWQ Marlin 경로를 탄다. sm_120에서는 네이티브 SASS가 아니라 **PTX JIT**일 가능성이 높다. 첫 기동/첫 요청 지연을 별도 지표로 기록해야 한다.
- **KV fp8은 비-MLA + Triton 조합에서만** sm_120에 성립한다. Ornith(Qwen3.5 hybrid)와 IQuest(full attention, non-MLA)는 둘 다 비-MLA이므로 후보가 되지만, **hybrid KV에 fp8을 적용하는 경로는 미확인**이다.

## 2. 엔진 × 양자화 매트릭스

### 2.1 Weight quantization

| 엔진 | AWQ | GPTQ | FP8 W8A8 | NVFP4 | GGUF Q4 | 근거 |
|---|---|---|---|---|---|---|
| **SGLang** | ○ (`awq`, `awq_marlin`) | ○ (`gptq`, `gptq_marlin`) | ○ (`fp8`) | ○ (`modelopt_fp4`, `nvfp4_online`) | ○ (`--load-format gguf`) | 서버 인자 문서(fetch 2026-12-04) |
| **TensorRT-LLM** | △ (W4A16/W4A8, **sm120 칸 비어 있음**) | △ (W4A16/W4A8, **sm120 칸 비어 있음**) | ○ (per tensor, sm120 Y) | ○ (sm120 Y) | ✗ | 양자화 문서·하드웨어 매트릭스(fetch 2026-12-04) |
| **llama.cpp** | ✗ | ✗ | ✗ | ✗ | **○ (Q4_K_M 기본)** | server README(fetch 2026-12-04) |
| **LMDeploy** | ○ (W4A16, 지원 모델 한정) | ○ (W4A16, 지원 모델 한정) | ○ (W8A8 SmoothQuant) | ✗ | ✗ | 지원 모델·양자화 인덱스(fetch 2026-12-04) |
| **vLLM 0.11.0(참고)** | ○ (Marlin, PTX JIT) | ○ (Marlin) | ○ (sm120 커널) | ○ (sm120 커널, 품질 리스크) | ○ (load format) | B-quant-kernels |

- **SGLang의 `○`는 "체크포인트가 있으면 그 포맷을 로드할 수 있다"는 뜻**이지, Ornith/IQuest용 체크포인트가 공식 제공된다는 뜻이 아니다. 두 모델 모두 공식 AWQ/GPTQ/FP8/NVFP4가 **미확인**이다.
- **TensorRT-LLM의 `△`가 결정적**이다. sm120 행에서 AWQ/GPTQ 칸이 비어 있으므로, 설령 Ornith arch를 추가해도 **AWQ/GPTQ 가속은 공식 보증 밖**이다. sm120에서 공식으로 되는 것은 NVFP4/FP8(per tensor)다.
- **llama.cpp는 weight-only GGUF만** 한다. AWQ/GPTQ/FP8/NVFP4 체크포인트를 직접 로드하지 않는다.

### 2.2 KV cache

| 엔진 | BF16/FP16 KV | FP8 KV | INT8/INT4 KV | NVFP4 KV | 근거 |
|---|---|---|---|---|---|
| **SGLang** | ○ (`auto`, `bf16`) | ○ (`fp8_e4m3`, `fp8_e5m2`) | △ (`int8`은 Ascend만) | ○ (`nvfp4`, CUDA 12.8+/PyTorch 2.8+) | 서버 인자 문서 |
| **TensorRT-LLM** | ○ | ○ (sm120 Y) | — | △ (sm120 칸 비어 있음) | 양자화 문서 |
| **llama.cpp** | ○ (`f16` 기본, `bf16`) | ○ (`f8_e4m3`) | ○ (`q8_0`, `q4_0`, `q4_1`, `iq4_nl`, `q5_0`, `q5_1`) | ✗ | server README |
| **LMDeploy** | ○ | ✗ | ○ (`quant_policy=4/8`; sm70–sm90만) | ✗ | kv_quant 문서 |
| **vLLM 0.11.0(참고)** | ○ (FA2) | ○ (Triton, 비-MLA) | — | — | B-quant-kernels |

- **LMDeploy는 FP8 KV가 아예 없다.** INT8/INT4 KV만 있고, 그 지원 GPU 목록이 Hopper에서 끝난다. sm_120에서는 BF16 KV만 남는다.
- **llama.cpp의 `-ctk q4_0`은 tool calling 품질을 크게 떨어뜨릴 수 있다**는 공식 경고가 있다(function-calling.md). KV를 줄여야 하면 `q8_0`을 먼저 시도하고, `q4_0`은 최후 수단으로 둔다.
- **SGLang의 `nvfp4` KV는 CUDA 12.8+/PyTorch 2.8+ 요구**다. sm_120에서 이론상 가능하지만, Ornith/IQuest에서의 실측은 없다.

## 3. 모델별 4-bit footprint와 5×15K

### 3.1 KV 비용

| 모델 | BF16 KV/token | 5×15K BF16 | FP8 KV/token | 5×15K FP8 | 근거 |
|---|---:|---:|---:|---:|---|
| baseline Qwen2.5-Coder-7B | **56 KiB** | **4.1016 GiB** | 28 KiB | 2.0508 GiB | `B02-capacity.md:88` + 계산 |
| IQuest-7B | 56 KiB | 4.1016 GiB | 28 KiB | 2.0508 GiB | 2×14×8×128×2 |
| IQuest-14B | 112 KiB | 8.2031 GiB | 56 KiB | 4.1016 GiB | 2×28×8×128×2 |
| Ornith-9B (full-attn 상한) | **32 KiB** | **2.3438 GiB** | 16 KiB | 1.1719 GiB | full 8층·4KV·head_dim 256 (`arch:22`) |
| Ornith-9B (KV+state 포함) | 32 KiB + state | 2.5836 GiB | — | — | `arch:154-173`(state 포함), hybrid 실제 미확인 |

- Ornith의 실제 KV는 hybrid 구조라 위 상한/가정 사이에 있다. **기동 로그 `GPU KV cache size` 없이는 확정할 수 없다.**
- FP8 KV는 정확히 절반이지만, **per-tensor scale**이라 레이어별 편차를 반영하지 못한다. `--quantization-param-path`(SGLang) 또는 보정된 scale이 없으면 정확도 리스크가 커진다.

### 3.2 Weight footprint (현실치)

| 모델 | BF16 | 4-bit(현실치, 임베딩 bf16 유지) | GGUF Q4_K_M(추정) | 비고 |
|---|---:|---:|---:|---|
| Ornith-9B | 17.7 GiB (카드 ≈19 GB) | **7.22 GiB**(전량 4-bit 하한 4.38) | ≈ 5.0 GiB | 공식 4-bit 없음, GGUF만 배급자 경로 |
| IQuest-7B | 13.04 GiB | 3.26 GiB | ≈ 3.9 GiB | 공식 GGUF/4-bit 미확인 |
| IQuest-14B | 26.08 GiB | 6.52 GiB | ≈ 7.8 GiB | 공식 GGUF/4-bit 미확인 |

- 4-bit 하한은 `params × 0.5 B`다(Ornith 4.38 GiB, IQuest-7B 3.26, 14B 6.52). 실제 AWQ/GPTQ는 scale/zero-point, NVFP4는 block scale, GGUF는 메타데이터·임베딩 때문에 이보다 크다. Ornith의 임베딩·lm_head를 bf16으로 유지하는 현실적 weight-only 4-bit는 **7.22 GiB**다.
- **IQuest-14B 5×15K BF16 KV + 4-bit weights = 14.72 GiB**로, **util 0.90 예산 14.33 GiB(및 idle free 14.65 GiB)**를 넘는다(`native-iquest-runtime.md:136`와 일치). FP8 KV로 낮춰야 10.62 GiB가 된다.

## 4. 엔진별 상세

### 4.1 SGLang

| 항목 | 내용 | 근거 |
|---|---|---|
| weight quant | `awq`, `fp8`, `gptq`, `marlin`, `gptq_marlin`, `awq_marlin`, `modelopt`, `modelopt_fp4`, `nvfp4_online`, `w4afp8`, `mxfp4`, `gguf` | 서버 인자 문서 |
| KV dtype | `fp8_e4m3`, `fp8_e5m2`, `mxfp8`(FA4), `nvfp4`, `fp4_mx_block16` | 동일 |
| KV scale | FP8 KV면 `--quantization-param-path` JSON 권장, 없으면 1.0 | 동일 |
| sm_120 | 명시 문구 없음. FlashInfer 기본(sm75+), 문제 시 `--attention-backend triton` | 설치 문서 |
| fallback | OOM → `--mem-fraction-static` 하향, prefill OOM → `--chunked-prefill-size`, arch 미인식 → `--model-impl transformers`, GGUF → `--load-format gguf` | 서버 인자/설치 문서 |

- **Ornith**: 공식 4-bit 체크포인트가 없으므로, SGLang에서 4-bit로 가려면 커뮤니티 AWQ/GPTQ/GGUF를 쓰거나 직접 양자화해야 한다. GGUF는 `--load-format gguf`로 로드할 수 있지만, **Qwen3.5 hybrid arch의 GGUF 로딩은 미검증**이다.
- **IQuest**: custom arch(`IQuestCoderForCausalLM`)가 SGLang에 Native=Y로 등재돼 있지만, **양자화 경로는 별도 확인**이 필요하다. `--quantization awq`를 붙여도 custom code가 양자화 레이어를 지원하지 않으면 실패할 수 있다.

### 4.2 TensorRT-LLM

| 항목 | 내용 | 근거 |
|---|---|---|
| recipe | FP4, FP8 per tensor, FP8 block scaling, FP8 rowwise, FP8 KV, NVFP4 KV, W4A16/W4A8 GPTQ, W4A16/W4A8 AWQ | 양자화 문서 |
| sm120 matrix | **NVFP4 Y, MXFP4 Y, FP8(per tensor) Y, FP8 KV Y**; FP8 block/rowwise, NVFP4 KV, AWQ/GPTQ **비어 있음** | 동일 |
| model matrix | Qwen-3: NVFP4 Y, FP8 Y, FP8 KV Y, NVFP4 KV Y, W4A16 AWQ Y, W4A16 GPTQ Y | 동일 |
| Ornith/IQuest | **모델 표에 없음** | 지원 모델 문서 |
| fallback | 모델 미지원 → `Adding a New Model`; Windows 불가 → WSL2/NGC | 문서 |

- TRT-LLM의 **NVFP4/FP8은 sm_120에서 공식 지원**이다. 그러나 **Ornith/IQuest arch가 없어** 이 장점을 쓸 수 없다. Qwen-3 계열을 쓴다면 NVFP4가 유효하지만, 이 Task의 두 모델에는 해당하지 않는다.
- **AWQ/GPTQ는 sm_120에서 공식 보증 밖**이다. Ornith를 굳이 TRT-LLM에 이식한다면 NVFP4/FP8 경로를 먼저 설계해야 한다.

### 4.3 llama.cpp

| 항목 | 내용 | 근거 |
|---|---|---|
| weight | GGUF만. `-hf` 기본 Q4_K_M | server README |
| KV dtype | `f32`, `f16`(기본), `bf16`, `f8_e4m3`, `q8_0`, `q4_0`, `q4_1`, `iq4_nl`, `q5_0`, `q5_1` | server README |
| attention | `-fa auto` 기본 | server README |
| tool 품질 경고 | "Beware of extreme KV quantizations (e.g. `-ctk q4_0`)" | function-calling.md |
| sm_120 | CUDA 13.3 Windows 바이너리 공식 배포(`B05-engines.md:87`). arch 목록은 이번 턴 재확인 안 함 | `B05-engines.md` |
| fallback | VRAM 부족 → `--fit`(기본 on), `-ngl`, `-ctk/-ctv`, `--n-cpu-moe`; tool template 미인식 → `--chat-template-file` | README/function-calling.md |

- **Ornith**: 유일하게 즉시 가능한 4-bit 경로다. `llama-server -hf deepreinforce-ai/Ornith-1.0-9B-GGUF -c 16384 --jinja`. 다만 tool call은 generic handler로 떨어질 수 있으므로 `/props`와 실제 `tools` 호출로 확인해야 한다.
- **IQuest**: 공식 GGUF가 없고, `iquestcoder` arch의 GGUF 변환 지원도 미확인이다. `convert_hf_to_gguf.py`가 이 arch를 인식하는지 먼저 확인해야 한다.
- **KV 양자화**: 16GB에서 5×15K를 맞추려면 `-ctk q8_0 -ctv q8_0`이 현실적이다. `q4_0`은 tool call 품질 저하 위험이 커서, 품질 게이트 없이는 쓰지 않는다.

### 4.4 LMDeploy

| 항목 | 내용 | 근거 |
|---|---|---|
| weight | W4A16 AWQ/GPTQ, W8A8 SmoothQuant | 지원 모델/양자화 인덱스 |
| KV | INT8/INT4 (`quant_policy=4/8`), TurboQuant K4V2(`quant_policy=42`, PyTorch only) | kv_quant 문서 |
| KV GPU | V100, 20/T4, 30/A10/A100, 40, H100/H200 — **sm_120 없음** | 동일 |
| tool parser | `internlm`, `qwen`, `llama3`만 | api_server_tools |
| Qwen3.5 TurboMind | KV INT8 Yes, KV INT4 No, W4A16 Yes, **vision encoder 미지원** | 지원 모델 표 |
| Qwen3.5 PyTorch | KV INT8 No, KV INT4 No, W8A8 No, W4A16 No | 지원 모델 표 |
| fallback | `custom_module_map`으로 모델 등록, KV quant 불가 시 BF16 KV | pytorch_new_model/kv_quant |

- **LMDeploy의 KV quant는 sm_120에서 공식적으로 없다.** 따라서 16GB에서 KV를 줄일 수단이 없고, Ornith/IQuest arch도 없어 이 Task에서는 **사실상 제외**다.

## 5. Fallback 경로 총괄

| 실패 | SGLang | TensorRT-LLM | llama.cpp | LMDeploy |
|---|---|---|---|---|
| AWQ/GPTQ 미지원 | `--quantization awq_marlin` 또는 BF16 | NVFP4/FP8로 전환 | GGUF Q4로 변환 | W4A16(AWQ/GPTQ)만, 모델 지원 필요 |
| FP8 KV 미지원 | BF16 KV + 동시성 축소 | FP8 KV는 sm120 Y(모델 지원 시) | `-ctk f16`/`q8_0` | INT8 KV(sm70–90), sm120은 BF16 |
| NVFP4 불안정 | `modelopt_fp8`/BF16로 후퇴 | NVFP4는 sm120 Y, 품질 게이트 필요 | 해당 없음 | 해당 없음 |
| tool parser 없음 | `qwen`/`qwen3_coder` 교차 | `--tool_parser qwen3` | `--chat-template-file`/generic | `qwen` parser 또는 미지원 |
| OOM | `--mem-fraction-static` 하향 | KV compression/offload | `--fit`, `-ngl`, `-ctk/-ctv` | BF16 KV + 동시성 축소 |
| 모델 미지원 | `--model-impl transformers` | `Adding a New Model` | GGUF 변환 | `custom_module_map` |

## 6. 16GB·5×15K 관점의 선택지

| 선택지 | 5×15K 적합성 | 준비 비용 | 리스크 |
|---|---|---|---|
| **llama.cpp + Ornith GGUF Q4** | **계산상 가능**(weights ≈5.0 + KV 2.34–2.58(state 포함) + overhead) | 낮음(공식 바이너리+GGUF) | tool call generic handler, hybrid KV 미측정 |
| **SGLang + Ornith(4-bit)** | 4-bit 체크포인트가 있어야 가능 | 중간(체크포인트 확보/양자화) | 공식 4-bit 없음, hybrid KV 미측정 |
| **SGLang + IQuest-7B(4-bit)** | 계산상 가능(3.26 + 4.10 + overhead) | 중간(custom code+양자화) | 양자화 경로 미확인 |
| **vLLM + IQuest-7B(AWQ/GPTQ)** | 계산상 가능 | 중간(PR 이후 버전+양자화) | custom arch 양자화 미확인 |
| **IQuest-14B(어떤 엔진)** | **BF16 KV 8.20 + 4-bit 6.52 = 14.72 GiB > util 0.90 예산 14.33(및 idle free 14.65)** | 높음 | FP8 KV/3–4동시로만 가능 |
| **TRT-LLM(Ornith/IQuest)** | N/A | 매우 높음(모델 구현) | arch 미지원 |
| **LMDeploy(Ornith/IQuest)** | N/A | 높음(모델 구현) | arch 미지원, KV quant sm120 없음 |

- **1순위 실험**: llama.cpp + Ornith GGUF Q4, `-c 16384`, `-ctk q8_0 -ctv q8_0`, 5동시 15,360. 합격 기준은 free ≥ 1 GiB, preempt/컨텍스트 절단 0, tool_calls 정상.
- **2순위 실험**: SGLang + IQuest-7B, `--mem-fraction-static 0.85 --context-length 16384 --tool-call-parser qwen3_coder`, 4-bit 체크포인트가 확보된 경우.
- **하지 말 것**: Ornith/IQuest를 TRT-LLM/LMDeploy에 억지로 올리는 것. 모델 구현 비용이 16GB 적재 이득보다 크다.

## 7. 한계와 미확인

| 항목 | 상태 | 확인 방법 |
|---|---|---|
| Ornith/IQuest 공식 AWQ/GPTQ/FP8/NVFP4 | 미확인(없을 가능성 높음) | HF 파일 목록, 모델카드 quantization 절 |
| Ornith GGUF Q4_K_M 실제 크기 | 미확인 | `-hf` 다운로드 후 파일 크기 |
| Ornith hybrid KV의 FP8 적용 | 미확인 | SGLang `--kv-cache-dtype fp8_e4m3` 기동 로그 |
| IQuest custom arch의 AWQ/GPTQ 로딩 | 미확인 | vLLM/SGLang 기동 로그 `quantization` |
| IQuest GGUF 변환 지원 | 미확인 | `convert_hf_to_gguf.py`의 arch 목록 |
| LMDeploy sm_120 KV quant | 없음(문서 기준) | 최신 문서 재확인 |
| TRT-LLM 소비자 sm_120 실동작 | 미확인 | WSL2/NGC에서 4B 모델 기동 |
| KV FP8의 품질 영향 | 미확인 | 동일 프롬프트셋 품질 비교 |

## 8. 출처

| ID | 자료 | URL/경로 | 확인 |
|---|---|---|---|
| Q1 | SGLang 서버 인자(quant/KV) | https://docs.sglang.io/docs/advanced_features/server_arguments | 2026-12-04 fetch |
| Q2 | SGLang 설치(FlashInfer/Triton) | https://docs.sglang.io/docs/get-started/install | 2026-12-04 fetch |
| Q3 | TRT-LLM 양자화/하드웨어 매트릭스 | https://nvidia.github.io/TensorRT-LLM/features/quantization.html | 2026-12-04 fetch |
| Q4 | TRT-LLM 지원 모델 | https://nvidia.github.io/TensorRT-LLM/models/supported-models.html | 2026-12-04 fetch |
| Q5 | llama.cpp server README | https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/server/README.md | 2026-12-04 fetch |
| Q6 | llama.cpp function calling | https://raw.githubusercontent.com/ggml-org/llama.cpp/master/docs/function-calling.md | 2026-12-04 fetch |
| Q7 | LMDeploy 지원 모델 | https://lmdeploy.readthedocs.io/en/latest/supported_models/supported_models.html | 2026-12-04 fetch |
| Q8 | LMDeploy KV quant | https://lmdeploy.readthedocs.io/en/latest/quantization/kv_quant.html | 2026-12-04 fetch |
| Q9 | LMDeploy tools | https://lmdeploy.readthedocs.io/en/latest/llm/api_server_tools.html | 2026-12-04 fetch |
| Q10 | vLLM 0.11.0 커널 조사 | `docs/research/2026-12-bottleneck/B-quant-kernels.md` | 로컬(소스 기반) |
| Q11 | baseline KV 56 KiB | `docs/research/16gb-agents/B02-capacity.md:88` | 로컬 |
| Q12 | GPU/플랫폼 | `docs/research/16gb-agents/B05-engines.md:87,98-101` | 로컬 |
| Q13 | IQuest 구조/KV | `docs/research/2026-12-ornith-iquest/models/iquest/native-iquest-arch.md:83-104` | 로컬(2차) |
| Q14 | Ornith 모델카드 | https://huggingface.co/ornith-ai/Ornith-1.0-9B | 2026-12-04 fetch |
| Q15 | IQuest-7B 모델카드 | https://huggingface.co/IQuestLab/IQuest-Coder-V1-7B-Instruct | 2026-12-04 fetch |

## 9. 변경 이력

| 날짜 | 변경 | 근거 |
|---|---|---|
| 2026-12-04 | 최초 작성. AWQ/GPTQ/FP8/NVFP4/GGUF Q4, KV 16-bit/FP8, 엔진별 fallback, sm_120 커널 정리 | Q1–Q15 |
| 2026-12-04 | baseline KV를 56 KiB로 고정(144 KiB는 Qwen3-4B/8B 계열) | 부모 지시 #258, `B02-capacity.md:88` |
