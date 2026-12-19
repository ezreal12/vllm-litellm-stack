# B-prefill-cost — vLLM v0.11.0 prefill 비용: prompt 토큰 비례 구간과 축소 레버

- 대상 버전: **vLLM v0.11.0**, tag `v0.11.0`, commit `b8b302cde434df8c9289a2b465406b47ebab1c2d` (2025-10-10), fetch 2026-12-02.
- main 대비 delta: **미확인(not checked)**. 위 SHA 소스만 근거.
- 실행 금지 준수: 프로파일링·벤치마크 실행 없음. 정적 분석 + 알고리즘 해석.

## 출처 목록

| ID | path (sources/vllm-core/ 기준) | 비고 |
|---|---|---|
| S1 | `vllm/v1/engine/processor.py` | 입력 전처리(tokenize) |
| S2 | `vllm/v1/worker/gpu_model_runner.py` | 입력 텐서 준비 / 버퍼 크기 |
| S3 | `vllm/v1/attention/backends/flash_attn.py` | prefill attention 경로 |
| S4 | `vllm/model_executor/layers/quantization/utils/w8a8_utils.py` | per-token w8a8 GEMM/DQ |
| S5 | `vllm/v1/core/sched/scheduler.py` | chunked prefill 분할 |
| S6 | `vllm/config/scheduler.py` | 토큰 예산 기본값 |
| S7 | `vllm/v1/core/kv_cache_manager.py` | prefix 캐시 재사용 |
| S8 | `vllm/v1/worker/gpu_worker.py` | warmup / profile_run |
| S9 | `AGENTS.md` (repo root) | 우리 환경 |

---

## 1. 질문

prefill에서 prompt 토큰 수에 **비례(또는 초선형)** 하는 비용 구간은 무엇인가? 그중 실행 환경에서 줄일 수 있는 레버는 무엇인가?

## 2. 방법

- v0.11.0 소스를 스냅샷 후 read/grep 정적 분석. 경로별 `path:line` 인용.
- "토큰 수에 비례" 주장은 코드가 토큰 루프/텐서 차원에 그대로 매핑되는지로 확인하고, 알고리즘 복잡도(attention의 이차항)는 교과서적 사실이므로 `추정`으로 명시.
- 실행 측정 없음(금지 범위).

## 3. 근거

### 3.1 입력 처리 (prompt 길이에 비례)

- 요청 처리 진입점 `process_inputs()`는 `input_preprocessor.preprocess()`로 텍스트 프롬프트를 토큰화하고, 멀티모달이면 토큰을 확장한다. `[S1] processor.py:373-381`
- 토큰화/전처리는 본질적으로 prompt 토큰 수에 선형인 CPU 작업이다. `추정`, `[S1] processor.py:373-381`
- `max_tokens` 미지정 시 `max_model_len - seq_len`으로 채운다(seq_len = prompt 토큰/임베드 길이). `[S1] processor.py:410-415`

### 3.2 배치 입력 준비 (스케줄된 토큰 수에 비례)

- 모델 러너 버퍼는 `max_num_tokens = max_num_batched_tokens`, `max_num_reqs = max_num_seqs`로 **미리 고정 할당**된다. `[S2] gpu_model_runner.py:219-220`
- `_prepare_inputs()`는 `total_num_scheduled_tokens` 크기의 `input_ids`, `positions`, `slot_mapping`을 만든다(`req_indices`, `positions_np`, `token_indices`). `[S2] gpu_model_runner.py:935-985`
- 즉 매 step CPU측 준비 비용은 그 step에 스케줄된 토큰 수에 비례한다. `추정`, `[S2] gpu_model_runner.py:935-985`
- 입력 버퍼 할당도 `max_num_tokens`를 따른다. `[S2] gpu_model_runner.py:345-351`

### 3.3 attention (prefill은 시퀀스 길이에 초선형)

- prefill에서 K/V는 `slot_mapping`으로 paged cache에 기록된 뒤, `flash_attn_varlen_func`가 `cu_seqlens_q`, `seqused_k`, `max_seqlen_q`, `block_table`, `causal=True`로 attention을 수행한다. `[S3] flash_attn.py:498-507`, `[S3] flash_attn.py:516-546`
- causal self-attention에서 한 시퀀스의 prefill 연산량은 대략 O(L²·d)(L=prompt 길이)이고, decode는 토큰당 O(L·d)다. **이는 알고리즘 사실이며 본 문서의 실행 측정치는 아니다.** `추정`, `[S3] flash_attn.py:526-539`
- 즉 prompt 길이가 2배면 attention 항은 약 4배가 될 수 있어, prefill TTFT의 초선형 성분의 주 원인이다. `추정`

### 3.4 MLP / GEMM (스케줄된 토큰 수에 선형)

- 모든 스케줄 토큰은 각 transformer layer의 선형/MLP GEMM을 통과하므로, MLP 비용은 토큰 수에 선형이다. `추정`
- warmup도 `max_num_batched_tokens` 크기(`_dummy_run(size)`)로 커널을 예열한다는 점이 토큰 수 기준임을 뒷받침한다. `[S8] gpu_worker.py:320-335`
- step당 총 토큰은 스케줄러의 `token_budget`으로 상한이 걸린다. `[S5] scheduler.py:198`, `[S5] scheduler.py:544-546`

### 3.5 양자화 / dequant (가중치 vs 활성화)

- 가중치 dequant는 `per_tensor_dequantize()`처럼 가중치 텐서 크기에 비례하며, 이는 **prompt 토큰 수와 무관**하다(로드/상수 비용). `[S4] w8a8_utils.py:76-81`
- 반면 per-token w8a8 경로는 `torch_per_token_w8a8_scaled_mm`이 입력(qinput) 행 수(=토큰 수)에 대해 fused GEMM+DQ를 수행하므로 **토큰 수에 비례**한다. `[S4] w8a8_utils.py:245-272`
- `torch_channelwise_w8a8_scaled_mm`은 `scale_a`를 토큰 축으로 narrow해 적용한다(활성화 스케일이 토큰별). `[S4] w8a8_utils.py:299-317`
- 따라서 양자화는 (a) 가중치 고정비, (b) 토큰 비례 활성화 quant/dequant GEMM 두 부분으로 나뉜다. `추정`, `[S4] w8a8_utils.py:76-81`, `[S4] w8a8_utils.py:245-272`

### 3.6 줄일 수 있는 레버

1. **chunked prefill**: 긴 prompt를 `token_budget` 단위로 잘라 여러 step에 나눈다. 총 prefill 연산은 줄지 않지만, step당 작업과 다른 요청과의 인터리빙이 바뀌어 ITL/동시성이 개선된다. `[S5] scheduler.py:437-438`, `[S6] scheduler.py:80-82`
2. **prefix 캐시**: 공통 접두 블록을 재사용해 **실제 prefill 토큰 수 자체를 줄인다**(가장 직접적 절감). `[S7] kv_cache_manager.py:154-191`
3. **`max_num_batched_tokens`**: 작게 하면 step당 토큰(=MLP/attention 선형항)이 줄고 TTFT는 늘며, 크게 하면 반대. `[S6] scheduler.py:171-199`
4. **양자화(w8a8/fp8)**: GEMM 처리량을 높여 토큰당 비용을 낮춘다. KV dtype fp8은 메모리 절감이 주목적. `[S4] w8a8_utils.py:245-272`, `[S6] cache.py:53-60`
5. **KV dtype/블록**: attention의 K/V 메모리 폭을 줄여 대역폭 병목을 완화. `[S6] cache.py:53-60`

## 4. 우리 환경 적용

- 우리 환경: 단일 16GB GPU, 5세션 동시, 컨텍스트 분포 미정의, "5×32k 동시 + free 1GiB"는 16-bit KV로 불가. `[S9] AGENTS.md:12-13`
- prompt가 길수록 attention의 O(L²) 항이 TTFT를 지배할 가능성이 크고, 16GB에서는 KV 메모리가 동시성을 제한한다. 따라서 (1) prefix 캐시로 중복 prefill 제거, (2) `max_num_batched_tokens`로 step당 토큰 상한, (3) 양자화로 토큰당 연산 단가 절감 순으로 우선 적용하는 것이 합리적이다. `추정`, `[S7] kv_cache_manager.py:154-191`, `[S6] scheduler.py:171-199`
- 다만 어떤 항이 실제 지배적인지는 실행 프로파일이 필요하며, 본 조사는 금지 범위라 측정하지 않았다. `[S9] AGENTS.md:12`

## 5. 한계 및 반증

- **한계**: 실행 측정이 없어 "attention 지배 / MLP 지배"를 이 문서만으로 단정할 수 없다. O(L²)는 코드+알고리즘 해석이며 수치가 아니다.
- **한계**: `main` 대비 delta 미확인.
- **한계**: vLLM은 fused kernel·CUDA graph·chunked prefill로 실제 비용이 단순 복잡도와 다를 수 있다. warmup이 `max_num_batched_tokens` 크기로 이루어지는 점만 확인했다. `[S8] gpu_worker.py:320-335`
- **반증 조건**: 실측에서 prompt 길이 증가에 대해 TTFT가 거의 선형이면 attention O(L²) 지배 가정이 약화되고, 대역폭/토큰화가 병목일 수 있다. 그 경우 레버는 토큰화/입력 파이프라인·KV 대역폭 쪽으로 이동한다.

## 6. 결정 영향

- prefill 최적화의 1순위는 **prefix 캐시**(실제 토큰 절감)이고, 2순위는 `max_num_batched_tokens`(step당 토큰 상한), 3순위는 양자화(토큰당 단가)다. `[S7] kv_cache_manager.py:154-191`, `[S6] scheduler.py:171-199`, `[S4] w8a8_utils.py:245-272`
- 5동시 TTFT p95 실험은 prompt 길이 분포를 고정하고, prefix 캐시 on/off와 `max_num_batched_tokens`를 변수로 두어야 원인 분리가 된다. `[S9] AGENTS.md:12`
- KV dtype·`max_model_len`은 prefill 연산이 아니라 동시성 상한을 바꾸므로, prefill 레버와 분리해 실험해야 한다. `[S6] cache.py:53-60`
