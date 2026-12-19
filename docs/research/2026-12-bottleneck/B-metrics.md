# B-metrics — prefill / queue / TTFT / ITL / KV / prefix cache 지표 정의 (vLLM v0.11.0)

- 기준: vLLM `v0.11.0`, commit `b8b302cde434df8c9289a2b465406b47ebab1c2d`
- 수집일: 2026-12-02
- 원문 스냅샷: `sources/vllm-features/S-quant-backends-metrics.md` §S19–S23
- 실행 금지: 측정 도구를 새로 돌리지 않았다. 기존 기준선 수치만 인용한다.

## 1. 질문

1. vLLM v0.11.0은 **queue / prefill / decode / inference / TTFT / ITL**을 각각 어느 두 이벤트 사이로 정의하는가?
2. **KV cache usage**와 **prefix cache queries/hits**는 정확히 무엇을 세는가?
3. Prometheus에서 어떤 이름을 써야 하며, deprecated 지표는 무엇인가?
4. 우리 5동시·32k 워크로드에서 **어떤 지표를 계약으로 고정**해야 하는가?

## 2. 방법

- `vllm/v1/metrics/stats.py`의 `RequestStateStats`, `FinishedRequestStats`, `PrefixCacheStats`를 읽고 필드 의미를 확인했다.
- `vllm/v1/metrics/loggers.py`에서 Prometheus metric 이름과 histogram bucket을 확인했다.
- `docs/design/metrics.md`에서 interval 정의와 수집 위치(EngineCore vs frontend)를 대조했다.
- 기존 기준선 `docs/perf-baseline-2026-11-30.md`의 수치를 같은 정의에 매핑했다.

## 3. 근거

### 3.1 이벤트 타임스탬프

`RequestStateStats`는 다음 시각을 기록한다 [S1].

- `arrival_time`: 엔진 frontend가 요청을 받은 wall-clock 시각
- `queued_ts`: EngineCore가 요청을 큐에 넣은 monotonic 시각
- `scheduled_ts`: 처음 스케줄된 monotonic 시각
- `first_token_ts`: 첫 토큰이 생성된 monotonic 시각
- `last_token_ts`: 마지막 토큰이 생성된 monotonic 시각

### 3.2 구간 정의

`FinishedRequestStats`는 다음 구간을 계산한다 [S1].

| 지표 | 정의 | 코드 |
|---|---|---|
| queue time | `scheduled_ts - queued_ts` | WAITING 단계 |
| prefill time | `first_token_ts - scheduled_ts` | SCHEDULED → 첫 NEW_TOKEN |
| decode time | `last_token_ts - first_token_ts` | 첫 NEW_TOKEN → 마지막 NEW_TOKEN |
| inference time | `last_token_ts - scheduled_ts` | SCHEDULED → 마지막 NEW_TOKEN |
| mean TPOT | `decode_time / (num_generation_tokens - 1)` | prefill 토큰 제외 |

문서도 같은 정의를 쓴다 [S2].

```text
- Queue interval - between `QUEUED` and most recent `SCHEDULED`.
- Prefill interval - between most recent `SCHEDULED` and the subsequent first `NEW_TOKENS`.
- Decode interval - between first ... and last `NEW_TOKENS`.
- Inference interval - between most recent `SCHEDULED` and last `NEW_TOKENS`.
- Inter-token interval - between successive `NEW_TOKENS`.
```

preemption이 있으면 구간에 포함된다. decode 중 preemption은 ITL/decode/inference에, prefill 중 preemption은 TTFT/prefill에 영향을 준다 [S2].

### 3.3 TTFT

TTFT는 **frontend가 요청을 받은 `arrival_time`에서 첫 토큰까지**다 [S2]. 따라서 queue time + prefill time + frontend 처리 시간이 모두 포함된다. 반면 `prefill_time`은 `scheduled_ts`부터라서 queue time을 포함하지 않는다 [S1]. 두 값을 혼동하면 "prefill이 느리다"와 "queue가 길다"를 구분하지 못한다.

### 3.4 ITL (Inter-Token Latency)

`IterationStats.update_from_output()`은 prefill이 아닌 출력에서 `itl = engine_core_timestamp - req_stats.last_token_ts`를 계산해 `inter_token_latencies_iter`에 넣는다 [S3]. 즉 **연속 NEW_TOKEN 사이의 간격**이다 [S2]. `mean_time_per_output_token`은 decode 전체를 (출력 토큰 수 - 1)로 나눈 평균이라, 꼬리 지연을 보려면 ITL histogram의 p95/p99를 봐야 한다 [S1], [S3].

### 3.5 KV cache usage

`BlockPool.get_usage()`는 `1.0 - free_blocks / (num_gpu_blocks - 1)`이다. null block 1개를 제외한다 [S4]. Prometheus 이름은 `vllm:kv_cache_usage_perc`이고, 1.0이 100%다 [S5]. `vllm:gpu_cache_usage_perc`는 deprecated이며 `--show-hidden-metrics-for-version=0.10`으로만 노출된다 [S5].

**주의**: 이 값은 "GPU VRAM free"가 아니라 **KV 블록 풀의 사용률**이다. 기준선에서 `VRAM free 282MiB`와 `VRAM used 15769MiB`가 동시에 성립한 것도 (`docs/perf-baseline-2026-11-30.md:34-35`) KV 예약과 다른 할당이 섞여 있기 때문이다. 두 지표를 같은 것으로 쓰면 안 된다.

### 3.6 Prefix cache 지표

`PrefixCacheStats` [S6]:

- `requests`: 이번 구간의 요청 수
- `queries`: 캐시에서 조회한 **토큰 수**. 코드는 `queries += request.num_tokens` [S6], [S7]
- `hits`: 적중한 **토큰 수**. 코드는 `hits += num_new_computed_tokens` [S6], [S7]

Prometheus counter는 `vllm:prefix_cache_queries`, `vllm:prefix_cache_hits`다 [S5]. 로그의 hit rate는 최근 1k KV-cache block query 구간이다 [S2]. PromQL은 `rate(hits[5m]) / rate(queries[5m])`처럼 사용자가 구간을 고른다 [S2].

`queries`가 전체 프롬프트 토큰인데 `hits`는 `num_tokens - 1` 상한과 full-block 정렬을 받으므로 [S7], hit rate는 구조적으로 100%에 닿지 않는다. **절대 hit 토큰 수**와 TTFT를 함께 봐야 한다.

### 3.7 Prometheus 이름과 deprecated

| 용도 | 사용할 이름 | 비고 |
|---|---|---|
| TTFT | `vllm:time_to_first_token_seconds` | histogram [S5] |
| ITL | `vllm:inter_token_latency_seconds` | histogram [S5] |
| 구 TPOT | `vllm:time_per_output_token_seconds` | deprecated, `inter_token_latency`로 대체 [S5] |
| queue | `vllm:request_queue_time_seconds` | histogram [S5] |
| prefill | `vllm:request_prefill_time_seconds` | histogram [S5] |
| decode | `vllm:request_decode_time_seconds` | histogram [S5] |
| inference | `vllm:request_inference_time_seconds` | histogram [S5] |
| e2e | `vllm:e2e_request_latency_seconds` | histogram [S5] |
| KV 사용률 | `vllm:kv_cache_usage_perc` | gauge [S5] |
| prefix query/hit | `vllm:prefix_cache_queries` / `vllm:prefix_cache_hits` | counter [S5] |
| running/waiting | `vllm:num_requests_running` / `vllm:num_requests_waiting` | gauge [S5] |

### 3.8 기존 기준선과의 매핑

- 5×24k 스트림 최저 32.82 tok/s, ITL p95 27.44ms (`docs/perf-baseline-2026-11-30.md:29-30`) → ITL은 `vllm:inter_token_latency_seconds`의 p95로 재현 가능하다 [S5].
- 단일 512/256 TTFT p95 230.56ms (`docs/perf-baseline-2026-11-30.md:31`) → TTFT는 `vllm:time_to_first_token_seconds`의 p95 [S5]. 이 값은 queue+prefill+frontend를 포함한다 [S2].
- VRAM free 282MiB (`docs/perf-baseline-2026-11-30.md:34`) → `vllm:kv_cache_usage_perc`와 직접 비교할 수 없다 [S4]. 별도 `nvidia-smi`/NVML 지표다.
- prefix 캐시 콜드/웜 TTFT 12배 (`docs/perf-baseline-2026-11-30.md:65`) → `vllm:prefix_cache_hits` 증가와 TTFT 하락을 같이 봐야 한다 [S6].

## 4. 우리 환경 적용

### 4.1 지표 계약 (5동시·32k)

| 계층 | 지표 | 목적 |
|---|---|---|
| 서버 | `vllm:num_requests_running`, `vllm:num_requests_waiting` | 5 slots 포화/대기 확인 |
| 서버 | `vllm:kv_cache_usage_perc` | KV 블록 풀 사용률 (VRAM free와 별개) |
| 서버 | `vllm:prefix_cache_queries`, `vllm:prefix_cache_hits` | APC 적중 절대량 |
| 요청 | `vllm:time_to_first_token_seconds` p95 | 체감 첫 토큰 |
| 요청 | `vllm:inter_token_latency_seconds` p95 | 스트림 부드러움 |
| 요청 | `vllm:request_queue_time_seconds` | 5 slots 대기 |
| 요청 | `vllm:request_prefill_time_seconds` | 긴 프롬프트 비용 |
| 요청 | `vllm:request_decode_time_seconds` | 생성 비용 |
| 스트림 | 스트림별 tok/s 최저값 | 한 스트림이 굶는지 |

### 4.2 판정 규칙

1. **TTFT와 ITL을 분리한다.** TTFT는 queue+prefill, ITL은 decode다 [S1], [S2]. 하나의 "빠르다"로 합치지 않는다.
2. **콜드/웜을 분리한다.** prefix 캐시가 켜져 있으면 콜드 TTFT가 웜보다 훨씬 크다 (`docs/perf-baseline-2026-11-30.md:65`). 비교 표에는 캐시 상태를 반드시 적는다.
3. **p95를 쓴다.** 평균 TPOT는 꼬리를 숨긴다 [S1]. ITL histogram의 p95/p99를 본다 [S5].
4. **deprecated TPOT를 쓰지 않는다.** `vllm:time_per_output_token_seconds` 대신 `vllm:inter_token_latency_seconds`를 쓴다 [S5].
5. **KV 사용률과 VRAM free를 혼동하지 않는다.** 전자는 블록 풀, 후자는 디바이스 메모리다 [S4].
6. **prefix hit rate는 절대량과 함께 본다.** queries가 전체 토큰이라 비율이 낮게 보인다 [S6], [S7].

## 5. 한계

- **GPU 커널 시간을 직접 주지 않는다.** prefill/decode 구간은 이벤트 간 wall/monotonic 시간이지, 커널별 시간이 아니다 [S1], [S2].
- **TTFT는 frontend/네트워크 영향을 받는다.** `arrival_time`이 frontend 기준이기 때문이다 [S2]. 순수 엔진 지연은 `prefill_time`과 `queue_time`을 봐야 한다 [S1].
- **queue time은 스케줄러 큐만 센다.** API gateway/LiteLLM 대기나 클라이언트 재시도는 포함되지 않는다 [S1].
- **prefix hit rate의 분모가 전체 토큰이다.** full-block/마지막 토큰 제한 때문에 100%가 불가능하다 [S7].
- **로그 hit rate는 최근 1k query 창이다.** 장기 추세는 Prometheus counter의 rate로 계산해야 한다 [S2].
- **프로세스 간 monotonic 시각 비교 불가.** 문서가 명시한다 [S2]. frontend와 EngineCore의 시각을 직접 빼면 안 된다.
- **KV usage gauge는 순간값이다.** 10초 유휴 후 한 번 읽은 값으로 예약분과 누수를 구분할 수 없다 (`docs/perf-baseline-2026-11-30.md:59`).

## 6. 반증

- **반증 1**: TTFT p95는 좋아졌는데 `request_queue_time_seconds`와 `request_prefill_time_seconds`가 그대로다. → TTFT 개선이 엔진 밖(frontend/네트워크/캐시)에서 왔거나 측정 창이 다르다 [S2].
- **반증 2**: ITL p95는 그대로인데 집계 tok/s가 떨어졌다. → 스트림 수/분배/배치가 달라진 것이지 ITL 자체 문제가 아닐 수 있다 [S3].
- **반증 3**: `prefix_cache_hits`는 늘었는데 TTFT가 그대로다. → prefill이 병목이 아니거나, queue time이 지배적이다 [S1], [S2].
- **반증 4**: `kv_cache_usage_perc`는 낮은데 VRAM free도 낮다. → KV 외 할당(모델 가중치, activation, workspace)이 지배적이다 [S4]. KV 지표만으로 VRAM을 판정하면 안 된다.
- **반증 5**: 로그 hit rate와 Prometheus rate가 다르다. → 로그는 최근 1k query 창, Prometheus는 사용자가 고른 rate 구간이다 [S2]. 같은 창으로 맞춰야 한다.

## 7. 결정 영향

1. **성능 보고서의 최소 지표 집합을 고정한다.** TTFT p95, ITL p95, queue p95, prefill p95, decode p95, 스트림별 최저 tok/s, `kv_cache_usage_perc`, `prefix_cache_hits`를 함께 적는다 [S5].
2. **"TTFT 개선"과 "prefill 개선"을 분리해 판정한다.** 전자는 queue를 포함하고 후자는 포함하지 않는다 [S1], [S2].
3. **APC 판정은 hits 절대량 + TTFT로 한다.** hit rate 단독 판정은 구조적으로 왜곡된다 [S7].
4. **KV fp8/백엔드 실험은 `kv_cache_usage_perc`와 VRAM free를 분리해 평가한다.** KV dtype이 바뀌면 블록 풀 사용률과 디바이스 메모리가 다르게 움직인다 [S4].
5. **기존 기준선과 비교할 때 백엔드·캐시 상태를 명시한다.** 기준선은 백엔드를 명시하지 않았고 (`docs/perf-baseline-2026-11-30.md:5-7`), 캐시 상태가 TTFT를 12배 바꿨다 (`:65`). 이 두 변수를 통제하지 않으면 지표 비교가 성립하지 않는다.

## 출처

- [S1] `vllm/v1/metrics/stats.py` — `RequestStateStats`, `FinishedRequestStats`의 timestamp/interval. 스냅샷 `S-quant-backends-metrics.md` §S20–S21.
- [S2] `docs/design/metrics.md` — interval 정의, TTFT는 `arrival_time` 기준, 1k query 창, monotonic 주의. §S22.
- [S3] `vllm/v1/metrics/stats.py` — `IterationStats.update_from_output()`의 `itl = engine_core_timestamp - req_stats.last_token_ts`. §S19–S21.
- [S4] `vllm/v1/core/block_pool.py:393-404` — `get_usage()`가 `1 - free/(num_gpu_blocks-1)`. 스냅샷 `vllm__v1__core__block_pool.py`.
- [S5] `vllm/v1/metrics/loggers.py` — Prometheus 이름, deprecated `time_per_output_token`, histogram. §S23.
- [S6] `vllm/v1/metrics/stats.py` — `PrefixCacheStats`의 `requests/queries/hits`. §S19.
- [S7] `vllm/v1/core/kv_cache_manager.py:180-189` — `max_cache_hit_length = num_tokens - 1`, `queries += num_tokens`, `hits += num_new_computed_tokens`.
- 기존 측정: `docs/perf-baseline-2026-11-30.md:5-7`, `:29-35`, `:59`, `:65`.
