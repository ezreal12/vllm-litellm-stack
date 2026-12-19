# 외부 원문 스냅샷 — vLLM v0.11.0

- 수집일: 2026-12-02
- 기준 버전: tag `v0.11.0`, commit `b8b302cde434df8c9289a2b465406b47ebab1c2d`
  - 출처: https://api.github.com/repos/vllm-project/vllm/git/refs/tags/v0.11.0 (fetch 2026-12-02)
- 문서 URL:
  - https://docs.vllm.ai/en/v0.11.0/serving/openai_compatible_server.html
  - https://docs.vllm.ai/en/v0.11.0/features/tool_calling.html
  - https://docs.vllm.ai/en/v0.11.0/features/automatic_prefix_caching.html
  - https://docs.vllm.ai/en/v0.11.0/design/prefix_caching.html
  - https://raw.githubusercontent.com/vllm-project/vllm/v0.11.0/vllm/entrypoints/openai/protocol.py

## 인용 후보 (25단어 이내)

1. "vLLM provides an HTTP server that implements OpenAI's Completions API, Chat API, and more!"
2. "Note: `parallel_tool_calls` and `user` parameters are ignored."
3. "vLLM currently supports named function calling, as well as the `auto`, `required` ... and `none` options for the `tool_choice` field"
4. "For Qwen2.5, the chat template in tokenizer_config.json has already included support for the Hermes-style tool use. Therefore, you can use the `hermes` parser"
5. "Automatic Prefix Caching (APC in short) caches the KV cache of existing queries, so that a new query can directly reuse the KV cache if it shares the same prefix"
6. "We only cache full blocks."
7. "APC only reduces the time of processing the queries (the prefilling phase) and does not reduce the time of generating new tokens"
8. v0.11.0 `protocol.py`:
   `class ErrorInfo(OpenAIBaseModel): message: str; type: str; param: Optional[str] = None; code: int`
9. v0.11.0 `protocol.py`: `tool_choice: Optional[Union[Literal["none"], Literal["auto"], Literal["required"], ChatCompletionNamedToolChoiceParam]] = "none"`

## delta 메모

- 문서 URL 은 `/en/v0.11.0/` 로 버전 고정. 페이지의 "Edit this page" 링크는 main 을 가리키므로 문서 본문 자체는 URL 버전 기준으로 읽었다.
- `protocol.py` 는 raw URL 의 `v0.11.0` 태그를 직접 읽었다. main 과의 차이는 이 Task 에서 diff 하지 않았다.
