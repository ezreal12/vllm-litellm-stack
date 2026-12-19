# 외부 원문 스냅샷 — opencode Providers / Models

- 수집일: 2026-12-02
- 문서 URL:
  - https://opencode.ai/docs/providers/
  - https://opencode.ai/docs/models/

## 인용 후보 (25단어 이내)

1. "vLLM checks `/health` before reading `/v1/models`; its discovery cannot infer tool support, so discovered vLLM models start with tools disabled."
2. "Discovered models advertise text input and output, but not vision or tools. vLLM enables tool calling with server flags such as `--enable-auto-tool-choice` and `--tool-call-parser`"
3. "OpenCode retries a timed-out request up to three times before giving up."
4. "HTTP requests wait up to five minutes for response headers ... and up to fifteen minutes between streamed response chunks."
5. `requireFinishReason`: "Treats a stream that ends without `finish_reason` as an incomplete response error." default `true`
6. `streamUsage`: "Requests token usage in the stream with `stream_options.include_usage`." default `true`
7. `maxTokensField`: `max_completion_tokens` or `max_tokens`; 미설정 시 provider 별 감지
8. "Automatic compaction uses `limit.input` capped at `limit.context`"

## 메모

- vLLM 자동 발견 모델은 tool support 가 꺼진 상태로 시작하므로, tool_calls 가 필요하면 custom provider 로 모델을 명시하고 `capabilities.tools: true` 를 주어야 한다.
- opencode 는 stream 이 `finish_reason` 없이 끝나면 기본적으로 오류로 본다. vLLM/게이트웨이가 마지막 chunk 에 `finish_reason` 을 넣는지 확인해야 한다.
