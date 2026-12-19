# B-kv-manager — vLLM v0.11.0 KV 캐시: 블록 할당, PagedAttention, 단편화, 메모리 예약, max_model_len

- 대상 버전: **vLLM v0.11.0**, tag `v0.11.0`, commit `b8b302cde434df8c9289a2b465406b47ebab1c2d` (2025-10-10), fetch 2026-12-02.
- main 대비 delta: **미확인(not checked)**. 위 SHA 소스만 근거로 한다.
- 실행 금지 준수: 서버·벤치마크·프로파일링 실행 없음. 정적 분석만.

## 출처 목록

| ID | path (sources/vllm-core/ 기준) | 비고 |
|---|---|---|
| S1 | `vllm/v1/core/kv_cache_manager.py` | allocate_slots / prefix hit |
| S2 | `vllm/v1/core/block_pool.py` | free queue / eviction / usage |
| S3 | `vllm/v1/core/kv_cache_utils.py` | num_blocks 계산 / override |
| S4 | `vllm/attention/ops/paged_attn.py` | paged KV shape / block_table |
| S5 | `vllm/v1/attention/backends/flash_attn.py` | flash attn block_table 경로 |
| S6 | `vllm/config/cache.py` | block_size / gpu_memory_utilization |
| S7 | `vllm/v1/worker/gpu_worker.py` | 메모리 프로파일·예약 |
| S8 | `vllm/config/model.py` | max_model_len 검증 |
| S9 | `AGENTS.md` (repo root) | 우리 환경 |

---

## 1. 질문

V1 KV 캐시는 블록을 어떻게 할당·회수하며, PagedAttention과 prefix 캐시가 단편화를 어떻게 다루는가? `gpu_memory_utilization` 예약과 `max_model_len` 검증이 실제 동시성(가용 KV)에 어떻게 작용하는가?

## 2. 방법

- v0.11.0 커밋 소스를 스냅샷으로 저장 후 read/grep 정적 분석.
- 모든 수치·동작은 `path:line`으로 인용. 메모리 계산식은 소스에 있는 것만 사용하고, 파생 추정은 `추정` 라벨.
- 실행 측정 없음(금지 범위).

## 3. 근거

### 3.1 블록 단위 PagedAttention

- KV 캐시는 `block_size`개 토큰을 담는 물리 블록들로 구성되고, 시퀀스별 `block_tables`가 "토큰 → 물리 블록" 매핑을 담는다. 주석: "Each block can contain up to block_size tokens." `[S4] paged_attn.py:32-38`
- KV 캐시 텐서 형상은 `(2, num_blocks, block_size * num_kv_heads * head_size)`다. `[S4] paged_attn.py:48-55`
- 토큰의 K/V는 `slot_mapping`을 이용해 paged cache에 분산 기록된다(`reshape_and_cache`). `[S4] paged_attn.py:74-93`
- V1의 attention 실행은 `block_table`과 `seqused_k`를 받아 varlen flash attention으로 수행한다. `[S5] flash_attn.py:516-546`

### 3.2 블록 할당 경로 (`allocate_slots`)

- 요청에 필요한 슬롯 수는 `min(num_computed_tokens + num_new_tokens + num_lookahead_tokens, max_model_len)`이다. `[S1] kv_cache_manager.py:253-262`
- 필요한 블록 수를 coordinator로 계산하고, **여유 블록보다 많이 필요하면 `None`을 반환**해 스케줄러가 선점하도록 한다. `[S1] kv_cache_manager.py:264-273`
- prefix hit로 재사용하는 computed 블록은 `touch()`로 참조 카운트를 올려 eviction 대상에서 보호한다. `[S1] kv_cache_manager.py:275-277`
- 그다음 신규 블록을 할당하고, `min(computed+new, request.num_tokens)`까지만 캐시에 커밋한다(거부될 수 있는 draft 토큰 제외). `[S1] kv_cache_manager.py:288-302`
- 요청 해제 시 꼬리 블록이 먼저 evict되도록 역순으로 free한다. `[S1] kv_cache_manager.py:306-314`

### 3.3 블록 풀과 단편화

- free 블록은 **eviction 순서**를 가진 큐로 관리되고, `cached_block_hash_to_block`이 prefix 해시→블록 매핑을 담는다. `[S2] block_pool.py:121-151`
- `get_new_blocks(n)`은 free 큐에서 꺼내며, 캐싱이 켜져 있으면 각 블록의 해시 메타데이터를 지워 evict한다. `[S2] block_pool.py:257-284`
- 블록 해제는 참조 카운트를 줄이고 0이 된 블록만 free 큐 **뒤에** 붙인다(즉 나중에 evict). `[S2] block_pool.py:338-353`
- `touch`는 free 큐에 있던(ref_cnt=0) 블록을 큐에서 빼고 ref_cnt를 올린다(공유 prefix 보호). `[S2] block_pool.py:322-336`
- 사용률은 `1 - free/total`(null 블록 1개 제외)로 계산한다. `[S2] block_pool.py:393-404`
- **단편화 특성(해석)**: 할당 단위가 `block_size` 토큰이라 시퀀스당 최대 `block_size-1` 토큰의 내부 단편화가 생긴다. prefix 캐시는 동일 접두 블록을 공유해 중복 할당을 줄이지만, 서로 다른 접두는 공유되지 않는다. `추정`, `[S4] paged_attn.py:32-38`, `[S2] block_pool.py:121-151`

### 3.4 prefix 캐시 히트

- prefix 캐싱이 켜져 있고 prompt logprobs를 요구하지 않을 때만 캐시 조회를 한다. `[S1] kv_cache_manager.py:167-172`
- `max_cache_hit_length = num_tokens - 1`로 마지막 토큰은 일부러 재계산한다(logits 확보). 블록 정렬 제약 때문에 한 블록을 통째로 재계산할 수 있다. `[S1] kv_cache_manager.py:174-183`
- 실제 히트 블록은 `find_longest_cache_hit(block_hashes, ...)`로 찾는다. `[S1] kv_cache_manager.py:181-191`

### 3.5 `gpu_memory_utilization` 예약

- 기본값 **0.9**. `[S6] cache.py:43-50`
- `requested_memory = total_memory * gpu_memory_utilization`. 시작 시 free 메모리가 이보다 작으면 **ValueError**로 즉시 실패한다. `[S7] gpu_worker.py:183-195`
- 프로파일 실행 후 `available_kv_cache_memory = requested_memory - non_kv_cache_memory`로 KV 예산을 정한다. `[S7] gpu_worker.py:279-280`
- `kv_cache_memory_bytes`를 직접 주면 gpu_memory_utilization을 **무시**하고 그 값을 KV 예산으로 쓴다. `[S7] gpu_worker.py:235-252`, `[S6] cache.py:121-128`

### 3.6 블록 수와 동시성

- `num_blocks = available_memory // page_size // num_layers`. `[S3] kv_cache_utils.py:813-827`
- `num_gpu_blocks_override`가 있으면 계산값을 덮어쓴다. `[S3] kv_cache_utils.py:798-810`
- 최대 동시성은 `num_blocks / num_block_per_request`로 추정된다(요청당 필요 블록 수로 나눔). `[S3] kv_cache_utils.py:780-795`
- `block_size`는 정적 기본값이 없고 플랫폼이 설정하며, CUDA는 최대 32까지만 지원한다. `[S6] cache.py:36-42`

### 3.7 `max_model_len` 검증

- 사용자가 지정하지 않으면 HF config에서 유도한 값을 쓴다. `[S8] model.py:1870-1871`
- 사용자 값이 유도값보다 크면, `model_max_length` 이내면 허용하되, 그렇지 않으면 `VLLM_ALLOW_LONG_MAX_MODEL_LEN` 없이는 **ValueError**다. `[S8] model.py:1880-1911`
- 경고: RoPE 모델에서 유도 길이를 넘는 위치는 nan, 절대 위치 임베딩은 CUDA out-of-bounds를 유발한다. `[S8] model.py:1899-1905`

## 4. 우리 환경 적용

- 우리 환경: 단일 16GB GPU, 5세션 동시 요구, "5×32k 동시 + free 1GiB"는 16-bit KV로 불가(util 0.90: KV 165,456·free 306 / util 0.70: KV 105,232·free 3,697). `[S9] AGENTS.md:13`
- 위 수치는 util 0.90이 사실상 KV를 최대로 쓰지만 free가 거의 없어(306) OOM/단편화 여유가 없다는 뜻이다. `추정`, `[S9] AGENTS.md:13`
- 따라서 이 환경의 1차 레버는 (a) `max_model_len`을 요구 컨텍스트에 맞게 낮추기, (b) KV dtype을 fp8로 낮추기, (c) prefix 캐시로 공통 접두 재사용, (d) `gpu_memory_utilization`을 낮춰 free 확보다. `[S6] cache.py:53-60`, `[S1] kv_cache_manager.py:154-191`, `[S6] cache.py:43-50`
- `block_size`를 키우면 블록 수는 줄지만 내부 단편화가 커지고, 작게 하면 매핑 오버헤드가 커진다. 16GB에서 5동시 실험 시 block_size를 고정·기록해야 한다. `추정`, `[S6] cache.py:36-42`

## 5. 한계 및 반증

- **한계**: 실행 측정 없음. `[S9]`의 KV 수치는 기존 기록 인용이며 새로 측정하지 않았다.
- **한계**: `num_blocks`는 `available_memory // page_size // num_layers`라는 단순식이라, 실제 활성화/그래프 메모리 변동은 profiling 시점 값에 의존한다(주석도 "other processes 변동 시 오류" 경고). `[S3] kv_cache_utils.py:813-827`, `[S7] gpu_worker.py:269-278`
- **한계**: main 대비 delta 미확인.
- **반증 조건**: 실제 5동시에서 KV 단편화로 인한 preemption이 관측되지 않고 free가 충분하면, "KV 예산이 동시성 상한"이라는 본 문서의 우선순위는 약화되고 compute/스케줄러 쪽이 병목이 된다.

## 6. 결정 영향

- `max_model_len`은 KV 블록 수요를 직접 결정하므로, 5동시 요구 컨텍스트를 수치로 고정하기 전에는 실험 설계 불가. `[S9] AGENTS.md:12`
- `gpu_memory_utilization`/`kv_cache_memory_bytes`는 "KV 예산" 결정 손잡이이며, free 확보 없이는 preemption→prefill 재계산으로 TTFT가 튄다. `[S7] gpu_worker.py:279-280`, `[S1] kv_cache_manager.py:264-273`
- prefix 캐시 on/off와 `block_size`는 단편화·재사용률을 좌우하므로, 5동시 벤치 전에 고정해야 비교가 성립한다. `[S1] kv_cache_manager.py:154-191`, `[S6] cache.py:36-42`
