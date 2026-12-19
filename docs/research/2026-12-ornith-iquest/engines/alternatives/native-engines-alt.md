# 대안 네이티브 엔진 — TensorRT-LLM / llama.cpp / LMDeploy (Ornith·IQuest, 5×15K, sm_120)

- 작성: 2026-12-04 (KST)
- 대상: SGLang 외 대안 엔진 3종. SGLang 자체 분석은 `native-sglang.md`, 양자화/커널 매트릭스는 `native-quant-kernels.md`.
- 전제: 단일 16GB GPU(RTX 5060 Ti, sm_120), A안(한 번에 한 모델), baseline `Qwen2.5-Coder-7B-Instruct-AWQ`(KV **56 KiB/token**, `docs/research/16gb-agents/B02-capacity.md:88`).
- 실행 여부: 이 문서는 **조사 문서**다. 세 엔진 모두 이 PC에서 기동하지 않았다. 판정은 공식 문서·저장소·계산에 근거하며, 실제 성립은 기동 로그와 `nvidia-smi`로 확정한다.

## 0. 결론 요약

1. **TensorRT-LLM은 Ornith/IQuest를 지원하지 않는다.** 지원 모델 표에 두 모델의 arch가 없고, Qwen3.5는 **MoE(397B-A17B)만** 등재되어 있다(2026-12-04 fetch, https://nvidia.github.io/TensorRT-LLM/models/supported-models.html). 9B dense Ornith와 IQuest는 "Adding a New Model" 없이는 불가능하다.
2. **llama.cpp는 Ornith의 유일한 즉시 실행 경로다.** Ornith 카드가 `deepreinforce-ai/Ornith-1.0-9B-GGUF`와 `llama-server -hf ... -c 262144`를 직접 제시한다. 단 tool call은 전용 파서가 아니라 **Jinja 템플릿 + generic handler** 경로이므로, Ornith의 `<tool_call>` 포맷이 실제로 파싱되는지는 미확인이다.
3. **LMDeploy는 두 모델 모두 공식 지원 밖이다.** 지원 표에 Ornith/IQuest 행이 없고, tool parser는 `internlm/qwen/llama3` 세 개뿐이며, KV quant 지원 GPU 목록이 **Hopper에서 끝나 sm_120이 없다**(2026-12-04 fetch, https://lmdeploy.readthedocs.io/en/latest/supported_models/supported_models.html, https://lmdeploy.readthedocs.io/en/latest/llm/api_server_tools.html, https://lmdeploy.readthedocs.io/en/latest/quantization/kv_quant.html).
4. **5×15K 기준으로는 llama.cpp + Ornith GGUF만 "계산상 후보"다.** IQuest-14B는 어떤 엔진에서도 16GB에 어렵고, IQuest-7B는 llama.cpp GGUF 변환이 확인되지 않아 미확인이다.

## 1. 한눈 비교

| 항목 | TensorRT-LLM | llama.cpp | LMDeploy |
|---|---|---|---|
| 확인된 버전(2026-11-27 선행 조사 기준) | 1.3.0 stable / 1.4.0rc 계열(`B05-engines.md:58`) | v1.1.0, b-build 일 단위(`B05-engines.md:57`) | 저장소 HEAD `00dbc41`(2026-12-02), 릴리스 태그 미확인 |
| Windows 네이티브 | ✗ (v0.18.0 deprecated, v0.19.0 제거)(`B05-engines.md:35,88`) | ○ (공식 win-cuda zip)(`B05-engines.md:87`) | **미확인**(Linux 전제로 알려져 있으나 이번 턴 설치 문서를 확인하지 않음) |
| WSL2/Docker | ○ (NGC 컨테이너, Linux 호스트) | ○ | **미확인**(이번 턴 WSL/Docker 절차 확인 안 함) |
| Ornith 지원 | **없음** | **있음**(GGUF 배급자 경로) | **없음** |
| IQuest 지원 | **없음** | **미확인**(공식 GGUF 없음) | **없음** |
| Qwen3.5 계열 지원 | MoE만 (`Qwen3_5MoeForCausalLM`) | GGUF 변환 시 계열 지원(세부 arch 미확인) | Qwen3.5 행 있음(TurboMind/PyTorch), Ornith 아님 |
| tool parser 방식 | `--tool_parser qwen3`(Qwen3.5 가이드) | Jinja 템플릿 + native/generic handler | `--tool-call-parser internlm\|qwen\|llama3` |
| KV 관리 | paged KV + in-flight batching + KV reuse | 슬롯별 연속 KV, unified KV, **paged/preempt 없음** | TurboMind blocked KV + persistent batch |
| sm_120 공식 보증 | quant matrix에 `Blackwell(sm120)` 행 있음 | CUDA 13.3 Windows 바이너리 배포, arch 문구 미확인 | **KV quant GPU 목록에 sm_120 없음** |
| 16GB 적합성 | 모델 미지원으로 N/A | Ornith GGUF Q4가 유일 후보 | 모델 미지원으로 N/A |

## 2. TensorRT-LLM

### 2.1 모델 지원

공식 지원 모델 표(fetch 2026-12-04)에서 확인한 사실:

- `Qwen3_5MoeForCausalLM` 행: **Qwen3.8-MoE, Qwen3.5-MoE** — 예시 `Qwen/Qwen3.8-2.4T-A95B`, `Qwen/Qwen3.5-397B-A17B`.
- `Qwen3_5ForConditionalGeneration`은 **멀티모달 표**에만 있고, Qwen3.5 dense를 위한 행은 텍스트 표에 없다.
- **Ornith-1.0-9B, IQuest-Coder-V1의 arch 행은 없다.**
- 새 모델은 `Adding a New Model` 절차로 직접 구현해야 한다(문서 좌측 "Models > Adding a New Model").

> Ornith는 Qwen3.5 기반이지만 **9B dense**다. TRT-LLM 표의 Qwen3.5 항목은 MoE(397B-A17B)이므로, "Qwen3.5가 지원되니 Ornith도 된다"는 추론은 성립하지 않는다.

### 2.2 스케줄러 / 메모리

| 항목 | TensorRT-LLM | 근거 |
|---|---|---|
| batching | in-flight batching(IFB) | https://nvidia.github.io/TensorRT-LLM/features/paged-attention-ifb-scheduler.html |
| KV | paged KV cache, KV cache reuse | 동일 문서 |
| prefill | chunked context(chunked prefill) | 동일 문서 |
| scheduler | capacity scheduler, `SchedulerConfig`, `CapacitySchedulerPolicy` | API Reference 목록 |
| KV quant | FP8 KV, NVFP4 KV(사전 양자화 필요) | https://nvidia.github.io/TensorRT-LLM/features/quantization.html |
| KV 압박 | KV cache compression, offloading, block reuse | 기능 목록 |

- 16GB 단일 카드에서 TRT-LLM의 문제는 스케줄러가 아니라 **모델 미지원**과 **빌드/컨테이너 전제**다. 1.3.0에서 TensorRT 백엔드가 제거되어 PyTorch 백엔드만 남았고(`B05-engines.md:34`), Windows는 v0.18.0부터 폐기됐다(`B05-engines.md:35`).
- Qwen3.5 가이드의 전제: **Linux, CUDA Driver 575+, Docker + NVIDIA Container Toolkit**(fetch 2026-12-04, https://nvidia.github.io/TensorRT-LLM/deployment-guide/deployment-guide-for-qwen3.8-qwen3.5-on-trtllm.html). 이 PC는 Docker 미설치(`B05-engines.md:100`)이므로 즉시 실행 불가다.

### 2.3 Tool parser

- Qwen3.5 가이드의 기동 예: `trtllm-serve <model> --reasoning_parser qwen3_5 --tool_parser qwen3`.
- 즉 TRT-LLM은 **모델별 parser 이름**을 받는다. Ornith/IQuest용 parser 이름은 문서에 없다.
- Ornith 카드가 요구하는 `qwen3_coder`(SGLang/vLLM)에 해당하는 TRT-LLM parser는 확인되지 않았다 → **미확인**.

### 2.4 5×15K / sm_120

- 모델 미지원이므로 5×15K 적재 계산은 의미가 없다(N/A).
- 양자화 하드웨어 매트릭스(fetch 2026-12-04)는 **`Blackwell(sm120)` 행**을 명시한다: NVFP4 Y, MXFP4 Y, FP8(per tensor) Y, FP8 KV Y. **W4A16/W4A8 AWQ·GPTQ는 sm120 칸이 비어 있다.**
- 지원 하드웨어 페이지는 데이터센터 Blackwell(B200/GB200/B300/GB300/DGX Spark), Hopper, Ada L20/L40, Ampere A100만 나열한다. **소비자 RTX 50은 이름으로 나열되지 않는다.**
- 따라서 "sm_120에서 TRT-LLM이 NVFP4/FP8로 돈다"는 것은 **양자화 매트릭스 행에는 근거가 있지만, 소비자 카드 실측은 미확인**이다.

## 3. llama.cpp

### 3.1 모델 지원

| 모델 | 경로 | 판정 |
|---|---|---|
| Ornith-1.0-9B | 카드가 `deepreinforce-ai/Ornith-1.0-9B-GGUF`와 `llama-server -hf ... -c 262144` 제시(fetch 2026-12-04) | **공식 배급자 GGUF 경로 있음** |
| IQuest-7B/14B | 카드에 GGUF 경로 없음. HF "Browse Quantizations" 위젯은 일반 링크 | **공식 GGUF 미확인** |
| Qwen3.5 계열 | llama.cpp는 GGUF 변환기를 통해 지원. Ornith가 Qwen3.5 계열이라는 사실만으로 tool template 호환은 보장되지 않음 | **부분** |

- llama.cpp는 `-hf <repo>[:quant]`에서 quant 생략 시 **Q4_K_M**을 기본으로 고른다(fetch 2026-12-04, https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/server/README.md: `-hf ... quant is optional ... default to Q4_K_M`).
- Ornith 카드의 `-c 262144`는 **최대 컨텍스트**다. 5×15K 실험에서는 `-c 16384` 수준으로 낮춰 KV를 아껴야 한다.

### 3.2 스케줄러 / 메모리

| 항목 | llama.cpp | 근거 |
|---|---|---|
| continuous batching | 기본 enabled (`-cb`) | README |
| KV 구조 | 슬롯별 연속 KV, `--kv-unified`(슬롯 auto면 기본 enabled) | README |
| paged attention | **없음** | `B05-engines.md:117` |
| preemption | **없음** — 컨텍스트 시프트/절단으로 대응 | `B05-engines.md:117` |
| prompt cache | `--cache-prompt` 기본 enabled, `--cache-reuse` 기본 0(비활성) | README |
| 메모리 자동 맞춤 | `-fit` 기본 on, `--fit-target` 기본 1024 MiB | README |
| GPU 레이어 | `-ngl auto/all/N` | README |
| MoE offload | `--cpu-moe`, `--n-cpu-moe`, `--moe-cache-mib` | README |

- llama.cpp의 16GB 전략은 **가중치를 Q4로 줄이고, KV를 `-ctk/-ctv`로 추가 압축**하는 것이다. `-ctk q4_0` 같은 극단 KV 양자화는 tool calling 품질을 크게 떨어뜨릴 수 있다는 경고가 공식 문서에 있다(fetch 2026-12-04, function-calling.md: "Beware of extreme KV quantizations (e.g. `-ctk q4_0`)").
- `--fit`이 기본 on이므로, 16GB에서 자동으로 ctx/레이어를 줄일 수 있다. 다만 자동 조정은 **재현성을 해치므로** 실험에서는 `--fit off` + 명시적 `-c/-ngl`을 권한다.

### 3.3 Tool parser

llama.cpp에는 SGLang/vLLM식 `--tool-call-parser` 이름이 없다. 대신:

- `--jinja`가 **기본 enabled**이고, 모델의 chat template으로 tool call을 처리한다(README).
- `docs/function-calling.md`(fetch 2026-12-04): "Function calling is supported for all models". 네이티브 포맷 목록에 **Qwen 2.5 / Qwen 2.5 Coder / Hermes / Llama 3.x / Mistral Nemo / Functionary / Command R7B / GPT-OSS**가 있다.
- **Qwen3.5/Ornith 전용 native handler는 목록에 없다.** 템플릿이 인식되지 않으면 `Chat format: Generic`으로 떨어지며, 문서는 "Generic support may consume more tokens and be less efficient"라고 적는다.
- `--reasoning-format deepseek`는 `<think>`를 `reasoning_content`로 분리한다(README). Ornith의 `<think>`에는 이 옵션이 맞을 수 있으나 **실측 미확인**.
- tool용 템플릿은 `/props`의 `chat_template`/`chat_template_tool_use`로 확인하라는 것이 공식 안내다(function-calling.md).

**판정**: Ornith GGUF의 tool call은 (a) Qwen3.5용 tool-aware Jinja 템플릿이 GGUF에 포함돼 있거나 (b) `--chat-template-file`로 직접 넣어야 한다. 어느 쪽도 **미확인**이다. `--jinja`만 믿고 "tool_calls가 나온다"고 가정하면 안 된다.

### 3.4 5×15K 적재 (계산)

| 모델 | weights(추정) | 5×15K KV | 합 | 판정 |
|---|---:|---:|---:|---|
| Ornith-9B Q4_K_M | ≈ 5.0 GiB (9B × ~4.8 bit) | 2.34 GiB full-attn KV + 0.24 GiB state = 2.58 GiB | ≈7.6 GiB | **계산상 가능**, hybrid KV 실측 필요 |
| IQuest-7B Q4_K_M | ≈ 3.9 GiB | 4.1016 GiB | ≈ 8.0 GiB | 계산상 가능하나 **공식 GGUF 없음** |
| IQuest-14B Q4_K_M | ≈ 7.8 GiB | 8.2031 GiB | ≈ 16.0 GiB | **불가**(런타임 몫 없음) |

- weights 추정은 `params × 4.8 bit / 8`의 명목 계산이며, 실제 GGUF 파일 크기(메타데이터·임베딩·lm_head 포함)로 확인해야 한다. **공식 파일 크기는 미확인**.
- llama.cpp는 KV를 `f16` 기본으로 두므로(`-ctk/-ctv` 기본 f16), 위 KV는 BF16 상당이다. `-ctk q8_0 -ctv q8_0`으로 절반, `q4_0`으로 1/4까지 줄일 수 있지만 tool 품질 리스크가 있다.

## 4. LMDeploy

### 4.1 모델 지원

공식 지원 표(fetch 2026-12-04)에서:

| 엔진 | Qwen3.5 | Ornith | IQuest |
|---|---|---|---|
| TurboMind (CUDA) | Yes (MLLM). **KV INT8 Yes, KV INT4 No, W4A16 Yes** | 없음 | 없음 |
| PyTorch engine (CUDA) | Yes (MLLM). **KV INT8 No, KV INT4 No, W8A8 No, W4A16 No** | 없음 | 없음 |

- TurboMind Qwen3.5 주석 [3]: "TurboMind does not currently support the vision encoder for the Qwen3.5 series." Ornith가 비전 태그를 갖지만, **Ornith 자체는 지원 표에 없다.**
- LMDeploy에서 새 모델을 쓰려면 `lmdeploy/pytorch/models/module_map.py` 등록 또는 `PytorchEngineConfig(custom_module_map=...)`가 필요하다(fetch 2026-12-04, https://lmdeploy.readthedocs.io/en/latest/advance/pytorch_new_model.html).

### 4.2 스케줄러 / 메모리

| 항목 | LMDeploy | 근거 |
|---|---|---|
| TurboMind | persistent batch(continuous batching), blocked KV cache, dynamic split&fuse | https://lmdeploy.readthedocs.io/en/latest/ |
| PyTorch engine | paged KV, CUDA graph, TP | https://lmdeploy.readthedocs.io/en/latest/advance/pytorch.html |
| prefix cache | Automatic Prefix Caching (TurboMind config) | 위 인덱스 |
| KV quant | `quant_policy=4/8`, TurboQuant `quant_policy=42`(PyTorch only) | https://lmdeploy.readthedocs.io/en/latest/quantization/kv_quant.html |
| KV quant GPU | V100, 20/T4, 30/A10/A100, 40, H100/H200 — **Hopper에서 목록 끝** | 동일 문서 |

- **sm_120 부재가 결정적이다.** LMDeploy KV quant 문서의 지원 GPU 목록에 Blackwell/RTX 50이 없다. 따라서 16GB에서 KV를 줄일 수단이 공식적으로 없고, Qwen3.5 PyTorch 엔진은 KV INT8조차 `No`다.
- TurboQuant는 K4/V2로 5× KV 절감을 주장하지만 **PyTorch only, MLA 미지원, spec decode 미지원, head_dim 2의 거듭제곱 요구**다(같은 문서).

### 4.3 Tool parser

- `--tool-call-parser` 지원 이름: **`internlm`, `qwen`, `llama3`** 뿐이다(fetch 2026-12-04, https://lmdeploy.readthedocs.io/en/latest/llm/api_server_tools.html).
- Ornith 카드가 요구하는 `qwen3_coder`, IQuest 카드가 요구하는 `qwen3_coder`는 **목록에 없다**.
- 따라서 두 모델을 LMDeploy에서 쓸 경우 tool call은 (a) `qwen` parser로 우연히 파싱되기를 기대하거나 (b) 직접 parser를 추가해야 한다. **공식 보증 없음.**

### 4.4 5×15K / sm_120

- 모델 미지원 + KV quant sm_120 미지원 → **N/A**.
- 굳이 Qwen3.5 계열을 올린다면 PyTorch 엔진은 BF16 KV만 가능하므로, Ornith full-attn KV 2.34 GiB + state 0.24 GiB + weights 7.22 GiB(현실) + overhead 1.5 = 11.3 GiB로 계산상 들어간다. 그러나 **Ornith arch 미지원**이라 이 계산은 실제 경로가 없다.

## 5. 엔진별 fallback 경로

| 엔진 | 실패 지점 | fallback | 근거 |
|---|---|---|---|
| TensorRT-LLM | 모델 미지원 | `Adding a New Model`로 직접 구현, 또는 side branch/컨테이너 | 공식 문서 |
| TensorRT-LLM | sm_120 커널 없음 | PyTorch 백엔드 + NVFP4/FP8(매트릭스 Y) | quant matrix |
| TensorRT-LLM | Windows 불가 | WSL2 + NGC 컨테이너 | `B05-engines.md:88` |
| llama.cpp | VRAM 부족 | `--fit`(기본 on), `-ngl`, `-ctk/-ctv`, `--n-cpu-moe` | README |
| llama.cpp | tool template 미인식 | `--chat-template-file`, `--chat-template chatml`, generic handler | function-calling.md |
| llama.cpp | 컨텍스트 초과 | `--context-shift`, `-c` 축소 | README |
| LMDeploy | 모델 미지원 | `custom_module_map`으로 구현 등록 | pytorch_new_model.html |
| LMDeploy | KV quant 불가 | BF16 KV 유지, 동시성/컨텍스트 축소 | kv_quant.html |
| LMDeploy | tool parser 없음 | `qwen` parser 시도 또는 parser 추가 | api_server_tools.html |

## 6. 5×15K 통합 판정

| 모델 | TensorRT-LLM | llama.cpp | LMDeploy | SGLang(참고) |
|---|---|---|---|---|
| Ornith-9B | 불가(arch 없음) | **조건부 가능**(GGUF Q4 + hybrid KV 실측) | 불가(arch 없음) | **공식 레시피**, 4-bit 체크포인트 미확인 |
| IQuest-7B | 불가(arch 없음) | 미확인(GGUF 없음) | 불가(arch 없음) | Native=Y, 4-bit 경로 미확인 |
| IQuest-14B | 불가(arch 없음) | 불가(계산 초과) | 불가(arch 없음) | 계산상 경계 초과 |

- **결론**: 5×15K와 16GB를 동시에 만족하는 "즉시 실행" 후보는 **llama.cpp + Ornith GGUF Q4** 하나뿐이다. 다만 이 경로는 tool call 품질과 hybrid KV가 미검증이다.
- **IQuest-7B**는 SGLang이 arch를 지원하지만, 4-bit 체크포인트/양자화 경로가 확인되지 않아 "가능성" 단계다.
- **IQuest-14B**는 5×15K에서 어떤 엔진으로도 계산상 불성립에 가깝다. 3~4동시 또는 8K로 요구를 낮추는 결정이 먼저다.

## 7. 한계와 미확인

| 항목 | 상태 | 확인 방법 |
|---|---|---|
| TRT-LLM의 Ornith/IQuest arch 지원 | 없음(표 기준) | 최신 표 재확인, `adding-new-model` 비용 산정 |
| TRT-LLM sm_120 소비자 카드 실동작 | 미확인 | WSL2 + NGC 1.3.0/1.4.0rc에서 4B 모델 기동 |
| llama.cpp Ornith GGUF 실제 파일 크기 | 미확인 | `-hf` 다운로드 후 파일 크기, `llama-server` 로그 |
| llama.cpp Ornith tool call 파싱 | 미확인 | `/props`의 template 확인 + `tools` 실호출 |
| IQuest 공식 GGUF 유무 | 미확인 | HF 파일 목록/커뮤니티 GGUF 저장소 확인 |
| LMDeploy의 sm_120 KV quant | 없음(문서 기준) | 최신 문서 재확인, `quant_policy=8` 기동 로그 |
| LMDeploy Qwen3.5 TurboMind의 Ornith 호환 | 미확인 | `custom_module_map` 없이 기동 시도 |

## 8. 출처

| ID | 자료 | URL/경로 | 확인 |
|---|---|---|---|
| E1 | TRT-LLM 지원 모델 | https://nvidia.github.io/TensorRT-LLM/models/supported-models.html | 2026-12-04 fetch |
| E2 | TRT-LLM 양자화/하드웨어 매트릭스 | https://nvidia.github.io/TensorRT-LLM/features/quantization.html | 2026-12-04 fetch |
| E3 | TRT-LLM 지원 하드웨어 | https://nvidia.github.io/TensorRT-LLM/supported-hardware.html | 2026-12-04 fetch |
| E4 | TRT-LLM Qwen3.5 MoE 가이드 | https://nvidia.github.io/TensorRT-LLM/deployment-guide/deployment-guide-for-qwen3.8-qwen3.5-on-trtllm.html | 2026-12-04 fetch |
| E5 | llama.cpp server README | https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/server/README.md | 2026-12-04 fetch |
| E6 | llama.cpp function calling | https://raw.githubusercontent.com/ggml-org/llama.cpp/master/docs/function-calling.md | 2026-12-04 fetch |
| E7 | LMDeploy 지원 모델 | https://lmdeploy.readthedocs.io/en/latest/supported_models/supported_models.html | 2026-12-04 fetch |
| E8 | LMDeploy tools calling | https://lmdeploy.readthedocs.io/en/latest/llm/api_server_tools.html | 2026-12-04 fetch |
| E9 | LMDeploy KV quant | https://lmdeploy.readthedocs.io/en/latest/quantization/kv_quant.html | 2026-12-04 fetch |
| E10 | LMDeploy 새 모델 지원 | https://lmdeploy.readthedocs.io/en/latest/advance/pytorch_new_model.html | 2026-12-04 fetch |
| E11 | Ornith 모델카드(GGUF 경로) | https://huggingface.co/ornith-ai/Ornith-1.0-9B | 2026-12-04 fetch |
| E12 | IQuest-7B 모델카드 | https://huggingface.co/IQuestLab/IQuest-Coder-V1-7B-Instruct | 2026-12-04 fetch |
| E13 | GPU/플랫폼/버전 선행 조사 | `docs/research/16gb-agents/B05-engines.md:19-46,86-94,116-120` | 로컬(2차) |
| E14 | baseline KV 56 KiB | `docs/research/16gb-agents/B02-capacity.md:88` | 로컬 |
| E15 | IQuest 구조/KV | `docs/research/2026-12-ornith-iquest/models/iquest/native-iquest-arch.md:83-104` | 로컬(2차) |
| E16 | SGLang 분석(교차참조) | `docs/research/2026-12-ornith-iquest/engines/alternatives/native-sglang.md` | 로컬 |

## 9. 변경 이력

| 날짜 | 변경 | 근거 |
|---|---|---|
| 2026-12-04 | 최초 작성. TRT-LLM/llama.cpp/LMDeploy의 모델 지원·스케줄러·툴 파서·5×15K·sm_120·fallback 비교 | E1–E16 |
