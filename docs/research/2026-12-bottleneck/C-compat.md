# C-compat — OpenAI tool_calls·streaming·에러 형식과 opencode 요구 대조

- 작성: w1 · 2026-12-02
- 성격: 공개 문서·v0.11.0 소스 대조. 라이브 opencode 시험 없음.
- vLLM 기준: tag `v0.11.0`, commit `b8b302cde434df8c9289a2b465406b47ebab1c2d` [S28].

## 1. 질문

vLLM `v0.11.0` + LiteLLM 경로가 opencode가 요구하는 OpenAI 호환 표면(`tool_calls`, 스트리밍 chunk, 에러 형식)을 제공하는가? 어디가 같고 어디가 다른가?

## 2. 방법

- OpenAI 1차 문서: Chat Completions 생성·스트리밍·에러 코드 [S23][S24][S25].
- vLLM v0.11.0 1차 문서·소스: OpenAI server, tool calling, `protocol.py`의 `ErrorInfo`/`ChatCompletionRequest` [S21][S22][S29].
- opencode 공개 문서: providers, models의 vLLM 발견·custom provider·compatibility·timeout [S26][S27].
- 로컬 실측: r8 네이티브 tool calling 2-arm [S9]를 “서버가 실제로 tool_calls를 냈는가”의 증거로만 쓴다.
- 실행 금지에 따라 opencode를 실제로 붙여 보지는 않았다. 따라서 “opencode가 이 필드를 실제로 보내는가”는 문서 근거와 미확인을 구분한다.

## 3. 근거

### 3-1. tool_calls — 같은 부분

| 항목 | OpenAI | vLLM v0.11.0 | 판정 |
|---|---|---|---|
| 응답 위치 | `choices[].message.tool_calls[]` | 동일 OpenAI Chat 스키마 | 일치 [S23][S21] |
| 항목 구조 | `{ id, type:"function", function:{ name, arguments } }` | `ChatCompletionToolsParam`/tool parser가 같은 구조 생성 | 일치 [S23][S29] |
| 스트리밍 | `delta.tool_calls[]`에 `index`, `id`, `function.arguments` 누적 | tool parser의 `extract_tool_calls_streaming` | 일치 [S24][S22] |
| 종료 이유 | `finish_reason:"tool_calls"` | OpenAI Chat 응답 스키마 | 일치 [S24] |
| 요청 | `tools`, `tool_choice` | `tools`, `tool_choice` 지원 | 일치 [S23][S29] |

- vLLM은 named function calling과 `auto`/`required`/`none`을 지원한다 [S22].
- Qwen2.5는 tokenizer의 Hermes-style template을 쓰고 `hermes` parser를 권장한다 [S22].
- 로컬 r8은 `tool_call_parser=hermes`, `enable_auto_tool_choice=True`로 기동했고, probe native `tool_calls=1`을 확인했다 [S9] `r8/verdict.md:27-33`.

### 3-2. tool_calls — 다른 부분·조건

| 항목 | 차이 | 영향 | 출처 |
|---|---|---|---|
| `tool_choice` 기본값 | vLLM `ChatCompletionRequest.tool_choice` 기본 **`"none"`** | 클라이언트가 `auto`를 명시하지 않으면 tool call이 나오지 않을 수 있다 | [S29] |
| `parallel_tool_calls` | vLLM은 이 필드를 **무시**한다고 문서에 명시 | 병렬 tool call 보장 없음 | [S21] |
| 모델 출력 형식 | 서버가 파서를 적용해도 모델이 native tool_calls를 안 낼 수 있음 | Coder-7B는 `<tools>` 텍스트를 내 0콜, Instruct는 54콜 | [S9] `r8/verdict.md:43-58` |
| opencode 발견 | vLLM 자동 발견 모델은 **tools 비활성**으로 시작 | custom provider로 `capabilities.tools:true`를 줘야 함 | [S27] |

- **가장 큰 함정**: opencode가 vLLM을 자동 발견하면 “discovery cannot infer tool support, so discovered vLLM models start with tools disabled” [S27]. 이 상태에서는 tool_calls가 아예 요청되지 않는다.
- **두 번째 함정**: vLLM의 `tool_choice` 기본값이 `"none"`이다 [S29]. opencode가 `tool_choice`를 생략하면 서버가 tool call을 내지 않을 수 있다. opencode가 실제로 `auto`를 보내는지는 이 Task에서 확인하지 못했다(미확인).
- **세 번째 함정**: 서버가 파서를 적용해도 모델이 native 형식을 안 내면 실패한다. r8 Coder는 `tool_calls=0`이었고, Instruct는 54콜·13/60이었다 [S9]. 이는 프로토콜이 아니라 모델 형식 문제다.

### 3-3. streaming — 같은 부분

| 항목 | OpenAI | vLLM v0.11.0 | 판정 |
|---|---|---|---|
| 전송 | SSE, `chat.completion.chunk` | OpenAI Chat 스트리밍 | 일치 [S24][S21] |
| delta | `delta.content`, `delta.tool_calls` | 동일 | 일치 [S24] |
| 종료 | `finish_reason` (`stop`/`length`/`tool_calls`) | 동일 스키마 | 일치 [S24] |
| usage | `stream_options.include_usage` 시 마지막 chunk | `StreamOptions.include_usage` 지원 | 일치 [S24][S29] |

- opencode는 기본적으로 `stream_options.include_usage`를 요청한다(`streamUsage` 기본 true) [S27].
- opencode는 stream이 `finish_reason` 없이 끝나면 기본적으로 **미완료 오류**로 본다(`requireFinishReason` 기본 true) [S27]. 따라서 vLLM/게이트웨이가 마지막 chunk에 `finish_reason`을 넣는지 확인해야 한다.
- opencode의 타임아웃: 응답 헤더 5분, 스트림 chunk 간 15분 [S27]. LiteLLM `request_timeout: 300`초 [S13]와 vLLM의 긴 prefill(5×32k에서 TTFT 49s [S1])은 이 한도 안이지만, 큐 대기 105s [S1]까지 더하면 여유가 줄어든다.

### 3-4. 에러 형식 — 같은 부분과 다른 부분

OpenAI 에러 본문은 `{"error": {"message", "type", "param", "code"}}` 형태이고, `error.type`/`error.code`로 원인을 구분한다 [S25]. vLLM v0.11.0 `protocol.py`도 같은 외곽 구조를 쓴다:

```python
class ErrorInfo(OpenAIBaseModel):
    message: str
    type: str
    param: Optional[str] = None
    code: int
```

- **외곽 구조는 일치**한다: `error.message`, `error.type`, `error.param`.
- **`code` 타입이 다르다**: vLLM은 `int` [S29], OpenAI 예시는 문자열(`slow_down`, `credit_balance_exhausted` 등) [S25].
- 이 차이가 opencode의 에러 분류를 깨는지는 **미확인**이다. opencode 문서는 에러 분류를 `error.type`/HTTP status로 하는지 `error.code`로 하는지 명시하지 않는다 [S26][S27].
- 429/503 의미는 OpenAI와 로컬 게이트웨이가 유사하다: 429는 rate limit, 503은 overload [S25][S14]. 다만 LiteLLM의 429는 `max_parallel_requests` 슬롯 초과라 OpenAI의 rate limit와 원인이 다르다 [S13][S30].

### 3-5. opencode가 요구하는 추가 필드

| opencode 설정 | 기본/동작 | vLLM 대응 | 판정 |
|---|---|---|---|
| `capabilities.tools` | custom model에서 명시해야 함 | 서버는 tools 지원 | 설정 필요 [S27] |
| `streamUsage` | 기본 true, `stream_options.include_usage` 요청 | `StreamOptions.include_usage` 지원 | 일치 [S27][S29] |
| `requireFinishReason` | 기본 true | `finish_reason` 제공 | 확인 필요 [S27] |
| `maxTokensField` | `max_completion_tokens` 또는 `max_tokens` | 둘 다 수용 | 일치 [S27][S29] |
| `parallel_tool_calls` | opencode가 보낼 수 있음 | vLLM은 무시 | 보장 없음 [S21] |
| reasoning field | `reasoning_content` 등 감지 | vLLM `include_reasoning` | 이 문서 범위 밖 |

## 4. 우리 환경 적용

- **opencode 설정은 “vLLM 자동 발견”이 아니라 custom provider로 간다.** 자동 발견 모델은 tools가 꺼진 상태로 시작한다 [S27]. custom provider에 `package: "@opencode/ai/providers/openai-compatible"`, `baseURL`, `models.<id>.capabilities.tools: true`, `limit.context: 32768`을 명시한다.
- **vLLM 기동 플래그를 유지한다**: `--enable-auto-tool-choice --tool-call-parser hermes` [S22][S9]. Qwen2.5는 hermes parser가 권장된다 [S22].
- **`tool_choice`를 명시한다.** vLLM 기본값이 `"none"`이므로 [S29], opencode 요청에 `tool_choice: "auto"`가 실제로 들어가는지 확인한다. 안 들어가면 tool_calls가 0이 될 수 있다.
- **스트림 종료를 확인한다.** opencode는 `finish_reason` 없는 스트림을 오류로 본다 [S27]. LiteLLM을 거치면서 마지막 chunk가 보존되는지 확인한다.
- **에러 코드 타입을 관찰한다.** vLLM `code:int`와 OpenAI `code:string` 차이 [S29][S25]가 opencode 에러 처리에 영향을 주는지 로그로 확인한다. 영향이 있으면 게이트웨이에서 정규화하는 방안을 검토한다.
- **모델 선택은 별도 문제다.** 서버 호환성은 tool_calls를 낼 수 있는데, Coder-7B는 native tool_calls를 0회 냈다 [S9]. 호환성 검증과 모델 품질 검증을 분리한다.

## 5. 한계

- **라이브 opencode 시험 없음**: 실행 금지로 실제 opencode 요청을 보내지 않았다. “opencode가 `tool_choice:auto`를 보낸다”는 **미확인**이다.
- **버전 미고정**: opencode 문서는 공개 최신 문서이고, 이 저장소의 opencode 버전을 고정하지 않았다. 문서와 실제 버전이 다를 수 있다.
- **vLLM 문서 범위**: vLLM OpenAI server 문서는 `parallel_tool_calls`와 `user`를 무시한다고 하지만 [S21], tool parser별 세부 동작은 parser 구현에 따라 다르다. 이 문서는 hermes/Qwen2.5 경로만 본다.
- **에러 코드 영향 미확인**: `code:int`가 opencode에서 문제를 일으키는지 실제로 재현하지 않았다.
- **Responses API 미검토**: opencode custom provider는 OpenAI-compatible chat을 기본으로 하지만, Responses 경로를 쓸 수 있다. 이 문서는 Chat Completions만 다룬다.
- **vLLM main delta 미확인**: `protocol.py`는 `v0.11.0` 태그 raw를 읽었고, 문서 URL 도 `/en/v0.11.0/` 이다. main 과의 diff 는 이 Task 에서 확인하지 않았으므로, main 에서 바뀐 필드가 있을 수 있다.

## 6. 반증

- **opencode가 custom provider에서 `tools:true`를 주고 `tool_choice:auto`를 보내면** tool_calls 경로는 성립한다. r8에서 서버·파서가 native tool_calls를 낼 수 있음을 확인했다 [S9].
- **모델이 native tool_calls를 안 내면** 서버 호환성과 무관하게 실패한다. Coder-7B 사례가 그 반증이다 [S9].
- **opencode가 `finish_reason` 없는 스트림을 허용하도록 설정하면** `requireFinishReason` 문제는 사라진다. 기본값은 true다 [S27].
- **opencode가 `error.code`를 문자열로 가정하면** vLLM `code:int`에서 분류가 깨질 수 있다. 이 경우 “OpenAI 호환” 주장은 에러 표면에서 부분 반증된다 [S29][S25].
- **opencode가 vLLM 자동 발견을 쓰면** tools가 꺼져 tool_calls가 0이 된다. 이 경우 모델 문제가 아니라 설정 문제다 [S27].

## 7. 결정 영향

1. **custom provider 설정을 표준으로 고정**한다. vLLM 자동 발견은 tools 비활성이라 tool_calls 요구에 부적합하다 [S27].
2. **호환성 검증 체크리스트**를 만든다: (a) custom provider tools true, (b) `tool_choice:auto` 전달, (c) `--enable-auto-tool-choice --tool-call-parser hermes`, (d) 스트림 `finish_reason`, (e) `error.code` 타입 관찰.
3. **“OpenAI 호환”을 한 문장으로 주장하지 않는다.** tool_calls·streaming은 구조적으로 일치하지만, `tool_choice` 기본값·`parallel_tool_calls` 무시·`error.code:int`라는 delta가 있다 [S21][S29].
4. **모델 선택과 프로토콜 검증을 분리**한다. 서버가 tool_calls를 낼 수 있어도 모델이 안 내면 제품 요구는 실패한다 [S9].
5. **실제 opencode로 최소 1회 검증**하기 전에는 “opencode 호환”을 완료로 표기하지 않는다. 이 문서는 문서 대조일 뿐 라이브 검증이 아니다.
