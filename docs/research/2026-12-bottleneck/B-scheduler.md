# B-scheduler — vLLM v0.11.0 V1 스케줄러 / chunked prefill / 토큰 예산

- 대상 버전: **vLLM v0.11.0**, tag `v0.11.0`, commit `b8b302cde434df8c9289a2b465406b47ebab1c2d` (commit date 2025-10-10T18:15:45Z), fetch 2026-12-02.
- main 대비 delta: **미확인(not checked)**. 본 문서는 위 SHA에 고정된 소스만 근거로 한다. main과 다르면 별도 재확인이 필요하다.
- 실행 금지 준수: 서버 기동·벤치마크·프로파일링·양자화 실행 없이 소스 정적 분석만 했다.

## 출처 목록

| ID | path (sources/vllm-core/ 기준) | 비고 |
|---|---|---|
| S1 | `vllm/v1/core/sched/scheduler.py` | V1 스케줄 루프 |
| S2 | `vllm/config/scheduler.py` | SchedulerConfig 기본값·검증 |
| S3 | `vllm/v1/core/sched/request_queue.py` | FCFS/Priority 큐 |
| S4 | `vllm/utils/__init__.py` | 상수(헤드만 스냅샷, 88–90줄 verbatim) |
| S5 | `vllm/v1/engine/core.py` | V1 엔진에서 chunked prefill 조정 |
| S6 | `AGENTS.md` (repo root) | 우리 환경 수치·요구 |

---

## 1. 질문

V1 스케줄러는 한 iteration에서 어떤 요청에 몇 개 토큰을 배정하는가? 그리고 `chunked prefill`, `max_num_batched_tokens`, `max_num_seqs`, scheduling policy가 TTFT와 큐 대기(대기열 지연)에 어떻게 작용하는가?

## 2. 방법

- v0.11.0 커밋의 소스를 GitHub raw에서 받아 `sources/vllm-core/`에 스냅샷으로 저장하고, read/grep으로 정적 분석했다.
- 모든 동작 주장은 `path:line` 인용을 붙였다. 수치는 소스에 적힌 값만 사용했고, 계산·추론에는 `추정` 라벨을 붙였다.
- 실제 실행 측정은 하지 않았다(금지 범위).

## 3. 근거

### 3.1 한 iteration의 토큰 예산

- 스케줄러는 `max_num_scheduled_tokens = max_num_batched_tokens`를 상한으로 두고, 매 step `token_budget = self.max_num_scheduled_tokens`로 시작한다. `[S1] scheduler.py:74-75`, `[S1] scheduler.py:198`
- 배정 루프는 **RUNNING 먼저**, 그다음 **WAITING** 순서다. `[S1] scheduler.py:208-210`, `[S1] scheduler.py:334-337`
- 루프는 `token_budget > 0`인 동안 돈다. 총 배정 토큰이 상한을 넘지 않음을 assert로 보장한다. `[S1] scheduler.py:198`, `[S1] scheduler.py:544-546`

### 3.2 요청별 신규 토큰 수 계산

- 신규 토큰 = `num_tokens_with_spec + num_output_placeholders - num_computed_tokens`. 즉 "아직 계산 안 된 토큰"을 채우는 방식이며, prefill/decode 단계 구분이 없다. `[S1] scheduler.py:180-189`, `[S1] scheduler.py:213-215`
- `long_prefill_token_threshold`가 0보다 크고 신규 토큰이 그보다 크면 그 값으로 캡한다(긴 prefill을 잘라 여러 step에 나눔). `[S1] scheduler.py:216-219`
- `token_budget`과 `max_model_len - 1 - num_computed_tokens`로 다시 캡한다. `[S1] scheduler.py:220`, `[S1] scheduler.py:224-226`

### 3.3 preemption(선점)과 재계산 비용

- `kv_cache_manager.allocate_slots()`가 `None`을 반환하면(= 여유 블록 부족) 선점을 시도한다. `[S1] scheduler.py:254-259`
- policy가 priority면 `(priority, arrival_time)` 최댓값 요청을, FCFS면 `self.running.pop()`으로 꼬리 요청을 선점한다. `[S1] scheduler.py:262-271`
- 선점된 요청은 `num_computed_tokens = 0`으로 리셋되고 waiting 큐 맨 앞으로 되돌아간다. **즉 이미 계산한 prefill을 버리고 나중에 다시 계산한다.** `[S1] scheduler.py:273-281`
- 이는 KV 압박 시 TTFT/큐 지연을 키우는 직접 원인이다(재계산량 = 버려진 computed 토큰 수). `추정`

### 3.4 WAITING 스케줄링과 chunked prefill 게이트

- 동시 실행 요청 수는 `len(self.running) == max_num_running_reqs (=max_num_seqs)`에서 멈춘다. `[S1] scheduler.py:73`, `[S1] scheduler.py:337-338`
- 새 요청은 prefix cache 조회(`get_computed_blocks`)로 이미 계산된 블록을 재사용한다. `[S1] scheduler.py:380-384`
- **chunked prefill이 꺼져 있고** 신규 토큰이 `token_budget`보다 크면, 그 요청은 이번 step에서 건너뛴다(대기열로 되돌림). `[S1] scheduler.py:429-435`
- 켜져 있으면 `num_new_tokens = min(num_new_tokens, token_budget)`으로 잘라서 배정한다. `[S1] scheduler.py:437-438`
- 스케줄 후 `num_computed_tokens`를 배정량만큼 전진시켜, 다음 step에서 남은 prefill을 즉시 이어서 스케줄할 수 있게 한다. `[S1] scheduler.py:629-645`

### 3.5 기본값

- `max_num_seqs` 미지정 시 **128**. `[S2] scheduler.py:168-169`
- `max_num_batched_tokens` 미지정 시:
  - chunked prefill이 켜져 있으면 `DEFAULT_MAX_NUM_BATCHED_TOKENS` = **2048**. `[S2] scheduler.py:171-173`, `[S4] utils/__init__.py:88`
  - 꺼져 있으면 `max(max_model_len, 2048)`. `[S2] scheduler.py:178-179`
  - 이후 `max_num_seqs * max_model_len`으로 상한을 건다. `[S2] scheduler.py:197-199`
- chunked prefill 필드의 정적 기본값은 없다(`None`). "사용 문맥에 따라 `EngineArgs.create_engine_config`에서 설정"된다고 주석에 명시. `[S2] scheduler.py:80`, `[S2] scheduler.py:35-36`
- **V1 엔진은 KV 캐시 그룹이 없는 모델(encoder-only 등)에서만** chunked prefill을 강제로 끈다. 일반 decoder 모델은 설정값을 그대로 쓴다. `[S5] engine/core.py:118-122`
- 검증: chunked prefill이 꺼진 상태에서 `max_num_batched_tokens < max_model_len`이면 에러. `[S2] scheduler.py:235-243`; `max_num_batched_tokens < max_num_seqs`면 에러. `[S2] scheduler.py:245-249`

### 3.6 scheduling policy

- 기본 policy는 **`"fcfs"`**(first come first served). `[S2] scheduler.py:107-112`
- FCFS 큐는 `deque` 기반, add=append / pop=popleft. `[S3] request_queue.py:81-90`
- Priority 큐는 `heapq`에 `(priority, arrival_time, request)`를 넣어, priority가 작을수록·도착이 이를수록 먼저 나온다. `[S3] request_queue.py:139-160`
- 단, FCFS라도 스케줄 불가 요청은 `continue`로 건너뛰어 뒤 요청을 먼저 스케줄한다(엄격 FCFS 아님). `[S1] scheduler.py:248-252`

### 3.7 TTFT / 큐 대기 영향 (해석)

- `max_num_batched_tokens`는 한 step에서 처리할 토큰 총량이다. 긴 프롬프트 하나가 이 값을 넘으면 chunked prefill로 여러 step에 나뉘므로, 그 요청의 **TTFT는 step 수만큼 늘고**, 대신 다른 요청(decode)이 같은 step에서 진행될 수 있다. `[S1] scheduler.py:437-438`, `[S2] scheduler.py:80-82`
- 기본 상수 주석은 2048을 "ITL과 TTFT의 균형"으로 설명한다(throughput 최적화 아님). `[S4] utils/__init__.py:86-88`
- `max_num_seqs`는 동시 실행 요청 상한이라, 넘는 요청은 waiting에서 대기한다 → **큐 대기 p95**의 직접 상한. `[S1] scheduler.py:337-338`
- KV 부족 시 preemption은 computed 토큰을 0으로 리셋하므로, 해당 요청의 남은 prefill을 처음부터 다시 계산한다 → TTFT/큐 지연 스파이크. `[S1] scheduler.py:273-281`, `추정`

## 4. 우리 환경 적용

- 우리 환경: 단일 16GB GPU, 요구는 "opencode 세션 5개 동시", 컨텍스트 분포는 미정의. `[S6] AGENTS.md:12-13`
- 5동시 기준으로 `max_num_seqs` 기본 128은 병목이 아니다(5 < 128). 실질 상한은 `max_num_batched_tokens`(기본 2048)와 KV 여유다. `[S2] scheduler.py:169`, `[S2] scheduler.py:171-173`
- 긴 프롬프트가 섞이는 워크로드에서는 `max_num_batched_tokens`를 낮추면 ITL/동시성이 좋아지고 TTFT는 나빠지는 방향, 높이면 반대다. 5동시 TTFT p95 측정 시 이 값을 고정하고 비교해야 한다. `추정`, `[S4] utils/__init__.py:86-88`
- KV가 빠듯하면 preemption이 발생해 prefill 재계산이 생기므로, `gpu_memory_utilization`·KV dtype·`max_model_len`으로 여유를 확보하는 것이 스케줄러 튜닝보다 선행 조건이다. `[S1] scheduler.py:273-281`

## 5. 한계 및 반증

- **한계**: 실행 측정이 없다. TTFT/큐 대기 수치는 이 문서에 없다(금지 범위). 모든 수치는 소스 상수(128, 2048, 32768, 5120)뿐이다.
- **한계**: chunked prefill의 *최종 기본값*은 `EngineArgs.create_engine_config`(스냅샷 밖)에서 결정된다. 본 문서는 "정적 기본값 없음 + V1은 KV 없는 모델만 해제"까지만 소스로 확인했다. `[S2] scheduler.py:35-36`, `[S5] engine/core.py:118-122`
- **한계**: main 대비 delta 미확인.
- **반증 조건**: 실제 프로파일에서 step 시간이 GPU compute-bound이고 KV/스케줄러 대기가 병목이 아니면, "토큰 예산·큐가 TTFT를 지배한다"는 본 문서의 해석은 약화된다. 그 경우 레버는 모델 연산(quant/attention) 쪽으로 옮겨간다.

## 6. 결정 영향

- `max_num_batched_tokens`와 `max_num_seqs`는 **TTFT ↔ ITL/동시성** 트레이드오프의 직접 손잡이다. 5동시 실험 설계 시 두 값을 고정·기록해야 재현된다.
- preemption은 KV 예산 문제로 귀결되므로, 스케줄러 정책(fcfs/priority)보다 **KV 여유 확보**가 1차 결정이다.
- priority 정책은 5동시에서 특정 세션(예: 대화형) 우선권이 필요할 때만 의미가 있고, 기본 FCFS로도 동시 세션 공정성은 유지된다. `[S2] scheduler.py:107-112`, `[S3] request_queue.py:139-160`
