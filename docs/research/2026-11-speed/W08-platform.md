# W08 — 실행 플랫폼(WDDM · WSL2 · 네이티브 리눅스)이 TTFT 21.3초에 주는 영향

작성일: 2026-11-28
대상: `Qwen/Qwen2.5-7B-Instruct-AWQ` / vLLM 0.11.0 / 32k ctx / 5 slots / RTX 5060 Ti 16GB / Windows 11 + WSL2 / `GPU_MEM_UTIL=0.90`
baseline: TTFT 21,300 ms(실측, CANON L-06), 단일 스트림 약 60 tok/s(인용, CANON TP-01; 정의·조건 미표기), 5동시 합산 59.2 tok/s(미측정, CANON TP-08), 5동시 24k 합산 27.31 tok/s(실측, CANON TP-06)·2k 28.89(CANON TP-07). 구 29.6~34.9는 V11 문서 기재값
근거 등급: 1차 자료만 인정(공식 문서, GitHub, arXiv, NVIDIA 스펙). 확인하지 못한 값은 **미확인**으로 표시했다. `infra/`는 읽기만 했고 수정하지 않았다.

---

## 결론 먼저

1. **플랫폼만 바꿔서 21.3초를 없앨 수는 없다.** 이 문서의 1차 자료가 허용하는 플랫폼 기인 지연의 상한은 **0.02~0.4초(21.3초의 0.1~1.9%)** 다. 계산은 아래 "TTFT 예산"에 있다. 21.3초의 나머지 20.9초 이상은 플랫폼 밖(엔진 내부 고정 동작, 전송 계층, 측정 정의)에서 설명해야 한다.
2. **WSL2 세금은 실재하지만 디코드에 붙는다.** WSL2는 네이티브 리눅스 대비 디코드에서 약 **-20~26%**(130 vs 164 tok/s, E136), 고정 메모리 미사용 시 step당 **1.29 ms GPU 유휴**(E132)를 만든다. TTFT(첫 토큰)에는 이 비용이 거의 실리지 않는다.
3. **이 카드로는 Windows 안에서 WDDM을 벗어날 수 없다.** RTX 5060 Ti는 GeForce라 TCC 모드를 지원하지 않고(E128), WSL의 CUDA는 WDDM 모드에서만 동작한다(E126). WDDM을 제거하는 유일한 경로는 **네이티브 리눅스 듀얼부팅**이며, 전환 비용 대비 TTFT 기대 이득이 작다.
4. **먼저 재야 할 것은 플랫폼이 아니라 P-state와 step 시간이다.** `nvidia-smi --query-gpu=clocks.sm,pstate --format=csv -lms 200` 로 요청 전 30초를 기록하면, 유휴→부스트 전환 지연(문헌상 13~350 ms, E137)이 21.3초에서 차지하는 몫을 바로 확정할 수 있다.

---

## 플랫폼 비교 표

| 항목 | 현재 | 대안 | 예상 영향 | 전환비용 | 판정 |
|---|---|---|---|---|---|
| **실행 플랫폼** | Windows 11 + WSL2(Hyper-V VM) + Docker Desktop. GeForce이므로 GPU는 WDDM 모드 강제(E126, E128). GPU 연산은 VMBUS를 거쳐 호스트 커널로 직렬화(E129). | 네이티브 리눅스 듀얼부팅(WDDM·VMBUS 제거) | 디코드 **+20~26%**(130→164 tok/s, E136 기준 계산): 단일 60(CANON TP-01, 인용) 기준 72~75.6 tok/s(계산), 5동시 실측 24k 27.31(CANON TP-06) 기준 32.8~34.4 tok/s(계산). TTFT는 **-0.02~-0.4 s(-0.1~-1.9%)** — 플랫폼 기인분 상한(아래 예산) | 높음: 파티션·부트로더·리눅스 NVIDIA 드라이버·Docker 이미지 재빌드, 측정 중 Windows 사용 불가. 기존 WSL2 수치와 직접 비교 불가 | **조건부** — 21.3초 원인을 플랫폼으로 특정한 뒤에만 |
| **GPU 클럭 고정** (`nvidia-smi -lgc`) | 미적용. `infra/docker-compose.yml:22-41`에 클럭·전력 플래그 없음 | Windows 호스트에서 `nvidia-smi -lgc <max>,<max>` (Volta+ 지원, root 필요, E127). WSL 내부 실행 가능성은 **미확인** | 유휴→부스트 전환 지연 제거로 TTFT **-13~-350 ms(-0.06~-1.6%)**(E137). 단, 낮은 클럭으로 고정하면 prefill/TTFT가 급격히 악화(E134) | 낮음~중간: 관리자 권한 1회, 재부팅 시 초기화(E127). 발열·소음·상시 전력 상승 | **보조 수단**(최대 1.6%) |
| **전력 제한** (`nvidia-smi -pl`) | 미적용. 카드 TGP **180 W**(E140) | `-pl 150~160` | 디코드는 메모리 병목이라 cap이 아예 걸리지 않을 수 있음(E139: 700 W 카드에서 decode 137~300 W). 문서상 성능 손실 **최대 7%**, 전력 **최대 20%** 절감(E138). TTFT **0~-7%**(악화 방향) | 낮음: 명령 1회, 재부팅 시 초기화. 열 여유는 늘어남 | **기각** — TTFT 개선 없음, 악화 위험 |
| **드라이버 버전** | **미확인**(이번 조사에서 현재 버전을 읽지 않음) | 최신 Windows production driver(E126 권고) | **수치 없음 → 후보 아님.** E132에 드라이버 591.74, 검증 댓글에 581.86 사례가 있으나 서로 다른 GPU·드라이버의 A/B가 아니다 | 낮음(업데이트)이나 롤백 리스크 | **후보 제외(미확인)** |
| **PCIe 대역폭** | PCIe Gen5 지원(E140). 레인 수는 스펙 페이지에 미표기 → **x16/x8 미확인** | 동일 슬롯 직결 유지(이미 직결이면 해당 없음) | 모델 로드 1회성. Gen5 x16 대비 x8이어도 대역폭 50%지만 TTFT 기여 **<1%**(로드 구간은 첫 요청 전 1회, 디코드는 VRAM 내부). 21.3초의 1% = 213 ms 상한 | 낮음(슬롯 확인·이동). 리스크 거의 없음 | **기각** — TTFT 21.3초와 무관 |
| **시스템 RAM** (`.wslconfig`) | WSL2 기본 = 호스트 RAM의 **50%**, swap = Windows 메모리의 **25%**(E130) | `memory=32GB`, `swap=8GB` 등 명시 상향 | 모델·KV가 VRAM에 상주하는 동안 TTFT 변화 **0%**. 스왑 발생 시에만 악화(정량 **미확인**). 32 GB 호스트면 WSL 기본 16 GB로 7B AWQ + page cache에는 충분 | 낮음: `.wslconfig` 수정 + `wsl --shutdown`, 적용까지 약 8초(E130). 리스크: Windows 메모리 압박 | **기각(현상 유지)** — `pswpin/pswpout` 0 확인 전제 |
| **GPU 유휴 전력 상태** (P-state) | WDDM. WSL에서는 persistence mode 같은 변경 기능 미지원(E126), persistence mode 자체가 Linux 전용(E127). 요청 사이 P8로 강하 | 클럭 고정(위 행) / 요청 간 워밍 유지 / 네이티브 리눅스 + persistence mode | 유휴→P0 전환 **13~350 ms**(RTX Quadro 6000 실측, E137). TTFT **-0.06~-1.6%**. 21.3초의 최대 1.6% | 낮음(클럭 고정)~높음(듀얼부팅) | **보조** — 단독 원인 아님 |
관점: 운영, 실측, 실패
행별 관점: 실행 플랫폼(운영, 실측), GPU 클럭 고정(운영, 실패), 전력 제한(운영, 실패), 드라이버 버전(운영, 실패), PCIe 대역폭(운영, 실패), 시스템 RAM(운영, 실패), GPU 유휴 전력 상태(운영, 실측)

> 표의 "예상 영향"에서 %는 21,300 ms 또는 baseline tok/s 대비다. E136은 RTX 3090 실측이고, E137은 Turing RTX Quadro 6000 실측이다. **RTX 5060 Ti(Blackwell)로의 외삽은 미확인**이며, 방향과 자릿수만 참고해야 한다.

---

## 우리 환경 적용성

### 1. 현재 구성에서 확인된 사실 (읽기만 함)

- `infra/docker-compose.yml:14` — `vllm/vllm-openai:v0.11.0`
- `:29-34` — `--max-num-seqs ${MAX_NUM_SEQS}`, `--max-num-batched-tokens 2048`, `--gpu-memory-utilization ${GPU_MEM_UTIL}`
- `:41` — `--enforce-eager`
- `:42-44` — 모델은 named volume(`vllm-models`)에 있어 Windows 호스트 경로 I/O가 아니다.
- 클럭 고정·전력 제한·persistence 관련 설정은 compose에 **없다**.

즉 현재 스택은 "WDDM + WSL2 + Docker Desktop"의 이중 가상화 경로이고, GPU 설정을 바꾸는 수단은 컨테이너 밖(Windows 호스트)에 있다.

### 2. TTFT 예산 — 플랫폼이 21.3초를 만들 수 있는가

| 구성 요소 | 근거 있는 값 | 21.3초에 대한 기여 | 비중 |
|---|---|---|---|
| WSL2/VMBUS 제출 지연 | GPU 유휴 1.29 ms/step(E132, 기본 WSL2) | 24k를 2048 chunk로 12 step 처리 시 12 × 1.29 = **15 ms** | 0.07% |
| GPU P-state 상승 | 13~350 ms(E137, 다른 GPU) | **13~350 ms** | 0.06~1.6% |
| WDDM 드라이버 모델 | E127은 "TCC가 더 빠르다"만 말하고 절대값 없음 | **미확인** | — |
| WSL2 디코드 세금 | -20~26%(E136) | 첫 토큰 **이후** 비용. TTFT 기여 0% | 0% |
| **합계 상한** | | **약 0.02~0.4초** | **0.1~1.9%** |

step당 제출 비용을 2배로 잡아도(2.6 ms/step) 12 step = 31 ms다. **21.3초를 플랫폼 기인분으로 설명하려면 step당 1.7초 이상이 필요**한데(21,300/12), 어떤 1차 자료도 그런 값을 보고하지 않는다. 따라서 W08의 판정은 "플랫폼은 21.3초의 원인이 아니다" 쪽으로 강하게 기운다.

### 3. WDDM이 커널 제출 지연을 만든다는 근거 — 그리고 반대 근거

**찬성 근거(1차):**
- NVIDIA 공식 매뉴얼: *"The TCC driver model is optimized for compute applications i.e. kernel launch times will be quicker with TCC. The WDDM driver model is designed for graphics applications and is not recommended for compute applications."* (E127)
- NVIDIA 공식 기술 블로그: *"On WSL2, all the GPU operations are serialized through VMBUS and sent to the host kernel interface."* (E129) 같은 글에서 소형 커널이 많은 Myocyte가 초기 WSL2에서 *"up to 10 times slower"* 였고, 런치 지연이 병목이라고 명시한다.

**반대·한계 근거(1차):**
- 같은 NVIDIA 글: 긴 커널(Blender)은 네이티브와 **1% 이내**, 최악 조건(GenomeWorks)도 네이티브의 **90% 이상**. 즉 지연은 "커널 1회 실행시간이 런치 지연과 비슷할 때"만 드러난다(E129). vLLM 디코드는 CUDA graph로 제출 횟수가 적어 이 조건에 가깝지 않다.
- 같은 글: submit 호출을 비동기로 바꾼 뒤 *"the launch latency is now comparable to native Windows"* (E129). 즉 WDDM이라도 제출 자체는 이미 네이티브 Windows 수준이다.
- 실측 반례: 네이티브 Windows가 WSL2보다 **느렸다** — 66.0 vs 76.2 tok/s, 웜 부팅은 4.4배 길었다(E136). "WSL을 벗어나 네이티브 Windows로 가면 빨라진다"는 가설은 이 자료에서 반증된다.
- 실측 반례: RTX 3090 + WSL2 + 250 W에서 `meanTTFT=221.73 ms`(C1), C8에서도 1,074.77 ms(E135). WSL2가 구조적으로 초 단위 TTFT를 만든다면 나올 수 없는 값이다.

**정리:** WDDM/WSL2는 "작은 커널을 초당 수천 번 제출하는" 워크로드에서 두 자릿수 배까지 느려질 수 있다. 그러나 우리 증상은 (a) 유휴 90초 이상 뒤 콜드 성분 약 21.3초(CANON L-07)와 길이 비례 prefill 0.4 ms/토큰(CANON TP-04)으로 설명되고, (b) 동시성 1과 5의 TTFT는 같은 조건에서 직접 비교된 적이 없으며(단일 2k TTFT 미측정), (c) 5동시 처리량 비교는 단일 60이 문서 표기라 정의가 맞지 않는다. 플랫폼 기인분 상한은 0.02~0.4초(전체의 0.1~1.9%)다. **W08은 21.3초의 주 원인 후보에서 플랫폼을 후순위로 내린다.**

### 4. 플랫폼 전환의 실제 기대값

- 단일 스트림 60 tok/s(CANON TP-01, 인용) → **72~75.6 tok/s**(+20~26%, E136 외삽·계산)
- 5동시 24k 실측 27.31 tok/s(CANON TP-06) → **32.8~34.4 tok/s**(+20~26%, 계산). 문서의 59.2 기준 계산은 미측정값이라 쓰지 않는다
- 5동시 2k 실측 28.89 tok/s(CANON TP-07) → **34.7~36.4 tok/s**(+20~26%, 계산)
- TTFT 21,300 → **20,950~21,280 ms**(-0.1~-1.6%, 계산)

즉 듀얼부팅의 값은 "TTFT 21.3초"가 아니라 "디코드 20%대"다. 21.3초를 먼저 고치고 나서, 그다음 단계의 최적화로 보는 순서가 맞다.

### 5. 지금 바로 확인할 3가지 (플랫폼 가설의 판별)

1. **P-state 기록** — 요청 30초 전부터 `nvidia-smi --query-gpu=clocks.sm,pstate,power.draw --format=csv -lms 200 > %TEMP%\clk.csv`. 요청 시점에 P8→P0 상승 구간이 350 ms를 넘으면 E137 상한을 넘는 것이므로 플랫폼 가설이 부활한다.
2. **WSL 커널·드라이버 버전** — `wsl --version`, `nvidia-smi`(WSL 안에서는 `/usr/lib/wsl/lib/nvidia-smi`, E126). 현재 값이 **미확인**이므로 표의 "드라이버 버전" 행은 이 확인 전까지 후보가 아니다.
3. **HAGS(하드웨어 가속 GPU 스케줄링)** — NVIDIA는 WSL2에서 이 모드를 켜라고 권고한다(E129). 켜짐/꺼짐은 Windows 설정에서 확인 가능하며, 꺼져 있으면 제출 경로가 패킷 스케줄링으로 떨어진다. 정량 효과는 **미확인**.

---

## 실패·역효과

| 시도 | 실패·역효과 | 근거 |
|---|---|---|
| **클럭을 최대로 고정** | 180 W 카드(E140)에서 상시 부스트는 발열·소음·전력이 늘고, 열 한계에서 오히려 클럭이 흔들려 측정 분산이 커진다. 재부팅하면 설정이 사라져 재현성이 깨진다. | E140, E127 |
| **클럭을 낮게 고정** | prefill/TTFT가 급격히 악화된다. TTFT는 저클럭에서 "dramatically" 나빠지다 중간 대역에서 평평해진다. | E134 |
| **전력 제한으로 TTFT 개선 기대** | 디코드는 메모리 병목이라 cap이 걸리지 않을 수 있고(700 W 카드에서 137~300 W), 걸려도 성능 손실만 남는다. TTFT 개선 근거는 없다. | E139, E138 |
| **"WSL 탈출 = 네이티브 Windows"** | 네이티브 Windows가 WSL2보다 느린 실측이 있다(66.0 vs 76.2 tok/s). WDDM은 그대로다. | E136 |
| **WSL2 pinned memory 켜기** | 한 리뷰에서는 throughput 비용 <2%가 측정됐다(E132 인용). 이득은 디코드 12~15% 수준이고 TTFT와 무관하다. | E132, E131 |
| **`.wslconfig memory` 상향** | Windows 쪽 메모리를 빼앗아 브라우저·IDE가 스왑에 걸릴 수 있다. 적용에 `wsl --shutdown`과 약 8초 대기가 필요하고, 그 사이 측정이 끊긴다. | E130 |
| **듀얼부팅** | 파티션·부트로더·리눅스 드라이버·이미지 재빌드 비용이 크고, 기존 21.3초 baseline과 직접 비교가 불가능해진다. 무엇보다 TTFT 기대 이득이 0.4초 이하다. | E136, E137 계산 |

**가장 큰 역효과는 "플랫폼을 바꿨는데 21.3초가 그대로"인 경우다.** 그때는 이미 측정 환경이 달라져 원인 추적이 처음부터 다시 시작된다. 따라서 플랫폼 전환은 W02의 H01(엔진 내부 vs 외부 분리)과 H03(스트리밍 TTFT 측정 정의) 결과가 나온 뒤에만 실행해야 한다.

---

## 출처

접근일은 모두 2026-11-28. 인용문은 원문 그대로다. 게시일이 페이지에 없으면 `미표기`로 적었다.

| 번호 | 유형 | 제목 | 저자/소유자 | 게시일 또는 commit | 접근일 | URL | 인용문 1줄 |
|---|---|---|---|---|---|---|---|
| E126 | 공식 문서 | CUDA on WSL User Guide (v13.5) | NVIDIA Corporation | 2026-11-02 (last updated) | 2026-11-28 | https://docs.nvidia.com/cuda/wsl-user-guide/index.html | "GPU acceleration in WSL is available on NVIDIA GeForce and NVIDIA RTX GPUs running in WDDM mode." |
| E127 | 공식 문서 | nvidia-smi — NVIDIA System Management Interface program | NVIDIA Corporation | 미표기 | 2026-11-28 | https://docs.nvidia.com/deploy/nvidia-smi/index.html | "The WDDM driver model is designed for graphics applications and is not recommended for compute applications." |
| E128 | 공식 문서 | CUDA Installation Guide for Microsoft Windows | NVIDIA Corporation | 미표기 | 2026-11-28 | https://docs.nvidia.com/cuda/cuda-installation-guide-microsoft-windows/index.html | "NVIDIA GeForce GPUs (excluding GeForce GTX Titan GPUs) do not support TCC mode." |
| E129 | 공식 기술 블로그 | Leveling up CUDA Performance on WSL2 with New Enhancements | Raphael Boissel, Arthy Sundaram (NVIDIA) | 2021-08-10 | 2026-11-28 | https://developer.nvidia.com/blog/leveling-up-cuda-performance-on-wsl2-with-new-enhancements/ | "On WSL2, all the GPU operations are serialized through VMBUS and sent to the host kernel interface." |
| E130 | 공식 문서 | Advanced settings configuration in WSL | Microsoft | 2026-10-16 (ms.date) | 2026-11-28 | https://learn.microsoft.com/en-us/windows/wsl/wsl-config | "50% of total memory on Windows" |
| E131 | 공식 문서 | Environment Variables — vLLM | vLLM project | 미표기 (latest) | 2026-11-28 | https://docs.vllm.ai/en/latest/configuration/env_vars/ | "On WSL2 with a compatible kernel (>= 4.19.121), pinned memory is supported but disabled by default due to a small performance regression." |
| E132 | GitHub issue | [Performance]: WSL2: `VLLM_WSL2_ENABLE_PIN_MEMORY=1` makes the default V2 runner ~12% faster per decode step (#58849) | joynerwk03 (vllm-project/vllm) | 2026-09-26 | 2026-11-28 | https://github.com/vllm-project/vllm/issues/58849 | "Batch-1 decode, Qwen3-8B-AWQ: 8.7-9.0 → 7.7-7.8 ms per token (−12%)" |
| E133 | GitHub PR (merged) | [Bug Fix] Allow pinned memory for WSL2 (#41496) | thisisjimmyfb (vllm-project/vllm) | merge 8bf374955fc9450da016dc9409fe48c237e30c55 | 2026-11-28 | https://github.com/vllm-project/vllm/pull/41496 | "This change enables the use of pinned memory for WSL2, and warnings have been added to inform of the restrictions with pinned memory in WSL2." |
| E134 | arXiv (benchmark) | GreenLLM: SLO-Aware Dynamic Frequency Scaling for Energy-Efficient LLM Serving | Qunyou Liu, Darong Huang, Marina Zapater, David Atienza | 2025-08-22 | 2026-11-28 | https://arxiv.org/abs/2508.16449 | "performance improves dramatically from low to mid-range frequencies, then flattens at higher frequencies" |
| E135 | GitHub issue (field benchmark) | RTX 3090 / Windows 11 WSL2 — vLLM 0.31.0 benchmark (#324) | Lazandrey (syv-ai/HyperQwen) | 2026-10-14 | 2026-11-28 | https://github.com/syv-ai/HyperQwen/issues/324 | "meanTTFT=221.73 ms" |
| E136 | GitHub repo (benchmark) | qwen38-27b-rtx3090 — WSL2 vs bare-metal comparison | srhardy | 미표기 | 2026-11-28 | https://github.com/srhardy/qwen38-27b-rtx3090 | "The WSL2 column's ~20% deficit is a WSL2 tax, not a Windows tax" |
| E137 | arXiv (benchmark) | Methodology for GPU Frequency Switching Latency Measurement | Daniel Velicka, Ondrej Vysocky, Lubomir Riha | 2025-02-27 | 2026-11-28 | https://arxiv.org/abs/2502.20075 | "significant switching latency differences across them." |
| E138 | arXiv (benchmark) | POLCA: Power Oversubscription in LLM Cloud Providers | Esha Choukse et al. | 2023-08-24 | 2026-11-28 | https://arxiv.org/abs/2308.12908 | "significant power (up to 20%) can be reclaimed for minimal performance loss (maximum up to 7%)" |
| E139 | arXiv (benchmark) | The Illusion of Power Capping in LLM Decode: A Phase-Aware Energy Characterisation Across Attention Architectures | Bole Ma, Ayesha Afzal, Jan Eitzinger, Gerhard Wellein | 2026-05-12 | 2026-11-28 | https://arxiv.org/abs/2605.11999 | "decode draws only 137--300 W on a 700 W GPU; no cap ever triggers" |
| E140 | 공식 스펙 | GeForce RTX 5060 Family — Specifications | NVIDIA Corporation | 미표기 | 2026-11-28 | https://www.nvidia.com/en-us/geforce/graphics-cards/50-series/rtx-5060-family/ | "Total Graphics Power (W) 180" / "PCI Express Gen 5 Yes" |

### 미확인 목록 (수치를 만들지 않았다)

- 현재 WSL 커널 버전, Windows NVIDIA 드라이버 버전, HAGS 설정 상태.
- RTX 5060 Ti의 PCIe **레인 수**(스펙 페이지에 `PCI Express Gen 5 = Yes`만 있고 x16/x8 표기가 없음).
- WSL 내부에서 `nvidia-smi -lgc` / `-pl` 이 실제로 먹는지. E126은 persistence mode 등 "변경 기능"이 WSL에서 미지원이라고만 적고 클럭 고정은 명시하지 않는다.
- Windows 11 WDDM에서 GeForce 카드의 `-lgc` 실제 동작. NVML은 Volta+ 지원(E127)이라고 하지만, Windows GeForce 제한에 대한 1차 A/B 자료를 찾지 못했다.
- Blackwell(5060 Ti)에서의 P-state 전환 지연. E137은 Turing RTX Quadro 6000, A100, GH200 측정이다.
- 드라이버 버전 간 성능 차이의 정량값.

---

## 정정 이력

| 날짜 | 이전값 → 새값 | 근거 |
|---|---|---|
| 2026-11-28 | baseline 라벨: 60=TP-01(인용), 59.2=TP-08(미측정), 24k=TP-06(27.31 실측). 구 29.6~34.9는 V11 문서 기재값 | CANON §1 |
| 2026-11-28 | "길이 독립·동시성 무관 21.3초 주장" → "콜드(L-07)+길이 비례 prefill(TP-04), 동시성 1과 5 TTFT 직접 비교 미확인" | CANON L-07·TP-04·L-03 |
| 2026-11-28 | 플랫폼 전환 기대값 "59.2→71.0~74.6 / 29.6~34.9→35.5~44.0" → "24k 27.31→32.8~34.4 / 2k 28.89→34.7~36.4" | CANON TP-06·TP-07 |
