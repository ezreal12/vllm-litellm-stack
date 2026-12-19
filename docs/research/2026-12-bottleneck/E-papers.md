# E-papers — 논문 16편: 핵심 결과·한계·우리 환경 적용

- 작성: 2026-12-02 (task w5, wave 1)
- 기준: vLLM **v0.11.0** 태그(`b8b302c`, 2025-10-10), RTX 5060 Ti 16GB(sm_120), 5동시·32k.
- 실행 금지: 벤치마크·프로파일링·양자화·학습·증류 실행 **0건**. 논문 초록/venue/DOI만 1차 출처에서 읽었다.
- 출처 표기: `[S-P#]`=논문 스냅샷(`sources/external/papers/`), `[파일:줄]`=기존 리서치. 새 수치는 만들지 않았다.
- 인용은 25단어 이내다.

## 1. 질문

우리 병목(5×32k KV 8.81 GiB [JOURNAL:153], 16GB VRAM, vLLM 0.11.0)을 다루는 데 **논문 16편이 실제로 어떤 결정을 바꾸는가?** 단순히 "논문이 좋다"가 아니라 (a) 우리 GPU/엔진에서 경로가 있는지, (b) 수치가 우리 환경에 전이되는지, (c) 지금 결정을 바꾸는지를 구분한다.

## 2. 방법

1. arXiv abs 페이지를 직접 fetch 해 title/저자/제출·개정일/Comments/DOI/Abstract 를 저장했다 [S-P01~S-P15]. Orca 는 arXiv 에 없어 USENIX OSDI'22 페이지를 썼다 [S-P16].
2. 각 논문의 **초록에 적힌 수치만** 표에 옮겼다. 본문 실험 표나 figure 수치는 읽지 않았다.
3. "적용" 열은 vLLM 0.11.0 문서 확인 결과(`D-quant.md`, `D-kv-compression.md`)와 `JOURNAL.md` 실증 기록으로 판정했다.
4. 실행·재현은 하지 않았다. 따라서 모든 수치는 **논문 보고값**이지 우리 측정값이 아니다.
5. 인용은 25단어 이내로 줄였고, 원문 초록은 `sources/external/papers/arxiv_abstracts.md` 에 그대로 남겼다.

## 3. 근거

### 3-1. 요약표 (16편)

| # | 논문 | arXiv / DOI | venue / 날짜 | 핵심 결과 (논문 보고) | 한계 | 적용 |
|---|---|---|---|---|---|---|
| 1 | **PagedAttention** (vLLM) [S-P01] | 2309.06180 / 10.48550/arXiv.2309.06180 | SOSP 2023 (v1 2023-09-12) | KV를 page 단위로 관리해 "2-4x" 처리량, 같은 지연 | block 관리 오버헤드, 워크로드 의존 | vLLM의 기반. 이미 사용 중 |
| 2 | **Orca** [S-P16] | 없음 / USENIX OSDI'22 pp.521-538 | OSDI 2022 | iteration-level scheduling + selective batching, "36:9×" (페이지 표기 그대로, 36.9×로 읽음) | PagedAttention 이전, prefill/decode colocated | continuous batching 개념 |
| 3 | **Sarathi-Serve** [S-P02] | 2403.02310 / 10.48550/arXiv.2403.02310 | arXiv 2024-03-04 / v3 2024-06-17 | chunked-prefills 로 Mistral-7B 1×A100 "2.6x", Yi-34B 2×A100 "3.7x" (vs vLLM) | chunk 크기·tail latency 튜닝 필요 | chunked prefill 개념 |
| 4 | **DistServe** [S-P03] | 2401.09670 / 10.48550/arXiv.2401.09670 | OSDI 2024 (v1 2024-01-18) | prefill/decode를 다른 GPU로 분리, "7.4x more requests or 12.6x tighter SLO" | GPU 2장 이상 + KV 전송 필요 | 단일 GPU 직접 적용 불가 |
| 5 | **Mooncake** [S-P04] | 2407.00079 / 10.48550/arXiv.2407.00079 | arXiv 2024-06-24 / v5 2026-10-08 | KVCache-centric disaggregated, simulated "525%"·real "75% more requests" | 클러스터 규모, CPU/DRAM/SSD 캐시 전제 | 단일 GPU와 직접 무관 |
| 6 | **KIVI** [S-P05] | 2402.02750 / 10.48550/arXiv.2402.02750 | ICML 2024 (v1 2024-02-05) | tuning-free 2bit KV, "2.6x less peak memory", "2.35x ~ 3.47x" throughput | 2bit 품질, vLLM 0.11.0 네이티브 없음 [D-kv:27,62] | KV 압축 후보(보류) |
| 7 | **KVQuant** [S-P06] | 2401.18079 / 10.48550/arXiv.2401.18079 | NeurIPS 2024 (v1 2024-01-31) | 3bit에서 "< 0.1 perplexity degradation", A100-80GB 1M context | custom CUDA, vLLM 네이티브 없음 [D-kv:28,62] | KV 압축 후보(보류) |
| 8 | **StreamingLLM** [S-P07] | 2309.17453 / 10.48550/arXiv.2309.17453 | ICLR 2024 (v1 2023-09-29) | attention sink + window, "infinite sequence lengths without any fine-tuning", "22.2x" | 전체 attention 아님, 창 밖 토큰 미참조 [D-kv:30,69] | 장문 스트리밍에 부적합 |
| 9 | **AWQ** [S-P08] | 2306.00978 / 10.48550/arXiv.2306.00978 | MLSys 2024 Best Paper (v1 2023-06-01) | "Protecting only 1% salient weights", HF FP16 대비 "more than 3x" speedup | W4A16, calibration 의존 | **우리 baseline** [JOURNAL:370] |
| 10 | **GPTQ** [S-P09] | 2210.17323 / 10.48550/arXiv.2210.17323 | ICLR 2023 (v1 2022-10-31) | 175B를 "approximately four GPU hours", 3-4bit "negligible accuracy degradation" | calibration, 2bit 품질 | W4A16 대안, VRAM 동급 [D-quant:27] |
| 11 | **SmoothQuant** [S-P10] | 2211.10438 / 10.48550/arXiv.2211.10438 | ICML 2023 (v1 2022-11-18) | W8A8, "up to 1.56x speedup and 2x memory reduction" | INT8 커널, activation outlier | 3동시 시나리오만 [D-quant:44,62] |
| 12 | **FP8 Formats** [S-P11] | 2209.05433 / 10.48550/arXiv.2209.05433 | arXiv 2022-09-12 | E4M3/E5M2, 16-bit와 "effectively matching the result quality" | 형식 논문, 하드웨어/커널 지원 별개 | FP8 스펙 근거 [D-quant:29] |
| 13 | **FlashInfer** [S-P12] | 2501.01005 / 10.48550/arXiv.2501.01005 | MLSys 2025 (v1 2025-01-02) | "29-69% inter-token-latency reduction", long-context "28-30%" | CUDA 전용, sm_120 빌드 미확인 | attention backend 추적 |
| 14 | **SGLang / RadixAttention** [S-P13] | 2312.07104 / 10.48550/arXiv.2312.07104 | arXiv 2023-12-12 / v2 2024-06-06 | "RadixAttention for KV cache reuse", 최대 "6.4x" throughput | prefix 공유 워크로드 전제 | prefix 재사용 참고 |
| 15 | **Gorilla** [S-P14] | 2305.15334 / 10.48550/arXiv.2305.15334 | arXiv 2023-05-24 | "surpasses the performance of GPT-4 on writing API calls", APIBench | API-call 벤치마크, 서빙 논문 아님 | tool calling(범위 밖) |
| 16 | **MiniLLM** [S-P15] | 2306.08543 / 10.48550/arXiv.2306.08543 | ICLR 2024 (v1 2023-06-14) | reverse KLD + on-policy, 120M~13B 증류 | 학습 필요 | 증류 후보(실행 금지) |

- 표의 수치는 모두 **논문이 보고한 값**이다. 우리 GPU 측정값이 아니다.
- "vLLM 네이티브 없음" 판정은 `D-kv-compression.md` 의 vLLM 0.11.0 문서 확인 결과다 [D-kv:27,28,30,62].

### 3-2. 서빙·스케줄링

- **PagedAttention**: KV 단편화를 page 단위로 줄여 "2-4x" 처리량을 보고한다 [S-P01]. vLLM 의 기반이므로 우리 스택에는 이미 반영돼 있다.
- **Orca**: iteration-level scheduling 으로 batch 중간에 요청을 넣고 뺀다 [S-P16]. continuous batching 의 출발점이고, PagedAttention 논문도 Orca 를 비교 대상으로 든다 [S-P01].
- **Sarathi-Serve**: prefill 을 chunk 로 쪼개 decode 를 멈추지 않는 scheduling 이다 [S-P02]. 논문은 vLLM 대비 2.6x/3.7x 를 보고하지만, **우리 카드·모델 측정이 아니다.**
- **DistServe**: prefill/decode 를 물리적으로 다른 GPU 에 둔다 [S-P03]. GPU 2장 이상이 전제이므로 1장 환경에는 직접 적용되지 않는다.
- **Mooncake**: prefill/decode 클러스터를 분리하고 CPU/DRAM/SSD 를 KV 캐시로 쓴다 [S-P04]. 525% 는 **simulated** 시나리오고 real 은 75% 다. 단일 GPU 16GB 와는 규모가 다르다.

### 3-3. KV 압축·폐기

- **KIVI**: key 는 per-channel, value 는 per-token 으로 2bit 양자화한다 [S-P05]. vLLM 0.11.0 에 네이티브 경로가 없다 [D-kv:27,62].
- **KVQuant**: per-channel key, pre-RoPE, non-uniform, dense-and-sparse 로 3bit 에서 "< 0.1 perplexity degradation" 을 보고한다 [S-P06]. custom CUDA 가 필요하고 네이티브 경로가 없다 [D-kv:28,62].
- **StreamingLLM**: initial token 을 attention sink 로 유지하고 최근 window 만 본다 [S-P07]. 이는 압축이 아니라 **폐기/윈도**다. 창 밖 토큰을 참조해야 하는 코딩 에이전트 워크로드에는 구조적으로 맞지 않는다 [D-kv:30,69].
- vLLM 0.11.0 의 KV 양자화는 **FP8 per-tensor 만**이고, "there are currently no latency improvements" 다 [D-kv:34,35]. 즉 KV 압축 논문들이 당장 우리 스택의 TTFT 를 바꾸지는 않는다.

### 3-4. 가중치 양자화

- **AWQ**: salient 1% 를 보호하는 W4A16 이고, 우리 baseline 이 실제로 돈다 [S-P08], [JOURNAL:370].
- **GPTQ**: 2차 근사 Hessian 기반 one-shot, 3-4bit [S-P09]. 같은 W4A16 계열이라 VRAM 등급이 AWQ 와 같다 [D-quant:27].
- **SmoothQuant**: W8A8 로 "1.56x speedup and 2x memory reduction" [S-P10]. 그러나 우리 구성에서 8-bit 가중치는 17.52GB 로 14.4GB 예산을 넘는다 [D-quant:44].
- **FP8**: E4M3/E5M2 형식 정의다 [S-P11]. 형식이 있다고 sm_120 커널이 있다는 뜻은 아니다. vLLM 0.11.0 FP8 문서는 Ada/Hopper 만 열거한다 [D-quant:29,34].

### 3-5. Attention 커널·prefix 재사용

- **FlashInfer**: paged/block-sparse KV, JIT attention template, load-balanced scheduling 을 제공하고 SGLang/vLLM/MLC 에 통합됐다 [S-P12]. ITL 29-69% 감소를 보고하지만, sm_120 빌드 지원은 이 스냅샷에서 확인하지 않았다.
- **RadixAttention(SGLang)**: prefix 를 radix tree 로 공유해 KV 재사용을 한다 [S-P13]. shared-prefix 워크로드에서만 이득이 크다. 우리 5세션이 같은 시스템 프롬프트를 공유하는지는 별도 확인이 필요하다.

### 3-6. 에이전트·증류 (범위 밖)

- **Gorilla**: API 호출 작성에서 GPT-4 를 넘겼다고 보고한다 [S-P14]. 서빙 병목과 직접 관련이 없고, 이 프로젝트의 범위 밖(하네스/툴 프로토콜)이다.
- **MiniLLM**: reverse KLD + on-policy 증류다 [S-P15]. 학습이 필요하므로 이 Task 의 실행 금지 범위다.

## 4. 우리 환경 적용

| 우리 목표 | 관련 논문 | 판정 | 근거 |
|---|---|---|---|
| 5×32k 현 구성 유지 | PagedAttention, AWQ | **유지** | [S-P01], [JOURNAL:370] |
| KV 용량 2배 | KIVI, KVQuant | **보류**: vLLM 0.11.0 네이티브 없음 | [D-kv:27,28,62] |
| 장문 스트리밍 | StreamingLLM | **부적합**: 폐기/윈도 | [D-kv:30,69] |
| 8-bit 가중치 | SmoothQuant, FP8 | **5×32k에서 불가**: 17.52GB > 14.4GB | [D-quant:44] |
| 2 GPU 전환 시 | DistServe, Sarathi, Mooncake | **재검토**: GPU 2장+ 전제 | [S-P02~P04] |
| attention 커널 | FlashInfer | **추적**: sm_120 빌드 확인 필요 | [S-P12] |
| prefix 재사용 | RadixAttention | **검토**: shared prefix 전제 | [S-P13] |
| tool calling / 증류 | Gorilla, MiniLLM | **범위 밖** | [S-P14], [S-P15] |

- **즉시 결정을 바꾸는 논문은 AWQ/PagedAttention 외에는 없다.** 나머지는 "경로가 없거나, GPU가 더 필요하거나, 범위 밖"이다.
- KV 압축은 논문 품질이 아니라 **vLLM 0.11.0 네이티브 경로 유무**가 결정 변수다 [D-kv:68].

## 5. 한계

1. **논문 수치는 A100/H100 등 다른 GPU 기준**이다. RTX 5060 Ti 16GB 로 전이된다는 근거가 없다.
2. **실행 검증 0건.** 어떤 논문도 우리 워크로드에서 재현하지 않았다.
3. **초록만 읽었다.** 본문 실험 표·ablation·코드 수준은 확인하지 않았다.
4. **커버리지 공백**: Splitwise, H2O, FlashAttention, ToolLLM/xLAM, LMCache 논문은 별도로 fetch하지 않았다. 표에 없다고 그 계열이 무의미하다는 뜻이 아니다.
5. **Mooncake 525% 는 simulated** 이고 real 은 75% 다 [S-P04]. 두 수치를 섞으면 과장이다.
6. venue/날짜는 arXiv Comments 기준이다. camera-ready 와 다를 수 있다.

## 6. 반증

**반증 1: "논문 수치가 우리 GPU 수치다."**
- 아니다. PagedAttention 2-4x, Sarathi 2.6x, DistServe 7.4x 는 모두 다른 GPU·다른 워크로드 보고값이다 [S-P01~P03]. 우리 측정은 0건이다.

**반증 2: "KIVI/KVQuant 2-3bit면 5×32k가 해결된다."**
- vLLM 0.11.0 에 네이티브 경로가 없고 [D-kv:27,28,62], 품질 손실은 논문 보고값이다. "설정만 켜면 된다"가 아니다 [D-kv:68].

**반증 3: "DistServe 7.4x를 1 GPU에 적용한다."**
- DistServe 는 prefill/decode 를 **다른 GPU**에 둔다 [S-P03]. 1 GPU 에서는 성립하지 않는다.

**반증 4: "StreamingLLM 은 KV 압축이다."**
- 아니다. 창 밖 토큰을 버리는 폐기/윈도다 [S-P07], [D-kv:30,69]. 장문 전체 검색 품질과 처리량은 다른 축이다.

**반증 5: "FP8 형식 논문이 있으니 sm_120 FP8이 된다."**
- 형식 정의와 커널 지원은 별개다 [S-P11]. vLLM 0.11.0 FP8 문서는 Ada/Hopper 만 열거한다 [D-quant:29,34].

## 7. 결정 영향

1. **AWQ + PagedAttention 을 유지한다.** 5×32k 현 구성에서 논문이 즉시 바꾸는 결정은 없다.
2. **KV 압축(KIVI/KVQuant)은 vLLM upstream 경로 확인 전 도입하지 않는다.** 논문 품질보다 엔진 경로가 선행 조건이다 [D-kv:68].
3. **FP8/NVFP4 가중치·KV는 sm_120 실측 전 보류한다.** 형식/벤더 주장과 커널 지원은 별개다 [D-quant:29,34], [S-P11].
4. **DistServe/Mooncake/Sarathi 는 2 GPU 이상으로 요구가 바뀔 때만 재검토한다.** 1 GPU 16GB 현 구성에는 직접 적용되지 않는다.
5. **FlashInfer sm_120 빌드 지원을 후속 확인 항목으로 둔다.** attention 커널이므로 vLLM/SGLang 성능에 직결된다 [S-P12].
