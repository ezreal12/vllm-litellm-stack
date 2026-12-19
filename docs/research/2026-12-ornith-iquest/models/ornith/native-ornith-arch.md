# Ornith-1.0-9B 네이티브 아키텍처

- 작성일: 2026-12-04
- 상태: 공식 모델카드·`config.json`·vLLM/SGLang 소스 기준. **이 서버에서 실측하기 전** 문서다.
- 대상: `ornith-ai/Ornith-1.0-9B` — https://huggingface.co/ornith-ai/Ornith-1.0-9B
- 카드 레시피의 `deepreinforce-ai/Ornith-1.0-9B`는 같은 가중치를 가리키는 별칭으로 보이지만, 두 저장소가 바이트 단위로 같은지는 **미확인**이다.
- 라이선스: MIT (HF 태그 `license:mit`, 카드 본문 "MIT licensed").

## 0. 한눈 요약

| 항목 | 값 | 근거 |
|---|---|---|
| 베이스 | **Qwen3.5** (`Qwen3_5ForConditionalGeneration`, `model_type=qwen3_5`) | `config.json` (HF raw), HF 태그 `qwen3_5` |
| 파라미터 | **9,409,860,560** (9.41B) | safetensors 4샤드 합계 18,819,721,120 B ÷ 2 (bf16) |
| bf16 크기 | **18.82 GB = 17.53 GiB** (카드 표기 ≈19 GB) | 샤드 합계, 카드 "≈19 GB in bf16" |
| 레이어 | 32층 = full attention **8** + linear attention **24** (1:3) | `text_config.layer_types` |
| full attention | 16 Q / **4 KV** heads, head_dim **256**, GQA 4:1 | `num_attention_heads`, `num_key_value_heads`, `head_dim` |
| linear attention | Gated DeltaNet(GDN), k 16×128 / v 32×128, conv kernel 4, state fp32 | `linear_*`, `mamba_ssm_dtype` |
| 컨텍스트 | 262,144 | `max_position_embeddings`, 카드 `--max-model-len 262144` |
| vocab | 248,320 | `vocab_size`, tokenizer |
| 멀티모달 | vision encoder 포함(27층, hidden 1152) | `vision_config`, HF 태그 `image-text-to-text` |
| KV/token (full만) | **32,768 B = 32 KiB** | 계산: 2×8×4×256×2 |
| 5×15,360 KV+state | **2.5836 GiB** | 아래 §3 |
| 엔진 | vLLM **≥0.19.1**, SGLang **≥0.5.9**, Transformers **≥5.8.1** | 카드 "Serving … requires recent runtimes" |
| parser | vLLM `qwen3_xml` + `qwen3` / SGLang `qwen3_coder` + `qwen3` | 카드 레시피 |
| reasoning | `<`+`think`+`>` … `<`+`/`+`think`+`>` 블록 | `chat_template.jinja` raw 바이트 |
| 16GB 판정 | bf16 **불가**, 4-bit 1스트림 32k **조건부 가능** | §4, `native-ornith-runtime.md` |

---

## 1. 베이스와 정체성

### 1.1 패밀리 설명과 9B의 실제 베이스

카드는 Ornith-1.0 패밀리를 `9B-Dense`, `31B-Dense`, `35B-MoE`, `397B-MoE`로 소개하고, "post-trained on top of **Gemma 4 and Qwen 3.5**"라고 적는다.

그러나 9B 가중치의 `config.json`은 다음을 명시한다.

```json
"architectures": ["Qwen3_5ForConditionalGeneration"],
"model_type": "qwen3_5",
"text_config": {"model_type": "qwen3_5_text"},
"vision_config": {"model_type": "qwen3_5_vision"}
```

HF 모델 태그도 `qwen3_5`다. 따라서 **9B는 Qwen3.5 기반**이다. Gemma 4 기반은 31B 등 다른 크기로 추정되지만, 카드가 크기별 베이스를 1:1로 매핑하지 않으므로 **공식 매핑은 미확인**이다.

### 1.2 멀티모달 여부

`config.json`에 `vision_config`가 있고 HF 파이프라인 태그가 `image-text-to-text`다. 즉 9B는 텍스트 전용이 아니라 **vision encoder를 포함한 Qwen3.5 VL 계열**이다.

- vision: depth 27, hidden 1152, patch 16, spatial merge 2, out_hidden 4096.
- text-only로 서빙해도 엔진이 vision 가중치를 로드할 수 있다. vLLM/SGLang에서 vision tower를 실제로 내리는지는 **미확인**이며, `native-ornith-runtime.md`의 VRAM 계산은 vision 가중치를 포함한 9.41B 전체를 기준으로 보수적으로 잡았다.

### 1.3 공개일

카드 본문에 공개일이 없다. 로컬 shortlist(`docs/2026-12-coding-agent-llm-shortlist.md`)는 "2026-06 (HF 커밋 기준)"이라고 적지만 2차 자료이므로 **공식 확인 전까지 미확인**으로 둔다.

---

## 2. 파라미터와 레이어 패턴

### 2.1 파라미터 수

HF 파일 목록의 safetensors 4샤드 크기(명령 출력, 2026-12-04):

| 파일 | bytes |
|---|---:|
| `model-00001-of-00004.safetensors` | 4,942,706,120 |
| `model-00002-of-00004.safetensors` | 4,987,757,928 |
| `model-00003-of-00004.safetensors` | 4,954,810,240 |
| `model-00004-of-00004.safetensors` | 3,934,446,832 |
| **합계** | **18,819,721,120** |

bf16은 파라미터당 2 B이므로 `18,819,721,120 ÷ 2 = 9,409,860,560` 파라미터다. 카드의 "dense ~9B model (≈19 GB in bf16)"와 일치한다.

> HF 모델 페이지 상단의 "Safetensors Model size 1.47M params" 표기는 샤드 합계와 모순된다. 이 문서는 **샤드 합계를 정본**으로 쓴다.

### 2.2 레이어 패턴

`text_config`:

- `num_hidden_layers: 32`
- `full_attention_interval: 4`
- `layer_types`: `linear_attention` 3개 + `full_attention` 1개가 8번 반복

즉 **full attention 8층(25%) : linear attention 24층(75%) = 1:3**이다.

### 2.3 full attention층

- `num_attention_heads: 16`
- `num_key_value_heads: 4` → GQA 4:1
- `head_dim: 256`
- `partial_rotary_factor: 0.25`
- `attn_output_gate: true`, `attention_bias: false`

head_dim이 256이라 같은 층수·KV head 수의 일반 128-dim 모델보다 KV/token이 2배다. 이 값이 §3의 32 KiB/token을 만든다.

### 2.4 linear attention층 (Gated DeltaNet)

`text_config`의 linear 필드:

- `linear_num_key_heads: 16`, `linear_key_head_dim: 128`
- `linear_num_value_heads: 32`, `linear_value_head_dim: 128`
- `linear_conv_kernel_dim: 4`
- `mamba_ssm_dtype: "float32"`

vLLM은 이 아키텍처를 `GatedDeltaNetAttention`으로 구현하고 mamba state로 관리한다(`vllm/model_executor/models/qwen3_5.py` at tag `v0.19.1`, line 43 import, line 719 `get_mamba_state_shape_from_config`).

> 용어 주의: 이 층은 Mamba SSM이 아니라 **linear attention(GDN)**이다. 다만 config와 vLLM 코드가 `mamba_ssm_dtype`, `mamba state`라는 이름을 쓰므로, 서빙 계산에서는 mamba state 풀로 취급된다.

### 2.5 MTP

`mtp_num_hidden_layers: 1`, `mtp_use_dedicated_embeddings: false`. speculative decoding용 MTP head가 1층 있다. 기본 서빙에서는 쓰지 않는다.

---

## 3. KV/state 공식과 5×15,360 계산

### 3.1 full attention KV

full attention층만 KV cache를 갖는다. bf16 KV 기준:

```text
KV bytes/token = 2(K,V) × n_full_layers × n_kv_heads × head_dim × 2 bytes
               = 2 × 8 × 4 × 256 × 2
               = 32,768 B = 32 KiB/token
```

### 3.2 linear attention state

vLLM `MambaStateShapeCalculator.gated_delta_net_state_shape`(`vllm/model_executor/layers/mamba/mamba_utils.py` at `v0.19.1`, lines 177-200)의 식:

```text
conv_dim = head_k_dim × num_k_heads × 2 + head_v_dim × num_v_heads
         = 128×16×2 + 128×32
         = 8,192

conv_state_shape     = (conv_kernel_size - 1, conv_dim) = (3, 8,192)
temporal_state_shape = (num_v_heads, head_v_dim, head_k_dim) = (32, 128, 128)
```

state는 토큰 수와 무관하게 **시퀀스당 고정**이다. dtype은 conv가 model dtype(bf16, 2 B), temporal이 `mamba_ssm_dtype=float32`(4 B)라고 보수적으로 계산하면:

```text
per linear layer = 3×8,192×2 + 32×128×128×4
                  = 49,152 + 2,097,152
                  = 2,146,304 B = 2.047 MiB
per sequence      = 24 × 2,146,304 = 51,511,296 B = 49.125 MiB
```

> dtype 근거: `gated_delta_net_state_dtype`는 `_mamba_state_dtype(model_dtype, mamba_cache_dtype, mamba_ssm_cache_dtype)`를 호출한다(`mamba_utils.py` lines 79-87). config의 `mamba_ssm_dtype: float32`와 vLLM 기본 `mamba_ssm_cache_dtype=auto`가 실제로 어떻게 매핑되는지는 기동 로그로 확인해야 한다. temporal이 bf16으로 떨어지면 state는 절반이 된다.

### 3.3 5×15,360 표

`5 × 15,360 = 76,800 tokens`.

| 조건 | full KV | linear state | 합계 |
|---|---:|---:|---:|
| 1 seq × 15,360 | 0.4688 GiB | 0.0480 GiB | **0.5167 GiB** |
| **5 seq × 15,360** | **2.3438 GiB** | **0.2399 GiB** | **2.5836 GiB** |
| 1 seq × 32,768 | 1.0000 GiB | 0.0480 GiB | 1.0480 GiB |
| 5 seq × 32,768 | 5.0000 GiB | 0.2399 GiB | 5.2399 GiB |
| 1 seq × 131,072 | 4.0000 GiB | 0.0480 GiB | 4.0480 GiB |
| 1 seq × 262,144 | 8.0000 GiB | 0.0480 GiB | 8.0480 GiB |

계산:

- `76,800 × 32,768 B = 2,516,582,400 B = 2.34375 GiB`
- `5 × 51,511,296 B = 257,556,480 B = 245.625 MiB = 0.23987 GiB`
- 합계 `2.58362 GiB`

이 값은 **이론치**다. 실제 vLLM은 full attention KV pool과 mamba state pool을 따로 잡고, 블록 정렬·CUDA graph·activation이 더해진다. 기동 로그의 `GPU KV cache size`와 mamba pool 크기로 확인해야 한다.

---

## 4. bf16 19GB와 4-bit weights 근거

### 4.1 bf16

- 카드: "dense ~9B model (≈19 GB in bf16)".
- 실측 파일 합계: 18,819,721,120 B = **18.82 GB = 17.53 GiB**.
- 16GB GPU(로컬 기준 16,311 MiB)에는 **가중치만으로 이미 초과**한다. KV를 0으로 둬도 bf16 서빙은 불가하다.

### 4.2 4-bit 추정

임베딩과 LM head를 bf16으로 유지하는 일반적인 weight-only 4-bit 체크포인트를 가정하면:

```text
embed + lm_head params = 2 × 248,320 × 4,096 = 2,034,237,440
non-embedding params   = 9,409,860,560 - 2,034,237,440 = 7,375,623,120

embed+lm_head bf16 = 2,034,237,440 × 2 = 4,068,474,880 B = 3.789 GiB
나머지 4-bit       = 7,375,623,120 × 0.5 = 3,687,811,560 B = 3.434 GiB
합계               = 7.223 GiB (7.756 GB)
```

- 모든 파라미터를 4-bit로 보면 `9,409,860,560 × 0.5 = 4.382 GiB`까지 내려간다.
- 현실 범위는 **4.38–7.22 GiB**이고, quant scale/zero, vision tower를 bf16으로 두는 스킴, lm_head 미양자화 여부에 따라 **최대 ~8 GiB**까지 올라갈 수 있다.
- 정확한 값은 선택한 체크포인트의 `quantization_config`와 실제 로드 후 `nvidia-smi`로 확인해야 한다.

### 4.3 vLLM의 Qwen3.5 양자화 지원

- vLLM v0.19.0 릴리스 노트에 "Qwen3.5 GDN quantized models (#37448)" 수정이 있다(v0.19.0, 2026-04-03).
- 2026-12-04 기준 열린 PR `#62636`은 "Pass quant config to Qwen3.5 embeddings"다. 임베딩 양자화 경로는 아직 변동 중일 수 있다.
- 따라서 4-bit 체크포인트는 **vLLM 0.19.1+에서 실제 로드·생성까지 확인**해야 한다.

---

## 5. 토크나이저·chat template·tool call·reasoning

### 5.1 토크나이저

`tokenizer_config.json`:

- `tokenizer_class: "Qwen2Tokenizer"`, `processor_class: "Qwen3VLProcessor"`
- `model_max_length: 262144`
- `eos_token: "<|im_end|>"` (id 248046), `pad_token: "<|endoftext|>"` (id 248044)
- special: `<|vision_start|>`, `<|image_pad|>`, `<|video_pad|>`, `<|audio_start|>` 등
- `vocab_size 248320`

### 5.2 chat template

`chat_template.jinja` (7,594 B)는 Qwen 계열 `<|im_start|>`/`<|im_end|>` 형식이다.

- system: `<|im_start|>system\n...<|im_end|>\n`
- user/assistant: `<|im_start|>{role}\n...<|im_end|>\n`
- tool 정의가 있으면 system 앞에 `# Tools`와 `<tools>...</tools>` JSON을 넣고, 함수 호출 형식을 지시한다.
- tool 응답은 user 턴 안의 `<tool_response>...</tool_response>`로 감싼다.

### 5.3 tool call 형식

템플릿이 지시하는 형식은 XML이다.

```text
<tool_call>
<function=example_function_name>
<parameter=example_parameter_1>
value_1
</parameter>
<parameter=example_parameter_2>
value_2
</parameter>
</function>
</tool_call>
```

- `<parameter=...>` 값은 여러 줄이 가능하다.
- assistant가 tool call을 내면 content 뒤에 위 블록이 붙는다.
- 서버는 이 XML을 OpenAI `message.tool_calls`로 파싱한다.

### 5.4 reasoning tag

assistant 턴은 reasoning 블록으로 시작한다. 구분자는 **`<` + `think` + `>` 여는 토큰**과 **`<` + `/` + `think` + `>` 닫는 토큰**이다.

- raw template 바이트에서 닫는 토큰 직전 바이트열이 `3c 2f 74 68 69 6e 6b 3e`임을 확인했다(2026-12-04).
- `enable_thinking=false`면 빈 블록을 넣는다.
- 카드: "by default the assistant turn opens with a … block before the final answer", "parse on the … marker".
- vLLM/SGLang은 reasoning parser `qwen3`로 이 블록을 `reasoning_content`로 분리한다.

> 카드의 벤치마크 각주는 Terminal-Bench harness에서 `parser=json`을 썼다고 적는다. 이는 **벤치마크 harness 설정**이고, OpenAI 서버 레시피의 tool parser(`qwen3_xml`/`qwen3_coder`)와는 별개다.

---

## 6. vLLM/SGLang 지원 경로

### 6.1 vLLM

| 항목 | 값 | 근거 |
|---|---|---|
| 최초 지원 PR | **#34110** "[MODEL] Adding Support for Qwen3.5 Models" | GitHub PR API |
| 최초 커밋 | **9562912cead1** (2026-02-09) | `commits?path=vllm/model_executor/models/qwen3_5.py` |
| 후속 수정 | #34198 `ChunkGatedDeltaRule`, #34200 mamba cache dtype, #34313 weight naming | commits API |
| 요구 버전 | **≥0.19.1** | 모델카드 |
| v0.19.1 릴리스 | 2026-04-18 (v0.19.0 2026-04-03의 patch) | GitHub release API |
| 모델 파일 | tag `v0.19.1`에 `vllm/model_executor/models/qwen3_5.py` 존재 (HTTP 200) | raw.githubusercontent |
| 현재 프로덕션 | tag `v0.11.0`에는 같은 파일 없음 (HTTP 404) | raw.githubusercontent |

- vLLM 0.19.1 릴리스 노트는 "patch release … Transformers v5.5.3 upgrade and bug fixes for Gemma4"라고 적는다. 카드의 Transformers ≥5.8.1은 **HF Transformers 경로** 요구이고, vLLM 경로는 자체 구현을 쓰므로 같은 요구가 그대로 적용되는지는 **미확인**이다.
- vLLM 레시피(카드):

```bash
vllm serve deepreinforce-ai/Ornith-1.0-9B \
  --served-model-name Ornith-1.0-9B \
  --max-model-len 262144 \
  --gpu-memory-utilization 0.90 \
  --enable-prefix-caching \
  --enable-auto-tool-choice --tool-call-parser qwen3_xml \
  --reasoning-parser qwen3 \
  --trust-remote-code
```

### 6.2 SGLang

| 항목 | 값 | 근거 |
|---|---|---|
| 지원 PR | **#18489** "[MODEL] Adding Support for Qwen3.5 Models" | PR API |
| merge commit | **27c447653d9c** (merged 2026-02-09) | PR API |
| 포함 릴리스 | **v0.5.9** (2026-02-24) | release API body |
| 모델 파일 | tag `v0.5.9`에 `python/sglang/srt/models/qwen3_5.py` 존재 (HTTP 200) | raw.githubusercontent |
| 이전 버전 | tag `v0.5.8`에는 없음 (HTTP 404) | raw.githubusercontent |
| 관련 PR | #18926 block-wise FP8, #18937 NVFP4 | v0.5.9 release body |

- SGLang 레시피(카드):

```bash
python -m sglang.launch_server \
  --model-path deepreinforce-ai/Ornith-1.0-9B \
  --served-model-name Ornith-1.0-9B \
  --context-length 262144 \
  --mem-fraction-static 0.85 \
  --tool-call-parser qwen3_coder \
  --reasoning-parser qwen3
```

### 6.3 parser 이름 차이

- vLLM: tool `qwen3_xml`, reasoning `qwen3`.
- SGLang: tool `qwen3_coder`, reasoning `qwen3`.

둘 다 카드가 공식으로 제시한 값이지만 이름이 다르다. 실제 `tool_calls`/`finish_reason:"tool_calls"` 동작은 엔진별로 확인해야 한다.

---

## 7. 16GB 적재 판정 (요약)

상세 계산과 레시피는 `native-ornith-runtime.md`에 있다.

| 조건 | 판정 | 이유 |
|---|---|---|
| bf16, 1스트림 | **불가** | 가중치 18.82 GB > GPU 총량 16,311 MiB |
| 4-bit, 1스트림 32k | **조건부 가능** | 가중치 ~7.2 GiB + KV 1.0 GiB + state 0.05 GiB + overhead |
| 4-bit, 1스트림 128k | **경계** | KV 4.0 GiB 추가 |
| 4-bit, 1스트림 262k | **불가** | KV 8.0 GiB 추가 |
| 4-bit, 5×15,360 | **산술상 가능** | KV+state 2.58 GiB + 가중치 ~7.2 GiB + overhead ≈ 11 GiB |

---

## 8. 미확인 목록과 확인 방법

| 미확인 | 확인 방법 |
|---|---|
| 9B가 정확히 어느 Qwen3.5 체크포인트에서 post-train됐는지 | 카드/기술 보고서 원문, HF commit history |
| Gemma 4 기반 멤버가 어느 크기인지 | 패밀리 카드의 크기별 base 표 |
| 공개일 | HF repo commit history |
| vision tower를 텍스트 서빙에서 내릴 수 있는지 | vLLM/SGLang `--help`, 모델 로더 소스 |
| temporal state 실제 dtype(bf16 vs fp32) | vLLM 기동 로그의 mamba pool 크기 |
| 4-bit 체크포인트별 정확한 VRAM | 해당 체크포인트 `config.json`의 `quantization_config`, 로드 후 `nvidia-smi` |
| vLLM 0.19.1 + Transformers 5.8.1 조합 | 실제 기동 로그, `pip show transformers` |
| `deepreinforce-ai`와 `ornith-ai` 저장소 동일성 | 양쪽 `config.json`/샤드 해시 비교 |

---

## 9. 출처

공식:
- 모델카드: https://huggingface.co/ornith-ai/Ornith-1.0-9B
- config: https://huggingface.co/ornith-ai/Ornith-1.0-9B/raw/main/config.json
- tokenizer: https://huggingface.co/ornith-ai/Ornith-1.0-9B/raw/main/tokenizer_config.json
- chat template: https://huggingface.co/ornith-ai/Ornith-1.0-9B/raw/main/chat_template.jinja
- 파일 목록/크기: https://huggingface.co/api/models/ornith-ai/Ornith-1.0-9B?blobs=true
- vLLM PR #34110: https://github.com/vllm-project/vllm/pull/34110
- vLLM v0.19.1: https://github.com/vllm-project/vllm/releases/tag/v0.19.1
- vLLM 모델 코드: https://github.com/vllm-project/vllm/blob/v0.19.1/vllm/model_executor/models/qwen3_5.py
- vLLM mamba state: https://github.com/vllm-project/vllm/blob/v0.19.1/vllm/model_executor/layers/mamba/mamba_utils.py
- SGLang PR #18489: https://github.com/sgl-project/sglang/pull/18489
- SGLang v0.5.9: https://github.com/sgl-project/sglang/releases/tag/v0.5.9

로컬:
- `docs/2026-12-coding-agent-llm-shortlist.md` (2차 shortlist)
- `infra/docker-compose.yml` (현재 vLLM v0.11.0, 모델 `Qwen/Qwen2.5-Coder-7B-Instruct-AWQ`)
- `infra/README.md` (16GB 단일 GPU, 16,311 MiB 급)
