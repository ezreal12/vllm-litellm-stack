# vLLM 네이티브 엔진 코어 — 요청 생명주기·스케줄러·KV·15K×5

- 작성: 2026-12-04, task `w3` (wave 1)
- 대상: vLLM **v0.11.0**(현재 운영), **v0.19.1**, **v0.20.2**(0.20 계열 최신 패치)
- 목적: vLLM을 블랙박스로 쓰지 않고, 요청이 어디서 어떻게 토큰 예산·KV 블록·preempt를 거치는지 소스로 설명한다. 15K×5에서 무엇이 TTFT·ITL·VRAM을 지배하는지 분리한다.
- 실행 범위: **GPU 실험·서버 기동·프로파일링 0건**. 아래 수치는 (a) 소스 상수, (b) 기존 `docs/JOURNAL.md` 실측 기록, (c) 산술 추정(`추정` 라벨) 중 하나다. 새로 측정한 값은 없다.

## 0. 다섯 줄 요약

1. vLLM V1에는 "prefill 단계"와 "decode 단계"가 따로 없다. 각 요청의 `num_computed_tokens`를 `num_tokens_with_spec`까지 따라잡히게 매 step 토큰을 배정한다. chunked prefill·prefix caching·spec decode가 모두 이 하나의 규칙으로 처리된다. (`vllm/v1/core/sched/scheduler.py:352-362`)
2. 한 step의 토큰 예산은 `max_num_batched_tokens`(기본 2048)이고, 동시 실행 요청 상한은 `max_num_seqs`(기본 128)다. 5동시에서는 `max_num_seqs`가 병목이 아니라 **2048 토큰 예산**과 KV 여유가 병목이다. (`vllm/config/scheduler.py:42-44`, `scheduler.py:106-111`)
3. KV는 `block_size` 토큰 단위 물리 블록으로 관리한다. `allocate_slots()`가 여유 블록보다 많이 필요하면 `None`을 돌려주고, 스케줄러는 실행 중 요청을 preempt한다. preempt된 요청은 `num_computed_tokens=0`으로 리셋되어 **이미 계산한 prefill을 버린다**. (`kv_cache_manager.py:395-397`, `scheduler.py:965-985`)
4. APC는 **가득 찬 블록만** 재사용한다. 마지막 토큰은 logits를 위해 다시 계산하므로 `max_cache_hit_length = num_tokens - 1`이고, 한 블록을 통째로 다시 계산할 수 있다. (`kv_cache_manager.py:202-213`)
5. 15K×5에서 `max_num_batched_tokens=2048`이면 prefill 토큰 76,800개를 최소 38 step에 나눠 처리한다. 기존 실측 TTFT p95 28,698 ms는 이 직렬화와 일치하는 크기다. (`docs/JOURNAL.md:742-744`)

## 1. 버전 고정과 소스 위치

| 표기 | 버전 | commit SHA | 로컬 스냅샷 | 공개 URL |
|---|---|---|---|---|
| V11 | v0.11.0 | `b8b302cde434df8c9289a2b465406b47ebab1c2d` | `docs/research/2026-12-bottleneck/sources/vllm-core/` | https://github.com/vllm-project/vllm/tree/v0.11.0 |
| V19 | v0.19.1 | `b1388b1fbf5aaef47937fabe98931211684666a6` | `.opencode/state/ornith-iquest/w3/src/v0.19.1/` | https://github.com/vllm-project/vllm/tree/v0.19.1 |
| V20 | v0.20.2 | `bc150f50299199599673614f80d12a196f377655` | `.opencode/state/ornith-iquest/w3/src/v0.20.2/` | https://github.com/vllm-project/vllm/tree/v0.20.2 |

아래 라인 번호는 **V20 기준**이다. V11은 로컬 스냅샷 라인 번호를 따로 적었다. V19는 같은 파일을 내려받아 존재만 확인했고, 함수 구조는 V20과 같다(V19 `scheduler.py` 106,038바이트 / V20 105,736바이트).

### 인용 ID

| ID | V20 경로 | raw URL |
|---|---|---|
| S1 | `vllm/v1/core/sched/scheduler.py` | https://raw.githubusercontent.com/vllm-project/vllm/v0.20.2/vllm/v1/core/sched/scheduler.py |
| S2 | `vllm/v1/core/kv_cache_manager.py` | https://raw.githubusercontent.com/vllm-project/vllm/v0.20.2/vllm/v1/core/kv_cache_manager.py |
| S3 | `vllm/v1/worker/gpu_model_runner.py` | https://raw.githubusercontent.com/vllm-project/vllm/v0.20.2/vllm/v1/worker/gpu_model_runner.py |
| S4 | `vllm/config/scheduler.py` | https://raw.githubusercontent.com/vllm-project/vllm/v0.20.2/vllm/config/scheduler.py |
| S5 | `vllm/v1/engine/input_processor.py` | https://raw.githubusercontent.com/vllm-project/vllm/v0.20.2/vllm/v1/engine/input_processor.py |
| S6 | `vllm/v1/engine/core.py` | https://raw.githubusercontent.com/vllm-project/vllm/v0.20.2/vllm/v1/engine/core.py |
| S7 | `vllm/v1/sample/sampler.py` | https://raw.githubusercontent.com/vllm-project/vllm/v0.20.2/vllm/v1/sample/sampler.py |
| S8 | `vllm/v1/engine/detokenizer.py` | https://raw.githubusercontent.com/vllm-project/vllm/v0.20.2/vllm/v1/engine/detokenizer.py |
| S9 | `vllm/v1/attention/backends/flash_attn.py` | https://raw.githubusercontent.com/vllm-project/vllm/v0.20.2/vllm/v1/attention/backends/flash_attn.py |
| S10 | `vllm/v1/worker/gpu_worker.py` | https://raw.githubusercontent.com/vllm-project/vllm/v0.20.2/vllm/v1/worker/gpu_worker.py |
| S11 | `vllm/v1/core/block_pool.py` | https://raw.githubusercontent.com/vllm-project/vllm/v0.20.2/vllm/v1/core/block_pool.py |
| S12 | `vllm/v1/core/kv_cache_utils.py` | https://raw.githubusercontent.com/vllm-project/vllm/v0.20.2/vllm/v1/core/kv_cache_utils.py |
| S13 | `vllm/entrypoints/openai/chat_completion/serving.py` | https://raw.githubusercontent.com/vllm-project/vllm/v0.20.2/vllm/entrypoints/openai/chat_completion/serving.py |
| S14 | `vllm/entrypoints/openai/cli_args.py` | https://raw.githubusercontent.com/vllm-project/vllm/v0.20.2/vllm/entrypoints/openai/cli_args.py |

---

## 2. 요청 생명주기 (API → tokenizer → scheduler → KV → model runner → sampler → detokenizer)

### 2.1 API 수신과 파서 선택

OpenAI 호환 chat 요청은 `vllm/entrypoints/openai/chat_completion/serving.py`에서 받는다. 서버는 요청마다 tool parser와 reasoning parser를 `ParserManager`로 고른다. (`S13:102`, `S13:131-137`)

- tool parser 이름은 `--tool-call-parser`로 받는다. `--tool-parser`는 v0.20.2 CLI에 **없다**. (`S14:109-122`, `S14:374`)
- `--enable-auto-tool-choice`가 없으면 parser를 만들어도 자동 tool 호출 경로를 타지 않는다. (`S13:1430`)

### 2.2 입력 전처리와 토큰화

`InputProcessor.process_inputs()`가 요청을 엔진 내부 `EngineCoreRequest`로 바꾼다. (`S5:234`)

- `tokenizer`는 renderer에서 얻는다. (`S5:75-79`)
- `max_tokens`가 없으면 `max_model_len - seq_len`으로 채운다. 즉 "남은 컨텍스트 전체"가 기본 출력 상한이 될 수 있다. (`S5:307-311`)
- prompt token id가 tokenizer/모델 vocab 범위를 넘는지 검사한다. 멀티모달 토큰과 tokenizer vocab이 다를 수 있기 때문이다. (`S5:458-472`)

### 2.3 스케줄러가 step마다 토큰을 배정

`EngineCore.step()`은 `schedule()` → `execute_model()` → `sample_tokens()` → `update_from_output()` 순서로 한 step을 끝낸다. (`S6:402-431`)

스케줄러는 요청별로 "아직 계산되지 않은 토큰 수"를 계산한다.

```
num_new_tokens = num_tokens_with_spec + num_output_placeholders - num_computed_tokens
```
(`S1:408-412`)

즉 prefill/decode 구분이 아니라 `num_computed_tokens`를 따라잡는 방식이다. `long_prefill_token_threshold`가 켜져 있으면 긴 prefill을 그 값으로 자르고, 남은 토큰 예산으로 다시 자른다. (`S1:413-415`) `max_model_len`도 넘지 않게 자른다. (`S1:419-421`)

### 2.4 KV 캐시 관리자가 블록을 할당

스케줄러는 요청을 실행 목록에 넣기 전에 `kv_cache_manager.allocate_slots(request, num_new_tokens, num_lookahead_tokens=...)`를 호출한다. (`S1:465-471`)

`allocate_slots()`는:

1. prefix hit로 재사용할 computed 블록을 합쳐 `num_tokens_need_slot`을 구하고, (`S2:360-373`)
2. 필요한 블록 수가 free 블록보다 크면 **`None`을 반환**하고, (`S2:395-397`)
3. 아니면 computed 블록을 `touch()`로 보호한 뒤 새 블록을 할당하고, (`S2:399-417`)
4. 캐시에는 `request.num_tokens`까지만 커밋한다(거부될 수 있는 draft 토큰 제외). (`S2:424-430`)

### 2.5 모델 러너가 입력 텐서와 attention metadata를 만든다

`GPUModelRunner.execute_model()`이 step을 실행한다. (`S3:3787`)

- `_prepare_inputs()`가 `input_ids`, `positions`, `slot_mapping`을 만든다. (`S3:1776`)
- block table을 커밋하고 (`S3:1796`), `slot_mapping`을 계산한다. (`S3:1997`)
- attention backend에는 `block_table_tensor`와 `slot_mapping`이 전달된다. (`S3:2183-2184`)

FlashAttention backend는 `flash_attn_varlen_func(..., seqused_k=..., block_table=..., causal=...)`로 paged KV를 읽는다. (`S9:682`, `S9:797-810`) prefill과 decode가 같은 커널 계열을 쓰고, `causal`·`seqused_k`·`max_query_len`만 달라진다.

### 2.6 샘플러가 다음 토큰을 고른다

`Sampler.forward()`가 logits를 float32로 올리고 logits processor를 적용한 뒤 `sample()`을 부른다. (`S7:68-97`) `sample()`은 greedy면 `argmax`, 아니면 temperature/top-k/top-p 경로를 탄다. (`S7:232-283`)

### 2.7 detokenizer가 텍스트로 바꾼다

`IncrementalDetokenizer.from_new_request()`가 fast tokenizer면 `FastIncrementalDetokenizer`, 아니면 `SlowIncrementalDetokenizer`를 고른다. (`S8:30-65`) `update()`가 토큰을 누적하고 `get_next_output_text()`가 delta 텍스트를 돌려준다. (`S8:41-46`)

### 2.8 생명주기 표

| 단계 | 담당 | 근거 |
|---|---|---|
| HTTP/JSON 수신, parser 선택 | OpenAI chat serving | `S13:102`, `S13:131-137` |
| tokenize, max_tokens 보정, vocab 검사 | `InputProcessor.process_inputs` | `S5:234`, `S5:307-311`, `S5:458-472` |
| step 시작 | `EngineCore.step` | `S6:402` |
| 토큰 예산 배정 | `Scheduler.schedule` | `S1:352`, `S1:371`, `S1:408-415` |
| KV 블록 할당/prefix hit | `KVCacheManager.allocate_slots` | `S2:265`, `S2:360-397` |
| 입력 텐서·attention metadata | `GPUModelRunner.execute_model` | `S3:3787`, `S3:1776`, `S3:2183-2184` |
| attention | FlashAttention backend | `S9:682`, `S9:797-810` |
| 다음 토큰 | `Sampler.sample` | `S7:232` |
| 텍스트 delta | `IncrementalDetokenizer` | `S8:30-65` |
| 스케줄 상태 갱신 | `Scheduler.update_from_output` | `S6:427` |

---

## 3. 스케줄러: 토큰 예산·continuous batching·chunked prefill

### 3.1 예산과 상한

- `max_num_running_reqs = max_num_seqs` (`S1:106`)
- `max_num_scheduled_tokens = max_num_batched_tokens` (`S1:107-111`)
- V20 기본값: `max_num_batched_tokens=2048`, `max_num_seqs=128` (`S4:42-44`)
- `enable_chunked_prefill`의 V20 기본값은 **True**다. (`S4:84`)

V11은 정적 기본값이 `None`이었고 `SchedulerConfig.__post_init__`에서 채웠다. `max_num_seqs` 미지정 시 128, chunked prefill이 켜져 있으면 `max_num_batched_tokens=2048`, 꺼져 있으면 `max(max_model_len, 2048)`이다. (`V11 vllm/config/scheduler.py:32-38`, `:80`, `:168-199`)

### 3.2 실행 순서: RUNNING 먼저, WAITING 다음

매 step은 `token_budget`으로 시작한다. (`S1:371`) 먼저 `self.running`을 순회하며 예산을 나눠 준다. (`S1:389`) RUNNING을 다 돌고 예산이 남으면 `self.waiting`을 순회한다. (`S1:571-572`)

- WAITING 루프는 `len(self.running) == max_num_running_reqs`이면 새 요청을 넣지 않는다. (`S1:572`)
- 스케줄 불가 요청은 `continue`로 건너뛰고 뒤 요청을 먼저 넣을 수 있다. 즉 엄격한 FCFS는 아니다. (`S1:458-462`)
- 총 배정 토큰이 예산을 넘지 않는지 assert로 확인한다. (`S1:863-866`)

### 3.3 chunked prefill 분기

chunked prefill이 **꺼져 있고** 새 토큰이 남은 예산보다 크면, 그 요청은 이번 step에서 건너뛴다. (`S1:685-692`)

켜져 있으면 `num_new_tokens = min(num_new_tokens, token_budget)`으로 자른다. (`S1:692`) 스케줄 후 `num_computed_tokens`를 배정량만큼 전진시켜 다음 step에서 남은 prefill을 바로 이어간다. (`S1:987-1003`)

이 구조 때문에 `max_num_batched_tokens=2048`은 "한 번에 2048 토큰까지만 계산"이라는 **직렬화 상한**이 된다. 15,360 토큰 프롬프트 하나는 8 chunk(15,360/2,048=7.5)로 나뉜다. 5개면 76,800/2,048=37.5 → 최소 38 step이다. (`추정`, 산술)

### 3.4 continuous batching이 ITL에 주는 효과

RUNNING 우선 정책은 이미 decode 중인 요청에 매 step 1토큰씩 먼저 배정한다. 그래서 긴 prefill이 섞여도 decode 요청이 완전히 멈추지 않는다. (`S1:389-415`) 다만 prefill이 예산을 거의 다 쓰면 decode에 남는 예산이 줄어 ITL이 나빠질 수 있다. 이 트레이드오프는 `max_num_batched_tokens`를 키우면 완화되지만, 한 step의 compute와 activation memory가 커진다. (`추정`)

---

## 4. KV 캐시: 블록·prefix caching·단편화

### 4.1 블록 단위

KV는 `block_size` 토큰을 담는 물리 블록으로 나뉘고, 요청별 block table이 토큰→블록 매핑을 담는다. V11 PagedAttention 주석은 "Each block can contain up to block_size tokens"라고 명시한다. (`V11 vllm/attention/ops/paged_attn.py:32-38`)

블록 수는 `available_memory // page_size // num_layers`로 계산한다. (`S12:813-827`) `num_gpu_blocks_override`가 있으면 이 값을 덮어쓴다. (`S12:808-810`)

### 4.2 prefix caching (APC)

`get_computed_blocks()`는 prefix caching이 꺼져 있거나 요청이 prefix cache read를 건너뛰면 빈 결과를 돌려준다. (`S2:195-200`)

켜져 있으면:

- `max_cache_hit_length = request.num_tokens - 1`로 마지막 토큰을 일부러 다시 계산한다(logits 확보). (`S2:202-208`)
- `find_longest_cache_hit(request.block_hashes, max_cache_hit_length)`로 가장 긴 hit를 찾는다. (`S2:209-213`)
- 블록 정렬 제약 때문에 마지막 한 토큰 때문에 **블록 하나를 통째로** 다시 계산할 수 있다. (`S2:204-207`)

vLLM 문서도 "We only cache full blocks"라고 못박는다. (https://docs.vllm.ai/en/v0.20.2/design/prefix_caching.html, fetched 2026-12-04)

### 4.3 free와 eviction

`free(request)`는 요청 블록을 역순으로 해제해 꼬리 블록이 먼저 evict되게 한다. (`S2:437-447`) V11 구현도 같은 주석을 갖는다. (`V11 vllm/v1/core/kv_cache_manager.py:306-314`)

블록 풀은 free 큐와 `cached_block_hash_to_block`을 유지한다. `get_new_blocks(n)`은 free 큐에서 꺼내고, 캐싱이 켜져 있으면 해시 메타데이터를 지운다. 해제는 ref count가 0이 된 블록만 free 큐 뒤에 붙인다. (`S11:121-151`, `S11:257-284`, `S11:338-353`)

### 4.4 단편화

할당 단위가 `block_size` 토큰이므로 시퀀스마다 최대 `block_size-1` 토큰의 내부 단편화가 생긴다. (`추정`) prefix가 같은 요청끼리는 블록을 공유해 중복 할당이 줄지만, prefix가 다르면 공유되지 않는다. (`S11:121-151`)

---

## 5. OOM과 preempt 경로

### 5.1 preempt는 prefill을 버린다

`allocate_slots()`가 `None`을 반환하면 스케줄러는 preempt를 시도한다. (`S1:477-506`)

- priority 정책이면 `(priority, arrival_time)`이 가장 큰 요청을, FCFS면 `self.running.pop()`으로 꼬리 요청을 고른다. (`S1:479-504`)
- `_preempt_request()`는 KV와 encoder cache를 free하고, `request.num_computed_tokens = 0`으로 리셋한 뒤 waiting 큐 맨 앞에 넣는다. (`S1:965-985`)
- 따라서 preempt된 요청은 **이미 계산한 prefill을 처음부터 다시 계산**한다. (`추정`, `S1:977`)

이것이 KV 압박 시 TTFT와 큐 대기가 튀는 직접 원인이다. 5동시 15K에서 free가 부족하면 요청끼리 서로의 prefill을 버리며 재계산 루프에 들어갈 수 있다.

### 5.2 시작 시 메모리 프로파일

`GPUWorker.determine_available_memory()`가 dummy forward로 peak memory를 재고 KV 예산을 정한다. (`S10:332-370`)

- `kv_cache_memory_bytes`를 직접 주면 프로파일 결과 대신 그 값을 KV 예산으로 쓴다. `gpu_memory_utilization`을 무시한다. (`S10:344-362`)
- 아니면 `available_kv_cache_memory = requested_memory - non_kv_cache_memory`로 계산한다. (`S10:421-422`)
- `non_kv_cache_memory`에는 weights, peak activation, non-torch memory, **CUDA graph memory**가 모두 들어간다. (`S10:624-628`)

즉 CUDA graph를 켜면 KV 예산이 줄어든다. 16GB에서 util 0.90이면 free가 306MiB까지 내려간 기록이 있다. (`docs/JOURNAL.md:86`) 이 상태에서 graph capture를 늘리면 OOM 위험이 커진다.

### 5.3 OOM 시 로그가 알려주는 것

vLLM은 시작 시 free/requested/actual usage를 Gib 단위로 출력하고, `--kv-cache-memory=<값>`으로 맞추라고 안내한다. (`S10:641-660`)

- `requested_memory`는 `gpu_memory_utilization × total_memory`다. (`V11 vllm/v1/worker/gpu_worker.py:183-195`)
- 시작 free가 requested보다 작으면 즉시 `ValueError`로 실패한다. (`V11 vllm/v1/worker/gpu_worker.py:183-195`)

---

## 6. 15K×5에서 TTFT·ITL·VRAM

### 6.1 chunked prefill: TTFT를 지배하는 직렬화

조건: `max_num_batched_tokens=2048`, 프롬프트 15,360 토큰 5개, APC off.

- 요청 1개 prefill chunk 수 = ceil(15,360/2,048) = 8
- 5개 총 prefill 토큰 = 76,800
- 최소 step 수 = ceil(76,800/2,048) = 38
- 실측 TTFT p95 28,698 ms를 38 step으로 나누면 step당 약 755 ms다. (`추정`, `docs/JOURNAL.md:742-744`)

즉 "모델이 느리다"가 아니라 **2048 예산으로 76,800 토큰을 직렬화하는 구조**가 TTFT를 만든다. `max_num_batched_tokens`를 키우면 step 수는 줄지만, 한 step의 activation과 attention compute가 커져 ITL·VRAM이 나빠질 수 있다.

### 6.2 continuous batching: ITL

5개가 모두 prefill 중이면 decode할 요청이 없어 ITL은 의미가 없다. 하나라도 decode에 들어가면 RUNNING 우선 정책이 매 step 1토큰을 먼저 배정한다. (`S1:389-415`)

실측: 5동시 14,924 토큰, util 0.90, batch 2048에서 ITL p95 26.758 ms. (`docs/JOURNAL.md:85`) 같은 조건의 28.7초 케이스 ITL은 기록에 없다(미확인).

### 6.3 APC: 실제 prefill 토큰을 줄이는 유일한 레버

APC는 공유 prefix의 KV를 재사용해 **prefill 토큰 자체를 줄인다**. (`S2:183-223`) 다만 full block만 캐시하고 마지막 토큰은 다시 계산한다. (`S2:202-213`)

실측: 16k 공유 prefix에서 cold TTFT p95 6,415.74 ms → warm 41.42 ms, hit ratio 0.9976. (`docs/JOURNAL.md:360`) 5개 세션이 같은 시스템 프롬프트를 쓰면 15K×5의 TTFT를 크게 낮출 수 있다. 반대로 prefix가 모두 다르면 APC 효과는 0이다.

### 6.4 CUDA graph: ITL을 줄이고 VRAM을 먹는다

V20 문서의 기본 모드는 `FULL_AND_PIECEWISE`다. uniform decode는 full graph, prefill/mixed는 piecewise graph를 쓴다. (https://docs.vllm.ai/en/v0.20.2/design/cuda_graphs.html, fetched 2026-12-04)

- decode graph는 kernel launch 오버헤드를 줄여 ITL에 유리하다.
- graph capture 메모리는 `non_kv_cache_memory`에 포함되어 KV 예산을 줄인다. (`S10:624-628`)
- 16GB에서 free가 306MiB인 상태라면 graph capture가 OOM을 유발할 수 있다. (`docs/JOURNAL.md:86`)

### 6.5 VRAM 산술 (5×15,360 = 76,800 토큰)

KV bytes/token = `2 × layers × kv_heads × head_dim × bytes_per_elem`.

| 모델 | layers | KV heads | head_dim | KV/token | 5×15K KV | 비고 |
|---|---:|---:|---:|---:|---:|---|
| Qwen2.5-Coder-7B | 28 | 4 | 128 | 56 KiB | 4.10 GiB | 현재 운영(AWQ) |
| IQuest-Coder-V1-7B | 14 | 8 | 128 | 56 KiB | 4.10 GiB | `IQuest-Coder-V1-7B-Instruct/config.json` |
| IQuest-Coder-V1-14B | 28 | 8 | 128 | 112 KiB | 8.20 GiB | `IQuest-Coder-V1-14B-Instruct/config.json` |
| Ornith-1.0-9B | 8 full attn | 4 | 256 | 32 KiB | 2.34 GiB | full attention 층만. linear state 별도 |

- 계산식과 Coder-7B 값은 기존 문서와 일치한다. (`docs/2026-12-coding-agent-llm-shortlist.md:321-326`)
- Ornith는 32층 중 8층만 full attention이고 나머지 24층은 linear attention이다. linear recurrent state는 위 KV에 포함되지 않는다. 정확한 크기는 기동 로그의 `GPU KV cache size`로 확인해야 한다(**미확인**). (`deepreinforce-ai/Ornith-1.0-9B/config.json`)
- 위 표는 KV만이다. weights·activation·CUDA graph·linear state를 더해야 실제 VRAM이 된다.

---

## 7. 한계와 미확인

- **미확인**: V19와 V20의 라인 단위 diff. 아래 인용은 V20 기준이고, V19는 같은 파일의 존재만 확인했다.
- **미확인**: Ornith linear attention state의 정확한 바이트. config의 `linear_num_key_heads=16`, `linear_num_value_heads=32`, `linear_key_head_dim=128`, `linear_value_head_dim=128`로 구조는 확인했지만, vLLM의 실제 state 할당량은 기동 로그 없이 단정하지 않는다.
- **미확인**: 28.7초 케이스의 ITL p95. JOURNAL에 없다.
- **한계**: 6.1의 step당 755ms는 28,698ms를 38로 나눈 평균이며, 실제 step 시간은 chunk 위치·attention 길이에 따라 달라진다.
- **반증 조건**: `max_num_batched_tokens`를 4096/8192로 올렸을 때 TTFT가 38 step 비례로 줄지 않으면, 병목은 토큰 예산이 아니라 attention compute나 KV 대역폭이다.

## 8. 공식 URL

- vLLM v0.20.2 release: https://github.com/vllm-project/vllm/releases/tag/v0.20.2 (2026-05-10)
- vLLM v0.19.1 release: https://github.com/vllm-project/vllm/releases/tag/v0.19.1 (2026-04-18)
- vLLM v0.11.0 tree: https://github.com/vllm-project/vllm/tree/v0.11.0
- APC 문서: https://docs.vllm.ai/en/v0.20.2/features/automatic_prefix_caching.html
- prefix caching 설계: https://docs.vllm.ai/en/v0.20.2/design/prefix_caching.html
- PagedAttention 설계: https://docs.vllm.ai/en/v0.20.2/design/paged_attention.html
- CUDA Graphs 설계: https://docs.vllm.ai/en/v0.20.2/design/cuda_graphs.html
- GPU 설치 문서: https://docs.vllm.ai/en/v0.20.2/getting_started/installation/gpu.html

## 9. 이번 Attempt 검증 메모 (2026-12-04)

- 위 문서는 v0.20.2 스냅샷(`.opencode/state/ornith-iquest/w3/src/v0.20.2/`)과 v0.11.0 스냅샷(`docs/research/2026-12-bottleneck/sources/vllm-core/`)을 직접 읽고 작성했다.
- 핵심 인용 재확인: S1:352(schedule), S1:371(token_budget), S1:389(running loop), S1:685-692(chunked prefill), S1:965-985(preempt), S2:265(allocate_slots), S2:395-397(None), S2:183-213(APC), S4:63(max_num_seqs).
- 수치 재확인: 5×15,360 = 76,800 토큰, 2,048 예산 → 최소 38 step, 기존 실측 TTFT p95 28,698 ms(`docs/JOURNAL.md:742-744`).
- 이 문서는 GPU 실행 없이 소스·기존 실측 기록·산술 추정만 사용했다.
