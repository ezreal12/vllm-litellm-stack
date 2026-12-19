# Ornith / IQuest 의 vLLM 지원과 sm_120 커널

- 작성: 2026-12-04, task `w3` (wave 1)
- 질문: Ornith-1.0-9B와 IQuest-Coder-V1 7B/14B는 **어느 vLLM 버전**부터, **어떤 PR/commit**으로, **어떤 아키텍처 경로**로 지원되는가. RTX 5060 Ti 16GB(sm_120)에서 어떤 커널이 실제로 쓰이는가.
- 원칙: 모델 카드·vLLM 소스·릴리스 노트·CMake 빌드 목록만 근거로 한다. 실행 부팅은 하지 않았다. 확인 불가는 **미확인**으로 적었다.

## 0. 결론 표

| 모델 | vLLM 네이티브 지원 | 첫 확인 버전 | PR / commit | tool parser | reasoning parser | 5×15K KV(산술) |
|---|---|---|---|---|---|---|
| Ornith-1.0-9B | Qwen3.5 아키텍처 경로 | registry v0.18.1, **카드 요구 v0.19.1** | 전용 PR 없음(검색) | `qwen3_xml` | `qwen3` | 2.34 GiB + linear state |
| IQuest-Coder-V1-7B-Instruct | `IQuestCoderForCausalLM` → Llama | **v0.14.1** | PR #31575 / `fe86be66` | `qwen3_coder` | Instruct는 설정 금지 | 4.10 GiB |
| IQuest-Coder-V1-14B-Instruct | `IQuestCoderForCausalLM` → Llama | **v0.14.1** | PR #31575 / `fe86be66` | `qwen3_coder` | Instruct는 설정 금지 | 8.20 GiB |

- vLLM **v0.11.0에는 세 모델 모두 없다**. Ornith의 `Qwen3_5ForConditionalGeneration`도, IQuest의 `IQuestCoderForCausalLM`도 registry에 없다. (V11 `vllm/model_executor/models/registry.py`에 두 문자열 없음)
- 16GB 적재는 **모델 가중치 양자화**가 선행 조건이다. Ornith bf16은 카드 기준 약 19GB다. (https://huggingface.co/ornith-ai/Ornith-1.0-9B)

## 1. 버전과 소스

| 표기 | 버전 | commit | 근거 |
|---|---|---|---|
| V11 | v0.11.0 | `b8b302cde434df8c9289a2b465406b47ebab1c2d` | `docs/research/2026-12-bottleneck/sources/vllm-core/` |
| V14 | v0.14.1 | release 2026-01-24 | https://github.com/vllm-project/vllm/releases/tag/v0.14.1 |
| V18 | v0.18.1 | release 2026-03-31 | https://github.com/vllm-project/vllm/releases/tag/v0.18.1 |
| V19 | v0.19.1 | `b1388b1fbf5aaef47937fabe98931211684666a6` | https://github.com/vllm-project/vllm/releases/tag/v0.19.1 |
| V20 | v0.20.2 | `bc150f50299199599673614f80d12a196f377655` | https://github.com/vllm-project/vllm/releases/tag/v0.20.2 |

V19/V20 소스 스냅샷: `.opencode/state/ornith-iquest/w3/src/v0.19.1/`, `.opencode/state/ornith-iquest/w3/src/v0.20.2/`.

---

## 2. Ornith-1.0-9B

### 2.1 모델 카드가 요구하는 것

- 카드: "**vLLM ≥ 0.19.1**", "SGLang ≥ 0.5.9". (https://huggingface.co/ornith-ai/Ornith-1.0-9B, fetched 2026-12-04)
- 카드의 vLLM 실행 예:

```
vllm serve deepreinforce-ai/Ornith-1.0-9B \
    --gpu-memory-utilization 0.90 \
    --enable-prefix-caching \
    --enable-auto-tool-choice --tool-call-parser qwen3_xml \
    --reasoning-parser qwen3
```

- 카드: "dense ~9B model (≈19 GB in bf16)"이며 "single 80GB GPU"에서 편하게 서빙한다고 적는다. 16GB에서는 4-bit 양자화가 필요하다. (같은 카드)

### 2.2 실제 아키텍처

`https://huggingface.co/deepreinforce-ai/Ornith-1.0-9B/raw/main/config.json` (fetch 2026-12-04):

| 항목 | 값 |
|---|---|
| `architectures` | `["Qwen3_5ForConditionalGeneration"]` |
| `model_type` | `qwen3_5` |
| `num_hidden_layers` | 32 |
| `layer_types` | linear_attention ×24 + full_attention ×8 (`full_attention_interval: 4`) |
| `num_attention_heads` | 16 |
| `num_key_value_heads` | 4 |
| `head_dim` | 256 |
| `max_position_embeddings` | 262,144 |
| `transformers_version` | 5.8.1 |
| vision | `vision_config` 존재 (멀티모달) |

즉 Ornith는 Qwen3.5 하이브리드(linear attention + full attention) 구조다. vLLM의 `Qwen3_5ForConditionalGeneration` 경로로 로드된다.

### 2.3 vLLM registry에서의 지원 시점

- V20 registry: `"Qwen3_5ForConditionalGeneration": ("qwen3_5", "Qwen3_5ForConditionalGeneration")`. (`vllm/model_executor/models/registry.py:540`)
- V19 registry: 같은 항목 존재. (`.../v0.19.1/vllm/model_executor/models/registry.py:515`)
- V18 registry: 존재. (같은 파일, v0.18.1에서 `Qwen3_5ForConditionalGeneration` 문자열 확인)
- V16 registry: 없음. (v0.16.0에서 문자열 확인 결과 False)
- V11 registry: 없음.

따라서 **아키텍처 자체는 v0.18.1부터** native registry에 있다. 카드가 v0.19.1을 요구하는 이유는 아키텍처가 아니라 **Transformers 버전** 때문이다.

### 2.4 왜 하필 0.19.1인가

- V19.0 `requirements/common.txt`: `transformers >= 4.56.0, < 5`.
- V19.1 `requirements/common.txt`: `transformers >= 4.56.0, != 5.0.*, != 5.1.*, != 5.2.*, != 5.3.*, != 5.4.*, != 5.5.0`.
- V19.1 릴리스 노트 첫 줄: "This is a patch release on top of `v0.19.0` with **Transformers v5.5.3 upgrade** and bug fixes for Gemma4". (https://github.com/vllm-project/vllm/releases/tag/v0.19.1)
- Ornith config의 `transformers_version`은 **5.8.1**이다.

즉 v0.19.0은 `transformers < 5`로 pin되어 Ornith config/tokenizer를 읽지 못할 수 있고, v0.19.1이 v5 계열을 허용하면서 카드 요구가 0.19.1이 된 것으로 해석된다. (해석은 `추정`, 근거는 위 두 requirement 파일과 릴리스 노트)

### 2.5 tool/reasoning parser

- `qwen3_xml` tool parser는 V20 `vllm/tool_parsers/__init__.py:141-143`에 등록되어 있다.
- `qwen3` reasoning parser는 V20 `vllm/reasoning/__init__.py:95-97`에 등록되어 있다.
- 카드의 `--tool-call-parser qwen3_xml`과 `--reasoning-parser qwen3` 조합은 이 등록과 일치한다.

### 2.6 Ornith 전용 PR

GitHub issue/PR 검색(`repo:vllm-project/vllm Ornith`)에서 제목이 Ornith인 PR은 확인되지 않았다. 검색 결과 23건은 대부분 무관한 버그/PR이었다. 즉 Ornith는 별도 모델 파일 없이 **Qwen3.5 공용 경로**로 지원된다. (검색: https://api.github.com/search/issues?q=repo%3Avllm-project%2Fvllm+Ornith, fetched 2026-12-04)

### 2.7 16GB 적재

- KV/token( full attention 8층만 ): `2 × 8 × 4 × 256 × 2 = 32,768 B = 32 KiB`.
- 5×15,360 = 76,800 토큰 → `76,800 × 32,768 = 2,516,582,400 B ≈ 2.34 GiB`. (`추정`)
- linear attention 24층의 recurrent state는 별도다. config의 key/value head 수는 확인했지만, vLLM 실제 할당량은 기동 로그 없이 단정하지 않는다(**미확인**).
- weights bf16 ≈19GB(카드) → 16GB에 안 들어간다. 4-bit로 줄여야 한다. 다만 공식 4-bit 체크포인트와 vLLM 양자화 지원 여부는 **미확인**이다.
- vision tower가 config에 포함되어 있어 text-only로 써도 weight memory가 늘 수 있다. 정확한 text-only 절감량은 **미확인**.

---

## 3. IQuest-Coder-V1 7B / 14B

### 3.1 모델 카드가 가리키는 PR

- IQuest 7B 카드: "Please refer to the [vLLM PR](https://github.com/vllm-project/vllm/pull/31575) for implementation details." (https://huggingface.co/IQuestLab/IQuest-Coder-V1-7B-Instruct, fetched 2026-12-04)
- 카드의 실행 예: `--tool-parser qwen3_coder` (7B/14B Instruct), 40B만 `qwen3`.
- 카드 경고: "**Do not set reasoning parser for Instruct LLMs**, otherwise it will cause unexpected errors".

### 3.2 PR #31575의 정확한 내용

GitHub API `https://api.github.com/repos/vllm-project/vllm/pulls/31575` (fetched 2026-12-04):

| 항목 | 값 |
|---|---|
| 제목 | `[Model] Support IQuestCoder model` |
| merged_at | **2026-01-08T14:42:57Z** |
| merge_commit_sha | **`fe86be66c555af2110f65318d006dc94f2bba2d2`** |
| base | `main` `1fb0209bbc476df3ddbe1dbbaf22fa57248cc8b1` |
| 변경 파일 | 4개, +605 / −0 |
| 파일 | `docs/models/supported_models.md`, `tests/models/registry.py`, `vllm/model_executor/models/iquest_loopcoder.py`(신규 595줄), `vllm/model_executor/models/registry.py` |

### 3.3 첫 릴리스와 registry 경로

- PR merge는 2026-01-08, v0.14.1은 2026-01-24. registry를 버전별로 확인한 결과:
  - v0.11.0: `IQuestCoderForCausalLM` 없음, `IQuestLoopCoderForCausalLM` 없음.
  - **v0.14.1: 둘 다 있음.**
  - v0.15.0, v0.16.0, v0.18.1, v0.19.1, v0.20.2: 둘 다 있음.
- 따라서 첫 native 지원 릴리스는 **v0.14.1**이다. (`vllm/model_executor/models/registry.py` 각 태그)
- V20 registry:
  - `"IQuestCoderForCausalLM": ("llama", "LlamaForCausalLM")` (`registry.py:145`)
  - `"IQuestLoopCoderForCausalLM": ("iquest_loopcoder", "IQuestLoopCoderForCausalLM")` (`registry.py:146`)

중요: **7B/14B Instruct는 Llama 구현을 그대로 쓴다.** `iquest_loopcoder.py`는 Loop 변형(40B 계열)용이다. 그래서 7B/14B는 별도 custom kernel이 필요 없다.

### 3.4 설정 파일

`https://huggingface.co/IQuestLab/IQuest-Coder-V1-7B-Instruct/raw/main/config.json`:

| 항목 | 7B | 14B |
|---|---:|---:|
| `architectures` | `IQuestCoderForCausalLM` | `IQuestCoderForCausalLM` |
| `model_type` | `iquestcoder` | `iquestcoder` |
| `num_hidden_layers` | 14 | 28 |
| `num_attention_heads` | 40 | 40 |
| `num_key_value_heads` | 8 | 8 |
| `head_dim` | 128 | 128 |
| `hidden_size` | 5120 | 5120 |
| `max_position_embeddings` | 131,072 | 131,072 |

(14B: `https://huggingface.co/IQuestLab/IQuest-Coder-V1-14B-Instruct/raw/main/config.json`)

### 3.5 올바른 CLI 플래그

IQuest 카드의 `--tool-parser`는 **v0.20.2 CLI에 존재하지 않는다**. V20 `cli_args.py`는 `--tool-call-parser`만 정의하고, `--enable-auto-tool-choice`가 `--tool-call-parser`를 요구한다. (`vllm/entrypoints/openai/cli_args.py:109-122`, `:374`)

따라서 카드 명령을 그대로 쓰면 실패한다. 올바른 형태:

```
vllm serve IQuestLab/IQuest-Coder-V1-7B-Instruct \
  --enable-auto-tool-choice --tool-call-parser qwen3_coder
```

`qwen3_coder`는 V20 `vllm/tool_parsers/__init__.py:137-139`에 등록되어 있다.

### 3.6 16GB 적재

- 7B KV/token: `2 × 14 × 8 × 128 × 2 = 57,344 B = 56 KiB`. 5×15,360 → **4.10 GiB**.
- 14B KV/token: `2 × 28 × 8 × 128 × 2 = 114,688 B = 112 KiB`. 5×15,360 → **8.20 GiB**.
- 7B bf16 weights ≈14GB, 4-bit ≈4GB. KV 4.10GiB + 4-bit 4GB + activation/CUDA graph ≈ 9~10GB → 16GB에서 가능성이 높다. (`추정`)
- 14B bf16 weights ≈28GB, 4-bit ≈7~8GB. KV 8.20GiB + 4-bit 8GB ≈ 16.2GB → 16GB 가용(약 14.4GiB)을 넘는다. 5×15K는 **어려움**. (`추정`, `docs/JOURNAL.md:107`의 8-bit 17.52GB 계산과 같은 방향)
- 두 모델 모두 4-bit 체크포인트의 vLLM·sm_120 지원은 **미확인**이다. IQuest는 Llama 경로라 AWQ/GPTQ 로더를 탈 수 있지만, sm_120에서 native SASS가 아니라 PTX 경로다(§4.3).

---

## 4. sm_120 커널

### 4.1 이 환경의 GPU

- RTX 5060 Ti 16GB, compute capability **12.0 (sm_120)**. (`docs/research/2026-12-bottleneck/E-hardware.md:1-3`, `:30-33`)
- NVIDIA CUDA GPU 표의 12.0 행은 Blackwell 세대를 나열한다. (https://developer.nvidia.com/cuda-gpus, fetched 2026-12-04: "12.0 ... RTX PRO 6000 Blackwell ...")

### 4.2 vLLM 0.20.2 빌드에 sm_120이 들어 있는가

V20 `CMakeLists.txt` (https://raw.githubusercontent.com/vllm-project/vllm/v0.20.2/CMakeLists.txt):

- `CUDA_SUPPORTED_ARCHS "7.5;8.0;8.6;8.7;8.9;9.0;10.0;11.0;12.0"` — **12.0 포함**. (`:100`)
- Marlin FP8: `MARLIN_FP8_ARCHS "8.9;12.0;12.1"`, 주석 "we only enable fp8 computation for SM89 (e.g., RTX 40x0) and 12.0 (e.g., RTX 50x0)". (`:370-371`)
- CUTLASS scaled_mm SM120 파일: `scaled_mm_c3x_sm120.cu`, `scaled_mm_sm120_fp8.cu`, `scaled_mm_blockwise_sm120_fp8.cu`. (`:744-752`)
- NVFP4 SM120: `nvfp4_scaled_mm_sm120_kernels.cu`, `ENABLE_NVFP4_SM120=1`, `ENABLE_CUTLASS_MOE_SM120=1`. (`:913-940`)

즉 v0.20.2 휠/이미지는 sm_120용 커널을 **빌드 대상에 포함**한다. 단, 이것은 "빌드에 포함"이지 "이 모델이 그 커널을 쓴다"와 같지 않다.

### 4.3 v0.11.0에도 이미 있었다

V11 `CMakeLists.txt`:

- `CUDA_SUPPORTED_ARCHS "7.0;7.2;7.5;8.0;8.6;8.7;8.9;9.0;10.0;10.1;12.0"` (`:90`)
- `scaled_mm_c3x_sm120.cu` 계열 빌드. (`:441-458`)
- `nvfp4_scaled_mm_sm120_kernels.cu` 빌드. (`:551-563`)

따라서 sm_120 커널 자체는 0.11.0에도 있었다. 0.19/0.20의 변화는 **첫 지원이 아니라 확장·수정**이다.

### 4.4 0.19/0.20에서 추가·수정된 sm_120 커널

| PR | 제목 | merge commit | 릴리스 |
|---|---|---|---|
| #37970 | `[Kernel] Optimize SM120 CUTLASS blockwise FP8 GEMM` | `e7221180e1d67a91e84a93aea08841fef8c67680` | v0.19.0 노트 |
| #37725 | `[Bugfix] Preserve CUDA arch suffix (a/f) for SM12x — fixes NVFP4 NaN on desktop Blackwell` | `4a76ad12e00109f3bb06ccbd7089fc3612564e31` | v0.19.0 노트 |
| #38325 | `[Kernel] Add swapAB support for SM120 CUTLASS blockwise FP8 GEMM` | `580090db6bcbb95ca9413ccf2d4d6726e6e69799` | v0.20.0 노트 |

- v0.19.0 릴리스 노트: "Blackwell: Optimized SM120 CUTLASS blockwise FP8 GEMM (#37970), fix NVFP4 NaN on desktop Blackwell (#37725)". (https://github.com/vllm-project/vllm/releases/tag/v0.19.0)
- v0.20.0 릴리스 노트: "NVIDIA: swapAB support for SM120 CUTLASS blockwise FP8 GEMM (#38325)". (https://github.com/vllm-project/vllm/releases/tag/v0.20.0)

### 4.5 모델별로 실제 쓰는 커널

| 모델/경로 | weights | attention | sm_120 관련 |
|---|---|---|---|
| Ornith-1.0-9B bf16 | bf16 GEMM (cuBLAS/CUTLASS) | FlashAttention2 (bf16) | 모델 전용 sm_120 커널 없음. 빌드 arch 12.0으로 컴파일된 일반 커널 |
| IQuest 7B/14B bf16 | bf16 GEMM | FlashAttention2 (bf16) | 위와 같음 |
| Qwen2.5-Coder-7B AWQ (현재) | AWQ Marlin | FlashAttention2 | Marlin은 `8.0+PTX` → sm_120에서 PTX JIT, native SASS 없음 |
| FP8 W8A8 (선택) | CUTLASS SM120 FP8 | — | 커널은 있으나 공식 지원은 Hopper/Ada만 |
| FP8 KV cache (선택) | — | Triton | 기존 실측에서 품질 붕괴(24/30→8/30) |

- bf16 attention이 FlashAttention2라는 것은 이 환경의 기존 조사 기록이다. (`docs/JOURNAL.md:98`)
- AWQ Marlin의 `8.0+PTX`와 "sm_120 네이티브 SASS 없음"은 V20 CMake `MARLIN_ARCHS "8.0+PTX"`(`:362-366`)와 기존 기록(`docs/JOURNAL.md:99`)이 일치한다.
- FP8 W8A8 공식 지원 범위: vLLM 0.20.2 문서는 "Currently, only Hopper and Ada Lovelace GPUs are officially supported for W8A8."라고 적는다. (https://docs.vllm.ai/en/v0.20.2/features/quantization/fp8.html, fetched 2026-12-04)
- 양자화 지원 표에도 sm_120 열은 없다. (https://docs.vllm.ai/en/v0.20.2/features/quantization/index.html, fetched 2026-12-04)

**판정:** Ornith/IQuest를 bf16으로 올리는 것은 sm_120 빌드 arch(12.0)와 맞는다. 그러나 16GB에 넣기 위한 AWQ/FP8/NVFP4 경로는 **공식 지원 표 기준으로 미확인**이며, 특히 FP8 W8A8은 Hopper/Ada만 공식 지원이다.

---

## 5. 16GB / 5×15K 판정 (산술)

| 모델 | KV/token | 5×15,360 KV | 4-bit weights(대략) | 16GB 판정 |
|---|---:|---:|---:|---|
| IQuest 7B | 56 KiB | 4.10 GiB | ~4 GB | 가능성 높음 (`추정`) |
| Ornith 9B | 32 KiB(full attn) | 2.34 GiB + linear state | ~5 GB | 조건부 (`추정`) |
| IQuest 14B | 112 KiB | 8.20 GiB | ~7~8 GB | 어려움 (`추정`) |

- KV 계산식: `2 × layers × kv_heads × head_dim × 2 bytes`.
- 4-bit weights는 파라미터 수 × 0.5바이트의 어림값이며, 실제 파일 크기·group size·embedding 공유에 따라 달라진다. **미확인**.
- CUDA graph·activation·linear state를 더하면 위 표보다 커진다. (§`native-vllm-core.md` 6.5)

## 6. 미확인 목록

1. Ornith linear attention state의 정확한 VRAM 바이트. 기동 로그의 `GPU KV cache size` 없이 단정하지 않는다.
2. Ornith 4-bit 체크포인트의 존재와 vLLM 로더 지원.
3. IQuest 7B/14B 4-bit 체크포인트의 품질·sm_120 성능.
4. Ornith/IQuest를 vLLM 0.19.1/0.20.2에서 실제 부팅한 로그. 이 문서는 소스·카드 근거만 있다.
5. `--tool-call-parser qwen3_xml`/`qwen3_coder`가 각 모델의 실제 출력 형식을 100% 파싱하는지. 카드의 benchmark parser 설정은 확인했지만 live 호출은 하지 않았다.

## 7. 공식 URL

- Ornith 카드: https://huggingface.co/ornith-ai/Ornith-1.0-9B
- Ornith config: https://huggingface.co/deepreinforce-ai/Ornith-1.0-9B/raw/main/config.json
- IQuest 7B: https://huggingface.co/IQuestLab/IQuest-Coder-V1-7B-Instruct
- IQuest 14B: https://huggingface.co/IQuestLab/IQuest-Coder-V1-14B-Instruct
- IQuest 7B config: https://huggingface.co/IQuestLab/IQuest-Coder-V1-7B-Instruct/raw/main/config.json
- IQuest 14B config: https://huggingface.co/IQuestLab/IQuest-Coder-V1-14B-Instruct/raw/main/config.json
- IQuest vLLM PR: https://github.com/vllm-project/vllm/pull/31575
- vLLM v0.14.1: https://github.com/vllm-project/vllm/releases/tag/v0.14.1
- vLLM v0.18.1: https://github.com/vllm-project/vllm/releases/tag/v0.18.1
- vLLM v0.19.1: https://github.com/vllm-project/vllm/releases/tag/v0.19.1
- vLLM v0.20.0: https://github.com/vllm-project/vllm/releases/tag/v0.20.0
- vLLM v0.20.2: https://github.com/vllm-project/vllm/releases/tag/v0.20.2
- SM120 FP8 PR: https://github.com/vllm-project/vllm/pull/37970
- SM12x NVFP4 NaN fix: https://github.com/vllm-project/vllm/pull/37725
- SM120 swapAB PR: https://github.com/vllm-project/vllm/pull/38325
- NVIDIA CUDA GPU 표: https://developer.nvidia.com/cuda-gpus
- FP8 W8A8 문서: https://docs.vllm.ai/en/v0.20.2/features/quantization/fp8.html
- 양자화 지원 표: https://docs.vllm.ai/en/v0.20.2/features/quantization/index.html
