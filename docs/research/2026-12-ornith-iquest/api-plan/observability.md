# 관측 계획 — TTFT·ITL·tok/s·VRAM·KV·queue·preempt·tool_calls

- 작성: 2026-12-04 (task w5, wave 1, profile write)
- 범위: baseline / Ornith / IQuest 실험에서 성능·용량·tool API를 같은 방식으로 수집하고 판정하는 관측 계약.
- 전제: vLLM v0.11.0의 이벤트 정의와 Prometheus 이름을 기준으로 한다. 실험은 GPU 직렬 큐로 1개씩 실행한다.
- 표기: `[파일:줄]`=저장소 문서, `[URL]`=1차 문서, `[CMD]`=이 턴의 읽기 전용 명령 출력, `계산`=산술, `미확인`=근거 없음.

---

## 1. 관측 4계층

| 계층 | 무엇을 보나 | 도구 | 원자료 |
|---|---|---|---|
| L1 클라이언트 | 요청 시작/첫 토큰/마지막 토큰, chunk 간격, HTTP status, finish_reason | Python 표준 라이브러리 스크립트 | `stream.jsonl`, `metrics.json` |
| L2 엔진 HTTP | `/metrics`의 히스토그램/게이지 | Prometheus scrape 또는 직접 GET | `prometheus.json`(선택) |
| L3 GPU | VRAM used/free, util, temp, power, clock, throttle | `nvidia-smi` 1Hz 루프 | `nvidia-smi.csv` |
| L4 로그 | 기동 인자, KV cache 크기, preempt, 에러 | `docker logs` | `vllm.log` |

**원칙:** L1과 L2를 섞어 하나의 "TTFT"로 만들지 않는다. L1 TTFT는 queue+prefill+frontend를 포함하고, L2 `prefill_time`은 queue를 포함하지 않는다 `[파일 docs/research/2026-12-bottleneck/B-metrics.md:60]`.

---

## 2. 이벤트와 구간 정의

`RequestStateStats` 기준 `[파일 B-metrics.md:26-32]`:

| 이름 | 의미 |
|---|---|
| `arrival_time` | frontend가 요청을 받은 wall-clock |
| `queued_ts` | EngineCore 큐 삽입 monotonic |
| `scheduled_ts` | 처음 스케줄된 monotonic |
| `first_token_ts` | 첫 토큰 생성 monotonic |
| `last_token_ts` | 마지막 토큰 생성 monotonic |

| 구간 | 정의 | 포함 |
|---|---|---|
| queue | `scheduled_ts - queued_ts` | 스케줄러 대기 |
| prefill | `first_token_ts - scheduled_ts` | prefill 연산 |
| decode | `last_token_ts - first_token_ts` | 생성 |
| inference | `last_token_ts - scheduled_ts` | prefill+decode |
| TTFT | `first_token_ts - arrival_time` | queue+prefill+frontend |
| ITL | 연속 `NEW_TOKEN` 사이 간격 | decode |

근거: `[파일 B-metrics.md:38-44,60,64]`. preemption은 구간에 포함된다 `[파일 B-metrics.md:56]`.

**해석 규칙:**

- TTFT가 느린데 `request_queue_time_seconds`가 크면 → 슬롯/백프레셔 문제.
- TTFT가 느린데 `request_prefill_time_seconds`가 크면 → 긴 프롬프트/prefill 연산 문제.
- ITL p95가 크면 → decode/배치/preemption 문제.
- `kv_cache_usage_perc`가 높은데 free도 낮으면 → KV 외 할당(가중치/activation/workspace) 또는 예약.

---

## 3. Prometheus 지표 이름

vLLM v0.11.0 기준 `[파일 B-metrics.md:84-99]`:

| 용도 | 이름 | 타입 | 비고 |
|---|---|---|---|
| TTFT | `vllm:time_to_first_token_seconds` | histogram | queue+prefill 포함 |
| ITL | `vllm:inter_token_latency_seconds` | histogram | 구 `time_per_output_token` 대체 |
| 구 TPOT | `vllm:time_per_output_token_seconds` | histogram | deprecated, 쓰지 않음 |
| queue | `vllm:request_queue_time_seconds` | histogram | 스케줄러 큐만 |
| prefill | `vllm:request_prefill_time_seconds` | histogram | |
| decode | `vllm:request_decode_time_seconds` | histogram | |
| inference | `vllm:request_inference_time_seconds` | histogram | |
| e2e | `vllm:e2e_request_latency_seconds` | histogram | |
| KV 사용률 | `vllm:kv_cache_usage_perc` | gauge | 블록 풀 사용률, VRAM free 아님 |
| prefix query/hit | `vllm:prefix_cache_queries` / `vllm:prefix_cache_hits` | counter | 토큰 수 기준 |
| running/waiting | `vllm:num_requests_running` / `vllm:num_requests_waiting` | gauge | 슬롯 포화/대기 |

`vllm:gpu_cache_usage_perc`는 deprecated이며 `--show-hidden-metrics-for-version=0.10`으로만 노출된다 `[파일 B-metrics.md:68]`.

---

## 4. 파생 지표와 계산

### 4.1 요청별

| 지표 | 계산 | 단위 |
|---|---|---|
| `ttft_ms` | `first_token_time - request_start` | ms |
| `e2e_ms` | `last_token_time - request_start` | ms |
| `itl_ms[]` | 연속 token chunk 도착 시각 차이 | ms |
| `tok_per_s` | `output_tokens / (last_token_time - request_start)` | tok/s (TTFT 포함) |
| `decode_tok_per_s` | `(output_tokens - 1) / (last_token_time - first_token_time)` | tok/s (decode만) |
| `ok` | HTTP 200 + `choices` 비어 있지 않음 | bool |

### 4.2 집계

| 지표 | 계산 | 비고 |
|---|---|---|
| `success_rate` | `success / streams` | 재시도 성공은 실패로 셈 |
| `ttft_ms_p50/p95` | 요청별 TTFT 분포 | run 단위 |
| `itl_ms_p50/p95` | 모든 ITL 표본 분포 | run 단위 |
| `tok_per_s_stream_min/max` | 스트림별 tok/s의 min/max | 최저 스트림이 중요 |
| `tok_per_s_total` | 전체 출력 토큰 / (가장 늦은 end − 가장 이른 start) | 집계 처리량 |
| `vram_free_min_mib` | `nvidia-smi` free의 최소 | 부하 중/종료 후 분리 |
| `vram_used_peak_mib` | `nvidia-smi` used의 최대 | |
| `kv_peak` | `max(vllm:kv_cache_usage_perc)` | 0~1 |
| `queue_ms_p95` | `vllm:request_queue_time_seconds` p95 | |
| `preempt_count` | 로그의 preempt 횟수 | steady state 0 목표 |
| `finish_reason_counts` | `stop/length/tool_calls` 빈도 | tool 셀은 `tool_calls` |

기존 스크립트 `measure_5stream.py`는 `ttft_ms`, `itl_p50_ms`, `itl_p95_ms`, `tok_per_s`를 요청별로, `success`, `failed`, `ttft_ms_p50/p95`, `itl_ms_p50/p95`, `tok_per_s_stream_min/max`, `tok_per_s_total`을 요약으로 낸다 `[파일 infra/scripts/measure_5stream.py:294-345]`. 이 실험은 같은 필드명을 유지하되 `queue/preempt/kv/vram/tool`을 추가한다.

---

## 5. 수집 주기와 방법

| 소스 | 주기 | 방법 | 이유 |
|---|---|---|---|
| 클라이언트 요청 | 요청마다 | `stream.jsonl` 1줄 = chunk 1개 | 스트림 경계·finish_reason 보존 |
| `nvidia-smi` | 1 Hz | 백그라운드 CSV 루프 | 15초 scrape가 놓치는 peak 포착 |
| Prometheus | 5–15초 | 기존 scrape 또는 실험용 scrape | 장기 추세 |
| vLLM 로그 | 연속 | `docker logs -f`를 파일로 | preempt/기동 인자/KV 크기 |
| `/health`, `/v1/models` | 전이마다 | curl | 상태 확인 |

`nvidia-smi` 1Hz 루프 예:

```bat
:loop
nvidia-smi --query-gpu=timestamp,index,name,memory.total,memory.used,memory.free,utilization.gpu,temperature.gpu,power.draw,clocks.sm,clocks_throttle_reasons.active --format=csv,noheader >> nvidia-smi.csv
timeout /t 1 /nobreak >nul
goto loop
```

- `timestamp`는 ISO8601 UTC로 통일한다.
- 루프는 run 시작 전에 띄우고 run 종료 후 중지한다. 중지 신호는 별도 파일(`stop.flag`)로 남긴다.
- CSV 헤더를 반드시 먼저 쓴다(스키마는 evidence-schema.md).

---

## 6. PromQL

```promql
# TTFT p95 (5m)
histogram_quantile(0.95, sum(rate(vllm:time_to_first_token_seconds_bucket[5m])) by (le))

# ITL p95 (5m)
histogram_quantile(0.95, sum(rate(vllm:inter_token_latency_seconds_bucket[5m])) by (le))

# queue p95 (5m)
histogram_quantile(0.95, sum(rate(vllm:request_queue_time_seconds_bucket[5m])) by (le))

# KV peak (10m)
max_over_time(vllm:kv_cache_usage_perc[10m])

# waiting/running
vllm:num_requests_waiting
vllm:num_requests_running

# prefix hit rate (참고용, 절대량과 함께)
rate(vllm:prefix_cache_hits[5m]) / rate(vllm:prefix_cache_queries[5m])
```

- `prefix_cache` 비율은 분모가 전체 프롬프트 토큰이라 구조적으로 100%에 닿지 않는다 `[파일 B-metrics.md:82]`. **hits 절대량 + TTFT**를 함께 본다.
- `kv_cache_usage_perc`는 순간값이다. 10초 유휴 후 한 번 읽은 값으로 예약/누수를 구분할 수 없다 `[파일 B-metrics.md:140]`.

---

## 7. Tool API 관측

성능 셀과 별도로 tool 셀에서 아래를 기록한다.

| 지표 | 정의 | 기대 |
|---|---|---|
| `tool_calls_count` | 응답 `message.tool_calls` 또는 stream 누적 개수 | ≥1 (P4/P5) |
| `tool_args_valid` | `function.arguments`가 `json.loads` 성공 | true |
| `finish_reason` | `tool_calls`/`stop`/`length` | tool 호출 시 `tool_calls` |
| `stream_finish_reason_present` | 마지막 chunk에 `finish_reason` 존재 | true |
| `reasoning_content_present` | Ornith에서 `reasoning_content` 존재 | true (Ornith) |
| `parser_error` | 서버 로그의 parser 예외/경고 | 0 |
| `tool_role_roundtrip` | `tool` 메시지 전송 후 200 | true |

- opencode는 `finish_reason` 없는 스트림을 오류로 본다 `[파일 docs/research/2026-12-bottleneck/C-compat.md:58]`.
- vLLM은 `parallel_tool_calls`를 무시한다 `[URL vLLM server]`. `tool_calls_count`가 1을 넘는지는 모델/파서에 달려 있으므로 "병렬 보장"으로 해석하지 않는다.
- `tool_calls`가 0이고 `content`에 `<tool_call>` 원문이 있으면 **parser/template 불일치**다. 성능 문제가 아니다.

---

## 8. 로그에서 반드시 남길 줄

| 패턴 | 이유 |
|---|---|
| `GPU KV cache size` | 실제 KV 풀 크기. hybrid 모델은 계산 불가 |
| `Maximum concurrency` | 엔진이 계산한 동시성 |
| `preempt` / `Preemption` | 용량 초과 신호 |
| `OutOfMemory` / `CUDA out of memory` | 즉시 중단 |
| `--model`, `--max-model-len`, `--max-num-seqs`, `--gpu-memory-utilization` | 기동 조건 재구성 |
| `tool-call-parser`, `reasoning-parser` | parser 조건 |
| `chat template` 경고 | template 불일치 |
| `EngineCore` 오류 | 엔진 장애 |

기동 인자는 `vllm.log` 첫 100줄에 남는다. run마다 `docker inspect`의 `Config.Cmd`도 `command.json`에 기록한다.

---

## 9. 알림·중단 연동

| 조건 | 관측 | 조치 |
|---|---|---|
| free <512MiB | `nvidia-smi` | 셀 중단(A3/A10) |
| TTFT p95 >25,000ms | L1/L2 | 1회차 중단(A5) |
| ITL p95 >50ms | L1/L2 | 1회차 중단(A6) |
| preempt >0 steady | 로그/Prometheus | 중단(A7) |
| GPU temp >85°C | `nvidia-smi` | 중단(A8) |
| 5xx/연결 오류 | L1 | 중단(A9) |
| parser error >0 | 로그 | tool 셀 무효 |

중단 사유 코드는 `experiment-plan.md` §7과 동일하다.

---

## 10. 함정

1. **TTFT와 prefill을 혼동** — TTFT는 queue+prefill+frontend다 `[파일 B-metrics.md:60]`.
2. **KV 사용률과 VRAM free를 혼동** — 전자는 블록 풀, 후자는 디바이스 메모리다 `[파일 B-metrics.md:68]`.
3. **콜드/웜 혼합** — prefix cache가 TTFT를 12배 바꾼다 `[파일 docs/perf-baseline-2026-11-30.md:67]`. 비교 표에 캐시 상태를 적는다.
4. **평균 TPOT** — 꼬리를 숨긴다. ITL histogram p95를 본다 `[파일 B-metrics.md:64]`.
5. **15초 scrape** — 5초짜리 peak를 놓친다. 1Hz `nvidia-smi`와 `max_over_time`을 병행한다.
6. **`localhost` → `::1`** — 약 21초 지연이 붙는다 `[파일 infra/README.md:6]`. `127.0.0.1`을 쓴다.
7. **프로세스 간 monotonic 비교** — frontend와 EngineCore 시각을 직접 빼지 않는다 `[파일 B-metrics.md:139]`.
8. **queue time은 스케줄러 큐만** — LiteLLM/클라이언트 재시도 대기는 포함되지 않는다 `[파일 B-metrics.md:136]`.

---

## 11. 산출물

| 파일 | 내용 |
|---|---|
| `metrics.json` | 요청별 + 집계 + tool 지표 |
| `stream.jsonl` | chunk 원문(선택) |
| `nvidia-smi.csv` | 1Hz GPU 샘플 |
| `vllm.log` | 엔진 원문 |
| `prometheus.json` | PromQL 결과 스냅샷(선택) |
| `summary.md` | 표·판정·사유 코드 |

스키마는 `docs/research/2026-12-ornith-iquest/api-plan/evidence-schema.md`를 따른다.

---

## 12. 출처

- `[파일]` `docs/research/2026-12-bottleneck/B-metrics.md:26-32,38-44,56,60,64,68,80,82,84-99,136,139,140`
- `[파일]` `docs/research/2026-12-bottleneck/C-compat.md:54,58`
- `[파일]` `docs/perf-baseline-2026-11-30.md:67`
- `[파일]` `infra/README.md:6,229-235`
- `[파일]` `infra/scripts/measure_5stream.py:294-345`
- `[URL]` vLLM v0.11.0 OpenAI-Compatible Server — https://docs.vllm.ai/en/v0.11.0/serving/openai_compatible_server.html (`parallel_tool_calls` 무시)
- `[CMD]` `nvidia-smi` — 2026-12-04 05:36 KST, RTX 5060 Ti, 16311/15496/555 MiB, driver 610.88, cc 12.0
