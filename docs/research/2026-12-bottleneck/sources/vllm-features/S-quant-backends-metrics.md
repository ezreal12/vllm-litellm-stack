# vLLM v0.11.0 — B2 소스 발췌 스냅샷

- tag: `v0.11.0`
- commit: `b8b302cde434df8c9289a2b465406b47ebab1c2d`
- fetch: 2026-12-02 (UTC), raw.githubusercontent.com / api.github.com
- 주의: 아래는 원문에서 **관련 구간만 그대로 옮긴 발췌**다. 생략은 `…`로 표시했다.
- 대용량 원문 전체는 저장하지 않았다(토큰 제약). 인용 위치는 원문 파일 경로와 심볼로 병기한다.

---

## S1. `vllm/platforms/cuda.py` — `supports_fp8`

```python
@classmethod
def supports_fp8(cls) -> bool:
    return cls.has_device_capability(89)
```

- 의미: compute capability 8.9 이상이면 True. SM 12.0은 통과한다.
- URL: https://github.com/vllm-project/vllm/blob/v0.11.0/vllm/platforms/cuda.py

## S2. `vllm/platforms/cuda.py` — `is_kv_cache_dtype_supported`

```python
fp8_attention = kv_cache_dtype.startswith("fp8")
attention_backend = envs.VLLM_ATTENTION_BACKEND
...
else:
    # Default to FlashAttention
    if attention_backend is None:
        attention_backend = "FLASH_ATTN"

    # All Blackwell backends support fp8
    if cls.is_device_capability(100):
        supported = True
    elif attention_backend == "FLASH_ATTN":
        if fp8_attention:
            from vllm.attention.utils.fa_utils import (
                flash_attn_supports_fp8)
            supported = flash_attn_supports_fp8()
        else:
            supported = True
    elif attention_backend == "FLASHINFER":
        supported = True
    elif attention_backend == "TRITON_ATTN":
        supported = cls.supports_fp8()
```

- 의미: `is_device_capability(100)`은 SM 10.0만 가리킨다. SM 12.0은 FlashAttention이면 `flash_attn_supports_fp8()`에, Triton이면 `supports_fp8()`에 의존한다.
- 같은 파일 `get_attn_backend_cls` 기본 선택:
```python
# Prefer FlashInfer for Blackwell GPUs if installed
if cls.is_device_capability(100):
    ...
# FlashAttention is the default for SM 8.0+ GPUs
if cls.has_device_capability(80):
    if (has_sink or
            use_fp8_kv_cache) and not cls.is_device_capability(90):
        logger.info_once("Using Triton backend on V1 engine.")
        return TRITON_ATTN
    elif is_default_backend_supported := is_attn_backend_supported(
            FLASH_ATTN_V1, head_size, dtype,
            allow_import_error=False):
        ...
        return FLASH_ATTN_V1
```
- 의미: SM 12.0 + fp8 KV cache는 `not is_device_capability(90)`이므로 Triton이 기본. bf16 KV는 FlashAttention이 기본(가능할 때).

## S3. `vllm/platforms/cuda.py` — ViT backend

```python
# For Blackwell GPUs, force TORCH_SDPA for now.
if cls.has_device_capability(100):
    return _Backend.TORCH_SDPA
```

- 의미: 여기서도 "Blackwell"은 SM 10.0만. SM 12.0은 이 분기를 타지 않는다.

## S4. `CMakeLists.txt` — CUDA arch list

```cmake
if(DEFINED CMAKE_CUDA_COMPILER_VERSION AND
   CMAKE_CUDA_COMPILER_VERSION VERSION_GREATER_EQUAL 12.8)
  set(CUDA_SUPPORTED_ARCHS "7.0;7.2;7.5;8.0;8.6;8.7;8.9;9.0;10.0;10.1;12.0")
else()
  set(CUDA_SUPPORTED_ARCHS "7.0;7.2;7.5;8.0;8.6;8.7;8.9;9.0")
endif()
```

- 의미: CUDA 12.8 이상으로 빌드하면 SM 12.0이 공식 arch 목록에 포함된다.

## S5. `CMakeLists.txt` — Marlin archs

```cmake
cuda_archs_loose_intersection(MARLIN_ARCHS "8.0;8.7;9.0+PTX" "${CUDA_ARCHS}")
...
message(STATUS "Building Marlin kernels for archs: ${MARLIN_ARCHS}")
```

- 의미: Marlin 커널은 8.0/8.7/9.0+PTX만 빌드한다. **12.0 네이티브 SASS는 없다.** SM 12.0에서는 9.0 PTX의 JIT 경로만 가능(추정).

## S6. `CMakeLists.txt` — FP8 SM120 scaled_mm

```cmake
# The cutlass_scaled_mm kernels for Geforce Blackwell SM120 ...
cuda_archs_loose_intersection(SCALED_MM_ARCHS "12.0;12.0a" "${CUDA_ARCHS}")
if(${CMAKE_CUDA_COMPILER_VERSION} VERSION_GREATER_EQUAL 12.8 AND SCALED_MM_ARCHS)
  set(SRCS
    "csrc/quantization/cutlass_w8a8/scaled_mm_c3x_sm120.cu"
    "csrc/quantization/cutlass_w8a8/c3x/scaled_mm_sm120_fp8.cu"
    "csrc/quantization/cutlass_w8a8/c3x/scaled_mm_blockwise_sm120_fp8.cu"
  )
  ...
  list(APPEND VLLM_GPU_FLAGS "-DENABLE_SCALED_MM_SM120=1")
```

## S7. `CMakeLists.txt` — NVFP4 SM120

```cmake
# The nvfp4_scaled_mm_sm120 kernels for Geforce Blackwell SM120 require
# CUDA 12.8 or later
cuda_archs_loose_intersection(FP4_ARCHS "12.0;12.0a" "${CUDA_ARCHS}")
if(${CMAKE_CUDA_COMPILER_VERSION} VERSION_GREATER_EQUAL 12.8 AND FP4_ARCHS)
  set(SRCS
    "csrc/quantization/fp4/nvfp4_quant_kernels.cu"
    "csrc/quantization/fp4/activation_nvfp4_quant_fusion_kernels.cu"
    "csrc/quantization/fp4/nvfp4_scaled_mm_sm120_kernels.cu")
  ...
  list(APPEND VLLM_GPU_FLAGS "-DENABLE_NVFP4_SM120=1")
```

- 의미: NVFP4는 SM 10.0 전용이 아니다. SM 12.0 전용 커널이 v0.11.0에 존재한다.

## S8. `docker/Dockerfile` — CUDA/arch/FlashInfer

```dockerfile
ARG CUDA_VERSION=12.8.1
...
ARG torch_cuda_arch_list='7.0 7.5 8.0 8.9 9.0 10.0 12.0'
ENV TORCH_CUDA_ARCH_LIST=${torch_cuda_arch_list}
...
ARG FLASHINFER_GIT_REF="v0.3.1"
ARG FLASHINFER_AOT_COMPILE=false
```

- 의미: v0.11.0 기본 이미지는 CUDA 12.8.1로 빌드되고 arch 목록에 12.0이 있다. FlashInfer는 기본 JIT 모드.
- URL: https://github.com/vllm-project/vllm/blob/v0.11.0/docker/Dockerfile

## S9. `vllm/.../utils/marlin_utils.py` — capability gate

```python
def query_marlin_supported_quant_types(...):
    if device_capability is None:
        capability_tuple = current_platform.get_device_capability()
        device_capability = (-1 if capability_tuple is None else
                             capability_tuple.to_int())

    if device_capability < 80:
        return []
```

- 의미: 하한만 80. 상한/제외 조건이 없어 SM 12.0은 코드 게이트를 통과한다.

## S10. `vllm/.../quantization/awq_marlin.py` — AWQ Marlin 선택

```python
@classmethod
def get_min_capability(cls) -> int:
    return 80

@classmethod
def is_awq_marlin_compatible(cls, quant_config: dict[str, Any]):
    ...
    if not current_platform.is_cuda():
        return False
    ...
    return check_marlin_supported(quant_type=cls.TYPE_MAP[num_bits],
                                  group_size=group_size,
                                  has_zp=zero_point)
```

- 의미: SM 12.0에서도 AWQ→Marlin 변환이 선택된다. 단 빌드된 커널은 S5 참조.

## S11. `vllm/.../utils/marlin_utils_fp4.py` — FP4 fallback

```python
def is_fp4_marlin_supported():
    return current_platform.has_device_capability(80)

...
# For GPUs that lack FP4 hardware support, we can leverage the
# Marlin kernel for fast weight-only FP4 quantization
```

- 의미: native FP4가 없는 GPU에서는 Marlin weight-only FP4로 fallback.

## S12. `docs/features/quantization/README.md` — 호환표

```markdown
| Implementation        | Volta   | Turing   | Ampere   | Ada   | Hopper   | ...
| Marlin (GPTQ/AWQ/FP8) | ❌      | ❌       | ✅︎       | ✅︎    | ✅︎       | ...
| FP8 (W8A8)            | ❌      | ❌       | ❌       | ✅︎    | ✅︎       | ...
```

- 의미: 표에 Blackwell(SM 10/12) 열이 없다. 문서상 "공식 지원"은 Ada/Hopper까지다.

## S13. `docs/features/quantization/fp8.md` — 문장

```markdown
Currently, only Hopper and Ada Lovelace GPUs are officially supported for W8A8.
...
FP8 computation is supported on NVIDIA GPUs with compute capability > 8.9 (Ada Lovelace, Hopper).
```

## S14. `docs/features/quantization/quantized_kvcache.md` — KV fp8

```markdown
The current FP8 KV cache implementation primarily benefits throughput by allowing approximately double the amount of space for KV cache allocation.
...
there are currently no latency improvements as the implementation does not yet include fused dequantization and attention operations.
```

## S15. `docs/features/quantization/modelopt.md` — ModelOpt

```markdown
The NVIDIA TensorRT Model Optimizer ... includes tools for Post-Training Quantization (PTQ) ...
...
llm = LLM(model=model_id, quantization="modelopt", trust_remote_code=True)
```

- 의미: ModelOpt 문서 예시는 FP8. NVFP4 전용 설명은 이 문서에 없다.

## S16. `vllm/attention/utils/fa_utils.py` — FA 버전/FP8/MLA

```python
fa_version = 3 if (device_capability.major == 9
                   and is_fa_version_supported(3)) else 2
...
if device_capability.major == 10 and fa_version == 3:
    ...
    fa_version = 2
...
def flash_attn_supports_fp8() -> bool:
    return get_flash_attn_version() == 3 and \
        current_platform.get_device_capability().major == 9

def flash_attn_supports_mla():
    ...
    return is_fa_version_supported(3) \
        and current_platform.get_device_capability()[0] == 9
```

- 의미: SM 12.0은 FA2 기본. FA FP8/MLA 지원 조건(major==9)에 걸리지 않는다.

## S17. `vllm/v1/attention/backends/triton_attn.py` — fp8 KV 경로

```python
def get_supported_dtypes(cls) -> list[torch.dtype]:
    return [torch.float16, torch.bfloat16, torch.float32]
...
if self.kv_cache_dtype.startswith("fp8"):
    key_cache = key_cache.view(self.fp8_dtype)
    value_cache = value_cache.view(self.fp8_dtype)
...
query, _ = ops.scaled_fp8_quant(...)
```

- 의미: Triton attention은 fp8 KV를 명시적으로 처리한다. capability 게이트는 없다.

## S18. `cmake/external_projects/vllm_flash_attn.cmake` — arch 전달

```cmake
if(VLLM_GPU_LANG STREQUAL "CUDA")
  foreach(_ARCH ${CUDA_ARCHS})
    string(REPLACE "." "" _ARCH "${_ARCH}")
    list(APPEND VLLM_GPU_ARCHES "${_ARCH}-real")
  endforeach()
endif()
```

- 의미: vLLM flash-attention fork도 상위 `CUDA_ARCHS`(12.0 포함)로 빌드된다.

## S19. `vllm/v1/metrics/stats.py` — PrefixCacheStats

```python
@dataclass
class PrefixCacheStats:
    reset: bool = False
    requests: int = 0
    # The number of queries in these requests. Note that "queries" here
    # means the number of tokens that were queried from the cache.
    queries: int = 0
    # The number of hits in these requests.
    hits: int = 0
```

## S20. `vllm/v1/metrics/stats.py` — timestamp/interval

```python
queued_ts: float = 0.0
scheduled_ts: float = 0.0
first_token_ts: float = 0.0
last_token_ts: float = 0.0
...
queued_time = req_stats.scheduled_ts - req_stats.queued_ts
prefill_time = req_stats.first_token_ts - req_stats.scheduled_ts
decode_time = req_stats.last_token_ts - req_stats.first_token_ts
inference_time = req_stats.last_token_ts - req_stats.scheduled_ts
```

## S21. `vllm/v1/metrics/stats.py` — FinishedRequestStats

```python
@dataclass
class FinishedRequestStats:
    e2e_latency: float = 0.0
    ...
    queued_time: float = 0.0
    prefill_time: float = 0.0
    inference_time: float = 0.0
    decode_time: float = 0.0
    mean_time_per_output_token: float = 0.0
```

## S22. `docs/design/metrics.md` — interval 정의

```markdown
- Queue interval - between `QUEUED` and most recent `SCHEDULED`.
- Prefill interval - between most recent `SCHEDULED` and the subsequent first `NEW_TOKENS`.
- Decode interval - between first (after the most recent `SCHEDULED`) and last `NEW_TOKENS`.
- Inference interval - between most recent `SCHEDULED` and last `NEW_TOKENS`.
- Inter-token interval - between successive `NEW_TOKENS`.
```

- TTFT: `relative to when the request was first received by the frontend (arrival_time)`.

## S23. `vllm/v1/metrics/loggers.py` — Prometheus 이름

```python
name="vllm:kv_cache_usage_perc"
name="vllm:prefix_cache_queries"
name="vllm:prefix_cache_hits"
name="vllm:time_to_first_token_seconds"
name="vllm:inter_token_latency_seconds"
name="vllm:request_queue_time_seconds"
name="vllm:request_prefill_time_seconds"
name="vllm:request_decode_time_seconds"
name="vllm:request_inference_time_seconds"
```

- `vllm:time_per_output_token_seconds`는 deprecated, `vllm:inter_token_latency_seconds`로 대체.

## S24. `docs/design/prefix_caching.md` / `vllm/v1/core/*` — APC

이 절의 인용은 `B-apc.md`와 `logs/w3.md`에 원문 경로·줄과 함께 기록했다.
