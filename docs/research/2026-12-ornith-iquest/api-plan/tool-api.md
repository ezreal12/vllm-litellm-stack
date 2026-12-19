# Tool/API 계약 — OpenAI 호환 tool_calls·streaming·finish_reason과 3모델 parser matrix

- 작성: 2026-12-04 (task w5, wave 1, profile write)
- 범위: OpenAI Chat Completions 표면, vLLM v0.11.0의 delta, baseline/Ornith/IQuest의 tool parser 차이, chat template 불일치 실패 모드, opencode/Claude Code 스타일 요청.
- 실행 금지: 이 문서는 **계약·계획 문서**다. GPU 실험·모델 로드·서버 기동을 새로 하지 않았다. 아래 `[CMD]`는 이 턴에 실행한 읽기 전용 확인 명령의 출력이다.
- 표기: `[URL]`=이 턴에 fetch한 1차 문서, `[파일:줄]`=저장소 문서, `[CMD]`=이 턴의 명령 출력, `계산`=산술, `미확인`=근거 없음.

## 0. 결론 요약

1. **parser 이름과 모델 아키텍처 지원은 별개다.** vLLM 0.11.0 이미지에는 `qwen3_coder`와 `qwen3_xml` parser가 모두 등록되어 있다 `[CMD]`. 그러나 모델 디렉토리에 `qwen3_5`(Ornith)와 `iquestcoder`(IQuest) 아키텍처가 없어, 두 모델은 **현 엔진에서 로드 단계에서 막힌다** `[CMD]`.
2. **Ornith의 vLLM recipe는 `qwen3_xml` + `qwen3` reasoning parser**다 `[URL Ornith]`. IQuest Instruct의 recipe는 `qwen3_coder`이며 **Instruct에 reasoning parser를 붙이지 말라고 경고**한다 `[URL IQuest]`.
3. **두 parser는 같은 XML 봉투(`<tool_call>`, `<function=`, `<parameter=`)를 읽는다** `[CMD parser source]`. 차이는 태그가 아니라 구현이다. `qwen3_coder`는 정규식+`json.loads` 기반이고, `qwen3_xml`은 증분 XML 파서 기반이다.
4. **가장 흔한 실패는 모델 품질이 아니라 설정이다**: `tool_choice` 누락(vLLM 기본 `none`), parser 미설정, chat template이 `tool` 역할을 못 그림, opencode 자동 발견이 tools를 끔, stream에 `finish_reason`이 없음. 아래 §5에 탐지법을 붙였다.
5. **Claude Code는 Anthropic Messages 형식**을 쓴다 `[URL Anthropic]`. vLLM은 OpenAI Chat/Completions만 제공하므로 `[URL vLLM server]`, 로컬 Claude Code 연결에는 변환 프록시가 필요하다. 이 경로의 실제 동작은 **미확인**이다.

---

## 1. OpenAI Chat Completions 요청 계약

| 필드 | 형식 | 의미 | 근거 |
|---|---|---|---|
| `messages[]` | `{role, content}` | `system`/`user`/`assistant`/`tool` 역할. `tool` 메시지는 `tool_call_id`가 필요하다. | `[URL OpenAI chat]`, `[파일 docs/research/2026-12-bottleneck/C-compat.md:23-29]` |
| `tools[]` | `{type:"function", function:{name, description, parameters, strict?}}` | 호출 가능한 함수 목록. `parameters`는 JSON Schema다. | `[URL OpenAI function-calling]` |
| `tool_choice` | `"none"` / `"auto"` / `"required"` / `{type:"function", function:{name}}` | 모델이 도구를 고르는 방식. named/required는 structured outputs 경로를 쓴다. | `[URL vLLM tool-calling]`, `[URL OpenAI chat]` |
| `parallel_tool_calls` | boolean, OpenAI 기본 `true` | 한 번에 여러 도구 호출을 허용할지. | `[URL OpenAI chat]` |
| `stream` | boolean | SSE로 `chat.completion.chunk`를 받는다. | `[URL OpenAI chat]` |
| `stream_options.include_usage` | boolean | 마지막 chunk에 usage를 포함한다. | `[파일 C-compat.md:55]` |
| `max_tokens` / `max_completion_tokens` | integer | 출력 상한. vLLM은 둘 다 수용한다. | `[파일 C-compat.md:85]` |
| `temperature`, `top_p`, `seed`, `stop` | sampling | 재현성·비교 조건 고정에 쓴다. | `[URL OpenAI chat]` |

**OpenAI와 vLLM의 기본값 차이(중요)**

- OpenAI API reference는 `parallel_tool_calls`의 기본값을 `true`로 적는다 `[URL OpenAI chat]`.
- vLLM 0.11.0 문서는 **`parallel_tool_calls`와 `user`를 무시한다**고 명시한다 `[URL vLLM server]`. 따라서 `parallel_tool_calls:true`를 보내도 병렬 호출이 보장되지 않는다.
- vLLM의 `ChatCompletionRequest.tool_choice` 기본값은 `"none"`이다 `[파일 C-compat.md:39]`. 클라이언트가 `auto`를 명시하지 않으면 tool call이 나오지 않을 수 있다.
- OpenAI `tool_choice` 기본값을 이 문서에서 단정하지 않는다. 클라이언트/모델별로 다를 수 있으므로 **항상 명시**한다.

---

## 2. 응답 계약 — 비스트리밍과 스트리밍

### 2.1 비스트리밍

```json
{
  "id": "chatcmpl-...",
  "object": "chat.completion",
  "choices": [{
    "index": 0,
    "message": {
      "role": "assistant",
      "content": null,
      "tool_calls": [{
        "id": "call_...",
        "type": "function",
        "function": {"name": "get_weather", "arguments": "{\"city\":\"Paris\"}"}
      }]
    },
    "finish_reason": "tool_calls"
  }],
  "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
}
```

- `message.tool_calls[]`는 `id`, `type:"function"`, `function.name`, `function.arguments`(JSON 문자열)로 구성된다 `[파일 C-compat.md:23-29]`.
- `finish_reason`은 `stop`/`length`/`tool_calls`가 기본이다 `[파일 C-compat.md:54]`.
- `arguments`는 **문자열**이며, 모델이 항상 유효한 JSON을 내지는 않는다 `[URL OpenAI chat]`. 클라이언트가 `json.loads` 후 스키마 검증을 해야 한다.

### 2.2 스트리밍

```text
data: {"object":"chat.completion.chunk","choices":[{"index":0,"delta":{"role":"assistant","content":""},"finish_reason":null}]}

data: {"object":"chat.completion.chunk","choices":[{"index":0,"delta":{"tool_calls":[{"index":0,"id":"call_...","type":"function","function":{"name":"get_weather","arguments":""}}]},"finish_reason":null}]}

data: {"object":"chat.completion.chunk","choices":[{"index":0,"delta":{"tool_calls":[{"index":0,"function":{"arguments":"{\"city\":"}}]},"finish_reason":null}]}

data: {"object":"chat.completion.chunk","choices":[{"index":0,"delta":{"tool_calls":[{"index":0,"function":{"arguments":"\"Paris\"}"}}]},"finish_reason":null}]}

data: {"object":"chat.completion.chunk","choices":[{"index":0,"delta":{},"finish_reason":"tool_calls"}]}

data: {"object":"chat.completion.chunk","choices":[],"usage":{"prompt_tokens":0,"completion_tokens":0,"total_tokens":0}}

data: [DONE]
```

- 스트리밍은 SSE이며 `delta.content`와 `delta.tool_calls`를 쓴다 `[파일 C-compat.md:50-55]`.
- `delta.tool_calls[]`는 `index`로 조각을 묶고, `id`/`name`은 첫 조각에, `arguments`는 여러 조각에 나뉘어 온다 `[파일 C-compat.md:27]`.
- `finish_reason`은 마지막 choice chunk에 온다. opencode는 기본적으로 `finish_reason` 없는 스트림을 미완료 오류로 본다(`requireFinishReason` 기본 true) `[파일 C-compat.md:58]`.
- `usage`는 `stream_options.include_usage:true`일 때 마지막 chunk에 온다 `[파일 C-compat.md:55]`.
- **클라이언트 구현 규칙**: `index`별로 `arguments`를 누적하고, `finish_reason`을 받은 뒤에만 JSON 파싱한다. 조각마다 파싱하면 실패한다.

### 2.3 에러 객체

OpenAI 에러 본문은 `{"error":{"message","type","param","code"}}` 형태다 `[파일 C-compat.md:63]`.
vLLM도 같은 외곽 구조를 쓰지만 **`code`가 `int`**다. OpenAI 예시는 문자열 코드를 쓴다 `[파일 C-compat.md:69-75]`.
이 차이가 opencode의 에러 분류를 깨는지는 **미확인**이다 `[파일 C-compat.md:75]`.

---

## 3. Parser matrix — baseline / Ornith / IQuest

### 3.1 모델·엔진·parser

| 모델 | 아키텍처 | vLLM 0.11.0 로드 | tool parser | reasoning parser | chat template | 판정 |
|---|---|---|---|---|---|---|
| **baseline** `Qwen/Qwen2.5-Coder-7B-Instruct-AWQ` | Qwen2.5 | 가능(현 프로덕션) | `hermes` | 없음 | tokenizer 내장 Hermes-style | **오늘 실행 가능** |
| **M1** `ornith-ai/Ornith-1.0-9B` | `qwen3_5` | **불가**: 모델 디렉토리에 `qwen3_5` 없음 `[CMD]` | `qwen3_xml` (vLLM recipe) `[URL Ornith]` | `qwen3` `[URL Ornith]` | 카드 벤치마크는 Qwen template을 수정해 사용 `[URL Ornith]` | vLLM **≥0.19.1** 필요 `[URL Ornith]` |
| **M2** `IQuestLab/IQuest-Coder-V1-7B-Instruct` | `iquestcoder` custom | **불가**: `iquestcoder` 심볼 없음 `[CMD]` | `qwen3_coder` `[URL IQuest]` | **Instruct에는 붙이지 말 것** `[URL IQuest]` | custom modeling code / `trust_remote_code` `[URL IQuest]` | vLLM PR 31575 또는 custom code 필요 `[URL IQuest]` |

- baseline의 실제 기동 플래그는 `--enable-auto-tool-choice --tool-call-parser hermes`다 `[파일 infra/docker-compose.yml:45-47]`.
- vLLM 0.11.0 공식 tool calling 문서는 Qwen2.5에 `hermes`, Qwen3-Coder에 `qwen3_xml`을 권장한다 `[URL vLLM tool-calling]`.
- **parser는 존재하지만 모델은 없다.** 0.11.0 이미지의 `vllm/entrypoints/openai/tool_parsers/`에는 `qwen3coder_tool_parser.py`와 `qwen3xml_tool_parser.py`가 있고, 각각 `qwen3_coder`/`qwen3_xml`로 등록된다 `[CMD]`. 반면 `vllm/model_executor/models/`에는 `qwen3.py`, `qwen3_moe.py`, `qwen3_next.py`, `qwen3_vl.py` 등만 있고 `qwen3_5`/`iquestcoder`는 없다 `[CMD]`.
- 따라서 "parser 이름이 맞다"는 이유로 두 모델이 0.11.0에서 뜬다고 쓰면 안 된다. **모델 아키텍처 게이트가 먼저**다.

### 3.2 `qwen3_xml` vs `qwen3_coder` — 실제 차이

| 항목 | `qwen3_xml` | `qwen3_coder` |
|---|---|---|
| 시작/끝 태그 | `<tool_call>`, `</tool_call>` `[CMD:37-38]` | `<tool_call>`, `</tool_call>` `[CMD:38-39]` |
| 함수 태그 | `<function=`, `</function>` `[CMD:39-40]` | `<function=`, `</function>` `[CMD:40-41]` |
| 파라미터 태그 | `<parameter=` `[CMD:41]` | `<parameter=` `[CMD:42]` |
| 구현 | 증분 XML 파서(요소 시작/끝 이벤트) `[CMD:102-134, 221-256]` | 정규식 추출 + `json.loads` 값 강제 `[CMD:51-58, 184-189]` |
| 태그 없는 출력 | XML 요소가 없으면 tool call로 보지 않음 | 태그가 없으면 **전체 출력을 tool call로 back-off** `[CMD:239-241]` |
| 스트리밍 | 요소 단위 delta 처리, 다중 tool_call 처리 `[CMD:155-166, 221-256]` | delta 누적 후 regex로 추출, `prev_tool_call_arr`로 finish_reason 설정 `[CMD:276-278]` |
| 위험 | 모델이 XML을 깨면 tool call을 놓칠 수 있다 | 태그 없는 일반 텍스트를 tool call로 오인할 수 있다 |

**실무 판정:**

- 같은 모델 출력이라도 parser에 따라 `tool_calls` 개수·인자 JSON·스트리밍 조각 경계가 달라질 수 있다. **모델별 권장 parser를 바꾸지 않는다.**
- Ornith는 vLLM recipe의 `qwen3_xml`, IQuest는 카드의 `qwen3_coder`를 쓴다. 둘을 맞바꾸는 실험은 별도 셀로 두고, 기본 matrix에서는 금지한다.
- IQuest 카드의 플래그 표기는 `--tool-parser`다 `[URL IQuest]`. vLLM 공식 문서의 긴 플래그는 `--tool-call-parser`다 `[URL vLLM tool-calling]`. 실제 기동 전 `vllm serve --help`로 이름을 확인한다. **카드 표기를 그대로 복사하지 않는다.**

---

## 4. Chat template 불일치 실패 모드

| 증상 | 유력 원인 | 탐지 | 대응 |
|---|---|---|---|
| `message.tool_calls`가 없고 `content`에 `<tool_call>` 원문이 보임 | parser 미설정/이름 불일치, 또는 모델이 native 형식을 안 냄 | 비스트리밍 1회, `content`와 `tool_calls`를 함께 기록 | `--enable-auto-tool-choice --tool-call-parser <name>` 확인. 모델별 권장 parser 사용 |
| `tool` 역할 메시지에서 400/500 | chat template이 `tool` 역할/tool 결과를 처리하지 못함 | 첫 tool 결과 전송 turn에서 재현 | 모델 카드의 tool template 또는 `--chat-template` 지정 |
| 모델이 도구 정의를 전혀 모르는 듯한 답 | template이 tools를 프롬프트에 주입하지 않음 | 요청 payload와 렌더링된 prompt를 대조 | `--chat-template` 또는 tokenizer template 확인 |
| `reasoning_content`가 비고 `content`에 `<think>`가 섞임 | reasoning parser 미설정 | 응답 JSON 키 확인 | Ornith는 `--reasoning-parser qwen3` `[URL Ornith]` |
| IQuest Instruct에서 500/이상 동작 | **Instruct에 reasoning parser를 붙임** | 기동 로그·요청 로그 | IQuest Instruct는 reasoning parser를 붙이지 않는다 `[URL IQuest]` |
| `parallel_tool_calls:true`인데 호출이 1개 | vLLM이 필드를 무시, 또는 모델이 병렬 호출을 안 냄 | `tool_calls` 길이 기록 | 병렬을 요구사항으로 두지 않는다. 필요하면 모델·parser별 별도 검증 |
| 스트림이 `finish_reason` 없이 끝남 | parser/서빙 레이어가 마지막 chunk를 못 만듦, 프록시가 chunk를 누락 | 마지막 3개 chunk 저장 | `requireFinishReason`을 끄지 말고 원인을 고친다. LiteLLM 경유 여부를 분리 측정 |
| `arguments`가 잘린 JSON | 스트림 조각을 조각마다 파싱, 또는 `max_tokens` 절단 | `finish_reason:"length"` 확인 | `index`별 누적 후 파싱, `max_tokens` 상향 |
| `tool_call_id` 불일치 | template이 ID를 변형/절단 | 요청 `tool_call_id`와 응답 ID 대조 | template의 ID 처리 확인. Mistral 계열은 9자리 제한 이슈가 있다 `[URL vLLM tool-calling]` |

**opencode 특유의 함정 두 개**

1. opencode가 vLLM을 자동 발견하면 **tools가 꺼진 상태로 시작**한다. custom provider에 `capabilities.tools:true`를 줘야 한다 `[파일 C-compat.md:44]`.
2. opencode는 기본적으로 `stream_options.include_usage`를 요청하고, `finish_reason` 없는 스트림을 오류로 본다 `[파일 C-compat.md:57-58]`.

---

## 5. 요청 스타일 — opencode와 Claude Code

### 5.1 opencode (OpenAI-compatible custom provider)

opencode는 OpenAI-compatible chat을 기본으로 쓴다. 아래는 **탐침용 최소 형태**이며, opencode가 실제로 이 필드를 모두 보내는지는 **미확인**이다 `[파일 C-compat.md:100]`.

```json
{
  "model": "local-7b",
  "messages": [
    {"role": "system", "content": "You are a coding agent. Use tools when needed."},
    {"role": "user", "content": "Read package.json and report the version."}
  ],
  "tools": [{
    "type": "function",
    "function": {
      "name": "read_file",
      "description": "Read a UTF-8 text file.",
      "parameters": {
        "type": "object",
        "properties": {"path": {"type": "string"}},
        "required": ["path"]
      }
    }
  }],
  "tool_choice": "auto",
  "parallel_tool_calls": false,
  "stream": true,
  "stream_options": {"include_usage": true},
  "max_tokens": 1024,
  "temperature": 0
}
```

체크: `tools` 존재, `tool_choice:"auto"` 명시, `stream:true`, `include_usage:true`, `finish_reason` 존재, `capabilities.tools:true`.

### 5.2 Claude Code (Anthropic Messages)

Claude Code는 Anthropic Messages API 형식을 쓴다 `[URL Anthropic]`. 핵심 차이:

| 개념 | OpenAI Chat | Anthropic Messages |
|---|---|---|
| 시스템 지시 | `messages[{role:"system"}]` | top-level `system` |
| 도구 정의 | `tools[].function.parameters` | `tools[].input_schema` |
| 도구 호출 | `message.tool_calls[]` | `content[].type:"tool_use"` (`id`, `name`, `input`) |
| 도구 결과 | `role:"tool"`, `tool_call_id` | `content[].type:"tool_result"`, `tool_use_id` |
| 스트리밍 | `chat.completion.chunk` | Anthropic SSE 이벤트 |

vLLM 0.11.0은 Completions/Chat/Embeddings 등을 제공하지만 Anthropic Messages API는 지원 목록에 없다 `[URL vLLM server]`. 따라서 로컬 Claude Code를 붙이려면 Anthropic↔OpenAI 변환 프록시가 필요하다. **이 프록시의 실제 동작·지연·tool_use 매핑은 이 턴에서 검증하지 않았다(미확인).**

Claude Code 스타일 탐침은 다음을 확인한다:

- `tool_use.id`가 OpenAI `tool_call.id`로 보존되는가.
- `tool_result.tool_use_id`가 `role:"tool".tool_call_id`로 보존되는가.
- `input_schema`가 `parameters`로 손실 없이 변환되는가.
- 스트리밍 이벤트가 OpenAI chunk로 변환될 때 `finish_reason`이 합성되는가.

---

## 6. 기동 recipe (모델별)

### 6.1 baseline (현 프로덕션, 변경 금지)

```text
--model Qwen/Qwen2.5-Coder-7B-Instruct-AWQ
--served-model-name local-7b
--max-model-len 32768
--max-num-seqs 5
--gpu-memory-utilization 0.90
--enable-auto-tool-choice
--tool-call-parser hermes
```

근거: `infra/docker-compose.yml:14-47`. 이 파일은 **수정하지 않는다**.

### 6.2 Ornith-1.0-9B (vLLM ≥0.19.1)

```bash
vllm serve ornith-ai/Ornith-1.0-9B \
  --served-model-name Ornith-1.0-9B \
  --max-model-len 32768 \
  --gpu-memory-utilization 0.90 \
  --enable-prefix-caching \
  --enable-auto-tool-choice --tool-call-parser qwen3_xml \
  --reasoning-parser qwen3 \
  --trust-remote-code
```

근거: Ornith 카드의 vLLM recipe `[URL Ornith]`. 카드는 `--max-model-len 262144`를 쓰지만, 16GB/5동시 실험에서는 32768로 낮춘다. 카드는 bf16 약 19GB라고 적는다 `[URL Ornith]` → 16GB에서는 4-bit 양자화 없이는 로드 불가.

> **ID 불일치(미확인):** 카드 페이지는 `ornith-ai/Ornith-1.0-9B`이고, 같은 카드의 vLLM 명령과 모델 트리는 `deepreinforce-ai/Ornith-1.0-9B`를 가리킨다 `[URL Ornith]`. 두 ID가 같은 가중치를 가리키는지는 이 턴에서 확인하지 않았다. 실제 기동 전 `huggingface-cli`/API로 존재와 revision을 확인한다.

### 6.3 IQuest-Coder-V1-7B-Instruct (custom code/PR)

```bash
vllm serve IQuestLab/IQuest-Coder-V1-7B-Instruct \
  --served-model-name IQuest-Coder-V1-7B-Instruct \
  --max-model-len 32768 \
  --gpu-memory-utilization 0.90 \
  --enable-auto-tool-choice --tool-call-parser qwen3_coder \
  --trust-remote-code
```

근거: IQuest 카드의 CLI agent 섹션 `[URL IQuest]`. 카드는 `--tool-parser qwen3_coder`로 적고, Instruct에는 reasoning parser를 붙이지 말라고 경고한다. vLLM 0.11.0에는 이 아키텍처가 없으므로 `--trust-remote-code`만으로는 부족할 수 있다 `[CMD]`.

---

## 7. Conformance probe 체크리스트

각 모델 로드 후 아래를 **비스트리밍 1회 + 스트리밍 1회**로 실행하고 원문 JSON을 저장한다.

| # | probe | 기대 |
|---|---|---|
| P1 | `GET /health` | 200 |
| P2 | `GET /v1/models` | 모델 ID 1개 |
| P3 | plain chat, `stream:false` | `choices[0].message.content` 비어 있지 않음 |
| P4 | tools + `tool_choice:"auto"`, `stream:false` | `tool_calls` ≥1, `finish_reason:"tool_calls"` |
| P5 | 같은 요청 `stream:true` | `delta.tool_calls[].index` 누적, 마지막에 `finish_reason:"tool_calls"` |
| P6 | `tool_choice:"required"` | tool call ≥1 (structured outputs 경로) `[URL vLLM tool-calling]` |
| P7 | `tool_choice:"none"` | tool call 0, 일반 텍스트 `[URL vLLM tool-calling]` |
| P8 | 잘못된 인자 스키마 | 400 또는 모델이 유효 JSON을 내지 않음 → 클라이언트 검증 필요 |
| P9 | 잘못된 API key | 401 + `error` 객체 |
| P10 | 존재하지 않는 모델 | 404 + `error` 객체 |

**합격 기준:** P4/P5에서 `tool_calls`가 1개 이상이고, `function.arguments`가 `json.loads`로 파싱되며, `finish_reason`이 `tool_calls`여야 한다. 하나라도 실패하면 그 모델·parser 조합은 "tool API 합격"이 아니다.

---

## 8. 미확인·열린 질문

1. **opencode 실제 payload**: `tool_choice:"auto"`를 실제로 보내는지 이 저장소에서 라이브 검증한 기록이 없다 `[파일 C-compat.md:100]`.
2. **Claude Code 로컬 경로**: Anthropic↔OpenAI 프록시의 tool_use 매핑·스트리밍·에러 변환은 미검증이다.
3. **Ornith/IQuest 실제 출력**: 두 모델의 native tool call 출력이 `qwen3_xml`/`qwen3_coder`와 얼마나 잘 맞는지는 실제 로드 후에만 확인할 수 있다. 카드의 벤치마크는 parser=json 등 다른 조건을 쓴다 `[URL Ornith]`.
4. **vLLM 0.11.0에서의 두 모델 지원**: 모델 아키텍처가 없으므로 현재는 **로드 불가**다. vLLM 업그레이드 또는 custom modeling code 적용 후 재검증이 필요하다.
5. **에러 `code:int`의 영향**: opencode가 `error.code`를 문자열로 가정하는지 미확인이다 `[파일 C-compat.md:75]`.

---

## 9. 출처

이 턴에 fetch한 1차 문서:

- OpenAI Chat Completions API reference — https://platform.openai.com/docs/api-reference/chat
- OpenAI Function calling guide — https://platform.openai.com/docs/guides/function-calling
- Anthropic Messages API — https://docs.anthropic.com/en/api/messages (redirect: https://platform.claude.com/docs/en/api/messages)
- vLLM v0.11.0 Tool Calling — https://docs.vllm.ai/en/v0.11.0/features/tool_calling.html
- vLLM v0.11.0 OpenAI-Compatible Server — https://docs.vllm.ai/en/v0.11.0/serving/openai_compatible_server.html
- Ornith-1.0-9B model card — https://huggingface.co/ornith-ai/Ornith-1.0-9B
- IQuest-Coder-V1-7B-Instruct model card — https://huggingface.co/IQuestLab/IQuest-Coder-V1-7B-Instruct

저장소 근거:

- `infra/docker-compose.yml:14-47`
- `infra/litellm/config.yaml:25,29`
- `docs/research/2026-12-bottleneck/C-compat.md:23-29,39,44,50-58,63-75,82-87,100`
- `docs/research/2026-12-bottleneck/B-metrics.md:40-44,60,64,68,80`
- `docs/2026-12-coding-agent-llm-shortlist.md:43-51,82,103,121-122`

이 턴의 명령 출력:

- `nvidia-smi` — RTX 5060 Ti, 16311 MiB total, 15496 MiB used, 555 MiB free, driver 610.88, cc 12.0 (vLLM 적재 시점)
- `docker ps` — `local-llm-vllm` `vllm/vllm-openai:v0.11.0` healthy
- `docker exec ... python3 -c 'import vllm;print(vllm.__version__)'` — `0.11.0`
- `grep register_module` — `qwen3_coder`, `qwen3_xml`
- `ls vllm/model_executor/models` — `qwen3_5`/`iquestcoder` 없음
