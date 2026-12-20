# 05. Qwen 27B / 16GB GPU 실측 속도와 5동시 가속 기법

- 작성일: 2026-12-11
- 대상: RTX 5060 Ti 16GB(16,311 MiB), i5-13400F, DDR5-4800 32GB 싱글 채널, MSI PRO H610M-C EX, Windows 11 + Docker Desktop(WSL2)
- 기준 부하(D01): 5동시, 프롬프트 p95 15,360, 출력 p95 1,024, TTFT p95 <= 25초, 5개 모두 동시 생성
- 방법: 웹 조사만 했다. 이 머신에서 측정한 값은 하나도 없다.
- 표기: **계산** = 이 문서에서 산술로 구한 값. **추정** = 검증하지 않은 판단. 외부 수치는 대부분 개인이 올린 자가 측정이다.

## 핵심 결론

1. **D01의 "캐시 공유 없음" 조건은 이 하드웨어에서 달성할 수 없다.** 필요한 prefill은 76,800 토큰 / 25초 = **3,072 tok/s**(계산)다. 단일 카드의 stock 커널 실측은 대부분 **780-980 tok/s**(하단은 4060 Ti, 상단은 5060 Ti)이고, 5060 Ti 커스텀 INT8 커널의 최고치가 **약 1,380-1,420 tok/s**다. 2.2-3.9배 부족하다. 950 tok/s라면 5번째 요청의 TTFT는 약 81초다(계산).
2. **프리픽스를 공유하면 달성 가능성이 있다.** 요청당 새로 계산할 토큰이 약 3,800-4,750 이하(공유분 69-75% 이상, 950 tok/s 가정, 계산)여야 한다. 단 이 모델은 하이브리드(GDN)라서 upstream llama-server는 **슬롯 간 프리픽스 공유가 안 된다**. 패치 빌드나 NInfer 같은 다른 엔진이 필요하다.
3. **5동시 디코드는 스트림당 약 13-17 tok/s(추정)**, 장문·VRAM 압박 시 그 이하로 본다. 1,024 토큰 응답에 60-80초가 걸린다. 단일 스트림 5060 Ti 실측은 MTP 없이 약 24-31 tok/s, MTP 켜면 약 45-64 tok/s다.
4. **MTP는 5슬롯에서 VRAM에 안 들어갈 가능성이 높다.** 슬롯당 recurrent state가 MTP 없이 약 150 MiB, MTP 켜면 약 600 MiB(stock llama.cpp)다. 5슬롯이면 750 MiB 대 3 GB다. 동시성이 올라가면 MTP 이득도 줄어든다. 5동시 목표라면 **MTP를 끈 구성부터** 시작해야 한다.
5. **"성공 추론"은 가능하다.** 3-bit GGUF(약 11-13.4 GB) + q4_0 KV + 전 레이어 GPU 적재가 5060 Ti에서 여러 번 보고됐다. vLLM용 4-bit 가중치는 18 GiB 이상이라 16GB에 안 들어간다.
6. **CPU offload는 피해야 한다.** 싱글 채널 DDR5에서 1 GB만 넘겨도 디코드가 약 47% 느려진다(계산). Windows에서 VRAM이 조금 넘쳐 시스템 RAM으로 새면 디코드가 6-8 tok/s까지 떨어진 실측이 있다.
7. 하드웨어를 바꾼다면 D01 cold prefill을 넘는 근거가 있는 것은 **RTX 5090급**뿐이다. 두 번째 DIMM은 싸지만 전 레이어 GPU 구성의 속도는 거의 바꾸지 않는다.

## 1. 실측 벤치마크

Qwen3.8-27B와 3.6/3.5-27B는 같은 구조라 함께 실었고, 모델명을 행마다 표시했다. "full"은 전 레이어 GPU 적재다. "-"는 출처에 없다는 뜻이다.

### 1.1 RTX 5060 Ti 16GB (단일 카드, 동시성 1)

| 모델 / 양자화 | 엔진·설정 | 컨텍스트·프롬프트 | offload | 생성 tok/s | prefill tok/s | TTFT | 출처 |
|---|---|---|---|---|---|---|---|
| 3.8 UD-Q3_K_XL (13.4 GB) | llama.cpp, q4_0 KV, MTP 없음. Ryzen 5 9600X, DDR5 32GB | ctx 120,832 / pp4096 | full | 약 28 | 약 950-980 | - | https://gist.github.com/felix021/858554341499087e9122a294f7b6cd68 |
| 3.8 NariQ 3.0bpw (10.1 GB) | llama.cpp 포크 + 커스텀 INT8 prefill 커널, q4_0 KV | ctx 160K / 10K, 150K | full | 31-32 | 1,382 (10K), 680 (150K), pp8192 1,417-1,424 | - | https://gist.github.com/felix021/66a179e2b6c42c07e93f356855acc64e |
| (대조) 3.8 Q3_K_M / UD-Q3_XL | 위 포크의 같은 엔진 | pp8192 | full | - | 915 / 952 | - | 같은 gist |
| 3.8 UD-IQ3_XXS | llama.cpp ad1de39e0, q4_0 KV, MTP 없음 | 4K / 32K / 64K | full | 29.2 / 23.6 / 19.8 | 618 (96K cold) | - | https://njannasch.dev/blog/qwen-3-8-27b-5060ti-mtp-coding/ |
| 같은 구성 + MTP n=3 | 위와 동일 | 4K / 32K / 64K | full | **63.9 / 45.5 / 39.1** | - | - | 같은 글 |
| 3.8 Q4-XYZ-v2 | llama.cpp, MTP n=4 | 32K | - | 26.3 → 59.5 (MTP) | - | - | https://github.com/sudoingX/qwen38-mtp |
| 3.6 IQ3_XXS (10.9 GB) | llama.cpp, MTP 없음 | 20K / 50K / 108K | full | 28 / 23 / 18 | 893 / 777 / 646 | - | https://njannasch-dev-astro.pages.dev/blog/speculative-decoding-qwen-27b-dense-5060ti/ |
| 3.8 UD-IQ3_S | "flyx" 엔진 (집계 사이트의 사용자 제보) | 프롬프트 613 | - | 70-83 | 866-895 | 0.69-0.71초 | https://llamaperf.com/gpu/rtx-5060-ti-16gb |
| 3.8 3-bit | 엔진 미상 (사용자 제보) | - | - | 28.8 | 400 | - | 같은 페이지 |
| 3.8 NVFP4 compact (14.12 GiB) | Reddit 주장의 재인용, **미검증** | ctx 62K | full | 25 | 1,100-1,500 | - | https://github.com/xenodeve/Qwen-3.8-27B-Tuning/blob/main/docs/researchs/reddit-5060ti-quant-thread/README.md |

읽는 법: MTP 없는 디코드는 세 출처 이상이 **28-31 tok/s**(짧은 컨텍스트)로 모인다. 메모리 대역폭 상한(448 GB/s ÷ 13.4 GB ≈ 33 tok/s, 첫 gist의 계산)과 맞는다. prefill은 stock 커널에서 **900-980 tok/s**(4K-20K)로 모인다.

### 1.2 다른 16GB GPU (동시성 1)

| GPU | 모델 / 양자화 | 엔진·설정 | 생성 tok/s | prefill tok/s | TTFT·비고 | 출처 |
|---|---|---|---|---|---|---|
| 4060 Ti | 3.8 EXL3 3.0bpw | TabbyAPI/ExLlamaV3, ctx 128K | 22.0 (MTP 없음) / 40.6-44.5 (MTP) | 778 (16K), 668 (45K) | 16K cold 20.7초 | https://github.com/ooPo/tabbyapi-stack |
| 4060 Ti | 3.8 Q4-XYZ-v2 32K | llama.cpp | 17.6 → 40.0 (MTP n=3) | - | - | https://github.com/sudoingX/qwen38-mtp |
| 4060 Ti | 3.8 3-bit | 집계 사이트 제보 1건 | 20.0 | 800 | ctx 98K | https://llamaperf.com/model/qwen3-8/rtx-4060-ti-16gb |
| 4070 Ti SUPER (참고) | 3.8 EXL3 3.0bpw / Q3_K_M | ExLlamaV3 / llama.cpp | 41-43 / 36-38, MTP 시 code 103 / 80 | 약 1,490 / 1,530 (4K) | 13.7K 프롬프트 TTFT 10.1 / 9.4초 | https://efraingaray.com/en/blog/exllamav3-vs-llamacpp-16gb/ |
| 5070 Ti | 3.8 IQ3_S + MTP | llama.cpp + 커스텀 CUDA 커널, 9800X3D, DDR5-6000 | 95-110 (stock은 44.7 @92.9K) | 2,200 (15.7K), 1,814 (92.9K) (stock 931 @92.9K) | 92.9K TTFT 51.3초 | https://github.com/feveromo/recipes-qwen3.8-27b-5070ti/tree/main |
| 5070 Ti | 3.8 IQ3_S + MTP | 별도 평가 저장소 | 88.5 (중국어 산문), 155 (code 중앙값) | 1,689 (60K) | 60K TTFT 39.4초. VRAM 넘침 시 6-8 | https://github.com/tc3oliver/qwen3.8-27b-5070ti-eval |
| 5070 Ti | 3.8 4-bit | 제보 1건, 상세 없음 | 54.7 | - | - | https://llamaperf.com/model/qwen3-8 |
| 5080 | 3.8 IQ3_S | NInfer, WSL2, i7-14700, 32GB | 49.7 (16.9K, drafter 없음), 77 (MTP) | 2,799 (16.9K), 1,950 (104K) | 16.9K 약 6초(계산) | https://github.com/iamwavecut/ninfer-all/issues/270 |
| 5080 | 3.8 mixed 3.95bpw | NInfer, 131K | 112 | 1,374 (118K) | - | https://huggingface.co/ninfer-5080/Qwen3.8-27B-RTX5080 |
| 5080 | 3.8 (표에 양자화 없음) | llama.cpp | 53.4 → 101.3 (MTP) | - | - | https://github.com/sudoingX/qwen38-mtp |
| 4080 | **3.6** IQ3_XXS, q8 KV | llama.cpp | 45 → 75 (MTP n=2) | 200 → 151 | prefill 값이 다른 출처보다 크게 낮아 측정 조건이 다른 것으로 보임(추정) | https://www.glukhov.org/llm-performance/benchmarks/comparing-qwen-3-6-mtp-vs-standard/ |

### 1.3 병렬·배치 실측 (4-8 요청)

**단일 16GB 카드에서 이 모델의 4-8동시 처리량을 제대로 측정한 자료는 찾지 못했다.** 아래는 전부 다른 하드웨어다.

| 하드웨어 | 엔진·설정 | C=1 | C=4 | C=5 | C=8 | 비고 | 출처 |
|---|---|---|---|---|---|---|---|
| 2× 3090 (TP) | vLLM 0.27.1, 추측 없음, 1K 입력 | 합산 58 | 141 (스트림 54) | - | 211 (48) | TTFT 0.6 / 2.3 / 4.5초 | https://github.com/noonghunna/club-3090/discussions/1092 |
| 2× 3090 (TP) | 같은 조건 + MTP n=4 | 71 | 167 (64) | - | 201 (53) | C=8에서 MTP가 오히려 손해 | 같은 글 |
| 3090 1장 | NInfer MTP3 | 135 | 387 | - | 523 | prefill은 요청 간 병렬화되지 않는다고 명시 | https://github.com/ashalliants/ninfer-3090 |
| 3090 1장 | vLLM 패치, MTP, 4K 입력 | 124 | 280 | - | 383 | **서로 다른 16K 8개: 평균 TTFT 71.7초** | https://github.com/liamwh/qwen38-27b-rtx3090 |
| 5090 1장 | QJet / NInfer / vLLM / SGLang | - | 872-899 (QJet) | - | 1,339-1,399 / 1,272-1,296 / 901-906 / 861-869 | 152K prefill 6,852 / 4,853 / 3,154 / 3,004 tok/s | https://github.com/mkyt/qwen3-27b-5090 |
| Radeon R9700 1장 | llama.cpp + DFlash2 (벤더 자체 측정) | 75.2 | 149.2 | 193.0 | - | 합산값 | https://www.lucebox.com/blog/continuous-batching |
| 2× 5060 Ti | llama.cpp, Q4_K_M, 4096 입력, 1-4명 | 단일 25 | 합산 최대 53 | - | - | TTFT 최대 9.0초 (prefill이 직렬로 쌓임) | https://dev.to/elcances/qwen3-8-27b-on-twin-rtx-5060-ti-25-toks-on-one-user-277-tokenss-for-16-4jl1 |
| 4060 Ti 16GB | llama.cpp MTP, 슬롯 4개 설정 (요청은 순차로 보임, 추정) | 34.5 (슬롯 1, 14.0 GB) | 32.7 (슬롯 4, 15.6 GB) | - | - | 12GB 카드에서는 슬롯 4에서 VRAM 포화 → 14 tok/s, prefill 40 | https://github.com/janhq/jan/issues/9183 |

2× 5060 Ti 글의 스트림당 값은 단일 사용자 값보다 높게 나오는 구간이 있어 신뢰도를 낮게 본다.

## 2. CPU 부분 offload 비용

### 2.1 실측·보고

| 상황 | 결과 | 출처 |
|---|---|---|
| RTX 3060 12GB, DDR4-3200, Q4_K_S, 46개 레이어의 FFN을 CPU로, MTP(수락 88%) | 생성 약 9.7 tok/s, prefill 약 225 tok/s. 48레이어(IQ4_NL)면 4.9 tok/s | https://huggingface.co/unsloth/Qwen3.8-27B-GGUF/discussions/61 |
| 5060 Ti, NVFP4, FFN CPU offload (Reddit 주장, 미검증. 컨텍스트와 MTP도 같이 바뀌어 offload 비용만 분리 불가) | 25 → 10 tok/s | https://github.com/xenodeve/Qwen-3.8-27B-Tuning/blob/main/docs/researchs/reddit-5060ti-quant-thread/README.md |
| 5070 Ti, Windows, offload 지정 없이 VRAM이 약 485 MiB 넘침(WDDM 공유 메모리) | 디코드 6-8 tok/s (정상 약 90-150) | https://github.com/tc3oliver/qwen3.8-27b-5070ti-eval |
| 12GB 카드, VRAM 포화 | prefill 약 600 → 40, 생성 59 → 14 tok/s | https://github.com/janhq/jan/issues/9183 |

### 2.2 싱글 대 듀얼 채널 (전부 계산)

가정: 토큰 1개를 만들 때 가중치를 한 번 읽는다. GPU 실효 대역폭은 13.4 GB × 28.2 tok/s ≈ 378 GB/s(1.1의 실측에서 역산). DDR5-4800 이론값은 싱글 38.4 GB/s, 듀얼 76.8 GB/s이고 실효 75%(28.8 / 57.6 GB/s)로 가정. CPU 연산 한계, PCIe 전송은 무시했으므로 **낙관적인 상한**이다.

| CPU에 둔 가중치 | 싱글 채널 tok/s | 듀얼 채널 tok/s | 듀얼/싱글 |
|---|---|---|---|
| 0 GB | 28.2 | 28.2 | 1.00 |
| 1 GB | 약 14.8 (-47%) | 약 19.9 (-29%) | 1.34 |
| 2 GB | 약 10.0 (-64%) | 약 15.4 (-45%) | 1.54 |
| 4 GB | 약 6.1 (-78%) | 약 10.6 (-62%) | 1.74 |

참고 실측: DDR4 구형 PC의 CPU 전용 추론에서 싱글→듀얼로 생성 +52-58%, prefill 변화 거의 없음(https://insiderllm.com/guides/dual-channel-ram-local-llm-cpu-inference/ , 가이드 사이트이며 소형 모델 1대 측정).

판단: Q4(약 16-17 GB)를 offload로 돌리는 것보다 **3-bit를 전부 GPU에 올리는 쪽**이 속도 면에서 확실히 낫다.

## 3. 가속 기법

| 기법 | 측정된 이득 | 메모리 비용 | 엔진 지원 | 5동시에 도움? |
|---|---|---|---|---|
| MTP (모델 내장) | 5060 Ti: +92-126% 단일 스트림 | 단일 슬롯 +1.1-2 GB. 슬롯당 recurrent state 약 150 → 600 MiB | llama.cpp `--spec-type draft-mtp`, vLLM, SGLang, ExLlamaV3, NInfer | **제한적.** 16GB·stock llama.cpp 5슬롯은 VRAM 초과(아래 계산) |
| DFlash2 (외부 drafter, 2B) | H200/SGLang: C=1 2.7-3.4배, C=8 2.3-2.9배, C=32 1.0-1.5배 | 약 +2.7 GB | SGLang, vLLM(PR 빌드/0.28+), NInfer, llama.cpp는 포크·신규 지원 | **16GB에서는 불가에 가깝다**(추정) |
| n-gram (ngram-mod) | 3.8: +1.7% (Python 모듈 생성). 3.6: 반복 코드 +17-20% | 거의 없음 | llama.cpp (3.6 보고: `-np 2` 이상 필요) | 코드 재출력형 작업에만. 기대치 낮게 |
| 프리픽스 캐시 | 슬롯 간 공유 패치: 3번째 세션 TTFT 12.9 → 1.2초, 32K 공유 프리픽스 37.6 → 0.59초 (A40) | 체크포인트당 약 155 MiB(호스트 RAM 가능) | 아래 3.2 | **D01을 좌우하는 항목** |
| KV 양자화 q4_0 | 용량 확보용 (속도 이득 목적이 아님) | q4_0 약 20 KB/토큰. 82K 토큰 약 1.6 GB | llama.cpp, ExLlamaV3, NInfer(`rk4v4` 17,920 B/토큰) | 필수 |
| TurboQuant | 속도 이득보다 KV 압축 | - | vLLM 병합(2026-04). llama.cpp는 회전(#21038)만 병합, 전체 코덱은 포크 | 우선순위 낮음 |
| 비전 타워 제거 | 컨텍스트 77,824 → 120,832 (mmproj F16 0.93 GB) | 약 0.9 GB 절약 | llama.cpp `--mmproj` 생략, vLLM `--language-model-only` (KV 91,022 → 135,926, 5090) | **도움.** 코딩 용도면 뺀다 |
| ubatch | ub 128 → 512에서 prefill 약 +7%, 512 이상은 거의 같음 | ub 512와 2048의 차이 약 530 MiB | llama.cpp `-ub` | ub 512-768 |
| 커스텀 CUDA 커널 | 5060 Ti prefill 675 → 1,417 (약 2.1배, 전용 양자화). 5070 Ti stock 대비 prefill 약 2배 | - | 개인 포크 | prefill에 가장 큰 효과. 유지보수 위험 |
| 전력 제한 | 5060 Ti 180 → 150 W에서 디코드 81.2 → 80.4 tok/s (7B 모델) | - | `nvidia-smi` | 속도 이득 없음. prefill 영향은 미측정 |
| 메모리 OC | 5060 Ti +5300 MHz 등 복합 설정에서 66 → 91.5 tok/s라는 gist (MoE, 비교 조건 불명확) | - | Linux NVML | 디코드가 대역폭 제한이라 효과 가능성은 있음(추정). 서버 안정성 위험 |

출처:
- MTP: https://njannasch.dev/blog/qwen-3-8-27b-5060ti-mtp-coding/ , https://github.com/sudoingX/qwen38-mtp , https://github.com/ooPo/tabbyapi-stack
- recurrent state: https://github.com/janhq/jan/issues/9183 (598.5 MiB/슬롯 대 약 150), https://github.com/feveromo/recipes-qwen3.8-27b-5070ti/tree/main (패치로 576 → 156 MiB), https://github.com/NodeNestor/qwen3.5-27b-mtp-llamacpp (약 150 MiB), https://github.com/wguerlich/llama-server-slot-patches (체크포인트 155 MiB)
- DFlash2: https://huggingface.co/z-lab/Qwen3.8-27B-DFlash2 , https://arm1.ru/en/blog/mtp-that-doesnt-lie-how-qwen-3-8-27b-on-an-rtx-5080-went-from-29-to-51-tokens-per-second (VRAM 약 2.7 GB)
- n-gram: 위 njannasch 두 글
- KV: https://gist.github.com/felix021/858554341499087e9122a294f7b6cd68 , https://github.com/ashalliants/ninfer-3090 , https://github.com/TheTom/turboquant_plus
- 비전: 위 felix021 gist, https://recipes.vllm.ai/Qwen/Qwen3.8-27B
- 전력·OC: https://inventivehq.com/blog/gpu-power-limit-tokens-per-watt , https://gist.github.com/thisisspartan/b1d398bd4c3898cc99a96a44d5af1b4c

### 3.1 MTP와 동시성

- sudoingX 저장소 관리자: 추측 디코딩은 단일 스트림 최적화이고 4스트림쯤이면 이득이 사라진다고 서술한다. 일부 호스트는 병렬에서도 이득을 본다고 덧붙인다.
- 2× 3090 vLLM: C=4에서 합산 +18%(167 대 141), C=8에서 -5%(201 대 211).
- 반면 H200/SGLang(z-lab 표)에서는 C=8에도 MTP가 1.7-2.2배였다. 즉 결론은 하드웨어·엔진에 따라 갈린다. 우리 조건(대역폭이 좁고 VRAM이 빠듯함)에서는 **실측 전까지 MTP off**를 기준으로 둔다(추정).
- vLLM에서 하이브리드 모델의 prefix cache + MTP 조합은 출력 오염 버그 보고가 있고 이슈가 열려 있다: https://github.com/vllm-project/vllm/issues/53912

### 3.2 하이브리드 모델의 프리픽스 캐시 한계

- 64레이어 중 48개가 recurrent(GDN)라서 임의 위치로 되감을 수 없다. **저장해 둔 체크포인트 위치에서만** 재개한다. 맞는 체크포인트가 없으면 전체를 다시 prefill한다. llama.cpp에서 append만 해도 전체 재처리가 난다는 보고가 있다(이슈는 닫혔지만 병합된 수정이 스레드에 연결돼 있지 않음): https://github.com/ggml-org/llama.cpp/issues/22746
- upstream llama-server는 요청이 들어간 **그 슬롯의 캐시만** 재사용한다. RAM 프롬프트 캐시는 공유 비율이 25% 미만이면 건너뛰고, 로드하면 항목이 사라진다(2026-10-16 글): https://github.com/ggml-org/llama.cpp/discussions/30664
- 대안: (a) 위 글의 패치, (b) https://github.com/wguerlich/llama-server-slot-patches (자동 영속 프리픽스 캐시), (c) NInfer의 hybrid prefix cache(요청 간 KV 블록·상태 스냅샷 공유가 기본이라고 README에 있음): https://github.com/iamwavecut/ninfer-all/blob/master/README.md , (d) 5070 Ti용 `--kv-unified` 포크 구성(100K 공유 프리픽스 2에이전트, 합산 68 tok/s): https://github.com/Harish4948/Qwen3.8-27B-One-RTX-5070-Ti
- (a)(b)(d)는 upstream이 아니다. 우리 환경에서 검증해야 한다.

### 3.3 5슬롯 VRAM 예산 (계산)

전제: 슬롯당 16,384 토큰(15,360 + 1,024), 합 81,920 토큰, q4_0 KV 20 KB/토큰, 컴퓨트 버퍼 500 MiB(추정), Windows 데스크톱 500 MiB(0.3-0.8 GB 보고, ninfer-all issue #270).

| 항목 (MiB) | IQ3_S급(약 11.3 GiB), MTP off | UD-Q3_K_XL(13.4 GB), MTP off | IQ3_S급, MTP on (stock) |
|---|---|---|---|
| 가중치 | 11,571 | 12,780 | 11,571 |
| KV 81,920 토큰 | 1,600 | 1,600 | 1,600 + 약 32 |
| recurrent state ×5 | 750 | 750 | 2,993 |
| 컴퓨트 + 데스크톱 | 1,000 | 1,000 | 1,000 |
| 합계 | 14,921 | 16,130 | 17,196 |
| 16,311 대비 여유 | **약 1,390** | **약 180 (넘침 위험)** | **약 -885 (불가)** |

따라서 5동시의 출발점은 **IQ3_S급 이하 + q4_0 KV + mmproj 없음 + MTP off**다. MTP를 쓰려면 더 작은 양자화(IQ3_XXS 약 10.9 GB, Q2)나 recurrent state를 줄인 패치가 필요하다. 품질 영향은 별도 확인이 필요하다.

## 4. D01 달성 가능성

### 4.1 cold (공유 없음): 불가

필요: 5 × 15,360 = 76,800 토큰 / 25초 = 3,072 tok/s (계산). prefill은 요청이 늘어도 합산 속도가 늘지 않는다(NInfer 문서, 2× 5060 Ti의 TTFT 누적).

| 가정 prefill | 근거 | 1번째 TTFT | 5번째 TTFT (계산) | 25초 안에 시작하는 요청 수 |
|---|---|---|---|---|
| 780 tok/s | 4060 Ti ExLlamaV3 16K | 19.7초 | 98초 | 1 |
| 950 tok/s | 5060 Ti stock llama.cpp | 16.2초 | 81초 | 1 |
| 1,380 tok/s | 5060 Ti 커스텀 INT8 | 11.1초 | 56초 | 2 |
| 2,800 tok/s (참고) | 5080 NInfer | 5.5초 | 27초 | 4 |

디코드와 섞이면 더 느려진다. 또 5번째가 시작할 즈음 1번째는 생성을 많이 진행했거나 끝나서 "5개 동시 생성" 조건도 흔들린다.

### 4.2 공유 프리픽스: 조건부 가능

요청당 새로 계산할 토큰 U는 5 × U / P <= 25초여야 한다 (계산).

| prefill P | U 상한 (여유 없음) | 필요한 공유 비율 | U 상한 (디코드 간섭 20% 감안, 추정) | 필요한 공유 비율 |
|---|---|---|---|---|
| 950 | 4,750 | 69% 이상 | 3,800 | 75% 이상 |
| 1,380 | 6,900 | 55% 이상 | 5,520 | 64% 이상 |

필요한 전제:
1. 공유 부분(시스템 프롬프트 + 툴 정의 등)이 **미리 워밍업**되어 있다.
2. 엔진이 하이브리드 모델에서 **슬롯 간** 공유를 지원한다(3.2).
3. 공유 부분 뒤에서만 요청이 갈라진다. 앞쪽에 타임스탬프 같은 가변 문자열이 있으면 무효다.
4. 실제 클라이언트 트래픽의 공유 비율이 위 값을 넘는다. **측정하지 않았다.**

같은 대화의 다음 턴(이어 붙이기)은 새 토큰이 수천 이하라 자기 슬롯의 체크포인트가 살아 있으면 훨씬 쉽다. ooPo 구성에서는 캐시된 후속 턴이 0.2-1.7초였다.

### 4.3 5동시 생성 속도 (추정)

- 합산 처리량 배율(C=4-5 대 C=1): vLLM 2× 3090 2.4배, vLLM 3090 2.3배, NInfer 3090 2.9배, llama.cpp R9700 2.6배.
- 5060 Ti 단일 28 tok/s × 2.3-2.9 ÷ 5 = **스트림당 약 13-16 tok/s**. 단일이 31-32면 상단이 약 17-19.
- 예상 범위: **스트림당 13-17 tok/s, ITL 약 60-75 ms**. 컨텍스트가 길고 prefill이 끼어들면 10 tok/s 안팎, ITL p95는 prefill 청크 때문에 훨씬 튈 수 있다.
- 1,024 토큰 출력에 약 60-100초.

## 5. 참고: 하드웨어 변경 효과 (구매 판단 아님. 가격은 조사하지 않음)

| 변경 | D01에 대한 효과 | 근거 |
|---|---|---|
| 32GB DIMM 1개 추가 (듀얼 채널) | 가장 싸다. 전 레이어 GPU면 속도 변화 거의 없음(추정). offload 시 1.3-1.7배(2.2 계산). 64GB가 되어 호스트 RAM 프롬프트 캐시와 WSL2에 여유 | 보드는 DIMM 2슬롯 듀얼 채널 (MSI 데이터시트) |
| 두 번째 16GB GPU | 이 보드는 x16 슬롯이 1개이고 나머지는 **PCIe 3.0 x1 2개**와 PCI 1개다. x1(약 1 GB/s, 계산)은 tensor parallel에 부적합하다(추정: Gen4 x8 4-GPU에서 1-3 GB/s 사용이 측정됨). layer split은 용량은 늘지만 속도 이득이 작다(2× 5060 Ti Q4: 16K prefill 1,033, 생성 21.6). 보드 교체가 사실상 필요 | https://storage-asset.msi.com/datasheet/mb/in/PRO-H610M-C-EX.pdf , https://github.com/jdkruzr/qwen36-27b-5060ti-bench , https://www.hardware-corner.net/qwen3-8-27b-hardware-tests/ |
| 24GB (3090/4090급) | MTP·더 좋은 양자화·5슬롯이 편해진다. cold D01은 vLLM으로는 실패(서로 다른 16K 8개 평균 TTFT 71.7초). NInfer 3090의 3,222 tok/s(4K)가 16K × 5에서도 유지되면 약 24초로 경계선(계산, 추정) | liamwh, ashalliants 저장소 |
| 32GB (5090급) | cold D01 달성 가능. 152K prefill 3,154(vLLM)-6,852(QJet) tok/s → 76,800 토큰 11-24초(계산). 8동시 합산 900-1,400 tok/s | https://github.com/mkyt/qwen3-27b-5090 |

2× 5060 Ti의 prefill은 출처에 따라 1,033(hardware-corner, Q4_K Small, 16K)과 1,665(dev.to, Q4_K_M, 32K)로 다르다. 어느 쪽이든 cold D01의 3,072에는 못 미친다.

## 6. 권장 확인 순서 (서빙 범위, 모두 미검증 제안)

1. llama.cpp CUDA 컨테이너, UD-Q3_K_XL, `-ngl 99 -fa on -ctk q4_0 -ctv q4_0 --parallel 1`, mmproj 없음. 첫 성공 추론과 `tool_calls`·스트리밍 확인.
2. IQ3_S급으로 바꾸고 `--parallel 5 -c 81920`, MTP off. VRAM free, 스트림당 tok/s, TTFT p95를 cold로 측정. 이 값이 4장의 추정을 확정하거나 버린다.
3. Windows 공유 GPU 메모리 사용량을 같이 감시한다. 넘치면 결과가 무효다.
4. 실제 클라이언트 요청의 공통 프리픽스 길이를 측정한다. 55-75% 미만이면 D01 TTFT는 어떤 소프트웨어 설정으로도 어렵다(계산 기반 추정).
5. 공유 비율이 충분하면 NInfer 또는 슬롯 간 캐시 패치를 비교한다.
6. D01의 TTFT 조건을 이 하드웨어의 cold 조건에서 만족시킬 방법은 찾지 못했다. 임계를 낮추지 말고 사용자에게 올릴 사안이다.

## 확인하지 못한 것

- 5060 Ti 16GB **단일 카드에서 4-8동시** 측정: 없음. 4.3의 스트림당 tok/s는 다른 GPU의 배율을 옮긴 추정이다.
- 5060 Ti에서 15K 프롬프트의 prefill을 직접 잰 stock 결과: 4K, 8K, 20K 값에서 보간했다.
- NInfer의 5060 Ti + Qwen3.8-27B 속도, 16GB에서의 동시성·prefix cache 동작: README에 5060 Ti의 이 모델 속도가 없다. 3090의 prefill 3,222 tok/s는 자가 측정 1건이다.
- vLLM/SGLang의 단일 16GB 구동 성공 사례: 찾지 못함. FP8 약 28.6 GiB, NVFP4 약 21-24 GiB(TP2의 GPU당 값에서 환산), W4A16 18.11 GiB(https://huggingface.co/aleada/Qwen3.8-27B-W4A16)로 16GB를 넘는다.
- stock llama.cpp에서 MTP + 5슬롯의 실제 VRAM과 처리량. 슬롯당 598.5 MiB는 n=3 기준 이슈 1건이며, 150 MiB 쪽만 여러 출처가 일치한다.
- WSL2/Docker가 Windows 네이티브 대비 주는 속도·VRAM 손실.
- 전력 제한·메모리 OC가 **prefill**에 주는 영향.
- CPU offload에서의 5동시 배치 동작(2.2는 단일 스트림 계산).
- 실제 클라이언트(opencode, Claude Code) 요청의 프리픽스 공유 비율.
- 3-bit + q4_0 KV에서의 tool call 정확성. 일부 글은 품질 저하를 언급한다.
- Phoronix의 싱글/듀얼 채널 llama.cpp 결과는 접속이 거부(403)되어 인용하지 않았다. MSI 제품 사양 웹페이지도 403이라 PDF 데이터시트를 사용했다.

## 출처 (모두 2026-12-11에 직접 열람)

개인 gist·저장소·모델 카드 (설정 공개)
- https://gist.github.com/felix021/858554341499087e9122a294f7b6cd68
- https://gist.github.com/felix021/66a179e2b6c42c07e93f356855acc64e
- https://gist.github.com/thisisspartan/b1d398bd4c3898cc99a96a44d5af1b4c
- https://github.com/sudoingX/qwen38-mtp
- https://github.com/ooPo/tabbyapi-stack
- https://github.com/feveromo/recipes-qwen3.8-27b-5070ti/tree/main
- https://github.com/tc3oliver/qwen3.8-27b-5070ti-eval
- https://github.com/Harish4948/Qwen3.8-27B-One-RTX-5070-Ti
- https://github.com/jdkruzr/qwen36-27b-5060ti-bench
- https://github.com/mkyt/qwen3-27b-5090
- https://github.com/ashalliants/ninfer-3090
- https://github.com/liamwh/qwen38-27b-rtx3090
- https://github.com/iamwavecut/ninfer-all/blob/master/README.md
- https://github.com/iamwavecut/ninfer-all/blob/master/docs/recipes.md
- https://github.com/iamwavecut/ninfer-all/issues/270
- https://github.com/NodeNestor/qwen3.5-27b-mtp-llamacpp
- https://github.com/wguerlich/llama-server-slot-patches
- https://github.com/TheTom/turboquant_plus
- https://github.com/xenodeve/Qwen-3.8-27B-Tuning/blob/main/docs/researchs/reddit-5060ti-quant-thread/README.md
- https://huggingface.co/ninfer-5080/Qwen3.8-27B-RTX5080
- https://huggingface.co/z-lab/Qwen3.8-27B-DFlash2
- https://huggingface.co/aleada/Qwen3.8-27B-W4A16

이슈·토론
- https://github.com/janhq/jan/issues/9183
- https://github.com/ggml-org/llama.cpp/issues/22746
- https://github.com/ggml-org/llama.cpp/discussions/30664
- https://github.com/vllm-project/vllm/issues/53912
- https://github.com/noonghunna/club-3090/discussions/1092
- https://huggingface.co/unsloth/Qwen3.8-27B-GGUF/discussions/61
- https://huggingface.co/Qwen/Qwen3.8-27B/discussions/132

공식·준공식 문서
- https://recipes.vllm.ai/Qwen/Qwen3.8-27B
- https://unsloth.ai/docs/models/qwen3.8
- https://storage-asset.msi.com/datasheet/mb/in/PRO-H610M-C-EX.pdf

블로그
- https://njannasch.dev/blog/qwen-3-8-27b-5060ti-mtp-coding/
- https://njannasch-dev-astro.pages.dev/blog/speculative-decoding-qwen-27b-dense-5060ti/
- https://efraingaray.com/en/blog/exllamav3-vs-llamacpp-16gb/
- https://arm1.ru/en/blog/mtp-that-doesnt-lie-how-qwen-3-8-27b-on-an-rtx-5080-went-from-29-to-51-tokens-per-second
- https://dev.to/elcances/qwen3-8-27b-on-twin-rtx-5060-ti-25-toks-on-one-user-277-tokenss-for-16-4jl1
- https://github.com/kubesimplify/website/blob/main/content/blog/qwen3-8-27b-on-dgx-spark.md (DGX Spark. 본문에는 인용하지 않음)
- https://ataadevs.net/blog/qwen-3-8-27b-llamacpp-benchmarks.html (AMD 9070 XT. 본문에는 인용하지 않음)

벤더·집계·가이드 사이트 (신뢰도 낮음, 보조로만 사용)
- https://llamaperf.com/gpu/rtx-5060-ti-16gb , https://llamaperf.com/model/qwen3-8 , https://llamaperf.com/model/qwen3-8/rtx-4060-ti-16gb
- https://www.hardware-corner.net/qwen3-8-27b-hardware-tests/
- https://www.glukhov.org/llm-performance/benchmarks/comparing-qwen-3-6-mtp-vs-standard/
- https://www.lucebox.com/blog/continuous-batching
- https://inventivehq.com/blog/gpu-power-limit-tokens-per-watt
- https://insiderllm.com/guides/dual-channel-ram-local-llm-cpu-inference/
