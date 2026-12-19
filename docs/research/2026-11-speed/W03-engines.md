# W03 — vLLM 대체 후보 엔진 7종 비교

- 작성일: 2026-11-28
- 대상: SGLang, TensorRT-LLM, llama.cpp(CUDA), ExLlamaV2, MLC-LLM, LMDeploy, TGI
- 우리 조건: vLLM 0.11.0 / Qwen/Qwen2.5-7B-Instruct-AWQ / 32k ctx / 5 slots / RTX 5060 Ti 16GB / Windows 11 + WSL2 / GPU_MEM_UTIL 0.90
- 우리 baseline: TTFT 21,300 ms(실측, CANON L-06), 단일 스트림 약 60 tok/s(인용, CANON TP-01), 5동시 합산 59.2 tok/s(미측정, CANON TP-08), 5동시 24k 합산 27.31 tok/s(실측, CANON TP-06)·2k 28.89(CANON TP-07). 구 29.6~34.9는 V11 문서 기재값
- 근거 번호: E046~E060 (15건). 1차 자료만 사용(GitHub repo/release/issue, 공식 문서). 접근일 전부 2026-11-28.

## 결론 먼저

**7종 중 우리 조건(16GB 단일 카드·WSL2·AWQ 체크포인트 그대로 사용)에서 vLLM을 즉시 대체할 수 있는 엔진은 없다.** 가장 근접한 둘은 **llama.cpp(CUDA)** 와 **LMDeploy**이고, 둘 다 "그대로 갈아끼우기"가 아니라 전제 조건이 붙는다.

- **llama.cpp**: 우리와 **동일한 GPU(RTX 5060 Ti 16GB, sm_120)** 에서의 1차 벤치 수치가 유일하게 존재한다(E052). 창(aggregate) 처리량이 우리 baseline의 **2.16배**(127.8 tok/s vs 59.2 tok/s)다. 단, **AWQ를 읽지 못한다**(GGUF 전용) → Qwen2.5-7B-AWQ를 GGUF로 재양자화해야 하고, 그 순간 "같은 모델" 비교가 아니게 된다.
- **LMDeploy**: AWQ W4A16을 1급으로 지원하고(E059), 공식 주장 **vLLM 대비 요청 처리량 최대 1.8배**(E059)다. 단 **TurboMind 문서의 지원 GPU 목록에 sm_120이 없고**(Ada까지만), RTX 50 계열은 "cu128 사전빌드 휠" 문구로만 커버된다(E059). Windows는 tp=1 경로뿐이다.
- 나머지 5종은 **구조적 탈락**이다: TensorRT-LLM은 Windows/WSL 지원이 v0.18.0에서 폐기(E049), ExLlamaV2는 저장소 아카이브(2025-07-13, E053/E054) + AWQ 미지원, MLC-LLM은 Windows에서 Vulkan만 가능(E056) + 안정 릴리스 17개월 간격(E055), TGI는 저장소 아카이브(2026-03-21, E060), SGLang은 Linux/CUDA 13 전제(E047)에 WSL2 절차 문서가 없다.

**더 중요한 발견은 엔진 교체가 우리 병목을 건드리지 않는다는 점이다.** 우리 baseline에서 5동시 합산이 단일 스트림의 0.99배(59.2/60)다. 즉 지금 손실은 "배칭 효율"이 아니라 **prefill과 KV 대역폭**에 있다. 어떤 후보도 24k 프롬프트에서 TTFT 2초를 1차 자료로 입증하지 못했다.

---

## 엔진 비교 표

| 엔진 | 버전 | WSL2 | 16GB | AWQ | 동시성 | 벤치 수치 | 판정 |
|---|---|---|---|---|---|---|---|
| **SGLang** | v0.5.23 (2026-11-02, E046) | △ Linux/CUDA 13 전제, WSL2 절차 문서 없음 (E047) | △ 16GB 카드용 Paged Experts 있음(단 MoE 전용) (E046) | ○ `awq`, `awq_marlin` 둘 다 Yes (E048) | continuous batching + RadixAttention(동적, 슬롯 개념 없음) | 16GB 카드에서 CPU offload 대비 **12x~30x**(MoE 단일 스트림, E046) | **조건부 3순위** — dense 7B에서 이득 근거 없음 |
| **TensorRT-LLM** | v1.3.0 (2026-11-20, E050); 1.4 문서 공개 | ✗ v0.17.0이 Windows/WSL 마지막, v0.18.0 폐기 (E049) | ✗ 16GB 소비자 카드 벤치 없음(최소 RTX 6000 Pro) (E049) | ○ W4A16 AWQ(AutoAWQ Qwen 포함) (E049, E050) | in-flight batching + KV cache manager V2 | Qwen3-30B-A3B 1×RTX 6000 Pro Blackwell: **9,938 output tok/s/GPU**(1000/1000) (E049) | **탈락** — 플랫폼 폐기 + 16GB 근거 0 |
| **llama.cpp (CUDA)** | v1.0.0 (2026-11-13) / nightly b12821 (2026-11-28) (E051) | ○ Linux 컨테이너 경로, Windows 네이티브 CUDA 바이너리 별도 제공 (E051) | ○ **동일 GPU 16GB 실측 존재** (E052) | ✗ GGUF 전용 — AWQ safetensors 로더 없음 (E051) | `-np` 슬롯 + continuous batching, `-c`를 슬롯이 분할 | RTX 5060 Ti 16GB: **47.9 t/s**(np=1,c=262144) / np=8,c=32768에서 **127.8 t/s** 합산 (E052) | **채택 후보 1순위** — 단 GGUF 재양자화 전제 |
| **ExLlamaV2** | v0.3.2 (2025-07-13) — **아카이브** (E053, E054) | ○ win_amd64 휠 존재(129 MB, cp310~cp312) (E054) | △ 4090/3090Ti 기준 수치만, 16GB·sm_120 검증 없음 (E053) | ✗ EXL2·GPTQ 전용, AWQ 미지원 (E053) | continuous dynamic batching + page 캐시(TabbyAPI 경유) | Llama 7B GPTQ: **205 t/s**(RTX 4090) / 181 t/s(3090Ti) (E053) | **탈락** — 아카이브 + AWQ ✗ |
| **MLC-LLM** | v0.20.0 (2026-07-07, E055) | △ Linux CUDA 경로만, WSL2 절차 문서 없음 (E056) | △ 벤치가 4090·2023년 기준 (E057) | △ `q4f16_awq` 변환 경로만 (E056) | MLCEngine OpenAI 호환 REST(연속 배칭 명시 문구 미확인) | Llama2-7B 4bit RTX 4090: **204.8 tok/s** (E057) | **탈락** — Windows CUDA 없음 + 릴리스 정체 |
| **LMDeploy** | v0.18.0 (2026-09-28, E058) | △ Windows 네이티브 tp=1 존재, WSL2는 동일 경로 (E059) | ○ 4bit W4A16 전제(모델+KV 압축) (E059) | ○ TurboMind W4A16(AWQ·GPTQ), AWQ 양자화 모듈 내장 (E059) | persistent batch + blocked KV cache | 4bit이 FP16 대비 **2.4x**, 요청 처리량 vLLM 대비 **1.8x** (E059) | **조건부 2순위** — sm_120 커널 지원이 문서에 없음 |
| **TGI** | 3.3.5 (동결) — **아카이브 2026-03-21** (E060) | ✗ 아카이브, Linux 컨테이너 전제 (E060) | ✗ 16GB 근거 없음(동결) (E060) | ○ README상 AWQ 지원(AutoAWQ) (E060) | continuous batching | **공식 벤치 수치 없음**(동결) → 후보 자격 미달 | **탈락** — 유지보수 종료 |
관점: 구현, 실측, 실패
행별 관점: SGLang(구현, 실측), TensorRT-LLM(구현, 실패), llama.cpp(실측, 워크로드), ExLlamaV2(구현, 실패), MLC-LLM(구현, 실패), LMDeploy(구현, 실측), TGI(실패)

표 읽는 법: ○=공식 경로로 동작, △=조건부·문서 미확인, ✗=공식 지원 없음. 벤치 수치는 모두 단위를 붙였고, 조건(GPU·컨텍스트·배치)이 다르므로 **엔진 간 직접 비교용이 아니라 "그 엔진이 어떤 규모에서 어떤 숫자를 냈는가"의 증거**로만 쓴다.

---

## 우리 환경 적용성

### 공통 전제 — 우리 KV 예산이 후보를 거른다

우리 구성의 KV는 **164,880 토큰(8.81 GiB)** 이고 5슬롯×32,768=163,840 토큰을 겨우 덮는다(로컬 vLLM 기동 로그, 여유 1,040토큰=0.6%). 토큰당 **56.0 KiB**다(계산: 8.81 GiB ÷ 164,880 = 57,372 B). 32k×5를 유지하는 한 KV 총량은 어떤 엔진에서도 줄지 않는다. 따라서 판정 기준은 "**KV를 페이지/블록으로 쪼개 preempt 할 수 있는가**"와 "**가중치 4bit을 어떤 포맷으로 읽는가**" 두 가지로 좁혀진다.

### SGLang — 조건부 3순위 (탈락 아님, 채택도 아님)

- **릴리스**: v0.5.23, 2026-11-02, PR 1,007건·기여자 257명(E046). 최신 안정이며 릴리스 리듬은 건강하다.
- **WSL2**: 설치 문서가 "These instructions target Linux with NVIDIA GPUs"로 시작하고 **CUDA 13을 요구**한다. CUDA 12 레인은 v0.5.19에서 종료됐다(E047). 우리 WSL2(Ubuntu-24.04)에 CUDA 13 스택을 새로 깔아야 하며, **WSL2 전용 설치 절차는 문서에 없다**(미확인).
- **16GB**: v0.5.23의 Paged Experts가 "a single consumer GPU"를 명시하고 **"12x to 30x faster single-stream decode than `--cpu-offload-gb` on a 16 GB card"** 를 주장한다(E046). 그러나 이 수치는 **MoE 전문가를 호스트 메모리로 내리는 경로**이고, 우리 모델은 dense 7B다. dense 7B에는 적용 대상이 아니다.
- **AWQ**: 공식 양자화 표에서 `awq` = NVIDIA Yes, `awq_marlin` = Yes(E048). v0.5.20에서 "AWQ AOT dequantize kernel"이 삭제됐지만 `awq`/`awq_marlin` 경로는 유지된다(E048 표 기준).
- **판정 사유**: 기능은 충분하나 (a) dense 7B에서 vLLM 대비 이득을 보여주는 1차 수치가 없고, (b) WSL2 설치 경로가 문서화되지 않았고, (c) CUDA 13 재구축 비용이 든다. **RadixAttention은 에이전트 멀티턴 prefix 재사용에 구조적으로 유리**하므로, "새 프롬프트 24k"가 아니라 "같은 시스템 프롬프트 반복" 워크로드라면 재평가 대상이다. 다만 우리 baseline의 TTFT 21.3초는 **서로 다른 24k 프롬프트**에서 나온 값이라 prefix 재사용으로 설명되지 않는다.

### TensorRT-LLM — 탈락 (플랫폼)

- **릴리스**: v1.3.0, 2026-11-20(E050). 같은 날 릴리스 노트에는 1.4 항목이 이미 게시돼 있다(E049).
- **WSL2**: 결정적이다. 릴리스 노트에 **"[BREAKING CHANGE] Windows platform support is deprecated as of v0.18.0"**(E049)이 있고, 0.17.0 항목에는 **"Added support for GeForce RTX 50 series using Windows Subsystem for Linux (WSL) for limited models"**(E049)가 있다. 즉 **RTX 50 계열 WSL 지원은 v0.17.0(2025-02)이 마지막**이고 그 뒤로 폐기됐다. 현재 1.3.0에서 WSL2 경로는 공식적으로 없다.
- **16GB**: 공식 성능표의 최소 하드웨어가 RTX 6000 Pro Blackwell(48GB급)이다. 16GB 소비자 카드 수치는 표에 없다(E049).
- **AWQ**: 지원된다. 0.18.0에서 "Added `AutoAWQ` checkpoints support for Qwen", 1.2에서 "Added INT4-AWQ support for MoE models"(E049). 다만 v1.3.0에서 **TensorRT 백엔드 자체가 제거되고 PyTorch 백엔드만 남았다**(E050) — 즉 "TensorRT-LLM"이라는 이름의 성능 우위 근거(엔진 빌드)가 사라지고 PyTorch 실행기가 됐다.
- **판정 사유**: 플랫폼 폐기 + 16GB 근거 부재. 기능 목록이 아무리 좋아도 **우리 OS에서 공식 경로가 존재하지 않으므로** 탈락이다.

### llama.cpp (CUDA) — 채택 후보 1순위 (전제 2개)

- **릴리스**: v1.0.0 안정 태그 2026-11-13, nightly는 일 단위(b12821, 2026-11-28)(E051). Windows x64 CUDA 13 바이너리를 공식 배포한다(E051).
- **WSL2/Windows**: Windows 네이티브 CUDA 바이너리가 있어 **WSL2를 우회할 수 있는 유일한 후보**다(E051). 이는 우리 환경의 큰 장점이다 — WSL2 GPU 패스스루·Docker 경로를 걷어낼 수 있다.
- **16GB**: **우리와 같은 카드의 1차 실측이 존재한다.** RTX 5060 Ti 16GB(sm_120, CUDA 13.1)에서 `-fa on -ctk q8_0 -ctv q8_0`, 27B급 GGUF 기준 **np=1·c=262144 → 47.9 t/s**, **np=8·c=32768 → 슬롯당 15.97 t/s, 합산 127.8 t/s**(E052). 우리 baseline 5동시 합산 59.2 tok/s와 비교하면 **2.16배**다(계산: 127.8÷59.2).
- **AWQ**: **✗.** llama.cpp의 모델 포맷은 GGUF이고(E051 릴리스 자산·문서 기준), AWQ safetensors를 직접 읽는 로더가 없다. 즉 Qwen2.5-7B-Instruct-AWQ를 그대로 쓸 수 없고 **GGUF로 재양자화**해야 한다. 그 순간 가중치가 달라지므로 "동일 모델에서 엔진만 교체"라는 실험 설계가 깨진다.
- **동시성**: `-np` 슬롯 + continuous batching이고 **`-c` 총량을 슬롯이 나눠 쓴다**(E052의 `n_ctx_slot` 열이 이를 보여준다). 32k×5를 원하면 `-c 163840 -np 5`가 되고, 이는 우리 KV 8.75 GiB와 같은 크기다(계산: 163,840×57,344 B).
- **판정 사유**: 채택 조건은 두 가지다. ① GGUF 재양자화를 수용할 것, ② `-c × -np` 조합을 우리 KV 예산 안에서 고정할 것. 둘 다 수용하면 **우리 카드에서 가장 검증된 선택지**다. 수용하지 못하면 이 후보는 자동으로 사라진다.

### ExLlamaV2 — 탈락 (아카이브 + 포맷)

- **릴리스**: v0.3.2, 2025-07-13이 **마지막**이고 저장소는 **"This project is archived for now. Development continues on ExLlamaV3."** 상태다(E053). 마지막 릴리스가 16개월 전이다.
- **WSL2/Windows**: win_amd64 휠이 실제로 배포됐다(129 MB, cp310~cp312, cu118/torch2.3.1~2.4.0)(E054). 즉 과거에는 Windows 네이티브가 됐다.
- **16GB**: README 성능표는 **RTX 3090 Ti / 4090**만 있다(E053). sm_120(Blackwell)에서의 동작·성능은 1차 자료로 확인되지 않는다(미확인).
- **AWQ**: ✗. README가 명시하는 포맷은 **EXL2와 GPTQ**뿐이다 — "ExLlamaV2 supports the same 4-bit GPTQ models as V1, but also a new 'EXL2' format"(E053).
- **판정 사유**: ① 아카이브되어 sm_120 대응 커널이 나올 수 없고, ② AWQ 미지원, ③ 후속작(ExLlamaV3)은 이번 조사 대상이 아니다. 세 가지가 각각 독립적으로 탈락 사유다.

### MLC-LLM — 탈락 (Windows CUDA 부재 + 릴리스 정체)

- **릴리스**: v0.20.0, 2026-07-07이 최신 안정 태그이며 태그 페이지에 "last monolithic-era release"로 표기된다(E055). 직전 안정은 v0.19.0(2025-02-11)이므로 **안정 릴리스 간격 약 17개월**이다(E055 태그 목록).
- **WSL2/Windows**: 컴파일 문서에서 Windows는 **`--device vulkan` → `.dll`** 경로만 제시되고, CUDA는 "Linux - CUDA" 탭에만 있다(E056). 즉 **Windows 네이티브 CUDA가 없다.** WSL2를 쓰면 Linux CUDA 경로를 쓸 수 있으나, 그 경우 MLC를 쓰는 이유(네이티브 크로스플랫폼)가 사라진다.
- **16GB**: 자체 벤치 저장소에 Llama2-7B 4bit **RTX 4090 204.8 tok/s**(같은 표에서 ExLlamaV2 177.46, llama.cpp 151.1)가 있다(E057). 다만 이 벤치는 **2023-10 커밋 기준**이고 16GB 카드·sm_120 수치는 없다.
- **AWQ**: △. 양자화 옵션에 **`q4f16_awq`** 가 있어 AWQ 계열 가중치를 MLC 포맷으로 변환하는 경로는 존재한다(E056). 다만 원본 AWQ 체크포인트를 그대로 서빙하는 방식이 아니라 **변환(compile) 단계**를 거친다.
- **판정 사유**: Windows에서 CUDA가 안 되고, 릴리스 주기가 17개월이면 sm_120 커널 최적화를 기대할 수 없다. Vulkan 경로는 Blackwell에서 CUDA 커널 대비 성능 근거가 없다(미확인).

### LMDeploy — 조건부 2순위 (AWQ가 가장 자연스러운 후보)

- **릴리스**: v0.18.0, 2026-09-28(E058). 이 릴리스에 **"prototype TurboMind W4A16 backend for AWQ linear"**(E058)가 들어갔다 — AWQ가 로드맵이 아니라 코드로 들어온 시점이다.
- **WSL2/Windows**: README가 **"TurboMind supports Windows (tp=1)"** 를 명시하고, v0.17.0 릴리스에 "fix model loading on windows" 계열 수정이 있었다(E059). 즉 **Windows 네이티브 경로가 실제로 존재**한다(llama.cpp 다음으로 성숙).
- **16GB**: 4bit W4A16 전제이며 "the 4-bit inference performance is 2.4x higher than FP16"(E059). KV도 INT4/INT8 양자화가 가능해 16GB에서 컨텍스트를 늘릴 여지가 있다.
- **AWQ**: ○. "LMDeploy supports 4-bit quantization using the AWQ algorithm"(E059), TurboMind가 **AWQ·GPTQ 4bit 모델 추론**을 지원한다(E059). 우리 AWQ 체크포인트를 **재양자화 없이** 쓸 수 있는 유일한 후보다.
- **⚠ 반증 검토**: README는 "Starting from **v0.13.0** … built against **CUDA 12.8**, so `pip install lmdeploy` is sufficient for typical setups **including GeForce RTX 50 series**"(E059)라고 적어 RTX 50 계열을 커버한다고 주장한다. 그러나 **같은 문서의 지원 GPU 목록은 Volta/Turing/Ampere/Ada까지만 열거**하고 sm_120이 없다. 두 문장이 충돌한다. 따라서 "sm_120에서 TurboMind W4A16이 실제로 최적 커널을 쓰는가"는 **미확인**이며, 후보 유지의 전제 조건이다.
- **판정 사유**: (a) AWQ 네이티브, (b) Windows tp=1, (c) vLLM 대비 1.8배 요청 처리량 주장(E059) — 세 가지가 우리 문제와 정확히 맞물린다. 단, **공식 벤치가 1.8x/2.4x 같은 배수만 제시하고 tok/s 절대값과 GPU 조건을 주지 않는다**(E059). 우리 카드에서의 절대 수치는 미확인이다.

### TGI — 탈락 (프로젝트 종료)

- **상태**: GitHub 저장소 상단에 **"This repository was archived by the owner on Mar 21, 2026. It is now read-only."** 가 표시되고, 본문에 **"text-generation-inference is now in maintenance mode"** 가 있다. 마이그레이션 대상으로 **vLLM과 SGLang을 직접 지목**한다(E060).
- **AWQ/동시성**: README상 AWQ(AutoAWQ)·Marlin·fp8 양자화와 continuous batching은 있었고 이미지 태그는 3.3.5다(E060). 기능 자체는 갖췄다.
- **판정 사유**: 유지보수가 종료된 엔진으로 vLLM을 대체하는 것은 리스크만 남는다. 게다가 **현행 공식 벤치 수치가 없다** — "숫자 없는 후보는 후보가 아니다" 규칙에 따라 후보 자격이 없다.

### 적용성 요약 — 무엇이 실제로 갈린다

| 질문 | 답 | 근거 |
|---|---|---|
| AWQ 체크포인트를 그대로 쓸 수 있는가 | **LMDeploy만 ○** (SGLang도 ○이나 WSL2 경로 없음) | E048, E059 |
| Windows 네이티브로 WSL2를 벗어날 수 있는가 | **llama.cpp ○, LMDeploy △(tp=1)** | E051, E059 |
| 우리와 동일 GPU(5060 Ti 16GB) 실측이 있는가 | **llama.cpp만 ○** | E052 |
| 32k×5를 KV preempt로 견딜 수 있는가 | 페이지 KV 엔진(SGLang/TRT-LLM/LMDeploy) ○, 슬롯 분할(llama.cpp) △ | E048, E049, E059, E052 |
| 24k TTFT 2초를 입증한 후보가 있는가 | **없음** | E046~E060 전체 |

---

## 실패·역효과

### 1. 같은 실패 모드를 우리가 이미 겪었다 — llama.cpp의 `-c × -np` 붕괴

E052의 표는 **컨텍스트와 슬롯 수의 곱이 물리 VRAM을 넘으면 처리량이 12.5배 붕괴**함을 보여준다.

| n_ctx | np | 슬롯당 ctx | 슬롯당 t/s | 합산 t/s |
|---:|---:|---:|---:|---:|
| 262144 | 1 | 262144 | **47.9** | 47.9 |
| 262144 | 2 | 131072 | 39.83 | 79.7 |
| 245760 | 4 | 61440 | 28.70 | 114.8 |
| 262144 | 4 | 65536 | **3.6–3.9** | 14.3–15.5 |
| 262144 | 8 | 32768 | 1.65 | 13.3 |

핵심은 **"OOM이 아니라 조용한 감속"** 이라는 점이다. 같은 이슈에서 지적된 대로 Windows의 CUDA Sysmem Fallback이 OOM 대신 시스템 RAM으로 흘려보내 5~10배 느려진다(E052 타임라인). 우리 환경도 Windows 11이고 VRAM 여유가 452~683 MiB 수준이므로, **llama.cpp로 갈아타면 같은 함정을 그대로 만난다.** 역효과를 피하려면 `-c × np`를 163,840 이하로 고정하고 `-ctk/-ctv q8_0`으로 KV를 줄여야 한다.

### 2. "N배 빠름" 수치는 대부분 다른 기준선과의 비교다

- SGLang의 **12x~30x**는 **CPU offload 대비**다(E046). vLLM 대비가 아니다. 이 숫자를 "vLLM보다 30배"로 읽으면 그대로 오독이다.
- TensorRT-LLM 공식표의 **9,938 tok/s**는 **RTX 6000 Pro Blackwell 1장, ISL/OSL 1000/1000**(E049)이다. 입력 1k 조건이며 우리 24k 프롬프트와 무관하다.
- LMDeploy의 **1.8x**는 "요청 처리량(request throughput)"이고(E059), 우리가 병목으로 지목한 TTFT나 토큰당 지연과 같은 지표가 아니다.
- MLC 204.8 / ExLlamaV2 205 / llama.cpp 151 t/s는 모두 **7B급 4bit, RTX 4090, 짧은 프롬프트** 조건이다(E053, E057). 24k 프리필이 끼면 순위가 뒤집힐 수 있다.

→ 역효과 방지 규칙: **후보 비교표에 우리 조건(24k×5)에서 측정한 값이 없으면 채택하지 않는다.** 위 수치들은 "가능성"의 증거이지 "우리 환경에서의 기대값"이 아니다.

### 3. prefill은 동시성으로 개선되지 않는다 (우리 baseline 계산)

우리 baseline에서 도출되는 값(계산, 측정 아님):

- 유효 prefill(스트림당) = 24,000 tok ÷ 21.3 s = **1,127 tok/s**
- 5동시 합산 prefill = 1,127 × 5 = **5,634 tok/s**
- 목표 TTFT 2,000 ms 달성에 필요한 prefill = 24,000 ÷ 2.0 s = **12,000 tok/s** → 웜 단일 prefill 2,500~2,760 tok/s(CANON TP-04)의 **4.3~4.8배**
- 동시성 이득은 정의가 달라 직접 계산할 수 없다. 단일 60 tok/s는 문서 표기(TP-01, 인용), 5동시 59.2는 미측정(TP-08)이고, 5동시 실측은 24k 27.31·2k 28.89 tok/s(TP-06·TP-07)다.
- 24k에서 스트림당 = 27.31 ÷ 5 = **5.46 tok/s**(CANON TP-06, 계산) → 2k 5동시 스트림당 28.89 ÷ 5 = 5.78 tok/s(CANON TP-07)의 **94%**

이 계산이 말하는 것: **엔진을 바꿔서 얻을 수 있는 것은 "prefill 커널 효율"과 "KV 대역폭"뿐이고, 배칭 정책을 바꿔서 얻을 것은 이미 0에 가깝다.** 어떤 후보도 12,000 tok/s prefill을 16GB 카드에서 입증한 1차 자료가 없다(E046~E060). 따라서 **엔진 교체만으로 G01(스트림당 10 tok/s)·TTFT 2초를 달성할 것이라는 기대는 근거가 없다.**

### 4. 후보별 역효과 시나리오

| 후보 | 역효과 | 트리거 조건 |
|---|---|---|
| SGLang | CUDA 13 재구축 후에도 dense 7B에서 vLLM과 동급이면 순수 비용만 소모 | WSL2에 CUDA 13 설치 후 첫 벤치 |
| TensorRT-LLM | 첫 기동 JIT 컴파일 비용 — 1.4 노트는 DeepSeek-V4 기준 "about 5 to 10 minutes on B200"를 명시(E049). 우리 콜드 스타트 21초 문제를 **키우는** 방향 | 컨테이너 첫 기동 |
| llama.cpp | `-c × np`가 VRAM 초과 시 3.6 t/s로 붕괴(E052). AWQ→GGUF 재양자화로 모델 동일성 상실 | `-c 262144 -np 5` 같은 조합 |
| ExLlamaV2 | sm_120 커널 미대응 시 `no kernel image` 류 실패 또는 CPU 폴백 | Blackwell에서 첫 로드 |
| MLC-LLM | Windows에서 Vulkan 경로 강제 → CUDA 대비 성능 근거 없음. 컴파일 산출물이 모델·GPU 조합마다 고정 | `--device vulkan` |
| LMDeploy | TurboMind 지원 GPU 목록에 sm_120 부재 → PyTorch 엔진으로 폴백되면 AWQ 이점 소멸 | `pip install lmdeploy` 후 TurboMind 초기화 |
| TGI | 아카이브 — 보안 패치·새 모델 지원 종료(E060) | 즉시 |

### 5. 확인하지 못한 것 (미확인으로 남긴다)

1. **TLMDeploy TurboMind W4A16이 sm_120에서 실제로 도는가** — README의 "RTX 50 series" 문구와 지원 GPU 목록이 충돌한다(E059).
2. **SGLang의 WSL2 설치 절차** — 문서에 없다(E047). 커뮤니티 경로만 존재할 것으로 보이나 1차 자료로 확인하지 못했다.
3. **mlc-llm Windows에서 CUDA 백엔드** — 컴파일 문서는 Vulkan만 제시한다(E056). CUDA가 불가능하다고 단정하지 않고 "문서상 경로 없음"으로 표기했다.
4. **TGI의 현행 tok/s** — 아카이브로 공식 벤치가 갱신되지 않는다(E060).
5. **baseline TTFT 21,300 ms의 정확한 조건** — 2k인지 24k인지 과제 입력에 명시되지 않았다. 위 계산은 "24k×5" 해석을 전제로 했으며, 조건이 다르면 3절 수치가 바뀐다.

### 6. 다음 검증 (합격 기준을 숫자로 고정)

| 순서 | 검증 | 방법 | 합격 기준 |
|---|---|---|---|
| V1 | llama.cpp GGUF 경로 | Qwen2.5-7B GGUF Q4_K_M, `-c 163840 -np 5 -fa on -ctk q8_0 -ctv q8_0` | 5동시 합산 **≥ 88.8 tok/s**(baseline의 1.5배), VRAM ≤ 15,800 MiB |
| V2 | LMDeploy AWQ 경로 | `lmdeploy serve api_server Qwen/Qwen2.5-7B-Instruct-AWQ --model-format awq --session-len 32768` | TurboMind 초기화 성공(sm_120), 5동시 합산 **≥ 88.8 tok/s** |
| V3 | prefill 상한 확인 | V1/V2에서 24k 프롬프트 1건 TTFT 측정 | **≤ 10,650 ms**(baseline의 50%) 미달 시 "엔진 교체로 TTFT 해결 불가"를 결정문에 확정 |
| V4 | SGLang 조건부 | WSL2 + CUDA 13, dense AWQ 7B | vLLM 대비 TTFT **≥ 20% 개선**일 때만 3순위 유지 |

V3이 핵심이다. **TTFT가 절반도 안 줄면 엔진 교체 노선 자체를 접고**, 컨텍스트 축소·프롬프트 캐시 재사용·prefill 분할 같은 다른 축으로 넘어가야 한다.

---

## 출처

7필드(유형 · 제목 · 저자/소유자 · 게시일 또는 commit hash · 접근일 · URL · 인용문 1줄). 접근일은 전부 2026-11-28. 인용문은 원문 그대로다.

**E046**
- 유형: GitHub Release
- 제목: sgl-project/sglang — v0.5.23
- 저자/소유자: sgl-project (릴리스 작성 Fridge003)
- 게시일: 2026-11-02T22:14:10Z
- 접근일: 2026-11-28
- URL: https://github.com/sgl-project/sglang/releases/tag/v0.5.23
- 인용문: "[Feat] paged-experts: Serve MoE models whose weights do not fit VRAM (12x to 30x faster single-stream decode than `--cpu-offload-gb` on a 16 GB card): #42557"

**E047**
- 유형: 공식 문서
- 제목: SGLang — Installation
- 저자/소유자: sgl-project (docs.sglang.io)
- 게시일: 문서(버전 표기 없음, v0.5.23 기준 본문)
- 접근일: 2026-11-28
- URL: https://docs.sglang.io/docs/get-started/install
- 인용문: "These instructions target Linux with NVIDIA GPUs; for other devices, see Hardware platforms."

**E048**
- 유형: 공식 문서
- 제목: SGLang — Quantization
- 저자/소유자: sgl-project (docs.sglang.io)
- 게시일: 문서(버전 표기 없음)
- 접근일: 2026-11-28
- URL: https://docs.sglang.io/docs/advanced_features/quantization
- 인용문: "`awq` | Yes | Yes | Yes | Uses a JIT-compiled CUDA kernel on NVIDIA, Triton dequantize on AMD."

**E049**
- 유형: 공식 문서
- 제목: TensorRT LLM — Release Notes
- 저자/소유자: NVIDIA (nvidia.github.io/TensorRT-LLM)
- 게시일: 1.4 항목 "as of TensorRT-LLM 1.4 (2026-11)" / 0.18.0 항목 2025-04-02
- 접근일: 2026-11-28
- URL: https://nvidia.github.io/TensorRT-LLM/latest/release-notes.html
- 인용문: "[BREAKING CHANGE] Windows platform support is deprecated as of v0.18.0. All Windows-related code and functionality will be completely removed in future releases."

**E050**
- 유형: GitHub Release
- 제목: NVIDIA/TensorRT-LLM — v1.3.0
- 저자/소유자: NVIDIA (릴리스 작성 tburt-nv)
- 게시일: 2026-11-20T02:45:00Z
- 접근일: 2026-11-28
- URL: https://github.com/NVIDIA/TensorRT-LLM/releases/tag/v1.3.0
- 인용문: "**[BREAKING CHANGE] TensorRT backend removed.** PyTorch is the only backend."

**E051**
- 유형: GitHub Release (릴리스 목록)
- 제목: ggml-org/llama.cpp — Releases (v1.0.0 / nightly b12821)
- 저자/소유자: ggml-org (릴리스 작성 github-actions)
- 게시일: v1.0.0 = 2026-11-13T10:20:19Z, b12821 = 2026-11-28T00:54
- 접근일: 2026-11-28
- URL: https://github.com/ggml-org/llama.cpp/releases
- 인용문: "Windows x64 (CUDA 13) - CUDA 13.5 DLLs"

**E052**
- 유형: GitHub Issue
- 제목: "Performance cliff: c=262144 with n_parallel>=4 collapses decode throughput (~5x) while np<=2 is fine" (#30276)
- 저자/소유자: ggml-org/llama.cpp (작성 coolinger2019-wq)
- 게시일: 2026-10-10T09:10:54Z (최종 갱신 2026-11-18)
- 접근일: 2026-11-28
- URL: https://github.com/ggml-org/llama.cpp/issues/30276
- 인용문: "| 262144 | 1 | 262144 | 47.9 | 47.9 |" / "| **262144** | **4** | 65536 | **3.6–3.9** | **14.3–15.5** |"

**E053**
- 유형: GitHub repo (README)
- 제목: turboderp-org/exllamav2 — README
- 저자/소유자: turboderp (turboderp-org)
- 게시일: main 브랜치 README, 마지막 릴리스 v0.3.2(2025-07-13) 기준
- 접근일: 2026-11-28
- URL: https://github.com/turboderp-org/exllamav2
- 인용문: "**This project is archived for now**. Development continues on ExLlamaV3."

**E054**
- 유형: GitHub Release
- 제목: turboderp-org/exllamav2 — v0.3.2
- 저자/소유자: turboderp-org (릴리스 작성 github-actions, commit 6a2d831)
- 게시일: 2025-07-13T22:14
- 접근일: 2026-11-28
- URL: https://github.com/turboderp-org/exllamav2/releases
- 인용문: "exllamav2-0.3.2+cu118.torch2.4.0-cp312-cp312-win_amd64.whl … 129 MB"

**E055**
- 유형: GitHub repo (tags)
- 제목: mlc-ai/mlc-llm — Tags
- 저자/소유자: mlc-ai
- 게시일: v0.20.0 (태그 페이지에 날짜 미표기, 릴리스 피드 기준 2026-07-07) / 직전 안정 v0.19.0 = 2025-02-11
- 접근일: 2026-11-28
- URL: https://github.com/mlc-ai/mlc-llm/tags
- 인용문: "mlc-llm v0.20.0 stable (last monolithic-era release; aligns with mlc-…ai 0.20.0)"

**E056**
- 유형: 공식 문서 (저장소 내 docs .rst)
- 제목: mlc-ai/mlc-llm — docs/compilation/compile_models.rst
- 저자/소유자: mlc-ai (main 브랜치)
- 게시일: main 브랜치 최신 (2026-11 기준 커밋 다수)
- 접근일: 2026-11-28
- URL: https://github.com/mlc-ai/mlc-llm/blob/main/docs/compilation/compile_models.rst
- 인용문: "Available options are: ``q0f16``, ``q0f32``, ``q3f16_1``, ``q4f16_1``, ``q4f32_1``, and ``q4f16_awq``."

**E057**
- 유형: GitHub repo (벤치마크 원본)
- 제목: mlc-ai/llm-perf-bench — Performance
- 저자/소유자: mlc-ai
- 게시일: 벤치 기준 커밋 2023-10-04 (MLC LLM / TVM), 저장소 생성 2023-07-30
- 접근일: 2026-11-28
- URL: https://github.com/mlc-ai/llm-perf-bench
- 인용문: "Llama2-7B | RTX 4090 | **204.8** | 177.46 | 151.1"

**E058**
- 유형: GitHub Release
- 제목: InternLM/lmdeploy — v0.18.0
- 저자/소유자: InternLM (릴리스 작성 lvhan028, commit 110965c)
- 게시일: 2026-09-28T07:04
- 접근일: 2026-11-28
- URL: https://github.com/InternLM/lmdeploy/releases
- 인용문: "feat(pytorch): prototype TurboMind W4A16 backend for AWQ linear by @qescccczmr in #4897"

**E059**
- 유형: GitHub repo (README)
- 제목: InternLM/lmdeploy — README
- 저자/소유자: InternLM (OpenMMLab)
- 게시일: main 브랜치 README (v0.18.0 시점 내용 포함)
- 접근일: 2026-11-28
- URL: https://github.com/InternLM/lmdeploy
- 인용문: "Starting from **v0.13.0**, the default prebuilt wheels published on **PyPI** are built against **CUDA 12.8**, so `pip install lmdeploy` is sufficient for typical setups including GeForce RTX 50 series."

**E060**
- 유형: GitHub repo (아카이브)
- 제목: huggingface/text-generation-inference
- 저자/소유자: Hugging Face
- 게시일: 아카이브 2026-03-21 (마지막 이미지 태그 3.3.5)
- 접근일: 2026-11-28
- URL: https://github.com/huggingface/text-generation-inference
- 인용문: "This repository was archived by the owner on Mar 21, 2026. It is now read-only."

### 출처 구성 점검

| 구분 | 요구 | 실제 | ID |
|---|---|---|---|
| GitHub repo/릴리스 | ≥ 6 | **11** | E046, E050, E051, E052, E053, E054, E055, E057, E058, E059, E060 |
| 공식 문서 | ≥ 3 | **4** | E047, E048, E049, E056 |
| 합계 | 15 (E046~E060) | **15** | E046~E060 |

**로컬 수치 처리**: 카드 16GB·5슬롯·32k·GPU_MEM_UTIL 0.90·baseline(TTFT 21,300 ms=L-06, 60=TP-01 인용, 59.2=TP-08 미측정, 5동시 24k=TP-06 27.31 실측)는 **과제 입력값**이며, KV 164,880 토큰(8.81 GiB)은 우리 로컬 vLLM 기동 로그(`docs/JOURNAL.md`, `infra/PHASE3-RESULT.md`)에서 온 값이다. 이들은 외부 조사 출처이 아니므로 E번호를 부여하지 않았고, 본문에서 "계산"으로 표시한 값은 모두 위 입력값에 대한 산술이다(측정이 아님). `infra/` 아래 파일은 읽기만 했고 수정하지 않았다.

---

## 정정 이력

| 날짜 | 이전값 → 새값 | 근거 |
|---|---|---|
| 2026-11-28 | baseline 라벨: 60=TP-01(인용), 59.2=TP-08(미측정), 24k=TP-06(27.31 실측). 구 29.6~34.9는 V11 문서 기재값 | CANON §1 |
| 2026-11-28 | "12,000 tok/s = 현재의 10.6배" → "4.3~4.8배". 분모를 콜드 섞인 1,127(TP-05)에서 웜 prefill 2,500~2,760(TP-04)으로 교체 | CANON TP-04·TP-05 |
| 2026-11-28 | "동시성 이득 = 59.2÷60 = 0.99배" → "정의가 달라 직접 계산 불가" | CANON TP-01·TP-06·TP-07·TP-08 |
| 2026-11-28 | "24k 스트림당 = 29.6~34.9÷5 = 5.9~7.0" → "27.31÷5 = 5.46 tok/s" | CANON TP-06 |
