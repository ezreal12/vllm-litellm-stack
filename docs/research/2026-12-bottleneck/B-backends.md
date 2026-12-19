# B-backends — FlashAttention / FlashInfer / Triton / FlexAttention on sm_120 (vLLM v0.11.0)

- 기준: vLLM `v0.11.0`, commit `b8b302cde434df8c9289a2b465406b47ebab1c2d`
- 수집일: 2026-12-02
- 원문 스냅샷: `sources/vllm-features/S-quant-backends-metrics.md` (cuda.py, fa_utils.py, triton_attn.py, CMake/Dockerfile)
- 실행 금지: 서버 기동·벤치마크 없이 소스/문서/기존 측정만 대조했다.

## 1. 질문

1. vLLM v0.11.0은 sm_120(RTX 5060 Ti, compute 12.0)에서 **어떤 attention 백엔드를 기본 선택**하는가?
2. FlashAttention / FlashInfer / Triton / FlexAttention 각각의 **sm_120 지원 상태**는 무엇인가?
3. 기존 측정(`docs/perf-baseline-2026-11-30.md`, `gaps.md`)과 문서가 **일치**하는가?
4. 우리 5동시·32k 워크로드에서 백엔드는 어떤 **교란 변수**인가?

## 2. 방법

- `vllm/platforms/cuda.py`의 `get_attn_backend_cls()`와 `is_kv_cache_dtype_supported()`를 읽고, sm_120이 어느 분기를 타는지 추적했다.
- `vllm/attention/utils/fa_utils.py`에서 FlashAttention 버전/FP8/MLA 조건을 확인했다.
- `vllm/v1/attention/backends/triton_attn.py`에서 fp8 KV 처리와 capability 게이트 유무를 확인했다.
- `cmake/external_projects/vllm_flash_attn.cmake`와 `docker/Dockerfile`에서 vLLM FlashAttention fork의 빌드 arch를 확인했다.
- 기존 측정은 `docs/perf-baseline-2026-11-30.md`와 `docs/research/2026-11-agentic-ide/gaps.md`만 인용했다.

## 3. 근거

### 3.1 핵심: vLLM의 "Blackwell" 분기는 SM 10.0만 가리킨다

`cuda.py`의 기본 선택은 다음 순서다 [S1].

```python
# Prefer FlashInfer for Blackwell GPUs if installed
if cls.is_device_capability(100):
    ... return FLASHINFER_V1
# FlashAttention is the default for SM 8.0+ GPUs
if cls.has_device_capability(80):
    if (has_sink or use_fp8_kv_cache) and not cls.is_device_capability(90):
        return TRITON_ATTN
    elif is_attn_backend_supported(FLASH_ATTN_V1, ...):
        return FLASH_ATTN_V1
```

- `is_device_capability(100)`은 **SM 10.0**만 참이다. sm_120은 이 분기를 타지 않는다 [S1].
- 따라서 sm_120은 "SM 8.0 이상" 일반 경로로 내려간다 [S1].
- ViT 백엔드도 `has_device_capability(100)`일 때만 TORCH_SDPA를 강제한다 [S2]. sm_120은 해당 없음.

**결론**: vLLM v0.11.0에서 "Blackwell 최적화"로 분류되는 것은 데이터센터 Blackwell(SM 10.0)이고, 소비자 Blackwell(sm_120)은 **일반 Ampere+ 경로**다. 이 차이가 백엔드 선택의 핵심 delta다.

### 3.2 FlashAttention — bf16 기본, FP8/MLA는 불가

| 항목 | 근거 | 판정 |
|---|---|---|
| 버전 선택 | `fa_version = 3 if major == 9 and supported else 2` [S3] | sm_120은 **FA2** |
| SM10 예외 | `major == 10 and fa_version == 3` → FA2 [S3] | sm_120에는 해당 없음 |
| FP8 지원 | `flash_attn_supports_fp8()` = FA3 + `major == 9` [S3] | sm_120 **불가** |
| MLA 지원 | `flash_attn_supports_mla()` = FA3 + `major == 9` [S3] | sm_120 **불가** |
| 빌드 arch | vllm-flash-attn도 `CUDA_ARCHS`(12.0 포함)로 빌드 [S4] | **커널 빌드는 가능** |
| vLLM 기본 | SM8.0+에서 bf16이면 FlashAttention 기본 [S1] | sm_120 bf16 기본 |

**해석**: sm_120에서 FlashAttention은 **FA2(bf16)** 로 동작한다. 빌드 대상 arch에 12.0이 포함되지만 [S4], 실제 FA2 커널의 sm_120 실행은 별도 확인이 필요하다. FP8 KV와 MLA는 FA3+SM90 조건이라 sm_120에서 지원되지 않는다 [S3]. 따라서 "FlashAttention이 sm_120에서 안 된다"는 틀리고, "**FA2 bf16은 되고 FA3 기능(FP8/MLA)은 안 된다**"가 정확하다.

### 3.3 FlashInfer — 동작 사례는 있으나 기본 선택은 아님

| 항목 | 근거 | 판정 |
|---|---|---|
| vLLM 기본 선택 | SM100에서만 FlashInfer 우선 [S1] | sm_120 기본 아님 |
| 이미지 설치 | Dockerfile이 FlashInfer `v0.3.1`을 설치, 기본 JIT 모드 [S5] | 사용 가능 |
| AOT arch | AOT 옵션 시 `7.5 8.0 8.9 9.0a 10.0a 12.0` [S5] | 12.0 포함 |
| SM120 실사용 | 2×RTX 5070 Ti 16GB(SM120)에서 `FLASHINFER` 선택·176k prefill 측정 [S6] | **동작 보고 있음** |

**해석**: FlashInfer는 vLLM이 sm_120에서 자동 선택하지 않는다 [S1]. 그러나 Dockerfile이 JIT 모드로 설치하고 [S5], 실제 SM120 사용자가 `FLASHINFER`를 선택해 장문 prefill을 측정한 사례가 있다 [S6]. 즉 "**강제하면 쓸 수 있지만 기본은 아니다**". JIT 모드이므로 첫 실행 컴파일 비용이 발생할 수 있다 [S5].

### 3.4 Triton — sm_120에서 fp8 KV의 기본

| 항목 | 근거 | 판정 |
|---|---|---|
| fp8 KV 기본 | `use_fp8_kv_cache and not capability(90)` → `TRITON_ATTN` [S1] | sm_120 + fp8 KV 기본 |
| capability gate | `supports_fp8()`는 8.9 이상 [S7] | sm_120 통과 |
| fp8 KV 구현 | `key_cache.view(fp8_dtype)`, `scaled_fp8_quant` [S8] | 명시적 지원 |
| dtype | `float16, bfloat16, float32` [S8] | bf16 지원 |
| 기존 측정 | sm_120에서 `Using Triton MLA backend on V1 engine.` (`gaps.md:181`) | **동작 확인** |

**해석**: Triton은 sm_120에서 **fp8 KV의 기본 백엔드**다 [S1]. 구현이 fp8 KV를 직접 처리하고 [S8], 기존 MLA 측정에서도 sm_120에서 Triton MLA가 선택된 기록이 있다 (`gaps.md:181`). 단 그 기록은 MLA 경로이고, 우리 Qwen2.5-7B는 non-MLA다. non-MLA TritonAttention의 sm_120 실측은 아직 없다.

### 3.5 FlexAttention — sm_120 기본 후보가 아님

- FlexAttention은 "older GPUs"의 기본으로만 등장한다 [S1]. SM8.0+ 분기에서 선택되지 않는다.
- 따라서 sm_120에서 FlexAttention은 **자동 선택 대상이 아니다**. 강제로 쓸 수는 있지만, 우리 후보에서는 제외하는 것이 맞다.

### 3.6 백엔드 요약표

| 백엔드 | sm_120 빌드 | vLLM 자동 선택 | bf16 | fp8 KV | MLA | 판정 |
|---|---|---|---|---|---|---|
| FlashAttention (FA2) | O (arch 12.0) [S4] | **O (bf16 기본)** [S1] | O | X [S3] | X [S3] | bf16 기본 |
| FlashInfer | O (JIT/AOT 12.0) [S5] | X (SM100만) [S1] | O | O [S7] | 모델별 | 강제 실험 |
| Triton | O (JIT) | **O (fp8 KV)** [S1] | O [S8] | O [S8] | O (기존 측정) | fp8 KV 기본 |
| FlexAttention | O | X [S1] | O | 미확인 | 미확인 | 후보 제외 |

### 3.7 기존 측정과 문서 대조

- 기준선은 vLLM v0.11.0, `Qwen/Qwen2.5-7B-Instruct-AWQ`, 32k, 5 slots, RTX 5060 Ti 16GB다 (`W09-workload.md:5`). 이 조건은 bf16 KV이므로, 위 로직상 **FlashAttention(FA2) 기본**이 예상된다 [S1], [S3]. 다만 기준선 문서는 attention 백엔드 이름을 명시하지 않는다 (`docs/perf-baseline-2026-11-30.md:5-7`). 따라서 백엔드는 **미확인 변수**다.
- 기준선 수치: 5×24k 스트림 최저 32.82 tok/s, ITL p95 27.44ms, 단일 512/256 TTFT p95 230.56ms, VRAM free 282MiB (`docs/perf-baseline-2026-11-30.md:29-34`). 이 수치는 백엔드가 무엇이든 **그 백엔드에서의 결과**이므로, 백엔드를 바꾸면 재측정 없이 비교하면 안 된다.
- prefix 캐시 콜드/웜 TTFT 12배 차이 (`docs/perf-baseline-2026-11-30.md:65`)는 백엔드 차이가 아니라 캐시 상태 차이다. 백엔드 비교 시 캐시 상태를 고정해야 한다.
- MLA 경로에서는 sm_120에서 Triton MLA가 선택됐고 (`gaps.md:181`), fp8 KV는 `NotImplementedError`로 막혔다 (`gaps.md:211`). 이는 "Triton이 sm_120에서 동작한다"는 증거이면서, "MLA+fp8 KV는 별도 제약"이라는 증거다.
- 문서상 FlashAttention은 SM8.0+ 기본, FlashInfer는 Blackwell(SM10.0) 기본이다 [S1]. 소비자 Blackwell(sm_120)을 "Blackwell"로 읽으면 문서와 코드가 어긋난다. 이것이 문서 대조의 핵심 delta다.

## 4. 우리 환경 적용

1. **기준선 백엔드를 먼저 식별한다.** 기동 로그의 `Using ... backend on V1 engine.`를 기록한다 [S1]. 이 값이 없으면 이후 TTFT/ITL 비교는 백엔드 교란을 통제하지 못한다.
2. **bf16 KV면 FlashAttention(FA2)를 기본으로 둔다.** sm_120에서 자동 선택되고 [S1], 빌드 arch도 포함된다 [S4]. 단 FA3 기능(FP8/MLA)은 기대하지 않는다 [S3].
3. **KV fp8을 켜면 Triton이 기본이 된다.** `--kv-cache-dtype fp8`에서 `Using Triton backend`가 찍히는지 확인한다 [S1]. FlashAttention fp8을 기대하면 안 된다 [S3].
4. **FlashInfer는 강제 실험으로만 둔다.** `VLLM_ATTENTION_BACKEND=FLASHINFER`로 선택하고, JIT 컴파일 비용과 첫 요청 지연을 별도로 잰다 [S5]. SM120 실사용 보고가 있지만 [S6], 우리 모델·헤드 크기에서 재현은 미확인이다.
5. **FlexAttention은 후보에서 제외한다.** sm_120 자동 선택 대상이 아니다 [S1].
6. **백엔드 A/B는 캐시 상태를 고정해 비교한다.** 콜드/웜 TTFT 차이가 12배였으므로 (`docs/perf-baseline-2026-11-30.md:65`), 백엔드 효과와 APC 효과를 분리해야 한다.

## 5. 한계

- **실측 없음**. 백엔드별 sm_120 성능은 재지 않았다. 소스 선택 로직과 기존 측정의 간접 증거만 있다.
- **버전 고정**. vLLM v0.11.0의 vllm-flash-attn fork commit(`ee4d25bd...`) [S4]과 FlashInfer v0.3.1 [S5] 기준이다. main/다른 wheel에서는 달라질 수 있다.
- **"Blackwell" 명명 혼란**. 코드의 `is_device_capability(100)`은 SM10.0이고, sm_120은 소비자 Blackwell이지만 코드상 일반 경로다 [S1]. 문서를 읽을 때 이 구분이 필요하다.
- **FlashInfer 증거의 비대칭**. SM120 실사용 보고 [S6]는 특정 모델/드라이버/이미지 사례이고, 우리 Qwen2.5-7B-AWQ에서의 재현은 미확인이다.
- **Triton MLA와 non-MLA의 차이**. 기존 Triton 동작 증거는 MLA 경로(`gaps.md:181`)다. non-MLA TritonAttention의 sm_120 동작은 별도 확인이 필요하다.
- **FP8 KV의 정확도**. 백엔드가 돌아도 KV fp8 품질은 별도 문제다 (`B-quant-kernels.md` 참조).

## 6. 반증

- **반증 1**: sm_120 기동 로그에 "Using FlashInfer backend ... Blackwell (SM 10.0)"가 찍힌다. → 코드의 `is_device_capability(100)` 분기와 모순된다 [S1]. 로그가 실제 capability를 잘못 표기했거나, 다른 vLLM 버전/패치일 수 있다.
- **반증 2**: `--kv-cache-dtype fp8`에서 FlashAttention이 선택된다. → `use_fp8_kv_cache and not capability(90)` → Triton이라는 코드와 모순된다 [S1]. 이 경우 `VLLM_ATTENTION_BACKEND`가 명시됐는지 확인한다.
- **반증 3**: FlashAttention으로 fp8 KV가 동작한다. → `flash_attn_supports_fp8()`의 FA3+major9 조건과 모순된다 [S3]. 다른 커널/포크가 개입했을 수 있다.
- **반증 4**: Triton이 sm_120에서 에러 없이 동작하지 않는다. → 기존 MLA 측정(`gaps.md:181`)은 모델별 예외일 수 있다. non-MLA에서 재현 실패하면 "Triton 전반 지원"으로 일반화하면 안 된다.
- **반증 5**: 백엔드를 바꿨는데 TTFT/ITL이 그대로다. → 워크로드가 prefill/decode 병목이 아니거나, 측정 조건(캐시·배치·클럭)이 달라진 것이다 (`docs/perf-baseline-2026-11-30.md:65`).

## 7. 결정 영향

1. **기준선의 백엔드 미기재를 리스크로 등록한다.** 이후 모든 성능 비교는 백엔드·캐시 상태를 함께 기록해야 한다 [S1]. 그렇지 않으면 TTFT/ITL 변화의 원인을 잘못 귀속한다.
2. **bf16 기본은 FlashAttention(FA2)로 고정한다.** sm_120에서 자동 선택되고 [S1], 빌드도 포함된다 [S4]. FA3 기능은 요구하지 않는다 [S3].
3. **KV fp8 실험은 Triton 전제로 설계한다.** FlashAttention fp8을 전제로 한 실험은 sm_120에서 성립하지 않는다 [S3]. `Using Triton backend` 로그를 게이트로 삼는다 [S1].
4. **FlashInfer는 "기본"이 아니라 "비교 실험"으로 둔다.** 자동 선택되지 않으므로 [S1], 강제 선택과 JIT 비용 측정이 필요하다 [S5]. SM120 사례 [S6]는 참고하되 우리 모델에서 재현한다.
5. **FlexAttention은 후보에서 제외한다.** sm_120 기본 경로가 아니다 [S1].
6. **MLA 모델은 백엔드 전략을 다시 짠다.** sm_120 MLA는 Triton MLA가 선택된 기록이 있고 (`gaps.md:181`), fp8 KV는 막혀 있다 (`gaps.md:211`). non-MLA와 같은 결론을 적용하면 안 된다.

## 출처

- [S1] `vllm/platforms/cuda.py` — `get_attn_backend_cls()`의 SM100 FlashInfer, SM8.0+ FlashAttention, fp8 KV→Triton 분기. 스냅샷 `S-quant-backends-metrics.md` §S2.
- [S2] `vllm/platforms/cuda.py` — `get_vit_attn_backend()`의 `has_device_capability(100)` TORCH_SDPA. §S3.
- [S3] `vllm/attention/utils/fa_utils.py` — `get_flash_attn_version()`, `flash_attn_supports_fp8()`, `flash_attn_supports_mla()`. §S16.
- [S4] `cmake/external_projects/vllm_flash_attn.cmake` — `CUDA_ARCHS`를 `VLLM_GPU_ARCHES`로 전달. §S18.
- [S5] `docker/Dockerfile` — `FLASHINFER_GIT_REF=v0.3.1`, `FLASHINFER_AOT_COMPILE=false`, AOT arch `12.0`. §S8.
- [S6] GitHub #53787 (open) — 2×RTX 5070 Ti 16GB SM120, `FLASHINFER`, 176k prefill. `sources/vllm-features/issues-2026-12-02.md`.
- [S7] `vllm/platforms/cuda.py` — `supports_fp8(): has_device_capability(89)`. §S1.
- [S8] `vllm/v1/attention/backends/triton_attn.py` — fp8 KV view/scale, supported dtypes. §S17.
- 기존 측정: `docs/perf-baseline-2026-11-30.md:5-7`, `:29-34`, `:65`; `docs/research/2026-11-agentic-ide/gaps.md:181`, `:211`; `docs/research/2026-11-speed/W09-workload.md:5`.
