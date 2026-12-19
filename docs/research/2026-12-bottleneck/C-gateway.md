# C-gateway — max_parallel_requests(cap 5)와 429/큐 동작

- 작성: w1 · 2026-12-02
- 성격: 설정·문서·소스 읽기. 서버 기동·부하 시험 없음.
- 대상: LiteLLM 게이트웨이(`ghcr.io/berriai/litellm:main-latest`, 설치본 `1.113.0.dev1` [S14] `litellm-concurrency.md:3`).

## 1. 질문

`max_parallel_requests: 5`는 5세션 경로에서 정확히 무엇을 보장하는가? 6번째 요청은 어디로 가는가(429인가 큐인가)? vLLM 큐와 게이트웨이 429는 어떻게 구분해야 하는가?

## 2. 방법

- `infra/litellm/config.yaml` [S13], `docs/litellm-concurrency.md` [S14], `docs/perf-measurement-runbook.md` [S15]를 읽었다.
- 동작 정의는 LiteLLM 소스 `MaxParallelRequestsLimit` [S30]와 로컬 문서의 설치본 확인 기록 [S14]을 대조했다.
- 5세션 경로는 `infra/docker-compose.yml` [S12]의 `vllm:8000` / `litellm:4000` 구성과 `infra/README.md` [S12]를 따랐다.
- 새 부하 시험은 하지 않았다. 수치는 기존 문서·원자료만 인용했다.

## 3. 근거

### 3-1. 설정값

`infra/litellm/config.yaml`:

- `max_parallel_requests: 5` [S13] `config.yaml:24`.
- 주석: “A caller arriving while all slots are held gets HTTP 429 (RateLimitError), it does NOT queue.” [S13] `config.yaml:13-14`.
- `router_settings: num_retries: 0`, `allowed_fails: 1000` [S13] `config.yaml:45-47`.
- `request_timeout: 300` [S13] `config.yaml:28`.
- 백엔드 용량 참고: “5 concurrent slots, queue depth 8, context window 32768 tokens” [S13] `config.yaml:61-62`.

### 3-2. cap 5의 실제 동작

LiteLLM 소스의 `MaxParallelRequestsLimit`:

- “A deployment's max_parallel_requests slots. A caller arriving while every slot is in use gets a 429 instead of waiting for one to free up.” [S30]
- 구현: `if self.in_flight >= self.max_parallel_requests: raise RateLimitError` [S30].
- 즉 cap 은 **배포(deployment) 전역**의 in-flight 상한이고, 초과분은 **대기하지 않고 429** 다.

로컬 문서도 같은 동작을 기록한다:

- 슬롯이 다 차면 “대기하지 않고 HTTP 429” [S14] `litellm-concurrency.md:22-25`.
- 429 사유는 `Deployment has all max_parallel_requests slots in use` [S14] `litellm-concurrency.md:37`.
- `num_retries: 0` 이므로 게이트웨이가 429를 내부 재시도하지 않는다 [S14] `litellm-concurrency.md:26-28`.

### 3-3. cap=5 vs cap=3 근거

- cap=5에서 `phase2_check.py` exit 0, 10/10 PASS(P09 포함) [S14] `litellm-concurrency.md:56`.
- cap=3에서는 exit 1, 9 PASS / 1 FAIL(P09) [S14] `litellm-concurrency.md:56`.
- 20동시 fire-all 429는 cap=5 15건, cap=3 17건 [S14] `litellm-concurrency.md:57`.
- 2k×5 중앙 처리량은 cap=5 260.525 tok/s, cap=3 164.355 tok/s(Δ−36.914%) [S14] `litellm-concurrency.md:58`.
- 따라서 운영 cap=5는 “5세션을 받아들이기 위한 최소 상한”으로 정당화되어 있다 [S14] `litellm-concurrency.md:47-61`.

### 3-4. 5세션 경로

```
opencode 클라이언트 5개
  → LiteLLM :4000 (max_parallel_requests=5)
  → vLLM :8000 (max_num_seqs=5, max_model_len=32768, queue depth 8)
```

- 5개 요청은 게이트웨이에서 **모두 통과**한다(슬롯 5개). 5개가 동시에 in-flight일 때 6번째는 429이고, 5개가 끝난 뒤 도착한 6번째는 200이다 [S13][S30].
- 게이트웨이를 통과한 5개가 vLLM에서 **동시에 실행된다는 보장은 없다.** vLLM `max_num_seqs`가 5보다 작으면 큐에서 기다린다.
- 실제 예: C01 `max-num-seqs 3` + LiteLLM cap 5 에서 P09가 5/5 200 + 6번째 200 으로 통과했다. 게이트웨이가 5건을 받고 vLLM이 나머지를 큐잉한 것이다 [S8] `p13/verdict.md:36`.
- 즉 **cap 5는 “5건 수용” 보장이지 “5건 동시 실행” 보장이 아니다.**

### 3-5. 429와 큐의 구분

| 계층 | 초과 시 동작 | 관측 지표 | 출처 |
|---|---|---|---|
| LiteLLM 게이트웨이 | **즉시 429**, 큐 없음 | 429 사유 문자열, `429_probe.json` class_counts | [S13][S14][S30] |
| vLLM 스케줄러 | **큐에서 대기** | `vllm:num_requests_waiting`, `request_queue_time_seconds` p95 | [S12][S5] |

- 게이트웨이 큐는 없다. “큐 대기”는 vLLM 쪽 지표다.
- 5동시 15k급에서 큐 p95는 10/30/5/5초 [S4], 5동시 32k에서 57.5/105/105초 [S1]다. 이는 게이트웨이 429가 아니라 vLLM 큐 대기다.
- 클라이언트 재시도 정책은 429에만, 최대 3회, 200ms 고정, 총 600ms다 [S14] `litellm-concurrency.md:63-70`. 그러나 서비스 시간이 1초를 넘으면 이 예산은 부족하다는 측정이 있다(고정 200ms×3 정책 성공률 50%) [S14] `litellm-concurrency.md:74-93`.

## 4. 우리 환경 적용

- **cap=5를 유지한다.** 5세션 요구에서 cap=3은 P09를 구조적으로 실패시키고 처리량도 −36.9%다 [S14].
- **클라이언트 동시성을 5 이하로 제한한다.** 여러 워커가 같은 게이트웨이를 쓰면 cap 은 전역이므로, 워커별 동시성은 `floor(5/N)` 이하로 두거나 시간 분할한다 [S14] `litellm-concurrency.md:97-99`.
- **6번째 요청은 429로 처리한다.** 큐에 넣지 않는다. 클라이언트는 429만 재시도하고, 401/4xx/5xx는 재시도하지 않는다 [S14].
- **큐 병목은 게이트웨이가 아니라 vLLM에서 본다.** 5세션 KPI에 “게이트웨이 429율”과 “vLLM 큐 p95”를 별도로 둔다.
- **opencode 재시도와의 상호작용은 미확인**이다. opencode는 타임아웃 요청을 최대 3회 재시도한다 [S27]. 429 재시도 정책은 이 문서에서 확인하지 않았다.

## 5. 한계

- **실측 없음**: 이 Task 는 서버 기동·부하 시험을 금지하므로, cap=5 동작을 라이브로 재확인하지 않았다. 소스·문서·기존 원자료만 인용했다.
- **버전 차이**: LiteLLM 소스는 main 에서 fetch 했고, 설치본은 `1.113.0.dev1` 이다 [S14]. main 과 설치본의 diff 는 확인하지 않았다. 다만 로컬 문서·config 주석과 동작이 일치한다 [S13][S14].
- **cap의 범위**: `max_parallel_requests`는 배포 전역이다. 다른 워커가 슬롯을 점유하면 내 5세션도 429를 받을 수 있다 [S14] `litellm-concurrency.md:89-99`.
- **vLLM 큐 깊이 8**: `infra/README.md`의 대기열 8은 vLLM 큐 상한인지 LiteLLM 가상키 레이트리밋인지 아직 결정되지 않았다 [S12] `infra/README.md:236-240`. 이 문서는 “큐가 있다”까지만 말하고, 8의 강제 지점은 판정하지 않는다.

## 6. 반증

- **cap=5를 올리면** 5세션 이상을 받을 수 있지만, vLLM `max_num_seqs`와 KV가 그대로면 큐·OOM·preempt가 늘어난다. “cap을 올리면 처리량이 늘어난다”는 반증된다.
- **cap=3으로 낮추면** 5세션 요구는 게이트웨이에서 429로 실패한다. P09도 FAIL한다 [S14]. “cap을 낮춰 안정화”는 5세션 요구와 충돌한다.
- **vLLM `max_num_seqs`가 5보다 작으면** 게이트웨이 cap=5는 “5건 수용”만 하고, 실제 동시 실행은 더 작다. C01 seqs3 사례가 그 증거다 [S8].
- **다른 워커가 슬롯을 점유하면** 내 클라이언트가 5건을 보내도 429가 날 수 있다. 이 경우 “cap 5 = 내 5세션 보장”은 성립하지 않는다 [S14].
- **게이트웨이 429를 큐로 오해하면** 큐 p95가 0인데도 지연이 낮다고 착각할 수 있다. 429는 거절이지 대기가 아니다 [S30].

## 7. 결정 영향

1. **cap=5 유지**가 5세션 요구의 최소 조건이다. cap=3 회귀는 금지한다.
2. **5세션 성공률 KPI를 “게이트웨이 200”과 “vLLM 동시 실행”으로 분리**한다. 5/5 200은 5/5 동시 실행이 아니다 [S8].
3. **429와 큐를 별도로 계측**한다. 429는 `max_parallel_requests` 사유, 큐는 `num_requests_waiting`/`request_queue_time`으로 본다.
4. **클라이언트 재시도 예산을 재검토**한다. 600ms 고정 예산은 서비스 시간이 1초를 넘으면 부족하다 [S14]. 재시도 정책을 바꾸려면 먼저 측정을 다시 해야 한다.
