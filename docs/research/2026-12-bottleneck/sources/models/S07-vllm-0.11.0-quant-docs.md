# S07 — vLLM v0.11.0 양자화·KV 공식 문서 발췌 스냅샷

- 기준: **v0.11.0** 태그. 문서 페이지 게시일은 각 절에 적었다.
- fetch일: 2026-12-02 (KST)
- 유형: 1차(vllm-project)

## 7-1. Quantization index

- URL: https://docs.vllm.ai/en/v0.11.0/features/quantization/index.html (페이지 표기 2025-09-13)
- 지원표(축자): "AWQ | ❌ | ✅︎ | ✅︎ | ✅︎ | ✅︎ | ❌ | ✅︎ | ❌ | ✅︎ | ❌"
- 지원표(축자): "FP8 (W8A8) | ❌ | ❌ | ❌ | ✅︎ | ✅︎ | ✅︎ | ❌ | ❌ | ❌ | ❌"
- 지원표(축자): "INT8 (W8A8) | ❌ | ✅︎ | ✅︎ | ✅︎ | ✅︎ | ❌ | ❌ | ❌ | ✅︎ | ✅︎"
- 지원표(축자): "Marlin (GPTQ/AWQ/FP8) | ❌ | ❌ | ✅︎ | ✅︎ | ✅︎ | ❌ | ❌ | ❌ | ❌ | ❌"
- 열 정의(축자): "Volta refers to SM 7.0, Turing to SM 7.5, Ampere to SM 8.0/8.6, Ada to SM 8.9, and Hopper to SM 9.0."
- **sm_120 열 없음.** 표는 SM 9.0에서 끝난다.
- NVFP4 항목 **없음**.

## 7-2. FP8 W8A8

- URL: https://docs.vllm.ai/en/v0.11.0/features/quantization/fp8.html (2025-08-22)
- 축자: "FP8 computation is supported on NVIDIA GPUs with compute capability > 8.9 (Ada Lovelace, Hopper)."
- 축자: "Ampere GPUs are supported for W8A16 (weight-only FP8) utilizing Marlin kernels."
- 축자: "2x reduction in model memory requirements and up to a 1.6x improvement in throughput with minimal impact on accuracy"
- 축자: "FP8 models will run on compute capability > 8.0 (Ampere) as weight-only W8A16"
- 해석: sm_120(12.0)은 수치상 >8.9이지만 **공식 열거 대상이 아니다.** 0.11.0 문서만으로는 sm_120 W8A8 보장 불가.

## 7-3. INT8 W8A8

- URL: https://docs.vllm.ai/en/v0.11.0/features/quantization/int8.html (2025-08-22)
- 축자: "INT8 computation is supported on NVIDIA GPUs with compute capability > 7.5 (Turing, Ampere, Ada Lovelace, Hopper, Blackwell)."
- **Blackwell을 명시**한다. sm_120은 Blackwell 계열이므로 FP8보다 근거가 강하다.
- 레시피(축자): `SmoothQuantModifier(smoothing_strength=0.8)` + `GPTQModifier(..., scheme="W8A8")`

## 7-4. Quantized KV Cache (FP8)

- URL: https://docs.vllm.ai/en/v0.11.0/features/quantization/quantized_kvcache.html (2025-07-30)
- 축자: "Quantizing the KV cache to FP8 reduces its memory footprint."
- 축자: "only per-tensor (scalar) scaling factors are supported"
- 축자: "approximately double the amount of space for KV cache allocation"
- 축자: "there are currently no latency improvements as the implementation does not yet include fused dequantization and attention operations"
- 축자: "FP8 E4M3 quantization typically only minimally degrades inference accuracy"
- 사용법(축자): `kv_cache_dtype="fp8"`, `calculate_kv_scales=True`
- 지원 형식(축자): `"fp8"`/`"fp8_e4m3"` CUDA 11.8+, `"fp8_e5m2"` CUDA 11.8+
- 해석: 0.11.0의 KV 양자화는 **FP8 per-tensor만**. KIVI/KVQuant류 2~4bit per-channel KV는 네이티브 지원 없음.

## 7-5. NVIDIA TensorRT Model Optimizer (NVFP4 관련)

- URL: https://docs.vllm.ai/en/v0.11.0/features/quantization/modelopt.html (2025-07-08)
- 축자: "It includes tools for Post-Training Quantization (PTQ) and Quantization Aware Training (QAT)"
- 축자: `quantization="modelopt"`
- **NVFP4 명시 없음.** FP8 예제만 있다.
- 결론: 0.11.0 문서 기준 NVFP4는 vLLM 공식 경로로 문서화되지 않았다.

## 인용 후보

1. "FP8 computation is supported on NVIDIA GPUs with compute capability > 8.9 (Ada Lovelace, Hopper)."
2. "INT8 computation is supported on NVIDIA GPUs with compute capability > 7.5 (Turing, Ampere, Ada Lovelace, Hopper, Blackwell)."
3. "there are currently no latency improvements as the implementation does not yet include fused dequantization and attention operations"
4. "only per-tensor (scalar) scaling factors are supported"
