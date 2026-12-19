# B13. 대안 아키텍처·비용

16GB 단일 GPU 로컬 에이전트 스택의 대안 5가지 — 소형 모델 앙상블, 로컬+클라우드 하이브리드, 하드웨어 상향, 비-LLM 구성요소의 VRAM 분할, 그리고 실패 사례 — 를 같은 예산 기준으로 비교한다. 확인일은 모두 2026-11-27 이다.

## 결정

1. **"3B 여러 개 + 14B 1개" 동시 상주는 16GB 에서 성립하지 않는다.** 4.5-bit 기준 가중치만 12.05 GiB, 8k 컨텍스트 KV 까지 더하면 15.92 GiB 로 가용 14.65 GiB 를 1.27 GiB 초과한다(실측 계산). 동시성은 모델 4개가 아니라 **모델 1개 + 순차 호출**로 잡는다.
2. **앙상블보다 라우팅이 낫다.** 같은 소형 모델 집합에서 라우팅은 최고 단일 3B 대비 GSM8K 0.139 vs 0.067 을 냈지만, 토큰당 비용이 0.0178 vs 0.0025 로 7.1배였다 [S4]. 16GB 단일 사용자 환경에서는 라우터 자체 지연(1.5B 1.25 s → 14B 5.56 s)이 이득을 상쇄한다 [S2].
3. **하이브리드는 "무조건 싸다"가 아니라 손익분기점 문제다.** 78% 로컬 처리 시 월 $233.76, 같은 트래픽을 저가 클라우드로 보내면 $121.21 — 하루 3M 토큰 규모에서는 로컬이 92.9% 더 비싸고, 손익분기는 하루 약 1,700만 토큰이다 [S7].
4. **16GB 에서 24GB 로 올리는 비용은 엔지니어 9.9시간, 48GB 는 18.6시간과 등가다.** 3090 24GB 중고 $1,200, A6000 48GB $4,629.99, 시니어 미국 엔지니어 완전부하 $120.70/시간 기준(실측 계산). **삽질이 10시간을 넘길 것이 확실하면 24GB 를 사는 게 합리적이다.**
5. **검색 구성요소는 LLM 과 같은 카드에 두지 않는다.** bge-m3 + bge-reranker-v2-m3 는 합계 약 2.3 GB 로 작지만, 8B 생성 모델(bf16 16.4 GB)과 함께 두면 KV 캐시 전에 이미 19 GB 다 [S15]. 4-bit 8B(4.5 GB) + 검색 2.3 GB = 6.8 GB 로 맞추는 것이 16GB 의 정답이다.

## 근거

### X1. 소형 모델 앙상블 — 3B 여러 개 + 14B 1개 조합의 동시성/품질

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| 소형 라우터 3종 중 Qwen2.5-3B 가 정확도·파싱·P95 에서 가장 균형적이다 | accuracy 0.783, parse 1.000, median 1,088 ms, P95 1,554 ms (N=400) | S1 | "Qwen-2.5-3B 0.783 / 1.0000 / 1,088 ms / 1,554 ms" | 2026-11-27 |
| Phi-3.5-mini 는 정확도가 낮고 지연이 5배 이상 길다 | accuracy 0.7167, median 5,772 ms, P95 6,357 ms | S1 | "Phi-3.5-mini 0.7167 / 5,772 / 6,357" | 2026-11-27 |
| 14B 라우터는 품질을 유지하면서 하위 토큰을 68.7% 줄인다 | BERTScore 0.8408 vs 0.8418, 8,837→2,764 tokens (-68.7%), 9.79→1.91 s (-80.5%) | S2 | "reducing average downstream token consumption by 68.7% (8,837 to 2,764 tokens) and median downstream latency by 80.5% (9.79 to 1.91 seconds)" | 2026-11-27 |
| 라우터 자체 지연은 용량에 비례해 4.4배 늘어난다 | 1.25 s (1.5B) → 5.56 s (14B) | S2 | "Median router latency increased from approximately 1.25 s for the 1.5B router to 5.56 s for the 14B router." | 2026-11-27 |
| 3B 라우터는 토큰을 가장 적게 쓰지만 놓치는 활성화가 많다 | 2,044 tokens, RAG 누락 78건, F1 0.8335 (최저) | S2 | "the 3B router ... produced many false negatives, including 78 missed RAG activations, and the lowest routed mean BERTScore F1 (0.8335)" | 2026-11-27 |
| 라우팅은 최고 단일 모델 대비 정확도를 2배 이상 올릴 수 있다 | GSM8K 0.139 vs 0.067 (최고 3B), 14B 0.077 | S4 | "On GSM8K, HierRouter achieves a quality score of 0.139, more than doubling the best candidate baseline (Phi-3.5 at 0.067)" | 2026-11-27 |
| 라우팅의 토큰당 비용은 단일 소형 모델의 6~7배다 | 0.0178~0.0188 vs 0.0025~0.0030 (per 1000 tokens) | S4 | "HierRouter incurs a moderate cost, between 0.0159 and 0.0188 ... higher than any single small model" | 2026-11-27 |
| 라우팅 계열 기법의 비용 절감 상한은 31.7% 수준으로 보고됐다 | cost −31.7%, accuracy +4.x | S3 | "top routing methods achieve up to a 4 ... accuracy gain over the Best Single model and up to a 31.7% cost reduction" | 2026-11-27 |

### X2. 하이브리드 — 로컬 처리 + 클라우드 승급 비율과 비용

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| 78% 로컬 처리 시 월 비용은 절반이 되지만 저가 클라우드보다는 여전히 비싸다 | $468.00 → $233.76 (로컬) vs $121.21 (저가 클라우드), 30일 기준 | S7 | "All GPT-6.1 Sol $468.00 / 78% local (RTX 5090) ... $233.76 / 78% GPT-6 Luna ... $121.21" | 2026-11-27 |
| 로컬 박스의 손익분기는 하루 약 1,700만 토큰이다 | ~17M tokens/day | S7 | "The easy traffic would need to reach about 17M tokens a day before one owned RTX 5090 costs less than GPT-6 Luna." | 2026-11-27 |
| 70% 라우팅은 청구서를 70%가 아니라 54% 줄인다 | routed 70% → saved 54% | S6 | "Routing 70% of the work cuts the bill by 54%, not 70%." | 2026-11-27 |
| 승급 실패율이 87% 가 되어야 하이브리드가 전액 프런티어와 같아진다 | fail share 87% (70% routed) | S6 | "the hybrid month costs the same as the all-frontier month when 87% of the routed work fails" | 2026-11-27 |
| 자체 GPU 원가는 시간당 $2.50 · 5,000 tok/s 조건에서 100만 토큰당 $0.139 다 | $0.139/M @100% util, $0.278 @50%, $1.39 @10% | S5 | "At $2.50 an hour and 5,000 tokens per second, one GPU serves 18M tokens an hour. That's $0.139 per 1M at full load." | 2026-11-27 |
| 저가 API 와 비교한 손익분기 가동률은 36%다 | util 36% vs DeepSeek V4.1-Flash peak ($0.382/M) | S5 | "DeepSeek V4.1-Flash, peak hours ... $0.382 ... 36%" | 2026-11-27 |
| 3계층 트래픽 분배의 단가는 70/25/5 로 갈린다 | $0.15–0.27 / $2.50–3 / $10–15 per M tokens | S8 | "70% of traffic routes to cheap tier at $0.15-0.27/M tokens. 25% routes to mid-tier at $2.50-3/M. 5% routes to frontier at $10-15/M." | 2026-11-27 |

### X3. 하드웨어 상향 — 24GB/48GB 비용 vs 엔지니어링 시간 비용

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| 3090 24GB 중고 실거래는 $1,200 이다 | $1,200 verified sold (2026-11-07) | S10 | "RTX 3090 (24GB, used) ≈$1,200 verified sold (getpcparts, Nov 7)" | 2026-11-27 |
| 4090 24GB 중고는 실거래 $2,390, 90일 중위 $2,730 이다 | $2,390 sold / $2,730 median / $3,555 asking | S10 | "verified sold ≈$2,390 (getpcparts, Nov 7) · 90-day sold median ≈$2,730 (pcprice.watch, Nov 7); asking prices run ≈$3,300–3,555" | 2026-11-27 |
| 5090 32GB 는 MSRP $1,999 이지만 실판매가는 약 $3,300 이다 | MSRP $1,999 / street ≈$3,300 | S10 | "MSRP $1,999; street ≈$3,300 (TechPowerUp via UnifiedTrend, Nov 2)" | 2026-11-27 |
| A6000 48GB 는 eBay 실매물 $4,629.99~$5,299 에 올라와 있다 | $4,629.99 / $4,659.99 / $4,899 / $4,999 / $5,299 (2026-11-26 확인) | S11 | "NVIDIA Quadro RTX A6000 48GB RAM ... Very Good – Refurbished ... $4,629.99" | 2026-11-27 |
| 중고 시세 중위값 기준 48GB A6000 은 $4,505 다 | asking median $4,505 (14 listings) | S9 | "NVIDIA RTX A6000 ... 48 GB ... $4,505 ... 14 listings ... 2020 ... $4,650" | 2026-11-27 |
| VRAM 당 단가는 3090 이 가장 싸고 5090 이 가장 비싸다 | $50.00/GB (3090) < $96.46/GB (A6000) < $99.58/GB (4090) < $103.12/GB (5090) | S10, S11 | "Used 3090 at ≈$1,200 / 24GB = ≈$50 per GB", "5090 at ≈$3,300 / 32GB = ≈$103 per GB" | 2026-11-27 |
| 영국 실거래도 같은 순서다 | £94/GB (4090) vs £140/GB (5090), 90일 각 200·241건 | S12 | "Per GB of video memory, a used RTX 4090 costs £94 and a used RTX 5090 £140." | 2026-11-27 |
| 시니어 미국 엔지니어 완전부하 단가는 시간당 약 $120.70 이다 | $120.70/hr (BLS 75th pct $171,980/yr ÷ 0.685 ÷ 2,080) | S21 | "Senior ... $120.70/hr · $20,922/mo" | 2026-11-27 |
| 48GB 로 올리는 추가 비용은 엔지니어 18.6시간과 등가다 | ($4,629.99 − $2,390) ÷ $120.70 = 18.6 h | S11, S21 | 계산: 위 두 출처 값의 차 | 2026-11-27 |

### X4. 비-LLM 구성요소 — 라우터·임베딩·리랭커가 VRAM 을 나눠 쓰는 문제

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| bge-m3 임베딩은 fp16 1.14 GB 다 | 1.14 GB fp16 / 0.57 GB INT8, batch 32 시 1.8 GB | S13 | "BGE-M3 ... 570M ... 1.14 GB ... 0.57 GB ... 1.8 GB" | 2026-11-27 |
| bge-reranker-v2-m3 는 약 1.1 GB 다 | 568M params, 1.14 GB fp16 / 2.27 GB fp32 | S14 | "bge-reranker-v2-m3 (reranker) ... 567,755,777 (F32) ... 2.27 GB fp32, 1.14 GB fp16" | 2026-11-27 |
| 검색 2종 합계는 약 2.3 GB 로 16GB 예산의 14.4% 다 | 2.3 GB / 16 GB | S15 | "add 2.3GB of retrieval models" | 2026-11-27 |
| 8B 생성 모델을 bf16 으로 올리면 검색 모델과 함께 19 GB 가 되어 16GB 를 넘는다 | 16.4 GB + 2.3 GB = 19 GB (KV 이전) | S15 | "Qwen3-8B is really 8.19B params, ~16.4GB in bf16; add 2.3GB of retrieval models and you are at 19GB before any KV cache." | 2026-11-27 |
| 7~8B 임베딩 모델은 그 자체로 24GB 카드를 요구한다 | E5-mistral-7b 14.2 GB, NV-Embed-v2 15.6 GB, Qwen3-Embedding-8B 15.13 GB bf16 | S13, S14 | "NV-Embed-v2 ... 7.8B ... 15.6 GB ... 7.8 GB ... 17.5 GB ... 24 GB" | 2026-11-27 |
| 리랭킹은 쿼리당 연산이 임베딩의 약 830배다 | 16.1 TFLOP/query (50 candidates × 512 tokens) vs 19.4 GFLOP | S14 | "The rerank step is roughly 830 times more compute." | 2026-11-27 |
| 임베딩·리랭커를 LLM 과 같은 GPU 에 두지 말라는 권고가 있다 | 별도 GPU 권고 | S13 | "Do not run embedding and reranker models on the same GPU as your LLM." | 2026-11-27 |
| 16GB 예산 배분 실무값은 가중치 12~14 GB + KV 1~3 GB + 오버헤드 1~2 GB 다 | 12–14 / 1–3 / 1–2 GB | S17 | "On a 16GB GPU, I budget like this: 12–14 GB for weights ... 1–3 GB for KV cache ... 1–2 GB for runtime overhead" | 2026-11-27 |

### X5. 실패 사례 — 16GB 다중 에이전트가 무너진 공개 사례와 원인

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| 16GB CPU 전용 환경에서 라우팅 1회가 약 40초 걸려 WebSocket 이 끊겼다 | ~40 s/route | S16 | "On CPU only, routing a question can take around 40 s, long enough for our WebSocket connection to drop." | 2026-11-27 |
| 같은 사례에서 설치 용량이 25 GB 였다 | 25 GB install | S16 | "The 25 GB install is probably worth fixing separately." | 2026-11-27 |
| 권고 해법은 모델 1개 + 동시 생성 1로 낮추는 것이다 | 동시 생성 1 | S16 | "I'd run one llama-server instance and make the agents different prompts/state around the same model. Keep concurrent generation at 1 initially." | 2026-11-27 |
| 라우터가 40초 걸리면 라우터가 너무 비싼 것이다 | 40 s → 규칙/임베딩으로 대체 | S16 | "If routing itself takes ~40 seconds, the router is probably too expensive. For common routes I'd use rules, embeddings, or a much smaller classifier" | 2026-11-27 |
| 부분 오프로드는 몇 레이어만 내려도 처리량을 절반으로 떨어뜨린다 | GPU 10 ms + CPU 10 ms = 50 tok/s (100 tok/s 대비) | S18 | "suppose the GPU part of a token takes 10 ms and the CPU part another 10 ms. You've dropped from 100 tokens per second to 50" | 2026-11-27 |
| CPU 로 떨어진 레이어는 GPU 레이어보다 10~20배 느리다 | 10–20×, 결과적으로 10 tok/s 미만 | S19 | "CPU-processed layers are 10–20× slower than GPU-processed layers." | 2026-11-27 |
| KV 캐시가 예상 밖 OOM 의 최대 원인이다 | 8k 컨텍스트에서 KV 2~4 GB | S17 | "your OOMs are usually KV cache, not weights" | 2026-11-27 |

## 출처

| ID | URL | 유형 | 확인일 |
|---|---|---|---|
| S1 | https://arxiv.org/abs/2604.02367 | 논문 | 2026-11-27 |
| S2 | https://arxiv.org/html/2611.16414 | 논문 | 2026-11-27 |
| S3 | https://arxiv.org/html/2601.07206 | 논문 | 2026-11-27 |
| S4 | https://arxiv.org/abs/2511.09873 | 논문 | 2026-11-27 |
| S5 | https://getnadir.com/blog/self-hosted-llm-vs-api-break-even-hybrid-routing/ | 블로그 | 2026-11-27 |
| S6 | https://openclawdc.com/hybrid-routing-cost/ | 블로그 | 2026-11-27 |
| S7 | https://divero.pro/blog/local-ai/balancing-local-cloud/ | 블로그 | 2026-11-27 |
| S8 | https://tokspan.com/blog/hybrid-llm-architecture-how-to-combine-self-hosted-models-with-cloud-apis-2026/ | 블로그 | 2026-11-27 |
| S9 | https://rigprice.com/ | 실측 | 2026-11-27 |
| S10 | https://aitoolradar.org/rig/rtx-5090-vs-4090/ | 블로그 | 2026-11-27 |
| S11 | https://highvramhardwarewatch.com/ | 실측 | 2026-11-27 |
| S12 | https://pcatlas.co.uk/compare/rtx-4090-vs-rtx-5090 | 실측 | 2026-11-27 |
| S13 | https://maximumbeings.github.io/close-to-the-metal/appendices/appendix-t.html | 공식문서 | 2026-11-27 |
| S14 | https://gpusmith.com/articles/en/private-rag-hardware-sizing-embedding-reranker-vector-index | 블로그 | 2026-11-27 |
| S15 | https://nexgpu.net/en/models/llamaindex/ | 블로그 | 2026-11-27 |
| S16 | https://github.com/ggml-org/llama.cpp/discussions/29859 | 코드저장소 | 2026-11-27 |
| S17 | https://www.kunalganglani.com/blog/run-qwen-35b-16gb-vram | 블로그 | 2026-11-27 |
| S18 | https://llamaperf.com/blog/model-too-big-for-vram-partial-offload | 블로그 | 2026-11-27 |
| S19 | https://local-ai-zone.github.io/blog/gpu-cpu-inference-troubleshooting.html | 블로그 | 2026-11-27 |
| S21 | https://ideaware.co/hire/cost-to-hire-developers/ | 블로그 | 2026-11-27 |

## 대안 비교

4개 아키텍처를 16GB 현재 장비 기준으로 비교했다. 토큰 단가는 X2 출처의 공개 단가를, 하드웨어 값은 중고 실거래·실매물을 쓴다.

| 대안 | 장점 | 단점 | 판정 |
|---|---|---|---|
| A. 3×3B + 14B 상주 | 도입 비용 $0 (기존 카드), 월 비용 전력만, 라우팅 결합 시 GSM8K 0.139 [S4] | 가중치 12.05 GiB(4.5-bit) + 8k KV 3.88 GiB(4모델 합) = 16GB(14.65 GiB 가용) 불가 (15.92 GiB), 동시 처리 1 (순차), 실패 모드 OOM·모델 스왑 지연 | 기각 (VRAM 초과) |
| B. 14B 단일 | 가중치 7.34 GiB, 8k KV 1.25 GiB, 16GB 적합 가능, 동시 처리 2~3, 도입 비용 $0, 월 전력만 | 품질 근거 GSM8K 0.077 [S4], 실패 모드 긴 컨텍스트 OOM | 기본값 |
| C. 4-bit 8B + 클라우드 승급 | 가중치 4.19 GiB, 8k KV ≈1.1 GiB(36 layers 가정), 16GB 적합 가능, 동시 처리 2~3 + 무제한 클라우드, 8B + 프런티어 승급, 도입 비용 $0 | 월 비용 로컬 $233.76급 + 승급분 [S7], 실패 모드 승급 실패 재작업 | **채택** (16GB 최적) |
| D. 48GB 카드 + 14B/32B | 동시 처리 4~8, 32B 가능·최고 품질, 8k KV 2.0 GiB(32B, 64 layers 가정), 가중치 7.34~16.76 GiB | 도입 비용 $4,505~4,629.99 [S9][S11], 월 카드 상각, 실패 모드 전력·슬롯·PSU | 엔지니어링 시간 18.6 h 초과 시 채택 |

하드웨어 3종의 단가 비교:

| 카드 | VRAM | 실거래/실매물가 | $/GB | 슬롯 | 전력 | 비고 |
|---|---|---|---|---|---|---|
| RTX 3090 (중고) | 24 GB | $1,200 [S10] | $50.00 | 1 | 350 W | 최저 $/GB, 대역폭 936 GB/s [S10] |
| RTX 4090 (중고) | 24 GB | $2,390 [S10] | $99.58 | 1 | 450 W | 대역폭 1,008 GB/s [S10] |
| RTX 5090 | 32 GB | $3,300 (MSRP $1,999) [S10] | $103.12 | 1 | 575 W | 대역폭 1,792 GB/s [S10] |
| RTX A6000 (중고) | 48 GB | $4,505 중위 [S9] / $4,629.99 실매물 [S11] | $96.46 | 1 | 300 W | 단일 슬롯 48GB |
| 2× RTX 3090 | 48 GB | $2,400 [S10] | $50.00 | 2 | 700 W | 최저가 48GB, 슬롯·PSU 2배 |

## 반증

**가설 A: "3B 를 여러 개 돌리면 14B 하나보다 품질이 높다."** 반증됐다. 같은 소형 모델 집합에서 정적 단일 모델의 GSM8K 최고값은 3B 계열 0.067, 14B 0.077 이었고, 라우팅을 붙여야 0.139 가 됐다 [S4]. 즉 **모델을 늘리는 것만으로는 14B 를 넘지 못하고, 라우팅/선택 계층이 있어야 넘는다.** 그런데 라우팅은 토큰당 비용을 0.0025→0.0178 로 7.1배 올린다 [S4]. 16GB 에서 4개 모델을 상주시킬 VRAM(15.92 GiB)조차 없으므로(실측), 가설 A 는 이 하드웨어에서 실행 불가이기도 하다.

**가설 B: "로컬 추론은 클라우드보다 항상 싸다."** 반증됐다. 하루 3M 토큰 규모에서 78% 로컬 + 22% 프런티어는 월 $233.76, 같은 78% 를 저가 클라우드로 보내면 $121.21 이다 — 로컬 쪽이 92.9% 더 비싸다 [S7]. 로컬이 이기는 조건은 하루 약 1,700만 토큰 이상이거나, 데이터가망을 못 떠나는 경우, 오프라인 요구가 있을 때로 한정된다 [S7]. 이 보고서의 16GB 단일 사용자 시나리오는 그 문턱의 1/5 수준이다.

**가설 C(부분 반증): "카드를 크게 사면 엔지니어링이 줄어 무조건 이득이다."** 조건부로만 참이다. 48GB 로 가는 추가 $2,239.99 는 시니어 엔지니어 18.6시간과 등가다(실측 계산). 16GB 에서 반복적으로 겪는 실패(부분 오프로드로 처리량 50% 손실 [S18], CPU 레이어 10~20배 지연 [S19], 8k KV 2~4 GB 로 인한 OOM [S17])를 18.6시간 이상 디버깅할 것이 확실할 때만 이득이다. 그 미만이면 4-bit 8B 로 내리는 편이 싸다.

## 실측

이 저장소를 실행한 호스트(Windows 10.0.26200.9711, RTX 5060 Ti 16GB, Python 3.12.10)에서 직접 실행한 명령과 출력이다. 별도 출력 파일은 만들지 않고 본문에 기록한다.

**M1. 실제 사용 가능한 VRAM**

```
> nvidia-smi --query-gpu=name,memory.total,memory.used,memory.free,power.limit --format=csv,noheader
NVIDIA GeForce RTX 5060 Ti, 16311 MiB, 1047 MiB, 15004 MiB, 180.00 W
```

총 16,311 MiB, 유휴 사용 1,047 MiB, 가용 15,004 MiB(=14.65 GiB), 전력 상한 180 W. 아래 모든 예산 계산은 16,311 이 아니라 **14.65 GiB** 를 기준으로 한다.

**M2. 호스트 병렬 자원**

```
> wsl -e sh -c "nproc; free -m | head -2"
16
               total        used        free      shared  buff/cache   available
Mem:           15992        1413       14907           3         328       14578
```

vCPU 16, 가용 RAM 14,578 MB. 에이전트 4개를 띄우면 프로세스·컨텍스트·툴 출력 버퍼가 이 RAM 을 나눠 쓴다.

**M3. 3×3B + 14B 상주 가능성 (계산)**

4.5-bit 양자화 가정:

```
14B = 14e9 × 4.5/8 = 7.88 GB = 7.34 GiB
3B  =  3e9 × 4.5/8 = 1.69 GB = 1.57 GiB  (×3 = 4.71 GiB)
가중치 합계 = 12.05 GiB
```

8k 컨텍스트 KV (14B 는 Qwen3-14B config 40 layers × 8 KV heads × 128 dim × 2 bytes = 160 KiB/token, 3B급은 28 layers × 8 heads × 128 dim = 112 KiB/token 가정):

```
14B:  160 KiB × 8,192 = 1.25 GiB
3B×3: 112 KiB × 8,192 × 3 = 2.63 GiB
KV 합계 = 3.88 GiB
총계 = 12.05 + 3.88 = 15.92 GiB  vs  가용 14.65 GiB  →  1.27 GiB 초과
```

결론: 4개 모델 동시 상주는 8k 컨텍스트에서 **1.27 GiB 부족**으로 실패한다. 컨텍스트를 4k 로 줄여도 KV 가 1.94 GiB 라 총 13.99 GiB 로 겨우 들어오지만, 런타임 오버헤드 1~2 GB [S17] 를 넣으면 다시 넘친다.

**M4. 단가 계산**

```
> python -c "p=[('3090',1200,24),('4090',2390,24),('5090',3300,32),('a6000',4629.99,48)];print(' '.join('%s=%.2f/GB'%(n,v/g) for n,v,g in p))"
3090=50.00/GB 4090=99.58/GB 5090=103.12/GB a6000=96.46/GB
```

**M5. 하드웨어 상향을 엔지니어 시간으로 환산**

```
> python -c "print(round((4629.99-2390)/120.70,1), round((2390-1200)/120.70,1), round(2400/48,2))"
18.6 9.9 50.0
```

해석: 4090→A6000 추가 $2,239.99 = 18.6시간, 3090→4090 추가 $1,190 = 9.9시간, 2×3090 으로 48GB 를 만들면 $/GB 50.0. 즉 **같은 48GB 를 $2,400(2×3090) 또는 $4,629.99(A6000) 로 살 수 있고, 차액 $2,229.99 는 슬롯·PSU·소음·안정성을 사는 값**이다.

**M6. 로컬 vs 저가 클라우드 역전 폭**

```
> python -c "print(round(233.76-121.21,2), round((233.76-121.21)/233.76*100,1))"
112.55 48.1
```

78% 로컬 구성이 저가 클라우드 대비 월 $112.55, 48.1% 더 비싸다 [S7] 값으로 계산. (S7 은 "−50% vs all-frontier" 를 강조하지만, 비교 대상이 저가 티어로 바뀌면 부호가 뒤집힌다.)

## 미해결

- **3B급 모델의 실제 KV 캐시 계수 미확인.** M3 의 112 KiB/token 은 28 layers·8 KV heads·head_dim 128 가정값이며, 실제 Qwen3-4B/Llama-3.2-3B config 로 검증하지 않았다. 차단 요인: 각 모델 config.json 을 이번 세션에서 가져오지 않았다. 해소 방법: 모델별 config 를 받아 `2 × layers × kv_heads × head_dim × 2 bytes` 로 재계산.
- **GPU 가격의 시점 편차가 크다.** 4090 은 실거래 $2,390 과 호가 $3,500 이 46% 차이 나고 [S10][S9], 5090 은 MSRP $1,999 와 실판매 $6,999 호가가 3.5배 차이 난다 [S10][S9]. 구매 결정에는 실거래(verified sold)를 써야 하나, 표본이 90일·수백 건 수준이라 지역 편차가 남는다. 차단 요인: 단일 시점 스냅샷. 해소 방법: 2주 간격으로 동일 소스 재조회해 중위값 추세 확인.
- **엔지니어 시간 단가는 미국 시니어 기준이다.** $120.70/hr 는 BLS 75백분위·완전부하 환산이며 [S21], 국내·계약직 단가를 쓰면 X3 의 18.6시간 문턱이 달라진다. 차단 요인: 이 프로젝트의 실제 인건비 미확정. 해소 방법: 실제 시급을 대입해 `(카드가 − 현재카드가) ÷ 실제시급` 재계산.
- **X2 의 API 단가는 2026년 10~11월 공개 목록가다.** DeepSeek·Claude·Qwen 단가를 인용했으나 [S5][S6][S7], 이 보고서는 그 API 를 직접 호출해 과금을 확인하지 않았다. 차단 요인: 결제 계정·과금 실험 미실시. 해소 방법: 1,000 요청 배치를 실제로 보내 청구서와 대조.
- **앙상블(다수결/투표) 자체의 품질 이득은 측정하지 않았다.** 인용한 근거는 모두 라우팅(선택) 계열이며 [S1][S2][S4], 동일 프롬프트를 3개 모델에 보내 투표하는 방식의 정확도 이득은 이번 조사 범위 밖이다. 차단 요인: 4개 모델 동시 상주가 VRAM 상 불가(M3). 해소 방법: 4-bit 3B 3개만 상주시켜 소형 벤치마크에서 단일 3B 와 비교.

## 다음 검증

1. Qwen3-4B / Llama-3.2-3B 의 config.json 을 받아 M3 의 KV 계수를 실제값으로 교체하고, 8k·4k·2k 에서 총 VRAM 을 재계산한다. 판정 기준: 총계가 14.65 GiB 이하인 최대 컨텍스트를 숫자로 특정.
2. 4-bit 8B 단일 모델을 이 호스트에 올려 8k 컨텍스트에서 처리량(tok/s)과 피크 VRAM 을 측정한다. 판정 기준: `ollama ps` 또는 `nvidia-smi` 에서 100% GPU, OOM 0회.
3. bge-m3 + bge-reranker-v2-m3 를 동시에 올려 검색 1회 지연과 VRAM 피크를 측정하고, M4 의 2.3 GB 가정과 대조한다. 판정 기준: 실측 피크가 가정의 ±20% 이내.
4. 동일 프롬프트 100건을 3B 3개 앙상블과 14B 단일에 각각 통과시켜 정확도와 총 지연을 비교한다. 판정 기준: 앙상블이 정확도 +5%p 이상이면서 지연 2배 이내일 때만 채택.
5. 로컬 8B + 클라우드 승급 에이전트를 1주일 운영해 실제 승급률과 실패율을 로그로 수집한다. 판정 기준: 승급률 30% 이하이면 X2 하이브리드 유지, 70% 초과면 전량 API 로 전환.


---

## CANON 대조 및 재검산 (2026-11-28)

대조 기준: `docs/CANON.md`(2026-11-28, 41행). 2026-11-27 선행 리서치이므로 본문 수치는 덮어쓰지 않고 차이만 병기한다.

| 지표 | 값·단위 [provenance] | 조건 | 출처 | CANON 대응 | 판정 |
|---|---|---|---|---|---|
| VRAM 총량/사용/가용 | 16,311 / 1,047 / 15,004 MiB [실측] | 유휴, 2026-11-27 | B13 M1 | CANON M-01 16,311 / 806 MiB | 사용량 차 241 MiB, 시점 차이 |
| 3×3B+14B 상주 | 15.92 GiB, 가용 14.65 대비 +1.27 [계산] | 4.5-bit 가중치 12.049 + 8k KV 3.875 = 15.924 GiB | B13 M3 | CANON 미등재 | 재검산 일치(반올림 15.92) |
| 하이브리드 비용 | $233.76 vs $121.21, +48.1% [계산] | 78% 로컬, 3M 토큰/일 | B13 M6 / S7 | CANON 미등재 | 대조 불가 |

## 정정 이력

| 날짜 | 이전값 → 새값 | 근거 |
|---|---|---|
| 2026-11-28 | (절 없음) → `## CANON 대조`·`## 정정 이력` 추가. 본문 수치 변경 0건 | w07 CANON 대조 지시 |
| 2026-11-28 | 15.92 GiB·1.27 GiB 초과 재검산 → 원문과 반올림 일치(15.924 / 1.274) | 12.049+3.875. 본문 2자리 표기 유지 |