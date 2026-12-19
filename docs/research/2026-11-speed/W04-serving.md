# W04 · LLM 서빙 최적화 기법 조사 — vLLM 0.11.0 / 16GB 단일 GPU

- 조사일 2026-11-28 · 접근일 2026-11-28 (모든 출처 동일)
- 증거 ID: **E061~E075** (arXiv 원문 10 · vLLM 0.11.0 공식문서 3 · GitHub 2). 그 밖에 확인한 4건은 번호를 부여하지 않고 `## 출처` 부록에 같은 7필드로 적었다.
- 대상 스택: vLLM 0.11.0(`vllm/vllm-openai:v0.11.0`) · Qwen/Qwen2.5-7B-Instruct-AWQ · 32k ctx · 5 slots · RTX 5060 Ti 16GB · Windows 11 + WSL2 · GPU_MEM_UTIL 0.90 · `--max-num-batched-tokens 2048` · `--enforce-eager`
- baseline(부모 제공): TTFT 21,300 ms(실측, CANON L-06), 단일 스트림 약 60 tok/s(인용, CANON TP-01), 5동시 합산 59.2 tok/s(미측정, CANON TP-08), 5동시 24k 합산 27.31 tok/s(실측, CANON TP-06)·2k 28.89(CANON TP-07). 구 29.6~34.9는 V11 문서 기재값

## 결론 요약

1. **우리 baseline은 두 개의 서로 다른 병목을 동시에 보여준다.** 단일 60 tok/s는 문서 표기(CANON TP-01, 인용·조건 미표기)이고 5동시 59.2 tok/s는 우리 측정이 아니므로(CANON TP-08, 미측정) 둘을 나눠 배칭 이득을 계산할 수 없다. 우리 실측 5동시는 24k 27.31, 2k 28.89 tok/s다(CANON TP-06·TP-07). 반면 TTFT 21,300 ms는 콜드(L-07)와 prefill 스케줄링(TP-04)이 겹친 값이다. 처방이 다르다.
2. **TTFT에는 prefill 경로 3개만 유효하다**: `max-num-batched-tokens` 상향(E072), prefix caching(E066), 그리고 (단일 GPU에서는 불가한) prefill/decode 분리(E068). Speculative decoding 계열은 전부 decode 전용이라 TTFT에 무효다.
3. **decode 처리량에는 speculative decoding이 유일한 큰 지렛대다.** 다만 vLLM 구현은 논문 수치보다 낮게 나온다는 것이 공식 문서에 명시돼 있다(E074). 가중치 추가가 0인 n-gram(E064)을 먼저, EAGLE-3(E062)는 지원 확인 후.
4. **`--max-num-batched-tokens 2048`이 현재 설정의 최악점이다.** vLLM 공식 문서가 "2048은 ITL을 좋게 하고, 값이 클수록 TTFT가 좋아진다"고 명시한다(E072). 24k 프롬프트는 2048에서 12청크, 8192에서 3청크다(산술).
5. **16GB에서 가장 안전한 이득은 FP8 KV cache다.** KV 바이트/토큰이 정확히 1/2이 되어 32k×5 시나리오에서 8.75 GiB → 4.38 GiB(산술). 정확도 회귀 측정이 전제다(E073).

## 기법 표

| 기법 | 기대효과 | 근거 | 전제조건 | 16GB | TTFT 유효 | 처리량 유효 | 판정 |
|---|---|---|---|---|---|---|---|
| EAGLE-3 드래프트 (spec decode) | 2.2~4.4x (논문 4.44x, Qwen2.5-7B 공개 acceptance로 산출 2.16x) | E062, S-A | 0.3B 드래프트 +0.4GB VRAM, num_spec_tokens 3~5, `method=eagle3` | 조건부 — 0.4GB 추가는 가능하나 32k×5 슬롯과 동시엔 슬롯 축소 필요(미확인) | 무효 — prefill을 줄이지 않음 | 유효(대) — 24k 5동시 27.31 tok/s(CANON TP-06) 구간 | 1순위 후보. 단 vLLM 0.11.0의 Qwen2.5 eagle3 로드 미확인 → 30분 스파이크 선행 |
| EAGLE-2 / EAGLE (`method=eagle`) | 3.05~4.26x (LLaMA2-Chat-7B 3.43x, τ 4.64) | E061 | 공식 드래프트 필요. vLLM 문서 목록은 Qwen2-7B(0.26B)까지 | 조건부 — 드래프트 0.26B | 무효 | 유효(대) | 후순위 — Qwen2.5 전용 공식 드래프트가 목록에 없음(E074) |
| Medusa | 2.18x(Medusa-1) / 2.83x(Medusa-2), 코딩 3.29x | E063 | 디코딩 헤드 자체 학습 필요, vLLM 0.11.0 문서에 medusa 방법 미기재 | 미확인 | 무효 | 유효(헤드 학습 성공 시) | 보류 — 학습 비용 + 엔진 경로 미확인 |
| n-gram / prompt lookup (PLD) | 2.4x(grounded 요약·문서QA), Lookahead 1.56x | E064, E061 | 프롬프트↔출력 n-gram 중복, 가중치 추가 0, `method=ngram` | 성립 — 추가 VRAM 0 | 무효 | 부분 유효 — 복사형 워크로드만 | 무료 실험 1순위. 코드·문서 재작성 비중이 높으면 즉시 채택 |
| FP8 KV cache | KV 바이트/토큰 −50%(56KiB→28KiB), self-attn 1.8~3.5x(Atom) | E073, E069 | `cache_dtype=fp8_e4m3`, scale 확보(`calculate_kv_scales`), 정확도 검증 | 성립 — 32k×5에서 KV 8.75→4.38 GiB | 부분 유효 — KV write 대역폭 감소 | 유효(중) — 24k 대역폭 포화 구간 | 2순위. 골든셋 회귀 측정 필수 |
| Prefix caching 튜닝 | TTFT 최대 1.7x 개선(프로덕션 히트 74.1%), 처리량 최대 6.4x | E066, E073 | 요청 간 공유 prefix, 캐시용 KV 여유 블록, V1 기본 ON | 조건부 — 여유 블록이 없으면 재사용률 0(추론, 미검증) | 유효(대) — 공유 시스템 프롬프트가 있을 때만 | 조건부 | 측정 후 적용. 우리 KV는 5슬롯이 이미 8.75 GiB를 먹는다 |
| Chunked prefill 비율 (`max-num-batched-tokens`) | TTFT 상한 4x (24k/2048=12청크 → 24k/8192=3청크, −75%) — **계산(미검증)**. 실측 4096 vs 2048 워밍 후 유의차 없음(CANON L-09) | E072, E068 | 값 상향만으로 성립, activation 여유 필요 | 조건부 — 8192 청크는 activation 스파이크 OOM 위험(미확인) | 현재 설정이 최악점이라는 전제도 미검증 | 역효과 가능 — ITL 악화 | **즉시 1순위.** 설정 1개, 되돌리기 쉬움 |
| Continuous batching / CUDA graph | 배칭 이득은 정의가 달라 계산 불가(59.2는 미측정 TP-08). CUDA graph로 spec decode 오버헤드 8x 감소 | E075, E065 | `--enforce-eager` 해제, max-num-seqs 현행 유지 | 성립 | 무효 (CUDA graph는 decode 경로) | 판정 보류 — 슬롯 증설 근거 없음 | `enforce-eager` 해제만 실행. max-num-seqs 증설은 금지 |
| Prefill/decode 분리 (disaggregation) | 7.4x 요청 수 또는 12.6x 조인 SLO | E068 | GPU ≥2 + KV 전송 링크 | 불가 — 단일 GPU | 해당 없음 | 해당 없음 | 불가(하드웨어) |
| Multi-LoRA | 4x(vLLM-packed)~30x(PEFT), 어댑터 2000개 | E070 | `--enable-lora`, max_loras/max_lora_rank, 다중 파인튜닝 존재 | 조건부 — 어댑터 풀 추가 할당 | 무효 | 해당 없음(단일 모델 워크로드) | 불필요 — 지금은 단일 모델 |
| Guided decoding (구조화 출력) | 마스크 <40 µs/token, TPOT +0.1 ms(+1.6%), 최대 80x(느린 백엔드 대비) | E071 | xgrammar 백엔드, CPU 여유 | 성립 | 무효 — 21300 ms 대비 수 ms | 중립 | 성능 기법으로는 무의미. 파싱 안정성 목적이면 그대로 사용 |
관점: 이론, 실측, 실패
행별 관점: EAGLE-3(이론, 실측), EAGLE-2/EAGLE(이론), Medusa(이론, 실패), n-gram/PLD(실측, 워크로드), FP8 KV(이론, 경제성), Prefix caching(운영, 실측), Chunked prefill(실측, 워크로드), Continuous batching/CUDA graph(실측, 실패), Prefill/decode 분리(이론, 실패), Multi-LoRA(경제성, 실패), Guided decoding(실측, 워크로드)

표의 산술 근거(출처 수치가 아니라 본 문서 계산임을 명시):
- EAGLE-3 2.16x = 1 + acc_0 + acc_0·acc_1 + acc_0·acc_1·acc_2 = 1 + 0.618 + 0.352 + 0.192 (S-A의 61.8% / 56.9% / 54.6% 사용, 드래프트 오버헤드 미반영)
- 청크 수 12 = ⌈24576 / 2048⌉, 3 = ⌈24576 / 8192⌉
- KV/토큰 bf16 = 2(K,V) × 28층 × 4 KV heads × 128 head_dim × 2 B = 57,344 B = 56 KiB; fp8은 28 KiB (S-A·S-B의 28층·GQA 4KV·hidden 3584 값에 대한 산술)

## 우리 환경 적용성

### 1. baseline 분해 — 병목이 둘이다

| 측정값 | 해석 | 산술/추론 |
|---|---|---|
| TTFT 21300 ms | prefill·스케줄링 지배. decode는 무관 | 24576 토큰 ÷ 2048 = 12청크. 5동시면 60청크. 21300/60 ≈ 355 ms/청크 (가정: 5요청 prefill이 큐에서 직렬 처리) |
| 단일 60 tok/s (CANON TP-01, 인용) | decode 16.7 ms/token | 1000/60 |
| 5동시 59.2 tok/s (CANON TP-08, 미측정) | 우리 측정 아님·조건 미표기 → 단일 60과 직접 비교 불가 | — |
| 5동시 24k 27.31 tok/s (CANON TP-06, 실측) | 5동시 2k 28.89(TP-07) 대비 −5.5% | 27.31/28.89 |

핵심 판독: 정의가 맞는 실측 비교는 24k 27.31 vs 2k 28.89 tok/s(CANON TP-06·TP-07)로, 긴 컨텍스트에서 합산이 5.5% 낮다. 단일 60 tok/s가 문서 표기(TP-01)라 동시성 5배의 배칭 배수는 확정할 수 없다. decode가 메모리 대역폭에 붙어 있다는 가설(E061의 "memory-bound" 전제)은 유지하되, "이미 포화"라는 단정은 보류한다.

TTFT 21300 ms는 다른 축이다. prefill 토큰 수는 줄지 않고, 2048 토큰 예산에 갇혀 12번의 스케줄 라운드를 도는 구조다(E072). 따라서 **spec decode를 아무리 잘 붙여도 TTFT는 21300 ms 근처에 머문다.**

### 2. VRAM 예산 (16 GiB × 0.90 = 14.4 GiB)

| 항목 | 크기 | 성격 |
|---|---|---|
| KV, 32k × 1 시퀀스 (bf16) | 1.75 GiB | 32768 × 56 KiB (산술) |
| KV, 32k × 5 시퀀스 (bf16) | 8.75 GiB | 산술 |
| KV, 32k × 5 시퀀스 (fp8) | 4.38 GiB | −4.38 GiB (E073 옵션 + 산술) |
| AWQ 4bit 가중치 (7.61B) | 약 3.5~4.0 GiB | 미확인(실측 필요) |
| activation·workspace·CUDA graph | 약 1.5~2.0 GiB | 미확인 |

32k×5(8.75) + 가중치(3.7~4.0) = 12.5~12.8 GiB로 14.4 GiB 안에 들어간다. 다만 여유가 1.6~1.9 GiB뿐이라 **`max-num-batched-tokens`를 8192로 올릴 때의 prefill activation 스파이크가 최대 OOM 위험**이다(미확인). 권고 순서는 4096 → 8192 두 단계로 올리고 각 단계에서 기동 성공을 확인하는 것이다.

이 예산 구조는 prefix caching에도 불리하다. 캐시는 "지금 안 쓰는 KV 블록"에만 저장되므로, 5슬롯이 KV를 거의 다 점유하면 새 prefix를 담을 블록이 없어 축출이 반복되고 재사용률이 0에 가까워질 것으로 추론된다(추론, 미검증). prefix caching을 제대로 쓰려면 fp8 KV로 확보한 4.38 GiB를 캐시 여유분으로 쓰는 조합이 자연스럽다.

### 3. 권고 실행 순서

| 순서 | 변경 | 기대 효과 | 위험 | 검증 방법 |
|---|---|---|---|---|
| 1 | `--max-num-batched-tokens` 2048 → 4096 → 8192 | TTFT 상한 2x → 4x (청크 12→6→3). **계산(미검증)** — 실측 4096 vs 2048 유의차 없음(CANON L-09). 실제 단축은 prefill attention 비용 때문에 상한보다 작음(미확인) | ITL 악화, 대용량 청크 OOM | 3개 값에서 TTFT·ITL·OOM 로그 비교 |
| 2 | `--enforce-eager` 제거 | CUDA graph 활성(FULL_AND_PIECEWISE 기본, E075). spec decode 넣을 때 오버헤드 8x 감소가 의미를 가짐 | 캡처 단계 OOM | 기동 성공 + 단일 스트림 tok/s |
| 3 | `method=ngram`, num_speculative_tokens 4~5 | 최대 2.4x(복사형), 코드/문서 작업에서 즉효(E064) | 복사 없는 워크로드는 무이득 | vLLM spec decode acceptance rate 지표 |
| 4 | `cache_dtype=fp8_e4m3` (+`calculate_kv_scales`) | KV −50% → 슬롯/캐시 여유 4.38 GiB(E073) | 정확도 하락(E073 경고) | 골든셋 20문항 회귀 |
| 5 | prefix caching 튜닝(공유 시스템 프롬프트 정렬) | 공유 prefix가 20k/24k면 TTFT 상한 −83%(산술, E066의 최대 1.7x보다 공격적 상한) | 여유 블록 없으면 0 | 캐시 히트율 지표 |
| 6 | EAGLE-3 드래프트(S-A) | 2.2~4.4x(E062) | vLLM Qwen2.5 지원 미확인, VRAM +0.4 GB | 로드 스파이크 → 성공 시에만 채택 |

주의: EAGLE-3를 3번보다 먼저 하지 말 것. 1·2번이 없으면 spec decode의 오버헤드가 이득을 상쇄하고(E075의 8x 오버헤드 감소가 CUDA graph 전제), TTFT는 그대로다.

### 4. 미확인 목록 (사실로 쓰지 않은 것)

- vLLM 0.11.0이 `thoughtworks/Qwen2.5-7B-Instruct-Eagle3`(S-A)를 `method=eagle3`로 로드하는지. S-A 카드는 SGLang 패치를 요구한다고 적고 있고, vLLM 0.11.0 문서의 EAGLE 드래프트 목록에는 Qwen2.5 항목이 없다(E074).
- AWQ(W4A16) 타깃 + EAGLE3 드래프트 조합의 실제 acceptance rate와 VRAM 사용량. 공개 수치 없음.
- `max-num-batched-tokens` 8192에서의 실제 TTFT와 OOM 여부. 우리 하드웨어 실측 필요.
- prefix caching이 우리 워크로드에서 실제로 히트하는지(요청 간 공유 prefix 비율). 워크로드 트레이스 미확인.
- FP8 KV의 우리 골든셋 정확도 영향.
- multi-LoRA와 spec decode의 동시 사용 가능 여부.

## 실패·역효과

1. **chunked prefill은 TTFT를 악화시키는 방향의 기법이다.** DistServe 논문이 이를 직접 적는다 — "chunked prefill is slower than full prefill, so it struggles to meet the TTFT SLO as a sacrifice for better TPOT"(E068). vLLM 문서도 2048이 ITL 우선 설정임을 명시한다(E072). 즉 우리 `--max-num-batched-tokens 2048`은 TPOT/ITL을 사고 TTFT를 지불하는 선택이며, TTFT 지배 워크로드에서는 방향이 반대다. 이 값을 올리면 반대로 ITL이 나빠지므로, 두 지표를 함께 기록해야 한다.
2. **vLLM의 speculative decoding은 논문 수치를 재현하지 못한다고 공식 문서가 인정한다.** "speculative decoding in vLLM is not yet optimized and does not usually yield inter-token latency reductions for all prompt datasets or sampling parameters"(E074), 그리고 EAGLE에 대해 "the observed speedup is lower than what is reported in the reference implementation"(E074). 논문의 4.44x를 그대로 기대치로 잡으면 안 된다.
3. **배치가 커지면 spec decode 이득이 줄어든다.** EAGLE-3는 batch 1에서 1.4x 지연 단축, batch 64에서 1.38x 처리량 개선으로 보고한다(E062). 우리는 5동시이므로 그 사이 어딘가이며, TTFT에 대한 영향은 논문에 수치가 없어 미확인이다.
4. **FP8 KV는 공짜가 아니다.** vLLM 자신이 "it may cause accuracy drop without a proper scaling factor"라고 경고한다(E073). scale을 체크포인트에서 못 받으면 `calculate_kv_scales`로 동적 계산해야 한다(E073). 4bit AWQ 위에 fp8 KV를 겹치면 오차가 누적될 수 있으므로 회귀 측정 없이 켜면 안 된다.
5. **prefix caching은 KV 여유가 없으면 무효다.** 캐시는 빈 블록에만 유지되므로 5슬롯이 KV를 포화시키는 현재 예산에서는 재사용률이 0에 가까워질 것으로 추론된다(추론, 미검증). SGLang의 최대 6.4x(E066)는 agent·few-shot·RAG처럼 prefix 공유가 큰 워크로드에서 나온 값이고(사용 하드웨어·모델 세부는 원문 초록에 없어 미확인), decode가 지배하는 구간에서는 전제가 깨진다.
6. **느린 구조화 출력 백엔드는 decode를 최대 6.5x 느리게 만든다.** XGrammar 표에서 같은 SGLang에 Outlines를 붙이면 TPOT 44.2 ms, XGrammar를 붙이면 6.8 ms다(동일 엔진·동일 모델 비교, E071). 백엔드가 `auto`에서 느린 쪽으로 떨어지면 같은 조건에서 TPOT이 6.5x 느려질 수 있다. 우리 환경에서 그 비율이 유지되는지는 미확인이다.
7. **vLLM 0.11.0 자체의 함정.** 릴리스 노트가 "In v0.11.0 (and v0.10.2), --async-scheduling will produce gibberish output in some cases such as preemption and others"라고 적는다(E075). 이 플래그는 켜지 않는다. 또한 `--enforce-eager`를 켜면 이 릴리스의 기본값인 FULL_AND_PIECEWISE CUDA graph가 통째로 꺼진다(E075).
8. **multi-LoRA는 우리 문제를 풀지 않는다.** S-LoRA의 4x는 "여러 어댑터를 동시 서빙"할 때 vLLM-packed 대비 이득이다(E070). 단일 모델·단일 어댑터 워크로드에서는 해당 없음.

## 출처

증거 ID는 E061~E075로 고정했다(논문 10 · 공식문서 3 · GitHub 2 = 15건). 7필드 순서: 유형 · 제목 · 저자/소유자 · 게시일 또는 commit hash · 접근일 · URL · 인용 1줄.

**E061** · 유형: arXiv preprint (EMNLP 2024) · 제목: EAGLE-2: Faster Inference of Language Models with Dynamic Draft Trees · 저자: Yuhui Li, Fangyun Wei, Chao Zhang, Hongyang Zhang · 게시일: 2024-06-24 (v1) · 접근일: 2026-11-28 · URL: https://arxiv.org/abs/2406.16858 · 인용: "EAGLE-2 achieving speedup ratios 3.05x-4.26x, which is 20%-40% faster than EAGLE-1"

**E062** · 유형: arXiv preprint (NeurIPS 2025) · 제목: EAGLE-3: Scaling up Inference Acceleration of Large Language Models via Training-Time Test · 저자: Yuhui Li, Fangyun Wei, Chao Zhang, Hongyang Zhang · 게시일: 2025-03-03 (v1) / 2025-04-23 (v3) · 접근일: 2026-11-28 · URL: https://arxiv.org/abs/2503.01840 · 인용: "EAGLE-3 achieves a speedup ratio up to 6.5x, with about 1.4x improvement over EAGLE-2"

**E063** · 유형: arXiv preprint (ICML 2024) · 제목: Medusa: Simple LLM Inference Acceleration Framework with Multiple Decoding Heads · 저자: Tianle Cai, Yuhong Li, Zhengyang Geng, Hongwu Peng, Jason D. Lee, Deming Chen, Tri Dao · 게시일: 2024-01-19 (v1) / 2024-06-14 (최신) · 접근일: 2026-11-28 · URL: https://arxiv.org/abs/2401.10774 · 인용: "Medusa-1 shows a 2.18$\times$ speedup, while Medusa-2 further improves this to a 2.83$\times$"

**E064** · 유형: GitHub repository README · 제목: prompt-lookup-decoding (Speculative Decoding without a draft model) · 저자/소유자: Apoorv Umang Saxena (apoorvumang) · commit hash: cada4fe6ec7368d41c386ec3fb94fa11268971eb (2024-08-23) · 접근일: 2026-11-28 · URL: https://github.com/apoorvumang/prompt-lookup-decoding · 인용: "This results in significant speedups (2x-4x) in input-grounded tasks, with no effect on output quality"

**E065** · 유형: arXiv preprint (SOSP 2023) · 제목: Efficient Memory Management for Large Language Model Serving with PagedAttention · 저자: Woosuk Kwon, Zhuohan Li, Siyuan Zhuang, Ying Sheng, Lianmin Zheng, Cody Hao Yu, Joseph E. Gonzalez, Hao Zhang, Ion Stoica · 게시일: 2023-09-12 · 접근일: 2026-11-28 · URL: https://arxiv.org/abs/2309.06180 · 인용: "vLLM improves the throughput of popular LLMs by 2-4$\times$ with the same level of latency"

**E066** · 유형: arXiv preprint · 제목: SGLang: Efficient Execution of Structured Language Model Programs · 저자: Lianmin Zheng, Liangsheng Yin, Zhiqiang Xie, Chuyue Sun, Jeff Huang, Cody Hao Yu, Shiyi Cao, Christos Kozyrakis, Ion Stoica, Joseph E. Gonzalez, Clark Barrett, Ying Sheng · 게시일: 2023-12-12 (v1) / 2024-06-06 (v2) · 접근일: 2026-11-28 · URL: https://arxiv.org/abs/2312.07104 · 인용: "SGLang achieves up to 6.4x higher throughput compared to state-of-the-art inference systems"

**E067** · 유형: 학회 논문 (OSDI '24, USENIX) · 제목: Taming Throughput-Latency Tradeoff in LLM Inference with Sarathi-Serve · 저자: Amey Agrawal, Nitin Kedia, Ashish Panwar, Jayashree Mohan, Nipun Kwatra, Bhargav S. Gulavani, Alexey Tumanov, Ramachandran Ramjee · 게시일: 2024-03 (OSDI '24) · 접근일: 2026-11-28 · URL: https://www.usenix.org/conference/osdi24/presentation/agrawal · 인용: "For Mistral-7B on single A100 GPUs, we achieve 2.6x higher serving capacity"

**E068** · 유형: arXiv preprint (OSDI '24) · 제목: DistServe: Disaggregating Prefill and Decoding for Goodput-optimized Large Language Model Serving · 저자: Yinmin Zhong, Shengyu Liu, Junda Chen, Jianbo Hu, Yibo Zhu, Xuanzhe Liu, Xin Jin, Hao Zhang · 게시일: 2024-01-18 (v1) / 2024-06-06 (최신) · 접근일: 2026-11-28 · URL: https://arxiv.org/abs/2401.09670 · 인용: "chunked prefill is slower than full prefill, so it struggles to meet the TTFT SLO as a sacrifice for better TPOT"

**E069** · 유형: arXiv preprint (MLSys 2024) · 제목: Atom: Low-bit Quantization for Efficient and Accurate LLM Serving · 저자: Yilong Zhao, Chien-Yu Lin, Kan Zhu, Zihao Ye, Lequn Chen, Size Zheng, Luis Ceze, Arvind Krishnamurthy, Tianqi Chen, Baris Kasikci · 게시일: 2023-10-29 · 접근일: 2026-11-28 · URL: https://arxiv.org/abs/2310.19102 · 인용: "Atom improves end-to-end throughput (token/s) by up to $7.73\times$ compared to the FP16 and by $2.53\times$ compared to INT8"

**E070** · 유형: arXiv preprint (MLSys 2024) · 제목: S-LoRA: Serving Thousands of Concurrent LoRA Adapters · 저자: Ying Sheng, Shiyi Cao, Dacheng Li, Coleman Hooper, Nicholas Lee, Shuo Yang, Christopher Chou, Banghua Zhu, Lianmin Zheng, Kurt Keutzer, Joseph E. Gonzalez, Ion Stoica · 게시일: 2024-06-05 (v3) · 접근일: 2026-11-28 · URL: https://arxiv.org/abs/2311.03285 · 인용: "S-LoRA can improve the throughput by up to 4 times and increase the number of served adapters by several orders of magnitude"

**E071** · 유형: arXiv preprint (MLSys 2025) · 제목: XGrammar: Flexible and Efficient Structured Generation Engine for Large Language Models · 저자: Yixin Dong, Charlie F. Ruan, Yaxing Cai, Ruihang Lai, Ziyi Xu, Yilong Zhao, Tianqi Chen · 게시일: 2024-11-22 (v1) / 2025-05-12 (v3) · 접근일: 2026-11-28 · URL: https://arxiv.org/abs/2411.15100 · 인용: "XGrammar consistently achieves the lowest latency across all tasks, with under 40 µs per token for JSON Schema and CFG (JSON)"

**E072** · 유형: 공식 문서 (vLLM v0.11.0, Optimization and Tuning) · 제목: Optimization and Tuning — Chunked Prefill · 저자/소유자: vLLM project · 게시일: 2025-09-26 (페이지 표기) · 접근일: 2026-11-28 · URL: https://docs.vllm.ai/en/v0.11.0/configuration/optimization.html · 인용: "Smaller values (e.g., 2048) achieve better inter-token latency (ITL) because there are fewer prefills slowing down decodes. Higher values achieve better time to first token (TTFT)"

**E073** · 유형: 공식 API 문서 (vLLM v0.11.0, vllm.config.cache) · 제목: CacheConfig — cache_dtype / enable_prefix_caching / calculate_kv_scales · 저자/소유자: vLLM project · 게시일: 2025-10-10 (페이지 표기) · 접근일: 2026-11-28 · URL: https://docs.vllm.ai/en/v0.11.0/api/vllm/config/cache.html · 인용: "Using fp8 data type to store kv cache. It reduces the GPU memory footprint and boosts the performance. Meanwhile, it may cause accuracy drop without a proper scaling factor."

**E074** · 유형: 공식 문서 (vLLM v0.11.0, Speculative Decoding) · 제목: Speculative Decoding — caveats and EAGLE draft model table · 저자/소유자: vLLM project · 게시일: 2025-08-12 (페이지 표기) · 접근일: 2026-11-28 · URL: https://docs.vllm.ai/en/v0.11.0/features/spec_decode.html · 인용: "speculative decoding in vLLM is not yet optimized and does not usually yield inter-token latency reductions for all prompt datasets or sampling parameters"

**E075** · 유형: GitHub release notes · 제목: vLLM v0.11.0 Release · 저자/소유자: vllm-project (simon-mo) · 게시일: 2025-10-02 / tag v0.11.0 (commit b8b302c) · 접근일: 2026-11-28 · URL: https://github.com/vllm-project/vllm/releases/tag/v0.11.0 · 인용: "This releases turns on FULL_AND_PIECEWISE as the CUDA graph mode default." (동일 노트에 "8x spec decode overhead reduction (#24986)")

### 부록 — 보조 확인 출처 (증거 번호 미할당, 7필드 동일)

E061~E075 범위를 넘기지 않기 위해 아래 4건은 번호를 부여하지 않았다. 본문에서 S-A~S-D로 지칭한다.

**S-A** · 유형: HF model card · 제목: EAGLE3 Draft Head — Qwen2.5-7B-Instruct · 저자/소유자: Thoughtworks · 게시일: 2026-03-25 (HF API createdAt) · 접근일: 2026-11-28 · URL: https://huggingface.co/thoughtworks/Qwen2.5-7B-Instruct-Eagle3 · 인용: "acc_0 (1st draft token) 61.8%" (카드에 acc_1 56.9%, acc_2 54.6%, 드래프트 ~300M, 28층 중 {1, 13, 24}층 특징 사용)

**S-B** · 유형: HF model card · 제목: Qwen2.5-7B-Instruct-AWQ · 저자/소유자: Qwen (Alibaba Cloud) · 게시일: 2024-09 (Qwen2.5 공개 시점; 정확 일자 미확인) · 접근일: 2026-11-28 · URL: https://huggingface.co/Qwen/Qwen2.5-7B-Instruct-AWQ · 인용: "Number of Parameters: 7.61B" (동일 카드: 28 layers, "Number of Attention Heads (GQA): 28 for Q and 4 for KV", config.json은 32,768)

**S-C** · 유형: 공식 문서 (vLLM v0.11.0, LoRA Adapters) · 제목: LoRA Adapters — --enable-lora, max_loras, max_lora_rank · 저자/소유자: vLLM project · 게시일: 2025-08-28 (페이지 표기) · 접근일: 2026-11-28 · URL: https://docs.vllm.ai/en/v0.11.0/features/lora.html · 인용: "Avoid setting it too high - using a value much larger than needed wastes memory and can cause performance issues"

**S-D** · 유형: 공식 문서 (vLLM v0.11.0, Structured Outputs) · 제목: Structured Outputs — xgrammar / guidance 백엔드 · 저자/소유자: vLLM project · 게시일: 2025-09-25 (페이지 표기) · 접근일: 2026-11-28 · URL: https://docs.vllm.ai/en/v0.11.0/features/structured_outputs.html · 인용: "The default backend is `auto`, which will try to choose an appropriate backend based on the details of the request."

---

## 정정 이력

| 날짜 | 이전값 → 새값 | 근거 |
|---|---|---|
| 2026-11-28 | baseline 라벨: 60=TP-01(인용), 59.2=TP-08(미측정), 24k=TP-06(27.31 실측). 구 29.6~34.9는 V11 문서 기재값 | CANON §1 |
| 2026-11-28 | "5동시 59.2 vs 단일 60 = −1.3%, 배칭 이득 0" → "정의가 달라 직접 비교 불가". 실측 24k 27.31 vs 2k 28.89 | CANON TP-01·TP-06·TP-07·TP-08 |
| 2026-11-28 | chunked prefill "−75% 상한" → "계산(미검증)", 실측 4096 vs 2048 유의차 없음 병기 | CANON L-09, JOURNAL:215-223 |
| 2026-11-28 | 24k 처리량 "29.6~34.9" → "27.31 tok/s(TP-06 실측)" | CANON TP-06 |
