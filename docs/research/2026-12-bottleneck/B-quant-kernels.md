# B-quant-kernels — AWQ Marlin / FP8 W8A8 / NVFP4 / KV fp8 (vLLM v0.11.0)

- 기준: vLLM `v0.11.0`, commit `b8b302cde434df8c9289a2b465406b47ebab1c2d`
- 수집일: 2026-12-02
- 원문 스냅샷: `sources/vllm-features/S-quant-backends-metrics.md` (cuda.py, CMakeLists, Dockerfile, marlin_utils, awq_marlin, docs 인용)
- 실행 금지: 빌드·서버 기동·양자화·벤치마크를 하지 않았다. 아래 판정은 **소스/문서/이슈 근거**이며 실측이 아니다.

## 1. 질문

1. **AWQ Marlin**은 sm_120에서 선택·실행 가능한가? 네이티브 커널이 있는가?
2. **FP8 W8A8**은 sm_120에서 지원되는가? 문서와 소스가 일치하는가?
3. **NVFP4/ModelOpt**는 sm_120에서 지원되는가? 알려진 위험은 무엇인가?
4. **KV fp8**은 sm_120에서 어떤 백엔드로 동작하며, 이득은 무엇인가?

## 2. 방법

- v0.11.0 태그의 `vllm/platforms/cuda.py`, `CMakeLists.txt`, `docker/Dockerfile`, `vllm/model_executor/layers/quantization/awq_marlin.py`, `.../utils/marlin_utils.py`, `.../utils/marlin_utils_fp4.py`, `vllm/attention/utils/fa_utils.py`, `vllm/v1/attention/backends/triton_attn.py`를 확인했다.
- 양자화 문서 `docs/features/quantization/{README,fp8,quantized_kvcache,modelopt}.md`와 대조했다.
- sm_120 관련 GitHub 이슈를 검색해 상태와 인용을 기록했다.
- "지원" 판정은 **코드 게이트**, **빌드 arch 목록**, **문서**, **이슈**를 분리해 적었다. 하나로 합치지 않는다.

## 3. 근거

### 3.0 빌드 전제: v0.11.0 이미지의 arch 목록

- Dockerfile 기본값은 `CUDA_VERSION=12.8.1`이고, `TORCH_CUDA_ARCH_LIST`에 `12.0`이 들어 있다 [S1].
- CMake는 CUDA 컴파일러가 12.8 이상이면 `CUDA_SUPPORTED_ARCHS`에 `12.0`을 포함한다 [S2].
- 따라서 v0.11.0 기본 이미지/소스 빌드는 **SM 12.0 타깃을 포함**한다. 단, 배포 wheel이 어떤 CUDA로 빌드됐는지는 이미지/휠별로 확인해야 한다.

### 3.1 AWQ Marlin — 코드상 선택, 커널은 9.0+PTX

| 항목 | 근거 | 판정 |
|---|---|---|
| 최소 capability | `AWQMarlinConfig.get_min_capability()`가 `80` [S3] | sm_120 통과 |
| 런타임 호환성 | `is_awq_marlin_compatible()`가 `check_marlin_supported()` 호출 [S3] | sm_120 통과 |
| Marlin capability gate | `query_marlin_supported_quant_types()`는 `device_capability < 80`만 거부 [S4] | 상한 없음 |
| 네이티브 커널 | `MARLIN_ARCHS "8.0;8.7;9.0+PTX"` [S5] | **12.0 SASS 없음** |
| 문서 표 | Marlin (GPTQ/AWQ/FP8)는 Ampere/Ada/Hopper만 ✅, Blackwell 열 없음 [S6] | 공식 문서 미보증 |

**해석**: 코드는 sm_120에서 AWQ→Marlin 변환을 선택한다 [S3], [S4]. 그러나 빌드되는 Marlin 커널은 8.0/8.7/9.0+PTX뿐이라 [S5], sm_120에서는 **9.0 PTX를 드라이버가 JIT**하는 경로로 동작할 가능성이 높다. 이 JIT 동작은 **추정**이며, v0.11.0 소스만으로는 실측 확인이 없다. 네이티브 sm_120 SASS가 없다는 점은 확정이다.

- 현재 우리 모델 `Qwen/Qwen2.5-7B-Instruct-AWQ`는 AWQ 체크포인트이므로 이 경로를 탄다 (`docs/research/2026-11-speed/W09-workload.md:5`). 기동 로그에서 AWQ Marlin 선택/폴백 여부를 확인해야 한다 [S3].

### 3.2 FP8 W8A8 — 소스/빌드는 SM120, 문서는 Hopper/Ada까지

| 항목 | 근거 | 판정 |
|---|---|---|
| capability gate | `CudaPlatformBase.supports_fp8()`가 `has_device_capability(89)` [S7] | sm_120 통과 |
| SM120 전용 커널 | `SCALED_MM_ARCHS "12.0;12.0a"` + `scaled_mm_*_sm120_fp8.cu` + `-DENABLE_SCALED_MM_SM120=1` [S8] | **네이티브 커널 존재** |
| 공식 문서 | "only Hopper and Ada Lovelace GPUs are officially supported for W8A8" [S9] | 문서는 미보증 |
| 문서 주의 | "compute capability > 8.9 (Ada Lovelace, Hopper)" [S9] | 수치상 12.0은 통과하나 이름은 없음 |
| 호환표 | FP8 (W8A8)는 Ada/Hopper만 ✅, Blackwell 열 없음 [S6] | 문서 지연 |

**해석**: v0.11.0 소스와 CUDA 12.8 빌드는 **SM 12.0용 FP8 scaled_mm 커널을 실제로 컴파일한다** [S8]. 런타임 게이트도 8.9 이상이라 sm_120을 막지 않는다 [S7]. 반면 공식 문서는 Hopper/Ada까지만 보증한다 [S9]. 따라서 "**기술적으로 지원, 공식 보증은 아님**"이 정확한 표현이다. FP8 W8A8은 FP8 체크포인트가 필요하므로 AWQ 모델에 그대로 적용하는 옵션이 아니다.

### 3.3 NVFP4 / ModelOpt — SM120 전용 커널이 있으나 기능 리스크

| 항목 | 근거 | 판정 |
|---|---|---|
| SM120 NVFP4 커널 | `FP4_ARCHS "12.0;12.0a"` + `nvfp4_scaled_mm_sm120_kernels.cu` + `-DENABLE_NVFP4_SM120=1` [S10] | **네이티브 커널 존재** |
| FP4 fallback | `is_fp4_marlin_supported()`가 capability 80 이상 [S11] | sm_120 통과 |
| fallback 설명 | "For GPUs that lack FP4 hardware support ... Marlin ... weight-only FP4" [S11] | native 없을 때만 |
| ModelOpt 문서 | 문서 예시는 FP8이며 NVFP4 전용 설명은 없음 [S12] | 문서 부족 |
| SM120 실사용 이슈 | ModelOpt NVFP4가 SM120에서 invalid UTF-8을 낸다는 보고, `marlin`만 사용 가능 [S13] | **품질/백엔드 리스크** |
| MoE 백엔드 선택 | SM120/SM121에서 B12X 자동 선택 전 Marlin fallback 논의 [S14] | 개선 진행 중 |

**해석**: "NVFP4는 SM100 전용"이라는 통념은 v0.11.0 소스와 맞지 않는다. SM 12.0 전용 NVFP4 커널이 빌드된다 [S10]. 그러나 실제 SM120 사용자 보고에서 ModelOpt NVFP4 체크포인트가 깨진 UTF-8을 냈고, CUTLASS 계열 MoE 백엔드가 붕괴하며 `marlin`만 정상이라는 사례가 있다 [S13]. 즉 **커널 존재 ≠ 안전한 채택**이다. 우리 16GB 단일 카드에서 NVFP4는 용량상 매력적이지만, 품질 게이트 없이 채택하면 안 된다.

### 3.4 KV fp8 — sm_120에서는 Triton 경로, 이득은 용량

| 항목 | 근거 | 판정 |
|---|---|---|
| dtype 허용 | `CacheDType`에 `fp8`, `fp8_e4m3`, `fp8_e5m2` [S15] | 지원 |
| 문서 효과 | "approximately double the amount of space for KV cache allocation" [S16] | 용량 이득 |
| 문서 지연 | "no latency improvements ... does not yet include fused dequantization and attention" [S16] | 지연 이득 없음 |
| 스케일 | per-tensor만 지원 [S16] | 세밀 스케일 없음 |
| 백엔드 선택 | SM100이 아니고 fp8 KV면 `not is_device_capability(90)` → `TRITON_ATTN` [S17] | sm_120 기본 Triton |
| FlashAttention | `flash_attn_supports_fp8()`는 FA3 + major==9 [S18] | sm_120 불가 |
| Triton 구현 | fp8 KV를 view/scale해 `unified_attention` 호출 [S19] | sm_120 가능 |
| MLA 예외 | 기존 측정에서 TritonMLA + fp8 KV는 `NotImplementedError`, PR #35833 `merged=False` (`docs/research/2026-11-agentic-ide/gaps.md:211`) | MLA는 불가 |

**해석**: 비-MLA 모델(Qwen2.5-7B)에서 `--kv-cache-dtype fp8`을 켜면 sm_120에서는 **Triton attention 백엔드**가 선택된다 [S17]. Triton 구현은 fp8 KV를 명시적으로 처리한다 [S19]. FlashAttention 경로는 FA3+SM90 조건이라 sm_120에서 fp8 KV를 지원하지 않는다 [S18]. 따라서 "KV fp8 = 무조건 된다"가 아니라 "**비-MLA + Triton 조합이면 된다**"이다. MLA 모델은 별도 제약이 있다 (`gaps.md:211`).

## 4. 우리 환경 적용

| 선택지 | 우리 환경 적합성 | 적용 방법/주의 |
|---|---|---|
| AWQ Marlin (현행) | **적합** | 이미 AWQ 체크포인트다 (`W09-workload.md:5`). 기동 로그에서 Marlin 선택 확인. sm_120은 9.0 PTX JIT이므로 첫 컴파일/기동 지연을 측정한다 [S5]. |
| FP8 W8A8 | 조건부 | FP8 체크포인트가 필요하다. 7B FP8이 16GB 예산에 들어갈 가능성은 있으나(추정), 우리 모델은 AWQ라 교체 실험이다. 품질 게이트 없이 채택하지 않는다 [S9]. |
| NVFP4/ModelOpt | **보류** | SM120 커널은 있지만 [S10], ModelOpt NVFP4 품질 이슈가 보고됐다 [S13]. 16GB 용량 이점은 크지만, 먼저 한국어/코드 품질을 검증해야 한다. |
| KV fp8 | **1순위 실험** | `--kv-cache-dtype fp8` + 비-MLA 모델. sm_120에서는 Triton이 선택된다 [S17]. `calculate_kv_scales` 또는 보정된 scale을 검토한다 [S16]. VRAM free 282MiB(`docs/perf-baseline-2026-11-30.md:34`)를 개선할 수 있는 가장 직접적인 레버다. |

**실행 전 확인**:
1. `torch.cuda.get_device_capability()`가 `(12, 0)`인지.
2. 기동 로그에 `Using Triton backend`가 찍히는지 (fp8 KV) [S17].
3. AWQ Marlin이 `Using AWQ Marlin`/`awq_marlin`으로 선택되는지, 폴백 경고가 없는지 [S3].
4. KV fp8 사용 시 `k_scale`/`v_scale` 경고가 없는지 [S16].

## 5. 한계

- **실측 없음**. 서버 기동·양자화·벤치마크 금지 규칙에 따라, 커널이 실제로 우리 카드에서 도는지는 확인하지 않았다.
- **문서 지연**. 공식 호환표에 Blackwell 열이 없어 [S6], 문서만 보면 sm_120은 미지원처럼 보인다. 소스/빌드가 더 최신이다.
- **PTX JIT 추정**. Marlin의 9.0+PTX가 sm_120에서 JIT된다는 것은 PTX forward-compatibility에 기반한 추정이며, vLLM 소스에 명시된 보장이 아니다 [S5].
- **이슈 일반화 위험**. #54150은 GLM-5.3-Flash/RTX PRO 6000 SM120 사례이고 [S13], 우리 Qwen2.5-7B와 모델·커널 경로가 다르다. 그대로 우리 결과로 인용하면 안 된다.
- **KV fp8 품질**. per-tensor scale만 지원하고 융합 dequant-attention이 없어 [S16], 정확도·지연 효과는 모델별로 다르다. 기존 `calculate_kv_scales` 기본값도 확인해야 한다 [S15].
- **MLA 제약**. 우리가 MLA 모델로 옮기면 KV fp8은 별도 문제다 (`gaps.md:211`).

## 6. 반증

- **AWQ Marlin 반증**: 기동 로그에 "not supported by AWQMarlin. Falling back to unoptimized AWQ kernels"가 뜨면 [S3], Marlin이 선택되지 않은 것이다. 이 경우 성능 기대를 접어야 한다.
- **FP8 W8A8 반증**: FP8 체크포인트로 기동했는데 scaled_mm 커널 미로드/폴백 에러가 나면, SM120 커널 빌드가 없는 wheel일 수 있다. Dockerfile arch와 실제 wheel arch를 대조해야 한다 [S1], [S2].
- **NVFP4 반증**: NVFP4로 정상 텍스트가 나오더라도, 다국어/긴 출력에서 U+FFFD나 반복 붕괴가 나오면 채택 불가다 [S13]. "커널이 돌았다"만으로 통과시키지 않는다.
- **KV fp8 반증**: `--kv-cache-dtype fp8`에서 FlashAttention이 선택되거나 에러가 나면, sm_120 기본 선택(Triton)과 다르다 [S17]. 이 경우 `VLLM_ATTENTION_BACKEND=TRITON_ATTN`을 명시해 재현성을 확보해야 한다.
- **성능 반증**: KV fp8을 켰는데 VRAM free가 늘지 않으면, KV dtype이 실제로 적용되지 않았거나 다른 할당이 지배적인 것이다 [S16]. `vllm:cache_config_info`의 `cache_dtype`을 확인한다.

## 7. 결정 영향

1. **현행 AWQ Marlin 유지**. 우리 모델이 AWQ이므로 가장 비용이 낮다. sm_120 네이티브 커널이 아니라 PTX JIT일 수 있으므로 [S5], 기동/첫 요청 지연을 별도 지표로 기록한다.
2. **KV fp8을 16GB 대책의 1순위로 올린다**. 비-MLA Qwen2.5-7B에서 Triton 경로가 성립하고 [S17], [S19], 문서상 KV 용량이 약 2배가 된다 [S16]. 단 정확도 게이트와 `cache_dtype` 확인이 전제다.
3. **FP8 W8A8은 체크포인트 교체 실험으로 분리한다.** 소스/빌드는 SM120을 지원하지만 [S8], 공식 문서 보증이 없고 [S9], 우리 모델은 AWQ다.
4. **NVFP4는 "기술적으로 가능"과 "채택 가능"을 분리한다.** SM120 커널은 존재하지만 [S10], ModelOpt 품질 이슈 [S13] 때문에 품질 게이트 전에는 채택하지 않는다.
5. **MLA 모델로의 전환은 KV fp8 전략을 무효화할 수 있다.** 기존 측정의 TritonMLA fp8 미지원(`gaps.md:211`)을 전제로 재평가한다.

## 출처

- [S1] `docker/Dockerfile` — `ARG CUDA_VERSION=12.8.1`; `TORCH_CUDA_ARCH_LIST='7.0 7.5 8.0 8.9 9.0 10.0 12.0'`. 스냅샷 `S-quant-backends-metrics.md` §S8.
- [S2] `CMakeLists.txt` — CUDA >= 12.8이면 `CUDA_SUPPORTED_ARCHS`에 `12.0`. §S4.
- [S3] `vllm/model_executor/layers/quantization/awq_marlin.py` — `get_min_capability` 80; `is_awq_marlin_compatible`; `check_marlin_supported`. §S10.
- [S4] `vllm/model_executor/layers/quantization/utils/marlin_utils.py` — `device_capability < 80` 거부. §S9.
- [S5] `CMakeLists.txt` — `MARLIN_ARCHS "8.0;8.7;9.0+PTX"`. §S5.
- [S6] `docs/features/quantization/README.md` — Marlin/FP8 호환표, Blackwell 열 없음. §S12.
- [S7] `vllm/platforms/cuda.py` — `supports_fp8(): has_device_capability(89)`. §S1.
- [S8] `CMakeLists.txt` — `SCALED_MM_ARCHS "12.0;12.0a"`, `scaled_mm_*_sm120_fp8.cu`, `ENABLE_SCALED_MM_SM120`. §S6.
- [S9] `docs/features/quantization/fp8.md` — "only Hopper and Ada Lovelace GPUs are officially supported for W8A8"; "compute capability > 8.9". §S13.
- [S10] `CMakeLists.txt` — `FP4_ARCHS "12.0;12.0a"`, `nvfp4_scaled_mm_sm120_kernels.cu`, `ENABLE_NVFP4_SM120`. §S7.
- [S11] `vllm/.../utils/marlin_utils_fp4.py` — `is_fp4_marlin_supported()` 80; "For GPUs that lack FP4 hardware support ... Marlin". §S11.
- [S12] `docs/features/quantization/modelopt.md` — ModelOpt PTQ/FP8 예시. §S15.
- [S13] GitHub #54150 (open) — "ModelOpt NVFP4 checkpoints emit invalid UTF-8 byte tokens on SM120"; "marlin | the only usable path". `sources/vllm-features/issues-2026-12-02.md`.
- [S14] GitHub #54666 (open) — "Consider B12X in automatic NVFP4 MoE backend selection on SM120/SM121". 같은 파일.
- [S15] `vllm/config/cache.py` — `CacheDType = Literal["auto", "bfloat16", "fp8", "fp8_e4m3", "fp8_e5m2", "fp8_inc"]`. `sources/vllm-features/vllm__config__cache.py:25-26`.
- [S16] `docs/features/quantization/quantized_kvcache.md` — "approximately double the amount of space"; "no latency improvements"; per-tensor only. §S14.
- [S17] `vllm/platforms/cuda.py` — fp8 KV + not SM90 → `TRITON_ATTN`; `is_device_capability(100)`만 Blackwell 특수 경로. §S2.
- [S18] `vllm/attention/utils/fa_utils.py` — `flash_attn_supports_fp8()`가 FA3 + major==9. §S16.
- [S19] `vllm/v1/attention/backends/triton_attn.py` — fp8 KV view/scale 경로. §S17.
- 기존 측정/환경: `docs/research/2026-11-speed/W09-workload.md:5`; `docs/perf-baseline-2026-11-30.md:34`; `docs/research/2026-11-agentic-ide/gaps.md:211`.
