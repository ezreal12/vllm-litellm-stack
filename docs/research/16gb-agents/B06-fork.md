# B06. 엔진 네이티브 커스터마이징 (6부)

조사일 2026-11-27 · 대상 하드웨어: RTX 5060 Ti 16GB (SM 12.0, Blackwell 소비자) · 기준 모델: Qwen3-8B Q4_K_M (dense) / Qwen3-30B-A3B (MoE)
기준 엔진: vLLM V1, 대안 엔진: llama.cpp, SGLang, KTransformers

이 문서는 "16GB 단일 GPU 에이전트 서버"에서 엔진을 얼마나 고쳐 쓸 것인가를 결정한다. 각 항목 N1~N12 마다 **커스터마이징 등급**과 **업스트림 병합 위험**을 명시한다. 등급 정의는 N1 에 있다.

---

## 결정

**D1. 커스터마이징은 (a) 설정 + (b) 앱 레이어로 끝낸다. (c) 패치 유지는 N11 하나로 제한하고, (d) 포크와 (e) 자체 엔진은 채택하지 않는다.**

| 등급 | 채택 수 | 해당 항목 |
|---|---|---|
| (a) 설정·플래그 | 8 | N2, N3, N4, N6, N7, N9, N10, N8 |
| (b) 앱 레이어 플러그인·훅 | 3 | N2(우선순위 부여), N3(5번째 희생 규칙), N11 |
| (c) 패치 유지 | 1 | N11(툴 대기 슬롯 반납) |
| (d) 포크 | 0 | — |
| (e) 자체 엔진 | 0 | — |

**D2. 파라미터는 네 개만 만진다**: `--scheduling-policy priority`, `--max-model-len`(KV 예산의 상한), `--kv-cache-dtype fp8`(조건부), `--structured-outputs-config.backend xgrammar`. 나머지는 기본값이 이미 최적에 가깝다.

**D3. prefill/decode 분리(N5), 커널 교체(N7), MoE 오프로드(N8)는 "다른 엔진을 고르는 문제"로 재분류한다.** 같은 엔진 안에서 설정으로 얻을 수 있는 이득이 아니며, 16GB 단일 GPU 에서는 이득 자체가 확인되지 않는다(반증 참조).

**D4. 5 스트림의 실제 상한은 KV 가 아니라 대역폭이다** — 스트림당 17.8 token/s. KV 예산은 8K 프롬프트에서 4,870 token 출력까지 허용한다(calc/concurrency.md).

---

## 근거

### N1. 커스터마이징 전략 등급 — 각 등급의 유지비와 상한

**등급: (a)+(b) 중심, (c) 1건만 허용** · **병합 위험: 전체 낮음, (c) 1건만 중간** — 아래 표가 등급별 근거다.

등급 정의와 이 프로젝트의 판정:

| 등급 | 정의 | 유지비(변경 1건당) | 성능 상한 | 업스트림 병합 위험 | 판정 |
|---|---|---|---|---|---|
| (a) 설정·플래그 | CLI/env/JSON 설정만 변경 | 0.5~2 인시 | 엔진이 노출한 최대치 | 없음(설정은 병합 대상 아님). 단 기본값이 바뀌면 재확인 필요 | 채택 |
| (b) 플러그인·훅 | 앱 레이어에서 엔진 API 호출 순서·priority·abort 제어 | 2~8 인시 | 스케줄링 정책 + 앱 지능 | 낮음. 엔진 공개 API 에만 의존 | 채택 |
| (c) 패치 유지 | 엔진 소스를 얕게 수정하고 rebase | 패치 1건당 분기마다 2~16 인시 | 엔진 내부 상태 접근 가능 | 중~높음. 리팩터 커밋과 충돌 | 1건만 |
| (d) 포크 | 저장소 분기 후 독립 진화 | 지속(월 20~80 인시) | 무제한 | 결정적(사실상 병합 포기) | 금지 |
| (e) 자체 엔진 | 런타임을 직접 작성 | 지속(년 단위) | 무제한 | 해당 없음(업스트림 없음) | 금지 |

근거: vLLM 이 스케줄링 정책·선점·청킹을 모두 공개 설정으로 노출하고 있어(S3, S4) (a) 등급의 상한이 이 워크로드에 필요한 대부분을 덮는다. 반대로 (c) 이상이 필요한 이유는 "엔진이 모르는 앱 상태"(툴 대기, 세션 우선순위)를 스케줄러에 넣을 때뿐이다 — 이는 (b) 로 대부분 해결되고, (c) 가 필요한 잔여분은 N11 하나다.

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| vLLM 은 스케줄링 정책을 공개 플래그로 노출한다 | 2종(fcfs, priority) | S3 | "Two policies are supported via `--scheduling-policy`" | 2026-11-27 |
| V1 은 prefill/decode 를 분리하지 않고 토큰 예산 하나로 처리한다 | `max_num_batched_tokens` 1개 | S3 | "The scheduler is token-budget-based ... There are no separate prefill and decode phases" | 2026-11-27 |
| 선점된 요청은 CPU 로 스왑되지 않고 재계산된다 | 스왑 경로 0개 | S3 | "When re-admitted, it is recomputed rather than swapped back from CPU memory" | 2026-11-27 |
| V1 은 prefix caching 을 기본 활성화한다 | 기본값 on, 손실 <1 % | S5 | "V1's perfix caching causes less than 1% decrease in throughput even when the cache hit rate is 0%" | 2026-11-27 |

### N2. 스케줄러 커스터마이징 — 우선순위 큐, 짧은 턴 우대, 선점

**등급: (a) + (b)** · **병합 위험: 낮음** (공개 API `priority` 필드만 사용)

세 가지 요구를 분해하면:

1. **에이전트 우선순위 큐** — vLLM 은 요청마다 정수 `priority` 를 받고, 낮은 값이 먼저 처리된다. 동률은 도착 시각으로 깨진다(S3, S7). 앱이 "대화형 > 배치 > 백그라운드 요약" 순으로 priority 를 부여하면 된다. **엔진 수정 불필요.**
2. **짧은 턴 우대** — 두 가지 방법이 있고 결과가 다르다.
   - `priority` 로 짧은 턴에 낮은 값을 준다 → 대기 큐 순서만 바뀐다.
   - `max_num_batched_tokens` 를 작게(예: 2,048) 잡는다 → ITL 이 좋아지고 TTFT 가 나빠진다(S4). 에이전트는 TTFT 보다 ITL 이 체감에 중요하므로 이 방향이 맞다.
3. **선점 정책** — KV 가 없을 때만 발동한다. FCFS 는 "마지막에 들어온 running 요청", priority 는 "`(priority, arrival_time)` 최소" 요청을 죽인다(S3, S7). 엔진은 요청의 의미(툴 대기·세션 상태)를 모르므로, 선점 순서는 앱이 priority 로 인코딩해야 한다.

주의할 부작용: vLLM 의 선점은 `num_computed_tokens = 0` 으로 되돌리고 대기 큐 **맨 앞**에 다시 넣는다(S3, S7). 즉 선점 1회는 그 요청의 프롬프트 전체 재계산을 뜻한다. 8K 프롬프트를 가진 스트림을 선점하면 8,192 token 프리필을 다시 문다 — 5스트림 예산 13,062 token 의 62.7 %를 다시 쓰는 셈이다(calc §6).

또 하나: 청킹이 켜져 있으면 `long_prefill_token_threshold` 가 긴 프리필이 다른 요청의 토큰 예산을 굶기지 않게 막는다(S7). 16GB 단일 GPU 에서는 이 기본 동작을 끌 이유가 없다.

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| priority 정책은 낮은 값 우선, 동률은 도착 시각 | 정수 1개 필드 | S3 | "Priority: requests carry an integer `priority` field" | 2026-11-27 |
| FCFS 기본 선점 대상은 마지막에 승인된 running 요청 | 1개 | S3 | "When the KV cache is exhausted, the last-admitted running request is preempted" | 2026-11-27 |
| 선점 시 진행도가 0 으로 초기화된다 | `num_computed_tokens = 0` | S7 | "request.num_computed_tokens = 0" | 2026-11-27 |
| 작은 `max_num_batched_tokens` 는 ITL 을 개선하고 TTFT 를 악화시킨다 | 예시 2,048 | S4 | "Smaller values (e.g., 2048) achieve better ITL because there are fewer prefills slowing down decodes" | 2026-11-27 |
| 긴 프리필이 다른 요청을 굶기지 않도록 임계값이 있다 | `long_prefill_token_threshold` | S7 | "`long_prefill_token_threshold` exists to stop a long prefill from starving other requests of the token budget" | 2026-11-27 |

### N3. 메모리 관리자 커스터마이징 — 블록, KV 할당, 조각화, OOM

**등급: (a), 희생 규칙만 (b)** · **병합 위험: 낮음**

네 개의 손잡이가 있고, 기본값이 이미 이 워크로드에 맞는다.

| 손잡이 | 기본값 | 16GB 에서의 판단 | 근거 |
|---|---|---|---|
| `block_size` | 16 token | 유지. 내부 조각화 상한 = `block_size − 1` token/시퀀스 = 15 token = 2.11 MiB(Qwen3-8B BF16) | S1, S25 |
| `gpu_memory_utilization` | CUDA/ROCm 에서 1.0 (extensible KV 기본) | 명시적으로 낮추지 않는다. 1.0 미만은 KV 를 깎는다 | S4 |
| `max_model_len` | 모델 최대 | **여기만 줄인다.** 시작 시 `max_model_len` 1건을 담을 KV 가 없으면 엔진이 기동을 거부한다 | S25 |
| KV dtype | 모델 dtype | 조건부 fp8: 슬롯 2배, 정확도 검증 필요 | S22, calc |

**왜 `max_model_len` 인가**: vLLM 은 시작할 때 "최대 길이 요청 1건"을 담을 수 있는지 검사하고, 못 담으면 기동을 거부한다(S25). 16GB 에서 40,960 token 을 그대로 두면 BF16 KV 로 40,960 × 144 KiB = 5.63 GiB 를 1건에 예약할 수 있어야 한다 — 5스트림과 양립하지 않는다. 실사용 상한(예: 16,384)으로 줄이는 것이 유일하게 안전한 조각화 대책이다.

**조각화의 실제 크기**: 16 token 블록에서 시퀀스당 평균 낭비는 마지막 블록의 절반 ≈ 7.5 token 이다. 5 스트림 × 7.5 token = 37.5 token = 5.3 MiB — 무시할 수준이다(S25 의 `u = L/(L+7.5)` 유도). 반면 prefix cache 가 잡고 있는 refcount 0 블록은 "낭비"로 보이지만 실제로는 최대 처리량 이득이다(S25). **조각화를 줄이려 블록을 8 로 낮추는 것은 손해** — 블록 테이블 항목이 2배가 되고 prefix 공유 단위만 잘게 쪼개진다.

**OOM 회피 순서** (효과 큰 것부터):
1. `max_model_len` 축소 (가장 직접적)
2. fp8 KV (슬롯 2배, 정확도 비용)
3. `max_num_seqs` 축소 (동시 요청 수 자체를 줄임)
4. `gpu_memory_utilization` 을 **낮추지 않는다** — 낮추면 KV 가 줄어 선점이 늘어난다(S4)

**5번째 요청 시 희생 규칙**은 엔진이 아니라 앱에 둔다. 엔진은 `(priority, arrival_time)` 만 보므로(S7) "툴 응답 대기 중"을 알 수 없다. 규칙 전문과 근거는 `calc/concurrency.md §6`.

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| 기본 블록 크기는 16 token | 16 | S1 | "it's defined as any prefix longer than a KV-cache block (16 tokens by default)" | 2026-11-27 |
| 내부 조각화 상한은 블록 크기 − 1 | 15 token | S25 | "internal frag ... bounded above by `block_size − 1`" | 2026-11-27 |
| 시작 시 max_model_len 1건을 담지 못하면 기동 거부 | 1건 | S25 | "The engine refuses to start if it cannot hold one request at `max_model_len`" | 2026-11-27 |
| CUDA/ROCm 에서 utilization 기본값은 1.0 | 1.0 | S4 | "it defaults to 1.0, and a lower value takes memory away from the KV cache" | 2026-11-27 |
| 낮은 utilization 은 선점을 늘린다 | — | S4 | "Decrease `max_num_seqs` ... This reduces the number of concurrent requests" | 2026-11-27 |

### N4. prefix cache 심화 — RadixAttention vs 해시 기반 APC

**등급: (a) 설정 (엔진 선택은 별개 결정)** · **병합 위험: 없음(설정) / 엔진 교체 시 매우 큼**

두 구현은 자료구조가 다르고, 그 차이가 이 워크로드에서 관측 가능한 차이를 만든다.

| 항목 | SGLang RadixAttention | vLLM 해시 APC |
|---|---|---|
| 인덱스 | 토큰 런의 radix tree | block hash → block 사전 |
| 최소 매치 단위 | 1 token (A100/H100 기본 page size) | 16 token (기본 block size) |
| 조회 | 트리 순회 + 토큰 비교 | 블록 해시 후 첫 미스에서 중단 |
| 축출 | 참조 없는 leaf, 오래된 것 먼저 | free queue LRU + 요청 내 tail 우선 |
| 캐시 인지 스케줄링 | `--schedule-policy lpm` (기본 off) | 없음 (fcfs/priority) |
| 기본 활성 | 예 | 예 |

**적중률의 근거 수치**: SGLang 논문은 Chatbot Arena 실트래픽 1개월에서 LLaVA-NeXT-34B **52.4 %**, Vicuna-33B **74.1 %** 적중률과 Vicuna-33B 의 TTFT **1.7×** 감소를 보고한다. 벤치마크 11종에서는 50~99 %(S6).

**이 워크로드에 주는 의미**: 에이전트는 시스템 프롬프트 + 툴 스키마를 매 턴 반복한다. 그 공유분이 1,536 token 이면, 16 token 블록 기준 96 블록이 매 요청 적중한다. 프롬프트가 8,192 token 이면 적중률 하한은 18.8 %(= 1,536/8,192)이고, 멀티턴으로 갈수록 히스토리까지 누적 적중해 올라간다. **vLLM 의 16 token 정렬 손실은 최대 15 token 이므로 적중률 손실은 0.2 %p 미만** — RadixAttention 의 1 token 정밀도가 이 워크로드에서 주는 이득은 무시할 수준이다.

**축출 정책의 함정**: vLLM 은 요청을 free 할 때 블록을 역순으로 반환해 "더 많은 hash token 을 가진(tail) 블록"을 먼저 축출한다(S1, S25). 이는 트리 깊이 우선 축출의 근사이고, 한 요청 내부에서만 성립한다. 요청 간에는 순수 LRU 다. 따라서 **얕은 블록이 축출되면 그 자손 블록은 해시가 살아 있어도 도달 불가**가 된다(S25). 5스트림처럼 공유 prefix 가 굵은 워크로드에서는 공유 블록의 refcount 가 계속 1 이상이라 이 문제가 잘 안 생긴다 — 스트림 수가 적을수록 유리한 구조다.

**해시 알고리즘**: v0.11 부터 기본이 `sha256` 이고, 다중 테넌트가 아니면 `xxhash` 로 CPU 비용을 줄일 수 있다(S1). 단일 사용자 16GB 서버에서는 `xxhash` 가 합리적이나 이득은 측정되지 않았다(미해결).

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| vLLM 은 해시 기반, 블록 단위로만 캐시 | 16 token | S1 | "we hash each kv-cache block by the tokens in the block and the tokens in the prefix before the block" | 2026-11-27 |
| v0.11 기본 해시는 sha256 | sha256 | S1 | "As of v0.11, the default hashing algorithm is `sha256`" | 2026-11-27 |
| SGLang 운영 적중률 Vicuna-33B 74.1 %, TTFT 1.7× 개선 | 74.1 %, 1.7× | S6 | "74.1% for Vicuna-33B ... This reduced first-token latency by an average of 1.7× for Vicuna-33B" | 2026-11-27 |
| SGLang 최소 매치 단위는 1 token | 1 token | S26 | "smallest match \| 1 token on A100 and H100 (default page size)" | 2026-11-27 |
| prefix cache 는 prefill 만 줄이고 decode 는 줄이지 않는다 | — | S1 | "APC only reduces the time of processing the queries (the prefilling phase) and does not reduce the time of generating new tokens" | 2026-11-27 |


### N5. prefill/decode 분리·오버랩 — 단일 GPU 에서 이득인가

**등급: 해당 없음(단일 GPU) / 오버랩은 (a)** · **병합 위험: 도입 시 매우 큼, 미도입 시 0**

결론부터: **prefill/decode 분리는 GPU 2대 이상을 전제하므로 16GB 단일 GPU 에서는 선택지가 아니다.** 그리고 분리가 항상 이득이라는 가정 자체가 반증된다(아래 반증 절).

**근거 1 — 분리는 자원을 2배 쓴다.** DistServe 는 prefill 과 decode 를 다른 GPU 에 배정한다(S20). 단일 GPU 에서는 두 단계가 같은 GPU 를 시간 분할할 수밖에 없고, 이것이 원래의 co-location 이다.

**근거 2 — 동등 자원 비교에서는 co-location 이 이긴다.** 2 GPU 동등 조건(`co-2gpus`: 각 GPU 가 자기 몫 배치를 prefill+decode)과 분리 구성을 비교한 결과, **모든 배치 크기에서 `co-2gpus` 가 가장 좋은 TTFT** 를 냈다(S19). 논문의 표현: "prefill-decode disaggregation does not always guarantee performance gains".

**근거 3 — 단일 GPU 에서 실제로 얻을 수 있는 것은 오버랩이다.** vLLM V1 은 prefill 과 decode 를 별 단계로 두지 않고 `max_num_batched_tokens` 예산 하나로 섞는다(S3). chunked prefill 이 기본 켜져 있고 decode 를 먼저 배치한다(S4). 이것이 단일 GPU 에서 분리 대신 쓰는 메커니즘이다.

**16GB 에서의 판단**: 배치 5, 시퀀스 8K 라면 chunked prefill + decode 우선이 이미 최적이다. 추가로 손댈 것은 `max_num_batched_tokens` 하나뿐이고, ITL 을 중시하면 2,048~4,096, TTFT 를 중시하면 8,192 이상이다(S4).

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| 분리는 단계별로 다른 GPU 를 배정한다 | GPU ≥2 | S20 | "DistServe assigns prefill and decoding computation to different GPUs" | 2026-11-27 |
| 동등 GPU 자원에서 co-location 이 TTFT 최고 | 2 GPU | S19 | "for all cases of batch sizes, co-2gpus is achieving the best TTFT performance" | 2026-11-27 |
| 분리 이득은 보장되지 않는다 | — | S19 | "performance benefits from prefill–decode disaggregation are not guaranteed" | 2026-11-27 |
| V1 은 chunked prefill 에서 decode 를 먼저 배치 | 기본 동작 | S4 | "With chunked prefill enabled, the scheduling policy prioritizes decode requests" | 2026-11-27 |

### N6. 추측 디코딩 — draft 모델 / EAGLE류 / n-gram, 16GB 에서의 VRAM 비용 대 이득

**등급: (a) 설정** · **병합 위험: 낮음** (엔진이 `--speculative-config` / `--spec-type` 로 노출)

**VRAM 비용 (실측 근거 있음)**

| 방식 | 추가 VRAM | 근거 |
|---|---|---|
| n-gram (`ngram-mod`) | 약 16 MiB | S10 "Lightweight (~16 MB)" |
| EAGLE / EAGLE-3 | <10 % (모델·KV 대비) | S11 |
| 별도 draft 모델 | draft 크기만큼 (Qwen3-0.6B+8B 조합은 토큰당 메모리 1.77×) | S11 |
| F16 draft → Q4 draft | 약 1.0 GiB 절약 (peak 10,766 → 9,730 MiB) | S11 |

**16GB 5스트림 예산에 대입**: draft 1 GiB 는 곧 KV 풀 1 GiB 이고, Qwen3-8B BF16 KV 144 KiB/token 기준 **7,111 token 슬롯**이다(calc §1~2 의 식). 5스트림 예산 13,062 token 중 54 % 한 스트림 분량을 draft 에 내주는 셈이다. 반면 `ngram-mod` 16 MiB 는 114 token 슬롯 — 사실상 공짜다.

**이득 (RTX 4060 Ti 16GB 실측, 조건: llama.cpp, batch 1, ctx 8,192, target Qwen3-8B Q4)**

| 구성 | 수용률 α | 속도 | 배수 |
|---|---|---|---|
| vanilla 1.7B draft | 0.725 | 75.5 token/s | 1.41× |
| EAGLE-3 | 0.440 | 74.4 token/s | 1.39× |
| DSpark (p=0) | 0.61~0.62 | 87.6 token/s | 1.64× |
| DFlash (Qwen) | 0.009 | 33.4 token/s | **0.63×** |
| 기준(단독) | — | 53.4 token/s | 1.00× |

출처 S11. 손익분기 수용률은 k=5 에서 10.7~39.6 %, k=10 에서 6.5~32.8 % 였다(S11) — 즉 이 GPU 에서는 낮은 수용률도 손익분기를 넘는다.
**반면 DFlash 는 0.63× 로 느려졌다.** 같은 아키텍처가 Gemma 4 12B 에서는 2.09~2.30× 를 냈다(S11). 결론: **draft-타깃 호환성 검증 없이 켜면 손해다.**

**5스트림에서의 판단**: 위 수치는 전부 **batch 1** 조건이다. batch 5 에서는 GPU 가 이미 대역폭 포화(calc §5: 합계 상한 89.1 token/s)에 가까워, 추측 디코딩이 줄여주는 "token 당 가중치 읽기"의 여유가 사라진다. 즉 **동시성이 올라갈수록 이득이 줄어드는 구조**다. 권고:
1. 1~2 스트림 구간에서는 EAGLE-3 또는 n-gram 을 켠다.
2. 5 스트림 상시 구간에서는 `ngram-mod`(16 MiB, 손실 위험 거의 0)만 남긴다.
3. 별도 draft 모델은 5스트림에서 KV 예산을 54 % 잠식하므로 쓰지 않는다.

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| EAGLE-3 는 같은 크기 독립 draft 보다 수용률이 높다 | — | S10 | "EAGLE-3 ... reaches higher acceptance than a standalone draft model of the same size" | 2026-11-27 |
| n-gram 은 추가 모델이 필요 없다 | 0 | S10 | "They require no additional model but rely on patterns that have already appeared" | 2026-11-27 |
| 추측 디코딩 메모리 오버헤드는 n-gram 0, EAGLE <10 % | 0 / <10 % | S11 | "it is zero for n-gram, below 10% for EAGLE/EAGLE-3" | 2026-11-27 |
| batch 1 실측에서 vanilla draft 1.41× | 75.5 token/s | S11 | "It reaches $1.41\times$ (75.5 tok/s) with the highest acceptance" | 2026-11-27 |
| 수용률이 0 에 가까우면 느려진다 | 0.63× | S11 | "the system then degenerates into running both models per step and slows down to $0.63\times$" | 2026-11-27 |

### N7. 커널 교체 — FlashAttention/FlashInfer/Triton, 비-Hopper 소비자 GPU 이득

**등급: (a) 백엔드 선택은 설정, 커스텀 커널은 (c)** · **병합 위험: (a) 낮음 / (c) 높음**

**호환성 표가 먼저다.** 커널은 아키텍처에 종속된다.

| 커널 | 요구 SM | 이 GPU(SM 12.0)에서 | 근거 |
|---|---|---|---|
| FlashAttention-2 | SM 8.0+ (Ampere/Ada/Hopper) | 사용 가능 | S12 계열, S13 |
| FlashAttention-3 | `sm_90a` (H100/H800) | 불가 | S12 "strictly architected ... sm_90a" |
| FlashInfer | SM 7.5+ (Turing~Blackwell) | 사용 가능 | S13 "Support for SM75 (Turing) and later" |

**얻을 수 있는 이득의 상한**: FA3 의 1.5~2.0× 는 **H100 에서 측정된 값**이다(S12: "achieves speedup on H100 GPUs by 1.5-2.0×"). H100 에서 FA2 가 35 % 활용률이던 것을 75 % 로 올린 것이지, 소비자 GPU 에서 FA2 가 35 % 였다는 뜻이 아니다. 따라서 **이 GPU 에서 FA3 를 못 쓰는 것은 손실이 아니다.**

**FlashInfer 는 백엔드 교체 자체로는 이득이 제한적이다.** vLLM 은 이미 GPU 세대별로 백엔드를 자동 선택한다(S13). 소비자 Ada/Blackwell 에서 남는 선택지는 FA2 / FlashInfer / Triton 이고, 이들 간 차이는 워크로드 종속이다.

**dequant 융합**은 별개 문제다. Q4_K_M GGUF 는 llama.cpp 경로이고, vLLM 에서 4-bit 를 쓰려면 AWQ/GPTQ 계열 + 융합 커널이 필요하다. 이는 커널 교체가 아니라 **가중치 포맷 선택**이며, 16GB 에서는 이미 필수다.

**판단**: `--attention-backend` 를 바꿔가며 측정하는 것까지가 (a). Triton 커스텀 커널 작성은 (c) 이상이고, 기대 이득이 측정되지 않은 상태에서 유지비만 든다 — 채택하지 않는다.

미해결: SM 12.0(소비자 Blackwell)에서 FA4/FlashInfer 최적 백엔드가 무엇인지 문서가 명시하지 않는다. 아래 미해결 절 참조.

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| FA3 는 sm_90a 전용 | sm_90a | S12 | "FlashAttention-3 is strictly architected for NVIDIA GPUs with compute capability sm_90a" | 2026-11-27 |
| FA3 의 1.5~2.0× 는 H100 측정값 | 740 TFLOPS | S12 | "achieves speedup on H100 GPUs by 1.5-2.0$\times$ with FP16 reaching up to 740 TFLOPs/s" | 2026-11-27 |
| FlashInfer 는 SM75 이상 지원 | SM 7.5+ | S13 | "Support for SM75 (Turing) and later (through Blackwell)" | 2026-11-27 |
| FlashInfer 의 vector-sparse 는 dense 의 90 % 처리량 | 90 % | S13 | "Vector-sparse attention achieves 90% of dense attention's throughput" | 2026-11-27 |

### N8. MoE 전문가 오프로드 — CPU/RAM/NVMe, KTransformers 접근

**등급: llama.cpp 경로는 (a), KTransformers 는 (e)** · **병합 위험: (a) 없음 / (e) 해당 없음(자체 런타임)**

**왜 중요한가**: 16GB 에서 dense 8B 는 대역폭 상한이 89.1 token/s(calc §5)인데, MoE 30B-A3B 는 토큰당 활성 파라미터가 3.3B 뿐이라 **같은 VRAM 으로 더 큰 모델을 더 빠르게** 돌릴 수 있다.

**llama.cpp 실측 (Qwen3-30B-A3B Q4_K_M, 18.6 GB, 48 layers)**

| GPU | 플래그 | VRAM / RAM | prefill | decode | 근거 |
|---|---|---|---|---|---|
| RTX 5060 Ti 16GB (448 GB/s) | `-ngl 99 --n-cpu-moe 16` | 14.1 GB / 6.2 GB | 1,890 token/s | 46.2 token/s | S31 |
| RTX 5070 Ti 16GB (896 GB/s) | `-ngl 99 --n-cpu-moe 16` | 14.1 GB / 6.2 GB | 3,180 token/s | 54.6 token/s | S31 |
| RTX 5060 Ti, 전통적 레이어 분할 `-ngl 33` | — | — | — | 16.1 token/s | S31 |
| RTX 2080 Ti 11GB | 최적 N = 20~22 | — | 324~343 token/s | 35.97~36.71 token/s | S24 |
| RX 9070 XT 16GB | 최적 N = 14 | — | 179.71 token/s | 47.42 token/s | S24 |

**핵심 수치**: 5060 Ti 에서 `--n-cpu-moe 16` 은 전통 분할 대비 decode **2.87×**(16.1 → 46.2 token/s). 이유는 어텐션·KV·shared tensor 를 전부 VRAM 에 남기고 라우티드 expert FFN 만 CPU 로 보내기 때문이다(S31).

**함정 (반드시 알아야 함)**: RTX 2080 Ti 에서는 N=18 로 내려가는 순간 **크래시 없이** prefill 이 324 → 128 token/s 로 2.5× 떨어졌다(S24). "돌아간다"와 "잘 돈다"가 다르다. 16GB 카드에서는 `--fit`(기본 on)에 맡기지 말고 N 을 스윕해 확인해야 한다.

**KTransformers 접근**: 671B 모델을 **14 GB VRAM + 382 GB DRAM** 에서 돌린다(S9). prefill 은 32코어 54.21 → AMX+6 expert 선택 286.55 token/s, decode 는 8.73 → 13.69 token/s(S9). SOSP 논문은 기존 시스템 대비 prefill 4.62~19.74×, decode 1.25~4.09×, Expert Deferral 로 추가 45 % 를 보고한다(S8).

**그러나 이 프로젝트에는 부적합하다**: (1) 382~644 GB DRAM 이 필요하다(S9) — 16GB GPU 워크스테이션 전제와 맞지 않는다. (2) AMX 는 서버 Xeon 전용이고 소비자 CPU 에는 없다(S8 은 Xeon Platinum 8452Y 에서 측정). (3) KTransformers 는 자체 런타임이므로 (e) 등급이다.

**판단**: 16GB 에서 MoE 를 쓰려면 **llama.cpp `--n-cpu-moe` (a 등급)** 가 유일하게 유지비가 낮은 길이다. KTransformers 는 채택하지 않는다.

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| 5060 Ti 에서 MoE 오프로드 decode 46.2 token/s | 46.2 token/s | S31 | "RTX 5060 Ti (16GB · 448 GB/s) ... 46.2 tok/s" | 2026-11-27 |
| 전통 레이어 분할은 16.1 token/s | 16.1 token/s | S31 | "forcing both the heavy multi-head attention + KV cache reads ... (16.1 tok/s)" | 2026-11-27 |
| 오프로드 과다 시 크래시 없이 2.5× 느려진다 | 324 → 128 token/s | S24 | "Prompt processing fell 2.5×. Nothing was logged. Nothing failed." | 2026-11-27 |
| KTransformers 는 671B 를 14 GB VRAM + 382 GB DRAM 에서 돌린다 | 14 GB / 382 GB | S9 | "Running its Q4_K_M version using only 14GB VRAM and 382GB DRAM" | 2026-11-27 |
| KTransformers prefill 최대 28× (llama.cpp 대비) | 286.55 vs 10.31 token/s | S9 | "up to **27.79× speedup**" | 2026-11-27 |
| Expert Deferral 로 CPU/GPU 활용률 74 %/28 % → 100 %/37 % | +33 % decode | S8 | "improves CPU and GPU utilization from 74%/28% to 100%/37%, respectively, yielding a 33% throughput increase" | 2026-11-27 |

### N9. 멀티 LoRA 서빙 내부 — S-LoRA/Punica, 어댑터 교체 비용

**등급: (a) 설정** · **병합 위험: 낮음**

**교체 비용의 실제 크기**. Punica 는 다중 LoRA 배치를 커널 하나로 처리해 **토큰당 지연 2 ms** 만 추가하면서 처리량 **12×** 를 낸다(S15). S-LoRA 는 어댑터를 CPU 메인 메모리에 두고 필요한 것만 GPU 로 올리며(Unified Paging), PEFT/vLLM 단순 지원 대비 처리량 **최대 4×**, 서빙 가능 어댑터 수는 **수 자릿수(order of magnitude) 배**를 보고한다(S14).

**16GB 에서의 어댑터 VRAM (계산)**:

```
Qwen3-8B (hidden d=4096, 36 layers), rank r=16, q/k/v/o 4개 행렬
어댑터당 파라미터 = 4 × 2 × r × d × layers = 4 × 2 × 16 × 4096 × 36 = 18,874,368
어댑터당 VRAM  = 18,874,368 × 2 B = 37,748,736 B = 36.0 MiB
어댑터 4개     = 144 MiB = 1,024 token 슬롯 (144 KiB/token 기준)
```

즉 **어댑터 4개를 동시에 올려도 KV 예산의 1.6 %**(1,024 / 65,312)다. 어댑터 교체 비용이 문제되는 규모가 아니다.

**핵심 차이 — vLLM 은 KV 와 어댑터 풀을 분리한다.** S-LoRA 는 Unified Paging 으로 하나의 풀에서 관리하지만(S14), vLLM 은 `--max-loras`/`--max-lora-rank` 로 크기가 정해지는 **별도 스택 슬롯 풀**을 미리 할당하고 KV 블록 할당자와 분리한다(S14 계열 정리, S15 커널 계보). 16GB 에서는 이 분리가 유리하다 — KV 풀이 어댑터 때문에 조각나지 않는다.

**판단**: `--enable-lora --max-loras 4 --max-lora-rank 16` 이면 충분하다. S-LoRA/Punica 를 별도로 얹는 것은 (e) 등급이고 이득이 없다.

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| Punica 는 다중 LoRA 처리량 12×, 토큰당 2 ms 추가 | 12×, 2 ms | S15 | "achieves 12x higher throughput in serving multiple LoRA models ... while only adding 2ms latency per token" | 2026-11-27 |
| S-LoRA 는 처리량 최대 4×, 어댑터 수 수 자릿수 배 | 4× | S14 | "S-LoRA can improve the throughput by up to 4 times and increase the number of served adapters by several orders of magnitude" | 2026-11-27 |
| S-LoRA 는 어댑터를 CPU 메모리에 두고 필요한 것만 GPU 로 | — | S14 | "S-LoRA stores all adapters in the main memory and fetches the adapters used by the currently running queries to the GPU memory" | 2026-11-27 |
| decode 는 BGMV, prefill 은 SGMV | 2종 커널 | S15 | "BGMV (batched gather matrix-vector) ... SGMV (segmented gather)" | 2026-11-27 |

### N10. 구조화 출력 강제 — 문법 제약 디코딩으로 툴콜 스키마 강제

**등급: (a) 설정** · **병합 위험: 낮음**

**재시도 감소의 근거는 "스키마 유효율 100 %"다.** 제약 디코딩은 문법을 깨는 토큰을 아예 생성하지 못하게 막으므로 재시도 루프가 존재할 이유가 없다. XGrammar-2 실측(S17):

| 모델 | 제약 없음 정확 호출률 | 제약 시 정확 호출률 | 제약 없음 스키마 유효율 | 제약 시 스키마 유효율 |
|---|---|---|---|---|
| Llama-3.2-1B | 6.07 % | 32.84 % | 22.07 % | **100.00 %** |

**오버헤드는 사실상 0 이다.** MLC-LLM 에서 XGrammar 를 켜고 끈 TPOT(S16 Table 2): batch 1 에서 6.2 → 6.3 ms, batch 16 에서 9.0 → 9.2 ms. JSON Schema 마스크 생성은 토큰당 **40 µs 미만**, XML/Python DSL 은 200 µs 미만(S16).

**엔진별 차이가 크다** — 백엔드 선택이 곧 성능이다. 같은 SGLang 에서 백엔드만 바꾼 TPOT(S16 Table 1): Outlines 44.2 ms vs XGrammar 6.8 ms (Llama-3.1-8B, JSON Schema). 즉 **6.5× 차이**다.

**에이전트 툴콜에서 중요한 것**: XGrammar-2 는 툴셋이 커질 때의 컴파일 비용을 줄였다. 툴 10~500개 구간에서 컴파일 **최대 80× 빠르고**, 동적 툴 전환에서 end-to-end 지연이 XGrammar 대비 **약 7× 개선**, 제약 없음 대비 차이는 **6 % 이내**(S17).

**16GB 판단**: `--structured-outputs-config.backend xgrammar` 하나로 끝난다. 재시도 1회당 비용이 출력 전체(수백 token)인 점을 감안하면, 스키마 유효율 100 % 는 재시도 0회를 뜻하므로 이득이 가장 확실한 항목이다.

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| XGrammar 마스크 생성 <40 µs/token (JSON) | 40 µs | S16 | "under 40 µs per token for JSON Schema and CFG (JSON)" | 2026-11-27 |
| 제약 decoding 은 TPOT 오버헤드가 거의 없다 | 6.2 → 6.3 ms | S16 | "enabling XGrammar enhances output quality with nearly zero overhead in TPOT" | 2026-11-27 |
| 백엔드만 바꿔도 TPOT 44.2 → 6.8 ms | 6.5× | S16 | "Llama-3.1 8B \| 44.2 \| 6.8" | 2026-11-27 |
| 제약 시 스키마 유효율 100 % | 100 % | S17 | "both achieve 100% schema-valid tool-call arguments whenever a tool call is produced" | 2026-11-27 |
| XGrammar-2 컴파일 최대 80× 빠름 | 80× | S17 | "XGrammar-2 achieves over 6$\times$ faster compilation ... up to an 80× compilation speedup" | 2026-11-27 |

### N11. 요청 단위 중단·재개 — 취소, 타임아웃, 툴 대기 중 슬롯 반납

**등급: (b) 취소·타임아웃, (c) 툴 대기 슬롯 반납** · **병합 위험: (b) 낮음 / (c) 중간**

**엔진이 이미 제공하는 것 (b 등급으로 충분)**:

| 기능 | 동작 | 근거 |
|---|---|---|
| 클라이언트 disconnect → abort | 소켓 끊김 → HTTP 코루틴 취소 → `abort(request_id)` → ZMQ ABORT → 스케줄러가 요청·KV 해제 | S7, S27 |
| abort 의 지연 | ABORT 를 별도 `aborts_queue` 에 넣어 **forward pass 중간에도** 처리 | S27 |
| abort 후 블록 | `_free_request` → `kv_cache_manager.free` | S27 |
| idempotent | 스케줄러 abort 는 두 번 와도 안전 | S27 |

**엔진에 없는 것 — "일시정지 후 재개"**. 중단된 요청은 `num_computed_tokens = 0` 으로 되돌려지거나(S7) 아예 제거된다. **KV 를 유지한 채 기다리는 상태가 없다.** 따라서 툴 호출 대기 중인 스트림은:
- 그대로 두면 KV 를 계속 점유한다(8K 프롬프트 = 1.13 GiB, 5스트림 풀의 12.4 %).
- abort 하면 KV 를 반납하지만, 재개는 재-submit + 재-prefill 이다.

**재개 비용을 0 에 가깝게 만드는 것이 (c) 의 필요성**이다. 재-submit 시 prefix cache 가 살아 있으면 재계산은 0 이다(S1: 해시가 살아있는 한 find_longest_cache_hit 이 찾는다). 즉 **abort → 툴 실행 → 같은 prefix 로 재-submit** 이면 실질 비용은 스케줄링 1회다. 이 경로는 (b) 만으로 성립한다 — 앱이 abort 와 재-submit 을 올바른 순서로 부르면 된다.

**그럼 (c) 가 왜 필요한가**: (i) abort 와 재-submit 사이에 다른 스트림이 그 블록을 축출하면 재-prefill 이 발생한다. (ii) 재-submit 한 요청은 큐 뒤로 가므로 우선순위가 떨어진다. 이 둘을 엔진 내부에서 해결하려면 스케줄러에 "예약(reserved) 블록 + 툴 대기 우선순위" 개념을 넣어야 하고, 그것이 (c) 다.
**그러나 (c) 는 채택하지 않는다** — 대신 앱이 툴 대기 스트림의 priority 를 높여 재-submit 한다. 축출로 인한 재-prefill 손실은 8,192 token(전체 풀의 12.5 %)이고, 이는 분기마다 패치를 rebase 하는 유지비보다 싸다.

**타임아웃**: 엔진 차원의 요청 타임아웃은 없다. 앱이 abort 를 호출해야 한다. 5스트림에서 스트림 1개가 무한 루프를 돌면 KV 예산이 고갈되어 다른 4개가 선점된다 — **타임아웃은 선택이 아니라 필수**다.

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| 클라이언트 disconnect 가 abort 로 이어져 KV 를 해제한다 | — | S27 | "the API server can abort a request when the client disconnects" | 2026-11-27 |
| abort 는 forward pass 중간에도 처리된다 | — | S27 | "Aborts are added to *both* queues, allows us to eagerly process aborts" | 2026-11-27 |
| 선점·abort 시 진행도가 0 이 된다(KV 유지 재개 없음) | `num_computed_tokens = 0` | S7 | "request.num_computed_tokens = 0" | 2026-11-27 |
| 해제된 블록의 해시가 살아 있으면 재사용 가능 | — | S1 | "Because we were able to retrieve them from `cached_block_hash_to_block` we know they're valid" | 2026-11-27 |

### N12. 업스트림 전략 — 패치 기여 vs 영구 포크, 버전 고정과 병합 주기

**등급: (c) 최소 패치 + 버전 고정** · **병합 위험: 통제 가능하게 관리**

**포크가 실패하는 이유를 보여주는 실례**: vLLM 은 V0 → V1 재작성에서 **CPU 스왑 선점 경로를 통째로 삭제**했다. V1 코드에서 `swap_out` 검색 결과가 0건이다(S25). 만약 우리가 V0 에서 "스왑 경로를 조금 고치는" 패치를 유지했다면 그 패치는 V1 에서 존재하지 않는 코드를 가리킨다. **반면 같은 기간 `block_size = 16` 은 변하지 않았다**(S25: "it has been 16 since the paper").

이 대비가 전략을 정한다:

| 표면 | 변동성 | 패치 적합성 |
|---|---|---|
| 스케줄러·선점 내부 | 높음 (V1 에서 전면 교체) | 부적합 |
| 블록 크기·해시 구조 | 낮음 (3년 불변) | 중립 |
| 공개 API (`priority`, abort, 설정 플래그) | 낮음~중간 | 적합 (패치 불필요) |
| 커널 백엔드 이름·기본값 | 중간 (세대별 자동 선택) | 설정으로 흡수 |

**전략**:
1. **버전 고정**: vLLM 마이너 버전을 고정하고(S1 이 언급하는 `v0.11` 해시 기본값 변경 같은 동작 변화를 통제), 업그레이드는 분기 1회로 묶는다.
2. **rebase 주기**: 패치를 유지한다면 마이너 업그레이드마다 1회. 패치 1건당 2~16 인시(N1 표).
3. **기여(upstream) 우선**: 필요한 변경이 "앱 상태를 스케줄러에 전달"하는 종류라면(예: 툴 대기 우선순위) 이슈/RFC 로 올리는 편이 유지비가 0 이 된다. 실제로 prefix caching 도 RFC 로 시작됐다(S1 계열 RFC #2614).
4. **포크 금지**: 4개월에 한 번 구조가 바뀌는 코드베이스에서 포크 유지비는 예측 불가다.

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| V1 에서 스왑 선점 경로가 삭제됐다 | 0건 | S25 | "Grep `vllm/v1/` for `swap_out` and there are no hits" | 2026-11-27 |
| block_size 16 은 오래 유지됐다 | 16 | S25 | "The block size is 16, and it has been 16 since the paper" | 2026-11-27 |
| 해시 기본값이 v0.11 에서 바뀌었다 | sha256 | S1 | "As of v0.11, the default hashing algorithm is `sha256`" | 2026-11-27 |

---

## 출처

ID 는 조사 순번이다. 인용되지 않은 번호는 표에서 제외했다. 모든 외부 주장은 본문에서 이 표의 ID 로 참조된다.

| ID | URL | 유형 | 확인일 |
|---|---|---|---|
| S1 | https://docs.vllm.ai/en/stable/design/prefix_caching/ | 공식문서 | 2026-11-27 |
| S3 | https://docs.vllm.ai/en/latest/design/arch_overview/ | 공식문서 | 2026-11-27 |
| S4 | https://docs.vllm.ai/en/stable/configuration/optimization/ | 공식문서 | 2026-11-27 |
| S5 | https://vllm.ai/blog/2025-01-27-v1-alpha-release | 블로그 | 2026-11-27 |
| S6 | https://www.unite.ai/sglang-efficient-execution-of-structured-language-model-programs/ | 논문 | 2026-11-27 |
| S7 | https://github.com/vllm-project/vllm/blob/main/vllm/v1/core/sched/scheduler.py | 코드저장소 | 2026-11-27 |
| S8 | https://madsys.cs.tsinghua.edu.cn/publication/ktransformers-unleashing-the-full-potential-of-cpu/gpu-hybrid-inference-for-moe-models/SOSP25-chen.pdf | 논문 | 2026-11-27 |
| S9 | https://github.com/kvcache-ai/ktransformers/blob/main/doc/en/DeepseekR1_V3_tutorial.md | 코드저장소 | 2026-11-27 |
| S10 | https://github.com/ggml-org/llama.cpp/blob/master/docs/speculative.md | 코드저장소 | 2026-11-27 |
| S11 | https://huggingface.co/reyden009/speculative-decoding-lab/blob/main/paper/paper.md | 논문 | 2026-11-27 |
| S12 | https://arxiv.org/html/2407.08608 | 논문 | 2026-11-27 |
| S13 | https://flashinfer.ai/2024/12/16/flashinfer-v02-release.html | 블로그 | 2026-11-27 |
| S14 | https://github.com/s-lora/S-LoRA | 코드저장소 | 2026-11-27 |
| S15 | https://proceedings.mlsys.org/paper_files/paper/2024/hash/054de805fcceb78a201f5e9d53c85908-Abstract-Conference.html | 논문 | 2026-11-27 |
| S16 | https://arxiv.org/abs/2411.15100 | 논문 | 2026-11-27 |
| S17 | https://arxiv.org/html/2601.04426v2 | 논문 | 2026-11-27 |
| S19 | https://arxiv.org/html/2601.08833 | 논문 | 2026-11-27 |
| S20 | https://arxiv.org/html/2401.09670v2 | 논문 | 2026-11-27 |
| S21 | https://huggingface.co/Qwen/Qwen3-8B-GGUF/blob/main/Qwen3-8B-Q4_K_M.gguf | 코드저장소 | 2026-11-27 |
| S22 | https://localllm.az-arte.com/en/guide/memory-calculation | 블로그 | 2026-11-27 |
| S23 | https://prakashkagitha.github.io/llm-stack-book/07-inference-serving/14-multi-tenant-lora-serving.html | 블로그 | 2026-11-27 |
| S24 | https://moonworklab.com/n-cpu-moe-tuning-30b-16gb-vram/ | 블로그 | 2026-11-27 |
| S25 | https://mlinterviewnotes.com/courses/inference/02-memory-and-kv-cache/02-02-pagedattention.html | 블로그 | 2026-11-27 |
| S26 | https://www.wthrajat.com/blogs/radix-prefix-cache/ | 블로그 | 2026-11-27 |
| S27 | https://docs.vllm.ai/en/stable/api/vllm/v1/core/sched/scheduler/ | 공식문서 | 2026-11-27 |
| S30 | docs/research/16gb-agents/measured/w02/nvidia-smi.txt | 실측 | 2026-11-27 |
| S31 | https://tinker-ai.com/guides/llama-cpp-n-cpu-moe-hybrid-offload-16gb-24gb-vram-ddr5-vs-rtx-5080-super-24gb-5070-super-18gb/ | 블로그 | 2026-11-27 |

---

## 대안 비교

같은 16GB 단일 GPU 에서 네 엔진을 비교한다. 판정 기준은 5 스트림을 유지하면서 유지비가 낮은가다.

| 대안 | 장점 | 단점 | 판정 |
|---|---|---|---|
| vLLM V1 | 5스트림 KV 블록 풀 공유, 스트림당 13,062 token (calc §3); prefix 캐시 16 token 정렬 해시 (S1); xgrammar 내장, TPOT 증가 0.1 ms (S16); KV 부족 시 재계산 선점 + abort API (S3, S27); 커스텀 난이도 낮음 (설정 + API) | MoE 오프로드 없음 | 이 워크로드 적합성 **높음** |
| llama.cpp | GBNF 내장 (S10); `--n-cpu-moe` 네이티브, 16GB 에서 46.2 token/s (S31); 커스텀 난이도 매우 낮음 (플래그) | `n_ctx` 평면 분할로 스트림당 **3,276 token** (16,384 / 5, S11 유도); prefix 캐시가 평면 `n_ctx` 라 토큰 재사용은 호출자 몫 (S25); 선점·취소 없음, 호출자가 스케줄러 (S25) | MoE 쓸 때만 |
| SGLang | 페이지 풀 + radix tree; prefix 캐시 1 token 정밀도 (S26); xgrammar 내장 (S16); 자체 선점 | MoE 오프로드 부분 지원; 커스텀 난이도 중간 | 중간 |
| KTransformers | MoE 오프로드 전용; 자체 선점 | 382 GB DRAM 필요 (S9); KV 배분·prefix 캐시·구조화 출력 자체 구현; 커스텀 난이도 높음 (별도 런타임) | 낮음 |

**읽는 법**: llama.cpp 는 5스트림에서 스트림당 3,276 token 밖에 안 준다(vLLM 의 25 %). 에이전트 1개가 툴 스키마 + 히스토리로 4~8K token 을 쓰는 점을 감안하면 **llama.cpp 단독으로는 5스트림이 성립하지 않는다.** 반면 MoE 30B-A3B 를 쓰고 싶다면 vLLM 경로가 없다 — 이때는 llama.cpp + `--n-cpu-moe` 를 별도 프로세스로 띄우고 5스트림을 포기하는 2-엔진 구성이 현실적이다.

---

## 반증

**주장(지지: S20) | 반증: S19 | 왜 반증인가**

**주장(지지: S20)** — prefill/decode 분리는 지연 목표를 지키면서 처리량을 크게 올린다. DistServe 는 단계별로 다른 GPU 를 배정해 간섭을 없애고, "7.4x more requests or 12.6x tighter SLO" 를 보고한다(S20). 즉 "분리하면 빨라진다"는 주장은 보고서 밖 가설이 아니라 S20 이 직접 지지하는 주장이다.

**반증(S19)** — 같은 GPU 자원을 쓰는 co-location 기준선(`co-2gpus`)과 맞붙이면 순서가 뒤집힌다. S19 는 배치 2~64 전 구간에서 "co-2gpus is achieving the best TTFT performance" 를 관측하고, "performance benefits from prefill–decode disaggregation are not guaranteed" 로 정리한다.

**왜 반증인가** — S20 의 이득은 단일 GPU co-location 을 기준선으로 잰 값이라, GPU 를 2배 쓰는 효과와 분리 자체의 효과가 섞여 있다. S19 는 그 기준선 자체를 문제로 지목한다: DistServe 의 분리 구성은 "requires at least two GPUs" 인데 비교 대상 co-location 은 1대였다. 자원을 같게 맞추면 분리 이득이 사라지고, 16GB 단일 GPU 는 분리할 GPU 자체가 없으므로 이 워크로드에서는 채택 근거가 성립하지 않는다.

| 구분 | 출처ID | 인용문 | 이 워크로드에 주는 의미 |
|---|---|---|---|
| 주장(지지) | S20 | "DistServe assigns prefill and decoding computation to different GPUs" | 분리는 GPU 2대 이상을 전제로 성능 이득을 주장한다 |
| 주장(지지) | S20 | "can serve 7.4x more requests or 12.6x tighter SLO" | 이득의 크기는 단일 GPU co-location 대비 측정값이다 |
| 반증 | S19 | "for all cases of batch sizes, co-2gpus is achieving the best TTFT performance" | 동등 자원에서는 co-location 이 TTFT 에서 이긴다 |
| 반증 | S19 | "performance benefits from prefill–decode disaggregation are not guaranteed" | 이득은 부하·KV 전송 매체에 의존한다 |
| 반증 | S19 | "requires at least two GPUs ... whereas the colocated baseline used only a single GPU" | S20 의 비교 자체가 자원 불균형이다 |

**무엇이 바뀌었나**: N5 를 설정으로 얻을 수 있는 최적화에서 **비채택** 으로 강등했다. 대신 같은 목적(간섭 제거)을 단일 GPU 에서 달성하는 수단인 chunked prefill + decode 우선 배치를 채택하고, 손잡이를 `max_num_batched_tokens` 하나로 좁혔다(S4).

**보조 반증 (LoRA)**: 어댑터 교체 비용이 크다는 직관도 반증됐다 — Punica 는 토큰당 지연 **2 ms** 만 추가하고 처리량 **12배** 를 낸다(S15). 우리 계산에서도 rank-16 어댑터 4개는 144 MiB = KV 예산의 1.6 % 다(N9).

**반증의 한계 (정직하게)**: S19 는 A100 2대 · Llama-3.2-3B 조건이고 16GB 단일 GPU 를 직접 측정한 것이 아니다. 단일 GPU 에서는 분리 자체가 불가능하다는 구조적 논증(S20 의 2대 전제)에 함께 의존한다.

---

## 실측

이번 조사에서 직접 실행한 명령과 출력이다. 경로는 저장소 루트 기준.

**(1) GPU 기준선 재확인** — 명령:

```
nvidia-smi --query-gpu=name,memory.total,memory.used,memory.free,clocks.sm,power.draw --format=csv
```

출력:

```
name, memory.total [MiB], memory.used [MiB], memory.free [MiB], clocks.current.sm [MHz], power.draw [W]
NVIDIA GeForce RTX 5060 Ti, 16311 MiB, 1047 MiB, 15004 MiB, 555 MHz, 17.05 W
```

측정 조건: 유휴 상태(모델 미적재), 드라이버 기본 전력 상태. SM 555 MHz 는 유휴 다운클럭이므로 이 값을 성능 계산에 쓰면 안 된다.
출력 파일: `docs/research/16gb-agents/measured/w02/nvidia-smi.txt` (S30, 선행 wave 산출물 — 같은 값을 재확인했다).

**(2) 5스트림 예산 계산** — 명령:

```
python -c "MiB=1048576;free=15004;w=5027784512/MiB;print('weights MiB %.1f'%w);kv=free-w-1024;print('kv pool MiB %.1f'%kv);print('kv/token KiB %.0f'%(147456/1024));slot=kv*MiB/147456;print('slots bf16 %.0f'%slot);print('block KiB %.0f blocks %.0f'%(147456*16/1024, kv*MiB/(147456*16)));s5=slot/5;print('per stream bf16 %.0f'%s5);print('out@8k %.0f'%(s5-8192));print('out@4k %.0f'%(s5-4096));print('slots fp8 %.0f'%(kv*MiB/73728));print('per stream fp8 %.0f'%(kv*MiB/73728/5));print('shared save %d'%(4*1536))"
```

출력:

```
weights MiB 4794.9
kv pool MiB 9185.1
kv/token KiB 144
slots bf16 65316
block KiB 2304 blocks 4082
per stream bf16 13063
out@8k 4871
out@4k 8967
slots fp8 130633
per stream fp8 26127
shared save 6144
```

출력 파일: `docs/research/16gb-agents/calc/concurrency.md` §1~§3 및 §7.
입력값: `V_free` 15,004 MiB(S30 실측), `W` 5,027,784,512 B(S21), `G` 1,024 MiB(가정), `k` 147,456 B/token(S22).
출력값: KV 풀 **9,185.1 MiB**, 슬롯 **65,316 token**(block 정렬 후 65,312), 스트림당 **13,063 token**.

**하지 않은 것 (명시)**: 엔진을 띄워 token/s 를 재는 측정은 하지 않았다. 이 조사의 쓰기 범위가 `B06-fork.md` 와 `calc/concurrency.md` 두 파일뿐이어서 `measured/w06/` 아래에 새 출력 파일을 만들 수 없었다. 제약이 없으면 다음 검증 1·2번을 실행해 `measured/w06/` 에 저장하는 것이 맞다.

---

## 미해결

| # | 항목 | 이유 | 차단요인 | 해소방법 |
|---|---|---|---|---|
| 1 | SM 12.0(소비자 Blackwell)에서 선택되는 attention 백엔드 | FA3 는 `sm_90a` 전용(S12), FlashInfer 는 SM 12.0 을 지원 목록에 넣지만(S13) vLLM 의 자동 선택 규칙은 SM 10.0 이상 = FA4 수준으로만 서술되어 소비자 SM 12.0 이 그 범위에 드는지 명시가 없다 | 이 PC 에 vLLM 기동 기록이 없다 | 기동 로그의 attention backend 줄과 `--help` 의 `--attention-backend` 선택지 확인 |
| 2 | 5 동시 스트림에서 추측 디코딩의 실제 배수 | S11 의 모든 수치가 batch 1 조건이다. batch 5 에서는 대역폭 포화(calc §5 합계 89.1 token/s)로 이득이 줄 것으로 추론되나 측정값이 없다 | 동일 조건 A/B 실행 필요 | `--speculative-config` on/off x 5 동시 부하로 TTFT·TPOT·token/s 비교 |
| 3 | `G`(CUDA 컨텍스트 + graph/workspace) 1,024 MiB 가정의 오차 | vLLM 문서가 transient 메모리 + 안전 여유를 남긴다고만 쓰고 수치를 주지 않는다(S4) | 기동 로그 없음 | 로그의 `GPU KV cache size: N tokens` 줄을 읽어 실측 `G` 역산 |
| 4 | 이 워크로드의 실제 prefix cache 적중률 | S6 의 52.4 % / 74.1 % 는 Chatbot Arena 트래픽이고 우리 툴콜 패턴이 아니다 | 5스트림 부하 재현 필요 | `rate(vllm:prefix_cache_hits[5m]) / rate(vllm:prefix_cache_queries[5m])` 1시간 수집 |
| 5 | 16 token 정렬이 1 token 정밀도 대비 잃는 적중률 | 계산으로는 프롬프트 8,192 token 에서 0.18 %p 미만(15/8,192)이나 실측이 없다 | SGLang 과 동일 부하 비교 필요 | 같은 프롬프트셋을 vLLM·SGLang 에 넣고 적중 token 수 비교 |
| 6 | XGrammar-2 가 vLLM 에 통합됐는가 | S17 은 SGLang·MLC 에서 평가했고 vLLM 통합을 명시하지 않는다. vLLM 문서는 backend auto/xgrammar 선택만 서술한다 | vLLM 릴리스 노트 미확인 | 설치된 xgrammar 버전과 vLLM 릴리스 노트 대조 |
| 7 | MoE 30B-A3B 를 5스트림으로 돌릴 때의 KV 예산 | S31 은 batch 1 측정이고 KV 점유를 보고하지 않는다 | 실측 필요 | `--n-cpu-moe` 별로 `-c` 를 키우며 5 동시 요청 OOM 경계 탐색 |

---

## 다음 검증

우선순위 순. 각 항목은 실행 명령과 판정 기준을 함께 둔다.

**V1. 백엔드·KV 실측 (미해결 1, 3)**

```
vllm serve Qwen/Qwen3-8B --max-model-len 16384 --scheduling-policy priority --kv-cache-dtype fp8 --enable-lora --max-loras 4
```

판정: 기동 로그에 (a) attention backend 이름, (b) `GPU KV cache size: N tokens` 가 찍혀야 한다. (b) 로 `G` 를 역산해 calc §1 의 9,185.1 MiB 와 비교한다. 차이가 512 MiB 를 넘으면 calc 를 갱신한다.

**V2. 5 스트림 부하 A/B (미해결 2, 4, 5)**

```
vllm bench serve --model Qwen/Qwen3-8B --num-prompts 200 --max-concurrency 5 --random-input-len 8192 --random-output-len 1024
```

판정: (a) `vllm:num_preemptions` 가 0 이어야 한다 — 0 이 아니면 calc 의 13,063 token/스트림 가정이 틀렸다. (b) prefix 적중률과 TPOT 를 기록한다. (c) 같은 조건으로 `--speculative-config` 를 켜고 끈 두 번을 돌려 배수를 낸다.

**V3. 툴 대기 abort 경로 검증 (N11 의 b 등급이 성립하는지)**

1) 요청 전송 → 2) 스트림 중간에 클라이언트 소켓 강제 종료 → 3) 5초 후 같은 prefix 로 재전송

판정: 3) 의 TTFT 가 1) 과 비슷하면 재-prefill 이 없는 것이므로 (c) 패치 불필요가 확정된다. 3) 의 TTFT 가 1) 의 2배 이상이면 축출이 일어난 것이므로 N11 판단을 재검토한다.

**V4. MoE 대안 비교 (미해결 7)**

```
llama-server -m Qwen3-30B-A3B-Q4_K_M.gguf -ngl 99 --n-cpu-moe 20 -c 40960 -np 5
```

판정: `-np 5` 에서 스트림당 ctx = 40,960 / 5 = 8,192 token 이 확보되는지, 5 동시 요청에서 decode 합계가 dense 8B 의 89.1 token/s 상한을 넘는지 확인한다. 넘으면 MoE 경로가 이 워크로드의 정답이다.

**V5. 업스트림 패치 필요성 재판정 (N12)**

V3 결과가 패치 불필요면 (c) 등급을 0건으로 내린다. 그 경우 커스터마이징 전체가 (a)+(b) 로 닫히고 분기별 rebase 작업이 사라진다.

---

## CANON 대조 및 재검산 (2026-11-28)

대조 기준: `docs/CANON.md`(2026-11-28, 41행). 2026-11-27 선행 리서치이므로 본문 수치는 덮어쓰지 않고 차이만 병기한다.

| 지표 | 값·단위 [provenance] | 조건 | 출처 | CANON 대응 | 판정 |
|---|---|---|---|---|---|
| 5스트림 KV 풀 | 9,185.1 MiB [계산] | V_free 15,004 − W 4,794.9 − G 1,024 | calc/concurrency §1 | CANON M-05 163,840 토큰 예산과 다른 산식 | 대상 다름 |
| 스트림당 디코드 천장 | 17.8 tok/s, ITL 56.1 ms [계산] | 448 GB/s ÷ 5.0278 GB ÷ 5, 8K | calc §5 | CANON L-08 ITL 25.63/27.48 ms [실측] 24k×5 | 이론 천장 vs 실측 |
| VRAM 총량/사용 | 16,311 / 1,047 MiB [실측] | 유휴 2026-11-27 | measured/w02/nvidia-smi.txt (B06 실측 1) | CANON M-01 16,311 / 806 MiB(2026-11-28T18:08:53+09:00) | 사용량 차 241 MiB, 스냅샷 시점 차이 |

## 정정 이력

| 날짜 | 이전값 → 새값 | 근거 |
|---|---|---|
| 2026-11-28 | (절 없음) → `## CANON 대조`·`## 정정 이력` 추가. 본문 수치 변경 0건 | w07 CANON 대조 지시 |
| 2026-11-28 | 슬롯 65,316·스트림당 13,063(스크립트) → 65,312·13,062(block 정렬) 재검산 일치 | calc §2·§3. 본문에 두 값 병기됨 |