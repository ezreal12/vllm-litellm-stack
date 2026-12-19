# URL-STATUS — SOURCES.md·sources/ 고유 URL fetch 시점 상태 (w7b)

- 작성: w7b · 2026-12-02
- 대상: `SOURCES.md` 와 `sources/**/*.md` 에 등장하는 **고유 URL 98개**(실URL 97 + 템플릿 자리표시자 1) + V01~V21 원문 URL 확장 21개 + 로그에만 기록된 실패 URL 9건.
- fetch 시점: 별도 표기가 없으면 2026-12-02(KST). 상태는 **fetch 시점 기준**이며, 라이브 재확인은 아래에 명시한 1건만 했다.
- 상태 정의:
  - `200 (스냅샷)` = `sources/` 에 그 URL의 내용 스냅샷이 있다.
  - `200 (live)` = 스냅샷은 없지만 이번 작업에서 `webfetch` 로 200 을 확인했다.
  - `404` / `401` / `403` = 로그(`logs/w*.md`)에 그 상태가 기록되어 있다.
  - `미확인` = 스냅샷·로그가 모두 없어 확인하지 못했다(사유 병기).
- 범위 밖(의도적 제외): `.html` 스냅샷 **내부**의 내비게이션·광고 링크. 이는 출처 URL이 아니라 페이지 내부 링크이므로 고유 URL 집합에서 뺐다.
- 실행 금지 준수: 측정·서버 기동·docker·벤치마크·프로파일링·양자화/학습 실행 없음. `webfetch` 1회(§A-2 function-calling)만 사용.

## 1. 질문

`SOURCES.md` 와 `sources/` 가 참조하는 고유 URL 각각은 fetch 시점에 어떤 상태였는가? 스냅샷이 있는 URL과 실패(404/401/403)한 URL을 구분할 수 있는가?

## 2. 방법

1. `SOURCES.md` + `sources/**/*.md` 에서 `https?://…` 정규식으로 URL을 추출하고 중복을 제거했다(98개).
2. 각 URL을 `sources/` 스냅샷 파일과 대응시켰다. 스냅샷이 있으면 `200 (스냅샷)`.
3. `logs/w1.md`~`w6.md` 에서 404/401/403 기록을 찾아 해당 URL에 표시했다(→ §D 부록).
4. 스냅샷·로그가 모두 없는 URL은 `webfetch` 로 확인하고, 실패하면 `미확인`+사유를 적었다.

## 3. A. Google / 라이선스 / 논문

| # | URL | 상태 | 근거 |
|---|---|---|---|
| A-1 | https://ai.google.dev/gemma/docs/core/model_card_3 | 200 (스냅샷) | `sources/models/S04-gemma-3-4b-it.md` |
| A-2 | https://ai.google.dev/gemma/docs/function-calling | 200 (live) | `webfetch` 2026-12-02 성공(페이지 반환). 스냅샷은 없음 |
| A-3 | https://ai.google.dev/gemma/terms | 200 (스냅샷) | `S04`, `S12` |
| A-4 | https://github.com/meta-llama/llama-models/blob/main/models/llama3_2/LICENSE | 200 (스냅샷) | `S05`, `S12` |
| A-5 | https://raw.githubusercontent.com/meta-llama/llama-models/main/models/llama3_2/MODEL_CARD.md | 200 (스냅샷) | `S05` |
| A-6 | https://www.usenix.org/conference/osdi22/presentation/yu | 200 (스냅샷) | `sources/external/papers/orca_osdi22.md` |

### A-7. arXiv 초록 (15개)

| URL | 상태 | 근거 |
|---|---|---|
| https://arxiv.org/abs/2309.06180 | 200 (스냅샷) | `arxiv_abstracts.md:12` |
| https://arxiv.org/abs/2403.02310 | 200 (스냅샷) | `arxiv_abstracts.md:27` |
| https://arxiv.org/abs/2401.09670 | 200 (스냅샷) | `arxiv_abstracts.md:43` |
| https://arxiv.org/abs/2407.00079 | 200 (스냅샷) | `arxiv_abstracts.md:59` |
| https://arxiv.org/abs/2402.02750 | 200 (스냅샷) | `arxiv_abstracts.md:74`, `S09` |
| https://arxiv.org/abs/2401.18079 | 200 (스냅샷) | `arxiv_abstracts.md:89`, `S09` |
| https://arxiv.org/abs/2309.17453 | 200 (스냅샷) | `arxiv_abstracts.md:104`, `S09` |
| https://arxiv.org/abs/2306.00978 | 200 (스냅샷) | `arxiv_abstracts.md:119`, `S09` |
| https://arxiv.org/abs/2210.17323 | 200 (스냅샷) | `arxiv_abstracts.md:134`, `S09` |
| https://arxiv.org/abs/2211.10438 | 200 (스냅샷) | `arxiv_abstracts.md:149`, `S09` |
| https://arxiv.org/abs/2209.05433 | 200 (스냅샷) | `arxiv_abstracts.md:164` |
| https://arxiv.org/abs/2501.01005 | 200 (스냅샷) | `arxiv_abstracts.md:178` |
| https://arxiv.org/abs/2312.07104 | 200 (스냅샷) | `arxiv_abstracts.md:193` |
| https://arxiv.org/abs/2305.15334 | 200 (스냅샷) | `arxiv_abstracts.md:207` |
| https://arxiv.org/abs/2306.08543 | 200 (스냅샷) | `arxiv_abstracts.md:221` |
| https://arxiv.org/abs/2405.04532 | 200 (스냅샷) | `S09-quant-kv-papers.md:30` |
| https://arxiv.org/abs/2306.14048 | 200 (스냅샷) | `S09-quant-kv-papers.md:57` |
| https://arxiv.org/abs/{id | 해당없음 | 템플릿 자리표시자(`arxiv_abstracts.md:4`), 실제 URL 아님 |

## 4. B. Hugging Face 모델·데이터셋

| # | URL | 상태 | 근거 |
|---|---|---|---|
| B-1 | https://huggingface.co/Qwen/Qwen2.5-Coder-3B-Instruct | 200 (스냅샷) | `S01` |
| B-2 | https://huggingface.co/Qwen/Qwen2.5-Coder-3B-Instruct/raw/main/README.md | 200 (스냅샷) | `S01` |
| B-3 | https://huggingface.co/Qwen/Qwen2.5-Coder-3B-Instruct/raw/main/config.json | 200 (스냅샷) | `S01` |
| B-4 | https://huggingface.co/Qwen/Qwen2.5-Coder-3B-Instruct/raw/main/LICENSE | 200 (스냅샷) | `S11` |
| B-5 | https://huggingface.co/Qwen/Qwen3-4B | 200 (스냅샷) | `S02` |
| B-6 | https://huggingface.co/Qwen/Qwen3-4B/raw/main/README.md | 200 (스냅샷) | `S02` |
| B-7 | https://huggingface.co/Qwen/Qwen3-4B/raw/main/config.json | 200 (스냅샷) | `S02` |
| B-8 | https://huggingface.co/Qwen/Qwen3-4B/raw/main/LICENSE | 200 (스냅샷) | `S11` |
| B-9 | https://huggingface.co/Qwen/Qwen3-8B | 200 (스냅샷) | `S06` |
| B-10 | https://huggingface.co/Qwen/Qwen3-8B/raw/main/README.md | 200 (스냅샷) | `S06` |
| B-11 | https://huggingface.co/Qwen/Qwen3-8B/raw/main/config.json | 200 (스냅샷) | `S06` |
| B-12 | https://huggingface.co/Qwen/Qwen2.5-7B-Instruct | 200 (스냅샷) | `S13` |
| B-13 | https://huggingface.co/Qwen/Qwen2.5-7B-Instruct/raw/main/README.md | 200 (스냅샷) | `S13` |
| B-14 | https://huggingface.co/microsoft/Phi-4-mini-instruct | 200 (스냅샷) | `S03` |
| B-15 | https://huggingface.co/microsoft/Phi-4-mini-instruct/raw/main/README.md | 200 (스냅샷) | `S03` |
| B-16 | https://huggingface.co/microsoft/Phi-4-mini-instruct/raw/main/config.json | 200 (스냅샷) | `S03` |
| B-17 | https://huggingface.co/google/gemma-3-4b-it | 200 (스냅샷) | `S04` (HF API 메타) |
| B-18 | https://huggingface.co/api/models/google/gemma-3-4b-it | 200 (스냅샷) | `S04` |
| B-19 | https://huggingface.co/unsloth/gemma-3-4b-it/raw/main/config.json | 200 (스냅샷) | `S04` (비게이트 미러, 원본 아님) |
| B-20 | https://huggingface.co/api/models/meta-llama/Llama-3.2-3B-Instruct | 200 (스냅샷) | `S05`, `S12` |
| B-21 | https://huggingface.co/api/datasets/HuggingFaceH4/ultrachat_200k | 200 (스냅샷) | `S13` |
| B-22 | https://huggingface.co/api/datasets/Salesforce/xlam-function-calling-60k | 200 (스냅샷) | `S13` |

## 5. C. NVIDIA 하드웨어·블로그

| # | URL | 상태 | 근거 |
|---|---|---|---|
| C-1 | https://www.nvidia.com/en-us/geforce/graphics-cards/50-series/rtx-5060-family/ | 200 (스냅샷) | `sources/external/hardware/nvidia-rtx-5060-family.html` |
| C-2 | https://developer.nvidia.com/cuda-gpus | 200 (스냅샷) | `nvidia-cuda-gpus.html` |
| C-3 | https://docs.nvidia.com/cuda/wsl-user-guide/index.html | 200 (스냅샷) | `nvidia-wsl-user-guide.html` |
| C-4 | https://docs.nvidia.com/cuda/cuda-toolkit-release-notes/index.html | 200 (스냅샷) | `nvidia-cuda-release-notes.html` |
| C-5 | https://developer.nvidia.com/blog/introducing-nvfp4-for-efficient-and-accurate-low-precision-inference/ | 200 (스냅샷) | `nvfp4-blog.md`, `S10` |
| C-6 | https://www.nvidia.com/en-us/geforce/graphics-cards/50-series/rtx-5090/ | 200 (스냅샷) | `rtx5090-rtx6000ada.md` (highlight) |
| C-7 | https://images.nvidia.com/aem-dam/Solutions/geforce/blackwell/nvidia-rtx-blackwell-gpu-architecture.pdf | 200 (스냅샷) | `rtx5090-rtx6000ada.md` (보조 PDF) |
| C-8 | https://www.nvidia.com/en-us/products/workstations/rtx-6000/ | 200 (스냅샷) | `rtx5090-rtx6000ada.md` |
| C-9 | https://www.nvidia.com/content/dam/en-zz/Solutions/design-visualization/rtx-6000/proviz-print-rtx6000-datasheet-web-2504660.pdf | 200 (스냅샷) | `rtx5090-rtx6000ada.md` (데이터시트) |

## 6. D. vLLM 문서·소스

### D-1. vLLM docs

| # | URL | 상태 | 근거 |
|---|---|---|---|
| D-1-1 | https://docs.vllm.ai/en/v0.11.0/serving/openai_compatible_server.html | 200 (스냅샷) | `baseline/ext-vllm-0.11.0.md` |
| D-1-2 | https://docs.vllm.ai/en/v0.11.0/features/tool_calling.html | 200 (스냅샷) | `ext-vllm-0.11.0.md` |
| D-1-3 | https://docs.vllm.ai/en/v0.11.0/features/automatic_prefix_caching.html | 200 (스냅샷) | `ext-vllm-0.11.0.md` |
| D-1-4 | https://docs.vllm.ai/en/v0.11.0/design/prefix_caching.html | 200 (스냅샷) | `ext-vllm-0.11.0.md` |
| D-1-5 | https://docs.vllm.ai/en/v0.11.0/features/quantization/index.html | 200 (스냅샷) | `S07:8` |
| D-1-6 | https://docs.vllm.ai/en/v0.11.0/features/quantization/fp8.html | 200 (스냅샷) | `S07:19` |
| D-1-7 | https://docs.vllm.ai/en/v0.11.0/features/quantization/int8.html | 200 (스냅샷) | `S07:28` |
| D-1-8 | https://docs.vllm.ai/en/v0.11.0/features/quantization/quantized_kvcache.html | 200 (스냅샷) | `S07:35` |
| D-1-9 | https://docs.vllm.ai/en/v0.11.0/features/quantization/modelopt.html | 200 (스냅샷) | `S07:47` |
| D-1-10 | https://docs.vllm.ai/en/latest/features/quantization/index.html | 200 (스냅샷) | `S08` (main delta) |
| D-1-11 | https://docs.vllm.ai/en/v0.11.0/configuration/engine_args.html | 200 (스냅샷) | `vllm-parallelism.md:9` |
| D-1-12 | https://docs.vllm.ai/en/stable/serving/parallelism_scaling/ | 200 (스냅샷) | `vllm-parallelism.md:19` |

### D-2. vLLM 소스 원문 (템플릿 `https://raw.githubusercontent.com/vllm-project/vllm/b8b302cde434df8c9289a2b465406b47ebab1c2d/<path>`)

기저 URL `https://raw.githubusercontent.com/vllm-project/vllm/b8b302cde434df8c9289a2b465406b47ebab1c2d/` 자체는 200 (스냅샷)이다(`sources/vllm-core/**`). 아래 21개 path로 확장한다.

| ID | <path> | 상태 | 스냅샷 |
|---|---|---|---|
| V01 | vllm/v1/core/sched/scheduler.py | 200 (스냅샷) | `sources/vllm-core/vllm/v1/core/sched/scheduler.py` |
| V02 | vllm/config/scheduler.py | 200 (스냅샷) | `sources/vllm-core/vllm/config/scheduler.py` |
| V03 | vllm/v1/core/sched/request_queue.py | 200 (스냅샷) | `sources/vllm-core/vllm/v1/core/sched/request_queue.py` |
| V04 | vllm/v1/core/kv_cache_manager.py | 200 (스냅샷) | `sources/vllm-core/vllm/v1/core/kv_cache_manager.py` |
| V05 | vllm/v1/core/block_pool.py | 200 (스냅샷) | `sources/vllm-core/vllm/v1/core/block_pool.py` |
| V06 | vllm/v1/core/kv_cache_utils.py | 200 (스냅샷) | `sources/vllm-core/vllm/v1/core/kv_cache_utils.py` |
| V07 | vllm/config/cache.py | 200 (스냅샷) | `sources/vllm-core/vllm/config/cache.py` |
| V08 | vllm/v1/worker/gpu_worker.py | 200 (스냅샷) | `sources/vllm-core/vllm/v1/worker/gpu_worker.py` |
| V09 | vllm/config/model.py | 200 (스냅샷) | `sources/vllm-core/vllm/config/model.py` |
| V10 | vllm/v1/attention/backends/flash_attn.py | 200 (스냅샷) | `sources/vllm-core/vllm/v1/attention/backends/flash_attn.py` |
| V11 | vllm/v1/worker/gpu_model_runner.py | 200 (스냅샷) | `sources/vllm-core/vllm/v1/worker/gpu_model_runner.py` |
| V12 | vllm/v1/engine/processor.py | 200 (스냅샷) | `sources/vllm-core/vllm/v1/engine/processor.py` |
| V13 | vllm/model_executor/layers/quantization/utils/w8a8_utils.py | 200 (스냅샷) | `sources/vllm-core/vllm/model_executor/layers/quantization/utils/w8a8_utils.py` |
| V14 | vllm/attention/ops/paged_attn.py | 200 (스냅샷) | `sources/vllm-core/vllm/attention/ops/paged_attn.py` |
| V15 | vllm/v1/engine/core.py | 200 (스냅샷) | `sources/vllm-core/vllm/v1/engine/core.py` |
| V16 | vllm/utils/__init__.py | 200 (스냅샷) | `sources/vllm-core/vllm/utils/__init__.py` |
| V17 | vllm/platforms/cuda.py | 200 (스냅샷) | `sources/vllm-features/S-quant-backends-metrics.md` §S1–S3 |
| V18 | vllm/attention/utils/fa_utils.py | 200 (스냅샷) | `S-quant-backends-metrics.md` §S16 |
| V19 | vllm/v1/attention/backends/triton_attn.py | 200 (스냅샷) | `S-quant-backends-metrics.md` §S17 |
| V20 | CMakeLists.txt | 200 (스냅샷) | `S-quant-backends-metrics.md` §S4–S7 |
| V21 | docker/Dockerfile | 200 (스냅샷) | `S-quant-backends-metrics.md` §S8 |

추가 vLLM 원문/코드 URL:

| URL | 상태 | 근거 |
|---|---|---|
| https://github.com/vllm-project/vllm/blob/v0.11.0/vllm/platforms/cuda.py | 200 (스냅샷) | `S-quant-backends-metrics.md:19` |
| https://github.com/vllm-project/vllm/blob/v0.11.0/docker/Dockerfile | 200 (스냅샷) | `S-quant-backends-metrics.md:146` |
| https://raw.githubusercontent.com/vllm-project/vllm/v0.11.0/vllm/entrypoints/openai/protocol.py | 200 (스냅샷) | `ext-vllm-0.11.0.md:11` |
| https://api.github.com/repos/vllm-project/vllm/git/refs/tags/v0.11.0 | 200 (스냅샷) | `ext-vllm-0.11.0.md:5`, `sources/META.json` |

## 7. E. GitHub 저장소·이슈

### E-1. 저장소 (8)

| URL | 상태 | 근거 |
|---|---|---|
| https://github.com/vllm-project/vllm | 200 (스냅샷) | `sources/external/repos/vllm-project__vllm.meta.json` |
| https://github.com/sgl-project/sglang | 200 (스냅샷) | `sgl-project__sglang.meta.json` |
| https://github.com/NVIDIA/TensorRT-LLM | 200 (스냅샷) | `NVIDIA__TensorRT-LLM.meta.json` |
| https://github.com/InternLM/lmdeploy | 200 (스냅샷) | `InternLM__lmdeploy.meta.json` |
| https://github.com/ggml-org/llama.cpp | 200 (스냅샷) | `ggml-org__llama.cpp.meta.json` |
| https://github.com/LMCache/LMCache | 200 (스냅샷) | `LMCache__LMCache.meta.json` |
| https://github.com/kvcache-ai/Mooncake | 200 (스냅샷) | `kvcache-ai__Mooncake.meta.json` |
| https://github.com/flashinfer-ai/flashinfer | 200 (스냅샷) | `flashinfer-ai__flashinfer.meta.json` |

### E-2. 이슈 (12)

| URL | 상태 | 근거 |
|---|---|---|
| https://github.com/vllm-project/vllm/issues/52997 | 200 (스냅샷) | `issues-2026-12-02.md:31` |
| https://github.com/vllm-project/vllm/issues/53787 | 200 (스냅샷) | `issues-2026-12-02.md:13` |
| https://github.com/vllm-project/vllm/issues/54150 | 200 (스냅샷) | `issues-2026-12-02.md:29` |
| https://github.com/vllm-project/vllm/issues/54458 | 200 (스냅샷) | `issues-2026-12-02.md:20` |
| https://github.com/vllm-project/vllm/issues/54504 | 200 (스냅샷) | `issues-2026-12-02.md:21` |
| https://github.com/vllm-project/vllm/issues/54666 | 200 (스냅샷) | `issues-2026-12-02.md:30` |
| https://github.com/vllm-project/vllm/issues/54690 | 200 (스냅샷) | `issues-2026-12-02.md:32` |
| https://github.com/vllm-project/vllm/issues/61604 | 200 (스냅샷) | `issues-2026-12-02.md:22` |
| https://github.com/vllm-project/vllm/issues/62574 | 200 (스냅샷) | `issues-2026-12-02.md:14` |
| https://github.com/vllm-project/vllm/issues/65358 | 200 (스냅샷) | `issues-2026-12-02.md:11` |
| https://github.com/vllm-project/vllm/issues/70766 | 200 (스냅샷) | `issues-2026-12-02.md:28` |
| https://github.com/vllm-project/vllm/issues/71222 | 200 (스냅샷) | `issues-2026-12-02.md:12` |

## 8. F. 게이트웨이·클라이언트 문서

| URL | 상태 | 근거 |
|---|---|---|
| https://raw.githubusercontent.com/BerriAI/litellm/main/litellm/router_utils/client_initalization_utils.py | 200 (스냅샷) | `baseline/ext-litellm.md:5` |
| https://developers.openai.com/api/reference/resources/chat/subresources/completions/methods/create | 200 (스냅샷) | `baseline/ext-openai.md:5` |
| https://developers.openai.com/api/reference/resources/chat/subresources/completions/streaming-events | 200 (스냅샷) | `ext-openai.md:6` |
| https://platform.openai.com/docs/guides/error-codes | 200 (스냅샷) | `ext-openai.md:7` |
| https://opencode.ai/docs/providers/ | 200 (스냅샷) | `baseline/ext-opencode.md:5` |
| https://opencode.ai/docs/models/ | 200 (스냅샷) | `ext-opencode.md:6` |

## 9. 부록 — 로그에만 기록된 실패 URL (SOURCES/sources 밖)

이 URL들은 `logs/w*.md` 에만 등장하며 `SOURCES.md`·`sources/` 에는 없다. 404/401/403 상태를 기록으로 남긴다.

| URL | 상태 | 로그 위치 |
|---|---|---|
| https://docs.vllm.ai/en/v0.11.0/features/quantization/nvfp4.html | 404 | `logs/w4.md:40` |
| https://docs.vllm.ai/en/v0.11.0/features/cpu_offload.html | 404 | `logs/w4.md:40` |
| https://docs.vllm.ai/en/v0.11.0/serving/distributed_serving.html | 404 | `logs/w5.md:75` |
| https://docs.lmcache.ai/developer_guide/kv_cache_offloading.html | 404 | `logs/w4.md:41` |
| https://huggingface.co/google/gemma-3-4b-it/raw/main/README.md | 401 | `logs/w4.md:38` |
| https://huggingface.co/google/gemma-3-4b-it/raw/main/config.json | 401 | `logs/w4.md:38` |
| https://huggingface.co/meta-llama/Llama-3.2-3B-Instruct/raw/main/config.json | 401 | `logs/w4.md:39` |
| https://export.arxiv.org/api/query | 403 | `logs/w5.md:73` |
| https://huggingface.co/api/models/datasets/… (오경로) | 404 | `logs/w4.md:42` (→ `/api/datasets/…` 로 교정) |

## 10. 집계

- 고유 URL(SOURCES+sources): **98** (실URL 97 + 템플릿 자리표시자 1).
- 200 (스냅샷): 96 · 200 (live): 1 (A-2) · 해당없음: 1 (자리표시자).
- 로그 기록 실패 URL: 9건(404 5, 401 3, 403 1).
- 미확인: 0건. (A-2는 webfetch 로 해소.)

## 11. 한계

- 상태는 **fetch 시점(2026-12-02)** 이다. 그 뒤 원본이 바뀌거나 내려가도 이 표는 갱신되지 않는다. 라이브 재확인은 A-2 1건뿐이다.
- `200 (스냅샷)` 은 "그 시점에 200 이었고 스냅샷이 남아 있다"는 뜻이다. 스냅샷 파일이 원문 전체와 바이트 단위로 같다는 보장은 아니다(발췌일 수 있다).
- `.html` 내부 링크, `sources/external/repos/*.commit.json` 내부의 `url` 필드처럼 스냅샷 자체에 박힌 API URL은 집합에서 제외했다.
- B-19(unsloth 미러)는 원본 Gemma config 가 401 이어서 쓴 2차 미러다. "200"은 미러 URL의 상태이지 원본 확정이 아니다.

## 12. 반증

- 위 표의 URL 중 하나라도 `sources/` 에 내용 스냅샷이 없는데 `200 (스냅샷)` 으로 적혔으면 이 문서는 틀렸다. `근거` 열의 파일을 열어 확인할 수 있다.
- A-2를 200으로 적었지만 webfetch 가 실패했다면 거짓이다. 이번 세션의 webfetch 결과(페이지 반환)가 근거다.
