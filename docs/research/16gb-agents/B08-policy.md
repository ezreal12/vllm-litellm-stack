# B08 · 동시성과 스케줄링 정책 (16GB 단일 소비자 GPU · Windows)

작성일 2026-11-27 · 조사 범위: RTX 5060 Ti 16GB 1장에서 에이전트 3~8개를 동시에 돌릴 때의 동시성 상한, 큐 정책, 백프레셔, 턴 배칭, 슬롯 예약.

## 결정

1. **동시성 상한은 감이 아니라 KV 용량에서 역산한다.** `max_num_seqs` 는 선할당이 아니라 상한일 뿐이므로(S4), 상한을 `floor(KV 가용 바이트 ÷ (max_model_len × KV바이트/토큰))` 로 계산해 정하고 그 값을 설정한다. 이 카드·8B Q4·8K 컨텍스트 조합의 계산값은 **9** 다(근거 S1 절).
2. **큐 정책은 FCFS 를 기본으로 하고, 우선순위가 필요하면 기아 방지 장치를 따로 붙인다.** vLLM 의 priority 큐는 `(priority, arrival_time)` 정렬이고 aging 항이 없으므로, 상위 우선순위 트래픽이 계속 들어오면 하위 우선순위는 무기한 대기할 수 있다(S16, S5). 기아를 막는 실제 장치는 엔진에 이미 있는 `long_prefill_token_threshold`(공정 몫 하한) 같은 쿼터다(S13).
3. **백프레셔는 429 가 아니라 503 이며, 엔진이 아니라 API 서버 앞단에서 건다.** vLLM 은 `--max-num-queued-reqs` 초과 시 HTTP 503 을 반환하도록 설계됐고, 429 는 "클라이언트가 잘못한 경우" 라는 의미론 때문에 의도적으로 배제됐다(S1, S6). 대기 큐는 기본이 무제한이며 그 자체가 OOM 원인이 된다(S8).
4. **턴 배칭은 "청크 프리필 + continuous batching" 으로만 얻는다.** 여러 에이전트의 턴을 한 배치에 넣는 것 자체는 이미 기본 동작이고(iteration-level scheduling), 실제 이득은 배치 크기를 늘리는 메모리 효율에서 나온다. 문헌 값은 Orca 36.9×, vLLM 23×, 동일 지연에서 2~4× 다(S11, S12, S15).
5. **슬롯은 고정 예약하지 않는다.** llama.cpp 식 고정 슬롯은 `--ctx-size` 를 슬롯 수로 나누므로(S10) 16GB 에서는 슬롯당 컨텍스트가 급감한다. 컨텍스트를 크게 쓰는 에이전트에는 동적 할당(vLLM 방식)이 맞고, 고정 슬롯은 "세션 수가 적고 컨텍스트가 짧은" 경우로 한정한다.

## 근거

### S1. 동시성 상한 결정 규칙 — max_num_seqs, gpu_memory_utilization 근거

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| max_num_seqs 는 한 iteration 에 처리할 시퀀스 상한이며 기본값은 테스트 편의용이다 | default 128 | S2 | "DEFAULT_MAX_NUM_SEQS: ClassVar[int] = 128" | 2026-11-27 |
| max_num_batched_tokens 기본값도 테스트 편의용이다 | default 2,048 (batched DP 시 256) | S2 | "DEFAULT_MAX_NUM_BATCHED_TOKENS: ClassVar[int] = 2048" | 2026-11-27 |
| max_num_seqs 는 runner 크기와 CUDA graph 를 결정하고 동시에 기본 admission 상한이다 | — | S2 | "max_num_seqs sizes the model runner (per-request buffers and CUDA graph capture) and is also the default admission limit" | 2026-11-27 |
| admission 만 낮추는 별도 손잡이가 있다 | max_num_active_seqs ≤ max_num_seqs | S1 | "Setting this lowers only the number of requests that may occupy RUNNING" | 2026-11-27 |
| gpu_memory_utilization 은 인스턴스별 상한이며 확장형 KV 캐시 사용 시 기본 1.0, 아니면 0.92 다 | 1.0 / 0.92 | S1 | "If unspecified, 1.0 with the extensible KV cache (sized from measured memory) and 0.92 otherwise" | 2026-11-27 |
| 0.7 초과 값이 여유 메모리를 KV 밖으로 남기면 경고한다 | > 0.7 | S3 | "vLLM warns at startup when a value above 0.7 keeps free memory out of the KV cache" | 2026-11-27 |
| max_num_seqs 는 상한일 뿐 실제 동시성이 아니며 KV 로 동적 결정된다 | — | S4 | "`max_num_seqs` is an upper limit, not actual concurrency" | 2026-11-27 |
| 권장 범위는 128~256, 1~2 는 GPU 미활용, 2000+ 는 OOM 이다 | 128–256 / 1–2 / 2000+ | S4 | "Recommended: 128-256 for most workloads" | 2026-11-27 |
| 동시성은 KV 토큰 총량을 요청당 토큰으로 나눈 값으로 보고된다 | 643,232 토큰 ÷ 40,960 토큰/req = 15.70× | S1 | "GPU KV cache size: 643,232 tokens … Maximum concurrency for 40,960 tokens per request: 15.70x" | 2026-11-27 |
| preemption 이 잦으면 max_num_seqs 를 낮추는 것이 처방이다 | — | S3 | "Decrease max_num_seqs or max_num_batched_tokens" | 2026-11-27 |
| KV 압박 watermark 로 여유 블록 비율을 유지할 수 있다 | [0.0, 1.0), 기본 0.0(비활성) | S7 | "Fraction of total KV cache blocks to keep free (the watermark) … 0.0 (the default) disables the watermark" | 2026-11-27 |

**16GB 카드용 상한 계산 (입력값과 출력값).**

- 입력: 총 VRAM 16,311 MiB, 유휴 free 15,004 MiB(S-M1). 8B Q4_K_M 가중치 ≈ 4.9 GB = 4,700 MiB(양자화 크기 가정, 미해결 U2). CUDA context 0.7 GB + CUDA graph 0.25 GB = 950 MiB(S8 계열 실측).
- KV 가용 = 15,004 − 4,700 − 950 = **9,354 MiB** (가정: 가중치 4,700 MiB + 여유 950 MiB 에서 나온 가정값이며 엔진 로그로 확인한 실측 KV 가용량이 아니다). 바이트 환산: 9,354 × 1,048,576 B = **9,808,379,904 B** (9.81×10^9 B).
- 8B FP16 KV = 2 × 32 layer × 8 KV head × 128 head_dim × 2 B = **131,072 B/token = 128 KiB/token**(B07 계산, S2 의 70B 328 KB/token 과 같은 식으로 검산됨).
- **max_num_seqs 상한 = 9,808,379,904 B ÷ (8,192 토큰 × 131,072 B) = 9,808,379,904 ÷ 1,073,741,824 = 9.13 → 9.**
- 컨텍스트별: 4,096 토큰이면 18.3 → **18**, 32,768 토큰이면 2.28 → **2**.
- 검증: 이 계산 방식은 vLLM 기동 로그의 `15.70×`(= 643,232 ÷ 40,960)와 동일한 산식이다. 즉 공식 로그가 쓰는 나눗셈을 그대로 재현한 값이다.
- `gpu_memory_utilization` 은 이 카드에서 **0.95 내외**(15,004/16,311 = 0.92, 여기에 여유 0.03)로 두고, 위 계산의 KV 가용량과 로그의 `Available KV cache memory` 값이 일치하는지 대조한다. 0.7 초과 시 경고가 뜨는 것은 정상이며(S3), 이는 "여유를 KV 로 넣으라"는 의미다.

### S2. 큐 정책 — FIFO vs 우선순위 vs 공정 분배, 기아(starvation)

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| 두 정책이 있고 기본은 FCFS 다 | FCFS(기본) / priority | S5 | "FCFS (default): requests are scheduled first-come, first-served" | 2026-11-27 |
| FCFS 에서 KV 고갈 시 마지막에 승인된 실행 요청이 preempt 된다 | — | S5 | "the last-admitted running request is preempted" | 2026-11-27 |
| priority 모드는 작은 값이 먼저이고 동률은 도착 시각으로 깬다 | (priority, arrival_time) | S16 | "requests with a smaller value of `priority` are processed first" | 2026-11-27 |
| preempt 된 요청은 FCFS 에서 큐 맨 앞으로 되돌아간다 | front of queue | S5 | "Under FCFS it goes to the front of the queue" | 2026-11-27 |
| priority 모드에서 preempt 된 요청은 (priority, arrival_time) 으로 재삽입된다 | — | S5 | "under Priority it is reinserted by `(priority, arrival_time)`" | 2026-11-27 |
| 긴 프리필이 다른 요청을 굶기지 못하도록 토큰 예산 상한을 둔다 | long_prefill_token_threshold | S13 | "`long_prefill_token_threshold` exists to stop a long prefill from starving other requests of the token budget" | 2026-11-27 |
| 그 상한은 공정 몫 아래로는 내려가지 않는다 | floor = input_budget // num_eligible_reqs | S13 | "Floor the cap at a fair share of the input budget so it never cuts a request below max_num_batched_tokens / num requests" | 2026-11-27 |
| 구현이 FCFS 를 엄격히 따르지 않는 지점이 코드에 명시돼 있다 | — | S13 | "we do not strictly follow the FCFS scheduling policy and allow the lower-priority requests to be scheduled" | 2026-11-27 |
| 대기 큐가 무제한이면 과부하 시 길이가 무한히 늘어 OOM 이 된다 | unbounded deque | S8 | "the queue length may grow indefinitely if users do not actively cancel their requests" | 2026-11-27 |

정책별 판정(16GB·에이전트 6개):

- **FCFS**: 지연 편차는 크지만(긴 턴 하나가 뒤를 막음) 구현 리스크가 가장 낮다. preempt 된 요청이 맨 앞으로 복귀하므로(S5, S16) "한 번 시작한 요청이 굶는" 문제는 없다. 에이전트 6개 규모에서는 이것으로 충분하다.
- **priority**: 상위 우선순위(대화형 사용자)를 하위(배치 요약)보다 먼저 처리할 때 유효하다. 그러나 정렬 키에 aging 이 없어(S16) 하위 우선순위가 언제 처리될지 보장이 없다. 상위 트래픽이 포화 상태로 계속 들어오면 하위는 무기한 대기한다. 이론적 기아이며 실측 대기시간 분포는 이 보고서에서 측정하지 않았다(미해결 U3).
- **공정 분배**: vLLM 은 정책 이름으로 제공하지 않고, `long_prefill_token_threshold` 의 공정 몫 하한(S13)과 `watermark`(S7) 같은 쿼터 장치로 근사한다. 에이전트별 동등 분배가 필요하면 앞단 프록시에서 테넌트별 동시 요청 수를 제한하는 방식이 현실적이다.

### S3. 백프레셔 — 429/대기/저하 응답 설계

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| 큐 상한 초과 시 503 을 반환해 LB·SDK 가 다른 인스턴스로 재시도하게 한다 | HTTP 503 | S1 | "When the limit is reached, new requests are rejected with HTTP 503 so the client can retry on another instance" | 2026-11-27 |
| 503 은 서버 과부하, 429 는 클라이언트 오작동이라는 의미 구분이 설계 근거다 | 503 vs 429 | S6 | "429 (Too Many Requests) implies the client is misbehaving. 503 (Service Unavailable) correctly signals server-side overload" | 2026-11-27 |
| 두 상한은 기본 비활성이다 | default None | S6 | "**Both default to None (disabled).**" | 2026-11-27 |
| 큐 상한은 DP 랭크별이 아니라 API 서버 전역으로 집계된다 | ≈ data_parallel_size × max_num_seqs + 대기깊이 | S7 | "Size it as roughly `data_parallel_size * max_num_seqs` plus the desired queue depth" | 2026-11-27 |
| 별도로 프리필 토큰 총량 상한(TTFT QoS)이 있다 | max_num_queued_tokens | S1 | "`max_num_queued_tokens`: TTFT QoS — cap on the total prompt tokens of requests still in prefill" | 2026-11-27 |
| 토큰 상한은 목표 TTFT × 프리필 처리량으로 산정한다 | target_TTFT × prefill_throughput | S6 | "by setting it to approximately target_TTFT * prefill_throughput" | 2026-11-27 |
| 이 상한은 보수적으로 과대평가되어 목표보다 일찍 거절한다 | — | S6 | "The overestimation is conservative — earlier rejection, preserving TTFT targets" | 2026-11-27 |
| admission 검사는 토큰화·IPC 이전에 수행돼 낭비를 막는다 | — | S6 | "Admission control runs in AsyncLLM.add_request before tokenization and before IPC to EngineCore" | 2026-11-27 |
| llama.cpp 는 빈 슬롯이 없을 때 503 을 반환하는 조회 옵션을 제공한다 | `?fail_on_no_slot=1` | S9 | "this endpoint will respond with status code 503 if there is no available slots" | 2026-11-27 |
| 엔진이 죽으면 503 이 아니라 요청별 500 이 되고 health 만 503 이다 | 500 / 503 | S14 | "all subsequent requests return HTTP 500 and `/health` returns 503" | 2026-11-27 |

**16GB·에이전트 6개 설정안(숫자 명시).**

- 목표 TTFT = 2,000 ms, 8B Q4 프리필 처리량을 **1,500 tokens/s** 로 가정하면(가정: 보수적으로 잡은 1,500 tok/s 이며 이 카드의 실측 프리필 처리량이 아니다) `max_num_queued_tokens ≈ 2.0 s × 1,500 = 3,000 토큰`. 이 값은 미해결 U1 의 프리필 실측으로 교체해야 한다.
- `max_num_seqs = 9`(S1 계산), 단일 GPU(DP=1)이므로 `max_num_queued_reqs ≈ 9 + 3 = 12`. 6번째 요청은 큐에 들어가고, 13번째부터 503 이 된다.
- 6개만 허용하려면 `max_num_queued_reqs 6` 으로 조인다. 이 경우 6번째 동시 요청 자체가 503 이 되어 "대기 후 성공" 대신 "즉시 실패" 를 선택하는 셈이다. 에이전트 오케스트레이터가 재시도를 갖고 있으면 이쪽이 낫다. 재시도가 없으면 대기가 낫다.
- 저하 응답 설계: 503 을 받은 에이전트는 ① 짧은 컨텍스트로 재시도 ② 다른 모델(소형)로 폴백 ③ 턴을 다음 라운드로 미루기 중 하나를 골라야 한다. 503 본문만 보고 재시도하는 클라이언트는 같은 과부하를 반복한다.

### S4. 턴 단위 배칭 — 여러 에이전트 턴을 묶어 배치 효율 올리기

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| iteration 단위 스케줄링이 continuous batching 의 핵심이다 | — | S11 | "we propose iteration-level scheduling, a new scheduling mechanism that schedules execution at the granularity of iteration" | 2026-11-27 |
| Orca 는 동일 지연에서 36.9× 처리량을 보고했다 | 36.9× (GPT-3 175B) | S11 | "36:9× throughput improvement at the same level of latency" | 2026-11-27 |
| vLLM 은 continuous batching + PagedAttention 으로 최대 23× 를 보고했다 | 23× | S12 | "Up to 23x throughput improvement using continuous batching" | 2026-11-27 |
| 순수 continuous batching 만으로는 naive 대비 8× 다 | 8× | S12 | "8x throughput over naive batching by using continuous batching" | 2026-11-27 |
| vLLM 은 FasterTransformer 대비 동일 지연에서 2~4× 다 | 2–4× | S15 | "vLLM then reported 2 to 4× higher throughput than FasterTransformer and Orca at the same latency" | 2026-11-27 |
| 프리필과 디코드를 함께 배칭하려면 비율 하이퍼파라미터가 필요하다 | waiting_served_ratio | S12 | "Continuous batching frameworks currently manage this via hyperparameter: waiting_served_ratio" | 2026-11-27 |
| 배치가 커지면 스텝 시간이 늘어 토큰당 지연이 증가하므로 두 상한이 필요하다 | max_num_seqs, max_num_batched_tokens | S15 | "Engines therefore cap the number of concurrent sequences and the tokens processed per step" | 2026-11-27 |
| 디코드 스텝은 메모리 대역에 제한된다 | — | S15 | "a decode step reads all weights and each request's KV cache to produce one token per request, so it is usually limited by memory bandwidth" | 2026-11-27 |
| KV 압박 시 재계산이 스왑보다 V1 에서 기본이다 | RECOMPUTE | S3 | "In vLLM V1, the default preemption mode is `RECOMPUTE` rather than `SWAP`" | 2026-11-27 |

에이전트 턴 배칭 설계(수치):

- 배치 효율의 원천은 "턴 길이 분산" 이다. Anyscale 벤치마크에서 static batching 은 생성 길이 분산이 커질수록 81 tokens/s 까지 떨어졌고, continuous batching 계열은 같은 조건에서 2배 이상을 유지했다(S12).
- 16GB·8B·8K 컨텍스트에서 `max_num_seqs 9` 는 "동시 9턴" 이다. 에이전트 6개가 각 1턴씩 내면 6/9 로 GPU 를 33% 비워 둔다. 에이전트 6개 × 턴 1.5개(도구 호출 턴 + 응답 턴)를 겹치게 스케줄링하면 9를 채울 수 있다.
- 반대로 배치를 키우면 스텝 시간이 늘어 턴당 지연이 증가한다(S15). 목표가 "턴 완료 시간" 인지 "총 토큰 처리량" 인지에 따라 `max_num_batched_tokens` 를 조정해야 한다. 8K 컨텍스트에서 2,048 토큰 배치는 프롬프트 1개를 4조각으로 쪼개는 것을 의미하고, 이는 청크 프리필 지연을 4스텝으로 만든다.
- 실무 규칙: **프롬프트가 2,048 토큰을 넘으면 `max_num_batched_tokens` 를 프롬프트 길이의 약수 배수로 올려 청크 수를 줄인다.** 8,192 토큰 프롬프트에 2,048 배치면 4청크, 4,096 배치면 2청크다. 청크 수만큼 TTFT 가 늘어난다.

### S5. 슬롯 예약 — 고정 슬롯 vs 동적 할당

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| llama.cpp 는 `--parallel` 로 서버 슬롯 수를 고정한다 | -np N, 기본 -1(auto) | S9 | "number of server slots (default: -1, -1 = auto)" | 2026-11-27 |
| `--ctx-size` 는 슬롯 수로 나뉜다 | -c 4096 -np 4 → 슬롯당 1,024 토큰 | S10 | "when using `--parallel N`, the `--ctx-size` value is the total context divided among all slots" | 2026-11-27 |
| 실제 로그에서도 163,840 ÷ 6 = 27,306 으로 분할됐다 | n_ctx 163,840 → n_ctx_per_seq 27,306 | S10 | "llama_init_from_model: n_ctx_per_seq = 27306" | 2026-11-27 |
| 통합 KV 버퍼를 쓰면 동작이 달라진다 | --kv-unified (슬롯 auto 일 때 기본 활성) | S9 | "use single unified KV buffer shared across all sequences (default: enabled if number of slots is auto)" | 2026-11-27 |
| 슬롯당 컨텍스트 상한을 따로 줄 수 있다 | --kv-unified-per-slot N | S9 | "context limit per parallel slot (default: unset, behavior unchanged)" | 2026-11-27 |
| 요청을 특정 슬롯에 고정 배정할 수 있다 | id_slot, -1 이면 유휴 슬롯 | S9 | "`id_slot`: Assign the completion task to an specific slot. If is -1 the task will be assigned to a Idle slot" | 2026-11-27 |
| 빈 슬롯이 없으면 503 을 돌려주는 옵션이 있다 | fail_on_no_slot=1 → 503 | S9 | "will respond with status code 503 if there is no available slots" | 2026-11-27 |
| 슬롯 캐시를 파일로 저장·복원할 수 있고 파일이 수 GB 다 | 1,745 토큰 저장 시 14,309,796 B, save 49.865 ms / restore 42.937 ms | S9 | "\"n_saved\": 1745, \"n_written\": 14309796 … \"save_ms\": 49.865" | 2026-11-27 |
| 장기 세션 슬롯 파일은 1 GB 에서 4.4 GB 까지 커진다 | ~1 GB (짧은 세션) – 4.4 GB (100k 토큰) | S9 | "Slot files can be large — from ~1 GB for short sessions to ~4.4 GB for long conversations" | 2026-11-27 |
| vLLM 에는 슬롯 개념이 없고 KV 블록 동적 할당으로 대체된다 | max_num_seqs / max_num_active_seqs | S2 | "Maximum number of requests the scheduler admits into RUNNING" | 2026-11-27 |
| 요청별 우선순위 필드로 사실상 슬롯 우선권을 흉내낼 수 있다 | integer priority | S5 | "requests carry an integer `priority` field" | 2026-11-27 |

고정 vs 동적 판정(16GB, 8K 컨텍스트):

- 고정 슬롯 `-c 32768 -np 4` → 슬롯당 8,192 토큰. 8B Q4 모델에서 KV 8,192 × 128 KiB = 1 GiB/슬롯, 4슬롯 = 4 GiB. 가중치 4.7 GiB + 4 GiB = 8.7 GiB 로 16GB 에 들어간다. 이 조합은 **예측 가능**하지만 4슬롯이 상한이다.
- 같은 카드에서 동적 할당(vLLM, max_num_seqs 9)은 짧은 턴이 많을 때 9개까지 받는다. 대신 한 세션이 8K 를 다 쓰면 나머지가 밀린다.
- 슬롯 파일 4.4 GB 는 세션 1개당이며(S9), 에이전트 6개를 모두 보존하면 26.4 GB 디스크가 필요하다. 16GB VRAM 카드에서 슬롯 스냅샷은 VRAM 이 아니라 디스크 예산 문제다.
- 결론: **"세션 수 ≤ 4, 컨텍스트 ≥ 8K, 지연 예측 우선" → 고정 슬롯. "세션 수 가변, 컨텍스트 짧음, 처리량 우선" → 동적 할당.**

## 출처

| ID | URL | 유형 | 확인일 |
|---|---|---|---|
| S1 | https://docs.vllm.ai/en/stable/configuration/engine_args/ | 공식문서 | 2026-11-27 |
| S2 | https://github.com/vllm-project/vllm/blob/main/vllm/config/scheduler.py | 코드저장소 | 2026-11-27 |
| S3 | https://docs.vllm.ai/en/stable/configuration/optimization/ | 공식문서 | 2026-11-27 |
| S4 | https://docs.anyscale.com/llm/serving/parameter-tuning | 공식문서 | 2026-11-27 |
| S5 | https://docs.vllm.ai/en/latest/design/arch_overview/ | 공식문서 | 2026-11-27 |
| S6 | https://github.com/vllm-project/vllm/pull/49445 | 코드저장소 | 2026-11-27 |
| S7 | https://docs.vllm.ai/en/stable/api/vllm/config/scheduler/ | 공식문서 | 2026-11-27 |
| S8 | https://github.com/vllm-project/vllm/issues/18826 | 코드저장소 | 2026-11-27 |
| S9 | https://github.com/ggml-org/llama.cpp/blob/HEAD/tools/server/README.md | 코드저장소 | 2026-11-27 |
| S10 | https://github.com/ggerganov/llama.cpp/issues/11681 | 코드저장소 | 2026-11-27 |
| S11 | https://www.usenix.org/conference/osdi22/presentation/yu | 논문 | 2026-11-27 |
| S12 | https://www.anyscale.com/blog/continuous-batching-llm-inference | 블로그 | 2026-11-27 |
| S13 | https://github.com/vllm-project/vllm/blob/main/vllm/v1/core/sched/scheduler.py | 코드저장소 | 2026-11-27 |
| S14 | https://github.com/vllm-project/vllm/issues/52871 | 코드저장소 | 2026-11-27 |
| S15 | https://aarnphm.xyz/thoughts/Continuous-batching | 블로그 | 2026-11-27 |
| S16 | https://docs.vllm.ai/en/stable/api/vllm/v1/core/sched/request_queue/ | 공식문서 | 2026-11-27 |
| S17 | https://github.com/vllm-project/vllm/pull/20608 | 코드저장소 | 2026-11-27 |
| S-M1 | 로컬 실행 `nvidia-smi --query-gpu=... --format=csv` | 실측 | 2026-11-27 |

## 대안 비교

큐/슬롯 정책 5안 비교. "기아 위험" 은 낮은 우선순위 요청이 무기한 대기할 수 있는가다.

| 대안 | 장점 | 단점 | 판정 |
|---|---|---|---|
| FCFS + 무제한 큐 (기본값) | 처리량 중, 기아 없음 (preempt 시 맨 앞 복귀) (S5, S8) | 지연 예측성 낮음 (긴 턴이 뒤를 막음), 503 시점 통제 없음, 큐가 무한히 자라 OOM | 부적합 |
| FCFS + `max_num_queued_reqs` 6 | 지연 예측성 중, 처리량 중, 기아 없음, 6번째에서 즉시 503, 구현 단순해 실패가 즉시 보임 (S1, S6) | — | **1순위** |
| priority + FCFS tie-break | 지연 예측성 높음 (상위 먼저), 대화형+배치 혼합 시 사용 (S16, S5) | 처리량 상위 편중, 기아 위험 **높음 (aging 없음)**, 503 시점이 에이전트별로 다름, 하위 기아 감수 | 혼합 환경에서만 |
| 공정 분배 (쿼터·watermark·long_prefill 하한) | 지연 예측성 중, 처리량 중, 기아 위험 낮음, 테넌트 동등 분배에 적합 (S7, S13) | 503 시점 통제 없음 (엔진 내부) | 2순위 |
| 고정 슬롯 (`-np 4`, 슬롯당 8,192 토큰) | 지연 예측성 **높음 (슬롯 고정)**, 기아 없음 (S9, S10) | 처리량 낮음 (4 상한), 빈 슬롯 없으면 503, 세션 ≤ 4·장문 컨텍스트일 때만 | 조건부 (세션 ≤ 4) |

판정: 이 카드·이 규모에서는 **"FCFS + 큐 상한 6~12"** 가 비용 대비 최선이다. priority 는 상위 트래픽이 상시 포화되지 않는 환경에서만, 고정 슬롯은 세션 수가 고정된 장문 워크로드에서만 쓴다.

## 반증

**반증 대상은 보고서 밖의 가설이 아니라 출처가 지지하는 주장이다.** 아래 표처럼 지지 출처와 반증 출처를 짝짓는다.

| 주장(지지: S16) | 반증: S17 | 왜 반증인가 |
|---|---|---|
| priority 큐는 요청을 `(priority, arrival_time)` 키로 전순서화하므로, 큐에 들어간 요청은 언젠가 처리된다 (S16 만 읽으면 성립하는 독해) | PR #20608 "Add aging factor support to priority request queue for fairer scheduling" — 상태 Closed, 2025-11-21 비활동으로 자동 종료 | 전순서의 존재는 종료 보장이 아니다. 큐는 동적이어서 상위 우선순위 요청이 계속 삽입되면 하위 요청의 pop 시점이 정해지지 않고, 정렬 키에 aging 항이 없으므로 기다린 시간이 유효 우선순위를 올려 주지도 않는다. PR 은 그 결과를 "this scheduling strategy may cause starvation for low-priority tasks" 로 적고 aging factor 를 해법으로 제시했다. 즉 S16 의 전순서 서술에서 "결국 처리된다" 를 끌어내는 추론을 다른 출처가 반박한다. |

**지지 출처(S16)가 실제로 말하는 것**: `PriorityRequestQueue` 의 순서는 `(priority, arrival_time)` 이고, "requests with a smaller value of `priority` are processed first" 이며 동률이면 "the one with the earlier `arrival_time` is processed first" 다. 키 성분이 둘뿐이고 대기 시간에 따른 우선순위 상승 항은 문서에 없다(확인 2026-11-27).

**반증 출처(S17)가 실제로 말하는 것**: "Priority scheduling was introduced in PR #19057. However, this scheduling strategy may cause starvation for low-priority tasks." 에 이어 "a priority aging mechanism is introduced. As a task waits longer, its effective priority gradually increases" 로 aging 을 정의한다. 다만 이 PR 은 병합되지 않았고 2025-11-21 비활동으로 자동 종료됐다. 그래서 반증되는 것은 **"정렬 키가 있으니 기아는 없다" 는 해석**이고, S16 의 정렬 키 서술 자체는 지금도 유효하다.

따라서 priority 는 기아를 **해결하는** 정책이 아니라 **우선순위가 높은 쪽의 지연을 보장하고 낮은 쪽의 지연을 포기하는** 정책이다. FCFS 는 preempt 된 요청을 큐 맨 앞으로 되돌려(S5) 최소한 "진행 중이던 요청은 굶지 않는다" 는 보장을 갖는다. 두 정책의 기아 위험은 **반대 방향**이며, "priority 를 켜면 공정해진다" 는 해석은 성립하지 않는다.

→ 결론 수정: **기아를 막는 것은 정책 이름이 아니라 쿼터 장치다.** vLLM 이 실제로 넣어 둔 기아 방지 장치는 `long_prefill_token_threshold` 의 "공정 몫 하한"(S13)과 `watermark`(S7)이며, 이들은 정책과 무관하게 동작한다. 따라서 "priority 를 켰으니 공정하다" 는 안전 가정이 될 수 없다.

## 실측

부모 지시 #5 에 따라 별도 파일을 만들지 않고 명령과 출력 요약을 이 절에 남긴다.

**M1. 하드웨어 상한(동시성 계산의 입력값)**

```
명령: nvidia-smi --query-gpu=name,memory.total,memory.used,memory.free,pcie.link.gen.current,pcie.link.gen.max,pcie.link.width.current,pcie.link.width.max --format=csv
출력: NVIDIA GeForce RTX 5060 Ti, 16311 MiB, 1047 MiB, 15004 MiB, 1, 5, 8, 8
```

- 총 16,311 MiB, free 15,004 MiB. S1 절의 `max_num_seqs = 9` 계산은 이 free 값과 "가중치 4,700 MiB + context/graph 950 MiB" 가정에서 나온다.
- 측정 조건: 유휴, Windows 11 네이티브, 드라이버 610.88, 2026-11-27.

**M2. 산식 검증(계산 입력→출력)**

```
입력: KV 총량 643,232 토큰 (vLLM 기동 로그 값, S1)
      요청당 40,960 토큰
계산: 643,232 ÷ 40,960 = 15.70
출력: 15.70 (공식 로그의 "Maximum concurrency ... 15.70x" 와 일치)
```

- 이 검증으로 "동시성 = KV 토큰 총량 ÷ (max_model_len)" 산식이 공식 로그와 동일함을 확인했다. 이 보고서의 `9` 는 같은 산식에 이 카드의 free VRAM 을 넣은 결과다.

**M3. 컨텍스트 분할 산식 검증**

```
입력: -c 163,840, --parallel 6
계산: 163,840 ÷ 6 = 27,306.67
출력: n_ctx_per_seq = 27,306 (llama.cpp 실제 로그, S10)
```

- 고정 슬롯이 컨텍스트를 균등 분할한다는 것을 실제 로그 값으로 확인했다. `-c 32768 -np 4` → 슬롯당 8,192 토큰이라는 S5 절 계산의 근거다.

**M4. 미실시**: 실제 엔진 구동 하의 TTFT·503 발생점 측정. 이 머신에는 vLLM/llama.cpp 가 없고 `torch 2.12.1+cpu` 로 CUDA 사용이 불가능하다(명령 `python -c "import torch;print(torch.cuda.is_available())"` → `False`).

## 미해결

| ID | 불확실한 것 | 이유 | 차단요인 | 해소방법 |
|---|---|---|---|---|
| U1 | 이 카드에서 8B Q4 의 프리필 처리량(tokens/s) | `max_num_queued_tokens` 산정에 필요한데 측정하지 못했다 | 엔진 미설치 | 8B Q4 적재 후 2,048/8,192 토큰 프롬프트 TTFT 각 3회 측정 |
| U2 | 8B Q4_K_M 실제 VRAM 점유(MiB) | `max_num_seqs 9` 계산에 4,700 MiB 를 가정값으로 넣었다 | 양자화 파일 미확보 | 엔진 기동 로그의 `Available KV cache memory` 와 `model weights take` 값 확인 |
| U3 | priority 모드에서 하위 우선순위의 실제 대기시간 분포 | 소스상 aging 이 없다는 것만 확인했고, 기아 발생률·최대 대기시간은 측정하지 않았다 | 실험 환경 없음 | priority 0(상위)을 1 req/s 로 계속 주입하며 priority 10(하위) 1건의 완료 시간을 10회 측정 |
| U4 | `max_num_queued_reqs` 최적값(6 vs 12) | 에이전트 오케스트레이터의 재시도 유무에 따라 답이 갈리는데 그 정책이 확정되지 않았다 | 상위 설계 미확정 | 6/12 두 설정으로 6~13번째 요청의 성공률·p95 TTFT 비교 |
| U5 | llama.cpp `--kv-unified` 사용 시 슬롯당 ctx 산식 | 기본 활성 조건이 "슬롯 수 auto" 이고, 명시 `-np` 와 함께일 때의 분할 규칙을 문서에서 확정하지 못했다 | 문서 서술이 조건부 | `-np 4 -c 32768` 로 기동해 실제 `n_ctx_per_seq` 로그값 확인 (kv-unified on/off 각 1회) |
| U6 | 슬롯 파일 4.4 GB 가 이 카드 컨텍스트에서도 재현되는지 | 인용 값은 100k 토큰 세션 기준이고, 8K 세션이면 훨씬 작을 것 | 실측 없음 | 8K 세션 슬롯 저장 후 `n_written` 값 확인 |

## 다음 검증

1. **U2 즉시 검증(계산의 입력을 실측으로 교체)**: 8B Q4_K_M 을 llama.cpp 로 적재하고 기동 로그의 가중치 점유와 KV 가용량을 읽는다. 그 값으로 `max_num_seqs = floor(KV_B ÷ (8,192 × 131,072))` 를 다시 계산해 9 가 맞는지 확인한다. 9 와 다르면 S1 절 표의 값을 실측값으로 교체해야 한다.
2. **U1 검증**: 2,048 / 8,192 토큰 프롬프트 TTFT 를 각 3회 측정해 `max_num_queued_tokens = 목표TTFT × 프리필처리량` 의 3,000 토큰 가정을 확정한다.
3. **U3 검증**: priority 0 요청을 1 req/s 로 60초 주입하는 동안 priority 10 요청 1건의 완료 시간을 측정한다. 60초 내 완료되지 않으면 "priority 모드에서 기아 발생" 을 실측으로 확정하고, FCFS 기본값 결정을 문서화한다.
4. **U5 검증**: `llama-server -np 4 -c 32768` 을 `--kv-unified` on/off 로 각 1회 기동해 `n_ctx_per_seq` 로그를 비교한다. off 일 때 8,192 가 나오는지 확인한다.
5. **S3 백프레셔 검증**: `--max-num-queued-reqs 6` 으로 6번째 동시 요청을 보내 503 이 오는지, `--max-num-queued-tokens` 를 함께 걸었을 때 어느 쪽이 먼저 걸리는지 로그(`_record_admission_rejection` 사유)로 확인한다.


---

## CANON 대조 및 재검산 (2026-11-28)

대조 기준: `docs/CANON.md`(2026-11-28, 41행). 2026-11-27 선행 리서치이므로 본문 수치는 덮어쓰지 않고 차이만 병기한다.

| 지표 | 값·단위 [provenance] | 조건 | 출처 | CANON 대응 | 판정 |
|---|---|---|---|---|---|
| max_num_seqs | 9 [계산] | KV 9,354 MiB ÷ (8,192 × 131,072 B)=9.13, Llama 32층 기준 | B08 §S1 | CANON M-05 163,840 토큰(5×32,768) | 산식·모델 다름(INDEX C2: 128 vs 144 KiB) |
| 컨텍스트 분할 | 163,840 ÷ 6 = 27,306.67 → 27,306 token [실측 로그] | -c 163,840 --parallel 6 | B08 M3 | CANON M-05의 163,840은 5슬롯×32,768 | 같은 수·다른 분해 — 혼용 금지 |
| VRAM 총량/사용 | 16,311 / 1,047 MiB [실측] | 유휴 2026-11-27 | B08 M1 | CANON M-01 16,311 / 806 MiB | 사용량 차 241 MiB, 시점 차이 |

## 정정 이력

| 날짜 | 이전값 → 새값 | 근거 |
|---|---|---|
| 2026-11-28 | (절 없음) → `## CANON 대조`·`## 정정 이력` 추가. 본문 수치 변경 0건 | w07 CANON 대조 지시 |
| 2026-11-28 | 163,840의 의미 구분 명시: B08=컨텍스트 토큰(-c), CANON=슬롯 예산 | 동일 숫자 혼용 방지 |