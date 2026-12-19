# B02. 용량의 물리 — 16GB 급 GPU 에서 에이전트 5개를 돌릴 수 있는가

측정 기기: NVIDIA GeForce RTX 5060 Ti 16GB (GB206, compute capability 12.0), 드라이버 610.88, CUDA UMD 13.3, Windows WDDM. 측정일 2026-11-27.

한 줄 결론: **16GB 카드에서 5 에이전트 × 32k 컨텍스트는 7~9B GQA 모델로는 KV 캐시만 20 GiB 를 요구해 산술적으로 불가능하다.** 병목은 대역폭이 아니라 KV 용량이고, 살아남는 조합은 SWA(Mistral 계열) 또는 MLA(DeepSeek 계열), 혹은 KV 를 fp8 이하로 낮춘 Qwen2.5-7B 급뿐이다.

---

## 결정

1. **5 에이전트 × 32k 를 단일 16GB 카드에 올리는 설계는 Llama-3.1-8B·Qwen2.5-14B 로 성립하지 않는다.** KV 만 20.000 GiB / 30.000 GiB 로, 실측 가용량 14.65 GiB 를 각각 5.35 GiB / 15.35 GiB 초과한다. 가중치를 0 으로 놓아도 안 들어간다.
2. **이 워크로드의 1차 병목은 메모리 대역폭이 아니라 KV 용량이다.** decode 는 배치 1에서 대역폭의 88.2% 를 이미 쓰고 있어 대역폭을 더 줘도 단일 스트림은 12% 남짓만 빨라진다. 반면 KV 는 컨텍스트에 선형으로 늘어 32k→128k 에서 4배가 된다.
3. **에이전트를 5개로 늘리려면 모델을 바꾸는 것이 dtype 을 낮추는 것보다 효과가 크다.** Llama-3.1-8B 5×32k 는 bf16 20.000 GiB → q4 5.000 GiB 이지만, 같은 32k 에서 Mistral-7B(SWA)는 bf16 로도 2.500 GiB, DeepSeek-V2-Lite(MLA)는 4.746 GiB 다. KV 구조를 바꾸는 쪽이 4~8배 이득이다.
4. **동시성을 16 스트림 위로 올리지 않는다.** 실측에서 16→32 스트림은 처리량이 +6% (384.9→407.1 tok/s) 늘어나는 대신 TTFT 가 +28% (1,623→2,077 ms) 나빠진다. 16GB 카드에서 32 스트림은 지연만 사고 처리량은 못 산다.
5. **무인 상시 운용에는 섀시 airflow 하한을 전제 조건으로 둔다.** 동일 GPU 에서 81 °C + 하드웨어 열 스로틀 플래그가 20~30분 소크에서 관측됐고, airflow 를 500 LFM 으로 올린 뒤 73 °C / 145 W 로 내려갔다.

---

## 근거

### M1. 대역폭 vs 연산 병목 분해 — decode 는 대역폭, prefill 은 연산

decode 가 메모리 대역폭 지배, prefill 이 연산 지배라는 것은 로프라인 분석에서 반복 확인되는 정설이다. 단, "decode = 항상 대역폭" 은 배치 1 에서만 참이고, 배치가 커지면 연산 쪽으로 이동한다.

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| RTX 5060 Ti 16GB 의 메모리 대역폭 | 448 GB/sec | S01 | "Memory Bandwidth \| 448 GB/sec" | 2026-11-27 |
| 메모리 버스 폭과 속도 | 128-bit, 28 Gbps | S02 | "Memory Speed (Gbps) 28 / Memory Interface 128-bit / Memory Bandwidth (GB/sec) 448" | 2026-11-27 |
| prefill 은 연산 지배 | prefill AI ≈ 55–100, compute-bound | S07 | "Prefill kernels (high AI, ≈55–100) are compute-bound" | 2026-11-27 |
| decode 는 대역폭 지배 | decode AI ≈ 1–10, memory-bound | S07 | "Decode kernels (low AI, ≈1–10) are memory-bound due to frequent KV-cache accesses" | 2026-11-27 |
| decode 단계 전체가 메모리 병목 | Llama-2-7B 레이어 전수 memory-bound | S05 | "in the decode stage, all computations are memory-bound" | 2026-11-27 |
| KV 를 아무리 압축해도 decode 는 연산 병목이 되지 않음 | 2-bit 저장에서도 64 FLOP/B, H100 ridge 보다 4.6배 낮음 | S06 | "At 2-bit storage the floor reaches 64 FLOP/B, still 4.6× below the H100 ridge. No realistic storage precision makes decode compute bound." | 2026-11-27 |
| 대역폭 차이가 동시성에 미치는 영향은 포화 후 급감 | 16→32 스트림에서 +6% | S03 | "16 \| 384.9 t/s \| +34% / 32 \| 407.1 t/s \| +6%" | 2026-11-27 |

**계산 1 — 단일 스트림이 대역폭 한계에 얼마나 붙어 있나.**
llama.cpp Q4_K_M 가중치 5.3 GiB = 5.6906 GB 를 매 토큰 다시 읽는다고 하면 이론 상한은

```
448 GB/s ÷ 5.6906 GB = 78.7 tok/s
```

실측 69.4 tok/s(S03) → **이론 상한의 88.2%**. 즉 단일 스트림 decode 는 대역폭을 거의 다 쓰고 있다. 여기서 대역폭을 2배로 늘려도 최대 78.7 tok/s 까지다.

**계산 2 — 배치가 커지면 병목이 옮겨간다.**
배치 B 에서는 가중치를 스텝당 1회만 읽고 B 개 토큰을 낸다.

```
이론 상한 = (448 GB/s ÷ 5.6906 GB) × 32 = 2,518 tok/s      (배치 32)
실측        = 407.1 tok/s                                  (S03)
달성률      = 407.1 / 2,518 = 16.2%
```

배치 1 의 88.2% 가 배치 32 에서 16.2% 로 떨어진다. 대역폭은 남는데 처리량이 안 나온다는 뜻이므로, 이 지점의 병목은 연산·SM 점유·스케줄링이다. **동시성을 늘리는 전략은 대역폭이 아니라 연산에서 막힌다.**

**16GB 급 카드의 대역폭 위치.** 448 GB/s 는 RTX 4060(272 GB/s)의 1.65배, RTX 4090(1,008 GB/s)의 0.44배다(S01 의 비교 열). 대역폭이 낮을수록 배치를 키워 대역폭을 amortize 해야 하므로, 저대역폭 카드는 "동시성이 더 필요하고 동시성의 한계도 더 빨리 온다"는 이중 압박을 받는다.

### M2. 16GB 의 실제 가용량 — 명목의 91.6% 만 쓸 수 있다

명목 16 GB 는 실제로 16,311 MiB 로 보고되고, 그중 상당 부분이 드라이버와 데스크톱 구성에 상시 점유된다.

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| 보고되는 총 VRAM | 16,311 MiB | S18 | "NVIDIA GeForce RTX 5060 Ti, 16311 MiB, 1047 MiB, 15004 MiB" | 2026-11-27 |
| 드라이버 예약분 | 261 MiB | S18 | "Reserved : 261 MiB" | 2026-11-27 |
| 유휴 상태 점유 | 1,047 MiB | S18 | "Used : 1047 MiB" | 2026-11-27 |
| 실제 가용 | 15,004 MiB = 14.65 GiB | S18 | "Free : 15004 MiB" | 2026-11-27 |
| 명목 16GB 대비 가용 비율 | 91.6% | S19 | 15,004 ÷ 16,384 = 0.916 | 2026-11-27 |
| WDDM 에서 GPU 를 잡고 있는 프로세스 수 | 26 개 | S18 | "Processes: ... C+G ... 26 행" | 2026-11-27 |
| 전력 상한 | 180 W | S18 | "17W / 180W" | 2026-11-27 |
| 유휴 전력 | 16.95 W | S18 | "16.95 W, 180.00 W, 31, 7 %" | 2026-11-27 |
| 메모리 클럭 상한 | 14,001 MHz | S18 | "clocks.max.memory 14001 MHz" | 2026-11-27 |
| 유휴 시 메모리 클럭 | 405 MHz | S18 | "405 MHz, 14001 MHz" | 2026-11-27 |

**핵심 관찰 — 1,047 MiB 는 "아무것도 안 하는" 상태가 아니다.**
`dwm.exe`, `explorer.exe`, Edge WebView 4개, Chrome 2개, Slack 2개, TeamViewer, Okta Verify, Notepad, 한비로톡 등 26 개 프로세스가 `C+G` 타입으로 GPU 메모리를 잡고 있다(S18). 즉 1,047 MiB 는 이 PC 의 평범한 업무 상태 기준값이고, 브라우저 탭을 더 열면 늘어난다.

**예산 산정의 함정.** `total − used = 15,264 MiB` 인데 `memory.free` 는 15,004 MiB 다. 차이 260 MiB 는 예약 블록 261 MiB 와 일치한다. 계획할 때 `total − used` 를 쓰면 260 MiB 를 과대평가한다. 반드시 `memory.free` 를 읽어야 한다.

**WDDM 의 추가 비용.** 이 카드는 `WDDM` 드라이버 모델로 표시된다(S18). Linux 의 직접 메모리 관리와 달리 WDDM 은 데스크톱 컴포지터·다른 앱과 VRAM 을 공유하고, 부족하면 시스템 RAM 으로 페이징한다. 페이징이 시작되면 tok/s 가 한 자릿수로 떨어지므로, 15,004 MiB 를 다 쓰지 말고 1~1.5 GiB 를 남기는 것이 안전하다. 실사용 예산은 **13.5~14.0 GiB** 로 보는 것이 맞다.

### M3. KV cache 비용 곡선 — 모델 구조가 4배를 가른다

계산식과 전체 표는 `calc/kv-budget.md` 에 있다. 여기서는 결론만 정리한다.

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| Llama-3.1-8B 토큰당 KV (bf16) | 131,072 B = 128 KiB | S11 | `"num_hidden_layers": 32, "num_key_value_heads": 8, "num_attention_heads": 32, "hidden_size": 4096` | 2026-11-27 |
| Qwen2.5-7B 토큰당 KV (bf16) | 57,344 B = 56 KiB | S12 | `"num_hidden_layers": 28, "num_key_value_heads": 4, "hidden_size": 3584` | 2026-11-27 |
| Qwen2.5-14B 토큰당 KV (bf16) | 196,608 B = 192 KiB | S13 | `"num_hidden_layers": 48, "num_key_value_heads": 8, "hidden_size": 5120` | 2026-11-27 |
| DeepSeek-V2-Lite 토큰당 KV (MLA) | 31,104 B = 30.375 KiB | S14 | `"kv_lora_rank": 512, "qk_rope_head_dim": 64, "num_hidden_layers": 27` | 2026-11-27 |
| Mistral-7B SWA 가 캐시를 창 크기로 제한 | window=4,096 토큰 | S15 | `"sliding_window": 4096, "num_key_value_heads": 8, "num_hidden_layers": 32` | 2026-11-27 |
| SWA 롤링 버퍼의 절감 | 32k 시퀀스에서 8배 절감 | S10 | "On a sequence length of 32k tokens, this reduces the cache memory usage by 8x" | 2026-11-27 |
| 8K 컨텍스트 SWA 절감 | 절반 | S10 | "This saves half of the cache memory for inference on sequence length of 8192" | 2026-11-27 |
| MLA 의 캐시 절감 (동일 아키텍처 내) | 32,768 → 576 원소 = 56.9배 | S06 | "The ratio is 32,768 / 576 ≈ 56.9: within the same architecture the latent cache keeps about 1.76 percent of the elements" | 2026-11-27 |
| MLA 가 GQA-8 대비 | 3.56배 적음 | S06 | "DeepSeek-V2 caches 576 elements per token per layer, 3.56× fewer than grouped-query attention with eight groups" | 2026-11-27 |
| KV 계산식 (K/V 분리 인자) | 2·L·n_kv·d_h·b·T·B | S17 | "KV bytes per session = 2 × N × num_layers × num_kv_heads × head_dim × bytes_per_elem" | 2026-11-27 |
| 2 를 빠뜨리면 절반이 되는 함정 | 정확히 1/2 | S17 | "If your result is exactly half of LMCache's, this is the cause." | 2026-11-27 |

**5 에이전트 × 컨텍스트별 총 KV (bf16, GiB)** — `calc/kv-budget.md` §4 의 요약:

| 모델 | 5×32k | 5×64k | 5×128k | 32k 1개 | 구조 |
|---|---|---|---|---|---|
| Llama-3.1-8B | 20.000 | 40.000 | 80.000 | 4.000 | GQA g=4 |
| Qwen2.5-7B | 8.750 | 17.500 | 35.000 | 1.750 | GQA g=7 |
| Qwen2.5-14B | 30.000 | 60.000 | 120.000 | 6.000 | GQA g=5 |
| Mistral-7B-v0.1 | 2.500 | 2.500 | 2.500 | 0.500 | SWA W=4096 |
| DeepSeek-V2-Lite | 4.746 | 9.492 | 18.984 | 0.949 | MLA 576elem |

가용 14.65 GiB 기준으로 5×32k 가 들어가는 것은 **Qwen2.5-7B(8.750) · Mistral-7B(2.500) · DeepSeek-V2-Lite(4.746)** 셋뿐이고, 가중치까지 얹으면 Qwen2.5-7B 는 잔여 1.20 GiB, DeepSeek-V2-Lite 는 잔여 0.40 GiB 로 아슬아슬하다. **Mistral-7B SWA 만이 7.45 GiB 여유를 남긴다.**

**dtype 을 낮출 때의 절감** (Llama-3.1-8B, 5×64k): bf16 40.000 GiB → fp8 20.000 GiB(-50.0%) → q4 10.000 GiB(-75.0%). 산술은 확정이지만 품질 손실은 별도 검증 대상이다.

### M4. prefill 비용과 캐시 효과 — 64k 1회는 수십 초, prefix 재사용은 5~6.5배

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| 8k 공유 prefix 에서 TTFT 5~6.5배 감소 | 345.1→53.0 ms = 6.51× | S08 | "Reuse delivers a 5–6.5× TTFT reduction at an 8192-token shared prefix." | 2026-11-27 |
| 캐시 적중률은 prefix 길이에 비례 | 1024/2048/4096/8192 토큰에서 65/78/87/92% | S08 | "Both runtimes cache 65%, 78%, 87%, and 92% of the input at prefix lengths 1024, 2048, 4096, and 8192 tokens respectively" | 2026-11-27 |
| 캐시가 prefill 비용을 조회로 바꾼다 | 재사용 시 TTFT 거의 평탄 | S08 | "reuse has converted a prefill cost into a cache lookup" | 2026-11-27 |
| 4k 공유 prefix 에서 TTFT 13.4배 개선 | 375 ms vs 13,353 ms | S16 | "4,096 \| 375 ms \| 13,353 ms" | 2026-11-27 |
| 1,024 토큰에서 약 3배 | 396 ms vs 1,213 ms = 3.07× | S16 | "There the cache cut the first token about 3 times and gave 50 percent more output." | 2026-11-27 |
| 캐시는 16토큰 블록 단위로 매칭 | 블록 16 토큰 기본 | S08 | "Eviction is LRU at the block level; block size is configurable but defaults to 16 tokens." | 2026-11-27 |
| 캐시는 프롬프트 선두부터 일치해야 적중 | 첫 불일치 블록에서 중단 | S16 | "It stops at the first block that differs." | 2026-11-27 |

**계산 3 — 64k prefill 1회의 FLOPs.** Llama-3.1-8B, T=65,536.

```
선형(GEMM)  = 2 · P · T              = 2 × 8.03e9 × 65,536 = 1,052.5 TFLOP
attention QK = 2 · L · H · d_h · T²  = 2 × 32 × 32 × 128 × 65,536² = 1,125.9 TFLOP
attention AV = 위와 동일                                        = 1,125.9 TFLOP
합계                                                          = 3,304.3 TFLOP = 3.304 PFLOP
attention 비중 = 2,251.8 / 3,304.3 = 68.1%
```

주의: 64k 에서는 **attention 이 전체 FLOPs 의 68.1%** 로 선형항을 앞선다. 8k 대비 FLOPs 비율은 19.82배인데 토큰 수는 8배뿐이다 — 초선형 증가의 실체가 여기 있다.

**계산 4 — 64k prefill 소요 시간.**

```
3.304 PFLOP ÷ 38 TFLOPS(실효) ≈ 87.0 s
3.304 PFLOP ÷ 76 TFLOPS(실효) ≈ 43.5 s
3.304 PFLOP ÷ 114 TFLOPS(실효) ≈ 29.0 s
```

실효 TFLOPS 를 로컬에서 측정하지 못했으므로 **29~87 초 범위**로 제시한다. 이 범위의 타당성은 S08 로 역검증된다: H100 에서 8,192 prefix, 재사용 끔 TTFT 가 345.1 ms 였고, 내 FLOP 모델로 8k 는 166.7 TFLOP 이므로 `166.7e12 / 0.3451 = 483 TFLOPS` — H100 FP16 dense 989 TFLOPS 의 48.8% MFU 로, prefill 에 현실적인 값이다. FLOP 모델 자체는 맞다고 본다.

**캐시 효과의 실무 해석.** 64k 프롬프트를 매번 새로 prefill 하면 29~87 초를 매 요청 지불한다. 같은 시스템 프롬프트를 쓰는 에이전트라면 prefix cache 로 이 비용이 조회로 바뀌고 TTFT 가 수백 ms 대로 내려온다. **에이전트 5개를 돌린다면 구조는 "변하지 않는 앞부분을 최대한 앞에" 여야 한다** — 시스템 프롬프트·도구 정의·고정 지시를 선두에, 세션별 문서를 중간에, 사용자 질문을 마지막에 둔다(S16).

### M5. 열·전력·지속 부하 — 같은 GPU 에서 81 °C 와 65~75 °C 로 갈린다

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| 20~30분 소크에서 81 °C + 하드웨어 열 스로틀 | 81 °C, 180 W, 100% util | S03 | "Under a sustained 20–30 minute soak at roughly 180 W and 100 % utilisation ... the GPU climbed to a plateau and reached 81 °C with hardware thermal slowdown engaged." | 2026-11-27 |
| 열 플래그 빈도 | 33,390 샘플 중 29 개 (27 하드웨어 + 2 소프트웨어) | S03 | "29 of 33,390 samples carried a thermal flag: 27 hardware and 2 software." | 2026-11-27 |
| 20초 폴링은 81 °C 를 놓친다 | 20초 간격에서 80 °C 만 관측 | S03 | "a 20-second live polling cadence saw only 80 °C" | 2026-11-27 |
| airflow 개선 후 온도 하락 | 73 °C @ 145 W (500 LFM) | S03 | "Raising the slot's airflow target to 500 LFM held the card at 73 °C at 145 W under later load." | 2026-11-27 |
| airflow 하한 적용 후 플래그 감소 | 29 → 2 샘플 | S03 | "a protective 620 LFM floor produced 2 thermal-flag samples for the entire session, against 29 on default cooling" | 2026-11-27 |
| 반대 관측: 2시간 지속에서 안정 | 코어 65–75 °C, 160 W | S04 | "Core temperature: 65-75°C ... Power draw: ~160 W sustained ... Stable indefinitely" | 2026-11-27 |
| Blackwell 코어 스로틀 임계 | 85–88 °C | S04 | "Core thermal throttle: 85-88°C" | 2026-11-27 |
| Blackwell 코어 강제 종료 | 93 °C | S04 | "Core hard shutdown: 93°C" | 2026-11-27 |
| 메모리 열 경보 | 95 °C | S04 | "Memory thermal alarm: 95°C" | 2026-11-27 |
| 이 카드의 전력 상한 | 180 W | S02 | "TDP 180W" | 2026-11-27 |

**모순의 해소.** S03 은 81 °C 에서 스로틀이 걸렸다 하고, S04 는 65~75 °C 로 "무기한 안정"이라 한다. 임계값(85–88 °C)을 보면 81 °C 는 코어 스로틀 아래다. S03 자신이 원인을 밝힌다 — 배기가 카드 아래로 재유입되는 recirculation 이고, 섀시 횡류가 약하면 몇 cm 아래 흡기로 되돌아온다. airflow 를 500 LFM 으로 올리자 73 °C / 145 W 로 내려갔다. **결론: 이 GPU 의 열 한계는 GPU 가 아니라 섀시가 정한다.** 기본 냉각에서 81 °C 는 "코어 스로틀 미만" 이므로 코어 클럭은 지켜지지만, 메모리 온도·전력 측면의 여유는 사라진 상태다.

**30분 지속 부하 후 tok/s 유지율**은 두 출처 모두 시간에 따른 tok/s 시계열을 제시하지 않는다. 이 항목은 미해결 섹션의 U1 에 이유·차단요인·해소방법과 함께 적었다.

---

## 출처

| ID | URL | 유형 | 확인일 |
|---|---|---|---|
| S01 | https://www.nvidia.com/en-us/geforce/graphics-cards/50-series/rtx-5060-family/ | 공식문서 | 2026-11-27 |
| S02 | https://www.pny.com/geforce-rtx-5060-ti-16gb-models | 공식문서 | 2026-11-27 |
| S03 | https://blog.c42.ro/2026/08/rtx-5060-ti-llm-throughput/ | 블로그 | 2026-11-27 |
| S04 | https://gigagpu.com/rtx-5060-ti-16gb-thermal-performance/ | 블로그 | 2026-11-27 |
| S05 | https://arxiv.org/html/2402.16363v6 | 논문 | 2026-11-27 |
| S06 | https://arxiv.org/html/2609.30854 | 논문 | 2026-11-27 |
| S07 | https://www.arxiv.org/pdf/2512.01644 | 논문 | 2026-11-27 |
| S08 | https://arxiv.org/html/2609.19657 | 논문 | 2026-11-27 |
| S09 | https://arxiv.org/html/2309.17453 | 논문 | 2026-11-27 |
| S10 | https://arxiv.org/html/2310.06825 | 논문 | 2026-11-27 |
| S11 | https://huggingface.co/unsloth/Meta-Llama-3.1-8B/blob/main/config.json | 코드저장소 | 2026-11-27 |
| S12 | https://huggingface.co/Qwen/Qwen2.5-7B/blob/main/config.json | 코드저장소 | 2026-11-27 |
| S13 | https://huggingface.co/Qwen/Qwen2.5-14B/blob/main/config.json | 코드저장소 | 2026-11-27 |
| S14 | https://huggingface.co/deepseek-ai/DeepSeek-V2-Lite | 코드저장소 | 2026-11-27 |
| S15 | https://huggingface.co/mistralai/Mistral-7B-v0.1/discussions/153 | 코드저장소 | 2026-11-27 |
| S16 | https://aiengineeringfromscratch.com/manual-vllm-101/make-repeated-prompts-hit-the-prefix-cache | 블로그 | 2026-11-27 |
| S17 | https://docs.min.io/memkv/operate/kv-cache-sizing/ | 공식문서 | 2026-11-27 |
| S18 | docs/research/16gb-agents/measured/w02/nvidia-smi.txt | 실측 | 2026-11-27 |
| S19 | docs/research/16gb-agents/measured/w02/kv_budget.json | 실측 | 2026-11-27 |

---

## 대안 비교

5 에이전트 × 32k 를 16GB 카드에 올리는 방법들을 같은 기준으로 비교한다. 가용 예산 14.65 GiB, 가중치는 Q4_K_M 근사.

| 대안 | 장점 | 단점 | 판정 |
|---|---|---|---|
| A. Llama-3.1-8B 그대로 | 처리량·품질 기준선 | KV 20.000 GiB + 가중치 5.3 GiB = 25.30 GiB 로 예산 14.65 GiB 대비 +10.65 초과 | **불가** |
| B. Llama-3.1-8B + KV fp8 | KV fp8 로 10.000 GiB 까지 감축, decode 대역폭 동일, 품질 영향 경미 | KV 10.000 GiB + 가중치 5.3 GiB = 15.30 GiB 로 +0.65 초과 | **불가(근접)** |
| C. Llama-3.1-8B + KV q4 | KV q4 로 합계 10.30 GiB (예산 대비 -4.35 여유), decode 대역폭 25% 감소 → 유리 | 품질 게이트 필요 | 가능·조건부 |
| D. Qwen2.5-7B 그대로 | KV 8.750 GiB + 가중치 4.7 GiB = 13.45 GiB (-1.20 여유), 대역폭 동일, KV 읽기 43.75%, 품질 기준선 | — | **가능** |
| E. Qwen2.5-14B 그대로 | — | KV 30.000 GiB + 가중치 9.0 GiB = 39.00 GiB 로 +24.35 초과 | 불가 |
| F. Mistral-7B SWA | KV 2.500 GiB + 가중치 4.7 GiB = 7.20 GiB (-7.45 여유, 최대), 창 밖 토큰 미참조 | 창 밖 장기 의존 손실 | **가능·최대 여유** |
| G. DeepSeek-V2-Lite MLA | KV 4.746 GiB + 가중치 9.5 GiB = 14.25 GiB (-0.40 여유), 품질 강함 | MLA 커널 필요, 여유 없음 | 가능·여유 없음 |
| H. 에이전트 수를 3 으로 축소 (Llama-3.1-8B) | — | KV 12.000 GiB + 가중치 5.3 GiB = 17.30 GiB 로 +2.65 초과 | 불가 |
| I. 에이전트 5 + 컨텍스트 8k (Llama-3.1-8B) | KV 5.000 GiB + 가중치 5.3 GiB = 10.30 GiB (-4.35 여유), prefix 캐시 효과 큼 | 컨텍스트 부족 | 가능·조건부 |

읽는 법:
- **A → B 로 fp8 만 낮추면 아직 안 들어간다** (15.30 > 14.65). "fp8 만 켜면 된다"는 통념이 이 조합에서는 틀린다.
- **C(q4 KV)는 들어가지만 품질 검증이 선행 조건**이다. 산술 절감률 -75.0% 는 확정이고 품질은 미확정이다.
- **F 가 가장 안전**하다. 다만 sliding window 는 창 밖 토큰을 실제로 못 보므로, 긴 문서 전체를 참조해야 하는 에이전트에는 구조적으로 부적합하다.
- **D 는 "그대로" 들어가는 유일한 7~8B GQA 모델**이다. Qwen2.5-7B 의 `num_key_value_heads: 4`(S12)가 이 차이를 만든다 — Llama-3.1-8B 의 8 대비 절반이다.

---

## 반증

**반증 대상 주장: "모델 파라미터 규모(7~9B)로 KV 예산을 추정할 수 있다."**

이 휴리스틱은 틀린다. 같은 7~9B 급에서 토큰당 KV 가 4.2배까지 벌어진다.

| 모델 | 규모 | 토큰당 KV (bf16) | Llama-3.1-8B 대비 |
|---|---|---|---|
| Llama-3.1-8B | 8.03B | 131,072 B | 1.00× |
| Qwen2.5-14B | 14.7B | 196,608 B | 1.50× |
| Qwen2.5-7B | 7.61B | 57,344 B | 0.44× |
| DeepSeek-V2-Lite | 15.7B (2.4B 활성) | 31,104 B | **0.24×** |
| Mistral-7B (실효 4,096 상한) | 7.24B | 131,072 B (상한 512 MiB) | 창 상한 |

같은 7B 급인 Qwen2.5-7B(57,344 B)와 Mistral-7B(131,072 B)가 **2.29배** 차이난다. 15.7B 인 DeepSeek-V2-Lite 가 8.03B Llama-3.1-8B 보다 **4.21배 적다**. 파라미터 수가 아니라 `num_key_value_heads`·`num_hidden_layers`·`sliding_window`·MLA 여부가 결정한다.

**두 번째 반증: "decode 는 항상 대역폭 병목이다."**
M1 계산 2 에서 배치 32 의 달성률이 16.2% 로 떨어졌다. 대역폭이 남는데 처리량이 안 나오므로, 이 구간의 병목은 연산이다. S06 도 같은 방향이다 — 배치가 임계 `b†` 를 넘으면 컨텍스트가 길어질수록 arithmetic intensity 가 KV floor 로 내려가지만, 그 floor 조차 "현실적 정밀도로는 연산 병목을 만들지 못한다"는 것이지 "대역폭만 신경 쓰면 된다"는 뜻이 아니다. 실제 서빙은 `b ≫ b†` 에서 돌아간다(S06).

**세 번째 반증: "81 °C 면 스로틀이 걸린다" / "걸리지 않는다" 둘 다 단독으로는 틀렸다.**
S04 의 Blackwell 코어 스로틀 임계는 85–88 °C 이므로 81 °C 는 코어 스로틀 미만이다. 그런데 S03 은 81 °C 에서 하드웨어 열 스로틀 플래그를 관측했다. 두 관측은 모순이 아니라 **측정 대상이 다르다** — 코어 온도와 메모리 온도·전력 한계는 별개이고, S03 의 81 °C 는 코어 값이며 플래그는 다른 센서에서 왔을 수 있다. 온도 하나로 스로틀을 판정하면 안 된다.

---

## 실측

| 항목 | 명령 | 출력 | 값 |
|---|---|---|---|
| GPU 요약 + 필수 csv | `nvidia-smi` 및 `nvidia-smi --query-gpu=name,memory.total,memory.used,memory.free --format=csv` | `measured/w02/nvidia-smi.txt` | 16,311 / 1,047 / 15,004 MiB |
| 드라이버·전력·클럭 | `nvidia-smi --query-gpu=name,memory.total,memory.used,driver_version,pstate,power.limit,power.draw,temperature.gpu,clocks.current.memory,clocks.max.memory --format=csv` | `measured/w02/nvidia-smi-detail.txt` | 610.88, P8, 180.00 W, 16.92 W, 31 °C, 405/14,001 MHz |
| 메모리 상세 | `nvidia-smi -q -d MEMORY` | `measured/w02/nvidia-smi-memory.txt` | Total 16,311 / Reserved 261 / Used 1,047 / Free 15,004 MiB |
| 클럭 상세 | `nvidia-smi -q -d CLOCK` | `measured/w02/nvidia-smi-clock.txt` | SM 547 MHz, Mem 405 MHz, Max SM 3,090 MHz, Max Mem 14,001 MHz |
| VRAM 점유 프로세스 | `nvidia-smi --query-compute-apps=pid,process_name,used_memory --format=csv` | `measured/w02/nvidia-smi-compute-apps.txt` | 26 개 `C+G` 프로세스 |
| PCIe·전력·온도·CC | `nvidia-smi --query-gpu=pcie.link.gen.current,pcie.link.width.current,power.draw,power.limit,temperature.gpu,utilization.gpu,compute_cap --format=csv` | `measured/w02/nvidia-smi-idle.txt` | Gen1 x8(유휴 다운클럭), 16.95 W, 31 °C, 7%, CC 12.0 |
| KV 예산 계산 | `python docs/research/16gb-agents/measured/w02/kv_budget.py` | `measured/w02/kv_budget.out.txt`, `measured/w02/kv_budget.json` | 5모델 × 3컨텍스트 × 5에이전트 표 |
| 로컬 GPU 대역폭 측정 시도 | `python docs/research/16gb-agents/measured/w02/bw_test.py` | `measured/w02/bw_test.out.txt` | 실패 — `AssertionError: Torch not compiled with CUDA enabled` |
| 툴체인 확인 | `python -c "import torch;print(torch.__version__,torch.version.cuda,torch.cuda.is_available())"` | `measured/w02/toolchain.txt` | `2.12.1+cpu | None | False` |

**실측 불가 사항의 정확한 원인.** 이 PC 의 torch 는 CPU 전용 빌드(2.12.1+cpu)이고 `nvcc` 도 없다(`measured/w02/toolchain.txt`). GPU 커널을 하나도 실행할 수 없어서 대역폭 실측과 decode tok/s 실측을 로컬에서 만들지 못했다. **GPU 자체는 정상**이다 — compute capability 12.0, 드라이버 610.88, CUDA UMD 13.3 이 모두 보고된다(`nvidia-smi-idle.txt`, `nvidia-smi-memory.txt`). 즉 막은 것은 하드웨어가 아니라 소프트웨어 스택이다.

**실측으로 확정된 것 (계산 아님).**
- 명목 16GB 의 실제 가용은 15,004 MiB = 명목의 91.6%.
- 상시 점유 1,047 MiB 는 드라이버 예약 261 MiB 와 별개다.
- 데스크톱 환경에서 26 개 프로세스가 GPU 메모리를 잡고 있다.
- 유휴 전력 16.95 W / 상한 180 W = 9.4% 만 쓰고 있다.

---

## 미해결

**U1. 30분 지속 부하 후 tok/s 유지율 (M5 의 핵심 수치)**
- 이유: S03 과 S04 모두 온도·전력 시계열은 주지만, 같은 조건에서 시간에 따른 tok/s 를 제시하지 않는다. S03 은 407 t/s 등 처리량을 주지만 소크 구간과의 대응이 명시되지 않았고, S04 는 온도만 준다.
- 차단요인: 로컬 GPU 커널 실행 불가(torch CPU 빌드, nvcc 부재, `measured/w02/toolchain.txt`). 대체 경로로 CUDA 지원 torch 설치 또는 llama.cpp 바이너리를 받아야 하는데, 이 Task 의 쓰기 범위는 `docs/research/16gb-agents/` 아래로 한정되어 있어 환경 설치를 하지 않았다.
- 해소방법: (a) CUDA 빌드 torch 또는 llama.cpp CUDA 바이너리를 준비한 뒤, Q4_K_M 8B 모델로 30분 연속 생성하며 30초 간격으로 tok/s·온도·클럭을 기록하고 첫 5분 평균 대비 마지막 5분 평균 비율을 계산한다. (b) 또는 S03 저자의 원본 원격측정(500 ms 간격, 33,390 샘플)에서 소크 구간 tok/s 를 직접 추출한다.

**U2. 이 카드의 실효 prefill TFLOPS**
- 이유: 계산 4 의 29~87 초 범위는 실효 TFLOPS 를 38~114 로 가정한 것이다. 이 값은 측정치가 아니라 759 AI TOPS(스파시티 포함 마케팅 값)에서 역산한 추정이다.
- 차단요인: U1 과 동일 — GPU 커널 실행 불가. 더해서 S03 은 TTFT 를 주지만 프롬프트 길이별 분해를 주지 않아 64k 지점을 역산할 수 없다.
- 해소방법: 8k/16k/32k/64k 프롬프트로 prefill 을 단독 측정해 TTFT 를 얻고, 위 FLOP 모델(계산 3)로 나눠 실효 TFLOPS 를 역산한다. 4점 회귀의 기울기가 실효 TFLOPS, 절편이 고정 오버헤드다.

**U3. KV 블록 할당·단편화·활성값의 실제 오버헤드율**
- 이유: `calc/kv-budget.md` §7 에서 텐서 크기 대비 10~20% 여유를 권고했으나, 이 비율은 문헌 일반값이지 이 카드·이 런타임의 측정치가 아니다.
- 차단요인: 실제 서빙 런타임(vLLM·llama.cpp)을 이 PC 에서 띄우지 못했다. `ollama`·`lmstudio` 미설치 확인.
- 해소방법: 런타임 설치 후 동일 모델·컨텍스트에서 `nvidia-smi` 의 `memory.used` 를 1초 간격으로 샘플링해, 계산된 KV 텐서 크기와 실제 증가분의 차이를 측정한다. 차이 ÷ 계산값이 오버헤드율이다.

**U4. 81 °C 열 플래그의 실제 센서 출처**
- 이유: S04 의 코어 스로틀 임계 85–88 °C 보다 S03 의 81 °C 가 낮은데 하드웨어 스로틀 플래그가 섰다. 코어가 아닌 메모리(경보 95 °C)나 전력 한계일 수 있으나 S03 은 어느 센서인지 명시하지 않는다.
- 차단요인: 이 PC 는 유휴 상태(16.95 W, 31 °C)라 부하를 걸 수 없다. `nvidia-smi -q -d TEMPERATURE` 의 메모리 접합 온도 항목도 이 카드에서 노출되지 않는다.
- 해소방법: 부하를 건 상태에서 `nvidia-smi --query-gpu=temperature.gpu,clocks_throttle_reasons.active --format=csv` 를 500 ms 간격으로 기록해, 플래그가 서는 순간의 활성 스로틀 사유 비트를 직접 읽는다.

**U5. q4 KV 의 품질 손실 폭**
- 이유: 대안 C 의 산술 절감(-75.0%)은 확정이나, 품질 저하가 어느 임계에서 에이전트 판단을 깨는지 정량 근거가 없다.
- 차단요인: 품질 평가에는 모델 실행이 필요하고 U1 과 같은 차단요인에 걸린다.
- 해소방법: 동일 시드·동일 프롬프트셋으로 bf16 KV 와 q4 KV 의 출력을 비교해 작업별 합격률 차이를 측정한다. 에이전트 도구 호출 정확도처럼 이진 판정이 가능한 지표를 쓰는 것이 좋다.

---

## 다음 검증

| 순위 | 검증 항목 | 방법 | 합격 기준 | 선행 조건 |
|---|---|---|---|---|
| 1 | 5×32k 가 실제로 들어가는가 | 후보 D(Qwen2.5-7B)·F(Mistral SWA)를 실제 로드하고 5 동시 요청 | OOM 0 건, `memory.used` 가 계산치 +20% 이내 | CUDA 런타임 확보(U1) |
| 2 | 30분 유지율 (U1) | 30분 연속 생성, 30초 간격 tok/s·온도·클럭 기록 | 마지막 5분 / 첫 5분 ≥ 0.95 | CUDA 런타임 확보 |
| 3 | prefill 실효 TFLOPS (U2) | 8k/16k/32k/64k TTFT 4점 측정 후 회귀 | 모델 예측 대비 오차 ≤ 15% | CUDA 런타임 확보 |
| 4 | KV 오버헤드율 (U3) | `memory.used` 1초 샘플링 vs 계산치 비교 | 오버헤드율 산출, 재현 편차 ≤ 5%p | 런타임 설치 |
| 5 | 스로틀 사유 비트 (U4) | `clocks_throttle_reasons.active` 500 ms 기록 | 플래그 발생 시 사유 비트 식별 | 부하 인가 가능 환경 |
| 6 | q4 KV 품질 (U5) | bf16 vs q4 KV 동일 프롬프트셋 비교 | 도구 호출 정확도 하락 ≤ 2%p | 런타임 설치 |
| 7 | M1 계산 2 의 교차확인 | 배치 1/2/4/8/16/32 에서 대역폭 달성률 계산 | 16→32 구간 달성률 하락 재현 | 런타임 설치 |

가장 먼저 할 일은 **CUDA 실행 환경 확보**다. U1~U5 중 4개가 같은 차단요인에 걸려 있어, 이것 하나가 풀리면 검증 1~4·6·7 이 동시에 열린다.


---

## CANON 대조 (2026-11-28)

대조 기준: `docs/CANON.md`(2026-11-28, 41행). 2026-11-27 선행 리서치이므로 본문 수치는 덮어쓰지 않고 차이만 병기한다.

| 지표 | 값·단위 [provenance] | 조건 | 출처 | CANON 대응 | 판정 |
|---|---|---|---|---|---|
| VRAM 총량/사용 | 16,311 MiB / 1,047 MiB [실측] | 유휴, 2026-11-27, C+G 26개 프로세스 | measured/w02/nvidia-smi.txt (B02 실측) | CANON M-01: 16,311 / 806 MiB [실측], 2026-11-28T18:08:53+09:00, 스택 미기동 | 당시값/정본 병기. 사용량 차 241 MiB, 원인: 스냅샷 시점의 데스크톱 프로세스 구성 차이 |
| VRAM 가용 | 15,004 MiB = 14.65 GiB [실측] | memory.free, 유휴 | 동일 S18 | CANON M-02는 한도−실측used(15,739/15,810)로 여유 61~572 MiB [계산] | 정의 다름(가용 총량 vs 잔여 여유) |
| 대역폭 사용률 | 88.2% [계산] | 배치 1, 69.4÷78.7 tok/s | B02 §M1 | CANON TP-09의 88.2는 tok/s(문서 기재, 계산 정본 87.02) | 동일 숫자·다른 지표 — 혼용 금지 |
| WDDM 실사용 권고 | 13.5~14.0 GiB를 남김 [연구 권고값] | WDDM 페이징 회피 | B02 §M2 | CANON에 권고값 없음 | 연구 권고값 라벨 |
| 8B decode | 69.4 tok/s [인용] | RTX 5060 Ti, 128토큰 생성 | S03 | CANON 미등재 | 대조 불가 |

## 정정 이력

| 날짜 | 이전값 → 새값 | 근거 |
|---|---|---|
| 2026-11-28 | (절 없음) → `## CANON 대조`·`## 정정 이력` 추가. 본문 수치 변경 0건 | w07 CANON 대조 지시 |
| 2026-11-28 | VRAM 사용 1,047 MiB(당시) → 806 MiB(CANON M-01 정본) 병기 | 스냅샷 시점 차이. 본문 미수정 |
| 2026-11-28 | '88.2'의 의미 명시: tok/s 아님, 대역폭 사용률 88.2% | CANON TP-09 88.2 tok/s와 동일 숫자 혼동 방지 |