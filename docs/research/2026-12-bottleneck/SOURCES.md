# SOURCES — w1~w5 출처 후보 병합 대장

- 작성: w6(종합) · 2026-12-02
- 목적: w1~w5 로그와 23개 문서에 흩어진 출처 후보를 하나의 전역 ID 로 병합한다.
- 기준 버전: vLLM `v0.11.0` tag, commit `b8b302cde434df8c9289a2b465406b47ebab1c2d` (2025-10-10). main 은 delta 로만 표기한다.
- fetch일: 별도 표기가 없으면 2026-12-02.
- 인용 규칙: 각 행의 인용은 이미 w1~w5 로그·문서에 기록된 원문 발췌를 25단어 이내로 재수록했다. 원문 전체는 `스냅샷 경로`를 본다. `[요약]`은 원문 인용이 아니라 요약이다.
- 항목 수: **108개**(L 28 + V 21 + Q 15 + M 12 + R 8 + P 16 + H 8). 문서 23개 대비 약 4.7배다.
- 빈칸 없음. 스냅샷이 없는 로컬 파일은 `로컬(스냅샷 없음)`으로 적었다.

## 1. 질문

w1~w5 의 출처 후보를 하나의 대장으로 병합하면, 각 항목의 유형·URL/ID·fetch일·버전·인용·스냅샷을 한눈에 확인할 수 있는가?

## 2. 방법

- w1~w5 로그의 출처 목록과 23개 문서의 `[S#]`/`파일:줄` 인용을 모았다.
- 같은 원문은 하나의 ID 로 묶고, 목적이 다른 인용은 별칭으로 나눴다.
- 인용은 이미 로그·문서에 기록된 원문 발췌를 25단어 이내로 재수록했다. 새 fetch 는 0건이다.

## 3. 근거 — 출처 대장

### 3-1. 로컬 1차 자료 (L)

| ID | 유형 | URL/ID | fetch일 | 버전/commit | 인용 (≤25단어) | 스냅샷 경로 |
|---|---|---|---|---|---|---|
| L01 | 저널 | `docs/JOURNAL.md` §20~§21 | 2026-12-02 | repo HEAD | "5동시 32k 실토큰 32,103 TTFT p50 49.39 / 49.40 / 49.40 s" | 로컬(스냅샷 없음) |
| L02 | 저널 | `docs/JOURNAL.md:1700-1705` | 2026-12-02 | repo HEAD | "ITL p95 26.725 / 26.913 / 26.773 / 26.758 ms" | 로컬(스냅샷 없음) |
| L03 | 저널 | `docs/JOURNAL.md:1092-1098` | 2026-12-02 | repo HEAD | "free 306 MiB"; "KV 165,456 tokens" | 로컬(스냅샷 없음) |
| L04 | 저널 | `docs/JOURNAL.md:1473-1475` | 2026-12-02 | repo HEAD | "75,392 / 90,304 / 105,232 tokens" | 로컬(스냅샷 없음) |
| L05 | 저널 | `docs/JOURNAL.md:153` | 2026-12-02 | repo HEAD | "8.81 GiB = 164,880" | 로컬(스냅샷 없음) |
| L06 | 저널 | `docs/JOURNAL.md:370` | 2026-12-02 | repo HEAD | "Qwen2.5-7B-Instruct-AWQ" | 로컬(스냅샷 없음) |
| L07 | 저널 | `docs/JOURNAL.md:1789-1791` | 2026-12-02 | repo HEAD | "66.75→64.67 tok/s" | 로컬(스냅샷 없음) |
| L08 | 실측 verdict | `.opencode/state/agentic-r7/p13/verdict.md` | 2026-12-02 | run r7 | "약 5.8 s" | 로컬(스냅샷 없음) |
| L09 | 실측 verdict | `.opencode/state/agentic-r6/p01/verdict.md` | 2026-12-02 | run r6 | "−0.41%" | 로컬(스냅샷 없음) |
| L10 | 실측 결과 | `.opencode/state/agentic-r6/p01/RESULT.md` | 2026-12-02 | run r6 | "실토큰 14,924" | 로컬(스냅샷 없음) |
| L11 | 기존 리서치 | `docs/research/2026-11-agentic-ide/measured.md` | 2026-12-02 | repo HEAD | "24/30→8/30" | 로컬(스냅샷 없음) |
| L12 | 기존 리서치 | `docs/research/2026-11-agentic-ide/gaps.md` | 2026-12-02 | repo HEAD | "fp8 8/20·0/10"; "TritonMLA + fp8 KV NotImplementedError" | 로컬(스냅샷 없음) |
| L13 | 운영 문서 | `infra/README.md` | 2026-12-02 | repo HEAD | "5 동시·컨텍스트 32,768" | 로컬(스냅샷 없음) |
| L14 | 게이트웨이 설정 | `infra/litellm/config.yaml` | 2026-12-02 | LiteLLM 1.113.0.dev1 | "max_parallel_requests: 5" | 로컬(스냅샷 없음) |
| L15 | 게이트웨이 문서 | `docs/litellm-concurrency.md` | 2026-12-02 | 설치본 1.113.0.dev1 | "cap=5 260.525 tok/s" | 로컬(스냅샷 없음) |
| L16 | 압축 코드 | `infra/litellm/history_compaction.py` | 2026-12-02 | repo HEAD | "HISTORY_MAX_MESSAGES 기본 16" | 로컬(스냅샷 없음) |
| L17 | 프롬프트 정책 | `docs/prompt-policy.md` | 2026-12-02 | repo HEAD | "최근 N개 메시지(기본 8)" | 로컬(스냅샷 없음) |
| L18 | 실측 verdict | `.opencode/state/agentic-r8/verdict.md` | 2026-12-02 | run r8 | "tool_calls=1" | 로컬(스냅샷 없음) |
| L19 | 기준선 | `docs/perf-baseline-2026-11-30.md` | 2026-12-02 | repo HEAD | "VRAM free 282 MiB"; "TTFT 5830.36ms 콜드 / 487ms 웜" | 로컬(스냅샷 없음) |
| L20 | 기존 양자화 | `docs/research/2026-11-speed/W05-quant.md` | 2026-12-02 | repo HEAD | "AWQ 5.45GB"; "17.52GB" | 로컬(스냅샷 없음) |
| L21 | 기존 학습 | `docs/research/2026-11-speed/W07-training.md` | 2026-12-02 | repo HEAD | "5,245 h"; "$10,490" | 로컬(스냅샷 없음) |
| L22 | 워크로드 | `docs/research/2026-11-speed/W09-workload.md` | 2026-12-02 | repo HEAD | "Qwen2.5-7B-Instruct-AWQ, 32k, 5 slots" | 로컬(스냅샷 없음) |
| L23 | 정본 | `docs/CANON.md` | 2026-12-02 | repo HEAD | "219일" | 로컬(스냅샷 없음) |
| L24 | 용량 리서치 | `docs/research/16gb-agents/B02-capacity.md` | 2026-12-02 | repo HEAD | "56 KiB"; "128 KiB" | 로컬(스냅샷 없음) |
| L25 | 학습 리서치 | `docs/research/16gb-agents/B03-training.md` | 2026-12-02 | repo HEAD | "14.741 GB"; "45.0→94.5%" | 로컬(스냅샷 없음) |
| L26 | 양자화 리서치 | `docs/research/16gb-agents/B04-quantization.md` | 2026-12-02 | repo HEAD | "91%→13%"; "3bit 70% vs 88%" | 로컬(스냅샷 없음) |
| L27 | 오프로드 리서치 | `docs/research/16gb-agents/B07-offload.md` | 2026-12-02 | repo HEAD | "64 GB/s"; "HBM 15ms vs CPU DRAM 800ms" | 로컬(스냅샷 없음) |
| L28 | 프로젝트 규칙 | `AGENTS.md` | 2026-12-02 | repo HEAD | "opencode 세션 5개 동시" | 로컬(스냅샷 없음) |

### 3-2. vLLM v0.11.0 소스 (V)

원문 URL 템플릿: `https://raw.githubusercontent.com/vllm-project/vllm/b8b302cde434df8c9289a2b465406b47ebab1c2d/<path>`.

| ID | 유형 | URL/ID | fetch일 | 버전/commit | 인용 (≤25단어) | 스냅샷 경로 |
|---|---|---|---|---|---|---|
| V01 | 스케줄러 | `vllm/v1/core/sched/scheduler.py` | 2026-12-02 | v0.11.0 b8b302c | "max_num_scheduled_tokens = max_num_batched_tokens" | `sources/vllm-core/vllm/v1/core/sched/scheduler.py` |
| V02 | 스케줄러 설정 | `vllm/config/scheduler.py` | 2026-12-02 | v0.11.0 b8b302c | `policy: SchedulerPolicy = "fcfs"`; `self.max_num_seqs = 128` | `sources/vllm-core/vllm/config/scheduler.py` |
| V03 | 요청 큐 | `vllm/v1/core/sched/request_queue.py` | 2026-12-02 | v0.11.0 b8b302c | "deque"; "(priority, arrival_time, request)" | `sources/vllm-core/vllm/v1/core/sched/request_queue.py` |
| V04 | KV 관리자 | `vllm/v1/core/kv_cache_manager.py` | 2026-12-02 | v0.11.0 b8b302c | "max_cache_hit_length = num_tokens - 1" | `sources/vllm-core/vllm/v1/core/kv_cache_manager.py` |
| V05 | 블록 풀 | `vllm/v1/core/block_pool.py` | 2026-12-02 | v0.11.0 b8b302c | "free queue"; "touch" | `sources/vllm-core/vllm/v1/core/block_pool.py` |
| V06 | KV 계산 | `vllm/v1/core/kv_cache_utils.py` | 2026-12-02 | v0.11.0 b8b302c | "num_blocks = available_memory // page_size // num_layers" | `sources/vllm-core/vllm/v1/core/kv_cache_utils.py` |
| V07 | 캐시 설정 | `vllm/config/cache.py` | 2026-12-02 | v0.11.0 b8b302c | "gpu_memory_utilization: float = 0.9" | `sources/vllm-core/vllm/config/cache.py` |
| V08 | GPU 워커 | `vllm/v1/worker/gpu_worker.py` | 2026-12-02 | v0.11.0 b8b302c | "requested_memory = total_memory * gpu_memory_utilization" | `sources/vllm-core/vllm/v1/worker/gpu_worker.py` |
| V09 | 모델 설정 | `vllm/config/model.py` | 2026-12-02 | v0.11.0 b8b302c | "VLLM_ALLOW_LONG_MAX_MODEL_LEN" | `sources/vllm-core/vllm/config/model.py` |
| V10 | attention | `vllm/v1/attention/backends/flash_attn.py` | 2026-12-02 | v0.11.0 b8b302c | "flash_attn_varlen_func" | `sources/vllm-core/vllm/v1/attention/backends/flash_attn.py` |
| V11 | 모델 러너 | `vllm/v1/worker/gpu_model_runner.py` | 2026-12-02 | v0.11.0 b8b302c | "max_num_tokens = max_num_batched_tokens" | `sources/vllm-core/vllm/v1/worker/gpu_model_runner.py` |
| V12 | 전처리 | `vllm/v1/engine/processor.py` | 2026-12-02 | v0.11.0 b8b302c | "process_inputs" | `sources/vllm-core/vllm/v1/engine/processor.py` |
| V13 | W8A8 | `vllm/model_executor/layers/quantization/utils/w8a8_utils.py` | 2026-12-02 | v0.11.0 b8b302c | "torch_per_token_w8a8_scaled_mm" | `sources/vllm-core/vllm/model_executor/layers/quantization/utils/w8a8_utils.py` |
| V14 | paged KV | `vllm/attention/ops/paged_attn.py` | 2026-12-02 | v0.11.0 b8b302c | "Each block can contain up to block_size tokens." | `sources/vllm-core/vllm/attention/ops/paged_attn.py` |
| V15 | V1 엔진 | `vllm/v1/engine/core.py` | 2026-12-02 | v0.11.0 b8b302c | "chunked prefill" | `sources/vllm-core/vllm/v1/engine/core.py` |
| V16 | 상수 | `vllm/utils/__init__.py:88` | 2026-12-02 | v0.11.0 b8b302c | "DEFAULT_MAX_NUM_BATCHED_TOKENS = 2048" | `sources/vllm-core/vllm/utils/__init__.py` |
| V17 | 플랫폼 | `vllm/platforms/cuda.py` | 2026-12-02 | v0.11.0 b8b302c | "is_device_capability(100)" | `sources/vllm-features/S-quant-backends-metrics.md` §S1–S3 |
| V18 | FA 유틸 | `vllm/attention/utils/fa_utils.py` | 2026-12-02 | v0.11.0 b8b302c | "flash_attn_supports_fp8" | `sources/vllm-features/S-quant-backends-metrics.md` §S16 |
| V19 | Triton attention | `vllm/v1/attention/backends/triton_attn.py` | 2026-12-02 | v0.11.0 b8b302c | "scaled_fp8_quant" | `sources/vllm-features/S-quant-backends-metrics.md` §S17 |
| V20 | CMake | `CMakeLists.txt` | 2026-12-02 | v0.11.0 b8b302c | `MARLIN_ARCHS "8.0;8.7;9.0+PTX"` | `sources/vllm-features/S-quant-backends-metrics.md` §S4–S7 |
| V21 | Dockerfile | `docker/Dockerfile` | 2026-12-02 | v0.11.0 b8b302c | "CUDA_VERSION=12.8.1"; "12.0" | `sources/vllm-features/S-quant-backends-metrics.md` §S8 |

### 3-3. vLLM 문서·기능·이슈 (Q)

| ID | 유형 | URL/ID | fetch일 | 버전/commit | 인용 (≤25단어) | 스냅샷 경로 |
|---|---|---|---|---|---|---|
| Q01 | 설계 문서 | `docs/design/prefix_caching.md` | 2026-12-02 | v0.11.0 | "We only cache full blocks." | `sources/vllm-features/docs__design__prefix_caching.md` |
| Q02 | 기능 문서 | `docs/features/automatic_prefix_caching.md` | 2026-12-02 | v0.11.0 | "APC only reduces the time of processing the queries" | `sources/vllm-features/docs__features__automatic_prefix_caching.md` |
| Q03 | KV 양자화 문서 | `docs/features/quantization/quantized_kvcache.md` | 2026-12-02 | v0.11.0 | "approximately double the amount of space"; "no latency improvements" | `sources/vllm-features/S-quant-backends-metrics.md` §S14 |
| Q04 | FP8 문서 | `docs/features/quantization/fp8.md` | 2026-12-02 | v0.11.0 | "only Hopper and Ada Lovelace GPUs are officially supported" | `sources/vllm-features/S-quant-backends-metrics.md` §S13 |
| Q05 | 양자화 호환표 | `docs/features/quantization/README.md` | 2026-12-02 | v0.11.0 | `[요약]` 호환표에 Blackwell 열 없음 | `sources/vllm-features/S-quant-backends-metrics.md` §S12 |
| Q06 | tool calling 문서 | `docs/features/tool_calling.md` | 2026-12-02 | v0.11.0 | "hermes" | `sources/baseline/ext-vllm-0.11.0.md` |
| Q07 | OpenAI 서버 문서 | `docs/serving/openai_compatible_server.md` | 2026-12-02 | v0.11.0 | "implements OpenAI's Completions API" | `sources/baseline/ext-vllm-0.11.0.md` |
| Q08 | OpenAI 프로토콜 | `vllm/entrypoints/openai/protocol.py` | 2026-12-02 | v0.11.0 | "code: int"; `tool_choice` 기본 `"none"` | `sources/baseline/ext-vllm-0.11.0.md` |
| Q09 | metrics 문서·로거 | `docs/design/metrics.md` + `vllm/v1/metrics/loggers.py` | 2026-12-02 | v0.11.0 | "vllm:time_to_first_token_seconds" | `sources/vllm-features/S-quant-backends-metrics.md` §S19–S23 |
| Q10 | GitHub issues | 12 issues (#54150 등) | 2026-12-02 | 0.21~0.35 혼재 | "marlin | the only usable path" | `sources/vllm-features/issues-2026-12-02.md` |
| Q11 | ModelOpt 문서 | `docs/features/quantization/modelopt.md` | 2026-12-02 | v0.11.0 | `[요약]` ModelOpt 문서 예시는 FP8 중심 | `sources/vllm-features/S-quant-backends-metrics.md` §S15 |
| Q12 | AWQ Marlin | `vllm/model_executor/layers/quantization/awq_marlin.py` | 2026-12-02 | v0.11.0 | "get_min_capability"; "80" | `sources/vllm-features/S-quant-backends-metrics.md` §S10 |
| Q13 | Marlin 유틸 | `vllm/model_executor/layers/quantization/utils/marlin_utils.py` | 2026-12-02 | v0.11.0 | "device_capability < 80" | `sources/vllm-features/S-quant-backends-metrics.md` §S9 |
| Q14 | FP4 Marlin | `vllm/model_executor/layers/quantization/utils/marlin_utils_fp4.py` | 2026-12-02 | v0.11.0 | "For GPUs that lack FP4 hardware support ... Marlin" | `sources/vllm-features/S-quant-backends-metrics.md` §S11 |
| Q15 | main 양자화 delta | `docs.vllm.ai/en/latest/features/quantization/index.html` | 2026-12-02 | main 2026-11-23 | "compute capability 10.0 and newer" | `sources/models/S08-vllm-latest-quant-delta.md` |

### 3-4. 모델·라이선스·데이터 (M)

| ID | 유형 | URL/ID | fetch일 | 버전/commit | 인용 (≤25단어) | 스냅샷 경로 |
|---|---|---|---|---|---|---|
| M01 | 모델카드 | https://huggingface.co/Qwen/Qwen2.5-Coder-3B-Instruct | 2026-12-02 | HF main | "Number of Parameters: 3.09B" | `sources/models/S01-qwen2.5-coder-3b-instruct.md` |
| M02 | 모델카드+config | https://huggingface.co/Qwen/Qwen3-4B | 2026-12-02 | HF main | "32 for Q and 8 for KV" | `sources/models/S02-qwen3-4b.md` |
| M03 | 모델카드+config | https://huggingface.co/microsoft/Phi-4-mini-instruct | 2026-12-02 | HF main | "Context length: 128K tokens" | `sources/models/S03-phi-4-mini-instruct.md` |
| M04 | 카드+약관 | https://huggingface.co/google/gemma-3-4b-it | 2026-12-02 | 약관 2026-04-01 | "Total input context of 128K tokens" | `sources/models/S04-gemma-3-4b-it.md` |
| M05 | MODEL_CARD | https://raw.githubusercontent.com/meta-llama/llama-models/main/models/llama3_2/MODEL_CARD.md | 2026-12-02 | Llama 3.2 2024-10-24 | "3B (3.21B)" | `sources/models/S05-llama-3.2-3b-instruct.md` |
| M06 | 모델카드+config | https://huggingface.co/Qwen/Qwen3-8B | 2026-12-02 | HF main | "Context Length: 32,768 natively" | `sources/models/S06-qwen3-8b.md` |
| M07 | config | https://huggingface.co/Qwen/Qwen2.5-7B-Instruct | 2026-12-02 | HF main | "num_hidden_layers:28, num_key_value_heads:4" | `sources/models/S13-teacher-and-datasets.md` |
| M08 | vLLM 양자화 문서 | `docs.vllm.ai/en/v0.11.0/features/quantization/*` | 2026-12-02 | v0.11.0 | "compute capability > 8.9" | `sources/models/S07-vllm-0.11.0-quant-docs.md` |
| M09 | NVIDIA NVFP4 블로그 | https://developer.nvidia.com/blog/introducing-nvfp4-for-efficient-and-accurate-low-precision-inference/ | 2026-12-02 | 2025-06-24 | "1% or less accuracy degradation versus FP8" | `sources/models/S10-nvfp4-nvidia.md` |
| M10 | Qwen 라이선스 | Qwen Research License / Apache-2.0 | 2026-12-02 | 2024-09-19 | "FOR NON-COMMERCIAL PURPOSES ONLY." | `sources/models/S11-licenses-qwen.md` |
| M11 | Llama/Gemma 라이선스 | Llama 3.2 Community / Gemma Terms | 2026-12-02 | 2024-09-25 / 2026-04-01 | "700 million monthly active users" | `sources/models/S12-licenses-llama-gemma.md` |
| M12 | 교사·데이터셋 | Qwen2.5-7B, UltraChat 200k, xLAM 60k | 2026-12-02 | HF API | "generated by ChatGPT" | `sources/models/S13-teacher-and-datasets.md` |

### 3-5. 외부 저장소 (R)

| ID | 유형 | URL/ID | fetch일 | 버전/commit | 인용 (≤25단어) | 스냅샷 경로 |
|---|---|---|---|---|---|---|
| R01 | 저장소 | https://github.com/vllm-project/vllm | 2026-12-02 | v0.11.0 `b8b302c` / main `16463f0` | "A high-throughput and memory-efficient inference and serving engine for LLMs" | `sources/META.json`, `sources/external/repos/vllm-project__vllm.*.json` |
| R02 | 저장소 | https://github.com/sgl-project/sglang | 2026-12-02 | `dd78cb2` | "high-performance serving framework for large language models and multimodal models" | `sources/external/repos/sgl-project__sglang.*.json` |
| R03 | 저장소 | https://github.com/NVIDIA/TensorRT-LLM | 2026-12-02 | `eb2c37e` | "supports state-of-the-art optimizations to perform inference efficiently on NVIDIA GPUs" | `sources/external/repos/NVIDIA__TensorRT-LLM.*.json` |
| R04 | 저장소 | https://github.com/InternLM/lmdeploy | 2026-12-02 | `00dbc41` | "toolkit for compressing, deploying, and serving LLMs" | `sources/external/repos/InternLM__lmdeploy.*.json` |
| R05 | 저장소 | https://github.com/ggml-org/llama.cpp | 2026-12-02 | `58bd04a` | "LLM inference in C/C++" | `sources/external/repos/ggml-org__llama.cpp.*.json` |
| R06 | 저장소 | https://github.com/LMCache/LMCache | 2026-12-02 | `e3ef45f` (dev) | "Supercharge Your LLM with the Fastest KV Cache Layer" | `sources/external/repos/LMCache__LMCache.*.json` |
| R07 | 저장소 | https://github.com/kvcache-ai/Mooncake | 2026-12-02 | `e5bdbbc` | "serving platform for Kimi" | `sources/external/repos/kvcache-ai__Mooncake.*.json` |
| R08 | 저장소 | https://github.com/flashinfer-ai/flashinfer | 2026-12-02 | `7e4fb7f` | "Kernel Library for LLM Serving" | `sources/external/repos/flashinfer-ai__flashinfer.*.json` |

### 3-6. 논문 (P)

| ID | 유형 | URL/ID | fetch일 | 버전/commit | 인용 (≤25단어) | 스냅샷 경로 |
|---|---|---|---|---|---|---|
| P01 | 논문 | arXiv:2309.06180 | 2026-12-02 | SOSP 2023 | "improves the throughput ... by 2-4x with the same level of latency" | `sources/external/papers/arxiv_abstracts.md` |
| P02 | 논문 | arXiv:2403.02310 | 2026-12-02 | arXiv 2024-03-04 | "chunked-prefills which splits a prefill request into near equal sized chunks" | `sources/external/papers/arxiv_abstracts.md` |
| P03 | 논문 | arXiv:2401.09670 | 2026-12-02 | OSDI 2024 | "assigns prefill and decoding computation to different GPUs" | `sources/external/papers/arxiv_abstracts.md` |
| P04 | 논문 | arXiv:2407.00079 | 2026-12-02 | v5 2026-10-08 | "separates the prefill and decoding clusters" | `sources/external/papers/arxiv_abstracts.md` |
| P05 | 논문 | arXiv:2402.02750 | 2026-12-02 | ICML 2024 | "tuning-free 2bit KV cache quantization algorithm named KIVI" | `sources/external/papers/arxiv_abstracts.md` |
| P06 | 논문 | arXiv:2401.18079 | 2026-12-02 | NeurIPS 2024 | "< 0.1 perplexity degradation with 3-bit quantization" | `sources/external/papers/arxiv_abstracts.md` |
| P07 | 논문 | arXiv:2309.17453 | 2026-12-02 | ICLR 2024 | "generalize to infinite sequence lengths without any fine-tuning" | `sources/external/papers/arxiv_abstracts.md` |
| P08 | 논문 | arXiv:2306.00978 | 2026-12-02 | MLSys 2024 | "Protecting only 1% salient weights can greatly reduce quantization error." | `sources/external/papers/arxiv_abstracts.md` |
| P09 | 논문 | arXiv:2210.17323 | 2026-12-02 | ICLR 2023 | "reducing the bitwidth down to 3 or 4 bits per weight, with negligible accuracy degradation" | `sources/external/papers/arxiv_abstracts.md` |
| P10 | 논문 | arXiv:2211.10438 | 2026-12-02 | ICML 2023 | "up to 1.56x speedup and 2x memory reduction" | `sources/external/papers/arxiv_abstracts.md` |
| P11 | 논문 | arXiv:2209.05433 | 2026-12-02 | arXiv 2022-09-12 | "two encodings - E4M3 ... and E5M2" | `sources/external/papers/arxiv_abstracts.md` |
| P12 | 논문 | arXiv:2501.01005 | 2026-12-02 | MLSys 2025 | "29-69% inter-token-latency reduction compared to compiler backends" | `sources/external/papers/arxiv_abstracts.md` |
| P13 | 논문 | arXiv:2312.07104 | 2026-12-02 | v2 2024-06-06 | "RadixAttention for KV cache reuse" | `sources/external/papers/arxiv_abstracts.md` |
| P14 | 논문 | arXiv:2305.15334 | 2026-12-02 | arXiv 2023-05-24 | "surpasses the performance of GPT-4 on writing API calls" | `sources/external/papers/arxiv_abstracts.md` |
| P15 | 논문 | arXiv:2306.08543 | 2026-12-02 | ICLR 2024 | "replace the forward Kullback-Leibler divergence (KLD) objective ... with reverse KLD" | `sources/external/papers/arxiv_abstracts.md` |
| P16 | 논문 | USENIX OSDI'22 pp.521-538 | 2026-12-02 | OSDI 2022 | "iteration-level scheduling ... at the granularity of iteration" | `sources/external/papers/orca_osdi22.md` |

### 3-7. 하드웨어 (H)

| ID | 유형 | URL/ID | fetch일 | 버전/commit | 인용 (≤25단어) | 스냅샷 경로 |
|---|---|---|---|---|---|---|
| H01 | 제품 페이지 | NVIDIA RTX 5060 family | 2026-12-02 | 제품 페이지 | "16 GB / 8 GB GDDR7"; "NVIDIA NVLink ... No" | `sources/external/hardware/nvidia-rtx-5060-family.html` |
| H02 | CUDA GPU 표 | NVIDIA CUDA GPU compute capability | 2026-12-02 | fetch 2026-12-02 | 표의 `12.0` 행에 "GeForce RTX 5060 Ti" 포함 | `sources/external/hardware/nvidia-cuda-gpus.html` |
| H03 | WSL 가이드 | CUDA on WSL User Guide | 2026-12-02 | "CUDA on WSL 13.5" | "Full Unified Memory features are not available" | `sources/external/hardware/nvidia-wsl-user-guide.html` |
| H04 | 릴리스 노트 | CUDA Toolkit Release Notes | 2026-12-02 | CUDA 13.x | "compute capability 12.0 or 12.1" | `sources/external/hardware/nvidia-cuda-release-notes.html` |
| H05 | NVFP4 블로그 | NVIDIA NVFP4 blog | 2026-12-02 | 2025-06-24 | "approximately 3.5x relative to FP16" | `sources/external/hardware/nvfp4-blog.md` |
| H06 | vLLM engine args | vLLM v0.11.0 engine args | 2026-12-02 | v0.11.0 | "Number of tensor parallel groups." | `sources/external/hardware/vllm-parallelism.md` |
| H07 | vLLM stable | parallelism_scaling | 2026-12-02 | stable(delta) | "if the GPUs on the node do not have NVLINK interconnect ... leverage pipeline parallelism" | `sources/external/hardware/vllm-parallelism.md` |
| H08 | 제품/데이터시트 | RTX 5090 / RTX 6000 Ada | 2026-12-02 | fetch 2026-12-02 | "32 GB GDDR7"; "48GB GDDR6 with error-correcting code (ECC)" | `sources/external/hardware/rtx5090-rtx6000ada.md` |

## 로컬 S# 크로스워크

각 산출물은 자기 문서 안에서 `[S#]` 로 출처를 인용한다. 같은 `S1` 이라도 문서마다 가리키는 원문이 다르므로, 아래에서 문서별 로컬 S# 를 `SOURCES.md` 전역 ID(L/V/Q/M/R/P/H)로 대응시킨다. 매핑 불가 항목은 사유를 적었다. A·C 문서(w1)는 공통 레지스트리 S1~S31 을 쓰고, B 문서는 문서별 S1~S# 를 따로 쓰며, D 문서(w4)는 S01~S13, E 문서(w5)는 S-R#/S-P#/S-H# 를 쓴다.

### 개요

| 문서군 | 로컬 S# 범위 | 전역 ID 원칙 | 매핑 불가 |
|---|---|---|---|
| A·C (w1) | S1~S31 | L/V/Q/R 로 대응 | S10·S15·S18·S19·S23~S27·S30 |
| B1 (w2) | B-scheduler S1~S6, B-kv-manager S1~S9, B-prefill-cost S1~S9 | V/L 로 대응 | 없음 |
| B2 (w3) | B-backends S1~S8, B-apc S1~S14, B-quant-kernels S1~S19, B-metrics S1~S7, B-issues S1~S11 | V/Q 로 대응 | B-backends S4 |
| D (w4) | S01~S13 | M/Q/P 로 대응 | S09 일부 |
| E (w5) | S-R#(8), S-P#(16), S-H#(8) | R/P/H 로 대응 | 없음 |

### A·C 공통 레지스트리 (w1, S1~S31)

| 로컬 S# | 전역 ID | 비고 |
|---|---|---|
| S1 | L01·L02·L03·L04·L07 | `docs/JOURNAL.md` 여러 절 종합 |
| S2 | L04 | KV util 사다리 |
| S3 | L03 | free 306 MiB |
| S4 | L02 | batch 사다리·5×24k |
| S5 | L01 | 5×32k Q9·큐 |
| S6 | L09 | r6/p01 verdict |
| S7 | L10 | r6/p01 RESULT 실토큰 |
| S8 | L08 | r7/p13 verdict |
| S9 | L18 | r8 verdict tool_calls |
| S10 | 매핑 불가 | `agentic-ide/README.md`; SOURCES 전역 ID 없음(로컬 1차 문서) |
| S11 | L12 | `agentic-ide/gaps.md` |
| S12 | L13 | `infra/README.md` |
| S13 | L14 | `infra/litellm/config.yaml` |
| S14 | L15 | `docs/litellm-concurrency.md` |
| S15 | 매핑 불가 | `docs/perf-measurement-runbook.md`; SOURCES 미등재 |
| S16 | L17 | `docs/prompt-policy.md` |
| S17 | L16 | `infra/litellm/history_compaction.py` |
| S18 | 매핑 불가 | `.opencode/state/p1/r4/hook_feasibility.md`; SOURCES 미등재 |
| S19 | 매핑 불가 | `.opencode/state/p1r3/summary/final_config.md`; SOURCES 미등재 |
| S20 | L11 | `agentic-ide/measured.md` |
| S21 | Q07 | vLLM OpenAI server 문서 |
| S22 | Q06 | vLLM tool calling 문서 |
| S23 | 매핑 불가 | OpenAI Chat Completions create API; SOURCES 전역 ID 없음 |
| S24 | 매핑 불가 | OpenAI streaming events; SOURCES 전역 ID 없음 |
| S25 | 매핑 불가 | OpenAI error codes; SOURCES 전역 ID 없음 |
| S26 | 매핑 불가 | `opencode.ai/docs/providers`; SOURCES 전역 ID 없음 |
| S27 | 매핑 불가 | `opencode.ai/docs/models`; SOURCES 전역 ID 없음 |
| S28 | R01 | vLLM tag ref(저장소와 동일 원문) |
| S29 | Q08 | `protocol.py` ErrorInfo·tool_choice |
| S30 | 매핑 불가 | LiteLLM main client 초기화 소스; SOURCES 전역 ID 없음 |
| S31 | Q01·Q02 | vLLM APC/prefix_caching 문서 |

### B1 문서 (w2)

| 문서 | 로컬 S# → 전역 ID |
|---|---|
| B-scheduler | S1→V01, S2→V02, S3→V03, S4→V16, S5→V15, S6→L28 |
| B-kv-manager | S1→V04, S2→V05, S3→V06, S4→V14, S5→V10, S6→V07, S7→V08, S8→V09, S9→L28 |
| B-prefill-cost | S1→V12, S2→V11, S3→V10, S4→V13, S5→V01, S6→V02, S7→V04, S8→V08, S9→L28 |

### B2 문서 (w3)

| 문서 | 로컬 S# → 전역 ID |
|---|---|
| B-backends | S1→V17, S2→V17, S3→V18, S4→매핑 불가(`cmake/external_projects/vllm_flash_attn.cmake`; SOURCES V20 은 루트 CMakeLists.txt 만), S5→V21, S6→Q10, S7→V17, S8→V19 |
| B-apc | S1→Q01, S2→Q01, S3→V04, S4→V07, S5→V05, S6→V05, S7→Q01, S8→Q09, S9→Q09, S10→Q09, S11→Q02, S12→Q10, S13→Q10, S14→Q10 |
| B-quant-kernels | S1→V21, S2→V20, S3→Q12, S4→Q13, S5→V20, S6→Q05, S7→V17, S8→V20, S9→Q04, S10→V20, S11→Q14, S12→Q11, S13→Q10, S14→Q10, S15→V07, S16→Q03, S17→V17, S18→V18, S19→V19 |
| B-metrics | S1→Q09, S2→Q09, S3→Q09, S4→V05, S5→Q09, S6→Q09, S7→V04 |
| B-issues | S1~S11→Q10 (12개 이슈 스냅샷에 개별 이슈 포함) |

### D 문서 (w4, S01~S13)

| 로컬 S# | 전역 ID | 비고 |
|---|---|---|
| S01 | M01 | Qwen2.5-Coder-3B |
| S02 | M02 | Qwen3-4B |
| S03 | M03 | Phi-4-mini |
| S04 | M04 | Gemma-3-4B |
| S05 | M05 | Llama-3.2-3B |
| S06 | M06 | Qwen3-8B |
| S07 | M08 | vLLM 0.11.0 양자화 문서 |
| S08 | Q15 | vLLM main 양자화 delta |
| S09 | P05·P06·P07·P08·P09·P10 | 논문 8편 중 6편 대응. arXiv:2405.04532, 2306.14048 은 SOURCES P 미등재 |
| S10 | M09 (=H05) | NVIDIA NVFP4 블로그 |
| S11 | M10 | Qwen 라이선스 |
| S12 | M11 | Llama/Gemma 라이선스 |
| S13 | M12 | 교사·데이터셋 |

### E 문서 (w5)

| 문서 | 로컬 S# → 전역 ID |
|---|---|
| E-repos | S-R01→R01, S-R02→R02, … S-R08→R08 |
| E-papers | S-P01→P01, …, S-P16→P16 |
| E-hardware | S-H01→H01, …, S-H08→H08 |

- E 문서의 번호는 전역 번호와 1:1 로 같다(S-R01=R01). 매핑 불가 항목은 없다.

## 4. 우리 환경 적용

- 이 대장은 5동시·16GB·sm_120 결정의 근거 목록이다. 인용 ID 가 본문에 없으면 그 주장은 근거가 없는 것이다.
- 새 실험 설계 시 같은 URL 을 다른 ID 로 중복 인용하지 않는다. 미확인 ID 는 G-decisions 의 “필요 입력”으로 넘긴다.

## 5. 한계

- **중복 별칭**: M09 와 H05 는 같은 NVIDIA NVFP4 블로그다. M08 과 Q03·Q04 는 같은 vLLM 0.11.0 양자화 문서군이다. 인용 목적에 따라 ID 를 나눴다.
- **인용 길이**: 모든 인용은 25단어 이내다. `[요약]` 표시는 원문 인용이 아니다.
- **새 fetch 없음**: 이 대장은 w1~w5 가 이미 수집한 스냅샷과 로그를 병합한 것이다. 새 URL fetch·측정은 0건이다.
- **미확인**: D1 의 Llama/Gemma config(401), C3 의 라이브 opencode, B5 의 sm_120 커널 실행은 원문/실행 근거가 없다. 해당 ID 는 “출처 존재”이지 “사실 확정”이 아니다.

## 6. 반증

- 이 대장의 ID 가 본문에 없거나, 본문 인용이 이 표의 인용과 다르면 대장이 불완전하다.
- `done` 문서의 1차 출처가 2개 미만이면 INDEX 상태를 내려야 한다.

## 7. 결정 영향

- 새 실험 설계 시 이 대장의 ID 로 근거를 고정한다. 같은 URL 을 다른 ID 로 중복 인용하지 않는다.
- 미확인 ID 는 결정 문서(G3)의 “필요 입력”으로 넘긴다.
