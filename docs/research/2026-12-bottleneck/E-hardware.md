# E-hardware — sm_120 FP4/FP8·WSL2·TP=2·GPU 업그레이드 옵션

- 작성: 2026-12-02 (task w5, wave 1)
- 기준: RTX 5060 Ti 16GB(sm_120), vLLM **v0.11.0**, 5동시·32k.
- 실행 금지: GPU 질의·드라이버 설치·서버 기동·벤치마크·프로파일링 **0건**. NVIDIA 1차 문서와 기존 리서치만 읽었다.
- 출처 표기: `[S-H#]`=하드웨어 스냅샷(`sources/external/hardware/`), `[S-P#]`=논문, `[파일:줄]`=기존 리서치. 인용은 25단어 이내.

## 1. 질문

RTX 5060 Ti 16GB(sm_120)에서 **FP4/FP8은 하드웨어적으로 무엇이 가능하고, 소프트웨어적으로 무엇이 확인됐는가?** WSL2는 어떤 제약을 만드는가? TP=2(tensor parallel 2)는 무엇을 요구하는가? 16GB 한계를 넘기 위한 **GPU 업그레이드 옵션**은 무엇인가?

## 2. 방법

1. NVIDIA 공식 문서/제품 페이지를 1차 출처로 읽었다: RTX 5060 family, CUDA GPU compute capability 표, CUDA on WSL 가이드, CUDA release notes, NVFP4 블로그 [S-H01~S-H05].
2. 업그레이드 후보는 NVIDIA RTX 5090/RTX 6000 Ada 공식 페이지·데이터시트로 확인했다 [S-H08].
3. TP=2는 vLLM v0.11.0 `engine_args` 와 stable `parallelism_scaling` 문서를 함께 읽고, stable 은 delta 로 표기했다 [S-H06, S-H07]. v0.11.0 `distributed_serving.html` 은 404 였다.
4. FP8 형식은 원 논문 [S-P11], vLLM 0.11.0 지원 범위는 기존 `D-quant.md` 확인 결과를 재인용했다 [D-quant:29,34].
5. 실행·측정은 하지 않았다. 따라서 "가능/불가"는 **문서 근거**이고, "빠르다/느리다"는 주장하지 않는다.

## 3. 근거

### 3-1. sm_120 FP4/FP8 사양

**하드웨어 사실**

- RTX 5060 Ti 는 compute capability **12.0** 행에 포함된다. 같은 행에 RTX 5090/5080/5070/5060/5050 이 있다 [S-H02].
- RTX 5060 Ti: CUDA 코어 4608(16GB) / 3840(8GB), 5th Generation Tensor Cores, 759 AI TOPS(16GB) / 614 AI TOPS(8GB), 16GB/8GB GDDR7, 128-bit [S-H01].
- 제품 페이지에 "Max AI performance with FP4" 문구가 있다 [S-H01]. 이는 마케팅 문구이지 커널 지원 보장이 아니다.
- NVFP4 형식: 4bit E2M1(1 sign, 2 exponent, 1 mantissa) + 16값당 E4M3 스케일 + 텐서당 FP32 스케일 [S-H05].
- NVFP4 주장: FP8 대비 "1% or less accuracy degradation", 메모리는 FP16 대비 "approximately 3.5x", FP8 대비 "approximately 1.8x" [S-H05].
- FP8 형식: E4M3(4-bit exponent, 3-bit mantissa)와 E5M2(5-bit exponent, 2-bit mantissa) [S-P11].

**소프트웨어 사실 (중요)**

- vLLM 0.11.0 FP8 문서는 "compute capability > 8.9 (Ada, Hopper)"만 열거하고 sm_120 을 넣지 않는다 [D-quant:29,34].
- vLLM 0.11.0 문서에는 NVFP4 페이지가 없다. main 에 NVFP4 경로가 있다는 것이 delta 다 [D-quant:30,63].
- AWQ 는 동일 카드에서 실증됐다 [JOURNAL:370]. 즉 "sm_120에서 아무 양자화도 안 된다"가 아니다.

| 항목 | 값/판정 | 출처 |
|---|---|---|
| compute capability | 12.0 (sm_120) | [S-H02] |
| Tensor Core 세대 | 5th Generation | [S-H01] |
| AI TOPS (16GB) | 759 | [S-H01] |
| VRAM | 16GB / 8GB GDDR7, 128-bit | [S-H01] |
| FP4 하드웨어 | 50 시리즈 Blackwell, 제품 페이지 FP4 문구 | [S-H01] |
| FP8 형식 | E4M3 / E5M2 | [S-P11] |
| NVFP4 형식 | E2M1 + E4M3 per-16 + FP32 per-tensor | [S-H05] |
| vLLM 0.11.0 FP8 sm_120 | **미열거(미확인)** | [D-quant:29,34] |
| vLLM 0.11.0 NVFP4 | **문서 없음** (main delta) | [D-quant:30,63] |

**판정:** 하드웨어에는 FP4/FP8 Tensor Core 경로가 있다. 그러나 **vLLM 0.11.0 + sm_120 조합의 FP8/NVFP4 소프트웨어 경로는 이 스냅샷에서 확인되지 않았다.** "FP4 지원"과 "vLLM에서 NVFP4가 돈다"는 같은 말이 아니다.

### 3-2. WSL2 제약

- CUDA 지원은 **WSL 2 이상** 필요, WSL 1 은 GPU 가속 불가 [S-H03].
- GPU 가속은 **WDDM 모드의 GeForce/RTX** 만. TCC 모드 RTX 와 데이터센터 GPU 는 불가 [S-H03].
- CUDA Toolkit 13.x 는 Turing 이후 아키텍처 지원, Windows 11 또는 Windows 10 21H2 이상 권장 [S-H03].
- **Unified Memory 전체 기능 미지원**: "Full Unified Memory features are not available" [S-H03].
- **Pinned system memory 제한**: 일부 딥러닝 학습 워크로드가 한계를 넘을 수 있다 [S-H03].
- root/bare metal 에서 `nvidia-smi` 경로가 다르다: `/usr/lib/wsl/lib/nvidia-smi` 또는 PATH 추가 [S-H03].
- WSL 안에 Linux GPU 드라이버(`cuda-drivers`, `nvidia-open`)를 설치하면 안 된다 [S-H03].
- CUDA 12.8 GA / 12.8 Update 1 / 12.9 GA 가 release notes 에 있다 [S-H04].
- compute capability 12.0/12.1 관련 known issue 가 있다: strided batched GEMM out-of-bounds read, GEMV-like 오답 가능 [S-H04].
- "FP8 matmuls potentially failing to launch on multi-device Blackwell GeForce systems" 이슈와 "run a separate process per device" 회피책이 있다 [S-H04].

**우리 환경에 대한 의미(추정 포함):**

- 5동시·32k 서빙은 VRAM 이 1차 병목이지만, WSL2 에서는 **pinned memory 제한**이 CPU offload/핀 버퍼 경로에서 추가 변수가 된다 [S-H03]. 이 카드에서의 실제 영향은 측정하지 않았다(추정).
- Unified Memory 가 없으므로 VRAM 초과분을 자동으로 넘기는 전략은 WSL2 에서 기대할 수 없다 [S-H03].
- 멀티 GPU(TP=2)에서 Blackwell GeForce 의 FP8 matmul 이슈가 보고됐다 [S-H04]. 2장 구성 시 회피책(장치별 프로세스)을 검토해야 한다.

### 3-3. TP=2 요구사항

- vLLM v0.11.0: `--tensor-parallel-size` 는 "Number of tensor parallel groups", 기본값 1 [S-H06].
- 단일 노드에서 `pipeline_parallel_size × tensor_parallel_size ≤ 사용 가능 GPU 수` 이면 `mp` backend 를 쓴다 [S-H06].
- TP 구현은 "Megatron-LM's tensor parallel algorithm" 이다 [S-H07].
- stable 문서는 "if the GPUs on the node do not have NVLINK interconnect ... leverage pipeline parallelism instead of tensor parallelism" 이라고 적는다 [S-H07]. **stable 은 v0.11.0 이후 문서이므로 delta 로만 적용한다.**
- RTX 5060 Ti 는 NVLink 가 **No** 다 [S-H01]. RTX 5090 도 No, RTX 6000 Ada 도 No 다 [S-H08].

| 요구사항 | 내용 | 근거 |
|---|---|---|
| GPU 수 | TP=2 는 GPU 2장 전제 | [S-H06] |
| 동일 환경 | 같은 모델·같은 소프트웨어 스택이 필요(단일 노드 mp) | [S-H06] |
| 인터커넥트 | RTX 5060 Ti/5090/6000 Ada 모두 NVLink 없음 → PCIe 통신 | [S-H01], [S-H08] |
| vLLM 설정 | `--tensor-parallel-size 2` | [S-H06] |
| 대안 | NVLink 없으면 PP 권장(stable delta) | [S-H07] |
| 전력 | 5090 은 1000W PSU 권장, 6000 Ada 는 300W | [S-H08] |
| 슬롯 | GPU 2장 = 물리 슬롯 2개 필요(일반 요구, 이 스냅샷에서 슬롯 수 미확인) | 추정 |

**판정:** TP=2 는 "GPU 2장에 텐서를 나누는" 설정이지 "공짜 2배"가 아니다. NVLink 가 없으므로 PCIe 통신 비용이 붙고, vLLM stable 문서는 그 경우 PP 를 권한다 [S-H07]. 우리 카드의 TP=2 실측은 0건이다.

### 3-4. GPU 업그레이드 옵션

| 옵션 | VRAM | NVLink | 세대/CC | 전력·인터페이스 | 장점 | 단점 | 출처 |
|---|---|---|---|---|---|---|---|
| **현 구성 유지** 1× RTX 5060 Ti 16GB | 16GB | No | Blackwell / 12.0 | 300W급 커넥터 | 추가 비용 0, 기존 AWQ 구성 검증됨 [JOURNAL:370] | 5×32k + 8-bit 은 17.52GB 로 예산 초과 [D-quant:44] | [S-H01] |
| **2× RTX 5060 Ti 16GB (TP=2)** | 32GB 총합(추정) | No | Blackwell / 12.0 | 2슬롯, PCIe | 단일 GPU보다 총 VRAM 증가 | PCIe 통신, TP 복잡도, 전력·슬롯 2배 | [S-H01], [S-H06] |
| **1× RTX 5090 32GB** | 32GB | No | Blackwell / 12.0 | 575W, 1000W PSU 권장 | 단일 GPU, TP 불필요, 512-bit 1.792TB/s | 전력·발열, sm_120 소프트웨어 공백은 동일 | [S-H08] |
| **1× RTX 6000 Ada 48GB** | 48GB GDDR6 ECC | No | Ada / 8.9 | 300W, PCIe Gen4 x16 | 최대 VRAM, ECC, 단일 GPU | sm_120 아님(FP4 세대 아님), 가격 미확인 | [S-H08] |

- 메모리 산수: 5×32k KV 8.81 GiB [JOURNAL:153] + AWQ 가중치 ≈5.45GB [D-quant:41] = ≈14.26GB [D-quant:42]. 16GB 의 0.90 util 예산 14.4GB에 간신히 들어간다.
- 32GB/48GB 로 가면 이 상한이 사라진다. 그러나 **처리량·TTFT 가 좋아진다는 근거는 이 스냅샷에 없다.** 용량 상한만 완화된다.
- 8-bit 가중치 17.52GB [D-quant:44]는 32GB 에 산술적으로 들어간다. 다만 sm_120 FP8 커널은 미확인이다 [D-quant:29,34]. RTX 6000 Ada 는 Ada(8.9)라 vLLM FP8 문서의 "Ada" 범위에 해당하지만, 우리가 원하는 sm_120 FP4 와는 다른 세대다.

## 4. 우리 환경 적용

| 상황 | 권고 | 근거 |
|---|---|---|
| 지금 당장 | **하드웨어 변경 없음.** 5060 Ti 16GB + AWQ 유지 | [JOURNAL:370], [D-quant:42] |
| WSL2에서 이상 동작 | VRAM 탓으로 단정하기 전에 pinned memory/Unified Memory 제약을 확인 | [S-H03] |
| 단일 GPU로 VRAM 확장 | **RTX 5090 32GB**가 가장 단순(TP 불필요). 단 sm_120 소프트웨어 공백은 그대로 | [S-H08], [D-quant:29,34] |
| 최대 VRAM | **RTX 6000 Ada 48GB**. 단 Ada 세대라 sm_120 FP4 목표와 다름 | [S-H08] |
| 2장으로 확장 | 2×5060 Ti TP=2 는 슬롯 2개와 PCIe 통신을 감수할 때만. vLLM stable 은 NVLink 없으면 PP 권장 | [S-H06], [S-H07] |
| FP4/NVFP4 계획 | vLLM 0.11.0 문서에 경로 없음 → **계획에 넣지 않는다** | [D-quant:30,63] |

- **즉시 결정: 구매 없음.** 먼저 (a) WSL2 pinned memory, (b) sm_120 FP8/NVFP4 커널 지원을 확인해야 한다.
- 업그레이드의 목적이 "5×32k 유지"라면 16GB→32GB 단일 GPU가 가장 작은 변경이다. 목적이 "더 많은 동시 세션"이라면 처리량 근거가 없으므로 구매 전 측정이 필요하다(이 Task 범위 밖).

## 5. 한계

1. **벤더 스펙은 실측이 아니다.** AI TOPS/FP4 문구는 마케팅 수치다.
2. **WSL 문서는 "CUDA on WSL 13.5"** 기준이다. 우리가 쓸 CUDA 버전과 다를 수 있다.
3. **TP=2 성능을 측정하지 않았다.** PCIe 대역폭·통신 오버헤드 수치가 없다.
4. **가격을 주장하지 않는다.** 이 스냅샷에 가격 근거가 없다.
5. **RTX 5060 Ti TGP 를 캡처하지 않았다.** 전원 커넥터 요구만 확인했다.
6. **L40S/H100 등 데이터센터 옵션은 fetch하지 않았다.** 표에 없다고 후보가 없다는 뜻은 아니다.
7. **CC 12.0의 최소 CUDA 버전을 단정하지 않았다.** CUDA 12.8 GA 존재만 확인했다 [S-H04].

## 6. 반증

**반증 1: "FP4 지원이면 vLLM에서 NVFP4가 바로 된다."**
- 아니다. 제품 페이지의 FP4 문구 [S-H01]와 vLLM 0.11.0 문서의 NVFP4 부재 [D-quant:30,63]는 별개다. 하드웨어 형식과 소프트웨어 경로를 혼동하면 안 된다.

**반증 2: "TP=2면 처리량이 2배다."**
- 아니다. RTX 5060 Ti 는 NVLink 가 없고 [S-H01], TP 는 PCIe 통신을 쓴다. vLLM stable 문서는 NVLink 가 없으면 PP 를 권한다 [S-H07]. 2배 근거는 이 스냅샷에 없다.

**반증 3: "WSL2는 Linux와 같다."**
- 아니다. Unified Memory 전체 기능이 없고 [S-H03], pinned memory 가 제한되며 [S-H03], WDDM 모드만 GPU 가속된다 [S-H03].

**반증 4: "RTX 5090 32GB면 5×32k + 8-bit 이 무조건 된다."**
- 메모리 산수는 통과한다(17.52GB < 32GB) [D-quant:44]. 그러나 RTX 5090 도 sm_120 이고 vLLM 0.11.0 FP8 문서는 sm_120 을 열거하지 않는다 [D-quant:29,34]. **용량은 통과, 소프트웨어 경로는 미확인**이다.

**반증 5: "RTX 6000 Ada 48GB면 sm_120 FP4를 쓸 수 있다."**
- 아니다. RTX 6000 Ada 는 Ada(8.9) 세대다 [S-H08]. sm_120 은 50 시리즈(12.0)다 [S-H02].

## 7. 결정 영향

1. **지금은 하드웨어를 바꾸지 않는다.** 16GB + AWQ 구성이 이미 5×32k 에 들어간다 [D-quant:42].
2. **WSL2 제약을 먼저 확인한다.** pinned memory/Unified Memory 때문에 생기는 문제를 VRAM 부족으로 오진하지 않는다 [S-H03].
3. **다음 단일 GPU 후보는 RTX 5090 32GB.** TP 없이 VRAM 상한을 올리는 가장 작은 변경이다 [S-H08]. 단 sm_120 FP8/NVFP4 소프트웨어 공백은 해결되지 않는다.
4. **48GB가 필요하면 RTX 6000 Ada.** 단 Ada 세대이므로 sm_120 FP4 목표와는 다르다 [S-H08].
5. **2×5060 Ti TP=2 는 보류.** 슬롯 2개·PCIe 통신·전력 2배를 감수할 근거(처리량 이득)가 아직 없다 [S-H06, S-H07].
6. **FP4/NVFP4를 구매 근거로 쓰지 않는다.** vLLM 0.11.0 경로가 없다 [D-quant:30,63]. 경로가 확인되면 재평가한다.
