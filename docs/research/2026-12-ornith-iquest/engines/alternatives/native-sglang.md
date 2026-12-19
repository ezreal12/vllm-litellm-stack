# SGLang (>=0.5.9) — Ornith/IQuest 지원, 스케줄러·RadixAttention·메모리 풀·툴 파서·5×15K·sm_120

- 작성: 2026-12-04 (KST)
- 범위: 단일 16GB GPU(RTX 5060 Ti, sm_120)에서 SGLang으로 Ornith-1.0-9B / IQuest-Coder-V1-7B·14B를 **한 번에 하나만** 올리는 A안 전제.
- 원칙: 모든 수치·주장에 공식 URL, 저장소 경로, 명령 출력 중 최소 하나를 붙인다. 확인하지 못한 값은 **미확인**으로 적고 확인 방법을 함께 적는다.
- 실행 여부: 이 문서는 **조사 문서**다. SGLang을 이 PC에서 기동·측정하지 않았다. 적재 판정은 전부 계산이며, 실제 성립은 기동 로그와 `nvidia-smi`로 확정해야 한다.

## 0. 세 줄 결론

1. **Ornith-1.0-9B는 SGLang >= 0.5.9의 공식 레시피가 있다.** 모델카드가 `--context-length 262144 --mem-fraction-static 0.85 --tool-call-parser qwen3_coder --reasoning-parser qwen3`를 직접 제시한다(2026-12-04 fetch, https://huggingface.co/ornith-ai/Ornith-1.0-9B).
2. **IQuest-Coder-V1은 SGLang 지원 목록에 Native=Y로 등재돼 있다.** SGLang arch 추적 이슈 #18458이 `IQuestCoderForCausalLM`을 `llama.py`, Native=Y로 적는다(2026-12-04 fetch, https://github.com/sgl-project/sglang/issues/18458). 단, 모델카드의 공식 서빙 레시피는 vLLM만 제공하므로 **SGLang 레시피·파서 조합은 공식 보증이 아니다**.
3. **5×15K 기준으로 IQuest-7B는 계산상 들어가고, IQuest-14B는 어렵고, Ornith-9B는 hybrid KV 실측 없이는 단정할 수 없다.** baseline Qwen2.5-Coder-7B의 KV는 **56 KiB/token**(`docs/research/16gb-agents/B02-capacity.md:88`: 57,344 B = 2×28×4×128×2)이며, 5×15,360 = 76,800 token에서 **4.1016 GiB**다(계산). Ornith는 full-attention 상한 **2.34 GiB(KV만; state 포함 2.58 GiB)**, hybrid 실제값 미확인이다.

## 1. 기준과 전제

| 항목 | 값 | 근거 |
|---|---|---|
| GPU | NVIDIA GeForce RTX 5060 Ti, 16,311 MiB, 유휴 free 15,004 MiB | `docs/research/16gb-agents/B05-engines.md:98`, `B02-capacity.md:63-66` |
| compute capability | 12.0 (sm_120) | `B05-engines.md:101` |
| OS 경로 | Windows 11 + WSL2 Ubuntu-24.04, Docker 미설치 | `B05-engines.md:99-100` |
| baseline 모델 | `Qwen/Qwen2.5-Coder-7B-Instruct-AWQ`, vLLM 0.11.0, 32k, 5 slots | `docs/research/2026-11-speed/W09-workload.md:5` |
| baseline KV | **56 KiB/token** (57,344 B) | `B02-capacity.md:88` |
| 5×15K 총 토큰 | 76,800 | 계산: 15,360 × 5 |
| baseline 5×15K KV | **4.1016 GiB** | 계산: 57,344 × 76,800 = 4,404,019,200 B |
| baseline 실측 처리량 | 5×24k 합산 27.31 tok/s, ITL p50 25.63 ms | `W09-workload.md:21-23` |

- **A안 고정**: 한 번에 한 모델만 GPU에 올린다. Ornith와 IQuest를 동시에 상주시키지 않는다. SGLang 컨테이너도 1개만 띄우고, 종료 후 `docker ps`와 `nvidia-smi`로 VRAM free를 확인한다.
- **금지**: `infra/docker-compose.yml`, `infra/.env` 수정. 실험은 임시 project/override/compose 파일로만 한다. 비밀값은 읽거나 출력하지 않는다.
- 이 문서의 SGLang 버전 기준은 모델카드 요구인 **>= 0.5.9**다. 2026-12-02 시점 저장소 HEAD는 `dd78cb2`(2026-12-02T06:53:47Z)이며, 안정 버전 표기는 별도 확인이 필요하다(`docs/research/2026-12-bottleneck/sources/external/repos/sgl-project__sglang.commit.json`).

## 2. 모델 지원 상태

### 2.1 Ornith-1.0-9B

| 항목 | 판정 | 근거 |
|---|---|---|
| SGLang 최소 버전 | **>= 0.5.9** | 모델카드: "Serving Ornith-1.0-9B requires ... SGLang ≥ 0.5.9" (fetch 2026-12-04) |
| 공식 기동 레시피 | 있음 | `python -m sglang.launch_server --model-path ... --context-length 262144 --mem-fraction-static 0.85 --tool-call-parser qwen3_coder --reasoning-parser qwen3` |
| 아키텍처 | Qwen3.5 계열, 9B dense, 멀티모달 태그 | 모델카드 태그 `qwen3_5`, `image-text-to-text`; Transformers 예시가 `AutoModelForMultimodalLM` 사용 |
| BF16 footprint | 약 19 GB | 모델카드: "dense ~9B model (≈19 GB in bf16)" |
| 4-bit 공식 체크포인트 | **미확인** | 카드가 GGUF 경로만 제시. AWQ/GPTQ/FP8 체크포인트 명시 없음 |
| GGUF | 있음(배급자 명시) | 카드: `deepreinforce-ai/Ornith-1.0-9B-GGUF`, `llama-server -hf ... -c 262144` |
| tool parser | `qwen3_coder` | 카드의 SGLang 레시피 |
| reasoning parser | `qwen3` | 카드의 SGLang 레시피 |
| 카드 내부 불일치 | 있음 | 사이드바 "Model size 1.47M params" vs 본문 "dense ~9B" → 사이드바 메타데이터 오류로 판단. **파라미터 수는 본문 9B를 채택하고, 정확한 safetensors 합은 미확인** |

> 왜 중요한가: Ornith는 `qwen3_5` 계열이고 카드가 멀티모달 예시를 제공하지만, **서빙 레시피는 텍스트 경로만** 제시한다. 비전 입력을 실제로 보낼 때의 KV·메모리·SGLang 지원은 **미확인**이다. 이 문서의 5×15K 계산은 텍스트 전용으로 본다.

### 2.2 IQuest-Coder-V1-7B / 14B

| 항목 | 7B-Instruct | 14B-Instruct | 근거 |
|---|---|---|---|
| SGLang arch 등재 | Native=Y (`llama.py`) | 동일 arch (`IQuestCoderForCausalLM`) | SGLang #18458 (fetch 2026-12-04) |
| SGLang PR | #16574 "Support IQuestCoder Model" (2026-01-06 생성, 2026-01-08 Closed) | 동일 | https://github.com/sgl-project/sglang/pull/16574 |
| PR 테스트 모델 | 40B-Instruct, `--tp 4 --trust-remote-code` | 해당 없음 | PR 본문 |
| 공식 SGLang 레시피 | **없음** (모델카드는 vLLM만) | **없음** | https://huggingface.co/IQuestLab/IQuest-Coder-V1-7B-Instruct (fetch 2026-12-04) |
| tool parser(카드) | `qwen3_coder` | `qwen3_coder` | 카드: "7B/14B Instruct ... should use `--tool-parser qwen3_coder`" |
| reasoning parser | **붙이지 말 것** (Instruct) | **붙이지 말 것** | 카드: "Do not set reasoning parser for Instruct LLMs" |
| custom code | 필요 (`auto_map`, `trust_remote_code`) | 필요 | 카드: "uses custom modeling code via Hugging Face's auto_map feature"; `transformers>=4.52.4` |
| 구조 | 14층, hidden 5120, 40 Q / 8 KV, 128K, vocab 76,800 | 28층, 동일 헤드 구성 | 카드 Model Overview 표 (fetch 2026-12-04) |
| 카드 내부 불일치 | 사이드바 "8B params" vs 표 "7B" | — | 카드 본문 표를 채택하고 정확한 파라미터 합은 **미확인** |

- **SGLang에서 IQuest를 쓸 때의 실제 리스크**는 arch 등재 여부가 아니라 **transformers 버전 정합**과 **tool parser 동작**이다. 내부 조사 `docs/research/2026-12-ornith-iquest/models/iquest/native-iquest-runtime.md:108`는 구버전 SGLang(0.5.4.post2)과 모델 코드의 `transformers` 고정 충돌 보고를 기록한다. 이 문서는 그 주장을 1차 재현하지 않았으므로 **미확인(내부 문서 인용)** 으로 표시한다.
- 카드가 쓰는 플래그 표기는 `--tool-parser`인데, SGLang·vLLM의 실제 플래그는 `--tool-call-parser`다(Ornith 카드 및 SGLang tool parser 문서, fetch 2026-12-04). **IQuest 카드의 `--tool-parser` 표기는 문서 오기 가능성이 높다.** 기동 시 `launch_server --help`로 확인해야 한다.

## 3. SGLang 내부 구조: 스케줄러·RadixAttention·메모리 풀

SGLang 서버 인자 문서(fetch 2026-12-04, https://docs.sglang.io/docs/advanced_features/server_arguments)에서 확인한 값:

| 계층 | SGLang 동작 | 인자/근거 |
|---|---|---|
| 스케줄 정책 | `fcfs` 기본, `lpm`(longest prefix match), `dfs-weight`, `lof`, `priority`, `routing-key`, `uniboost` 선택 | `--schedule-policy` |
| KV 캐시 | Radix tree 기반 prefix 재사용. eviction 정책 `lru` 기본, `lfu/slru/priority/tlru/joint_lru/state_cost` | `--radix-eviction-policy` |
| KV 풀 크기 | 모델 가중치 + KV를 한 번에 정적 할당. 미설정 시 `(GPU mem - reserved)/GPU mem`, 감지 실패 시 0.88 | `--mem-fraction-static` |
| prefill 청킹 | chunk 단위 prefill, `-1`이면 비활성 | `--chunked-prefill-size` |
| prefill 배치 상한 | 기본 16,384 token | `--max-prefill-tokens` |
| KV 압박 시 | decode 요청 회수 정책 `length`(기본) / `priority` | `--retraction-policy` |
| page 크기 | 기본 1 token | `--page-size` |
| hybrid Mamba/SWA | full-attention KV와 SWA/Mamba state를 한 버퍼에서 동적 분할 | `--enable-unified-memory` |
| 동시 실행 수 | `--max-running-requests`, `--max-queued-requests` | 동일 문서 |

**vLLM과의 구조 차이(중요)**:
- vLLM V1은 블록 단위 PagedAttention + APC, 기본 preemption은 `RECOMPUTE`다(`docs/research/2026-12-bottleneck/B-backends.md`, `B05-engines.md:22`).
- SGLang은 **RadixAttention**으로 prefix를 radix tree에 공유하고, KV가 부족하면 요청을 **retract 후 re-prefill**한다(`B05-engines.md:116`의 SGLang 행). 5동시 에이전트처럼 시스템 프롬프트가 긴 워크로드에서 SGLang의 prefix 재사용은 구조적 이점이 있다.
- 단, 16GB에서는 **Radix 캐시가 곧 KV 풀을 잠식**한다. `--mem-fraction-static`을 0.85로 두면 나머지 15%가 런타임/데스크톱 몫인데, 이 PC는 유휴에도 1,047 MiB를 데스크톱이 쓰므로(`B02-capacity.md:65`) 0.85가 안전 상한에 가깝다.

## 4. Tool parser / reasoning parser

SGLang 공식 tool parser 목록(fetch 2026-12-04, https://docs.sglang.io/docs/advanced_features/tool_parser):

| parser | 공식 대상 | Ornith/IQuest 적용 |
|---|---|---|
| `qwen3_coder` | Qwen3-Coder | **Ornith 카드 공식 레시피**, IQuest 7B/14B 카드 권장 |
| `qwen` | Qwen3 계열(Qwen3-Coder 제외) | 대체 후보(미검증) |
| `llama3`, `llama4`, `mistral`, `deepseekv3`, `glm`, `gpt-oss`, `granite_toolcall_parser`, `kimi_k2`, `minicpm5`, `pythonic`, `step3`, `xing4_0`, `apertus2509`, `ernie55` | 각 계열 | 해당 없음 |
| Ornith/IQuest 전용 parser | **없음** | 두 모델 모두 Qwen 계열 포맷을 재사용 |

- SGLang은 `--tool-call-parser`로 응답 파싱을 정의하고, `tool_choice="required"`/특정 함수 강제는 **Xgrammar 백엔드에서 지원**한다(문서: "Tool choice is fully supported with the Xgrammar backend, which is the default grammar backend"). `--grammar-backend xgrammar`가 기본이다.
- **주의**: SGLang 문서는 `pythonic` 파서에 대해 "this feature is still under development on Blackwell"이라고 적는다(fetch 2026-12-04). Ornith/IQuest가 쓰는 `qwen3_coder`에는 같은 경고가 없지만, **sm_120에서 tool_choice 강제와 스트리밍 tool_calls의 실제 동작은 미확인**이다.
- reasoning: Ornith는 `--reasoning-parser qwen3`로 `<think>`를 `reasoning_content`로 분리한다(카드). IQuest Instruct는 **reasoning parser를 붙이면 안 된다**(카드).

## 5. 5×15K 적재 계산

계산식: `KV bytes/token = 2(K,V) × layers × KV_heads × head_dim × bytes`. 5×15,360 = 76,800 token. **예산은 두 값을 섞지 않는다**: util 0.90 운용 예산은 `0.90 × 16,311 MiB = 14.33 GiB`, 부하 전 idle free는 `15,004 MiB = 14.65 GiB`다. 런타임/CUDA graph/데스크톱 몫으로 1.0~1.5 GiB를 남긴다.

| 모델 | KV/token | 5×15K KV | 4-bit weights(현실치) | KV+weights | 판정 |
|---|---:|---:|---:|---:|---|
| **baseline Qwen2.5-Coder-7B** | **56 KiB** | **4.1016 GiB** | AWQ ≈ 5.2 GiB(실측 model loading) | ≈ 9.3 GiB | 현재 운용 중(실측) |
| **IQuest-7B** | 56 KiB | 4.1016 GiB | 3.26 GiB | 7.36 GiB | **계산상 가능 여유** |
| **IQuest-14B** | 112 KiB | 8.2031 GiB | 6.52 GiB | 14.72 GiB | **계산상 초과 위험**(14.72 > util 0.90 예산 14.33, > idle free 14.65; 런타임 몫 0) |
| **Ornith-9B (full-attn 상한)** | **32 KiB** | **2.3438 GiB** | **7.22 GiB**(전량 4-bit 하한 4.38) | **9.56 GiB** | 계산상 가능, **hybrid 실제 KV 미확인** |
| **Ornith-9B (KV+state 포함)** | 32 KiB + state | 2.5836 GiB | 7.22 GiB(4.38 하한) | 9.80 GiB | `arch:154-173`; hybrid state 포함 |

계산 근거:
- IQuest-7B: 2×14×8×128×2 = 57,344 B = 56 KiB. 76,800 × 57,344 = 4,404,019,200 B = 4.1016 GiB.
- IQuest-14B: 2×28×8×128×2 = 114,688 B = 112 KiB. 76,800 × 114,688 = 8,808,038,400 B = 8.2031 GiB. 내부 문서 `native-iquest-arch.md:83-88`와 일치.
- Ornith: `config.json` 기준 full attention **8층**, 4 KV heads, **head_dim 256**이므로 full-attention 상한은 `2×8×4×256×2 = 32,768 B = 32 KiB/token`이다(`models/ornith/native-ornith-arch.md:22,125-127`). Qwen3.5는 hybrid Gated DeltaNet + Gated Attention이라 실제 per-token KV는 이 상한 이하이고, 시퀀스당 state가 추가된다. 실제 값은 기동 로그 `GPU KV cache size`로만 확정된다.
- weights: 현실적 weight-only 4-bit(임베딩·lm_head bf16 유지)는 **7.22 GiB**(`models/ornith/native-ornith-arch.md:195`), 전량 4-bit 하한은 **4.38 GiB**(`:198`)다. 4.42는 전량 4-bit 하한 계열의 명목값일 뿐이다. 적재 판정은 보수적으로 **7.22 GiB**를 쓴다. **공식 4-bit 체크포인트는 미확인**이며 GGUF Q4_K_M은 별도 파일 크기 확인이 필요하다(미확인).
- IQuest weights: 7B×2 B = 13.04 GiB(bf16), 14B×2 B = 26.08 GiB(bf16); 4-bit 명목은 각 3.26 / 6.52 GiB. 내부 문서 `native-iquest-arch.md:103-104`와 일치.

**판정 요약**:
- **IQuest-7B**: 5×15K가 계산상 가장 현실적이다. 단 4-bit 체크포인트·custom arch 양자화 경로가 **미확인**이므로, BF16 weights(13.04 GiB)로는 KV 4.10 GiB와 함께 절대 안 들어간다.
- **IQuest-14B**: 5×15K BF16 KV는 계산상 불성립에 가깝다. FP8 KV(4.1016 GiB)로 낮추면 KV+weights ≈ 10.62 GiB로 여유가 생기지만, FP8 KV 커널·품질 검증이 선행되어야 한다.
- **Ornith-9B**: 4-bit weights + hybrid KV가 16GB에 들어갈 여지가 크지만, **공식 4-bit 체크포인트가 없고** hybrid KV 실측이 없다. "조건부"가 정확한 표현이다.

## 6. sm_120 / 커널 지원

| 항목 | 확인된 내용 | 판정 |
|---|---|---|
| 설치 전제 | "These instructions target Linux with NVIDIA GPUs"; pip/source는 **CUDA 13 Toolkit** 필요 | Linux/WSL2 전제. Windows 네이티브 아님 |
| Docker 이미지 | CUDA 13 환경. `-cu12`/`-cu129` 태그는 더 이상 발행되지 않고 `v0.5.19-cu129`가 마지막 CUDA 12 태그 | CUDA 13 드라이버 필요 |
| 기본 attention 백엔드 | **FlashInfer**가 기본, "It only supports sm75 and above" | sm_120은 sm75 이상 → 이론상 대상 |
| FlashInfer 문제 시 | `--attention-backend triton --sampling-backend pytorch`로 전환 | **fallback 경로 있음** |
| sm_120 명시 문구 | 설치 문서에 **sm_120 전용 문구 없음** | "공식적으로 sm_120 보증"은 **미확인** |
| NVFP4 KV | `--kv-cache-dtype nvfp4`는 "require CUDA 12.8+ and PyTorch 2.8.0+" | sm_120에서 후보이나 실측 미확인 |
| MXFP8 KV | `mxfp8`은 FA4 백엔드 지원 | sm_120 + FA4 조합 **미확인** |

- SGLang은 vLLM처럼 `sm_120` 전용 백엔드 이름을 문서에 노출하지 않는다. 따라서 "sm_120에서 SGLang이 돈다"는 것은 **CUDA 13 + FlashInfer(sm75+) + Triton fallback** 조합으로 추론한 것이며, **이 PC에서의 실측은 없다**.
- WSL2 관련 위험은 기존 조사에 있다: SGLang `--tp-size 2`가 WSL2에서 CUDA multicast 부재로 SIGFPE를 낸 사례(`B05-engines.md:46`, `B05-engines.md:161`). **단일 GPU(tp=1)에는 해당하지 않지만**, WSL2 경로 자체의 안정성은 별도 확인이 필요하다.

### 6.1 타 엔진 대비 위치 (요약)

| 항목 | SGLang | TensorRT-LLM | llama.cpp | LMDeploy |
|---|---|---|---|---|
| Ornith 지원 | **공식 레시피(>=0.5.9)** | 없음 | **GGUF 경로** | 없음 |
| IQuest 지원 | Native=Y(레시피는 비공식) | 없음 | 미확인 | 없음 |
| tool parser | `qwen3_coder`/`qwen` | `qwen3`(Qwen3.5 가이드) | Jinja+generic | `qwen`/`llama3`/`internlm` |
| KV 관리 | RadixAttention+retraction | paged KV+IFB | 슬롯 KV, paged 없음 | blocked KV(sm120 KV quant 없음) |
| 5×15K 즉시 후보 | Ornith(4-bit 필요), IQuest-7B | N/A | **Ornith GGUF Q4** | N/A |
| fallback | `--model-impl transformers`, Triton | 새 모델 구현 | `--fit`/`-ctk`/template | `custom_module_map` |

상세 비교는 `native-engines-alt.md`, 양자화/커널은 `native-quant-kernels.md`.

## 7. Quantization / KV 옵션 (SGLang)

SGLang 서버 인자 문서(fetch 2026-12-04)에서 확인한 허용값:

| 구분 | 허용값 | Ornith/IQuest 적용 |
|---|---|---|
| weight quant | `awq`, `fp8`, `gptq`, `marlin`, `gptq_marlin`, `awq_marlin`, `bitsandbytes`, `gguf`, `modelopt`, `modelopt_fp8`, `modelopt_fp4`, `nvfp4_online`, `w4afp8`, `mxfp4`, `compressed-tensors`, `quark`, ... | Ornith는 공식 4-bit 없음. IQuest는 custom arch라 **양자화 경로 미확인** |
| KV dtype | `auto`, `fp8_e5m2`, `fp8_e4m3`, `mxfp8`, `bf16`, `bfloat16`, `int8`(Ascend만), `nvfp4`, `fp4_mx_block16` | 비-MLA 모델은 `fp8_e4m3` 후보. 품질 게이트 필요 |
| KV scale | FP8 KV면 `--quantization-param-path`로 scaling factor JSON 공급 권장. 없으면 1.0 | 보정 없이 쓰면 정확도 리스크 |
| multimodal | `--enable-multimodal` / `--disable-multimodal` | Ornith 비전 경로 실험 시 필요. 텍스트만이면 비활성 |
| weights 로드 | `--load-format gguf` 지원 | Ornith GGUF를 SGLang으로 올리는 경로가 이론상 가능(미검증) |

- **중요**: SGLang의 `--quantization awq` 등은 **AWQ 체크포인트**를 전제한다. Ornith/IQuest는 공식 AWQ/GPTQ/FP8 체크포인트가 확인되지 않았다. 따라서 "SGLang에서 4-bit로 올린다"는 것은 (a) 커뮤니티 양자화 체크포인트를 쓰거나 (b) 직접 양자화하는 것을 뜻하며, 둘 다 **품질·호환성 게이트**가 필요하다.
- `--kv-cache-dtype fp8_e4m3`은 5×15K KV를 절반으로 줄인다(IQuest-14B: 8.20 → 4.10 GiB). 그러나 SGLang 문서는 per-tensor scale만 권고하고, 융합 dequant-attention 최적화 여부는 명시하지 않는다. **지연 이득이 아니라 용량 이득**으로 기대해야 한다.

## 8. Fallback 경로

| 실패 지점 | SGLang fallback | 근거 |
|---|---|---|
| OOM (모델+KV) | `--mem-fraction-static`을 낮춘다(예: 0.85 → 0.70) | 서버 인자 문서: "If you see out-of-memory errors ... smaller value" |
| 긴 프롬프트 prefill OOM | `--chunked-prefill-size 4096` 등으로 낮춘다 | 서버 인자 문서 |
| attention 커널 문제 | `--attention-backend triton --sampling-backend pytorch` | 설치 문서 FlashInfer 절 |
| 아키텍처 미인식 | `--model-impl transformers`로 HF 구현 fallback | 서버 인자 문서: "auto ... fall back to the Transformers implementation" |
| 모델이 GGUF만 있음 | `--load-format gguf` | 서버 인자 문서 |
| tool call 파싱 실패 | `--tool-call-parser qwen` 또는 `qwen3_coder` 교차 시도 + `/parse_function_call`로 단독 검증 | tool parser 문서 |
| tool_choice 강제 실패 | Xgrammar 백엔드 확인(`--grammar-backend xgrammar`) | tool parser 문서 |

- **SGLang에는 "임의 모델을 자동으로 네이티브 커널로 컴파일"하는 fallback이 없다.** `--model-impl transformers`는 HF 구현을 vLLM/SGLang attention 레이어에 연결하는 경로이며, IQuest처럼 `auto_map` custom code가 있는 모델에서 실제로 동작하는지는 **기동 로그로 확인해야 한다**.

## 9. 한계와 미확인

| 항목 | 상태 | 확인 방법 |
|---|---|---|
| SGLang >= 0.5.9의 정확한 최신 안정 버전 | 미확인 | GitHub Releases 태그 확인(2026-12-02 HEAD는 `dd78cb2`) |
| Ornith의 실제 KV/token (hybrid) | 미확인 | 기동 로그 `GPU KV cache size`와 5×15K 부하 후 free |
| Ornith 4-bit 체크포인트 유무·품질 | 미확인 | HF 파일 목록에서 `*awq*`/`*gptq*`/`*fp8*`/GGUF 크기 확인 |
| Ornith GGUF의 SGLang 로딩 | 미확인 | `--load-format gguf`로 기동, 로그 확인 |
| IQuest-7B/14B의 SGLang 공식 레시피 | 없음 | SGLang 문서/PR에 레시피 추가 여부 추적 |
| IQuest custom arch의 SGLang 양자화 지원 | 미확인 | AWQ/GPTQ 체크포인트로 기동 후 `quantization` 로그 |
| sm_120에서 SGLang FlashInfer/Triton 실동작 | 미확인 | WSL2에서 기동 후 `nvidia-smi`·로그 |
| IQuest 카드의 `--tool-parser` 표기 | 문서 오기 가능성 | `python -m sglang.launch_server --help`로 실제 플래그 확인 |
| SGLang tool_choice의 sm_120 동작 | 미확인 | `tool_choice="required"` 실호출 |

## 10. 실험 절차 (A안 직렬화)

이 Task는 문서 작성 범위이므로 실제 기동은 하지 않는다. 실행자는 아래 순서를 지킨다.

1. `docker ps`로 기존 컨테이너 확인. 메인 vLLM이 떠 있으면 **파일 수정 없이** `docker compose -f infra/docker-compose.yml stop vllm`로 GPU를 비운다.
2. `nvidia-smi --query-gpu=memory.total,memory.used,memory.free --format=csv`로 실험 전 free 기록.
3. 임시 디렉토리에 실험 전용 compose/override를 만들고 `-p sglang-exp -f <temp>.yml`로 **SGLang 컨테이너 1개만** 띄운다. `infra/docker-compose.yml`·`infra/.env`는 수정하지 않는다.
4. 이미지 태그를 고정한다(예: `lmsysorg/sglang:v0.5.23` 등 실제 릴리스 태그). `latest` 금지.
5. Ornith: 카드 레시피 그대로 `--context-length 262144 --mem-fraction-static 0.85 --tool-call-parser qwen3_coder --reasoning-parser qwen3`. 단 5×15K 실험이므로 `--context-length`는 15,360 이상이면 충분하고, 262144로 두면 KV 풀이 불필요하게 커진다 → **실험에서는 `--context-length 16384` 수준으로 낮춘다**.
6. IQuest: `--trust-remote-code --tool-call-parser qwen3_coder`. Instruct에는 `--reasoning-parser`를 붙이지 않는다.
7. 기동 로그에서 `GPU KV cache size`, `quantization`, arch 인식, `Using ... backend`를 기록한다.
8. 5동시 15,360 프롬프트로 TTFT/ITL/tok/s와 free를 측정한다.
9. 컨테이너 stop/rm 후 `docker ps`와 `nvidia-smi` free로 GPU 반환을 확인하고, 메인 vLLM을 재기동한다.

## 11. 출처

| ID | 자료 | URL/경로 | 확인 |
|---|---|---|---|
| S1 | Ornith-1.0-9B 모델카드 | https://huggingface.co/ornith-ai/Ornith-1.0-9B | 2026-12-04 fetch |
| S2 | IQuest-Coder-V1-7B-Instruct 모델카드 | https://huggingface.co/IQuestLab/IQuest-Coder-V1-7B-Instruct | 2026-12-04 fetch |
| S3 | SGLang 서버 인자 | https://docs.sglang.io/docs/advanced_features/server_arguments | 2026-12-04 fetch |
| S4 | SGLang tool parser | https://docs.sglang.io/docs/advanced_features/tool_parser | 2026-12-04 fetch |
| S5 | SGLang 설치 | https://docs.sglang.io/docs/get-started/install | 2026-12-04 fetch |
| S6 | SGLang PR #16574 | https://github.com/sgl-project/sglang/pull/16574 | 2026-12-04 fetch |
| S7 | SGLang arch 추적 #18458 | https://github.com/sgl-project/sglang/issues/18458 | 2026-12-04 fetch |
| S8 | SGLang 저장소 HEAD 스냅샷 | `docs/research/2026-12-bottleneck/sources/external/repos/sgl-project__sglang.commit.json` | 로컬 |
| S9 | baseline KV 56 KiB | `docs/research/16gb-agents/B02-capacity.md:88` | 로컬 |
| S10 | GPU/플랫폼 실측 | `docs/research/16gb-agents/B05-engines.md:98-101` | 로컬 |
| S11 | baseline 워크로드 | `docs/research/2026-11-speed/W09-workload.md:5,21-23` | 로컬 |
| S12 | IQuest 구조/KV 내부 조사 | `docs/research/2026-12-ornith-iquest/models/iquest/native-iquest-arch.md:83-104` | 로컬(2차) |
| S13 | IQuest 런타임 내부 조사 | `docs/research/2026-12-ornith-iquest/models/iquest/native-iquest-runtime.md:108` | 로컬(2차) |
| S14 | 엔진 비교 선행 조사 | `docs/research/16gb-agents/B05-engines.md` | 로컬(2차) |
| S15 | Qwen3.5 구조 | `docs/2026-12-coding-agent-llm-shortlist.md:159,326` | 로컬(2차) |

## 12. 변경 이력

| 날짜 | 변경 | 근거 |
|---|---|---|
| 2026-12-04 | 최초 작성. Ornith/IQuest SGLang 지원, 스케줄러·Radix·메모리 풀·툴 파서·5×15K·sm_120·fallback 정리 | S1–S15 |
| 2026-12-04 | baseline KV를 144 KiB가 아니라 **56 KiB**로 고정 | 부모 지시 #258, `B02-capacity.md:88` |
