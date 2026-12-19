# B-apc — Automatic Prefix Caching (vLLM v0.11.0)

- 기준: vLLM `v0.11.0`, commit `b8b302cde434df8c9289a2b465406b47ebab1c2d`
- 수집일: 2026-12-02
- 원문 스냅샷: `sources/vllm-features/vllm__v1__core__kv_cache_manager.py`, `...__block_pool.py`, `...__config__cache.py`, `docs__design__prefix_caching.md`, `docs__features__automatic_prefix_caching.md`
- 표기: [S#]는 이 문서 말미의 출처 목록. 수치는 새로 만들지 않고 기존 파일:줄 또는 원문 코드만 인용한다.

## 1. 질문

1. vLLM v0.11.0의 APC는 **무엇을 키로** KV 블록을 재사용하는가?
2. **어떤 조건**에서 적중하며, `prefix_cache_queries`/`prefix_cache_hits`는 각각 무엇을 세는가?
3. 적중이 **KV 절감**과 TTFT에 어떻게 연결되는가?
4. 우리 환경(RTX 5060 Ti 16GB, sm_120, vLLM v0.11.0, Qwen2.5-7B-Instruct-AWQ, 32k, 5 slots)에서 무엇을 측정·설정해야 하는가?

## 2. 방법

- v0.11.0 태그의 `vllm/v1/core/kv_cache_manager.py`, `block_pool.py`, `config/cache.py`를 원문 그대로 받아 저장하고, 관련 심볼을 `grep`으로 찾아 **원문 줄번호**를 확인했다.
- 설계 문서 `docs/design/prefix_caching.md`와 기능 문서 `docs/features/automatic_prefix_caching.md`를 대조했다.
- 실행·서버 기동·벤치마크는 하지 않았다. 기존 측정은 `docs/perf-baseline-2026-11-30.md`와 `docs/research/2026-11-agentic-ide/gaps.md`의 기록만 인용했다.

## 3. 근거

### 3.1 블록 해시: 부모 해시 + 블록 토큰 + extra

APC는 블록을 **해시로 식별**한다. 해시 구성은 부모 블록 해시, 현재 블록 토큰, 그리고 LoRA ID·멀티모달 입력 해시·cache salt 같은 extra hash다 [S1]. 따라서 "같은 토큰"만으로는 부딪히지 않고, **앞선 prefix까지 같은** 블록만 같은 키가 된다 [S1].

```text
Block 2: |<------- prefix ------>| |<--- block tokens --->|
```

- 전체 블록만 캐시한다. 부분 블록은 캐시하지 않는다 [S2].
- 해시 키는 100% 충돌-free가 아니며, 다중 테넌트에서는 SHA256 사용을 권고한다. 비용은 토큰당 약 100–200ns, 50k 토큰에서 약 6ms라고 문서가 밝힌다 [S2]. 이 수치는 vLLM 문서의 수치이며 우리 환경 실측이 아니다.

### 3.2 조회와 적중

새 요청이 오면 `get_computed_blocks()`가 `request.block_hashes`로 `find_longest_cache_hit()`을 호출한다 [S3]. 적중 길이는 `request.num_tokens - 1`로 제한된다. 마지막 토큰의 logits를 얻으려면 최소 한 토큰은 다시 계산해야 하기 때문이다 [S3]. 또한 `allocate_slots()`가 `num_computed_tokens`를 블록 크기에 맞추므로, 마지막 블록은 통째로 재계산될 수 있다 [S3].

`get_computed_blocks()`는 다음 조건에서 즉시 빈 결과를 돌려준다 [S3].

- `enable_caching`이 꺼져 있음
- 요청의 `sampling_params.prompt_logprobs`가 설정됨

즉 **prompt logprobs 요청은 APC를 타지 않는다** [S3].

### 3.3 적중 조건 요약

| 조건 | 근거 |
|---|---|
| V1 엔진에서 기본 활성화 | `enable_prefix_caching` 설명이 "Enabled by default for V1" [S4] |
| full block 단위 | "We only cache full blocks." [S2] |
| 부모 해시 + 블록 토큰 + extra hash 일치 | [S1] |
| `prompt_logprobs` 없음 | [S3] |
| 해당 블록이 evict/reset되지 않음 | [S5], [S6] |
| 요청 블록 해시가 블록 테이블에 존재 | [S3], [S5] |

### 3.4 공유와 eviction

적중한 블록은 `touch()`로 `ref_cnt`를 1 올리고, free queue에 있으면 제거해 eviction 후보에서 뺀다 [S5]. 요청이 끝나면 `free_blocks()`가 `ref_cnt`를 감소시키고 0이 된 블록만 free queue tail에 넣는다 [S6]. free는 **역순**으로 이루어져, 더 많은 토큰을 해시한 tail 블록이 먼저 evict된다 [S6], [S7].

새 블록을 꺼낼 때 free queue head가 cached block이면 `_maybe_evict_cached_block()`이 해시 매핑에서 제거하고 `reset_hash()`한다 [S5]. 즉 eviction은 **LRU head**에서 일어나고, 해시를 잃은 블록은 다시 적중할 수 없다 [S5], [S7].

v1 블록 테이블은 append-only라서, 같은 해시의 블록이 중복으로 캐시될 수 있다. 이 중복은 요청이 free될 때 제거된다 [S7]. 따라서 "동일 prefix는 항상 정확히 1개 블록"이라고 단정하면 안 된다.

### 3.5 `prefix_cache_queries` / `prefix_cache_hits`의 정의

`PrefixCacheStats`는 다음을 센다 [S8].

- `requests`: 이번 업데이트의 요청 수
- `queries`: **캐시에서 조회한 토큰 수**. 코드는 `queries += request.num_tokens`로 전체 프롬프트 토큰을 더한다 [S3], [S8].
- `hits`: **적중한 토큰 수**. 코드는 `hits += num_new_computed_tokens` [S3], [S8].

Prometheus에서는 `vllm:prefix_cache_queries`와 `vllm:prefix_cache_hits`가 각각 토큰 단위 counter로 노출된다 [S9]. 로그의 "Prefix cache hit rate"는 최근 1k KV-cache block query 구간의 hit rate다 [S10]. PromQL로는 `rate(hits[5m]) / rate(queries[5m])` 형태를 권장한다 [S10].

**주의**: `queries`는 전체 프롬프트 토큰인데 `hits`는 `num_tokens - 1` 상한과 full-block 정렬을 받는다 [S3]. 따라서 적중률은 구조적으로 100%에 도달하지 않는다. 적중률만 보고 "APC가 안 된다"고 판정하면 안 되고, `hits`의 절대 증가와 TTFT를 같이 봐야 한다.

### 3.6 KV 절감의 의미

APC는 **prefill 재계산을 줄이는** 기능이지, 요청 1개의 KV를 압축하는 기능이 아니다 [S11]. 동일 prefix를 쓰는 요청이 여러 개면 그 prefix 블록은 `ref_cnt`로 공유되어 요청마다 새 KV를 만들지 않는다 [S5], [S6]. 다만 append-only 중복 블록 예외가 있고 [S7], eviction되면 재계산한다. 따라서 "VRAM free가 늘어난다"는 식의 절감은 성립하지 않는다. 우리 기준선에서도 APC와 무관하게 VRAM free 282 MiB로 실패였다 (`docs/perf-baseline-2026-11-30.md:34`).

### 3.7 기존 측정과의 대조

- 24k 동시 5스트림 콜드 1라운드 TTFT p95 5830.36ms, 웜 2–3라운드 약 487ms로 **약 12배** 차이가 났고, 문서는 그 원인을 prefix 캐시로 지목한다 (`docs/perf-baseline-2026-11-30.md:65`). 이는 APC가 prefill TTFT를 크게 줄일 수 있음을 보여주는 기존 측정이다.
- 같은 기준선에서 ITL p95는 27.14/27.44/28.88ms였고 (`docs/perf-baseline-2026-11-30.md:30`), APC는 decode를 줄이지 않는다는 문서 설명과 방향이 맞는다 [S11].
- 기존 vLLM 0.11.0 스택은 `Qwen/Qwen2.5-7B-Instruct-AWQ`, 32k, 5 slots, RTX 5060 Ti 16GB다 (`docs/research/2026-11-speed/W09-workload.md:5`).

## 4. 우리 환경 적용

1. **APC는 기본값을 유지한다.** V1에서 기본 활성화이므로 [S4], 별도 플래그를 끄지 않는 한 켜져 있다. 다만 `--no-enable-prefix-caching`이 설정됐는지 기동 로그/`vllm:cache_config_info`로 확인해야 한다 [S9].
2. **5세션 공통 system prompt를 고정한다.** APC는 부모 해시까지 같아야 하므로, system prompt·툴 정의·첫 사용자 메시지 순서가 세션마다 동일해야 적중한다 [S1]. 무작위 prefix, 세션별 랜덤 salt, 가변 날짜/ID를 프롬프트 앞에 넣으면 적중이 깨진다.
3. **측정은 `hits` 절대량 + TTFT로 한다.** `queries`가 전체 토큰이라 적중률이 낮게 보인다 [S3], [S8]. 5세션 반복 시 `vllm:prefix_cache_hits` 증가와 TTFT p95 하락을 함께 본다.
4. **prompt logprobs를 쓰는 요청은 APC 대상에서 분리한다.** 해당 요청은 캐시를 타지 않는다 [S3].
5. **VRAM 대책으로 APC를 기대하지 않는다.** APC는 prefill 재계산을 줄이지만 KV 예산 자체를 늘리지 않는다 [S11]. VRAM free 282 MiB 문제는 별도 과제다 (`docs/perf-baseline-2026-11-30.md:34`).
6. **reset 여부를 확인한다.** `reset_prefix_cache()`는 사용 중 블록이 있으면 실패하고, 성공 시 모든 해시를 지운다 [S6]. 벤치마크 사이에 캐시를 지웠다면 콜드/웜 비교가 달라진다.

## 5. 한계

- **prefill만** 줄인다. decode/ITL에는 이득이 없다 [S11].
- full block 단위이고 마지막 토큰은 재계산하므로 [S2], [S3], 짧은 프롬프트나 블록 경계가 나쁜 프롬프트는 적중률이 낮다.
- KV 압력이 높으면 free queue head에서 evict되어 적중이 사라진다 [S5], [S7]. 5동시 24k처럼 KV를 많이 쓰는 워크로드에서 특히 그렇다.
- 하이브리드(Mamba/GDN) 모델에서는 APC가 사실상 no-op이거나 페이지 정렬 때문에 캐시가 붕괴한다는 이슈가 있다 [S12], [S13].
- 대기 요청이 매 스케줄 step마다 `find_longest_cache_hit`을 다시 도는 오버헤드가 보고됐다 [S14]. 이는 정확성 문제는 아니지만 KV 압력이 높을 때 스케줄러 CPU를 쓴다.
- 해시 충돌 가능성과 multi-tenant 보안 문제가 있어 SHA256/salt가 권고된다 [S2]. 우리 단일 사용자 환경에서는 기본 hash로도 되지만, 외부 사용자와 캐시를 공유하면 salt가 필요하다.

## 6. 반증

- **반증 1**: 동일 프롬프트를 연속 2회 보냈는데 `vllm:prefix_cache_hits`가 증가하지 않고 TTFT도 그대로다. → APC가 꺼졌거나, 프롬프트가 full block 정렬이 아니거나, `prompt_logprobs` 요청이거나, 캐시가 reset/evict된 것이다 [S3], [S5], [S6].
- **반증 2**: `hits`는 증가하는데 TTFT가 줄지 않는다. → prefill이 병목이 아니거나(출력이 길거나 queue가 지배적), 다른 병목이 TTFT를 지배하는 것이다 [S11]. 이 경우 APC를 TTFT 레버로 쓰면 안 된다.
- **반증 3**: decode ITL이 APC 켜짐/꺼짐에 따라 달라진다. → 문서상 APC는 decode를 줄이지 않으므로 [S11], 그 차이는 다른 요인(배치 구성, 클럭, 캐시 상태)일 가능성이 크다.
- **반증 4**: 하이브리드 모델에서 `hits`가 계속 0이다. → 실제로 APC no-op 이슈가 보고된 사례가 있다 [S13]. 이 경우 모델 구조/페이지 정렬을 먼저 확인해야 한다.

## 7. 결정 영향

1. **TTFT 개선 수단으로 APC를 1순위에 둔다.** 단, 공통 prefix가 실제로 존재할 때만이다. 5세션 에이전트 워크로드에서 system prompt/tool schema를 고정하는 것은 비용이 거의 없고 [S1]에 직접 대응한다.
2. **APC를 VRAM 절감 수단으로 채택하지 않는다.** VRAM free 실패(`docs/perf-baseline-2026-11-30.md:34`)는 KV 예산·문맥·동시성 문제로 남는다.
3. **성능 판정 지표를 `hits` + TTFT p95로 고정한다.** 적중률만으로 판정하지 않는다 [S3], [S8].
4. **하이브리드 모델로 후보를 넓힐 때 APC 기대치를 재검증한다.** no-op/붕괴 이슈가 있으므로 [S12], [S13], 모델 교체 시 APC 이득을 다시 측정해야 한다.

## 출처

- [S1] `docs/design/prefix_caching.md:5`, `:17-19` — "we hash each kv-cache block by the tokens in the block and the tokens in the prefix before the block"; "Parent hash value"; "Block tokens"; "Extra hashes". 스냅샷 `sources/vllm-features/docs__design__prefix_caching.md`.
- [S2] `docs/design/prefix_caching.md:22`, `:26` — "We only cache full blocks."; SHA256 "about 100-200ns per token (~6ms for 50k tokens of context)".
- [S3] `sources/vllm-features/vllm__v1__core__kv_cache_manager.py:169-189` — `prompt_logprobs` skip, `max_cache_hit_length = request.num_tokens - 1`, `find_longest_cache_hit`, `queries += request.num_tokens`, `hits += num_new_computed_tokens`.
- [S4] `sources/vllm-features/vllm__config__cache.py:79-82` — "Whether to enable prefix caching. Enabled by default for V1."
- [S5] `sources/vllm-features/vllm__v1__core__block_pool.py:286-308`, `:322-336` — `_maybe_evict_cached_block`, `reset_hash`, `touch`/`ref_cnt`.
- [S6] `sources/vllm-features/vllm__v1__core__block_pool.py:338-352`, `:355-376` — `free_blocks` ref_cnt 감소, free queue tail, `reset_prefix_cache`.
- [S7] `docs/design/prefix_caching.md:144-145`, `:192`, `:196`, `:200-204` — touch/evict, append-only 중복, free reverse, LRU eviction.
- [S8] `vllm/v1/metrics/stats.py` `PrefixCacheStats` — `requests`, `queries`, `hits` 정의. 스냅샷 `S-quant-backends-metrics.md` §S19.
- [S9] `vllm/v1/metrics/loggers.py` — `vllm:prefix_cache_queries`, `vllm:prefix_cache_hits`, `vllm:kv_cache_usage_perc`. 스냅샷 `S-quant-backends-metrics.md` §S23.
- [S10] `docs/design/metrics.md` — "hit rate - i.e. the number of hits per query"; "1k most recent queries"; PromQL `rate(cache_query_hit[5m]) / rate(cache_query_total[5m])`. 스냅샷 `S-quant-backends-metrics.md` §S22.
- [S11] `docs/features/automatic_prefix_caching.md:25` — "APC only reduces the time of processing the queries (the prefilling phase) and does not reduce the time of generating new tokens".
- [S12] GitHub #54458 (open) — "Prefix caching becomes near-useless." `sources/vllm-features/issues-2026-12-02.md`.
- [S13] GitHub #54504 (open) — "vllm:prefix_cache_hits_total stays at 0". 같은 파일.
- [S14] GitHub #61604 (open) — "find_longest_cache_hit runs again on every step". 같은 파일.
- 기존 측정: `docs/perf-baseline-2026-11-30.md:30`, `:34`, `:65`; `docs/research/2026-11-speed/W09-workload.md:5`.
