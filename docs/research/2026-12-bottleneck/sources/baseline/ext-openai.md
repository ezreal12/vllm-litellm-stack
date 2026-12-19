# 외부 원문 스냅샷 — OpenAI Chat Completions / Streaming / Errors

- 수집일: 2026-12-02
- 문서 URL:
  - https://developers.openai.com/api/reference/resources/chat/subresources/completions/methods/create
  - https://developers.openai.com/api/reference/resources/chat/subresources/completions/streaming-events
  - https://platform.openai.com/docs/guides/error-codes

## 인용 후보 (25단어 이내)

1. "Returns a chat completion object, or a streamed sequence of chat completion chunk objects if the request is streamed."
2. `message.tool_calls[]` 항목: `{ id, function: { arguments, name }, type: "function" }`
3. 스트리밍 `delta.tool_calls[]` 항목: `{ index, id, function: { arguments, name }, type: "function" }`
4. `finish_reason` 값: `"stop"`, `"length"`, `"tool_calls"`, `"content_filter"`, `"function_call"`
5. "429 - Rate limit reached for requests" — "Pace your requests and follow the `Retry-After` header when it's present."
6. "503 - Model temporarily overloaded" — type `service_unavailable_error`, code `server_is_overloaded`
7. 오류 본문은 `error.type` / `error.code` 로 원인을 구분한다.

## 메모

- OpenAI 문서는 `tool_calls` 의 `arguments` 가 JSON 문자열이며 모델이 항상 유효한 JSON 을 내지는 않는다고 명시한다. 클라이언트가 검증해야 한다.
- OpenAI `error.code` 는 예시에서 문자열(`slow_down`, `credit_balance_exhausted` 등)이다. vLLM v0.11.0 `ErrorInfo.code` 는 `int` 이므로 이 필드의 타입 차이가 있다.
