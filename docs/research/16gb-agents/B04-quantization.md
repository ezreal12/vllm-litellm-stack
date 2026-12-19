# B04. 양자화 — 16GB 에이전트 워크로드의 포맷 선택, 캘리브레이션, KV 캐시

조사일 2026-11-27. 대상: 단일 16GB 소비자 GPU 에서 툴콜/코드 에이전트를 돌릴 때의 양자화 결정.
부속 계산: `docs/research/16gb-agents/calc/quant-bytes.md`

## 결정

1. **가중치는 GGUF Q4_K_M 이상(Q5_K_M 권장)을 기본으로 하고, 64k 컨텍스트가 필요하면 KV 캐시를 FP8 로 내린다.** 7B Q4_K_M(3.667 GiB) + BF16 64k KV(8.00 GiB) = 11.67 GiB 로 14 GiB 안에 들어오지만, 같은 조건에서 Q8_0(6.927 GiB)은 14.93 GiB 로 0.93 GiB 초과한다. 14B 는 Q4_K_M(7.334 GiB) + BF16 64k KV(10.00 GiB) = 17.33 GiB 로 불가능하고, FP8 KV(5.00 GiB)로 내려야 12.33 GiB 가 된다(계산: calc/quant-bytes.md §4).
2. **품질 판정은 perplexity 가 아니라 태스크 성공률 + 툴콜 실패 채널로 한다.** 4비트에서 최종 태스크 점수는 ±7.5pp 동등 범위 안에서 움직이지 않지만, 툴명 환각률은 19.5%→38.3%(+18.8pp), 실패 이벤트량은 649→1,646건(2.5배)으로 늘었다(S15). 점수만 보면 "무손실"로 오판한다.
3. **캘리브레이션 데이터는 에이전트 트레이스 중심으로 고정한다.** 툴콜 비중 17%→58% 로 바꾸면 툴명 정확도가 0.350→0.398(+4.8pp) 이고, 276개 텐서 중 113개의 비트 배정이 바뀐다(S14). 4비트 이상에서는 캘리브레이션 종류가 통계적으로 유의하지 않다는 반론도 있으므로(S12), 4비트는 기본값으로, 3비트 이하는 트레이스 캘리브레이션을 필수로 둔다.
4. **30B-MoE 급은 16GB 카드에서 배제한다.** Qwen3-30B-A3B Q4_K_M 공개 파일이 18,556,685,824 B = 17.28 GiB 로, 가중치만으로 14 GiB 를 3.28 GiB 초과한다(S25, 계산 §4). 16GB 에서는 7B~14B dense 가 상한이다.
5. **재현성은 "같은 시드"로 보장되지 않는다.** 같은 `--seed 123` 으로 5회 양자화했더니 승격 레이어 수가 132/134/135/136/138, bpw 4.992~5.013 으로 매번 달랐다(S22). 비교 실험은 반복 실행 분산을 오차항으로 넣고, 캘리브레이션 데이터 파일 자체를 고정·배포한다(S23).

## 근거

아래 수치는 모두 "측정 조건"을 함께 적었다. 조건 없는 수치는 인용하지 않았다.

### Q1. 가중치 양자화 포맷 비교 — GGUF k-quant/IQ, AWQ, GPTQ, EXL2/EXL3, FP8

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| Q4_K 블록은 4.5 bpw, 32-가중치 블록 8개 슈퍼블록, 6비트 scale+min | 4.5 bpw | S02 | "Q4_K … 4.5 … Superblocks has 8 blocks ( 32 weights per block) … block_scale (6-bit) + block_min (6-bit)" | 2026-11-27 |
| IQ4_XS 는 4.25 bpw 로 Q4_K(4.5)보다 작다 | 4.25 bpw | S02 | "IQ4_XS … 4.25 … Superblocks has 8 blocks ( 32 weights per block)" | 2026-11-27 |
| Llama-3.1-8B Q4_K_M 실측: 4.8944 bpw, 4.58 GiB, 생성 71.93 t/s(@128토큰) | 4.8944 bpw / 4.58 GiB / 71.93 t/s | S01 | "\| Q4_K_M \| 4.8944 \| 4.58 \| 821.81 ±21.44 \| 71.93 ±1.52 \|" | 2026-11-27 |
| 같은 모델 Q8_0: 8.5008 bpw, 7.95 GiB, 생성 50.93 t/s — Q4_K_M 대비 용량 1.74배, 생성속도 0.71배 | 8.5008 bpw / 7.95 GiB / 50.93 t/s | S01 | "\| Q8_0 \| 8.5008 \| 7.95 \| 865.09 ±8.30 \| 50.93 ±0.08 \|" | 2026-11-27 |
| IQ4_XS 는 Q4_K_M 보다 작고(4.17 GiB vs 4.58 GiB) 생성도 빠르다(77.51 vs 71.93 t/s) | 4.17 GiB / 77.51 t/s | S01 | "\| IQ4_XS \| 4.4597 \| 4.17 \| 771.80 ±11.38 \| 77.51 ±0.20 \|" | 2026-11-27 |
| Llama-2-13B 에서 EXL2 4.25bp 는 Q4_K_M 과 PPL 이 사실상 동일(4.34897 vs 4.33326)하면서 생성은 1.85배 빠르다(56.90 vs 30.83 t/s) | PPL 4.34897 / 56.90 t/s | S03 | "\| llama-2-13b-EXL2-4.250b \| 4,34897 \| … \| 56,90 \|" | 2026-11-27 |
| GGUF 최상위 구간(Q8_0~Q5_K_M)은 top-1 일치율 하락이 1.58pp 뿐이지만, Q4_K_M~IQ1_M 구간은 19.25pp 떨어진다 | 1.58pp / 19.25pp | S05 | "From Q8_0 to AD-Q5_K_M, top-1 agreement falls by 1.58 percentage points. From AD-Q4_K_M to AD-IQ1_M, it falls by 19.25 percentage points." | 2026-11-27 |
| AD-Q4_K_M 은 17.1 GB 에서 top-1 일치 95.59%, AD-IQ1_M 은 8.5 GB 에서 76.34% | 95.59% @17.1GB / 76.34% @8.5GB | S05 | "AD-Q4_K_M reaches 95.59% top-1 agreement at 17.1 GB; AD-IQ1_M reaches 76.34% at 8.5 GB." | 2026-11-27 |
| Gemma 4 12B·RTX 5090 테스트에서 같은 파일 크기의 EXL3 대비 GGUF Q5_K_M 이 원본에 30% 더 가까웠고, ExLlamaV3 프롬프트 처리는 2배 이상 빨랐다 | 30% / 2배 | S05 | "a GGUF Q5_K_M build stayed about 30% closer to the original than EXL3 at the same file size; ExLlamaV3 processed prompts more than twice as fast" | 2026-11-27 |
| AWQ 와 GPTQ 는 4비트에서 사실상 같은 체크포인트를 만들고 vLLM 동일 커널로 돈다 | 구분 없음(4-bit) | S05 | "at 4 bits both produce similar checkpoints that run on the same kernels in vLLM" | 2026-11-27 |
| AutoAWQ 저장소는 2025-05 아카이브되었고 AWQ 지원은 vLLM llm-compressor 로 이동했다 | 아카이브 2025-05 | S04 | "the AutoAWQ repository was archived in May 2025, and AWQ support moved into vLLM's llm-compressor" | 2026-11-27 |
| FP8(W8A8)은 H100 에서 BF16 대비 처리량 +26.7% (16,452.52 vs 13,305.38 tok/s, ShareGPT 1000 프롬프트) | +26.7% / 16,452.52 tok/s | S06 | "\| FP8 Static \| 16452.52 (+26.7%) \|" | 2026-11-27 |
| EXL3 는 평균 비트레이트를 임의로(예: 3.7bpw) 지정할 수 있지만 NVIDIA 전용이고 dense 모델이 VRAM 에 전부 올라가야 한다 | 임의 bpw, CUDA 전용 | S05 | "a model can be sized to your exact VRAM … ExLlamaV3 is built mainly for NVIDIA GPUs … dense models must fit entirely in VRAM" | 2026-11-27 |

정리: 16GB·에이전트 조건에서 **품질/용량 효율 1위는 GGUF Q4_K_M~Q5_K_M**, **속도 1위는 EXL2/EXL3(단, CUDA 전용·전량 VRAM 상주)**, **이식성 1위는 GGUF**(CPU/Apple/부분 오프로드). FP8 가중치는 8bpw 라 7B 에서 6.519 GiB 를 차지해 16GB 에서 KV 여유를 7.48 GiB 로 줄인다(calc §4).

### Q2. 에이전트 트레이스 기반 캘리브레이션 — 일반 텍스트 vs 툴콜/코드/JSON

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| 4비트·8비트에서는 캘리브레이션 데이터 종류(Random/Mixed/Code)가 pass@1 에 통계적으로 유의한 차이를 만들지 않았다(CodeLlama, DeepSeek-Coder, Python/Java) | 유의차 없음(≥4bit) | S12 | "For 8-bit and 4-bit models, we do not observe a statistically significant difference in pass@1 score between models quantized with different calibration datasets." | 2026-11-27 |
| 3비트·2비트는 캘리브레이션에 민감하고, 코드 샘플이 포함되면 유의하게 개선되지만 3비트는 여전히 fp16 대비 유의한 격차가 남는다 | 3bit 개선, 격차 잔존 | S12 | "3-bit and 2-bit precision models are more sensible to the samples provided in the calibration dataset … the difference in pass@1 score is still statistically significant" | 2026-11-27 |
| 태스크 인지 캘리브레이션은 2비트에서 6개 모델·10개 태스크 평균 +1.83pp 를 회복했다 | +1.83pp (2-bit) | S13 | "At two bits, SignRound V2 gains 1.83 percentage points in mean ten-task accuracy over generic-text calibration across six models." | 2026-11-27 |
| 툴콜 캘리브레이션 비중을 17%→58% 로 올리면 툴명 정확도 0.350→0.398(+4.8pp), 오류 17→12건, 276개 텐서 중 113개 비트 배정이 바뀐다(동일 모델·동일 5.0 BPW) | +4.8pp / 113 of 276 | S14 | "Using a calibration mix with 58% tool-calling traces changes the layer allocation: 113 of 276 weight tensors receive a different bit-width assignment." | 2026-11-27 |
| 민감해진 레이어는 초기 1~8층에 몰린다 — 툴콜 트리거 회로를 담당하는 구간이다 | 레이어 1–8 | S14 | "The layers that 'wake up' as sensitive under tool-call data are concentrated in early layers (1-8)" | 2026-11-27 |
| 순진한 4비트는 툴콜 트리거 실패가 72.8%까지 오르고, BF16 은 16.5%다 | 72.8% vs 16.5% | S14 | "Naive 4-bit: 72.8% of rows fail this way (catastrophic) … Vanilla BF16: 16.5%" | 2026-11-27 |
| 에이전트용 캘리브레이션 코퍼스는 256 시퀀스 중 160개를 "general coding and tool-using agent traces", 40개를 GPU 커널 최적화 트레이스로 구성한다 | 160+40 / 256 시퀀스 | S28 | "56 … high-variance v3/v5 text / 160 … General coding and tool-using agent traces / 40 … Hard GPU-kernel optimization traces" | 2026-11-27 |

해석: 4비트는 캘리브레이션 민감도가 낮아 "아무 텍스트"로도 무난하지만, **에이전트에서 문제가 되는 것은 평균 품질이 아니라 툴콜 트리거 회로**다. 3비트 이하로 내려가거나 툴콜 실패율이 이미 높은 모델군이면 트레이스 캘리브레이션이 실질 이득을 만든다(S14, S13).

### Q3. KV cache 양자화 — FP8, INT8/INT4, per-channel/per-head, 64k 손실

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| 64k 컨텍스트 KV 크기: Llama-3.1-8B BF16 8.00 GiB / FP8 4.00 GiB / INT4 2.00 GiB, Qwen3-8B BF16 9.00 GiB, Qwen3-30B-A3B BF16 6.00 GiB | 8.00 / 4.00 / 2.00 GiB @64k | S27 | 계산: `2 × layers × kv_heads × head_dim × bytes × 65536` | 2026-11-27 |
| Qwen3-30B-A3B KV 는 96 KiB/token (48층/4 KV헤드/128 dim, fp16) | 96 KiB/token | S26 | "2 × 48 × 4 × 128 × 2 bytes = 96 KiB per token" | 2026-11-27 |
| FP8 KV + FP8 attention 은 Hopper 에서 128k needle-in-a-haystack 정확도가 91%→13% 로 붕괴했다(FP32 누산 정밀도 문제), 2단 누산 수정 후 89% 회복 | 91%→13%→89% @128k | S09 | "FP8 accuracy dropped from 91% (BF16 baseline) to just 13% … brought the FP8 accuracy back to 89%" | 2026-11-27 |
| 수정 후 FP8 KV 는 MRCR AUC@128k 의 97~98% 를 회복한다 | 97–98% AUC@128k | S09 | "FP8 KV-cache and attention quantization recovers 97-98% of the baseline AUC@128k score." | 2026-11-27 |
| MoE(Qwen3-30B-A3B) 256k 에서는 94~98% 회복, 모델 가중치가 BF16 이면 94%, FP8 이면 98% | 94–98% @256k | S09 | "AUC recovery is about 94% in the BF16-model setting and about 98% in the FP8-model setting." | 2026-11-27 |
| 위 수치는 per-tensor 무보정(scale=1.0) 최악 조건이다 — 보정하면 더 좋아진다 | scale=1.0, 무보정 | S09 | "All evaluations use per-tensor uncalibrated quantization scales (i.e., scale = 1.0) … represents the worst-case scenario" | 2026-11-27 |
| 30k 토큰 하드 검색(4개 코드 동시 정확): BF16 88%, fp8 82%, fp8_per_token_head 88%, int8_per_token_head 90%, int4_per_token_head 80% | 88 / 82 / 88 / 90 / 80 % | S10 | "\| `auto` (BF16) \| 88% \| … \| `fp8` \| 82% \| … \| `int8_per_token_head` \| 90% \|" | 2026-11-27 |
| 같은 실험에서 3비트 KV 만 노이즈를 넘는 손실을 냈다(BF16 이 맞힌 10개를 잃고 1개를 얻음, p=0.012) | 70% vs 88%, p=0.012 | S10 | "Only 3-bit loses recall beyond noise … failed 10 trials that BF16 passed and passed one that BF16 failed (p = 0.012)" | 2026-11-27 |
| 4비트 이하 KV 는 50 trial 로는 BF16 과 구분되지 않는다(per-token-head INT8/FP8 은 동일 수준) | 손실 1–4 trial, p≥0.13 | S10 | "Everything down to 4 bits is within what 50 trials can resolve." | 2026-11-27 |
| KV 용량: FP8 은 토큰 1.96배, INT4 per-token-head 는 3.7배를 담는다(BF16 대비, 67~68 GiB 캐시 풀 기준) | 1.96× / 3.7× | S10 | "INT4 per token and head holds 3.7 times as many tokens as BF16, the most of all." | 2026-11-27 |
| 30B MoE 에서 FP8 KV 만으로 256k 검색 AUC 가 45.8%→43.1% (−2.7pp) 떨어졌다 | −2.7pp @256k | S11 | "one 30B MoE dropped from 45.8% to 43.1% AUC on FP8 alone, a 2.7-point loss" | 2026-11-27 |
| perplexity 로는 KV 양자화 손실을 못 본다 — 3비트 프리셋도 WikiText-2 PPL 이 9.722 vs 9.7218 로 동일했다(캐시를 읽지 않는 경로) | 9.722 vs 9.7218 | S10 | "our WikiText-2 perplexity … came out at 9.722 for BF16 and at the same value, 9.7218, for all three TurboQuant presets" | 2026-11-27 |

64k 판단: 64k 에서 BF16 KV 는 7B 기준 8 GiB 로 14 GiB 예산의 57% 를 먹는다(calc §4). FP8 로 내리면 4 GiB 가 되어 7B Q8_0 조합도 들어온다. 품질 근거는 30k 실측(유의차 없음, p≥0.13)과 128k AUC(97~98%)이고, 64k 단독 측정은 확보하지 못했다(→ 미해결).


### Q4. 혼합 정밀도 — 민감 레이어 고정밀 유지

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| `down_proj` 가 민감한 모델에서는 int4/fp4 대신 int8/fp8 로 올리고, 결과 config 의 format 이 `mixed-precision` 으로 표기된다 | down_proj: int8 또는 fp8 | S18 | "the `down_proj` layer has shown greater sensitivity, and performance can be improved by quantizing this layer to int8 or fp8 instead of int4 or fp4" | 2026-11-27 |
| 스파이크 기반 접근은 down_proj 2~3개만 FP16 으로 남긴다: LLaMA3-8B 2·32층, LLaMA2-7B 2·31층, LLaMA2-13B 4·39층, Mistral-7B 2·31·32층 | 2–3개 투영 유지 | S19 | "We compute these specific projections in FP16 precision, while the rest of the model's operations are executed in lower precision." | 2026-11-27 |
| 해당 down_proj 활성값 스파이크는 최대 2500 까지 오르며, E4M3 최대표현값 448 로는 부족해 E5M2(최대 57344)를 선택했다 | 스파이크 2500 / E4M3 448 / E5M2 57344 | S19 | "significant spiking values that can reach up to 2500 … we opted for the E5M2 format, which has a maximum representable value of 57344, rather than E4M3, which is limited to a maximum of 448" | 2026-11-27 |
| 민감도 순위: c_proj/down_proj 가 최상위(1.0e-4~1.4e-4, TinyLlama down_proj 3.3e-5), k_proj/q_proj 는 최하위(2.7e-5 / 5.1e-6 / 9.5e-6) | 1.4e-4 vs 5.1e-6 (약 27배) | S20 | "the consistently high sensitivity of the final projection layers (c_proj) … with sensitivity scores ranging from 1.0e-04 to 1.4e-04 … k_proj and q_proj … even lower values of 5.1e-06 and 9.5e-06" | 2026-11-27 |
| Q4_K_M 자체가 이미 혼합 레시피다 — attention value 와 FFN down 일부를 Q6_K 로 올린다 | 부분 Q6_K | S04 | "Q4_K_M stored half of the attention value and feed-forward down-projection tensors in Q6_K and everything else in Q4_K" | 2026-11-27 |
| Hessian trace 기반 배분은 평균 비트를 `4R + 2(1−R)` 로 두고 민감 층에 4비트를 몰아준다 | avg bits = 4R+2(1−R) | S29 | "average bits=4×R+2×(1-R) … where R denotes the proportion of weights quantized at 4 bits" | 2026-11-27 |

16GB 관점: FP16 로 남기는 텐서가 2~3개 투영뿐이라 예산 충격은 작다(S19). 반대로 k_proj/q_proj 는 4비트로 내려도 손실이 작다는 근거가 있으므로(S20), "전부 Q4" 보다 "down_proj 만 Q6/FP8" 쪽이 같은 바이트에서 유리하다.

### Q5. 양자화 후 평가 하네스 — perplexity 대신 태스크 성공률·툴콜 유효율

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| τ²-bench 8개 셀(모델 2계열 × dense/MoE × 2도메인, 셀당 456 에피소드, 16/8/4비트)에서 최종 태스크 점수 변화는 다중비교 보정을 통과하지 못했고, 최대 셀은 ±7.5pp 동등 범위 안이었다 | 8셀, 456 episodes, ±7.5pp | S15 | "No cell shows a score change that survives multiple-comparison correction … equivalence testing bounds the change within ±7.5 points." | 2026-11-27 |
| 같은 실행에서 툴명 환각률은 19.5%→38.3%(+18.8pp, CI [14.0,23.6])로 2.0배, 이벤트량은 649→1,646건으로 2.5배가 됐다 | +18.8pp / 2.5× | S15 | "4-bit quantization raises the Gemma-4 dense hallucination rate from 19.5% to 38.3% … a 2.5× growth in event volume (649→1,646)" | 2026-11-27 |
| 오류 예산을 조이면 점수 격차가 드러난다: K=10 에서 1.3pp, K=5 에서 7.5pp, K=2 에서 16.7pp | 1.3 → 7.5 → 16.7 pp | S15 | "It is 1.3 points at the default K=10, then 7.5 at K=5 and 16.7 at K=2, roughly a 13× widening" | 2026-11-27 |
| 실패 집합은 정밀도와 무관하게 동일하다 — 순위상관 ≥0.94, 신규 이벤트 0.18% | ≥0.94 / 0.18% | S15 | "The failure set is the same at every precision (rank correlation ≥0.94, 0.18% novel events)." | 2026-11-27 |
| 에피소드당 실패 툴콜 1.45→3.64건, 호출 수 7.3→9.4, 턴 16.4→17.9 — 양자화가 만든 실패를 에이전트 루프가 복구하며 비용을 되돌려받는다 | 1.45→3.64 / 7.3→9.4 | S15 | "quantization raises failed tool calls per episode from 1.45 to 3.64 … (16.4→17.9 turns, 7.3→9.4 calls)" | 2026-11-27 |
| BFCL v4(n=200, seed 3개, greedy): Qwen3-0.6B 는 Q4_K_M 에서 AC 0.605→0.575·FCR 0.822→0.798 이 유의하게 하락, Qwen3-1.7B 는 전 구간 유의차 없음 | AC −0.030 / FCR −0.024 | S16 | "\| Qwen3-0.6B \| Q4_K_M \| 0.873 \| 0.930 \| 0.575 \| 0.798 … \| **AC & FCR yes**" | 2026-11-27 |
| 모델 계열이 크기보다 민감도를 잘 예측한다 — Llama-3.2-1B 는 가장 약한 Q8_0 에서도 SVR 하락이 유의(0.327→0.305), Qwen3-1.7B 는 전 구간 무차이 | 0.327→0.305 (Q8_0) | S16 | "Llama-3.2-1B \| Q8_0 \| 0.305 … \| **SVR, AC & FCR yes**" | 2026-11-27 |
| 어려운 태스크에서 손실이 커진다: Llama-3.2-1B Q4_K_M 의 SVR 이 0.572→0.338 (−0.233, T2 병렬호출+T3 ToolACE) | −0.233 abs | S16 | "Llama-3.2-1B \| Q4_K_M \| 0.338 … ~5x the T1+T6 drop" | 2026-11-27 |
| 하네스 아티팩트를 분리하지 않으면 4비트가 과소평가된다 — toolcall_only 1.000→0.000 은 파서 문제였고 재채점에서 1.000 으로 복구됐다 | 0.000 → 1.000 (재채점) | S17 | "re-scoring the same recorded outputs returned the correct arguments … The paper still reports the run as scored at the time (0.000)" | 2026-11-27 |
| 독립 양자화 체크포인트(AWQ W4A16, vLLM)는 같은 항목을 1.000 으로 통과해, 툴 디스패치 붕괴가 양자화 효과가 아님을 보였다 | AWQ 1.000 | S17 | "A later run of the same model as W4A16 AWQ on vLLM scored `toolcall_only` at 1.000." | 2026-11-27 |
| perplexity 는 방향까지 틀릴 수 있다 — 4비트 3개 arm 이 전부 fp16 보다 툴 도메인 PPL 이 낮았고, 무보정 arm 이 PPL 최고·일치도 최악이었다 | PPL 역전 | S30 | "All three 4-bit arms scored lower tool-domain perplexity than the full-precision model … The arm with no calibration at all had the best tool perplexity … and the worst agreement" | 2026-11-27 |

권장 하네스: (a) 태스크 성공률, (b) 툴콜 스키마 유효율(SVR), (c) 툴명 환각률, (d) 오류 예산 K 를 조인 생존율 S(K) — 네 개를 함께 보고한다. 단일 점수만 보면 S15 의 +18.8pp 손실이 0pp 로 보인다.

### Q6. 양자화 커널 성능 — Marlin/Machete/ExLlama 실제 처리량

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| RTX 4090(Qwen3-8B, ShareGPT 1000 프롬프트, vLLM 0.9.2): AWQ 5,653.4 tok/s 로 BF16 3,869.3 대비 +46.1%, AWQ Marlin 5,536.7(+43.1%) | 5,653.4 vs 3,869.3 tok/s | S06 | "\| AWQ \| 5653.4 (+46.1%) \| … \| AWQ Marlin \| 5536.7 (+43.1%) \|" | 2026-11-27 |
| H100 에서는 Int4-W4A16 13,605.46 tok/s 가 BF16 13,305.38 을 근소하게 앞서고, FP8 Static 16,452.52(+26.7%)가 최고였다 | 13,605.46 vs 13,305.38 / 16,452.52 | S06 | "\| FP8 Static \| 16452.52 (+26.7%) \| … \| Int4-W4A16 \| 13605.46 \| … \| BF16 \| 13305.38 \|" | 2026-11-27 |
| A100 에서는 양자화가 BF16 을 못 넘는다: BF16 10,338.25 vs AWQ 9,611.61 vs GPTQ-Marlin(Int4) 8,146.73 | 10,338.25 / 9,611.61 / 8,146.73 | S06 | "\| BF16 \| 10338.25 \| … \| GPTQ-Marlin (Int4) \| 8146.73 \|" | 2026-11-27 |
| Machete 는 batch/prefill 128 이상에서 FP16 과 경쟁하며, 70B 1×H100 에서 3+ req/s 구간 geomean 입력 +29%·출력 +32% | batch ≥128 / +29%·+32% | S07 | "At batch sizes of 128 and above, the performance is competitive with FP16 … geomean speedup of 29% for input token throughput and 32% for output token throughput" | 2026-11-27 |
| Marlin 은 A10 에서 16~32 요청까지 거의 4배였지만 128 요청에서 약 1.5배로 떨어진다 | ~4× → ~1.5× | S08 | "On an A10, Marlin measured close to the full 4x speedup over 16 bits up to 16 to 32 requests, falling to about 1.5x at 128." | 2026-11-27 |
| 이론 상한(H100, Llama-3.1-8B 1요청 디코드): BF16 15.0 GB/step·4.5 ms ≈ 220 tok/s, FP8 8.0 GB·2.4 ms ≈ 420 tok/s, int4 4.7 GB·1.4 ms ≈ 720 tok/s | 220 / 420 / 720 tok/s | S08 | "that's a ceiling of about 220 tokens per second in BF16, 420 in FP8, and 720 in int4" | 2026-11-27 |
| 배치가 커지면 int4 이 역전된다: 256 요청에서 3.9 ms vs FP8 2.4 ms (int4 는 90 요청 부근부터 16비트 연산 대기) | 3.9 ms vs 2.4 ms @256 req | S08 | "Past about 90 requests, the int4 step waits on 16-bit math, and by 256 requests it takes about 3.9 ms against FP8's 2.4 ms." | 2026-11-27 |
| llama.cpp 실측(Llama-3.1-8B, 128토큰 생성)에서도 Q4_K_M 71.93 t/s > Q8_0 50.93 t/s (1.41배) | 1.41× | S01 | "\| Q4_K_M \| … \| 71.93 ±1.52 \| / \| Q8_0 \| … \| 50.93 ±0.08 \|" | 2026-11-27 |

에이전트 조건 해석: 에이전트는 (a) 긴 프롬프트 prefill(툴 스키마+컨텍스트)과 (b) batch 1 디코드가 섞인다. batch 1 디코드는 대역폭 병목이라 4비트 이득이 최대(720 vs 220 tok/s 상한, S08)이고, 긴 prefill 은 compute 병목이라 Machete 급 커널이 필요하다(S07). 16GB 단일 GPU·단일 사용자면 대역폭 구간이 지배적이므로 4비트가 유리하다.

### Q7. 재현성 — 캘리브레이션 데이터 고정, 시드

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| 같은 `--seed 123` 으로 5회 실행했더니 승격 레이어 수 132/134/135/136/138, 보고 bpw 4.992~5.013, 가중치 해시 5개가 모두 달랐다 | 5회 → 5개 모델 | S22 | "five identical invocations gave five distinct models: promoted-layer counts of 132, 134, 135, 136 and 138, reported bpw from 4.992 to 5.013, five different weight hashes" | 2026-11-27 |
| 원인은 커널 수준 누산이다 — 동일 배치에서 gradient 1회만 돌려도 값이 달라지고, 197개 레이어 민감도가 중앙값 3%·최대 45% 흔들린다 | 3% / 45% | S22 | "the sensitivities computed over that identical data differ on all 197 layers … (median relative difference about 3%, max 45%)" | 2026-11-27 |
| 시드는 캘리브레이션 샘플 추출만 고정한다 — 데이터는 바이트 동일해도 출력은 아니다 | 시드 ≠ 출력 고정 | S22 | "the seed correctly controls the calibration sample draw … but the sensitivity computation over that data uses nondeterministic reductions" | 2026-11-27 |
| VPTQ 는 같은 장치·시드·캘리브레이션·설정이면 비트 단위 동일 체크포인트를 만든다(원자적 합산 순서를 `segment_reduce` 로 고정) | bitwise identical (동일 장치) | S21 | "VPTQ quantization is reproducible for a fixed device, seed, calibration dataset and configuration: repeated runs produce a bitwise-identical checkpoint" | 2026-11-27 |
| 장치가 바뀌면 비트 동일이 깨진다 — CUDA 와 ROCm 이 다른 RNG 스트림에서 초기 중심을 뽑는다 | 장치 간 불일치 | S21 | "Cross-device results are **not** bit-identical … CUDA and ROCm draw that permutation from different device RNG streams" | 2026-11-27 |
| PyTorch 는 릴리스·커밋·플랫폼 간 재현을 보장하지 않고, 같은 시드로도 CPU/GPU 결과가 다를 수 있다 | 보장 없음 | S24 | "Completely reproducible results are not guaranteed across PyTorch releases, individual commits, or different platforms … even when using identical seeds" | 2026-11-27 |
| 시드 대신 캘리브레이션 데이터 자체를 배포하라고 권고한다 — 시드는 소프트웨어/플랫폼 버전 간 일관성을 보장하지 않는다 | 데이터 배포 권고 | S23 | "using a seed for random sampling does not guarantee consistency across software or platform versions" | 2026-11-27 |
| 다중 시드 비교가 표준 관행이다 — 2비트 캘리브레이션 비교를 4개 시드로 수행했다 | 4 seeds | S13 | "four-seed calibration comparisons to evaluate six data-dependent methods" | 2026-11-27 |
| cuDNN 벤치마킹을 끄지 않으면 같은 장치에서도 알고리즘이 달라진다 | benchmark=False 필요 | S24 | "Disabling the benchmarking feature with `torch.backends.cudnn.benchmark = False` causes cuDNN to deterministically select an algorithm" | 2026-11-27 |

재현성 체크리스트(근거 기반): ① 캘리브레이션 데이터 파일을 해시와 함께 저장·배포(S23), ② 동일 장치에서만 비트 비교(S21), ③ 반복 실행 분산을 오차항으로 보고(S22), ④ `torch.backends.cudnn.benchmark=False` 및 결정론 알고리즘 설정(S24), ⑤ 시드만으로는 불충분하다고 문서화(S22).

## 출처

| ID | URL | 유형 | 확인일 |
|---|---|---|---|
| S01 | https://github.com/ggml-org/llama.cpp/blob/master/tools/quantize/README.md | 코드저장소 | 2026-11-27 |
| S02 | https://github.com/ggml-org/llama.cpp/wiki/Tensor-Encoding-Schemes | 공식문서 | 2026-11-27 |
| S03 | https://oobabooga.github.io/blog/posts/gptq-awq-exl2-llamacpp/ | 블로그 | 2026-11-27 |
| S04 | https://quantization.com/learn/gptq-vs-awq-vs-gguf.html | 블로그 | 2026-11-27 |
| S05 | https://atomic.chat/blog/guides/llm-quantization-explained-gguf-mlx-gptq-awq-exl3-nvfp4 | 블로그 | 2026-11-27 |
| S06 | https://docs.gpustack.ai/2.3/performance-lab/references/the-impact-of-quantization-on-vllm-inference-performance/ | 공식문서 | 2026-11-27 |
| S07 | https://developers.redhat.com/articles/2024/10/14/introducing-machete-mixed-input-gemm-kernel | 블로그 | 2026-11-27 |
| S08 | https://www.wthrajat.com/blogs/int4-vs-fp8/ | 블로그 | 2026-11-27 |
| S09 | https://vllm.ai/blog/2026-04-22-fp8-kvcache | 공식문서 | 2026-11-27 |
| S10 | https://theservingstack.com/kv-cache-quantization | 블로그 | 2026-11-27 |
| S11 | https://particula.tech/blog/kv-cache-quantization-accuracy-loss-benchmarks | 블로그 | 2026-11-27 |
| S12 | https://arxiv.org/html/2503.07103v1 | 논문 | 2026-11-27 |
| S13 | https://arxiv.org/abs/2611.11079 | 논문 | 2026-11-27 |
| S14 | https://github.com/understudylabs/understudy-agent-tools/blob/main/skills/optimize-local-model-compression/SKILL.md | 코드저장소 | 2026-11-27 |
| S15 | https://arxiv.org/pdf/2607.27275.pdf | 논문 | 2026-11-27 |
| S16 | https://github.com/Happynood/quant-toolcall-bench | 코드저장소 | 2026-11-27 |
| S17 | https://huggingface.co/blog/pbhappliedsystems/quantized-tool-calling-scoring-artifacts | 블로그 | 2026-11-27 |
| S18 | https://docs.vllm.ai/projects/llm-compressor/en/0.7.0/examples/quantization_non_uniform/ | 공식문서 | 2026-11-27 |
| S19 | https://arxiv.org/abs/2504.21553 | 논문 | 2026-11-27 |
| S20 | https://huggingface.co/blog/badaoui/sensitivity-aware-mixed-precision-quantizer-v1 | 블로그 | 2026-11-27 |
| S21 | https://github.com/ModelCloud/GPTQModel/blob/main/docs/vptq.md | 코드저장소 | 2026-11-27 |
| S22 | https://github.com/ml-explore/mlx-lm/issues/1759 | 코드저장소 | 2026-11-27 |
| S23 | https://arxiv.org/html/2311.09755v2 | 논문 | 2026-11-27 |
| S24 | https://docs.pytorch.org/docs/main/notes/randomness.html | 공식문서 | 2026-11-27 |
| S25 | https://vramcalculator.io/quant/qwen3-30b-a3b/ | 블로그 | 2026-11-27 |
| S26 | https://specpicks.com/reviews/best-gpu-for-qwen3-30b-a3b-2026 | 블로그 | 2026-11-27 |
| S27 | docs/research/16gb-agents/calc/quant-bytes.md | 실측 | 2026-11-27 |
| S28 | https://huggingface.co/datasets/RESMP-DEV/ptq-calibration-corpus/blob/main/README.md | 코드저장소 | 2026-11-27 |
| S29 | https://arxiv.org/abs/2402.14866 | 논문 | 2026-11-27 |
| S30 | https://harshkamdar.com/lab/agentquant | 블로그 | 2026-11-27 |

## 대안 비교

| 대안 | 장점 | 단점 | 판정 |
|---|---|---|---|
| GGUF k-quant (Q4_K_M~Q6_K) | 대표 bpw 4.5–6.5625, Q4_K_M 실효 4.8944 bpw/4.58 GiB 로 Q8_0 대비 생성 1.41배, 71.93 t/s @128토큰(Llama-3.1-8B), llama.cpp: CUDA/HIP/Metal/Vulkan/SYCL + CPU 부분 오프로드 [S01, S02, S03, S27] | — | **최적** (7B Q4+64k BF16 KV=11.67 GiB, 14B Q4+64k FP8 KV=12.33 GiB) |
| GGUF i-quant (IQ4_XS~IQ1) | 대표 bpw 4.25–1.5, IQ4_XS 는 4.17 GiB 로 Q4_K_M 보다 작고 PPL 대등, 77.51 t/s @128토큰(IQ4_XS), llama.cpp 전용 [S01, S02, S05] | imatrix 사실상 필수, IQ1_M 은 top-1 76.34% 로 급락 | IQ4_XS 만 권장(4.17 GiB). IQ2 이하는 에이전트에 부적합 |
| AWQ | 대표 bpw 4 (group 128), 4비트에서 GPTQ 와 동등, 활성 통계만 사용해 과적합 위험 낮음, 4090 5,653.4 tok/s(+46.1% vs BF16), vLLM·Transformers·MLX-LM [S04, S05, S06] | AutoAWQ 아카이브(2025-05), 단일 사용자 llama.cpp 대비 이점 적음 | vLLM 서버면 우수 |
| GPTQ | 대표 bpw 4 (2·3·8 지원), 4비트에서 AWQ 와 사실상 동일 체크포인트, 4090 GPTQ-Marlin 5,025.8 tok/s(+29.9%), vLLM·SGLang·Transformers, ExLlamaV2 커널 [S04, S06, S08] | A100 에서는 BF16 미달, Marlin/Machete 커널이 있어야 실효 | 16GB 단일이면 열위 |
| EXL2 / EXL3 | 대표 bpw 2–8 임의(예: 3.7), 13B EXL2 4.25bp PPL 4.34897 ≈ Q4_K_M 4.33326, 56.90 t/s 로 llama.cpp 30.83 t/s 의 1.85배, NVIDIA CUDA 전용, dense 모델 전량 VRAM 상주, TabbyAPI [S03, S04, S05, S27] | 64k KV 예산이 없어져 16GB 에서 감점 | 속도 최상이나 16GB 에서 감점 |
| FP8 (W8A8) | 대표 bpw 8.0, 무보정 FP8 KV+attention 은 128k AUC 97~98% 회복, H100 16,452.5 tok/s(+26.7% vs BF16), vLLM·TRT-LLM [S06, S09, S27] | Hopper 이상 텐서코어 필요, 14B 는 13.039 GiB 로 사실상 불가 | 7B 6.519 GiB 로 KV 여유 7.48 GiB |
| BF16 (무양자화) | 대표 bpw 16.0, 기준선, 전 런타임, 3,869.3 tok/s(4090)·13,305.4 tok/s(H100) [S06, S27] | 7B 13.039 GiB → 64k KV 와 동시 불가, 14B·30B 불가 | 불가 |

선택 규칙: 단일 16GB·에이전트·64k 컨텍스트 → **GGUF Q4_K_M(또는 Q5_K_M) + FP8 KV**. 서버 다중 사용자·H100 → **FP8 또는 Int4+Machete**. 속도 절대 우선·짧은 컨텍스트 → **EXL3**. 품질 절대 우선·7B → **Q6_K + Q8 KV**(13.35 GiB, 여유 0.65 GiB).

## 반증

**반증 대상 주장**: "4비트 가중치 양자화는 거의 무손실이고, perplexity 로 그 손실을 판정할 수 있다."

**반증 근거 1 — 점수는 평평한데 프로세스가 손상된다.** τ²-bench 8개 셀·셀당 456 에피소드에서 16→4비트 최종 점수 변화는 다중비교 보정을 통과하지 못했고 7개 셀은 ±7.5pp 동등으로 판정됐다. 그런데 같은 실행에서 툴명 환각률이 19.5%→38.3%(+18.8pp), 실패 이벤트량이 649→1,646건(2.5배), 오류예산 소진 종료가 456건 중 5→46건(9배)으로 늘었다. 오류 예산을 K=2 로 조이면 점수 격차가 16.7pp 로 드러난다(S15). 즉 "무손실"은 벤치마크의 오류 허용폭이 만든 착시다.

**반증 근거 2 — 툴콜 트리거가 별도로 붕괴한다.** 순진한 4비트에서 툴콜 트리거 실패(자연어로 답하고 툴을 부르지 않음)가 72.8%까지 오르고 BF16 은 16.5%다. JSON 이 깨지는 파싱 실패와는 다른 채널이며, QAT 로 강화하면 7.8%까지 내려간다(S14). 이 손실은 perplexity 에 전혀 나타나지 않는다.

**반증 근거 3 — perplexity 는 방향까지 틀린다.** 4비트 3개 arm 이 전부 fp16 보다 툴 도메인 perplexity 가 낮게 나왔고, 캘리브레이션을 전혀 안 한 arm 이 PPL 이 가장 좋으면서 정답 일치도는 가장 나빴다(S30). 같은 이유로 KV 캐시 3비트도 WikiText-2 PPL 이 9.722 vs 9.7218 로 동일하게 나온다 — 캐시를 읽지 않는 prefill 경로로 측정했기 때문이다(S10).

**반증 근거 4 — 모델 계열에 따라 최약 포맷도 손실이 난다.** Llama-3.2-1B 는 가장 약한 Q8_0 에서도 스키마 유효율이 0.327→0.305 로 유의하게 떨어졌고(T1+T6), 병렬 호출 태스크에서는 Q4_K_M 이 0.572→0.338(−0.233)로 5배 더 떨어졌다(S16). "Q8 이면 안전" 도 모델별로 성립하지 않는다.

**반증 후 남는 것**: 4비트가 실패하는 방식은 새 실패를 만드는 것이 아니라 이미 있던 실패를 증폭하는 것이다(순위상관 ≥0.94, 신규 0.18%). 따라서 (a) 기준선 실패율이 낮은 모델은 4비트가 실제로 저렴하고(S16 의 Qwen3-1.7B), (b) 기준선 실패율이 높은 모델은 4비트에서 오류 예산이 고갈된다. 결정 항목 2·4 의 근거가 여기에 있다.

## 실측

내가 직접 계산한 값이다. 외부 인용이 아니므로 출처ID S27(계산 파일)을 달고, 입력값과 출력값을 숫자로 남긴다.

| 항목 | 입력값 | 출력값 | 조건 | 파일 |
|---|---|---|---|---|
| 7B Q4_K_M 가중치 | 7.0e9 params, 4.5 bpw | 3.938 GB / 3.667 GiB | 십진 GB 및 1024^3 GiB | calc/quant-bytes.md §2 |
| 14B Q4_K_M 가중치 | 14.0e9 params, 4.5 bpw | 7.875 GB / 7.334 GiB | 동일 | calc §2 |
| 30.5B-MoE Q4_K_M 가중치 | 30.5e9 params, 4.5 bpw | 17.156 GB / 15.978 GiB | 14 GiB 대비 −1.98 GiB | calc §2 |
| Llama-3.1-8B 64k KV | 32층·8 KV헤드·128 dim·2 B, 65,536 토큰 | 131,072 B/token → 8.00 GiB | BF16 | calc §3 |
| 같은 모델 FP8 KV | 동일, 1 B | 65,536 B/token → 4.00 GiB | FP8 | calc §3 |
| Qwen3-30B-A3B 64k KV | 48층·4 KV헤드·128 dim·2 B | 98,304 B/token → 6.00 GiB | BF16, 공개자료 96 KiB 와 일치(S26) | calc §3 |
| 7B Q8_0 + 64k BF16 KV | 7.4375 + 8.0 GiB | 15.4375 GiB, 잔여 −1.4375 GiB | 16GB 카드 가용 14 GiB | calc §4 |
| 7B Q4 + 64k FP8 KV | 3.667 + 4.0 GiB | 7.667 GiB, 잔여 +6.333 GiB | 동일 | calc §4 |
| 공개 GGUF 실효 bpw | 18,556,685,824 B, 30.5e9 params | 4.867 bpw (17.28 GiB) | Qwen3-30B-A3B Q4_K_M | calc §5 (파일크기 S25) |
| 공칭-실측 괴리 | 공칭 17.156 GB vs 실측 18.557 GB | +1.400 GB (+8.2%) | 동일 모델 | calc §5 |

실행 명령(전문은 calc §5): `python -c "... bpw=[('Q4_K_M',4.5),...]; models=[('7B',7.0),('14B',14.0),('30.5B-MoE',30.5)] ..."`. 출력 파일: `docs/research/16gb-agents/calc/quant-bytes.md`(136줄, §2 가중치 표·§3 KV 표·§4 잔여 VRAM 표·§5 명령과 출력).

**실측상 한계 2건을 명시한다.** ① 쓰기 범위가 `B04-quantization.md` 와 `calc/quant-bytes.md` 두 개로 한정되어 `measured/` 하위 폴더를 만들 수 없다. 명령과 출력은 calc 파일 안에 기록했고, 이것이 지정된 출력물이다. ② 이 환경에 GPU 가 없어 tok/s 를 직접 측정하지 못했다. 위 표의 계산값은 바이트 산술이고, 성능 수치는 전부 외부 실측 인용(S01, S06, S08)이다. 임시 스크립트 파일 작성 시도는 쓰기 범위 가드가 거부했고, 실제 파일은 생성되지 않았다.

## 미해결

**U1. 64k 단독 KV 양자화 품질 측정이 없다.** 이유: 확보한 자료는 30k 하드검색(S10, p≥0.13 로 유의하지 않음)과 128k/256k AUC(S09)만 제공한다. 차단요인: 64k 정확히 그 지점의 retrieval 실측을 보고한 1차 자료를 찾지 못했다. 해소방법: 64k 고정·50 trial 하드검색을 FP8/INT8/INT4 로 직접 실행하고 McNemar 로 BF16 과 짝비교한다(아래 V1).

**U2. 혼합 정밀도의 바이트 비용이 정량화되지 않았다.** 이유: down_proj 2~3개를 FP16 으로 남기는 것이 7B/14B 에서 몇 GiB 인지 계산하려면 층별 텐서 형상이 필요하다. 차단요인: 대상 모델의 정확한 hidden/intermediate 차원을 1차 자료로 확보하지 않았다(공개 모델카드 미인용). 해소방법: 모델 config 를 읽어 `2 × hidden × intermediate × (16−4.5)/8` 바이트로 계산해 calc 에 추가한다.

**U3. 16GB 카드에서의 실제 tok/s 와 VRAM 피크 측정이 없다.** 이유: 이 세션에 GPU 가 없다. 차단요인: 하드웨어 부재. 해소방법: RTX 4060 Ti 16GB / 4070 Ti SUPER 급에서 `llama-bench` 로 Q4_K_M·Q5_K_M·Q6_K × KV(BF16/FP8) 격자를 측정한다.

**U4. 30B-MoE 를 16GB 에 넣는 부분 오프로드 구성의 실효 속도가 미측정이다.** 이유: Q4_K_M 17.28 GiB(S25)를 14 GiB 에 넣으려면 3.28 GiB 이상을 CPU 로 보내야 하는데, MoE 는 토큰당 모든 전문가가 메모리에 상주해야 하므로 오프로드된 전문가를 호출하는 토큰에 지연이 몰린다. 차단요인: `-ngl` 부분 오프로드를 단계별로 측정한 자료를 확보하지 못했다. 해소방법: `-ngl` 을 단계적으로 낮춰 prefill/decode 를 분리 측정하고, 오프로드 비율 대비 토큰당 지연 증가를 기록한다.

## 다음 검증

| ID | 검증 내용 | 명령·방법 | 판정 기준 |
|---|---|---|---|
| V1 | 64k KV 포맷별 검색 정확도 | 64k 프롬프트에 64개 코드 삽입, 50 trial, KV `auto`/`fp8`/`int8_per_token_head`/`int4_per_token_head`, McNemar 짝비교 | INT8/FP8 이 BF16 과 p≥0.05, INT4 는 손실 trial 수 기록 |
| V2 | 툴콜 유효율 회귀 | BFCL v4 T1+T6 및 T2+T3 를 n=200·seed 3개·greedy 로, BF16 vs Q4_K_M vs Q5_K_M | SVR 하락이 95% CI 에서 0 을 넘지 않으면 통과 |
| V3 | 오류 예산 민감도 | 같은 τ²-bench 로그를 K=10/5/2 로 재채점 | K=2 에서 격차가 5pp 미만이면 4비트 채택 |
| V4 | 캘리브레이션 데이터 효과 | 동일 모델·동일 5.0 BPW 에서 일반텍스트 vs 툴콜 58% 혼합으로 각각 양자화, 툴명 정확도 비교 | +4.8pp(S14) 재현 여부, 재현 안 되면 일반텍스트 유지 |
| V5 | 재현성 | 동일 장치에서 `--seed` 고정 5회 반복, 가중치 해시·bpw·승격 레이어 수 기록 | 5회 해시가 동일하면 재현 가능, 아니면 반복 분산을 표준편차로 보고 |
| V6 | 커널 선택 | vLLM 에서 AWQ vs AWQ-Marlin vs GPTQ-Marlin, batch 1·32·128·256 에서 tok/s | batch 1 은 대역폭 우위, 128 이상은 Machete 계열이 FP16 대비 0.95배 이상인지 확인 |
| V7 | 잔여 VRAM 실측 | `nvidia-smi` 로 7B Q4/Q6 × KV(BF16/FP8) 64k 로드 후 피크 기록 | calc §4 예측(11.67 / 13.35 / 7.67 GiB)과 ±0.5 GiB 이내 일치 |

---

## CANON 대조 및 재검산 (2026-11-28)

대조 기준: `docs/CANON.md`(2026-11-28, 41행). 2026-11-27 선행 리서치이므로 본문 수치는 덮어쓰지 않고 차이만 병기한다.

| 지표 | 값·단위 [provenance] | 조건 | 출처 | CANON 대응 | 판정 |
|---|---|---|---|---|---|
| 7B Q8_0 + 64k BF16 KV 총량 | 15.4375 GiB, 잔여 −1.4375 [계산] | 16GB 가용 14 GiB | B04 실측 표 / calc §5 | calc §4 정합값 6.927+8.00 = 14.93 GiB, 잔여 −0.93 | 단위 혼용: 7.4375는 십진 GB, KV 8.00은 GiB. 판정 NO-FIT 동일. 본문 미수정, 두 값 병기 |
| fp8 KV 절감 | −50.0% (8.00→4.00 GiB) [계산] | Llama-3.1-8B 64k | calc §3 | CANON M-03 fp8 배수 2.00배(8.81→17.62 GiB) [계산] | 방향 일치, 대상·조건 다름 |
| Qwen3-30B-A3B Q4 파일 | 18,556,685,824 B = 17.28 GiB, 4.867 bpw [계산] | Q4_K_M 공개 파일 | S25 / calc §5 | CANON 미등재 | 재검산 일치 |
| Qwen3-14B KV | 163,840 B = 160 KiB/token [계산] | 2·40·8·128·2, fp16 | calc §3 | CANON M-05의 163,840은 토큰 수(5×32,768) | 동일 숫자·다른 단위 — 혼용 금지 |

## 정정 이력

| 날짜 | 이전값 → 새값 | 근거 |
|---|---|---|
| 2026-11-28 | (절 없음) → `## CANON 대조`·`## 정정 이력` 추가. 본문 수치 변경 0건 | w07 CANON 대조 지시 |
| 2026-11-28 | 7B Q8_0+64k BF16 KV: 15.4375 GiB → 정합 14.93 GiB 병기 | §5 스니펫이 GB(7.4375)를 GiB KV에 가산. §4(6.927+8.00)가 정합. 판정 동일 |