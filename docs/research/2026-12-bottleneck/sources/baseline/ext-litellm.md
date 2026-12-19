# 외부 원문 스냅샷 — LiteLLM max_parallel_requests

- 수집일: 2026-12-02
- 설치본 표기: `litellm 1.113.0.dev1` (`docs/litellm-concurrency.md:3`, `.opencode/state/p1/r4/hook_feasibility.md:4`)
- 원문 URL: https://raw.githubusercontent.com/BerriAI/litellm/main/litellm/router_utils/client_initalization_utils.py

## 인용 후보 (25단어 이내)

1. "A deployment's max_parallel_requests slots. A caller arriving while every slot is in use gets a 429 instead of waiting for one to free up."
2. "if self.in_flight >= self.max_parallel_requests: raise RateLimitError"
3. "Deployment model_group=..., id=... already has max_parallel_requests=... requests in flight."

## delta 메모

- 이 파일은 main 에서 fetch 했다. 로컬 문서가 기록한 설치본은 `1.113.0.dev1` 이다. main 과 설치본의 diff 는 이 Task 에서 확인하지 않았다.
- 다만 로컬 `infra/litellm/config.yaml:10-24` 의 주석과 `docs/litellm-concurrency.md:22-31` 이 같은 동작(슬롯 초과 시 429, 큐 없음)을 기록하고 있어, 최소한 이 동작에 한해서는 main 과 설치본이 일치한다고 볼 근거가 있다.
