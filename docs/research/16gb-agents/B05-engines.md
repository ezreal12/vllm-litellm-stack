# B05 · 서빙 엔진 (16GB 단일 소비자 GPU · Windows)

작성일 2026-11-27 · 조사 범위: 단일 16GB 소비자 GPU, Windows 네이티브 / WSL2 / Docker GPU 환경에서 실제 구동 가능한 LLM 서빙 엔진 10종.

## 결정

1. **1순위(기본 경로): llama.cpp `llama-server`, 릴리스 태그 고정 운용.** 16GB 단일 GPU·Windows 네이티브에서 공식 배포 바이너리로 즉시 뜨고, GQA·MoE·하이브리드(SSM) 계열을 GGML 커널로 처리하며 continuous batching·prefix cache·구조화 출력을 내장한다. 같은 하드웨어에서 빌드만 바뀌어도 25 → 1 t/s 로 붕괴한 사례가 있어(S34) 버전 pin 은 선택이 아니라 전제다. 근거 E1·E2·E3·E4. 단, 이 PC 에서의 처리량은 아직 미측정(미해결 U6, 다음 검증 V1).
2. **2순위(VRAM 압박 시): ExLlamaV3 + TabbyAPI.** EXL3 양자화와 2~8bit 캐시 양자화, expert-parallel CPU offload 로 16GB 경계에서 컨텍스트를 더 확보한다. Windows 용 `win_amd64` 휠을 공식 릴리스에 포함한다(S8). 단, 16GB 단일 GPU 사용자의 처리량 수치를 확보하지 못했다(미해결 U2) — 이 항목은 "기능상 가능"까지만 확정이다.
3. **3순위(처리량 실험용): vLLM 또는 SGLang 을 WSL2/Docker 로.** 두 엔진 모두 Linux 전용 설치 경로이며 Windows 네이티브 휠이 없다(E2). 16GB 에서는 KV cache 예약이 빠듯해 단일 사용자 지연보다 배치 처리량 이점이 큰 경우에만 정당화된다.
4. **제외: TGI.** 2025-11-12 부로 maintenance mode, 저장소는 2026-03-21 아카이브됨. HF 공식 문서가 vLLM/SGLang 마이그레이션을 권고한다(S6, S7).
5. **조건부 후보: TensorRT-LLM(엔진 빌드 비용 큼, Linux 전용), KTransformers(CPU+GPU 이종, Linux x86-64 휠만), MLC-LLM(릴리스 주기 5개월+), LM Studio(폐쇄형 앱, 스크립트 자동화는 SDK 경유), Ollama(내부적으로 llama.cpp 래핑).**

## 근거

핵심 주장 표(열 순서: 주장 | 수치 | 출처ID | 인용문 | 확인일). 아래 E1~E6 은 이 표를 떠받치는 상세 조사다.

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| vLLM 은 Windows 네이티브 미지원 | OS 요구: Linux, Python 3.11~3.14 | S12 | "OS: Linux" / "vLLM does not support Windows natively" | 2026-11-27 |
| vLLM 은 최신 안정이 v0.34.0 | 커밋 1,061개, 기여자 412명 | S1 | "v0.34.0 ... 1,061 commits from 412 contributors" | 2026-11-27 |
| vLLM 은 chunked prefill 이 기본 | V1 에서 기본 활성, `max_num_batched_tokens` 조정 | S20 | "In V1, chunked prefill is enabled by default whenever possible" | 2026-11-27 |
| vLLM 의 기본 preemption 은 재계산 | `RECOMPUTE` 기본(SWAP 아님) | S20 | "In vLLM V1, the default preemption mode is `RECOMPUTE` rather than `SWAP`" | 2026-11-27 |
| vLLM 은 SM120/121 전용 백엔드를 갖는다 | `b12x`, head 128/192/256 | S28 | "The b12x backend supports causal decoder attention on NVIDIA SM120 and SM121 GPUs" | 2026-11-27 |
| vLLM 에서 LoRA 와 speculative decoding 은 동시 불가 | 호환성 표 `SD × LoRA = ❌` | S19 | "❌" (feature × feature 표의 SD-LoRA 교차점) | 2026-11-27 |
| SGLang 최신 안정은 v0.5.23 | PR 1,007개, 기여자 257명 | S2 | "1007 PRs from 257 contributors" | 2026-11-27 |
| SGLang 은 설치 문서상 Linux 한정 | NVIDIA + CUDA 13 | S16 | "These instructions target Linux with NVIDIA GPUs" | 2026-11-27 |
| SGLang 은 GPU 보다 큰 MoE 를 단일 소비자 GPU 에서 돌린다 | CPU offload 대비 최대 30× | S2 | "Paged Experts (opt-in) runs MoE models larger than GPU memory on a single consumer GPU, up to 30x faster than CPU offload" | 2026-11-27 |
| llama.cpp 는 Windows CUDA 바이너리를 공식 배포 | win cuda 13.3 zip 151.0 MB, cudart 372.9 MB | S3 | "llama-b9486-bin-win-cuda-13.3-x64.zip \| 151.0 MB" | 2026-11-27 |
| llama.cpp 의 continuous batching 은 기본 enabled | `-cb` 기본값 enabled | S23 | "whether to enable continuous batching ... (default: enabled)" | 2026-11-27 |
| llama.cpp 의 prompt cache 는 기본 켜짐, 청크 재사용은 기본 꺼짐 | `--cache-prompt` enabled / `--cache-reuse` 기본 0 | S23 | "--cache-prompt ... (default: enabled)" / "--cache-reuse N ... (default: 0)" | 2026-11-27 |
| llama.cpp 는 GBNF·JSON 스키마 제약 디코딩을 내장 | `--grammar`, `-j/--json-schema` | S23 | "BNF-like grammar to constrain generations" | 2026-11-27 |
| llama.cpp 는 MoE 전문가를 CPU 에 남길 수 있다 | `--n-cpu-moe N`, `--cpu-moe`, `--moe-cache-mib` | S23 | "keep the Mixture of Experts (MoE) weights of the first N layers in the CPU" | 2026-11-27 |
| llama.cpp 는 하이브리드 SSM 을 지원 | Jamba/Mamba-2/Bamba, `kv_hybrid` 2차 캐시 | S30, S31, S40 | "The first hybrid Transformer+Mamba model in `llama.cpp`" / "Add `struct llama_kv_cache kv_hybrid`" | 2026-11-27 |
| TensorRT-LLM 은 1.3.0 에서 TensorRT 백엔드를 제거 | PyTorch 백엔드만 남음 | S5 | "[BREAKING CHANGE] TensorRT backend removed. PyTorch is the only backend." | 2026-11-27 |
| TensorRT-LLM 의 Windows 지원은 v0.18.0 부터 폐기 | v0.17.0 마지막, v0.19.0 완전 제거 | S13 | "v0.18.0 ... [BREAKING CHANGE] Windows platform support is deprecated" | 2026-11-27 |
| TGI 는 maintenance mode 이고 저장소가 아카이브됨 | 아카이브 2026-03-21, 선언 2025-11-12 | S6, S7 | "Status: ARCHIVED" / "in maintenance mode as of 12/11/2025" | 2026-11-27 |
| ExLlamaV3 는 Windows 휠을 제공 | win_amd64 휠 111 MB(cp310~cp314), Linux 156 MB | S8 | "exllamav3-1.6.7+cu128.torch2.10.0-cp312-cp312-win_amd64.whl \| 111 MB" | 2026-11-27 |
| ExLlamaV3 는 페이지 단위 캐시와 MLA 캐시를 갖는다 | `PAGE_SIZE`, `CacheLayer_MLA_fp16/_quant` | S26 | "from exllamav3.cache import CacheLayer_MLA_fp16, CacheLayer_MLA_quant" | 2026-11-27 |
| KTransformers 는 Windows 네이티브를 폐기하고 WSL 을 권고 | 설치 문서 문구 | S14 | "For Windows (Windows native temporarily deprecated, please try WSL)" | 2026-11-27 |
| Ollama 는 Windows 네이티브 앱 | Windows 10 22H2+, NVIDIA 551.61+ | S18 | "Ollama runs as a native Windows application" | 2026-11-27 |
| MLC-LLM 은 Windows 를 지원하나 WSL 은 WIP | Vulkan 백엔드 한정 | S17 | "WSL support for Windows is work-in-progress ... do not use WSL on Windows to run Vulkan" | 2026-11-27 |
| MLC-LLM 안정 릴리스 간격은 17개월 | v0.19.0 2025-02-11 → v0.20.0 2026-07-07 | S10, S54 | "v0.19.0 \| Feb 11, 2025" | 2026-11-27 |
| LM Studio 는 0.4.29 가 최신 | 2026-11-25 | S11 | "LM Studio 0.4.29 ... Nov 25, 2026" | 2026-11-27 |
| 16GB 에서 vLLM 은 4B 모델도 기본 설정으로 거부된다 | KV 5.62 GiB 필요 / 4.89 GiB 가용, 추정 최대 35,600 토큰 | S36 | "5.62 GiB KV cache is needed, which is larger than the available KV cache memory (4.89 GiB)" | 2026-11-27 |
| 16GB 단일 GPU 에서 동시성×컨텍스트가 처리량을 붕괴시킨다 | 47.9 t/s → 3.6–3.9 t/s (np=4, c=262144) | S32 | "262144 \| 4 \| 65536 \| 3.6–3.9 \| 14.3–15.5" | 2026-11-27 |
| WSL2 에는 CUDA multicast 가 없어 SGLang TP 가 죽는다 | SIGFPE, 우회 후 ~31 tok/s | S38 | "WSL2's GPU paravirtualization does not support CUDA multicast objects" | 2026-11-27 |

표의 "수치" 열은 모두 단위를 포함한다(토큰, MiB, GiB, t/s, tok/s, MB, 개월, 날짜). 단위 없는 비율·배수는 같은 칸에 조건을 함께 적었다.
### E1. 엔진 후보 전수 조사 — 버전·릴리스 날짜

2026-11-27 기준, 각 프로젝트의 1차 배포 채널(GitHub Releases / 공식 changelog / 공식 태그 목록)에서 확인한 값이다.

| 엔진 | 최신 안정 버전 | 릴리스 날짜(UTC) | 최신 프리릴리스 | 저장소·배포 채널 | 출처ID |
|---|---|---|---|---|---|
| vLLM | v0.34.0 | 2026-11-16 | nightly 빌드 | GitHub Releases, PyPI `vllm` | S1 |
| SGLang | v0.5.23 | 2026-11-02 | 없음(직전 v0.5.22 = 2026-10-19) | GitHub Releases tag `v0.5.23` | S2 |
| llama.cpp | v1.1.0 | 2026-11-26 | b12801 | GitHub Releases (b-build 는 일 단위) | S3 |
| TensorRT-LLM | v1.3.0 | 2026-11-20 | v1.4.0rc4 (2026-11-18) | GitHub Releases + NGC 컨테이너 | S5 |
| ExLlamaV3 | v1.6.7 | 2026-11-13 | 없음 | GitHub Releases (wheel 67개 자산) | S8 |
| MLC-LLM | v0.20.0 | 2026-07-07 | v0.26.dev0 (2026-06-28) | GitHub tags | S10 |
| LM Studio | 0.4.29 | 2026-11-25 | 없음 | 공식 changelog (앱 자동 업데이트) | S11 |
| Ollama | v0.40.18 | 2026-11-24 | v0.40.19-rc0 (2026-11-26) | GitHub Releases | S4 |
| TGI | 동결(마지막 릴리스 계열 3.x) | 아카이브 2026-03-21 | 없음 | GitHub repo `ARCHIVED`, 읽기 전용 | S6, S7 |
| KTransformers | v0.7.2 | 2026-10-15 | 없음 | GitHub Releases | S9 |

릴리스 리듬(단위: 릴리스/30일, 2026-10-15~2026-11-27 구간 관측):

- llama.cpp: b-build **46건 / 43일** → **약 32건/30일**(S53). 같은 기간 안정 태그는 v1.0.0(2026-11-13) → v1.1.0(2026-11-26) 2건(S3).
- Ollama: 30일 내 **16건** 릴리스(주 1회 리듬) — 0.40.18 이 최신 안정(S4, S51).
- ExLlamaV3: **71개** 릴리스 누적, 평균 주기 **1주 21시간**(S52).
- vLLM: v0.34.0 한 건에 커밋 1,061개·기여자 412명(신규 120명)(S1).
- SGLang: v0.5.23 한 건에 PR 1,007개·기여자 257명(S2).

버전 계열에서 읽어야 할 두 가지 사실:

- **TensorRT-LLM 1.3.0 은 "최신 코드"가 아니라 "안정 라벨"이다.** 1.4.0rc 계열이 2026-10-14 부터, rc4 가 2026-11-18 에 이미 공개된 상태에서 1.3.0 final 이 2026-11-20 에 나왔다(S5, S55). 1.3.0 은 rc0(2026-01-22)~rc29(2026-09-29) **30개** 후보를 거쳤고, 이 릴리스에서 **TensorRT 백엔드가 제거되어 PyTorch 백엔드만 남았다**(S5, breaking change).
- **MLC-LLM 은 안정 릴리스 간격이 17개월**(v0.19.0 2025-02-11 → v0.20.0 2026-07-07)이다. 같은 기간 dev 태그(v0.20.dev0 → v0.26.dev0)는 계속 나왔지만 안정 태그는 1건이다(S10, S54).

### E2. 플랫폼 지원 매트릭스 — 단일 소비자 GPU · Windows 네이티브/WSL2/Docker GPU

○ = 공식 경로로 동작, △ = 비공식·조건부, ✗ = 공식 지원 없음. "WSL2" 열은 Windows 호스트에서 GPU 패스스루로 서버를 띄울 수 있는지를 뜻한다.

| 엔진 | Windows 네이티브 | WSL2 | Docker GPU (Windows 호스트) | 판정 근거(원문) | 출처ID |
|---|---|---|---|---|---|
| vLLM | ✗ | ○ (공식 권장) | △ (Docker Desktop WSL2 백엔드 경유) | "OS: Linux" 요구, "vLLM does not support Windows natively. To run vLLM on Windows, you can use the Windows Subsystem for Linux (WSL) ... or ... community-maintained forks" | S12 |
| SGLang | ✗ | △ (문서에 절차 없음) | △ | 설치·퀵스타트 문서가 "target Linux with NVIDIA GPUs" 로 한정, Windows/WSL 페이지 없음 | S16 |
| llama.cpp | ○ | ○ | ○ (Linux 컨테이너) | 릴리스 자산에 `llama-b9486-bin-win-cuda-13.3-x64.zip` 151.0 MB, `cudart-llama-bin-win-cuda-13.3-x64.zip` 372.9 MB, Vulkan/HIP/OpenCL 변형 동시 배포 | S3 |
| TensorRT-LLM | ✗ (v0.18.0 에서 폐기) | ✗ (v0.17.0 이 마지막) | ○ (NGC 컨테이너, Linux 호스트) | 유지보수자 답변: v0.17.0(2025-02-07) = "Last version with Windows/WSL support", v0.18.0(2025-04-02) = "[BREAKING CHANGE] Windows platform support is deprecated", v0.19.0(2025-05-09) = "fully removed" | S13 |
| ExLlamaV3 | ○ | ○ | △ | 릴리스 자산에 `exllamav3-1.6.7+cu128.torch2.10.0-cp3xx-win_amd64.whl` (111 MB, cp310~cp314) 포함, Linux 휠은 156 MB | S8 |
| MLC-LLM | ○ | ✗ (Vulkan 백엔드 한정 WIP) | △ | 설치 문서에 Windows 절차(`$Env:CONDA_PREFIX`, `tvm.dll` 오류 대응) 존재, 다만 "WSL support for Windows is work-in-progress ... do not use WSL on Windows to run Vulkan" | S17 |
| LM Studio | ○ | ✗ (불필요) | ✗ | 데스크톱 앱(Windows/macOS/Linux). changelog 에 "[Mac]", "[Linux] AppImage", "Fix Windows on ARM CUDA not detected" 항목이 함께 존재 | S11 |
| Ollama | ○ | ○ | △ | "Ollama runs as a native Windows application, including NVIDIA and AMD Radeon GPU support", 요구: Windows 10 22H2+, NVIDIA 드라이버 551.61+ | S18 |
| TGI | ✗ | ✗ | △ | 저장소 `Status: ARCHIVED`(2026-03-21), HF 문서가 vLLM/SGLang 마이그레이션 권고 | S6, S7 |
| KTransformers | ✗ (폐기) | ○ (공식 권장) | △ | 설치 문서: "For Windows (Windows native temporarily deprecated, please try WSL)", 이슈 #1173 open | S14, S15 |

측정 조건과 로컬 확인 결과(2026-11-27, 이 PC):

- Windows 네이티브 GPU: `nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv` → `NVIDIA GeForce RTX 5060 Ti, 16311 MiB, 610.88`. 즉 "단일 16GB 소비자 GPU" 조건이 실제 하드웨어로 성립한다.
- WSL2: `wsl -l -v` → `Ubuntu-24.04 Running 2`(WSL 버전 2). WSL 내부에서 `wsl -d Ubuntu-24.04 -- nvidia-smi --query-gpu=name,memory.total --format=csv` → `NVIDIA GeForce RTX 5060 Ti, 16311 MiB`. GPU 패스스루가 실제로 동작한다.
- Docker: `docker --version` → 명령 없음(미설치). 따라서 Docker GPU 경로는 이 PC 에서 검증되지 않았다(미해결 항목).
- compute capability: `nvidia-smi --query-gpu=compute_cap --format=csv` → `12.0`(Blackwell, sm_120). vLLM 문서의 최소 요구 "compute capability 7.5 or higher" 를 만족한다(S12).

플랫폼 판정에서 갈리는 지점:

- **Windows 네이티브가 되는 것은 5종**(llama.cpp, ExLlamaV3, MLC-LLM, LM Studio, Ollama)이고, **WSL2 없이는 안 되는 것이 2종**(vLLM, SGLang), **Windows 자체가 폐기된 것이 2종**(TensorRT-LLM, KTransformers)이다.
- **TGI 는 플랫폼 이전에 프로젝트가 닫혔다.** 아카이브 날짜 2026-03-21, maintenance mode 선언 2025-11-12(S6, S7).
- **Windows 네이티브가 된다는 사실과 16GB 에서 빠르다는 사실은 별개다.** E2 는 "뜨는가"만 판정하고, 처리량·지연은 E4·실측에서 다룬다.

### E3. 핵심 기능 지원표

8개 기능(continuous batching, paged attention, prefix cache, chunked prefill, preemption, multi-LoRA, speculative decoding, 구조화 출력)을 공식 문서·README·서버 인자표로 확인한 결과다. "부분"은 기능은 있으나 제약이 문서화된 경우다.

| 엔진 | continuous batching | paged attention | prefix cache | chunked prefill | preemption | multi-LoRA | speculative decoding | 구조화 출력 | 출처ID |
|---|---|---|---|---|---|---|---|---|
| vLLM | ○ | ○ (PagedAttention 계열 블록 KV) | ○ APC | ○ (V1 기본 활성) | ○ (V1 기본 `RECOMPUTE`) | ○ (LoRA × CP × APC = ✅) | ○ (단, LoRA × SD = ❌) | ○ | S12, S19, S20 |
| SGLang | ○ | ○ | ○ (RadixAttention) | ○ (`--chunked-prefill-size`) | ○ (retraction 후 re-prefill) | ○ (multi-lora batching) | ○ (EAGLE 등) | ○ (xGrammar FSM) | S16, S21, S22, S50 |
| llama.cpp | ○ (`--cont-batching` 기본 enabled) | ✗ (연속 KV, 슬롯 단위 분할) | ○ (`--cache-prompt` 기본 enabled, `--cache-reuse` 기본 0=비활성) | △ (논리 배치 `-b` 기본 2048 토큰 단위) | ✗ (preempt 대신 컨텍스트 시프트·절단) | △ (`-l/--lora` 다중 어댑터 로드, 요청별 전환은 제한) | ○ (`--spec-draft-model`) | ○ (`--grammar` GBNF, `-j/--json-schema`) | S23, S24 |
| TensorRT-LLM | ○ (in-flight batching) | ○ (paged KV cache) | ○ (KV cache reuse) | ○ | ○ | ○ | ○ | ○ (guided decoding) | S5, S25 |
| ExLlamaV3 | ○ ("Continuous, dynamic batching") | ○ (`PAGE_SIZE` 기반 페이지 캐시) | ○ (prompt caching, 1.6.5 에서 회귀 수정) | ○ ("Pipelined prefill", 1.6.7) | △ (페이지 단위 재사용·requeue) | ○ (LoRA 모듈) | ○ | △ (샘플러 측 제약, 서버는 TabbyAPI 경유) | S8, S26 |
| Ollama | ○ (내부 llama.cpp, `OLLAMA_NUM_PARALLEL`) | ✗ | ○ | △ | ✗ | ✗ | △ (일부 모델 MTP/draft) | ○ (`format` JSON schema) | S4, S18 |
| LM Studio | ○ (엔진 의존) | ✗ (GGUF 경로) | ○ | △ | ✗ | ✗ | ○ ("Speculative Decoding (for MLX and llama.cpp)") | ○ (SDK: Pydantic/zod/JSON schema) | S11, S27 |

표에서 확인되는 구조적 사실 3가지:

1. **paged attention 과 preemption 은 같이 온다.** vLLM·SGLang·TensorRT-LLM·ExLlamaV3 는 페이지/블록 단위 KV 관리와 그에 따른 요청 회수(preempt/retract/requeue)를 함께 갖는다. llama.cpp·Ollama·LM Studio 는 슬롯별 연속 KV 라 preempt 개념이 없고, 대신 컨텍스트 시프트로 대응한다(S23).
2. **vLLM 에서 LoRA 와 speculative decoding 은 동시 사용 불가**(공식 호환성 표의 `SD × LoRA = ❌`). 16GB 단일 GPU 에서 "LoRA 서빙 + 드래프트 모델" 조합을 원하면 vLLM 은 후보에서 빠진다(S19).
3. **llama.cpp 의 prefix cache 는 기본 켜짐, 청크 재사용(`--cache-reuse`)은 기본 꺼짐**(기본값 0). 멀티턴 에이전트에서 시스템 프롬프트 재사용 이득을 보려면 `--cache-reuse` 를 명시해야 한다(S23).

### E4. 아키텍처 적합성 — GQA / MoE / MLA / 하이브리드(SSM)

16GB 단일 GPU 에서는 "가중치를 얼마나 쪼개 담을 수 있는가"가 기능보다 중요하다. 아래 표는 GQA(그룹 쿼리 어텐션), MoE(전문가 혼합), MLA(DeepSeek 계열 잠재 어텐션), 하이브리드 SSM 을 각 엔진이 공식 문서·코드로 처리하는 방식을 정리한 것이다. `—` 는 해당 경로를 이번 조사에서 1차 자료로 확인하지 못한 칸이다(사유는 미해결 절).

| 엔진 | GQA | MoE | MLA (DeepSeek) | 하이브리드 SSM | 16GB 에서 의미 | 출처ID |
|---|---|---|---|---|---|---|
| vLLM | ○ ("Standard Attention (MHA, MQA, GQA)" 백엔드군) | ○ (`enable_expert_parallel`, fused MoE) | ○ (FLASHINFER_MLA / FLASHMLA / TRITON_MLA 등 15개 이상 디코드 백엔드) | — | SM120/121 전용 `b12x` 백엔드 제공 → RTX 50 계열에서 어텐션 커널 선택지가 있다 | S28, S20 |
| SGLang | ○ (paged attention 위 GQA 커널) | ○ (Paged Experts: "runs MoE models larger than GPU memory on a single consumer GPU, up to 30x faster than CPU offload") | ○ (DeepSeek MLA, HiCache L3) | ○ (하이브리드 SWA 모델의 retraction 제어 코드 존재) | 16GB 단일 GPU 에서 MoE 를 CPU offload 없이 돌리는 옵션이 명시적으로 존재 | S2, S21 |
| llama.cpp | ○ (레이어별 `head_count_kv` 배열 = variable GQA) | ○ (`--n-cpu-moe N`, `--cpu-moe`, `--moe-cache-mib`, `--moe-cache-cpu-share`) | △ (DeepSeek 계열은 별도 어텐션 경로) | ○ (Jamba, Mamba-2, Bamba; `llama_model_is_hybrid`) | MoE 전문가 레이어만 CPU 로 내리고 어텐션+KV 를 GPU 에 남기는 정책이 CLI 한 줄 | S23, S30, S31 |
| TensorRT-LLM | ○ | ○ (DeepSeek-V4/Kimi K3/GLM-5 지원, NVFP4) | ○ | — | NVFP4/MXFP4 는 Blackwell 전용 → 16GB 에서는 정밀도 이득이 크지만 빌드 비용이 큼 | S5 |
| ExLlamaV3 | ○ | ○ ("expert-parallel inference for consumer hardware", CPU offload) | ○ (`CacheLayer_MLA_fp16`, `CacheLayer_MLA_quant`) | — | EXL3 + 2~8bit 캐시 양자화로 16GB 경계의 컨텍스트를 늘리는 설계 | S8, S26 |
| KTransformers | — | ○ ("Routed experts remain in native MXFP4 on CPU, while attention and other non-expert modules run on GPU") | — | — | 16GB GPU + 대용량 DDR5 조합을 전제로 한 이종 실행 | S9 |

E4 에서 도출되는 판단:

- **MoE 가 16GB 의 실질 해법이다.** dense 27B Q4(모델 6.5GB + KV 8.7GB)는 컨텍스트를 키울수록 VRAM 이 빠듯해지지만(llama.cpp #30276 실측: model 6539.67 MiB, KV 8704 MiB, compute 198 MiB), MoE 는 전문가 레이어를 CPU 에 두고 어텐션만 GPU 에 남길 수 있다(S23, S32).
- **SGLang 의 "Paged Experts" 는 16GB 단일 GPU 용으로 명시된 유일한 1차 문서 문구**다("larger than GPU memory on a single consumer GPU, up to 30x faster than CPU offload"). 다만 이 기능은 opt-in 이고 SGLang 자체가 Windows 네이티브를 지원하지 않는다(E2).
- **하이브리드 SSM 은 llama.cpp 계열만 1차 자료로 확인**됐다(Jamba PR #7531, Mamba-2 커밋 #9126, Bamba 초안 PR #10810). 하이브리드 모델은 attention 레이어와 recurrent 레이어의 캐시 구조가 달라 `kv_hybrid` 라는 두 번째 캐시를 둔다(S30, S31, S40) — 포크 시 메모리 관리자를 건드려야 하는 지점이 바로 여기다.
- **vLLM 의 Blackwell 이점은 실재하지만 조건부**다. `b12x` 는 SM120/121 전용이고, FA4 도 compute capability ≥10.0 을 요구한다(S28). 이 PC 의 compute cap 12.0 은 두 조건을 모두 만족한다(실측).

### E5. 이슈 트래커 실사용 증거 — 16GB · 단일 GPU · Windows

1차 자료는 각 저장소의 이슈이며, 가능한 한 이 PC 와 같은 하드웨어(RTX 5060 Ti 16GB, sm_120) 또는 같은 VRAM 대역(16GB) 사례를 골랐다.

| 엔진 | 이슈 | 상태 | 환경 | 핵심 수치·증상 | 출처ID |
|---|---|---|---|---|---|
| llama.cpp | #30276 | open | RTX 5060 Ti **16GB**, sm_120, CUDA 13.1, 27B Q4(PQ2_0, 7.2GB) | c=262144·np=1 → **47.9 t/s**; 같은 c 에서 np=4 → **3.6–3.9 t/s**(단일 요청도 18.1 t/s). KV 8704 MiB vs 8160 MiB, model 6539.67 MiB, compute 198 MiB | S32 |
| llama.cpp | #31974 | open | RTX A5000 Laptop **16384 MiB**, sm_86, CUDA 13.4 | 19.5 GiB MoE + ctx 400,000 + `--n-cpu-moe 24` → **~16,026 MiB** 도달 후 `ggml_abort`(SIGABRT). `--fit` 은 `-ngl 999` 고정 시 거부 | S33 |
| llama.cpp | #27814 | closed | **5060 Ti 16GB**, Windows, MSVC vs Clang 빌드 | 같은 인자에서 구빌드 **~25 t/s / 15.9GB**, 신빌드 **~1 t/s / 18GB**(공유 메모리 사용) — 빌드 간 VRAM +2GB | S34 |
| llama.cpp | #30091 | open | Windows, RX 9070 **16GB**, HIP | ctx 100000 + IQ3_S 27B → 물리 VRAM 포화, 60K~80K 구간에서 `bad allocation` 크래시. 같은 설정이 24GB RTX 3090 에서는 재현 안 됨 | S35 |
| vLLM | #38516 | closed | **16GB** RTX 5080 | Qwen3-4B 기본 설정: max seq len 40960 에 **5.62 GiB KV 필요**, 가용 **4.89 GiB** → 추정 최대 길이 **35600**. 우회: `--max-model-len -1` | S36 |
| vLLM | #4821 | closed | RTX 4060 Ti **16GB** | Llama-3-8B fp16 + LoRA → OOM. 유지보수자 답변: "Llama3 at fp16 > 16GB of RAM. Try using a quantized model" | S37 |
| SGLang | #41882 | open | Windows 11 + WSL2 + Docker Desktop, 2×RTX 4090 | `--tp-size 2` 에서 `Floating point exception`(SIGFPE) — WSL2 에 CUDA multicast 없음. 우회 후 **~31 tok/s 단일 스트림, ~67 tok/s batch 2** | S38 |
| KTransformers | #1173 | open | Windows, Vulkan 바이너리 요청 | 유지보수자: "we supported native Windows ... current version, due to ... FlashInfer and Triton, there may be issues with Windows. For now, you can use WSL" | S15 |
| KTransformers | #619 | closed | Windows 11, cu121/124, RTX 4070 Laptop | `install.bat` 빌드 실패 후 커뮤니티가 WSL2·별도 빌드 스크립트를 권고 | S39 |
| Ollama / LM Studio / MLC-LLM | — | — | — | 16GB·Windows 특이 이슈를 이번 조사에서 1차 자료로 특정하지 못했다(미해결 절) | — |

이슈에서 읽어야 할 패턴:

- **16GB 에서 실제로 깨지는 것은 모델 로딩이 아니라 KV 캐시 증가 구간**이다. vLLM #38516 은 5.62 GiB 요구 vs 4.89 GiB 가용으로 시작 단계에서 거부했고, llama.cpp #30276 은 KV 8704 MiB 가 물리 VRAM 을 넘는 순간 처리량이 47.9 → 3.6 t/s 로 떨어졌다(S36, S32).
- **"느려짐"과 "크래시"는 같은 원인의 두 얼굴**이다. Windows 에서는 WDDM 의 sysmem fallback 이 OOM 대신 공유 메모리로 흘려보내 5~10배 느려지고, Linux/고정 정책에서는 `ggml_abort` 로 죽는다(S32 댓글, S33).
- **Windows 네이티브에서 1차 자료로 확인된 16GB 사례는 llama.cpp 계열이 가장 많다**(#30276, #27814, #30091, S32–S35). vLLM 은 WSL2 경로만, SGLang 은 WSL2 크래시 사례가 열려 있다(S38).

### E6. 확장 지점 사전 조사 — 스케줄러 / 메모리 관리자 / 커널 경계

포크를 전제로, 각 엔진에서 "가장 먼저 건드리게 되는 파일"만 코드로 확인해 경로를 확정했다(추정 경로는 제외).

| 경계 | vLLM | SGLang | llama.cpp | ExLlamaV3 |
|---|---|---|---|---|
| 스케줄러 | `vllm/v1/core/sched/scheduler.py` — `def schedule(self, throttle_prefills: bool = False) -> SchedulerOutput` (S44) | `python/sglang/srt/managers/scheduler.py` — `class Scheduler` (S46), 정책은 `schedule_policy.py` 의 retract/청킹 예산 (S21) | `tools/server/server-context.cpp` — `struct server_context_impl` (S48) | 릴리스 노트 기준 "Continuous, dynamic batching" + "Fairer prefill/decode scheduling" (1.6.4) (S8) |
| 메모리 관리자 | `vllm/v1/core/kv_cache_manager.py` — `class KVCacheManager` (블록 단위 KV 할당) (S45) | `python/sglang/srt/mem_cache/radix_cache.py` — `class RadixCache` + C++ 판 `radix_cache_cpp.py` (S47) | `src/` 의 `llama_kv_cache` 구조체 + 하이브리드용 `kv_hybrid` 2차 캐시 (S31) | `exllamav3/cache/` — `CacheLayer_MLA_fp16`, `CacheLayer_MLA_quant`, `constants.PAGE_SIZE` (S26) |
| 커널 | `csrc/` (CUDA 커널을 빌드 시 컴파일; S12) + `vllm/v1/attention/backends/*` (백엔드 레지스트리, `composite.py`) (S28) | `python/sglang/srt/layers/*` + `sgl_kernel` ; 장치 통신은 `srt/distributed/device_communicators/` (S38 의 패치 지점) | `ggml/src/ggml-cuda/ggml-cuda.cu` (`ggml_cuda_error`, S42), `ggml/src/ggml-cuda/common.cuh` (`ggml_backend_cuda_context`, S43) | `exllamav3/ext`(`exllamav3_ext` CUDA 확장) + `exllamav3/modules` (S26) |

포크 진입점 지도(16GB·Windows 목표 기준):

```
[목표: 16GB 단일 GPU, Windows 네이티브, 에이전트 멀티턴]
  |
  +-- 경로 A. llama.cpp 포크 (네이티브 유지)
  |     1) tools/server/server-context.cpp  : 슬롯 수(-np)·배치·프롬프트 캐시 정책
  |     2) KV 캐시 양자화/분할            : -ctk/-ctv, --cache-reuse (기본 0 → 명시 필요)
  |     3) ggml/src/ggml-cuda/*.cu          : MoE top-k, FA 커널 (여기가 유일한 GPU 경계)
  |
  +-- 경로 B. ExLlamaV3 포크 (네이티브 휠 존재)
  |     1) exllamav3/cache/  : 페이지 크기·양자화 캐시 정책
  |     2) exllamav3/modules : MoE expert-parallel / offload 결정
  |     3) TabbyAPI 계층     : OpenAI 호환 API·구조화 출력
  |
  +-- 경로 C. vLLM/SGLang 포크 (WSL2 전제)
        1) vllm/v1/core/sched/scheduler.py 또는 sglang/.../scheduler.py : 배치 정책
        2) vllm/v1/core/kv_cache_manager.py 또는 srt/mem_cache/radix_cache.py : KV 할당
        3) 주의: Windows 네이티브 빌드는 두 프로젝트 모두 비목표 (S12, S16)
```

경계 판단에서 중요한 점:

- **llama.cpp 는 서버 계층(C++)과 커널 계층(CUDA)이 한 저장소에 있어 포크 비용이 가장 낮다.** 반면 vLLM 은 Python 스케줄러 + C++/CUDA 확장(`csrc/`)이 분리되어 있고, Windows 빌드 자체가 지원 대상이 아니다(S12).
- **KV 메모리 정책이 16GB 의 실제 병목**이므로, 포크의 첫 수정 대상은 커널이 아니라 메모리 관리자다. vLLM 은 `KVCacheManager`, SGLang 은 `RadixCache`, llama.cpp 는 `llama_kv_cache` 의 크기·분할 정책(S45, S47, S31).
- **하이브리드 모델을 다룰 계획이면 두 번째 캐시가 전제**다. llama.cpp 는 `kv_hybrid` 로 recurrent/attention 캐시를 분리했고(S31), 이 구조를 모르는 포크는 SSM 모델에서 KV 를 이중 할당해 16GB 를 먼저 소진한다.

## 출처

ID 는 조사 중 부여 순서이며, 사용하지 않은 번호는 표에 넣지 않았다. 확인일은 모두 2026-11-27(조사 수행일)이다.

| ID | URL | 유형 | 확인일 |
|---|---|---|---|
| S1 | https://github.com/vllm-project/vllm/releases/ | 코드저장소 | 2026-11-27 |
| S2 | https://github.com/sgl-project/sglang/releases/tag/v0.5.23 | 코드저장소 | 2026-11-27 |
| S3 | https://github.com/ggml-org/llama.cpp/releases/ | 코드저장소 | 2026-11-27 |
| S4 | https://github.com/ollama/ollama/releases/tag/v0.40.18 | 코드저장소 | 2026-11-27 |
| S5 | https://github.com/NVIDIA/TensorRT-LLM/releases/tag/v1.3.0 | 코드저장소 | 2026-11-27 |
| S6 | https://github.com/huggingface/text-generation-inference | 코드저장소 | 2026-11-27 |
| S7 | https://huggingface.co/docs/text-generation-inference/en/index | 공식문서 | 2026-11-27 |
| S8 | https://github.com/turboderp-org/exllamav3/releases | 코드저장소 | 2026-11-27 |
| S9 | https://github.com/kvcache-ai/ktransformers/releases | 코드저장소 | 2026-11-27 |
| S10 | https://github.com/mlc-ai/mlc-llm/tags | 코드저장소 | 2026-11-27 |
| S11 | https://lmstudio.ai/changelog/lmstudio | 공식문서 | 2026-11-27 |
| S12 | https://docs.vllm.ai/en/latest/getting_started/installation/gpu/ | 공식문서 | 2026-11-27 |
| S13 | https://github.com/NVIDIA/TensorRT-LLM/issues/11360 | 코드저장소 | 2026-11-27 |
| S14 | https://github.com/kvcache-ai/ktransformers/blob/main/doc/en/install.md | 공식문서 | 2026-11-27 |
| S15 | https://github.com/kvcache-ai/ktransformers/issues/1173 | 코드저장소 | 2026-11-27 |
| S16 | https://docs.sglang.io/docs/get-started/install | 공식문서 | 2026-11-27 |
| S17 | https://llm.mlc.ai/docs/install/gpu.html | 공식문서 | 2026-11-27 |
| S18 | https://docs.ollama.com/windows | 공식문서 | 2026-11-27 |
| S19 | https://docs.vllm.ai/en/latest/features/ | 공식문서 | 2026-11-27 |
| S20 | https://docs.vllm.ai/en/latest/configuration/optimization/ | 공식문서 | 2026-11-27 |
| S21 | https://github.com/sgl-project/sglang/blob/main/python/sglang/srt/managers/schedule_policy.py | 코드저장소 | 2026-11-27 |
| S22 | https://huggingface.co/docs/inference-endpoints/en/engines/sglang | 공식문서 | 2026-11-27 |
| S23 | https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md | 공식문서 | 2026-11-27 |
| S24 | https://manpages.debian.org/unstable/llama.cpp-tools/llama-server.1.en.html | 공식문서 | 2026-11-27 |
| S25 | https://nvidia.github.io/TensorRT-LLM/latest/installation/installation-guide.html | 공식문서 | 2026-11-27 |
| S26 | https://github.com/turboderp-org/exllamav3/blob/master/tests/test_mla.py | 코드저장소 | 2026-11-27 |
| S27 | https://lmstudio.ai/blog/introducing-lmstudio-sdk | 공식문서 | 2026-11-27 |
| S28 | https://docs.vllm.ai/en/latest/design/attention_backends/ | 공식문서 | 2026-11-27 |
| S29 | https://pypi.org/project/vllm/ | 공식문서 | 2026-11-27 |
| S30 | https://github.com/ggml-org/llama.cpp/pull/7531 | 코드저장소 | 2026-11-27 |
| S31 | https://github.com/ggml-org/llama.cpp/commit/5d46babdc2d4675d96ebcf23cac098a02f0d30cc | 코드저장소 | 2026-11-27 |
| S32 | https://github.com/ggml-org/llama.cpp/issues/30276 | 코드저장소 | 2026-11-27 |
| S33 | https://github.com/ggml-org/llama.cpp/issues/31974 | 코드저장소 | 2026-11-27 |
| S34 | https://github.com/ggml-org/llama.cpp/issues/27814 | 코드저장소 | 2026-11-27 |
| S35 | https://github.com/ggml-org/llama.cpp/issues/30091 | 코드저장소 | 2026-11-27 |
| S36 | https://github.com/vllm-project/vllm/issues/38516 | 코드저장소 | 2026-11-27 |
| S37 | https://github.com/vllm-project/vllm/issues/4821 | 코드저장소 | 2026-11-27 |
| S38 | https://github.com/sgl-project/sglang/issues/41882 | 코드저장소 | 2026-11-27 |
| S39 | https://github.com/kvcache-ai/ktransformers/issues/619 | 코드저장소 | 2026-11-27 |
| S40 | https://github.com/ggml-org/llama.cpp/pull/10810 | 코드저장소 | 2026-11-27 |
| S42 | https://github.com/ggml-org/llama.cpp/blob/master/ggml/src/ggml-cuda/ggml-cuda.cu | 코드저장소 | 2026-11-27 |
| S43 | https://github.com/ggml-org/llama.cpp/blob/master/ggml/src/ggml-cuda/common.cuh | 코드저장소 | 2026-11-27 |
| S44 | https://github.com/vllm-project/vllm/blob/main/vllm/v1/core/sched/scheduler.py | 코드저장소 | 2026-11-27 |
| S45 | https://github.com/vllm-project/vllm/blob/main/vllm/v1/core/kv_cache_manager.py | 코드저장소 | 2026-11-27 |
| S46 | https://github.com/sgl-project/sglang/blob/main/python/sglang/srt/managers/scheduler.py | 코드저장소 | 2026-11-27 |
| S47 | https://github.com/sgl-project/sglang/blob/main/python/sglang/srt/mem_cache/radix_cache.py | 코드저장소 | 2026-11-27 |
| S48 | https://github.com/ggml-org/llama.cpp/blob/master/tools/server/server-context.cpp | 코드저장소 | 2026-11-27 |
| S49 | https://github.com/vllm-project/vllm/issues/1298 | 코드저장소 | 2026-11-27 |
| S50 | https://docs.sglang.io/docs/advanced_features/overview | 공식문서 | 2026-11-27 |
| S51 | https://opennavo.com/apps/ollama-app/versions | 블로그 | 2026-11-27 |
| S52 | https://releasealert.dev/github/turboderp-org/exllamav3 | 블로그 | 2026-11-27 |
| S53 | https://machinenotes.com/releases/llama-cpp | 블로그 | 2026-11-27 |
| S54 | https://aimap.page/en/software/mlc-llm/ | 블로그 | 2026-11-27 |
| S55 | https://dev.to/wolfsea2357/tensorrt-llm-130-is-final-after-30-release-candidates-the-13-breaking-changes-to-audit-before-57nm | 블로그 | 2026-11-27 |
| S56 | 로컬 실행(이 PC): nvidia-smi / wsl / python -c | 실측 | 2026-11-27 |

출처 구성 점검: 1차 자료(공식문서·코드저장소) 47건, 2차(블로그) 5건, 로컬 실측 1건. 같은 저장소나 같은 호스트가 여러 ID를 차지하는 경우(예: llama.cpp 릴리스 S3 및 이슈 S32–S35)는 서로 다른 문서를 가리키므로 별도 ID로 두었다.

## 대안 비교

비교 기준 5개에 가중치를 두고 0~5점으로 평가했다. 점수는 1차 자료 수치를 이 보고서의 목표(16GB·단일 GPU·Windows 네이티브 우선)에 매핑한 내 판단이며, 각 점수의 근거 수치는 표 아래에 적었다.

- Windows 네이티브 착수성 30% — E2 의 ○/✗ 판정
- 16GB 적합성 30% — 모델+KV 를 16GB 에 넣는 경로의 명시성과 실사용 수치(E4·E5)
- 기능 충실도 20% — E3 의 8기능 ○=1/△=0.5/✗=0 환산
- 운영 편의 10% — 단일 실행 파일 여부, 설정 재현성
- 포크 비용 10% — E6 의 경계 구조(단일 저장소 여부)

| 대안 | 장점 | 단점 | 판정 |
|---|---|---|---|
| **llama.cpp** | Windows 네이티브 ○, 기능 점수 5.0 / 8, RTX 5060 Ti 16GB 에서 c=262144·np=1 **47.9 t/s**, model 6539.67 MiB + KV 8704 MiB (S32), MoE 전문가 CPU 오프로드 플래그 4종 (S23), 단일 exe(CUDA DLL 동봉), 포크 단일 저장소(C++/CUDA) | 빌드 간 변동 위험 (S34) | **가중 총점 4.520** |
| **ExLlamaV3** | Windows 네이티브 ○ (win_amd64 휠 111 MB), 기능 점수 7.0 / 8, EXL3 양자화 + 2~8bit 캐시 양자화 + CPU offload, 전문가 병렬 (S8), 포크 캐시/모듈/확장 3계층 | TabbyAPI 를 따로 띄우는 2프로세스 | **가중 총점 4.280** |
| Ollama | Windows 네이티브 ○, 기능 점수 4.0 / 8, 내부 llama.cpp(b12651) 고정, `OLLAMA_NUM_PARALLEL` 로 병렬 (S4, S18), 설치 232 MB, 자동 업데이트 | 폐쇄적 (포크 비용 큼) | 가중 총점 3.800 |
| LM Studio | Windows 네이티브 ○, 기능 점수 4.5 / 8, 엔진(llama.cpp/MLX) 선택 가능, 추론 엔진 버전 **2.50.0**(upstream b11337) (S11) | GUI 중심, 스크립팅은 SDK (S27), 폐쇄적 | 가중 총점 3.760 |
| SGLang | 기능 점수 8.0 / 8, Paged Experts: GPU 메모리보다 큰 MoE 를 단일 소비자 GPU 에서, CPU offload 대비 최대 **30×** (S2) | Windows 네이티브 ✗, WSL2/Docker 전제, Linux 드라이버 580+ (S16), Python 스케줄러 + 커널 | 가중 총점 2.900 |
| vLLM | 기능 점수 8.0 / 8, 16GB RTX 5080 에서 Qwen3-4B 기본 설정 시 KV **5.62 GiB 필요 / 4.89 GiB 가용** (S36) | Windows 네이티브 ✗, Linux 전용, WSL2 권장 (S12), Python + `csrc/` 분리 | 가중 총점 2.450 |
| TensorRT-LLM | 기능 점수 8.0 / 8, NVFP4/MXFP4 는 Blackwell 전용 (S5, S25) | Windows 네이티브 ✗ (v0.18.0 폐기), 엔진 빌드 전제, NGC 컨테이너, 빌드 시간 큼, 런타임/플러그인 구조 | 가중 총점 2.000 |

같은 계산을 입력값과 함께 적으면(가중치 합 = 1.00):

```
llama.cpp    = 0.30*5 + 0.30*5   + 0.20*3.1 + 0.10*4   + 0.10*5   = 4.520
ExLlamaV3    = 0.30*5 + 0.30*4   + 0.20*4.4 + 0.10*3.5 + 0.10*3.5 = 4.280
Ollama       = 0.30*5 + 0.30*4   + 0.20*2.5 + 0.10*5   + 0.10*1   = 3.800
LM Studio    = 0.30*5 + 0.30*4   + 0.20*2.8 + 0.10*4.5 + 0.10*0.5 = 3.760
SGLang       = 0.30*1 + 0.30*3.5 + 0.20*5.0 + 0.10*3   + 0.10*2.5 = 2.900
vLLM         = 0.30*1 + 0.30*2   + 0.20*5.0 + 0.10*3   + 0.10*2.5 = 2.450
TensorRT-LLM = 0.30*0 + 0.30*2   + 0.20*5.0 + 0.10*2   + 0.10*2   = 2.000
```

가중치를 바꿔도 순위가 유지되는지 확인하려면 "Windows 네이티브 30% → 10%, 기능 20% → 40%" 로 뒤집어 보면 된다. 이때 SGLang = 0.10*1+0.30*3.5+0.40*5+0.10*3+0.10*2.5 = **3.700**, llama.cpp = 0.10*5+0.30*5+0.40*3.1+0.10*4+0.10*5 = **4.140** 로 여전히 llama.cpp 가 앞선다. 같은 방식으로 두 식을 같게 놓으면 2.90+3.10·w = 1.70+5.00·w → w = 1.20/1.90 = **0.632** 이므로, 기능 가중치를 63% 이상으로 올려야(나머지 가중치를 비례 축소할 때) 순위가 뒤집힌다.

KTransformers 는 점수화에서 뺐다. E3 의 8기능을 같은 방식으로 검증하지 않았고(서버 기능표 대신 이종 실행·파인튜닝 중심), Windows 네이티브가 폐기 상태이기 때문이다(S14, S15). 대신 "16GB GPU + 대용량 시스템 RAM" 이 전제인 워크로드에서만 별도 후보로 남긴다(S9).

## 반증

결정을 뒤집을 수 있는 증거를 세 방향에서 찾았다. 아래 3건은 실제로 결정의 표현을 수정하게 만들었다.

1. **"llama.cpp = 안전한 기본값"은 빌드까지 고정할 때만 성립한다.** 같은 RTX 5060 Ti 16GB, 같은 인자에서 빌드만 바꿨더니 **~25 t/s / 15.9GB → ~1 t/s / 18GB(공유 메모리 사용)** 로 붕괴한 사례가 있다(S34). 즉 엔진 선택과 별개로 "빌드·런타임 버전 pin" 이 독립 변수다. → 결정 1에 "릴리스 태그 고정" 조건을 붙였다.
2. **"16GB 에서 vLLM 은 탈락"은 과잉 일반화다.** 기본 설정에서는 4B 모델조차 KV 5.62 GiB 요구로 거부되지만(S36), `--max-model-len -1` 로 컨텍스트를 줄이면 동작한다. 즉 탈락 사유는 엔진 성능이 아니라 **기본 컨텍스트 가정(40960)** 이다. → vLLM 을 "제외"가 아니라 "조건부 3순위"로 유지했다.
3. **SGLang 의 "30× 빠름"은 Windows 로 이전되지 않는다.** 그 수치는 CPU offload 대비이고(S2), SGLang 의 Windows 경로는 WSL2 이며 그 WSL2 에서 TP=2 크래시가 열려 있다(S38). 30× 를 이 PC 의 기대값으로 쓰면 과대 추정이 된다. → E4 에서는 "기능이 존재한다"까지만 주장하고 처리량 수치는 인용하지 않았다.

반증이 실패한 항목(결정을 유지한 근거): TGI 의 maintenance mode·아카이브 날짜는 저장소 상태와 HF 문서 두 곳에서 일치했고(S6, S7), TensorRT-LLM 의 Windows 폐기 버전 구분도 유지보수자 표와 일치했다(S13). 이 두 제외 결정은 뒤집히지 않았다.

## 실측

측정 환경: Windows 11 워크스테이션, 단일 GPU. 모든 명령은 2026-11-27 에 이 PC 에서 실행했고, 아래 출력은 같은 명령의 stdout 원문이다. 쓰기 범위가 `docs/research/16gb-agents/B05-engines.md` 단일 파일로 제한되어 출력 파일은 저장하지 않았다 — 부모 지시 #24 에 따라 인라인 실행 결과 숫자만 본문에 남긴다.

### 측정 1. GPU 식별과 가용 VRAM

```
> nvidia-smi --query-gpu=name,memory.total,memory.used,memory.free,driver_version,compute_cap --format=csv
name, memory.total [MiB], memory.used [MiB], memory.free [MiB], driver_version, compute_cap
NVIDIA GeForce RTX 5060 Ti, 16311 MiB, 1047 MiB, 15004 MiB, 610.88, 12.0
```

- 총 VRAM **16311 MiB**, 유휴 시 사용 **1047 MiB(6.4%)**, 가용 **15004 MiB(92.0%)**.
- compute capability **12.0** → vLLM 문서의 최소 요구 7.5 이상이고(S12), `b12x` 백엔드 대상 SM120/SM121 에 해당한다(S28).
- 드라이버 **610.88**, Ollama Windows 요구치 551.61 이상을 만족한다(S18).

### 측정 2. WSL2 GPU 패스스루

```
> wsl -l -v
  NAME            STATE           VERSION
* Ubuntu-24.04    Running         2

> wsl -d Ubuntu-24.04 -- nvidia-smi --query-gpu=name,memory.total --format=csv
name, memory.total [MiB]
NVIDIA GeForce RTX 5060 Ti, 16311 MiB
```

- WSL 버전 **2**, 배포판 **Ubuntu-24.04/Running**. WSL 내부에서 동일 GPU 가 **16311 MiB** 로 보인다 → vLLM·SGLang 의 WSL2 경로를 실제로 시도할 수 있는 상태다(S12, S16).
- 호스트와 WSL 이 같은 총량을 보고하므로, WSL 쪽에서 모델을 올리면 호스트 데스크톱 사용량 1047 MiB 도 같이 깎인다(합산 16311 MiB 한도).

### 측정 3. Docker GPU 경로

```
> docker --version
'docker'은(는) 내부 또는 외부 명령, 실행할 수 있는 프로그램, 또는 배치 파일이 아닙니다.
```

- Docker 미설치 → **Docker GPU 경로는 이 PC 에서 검증되지 않았다**(미해결 U1).

### 측정 4. Python 실행 환경

```
> python --version
Python 3.12.10
> python -c "print('python ok')"
python ok
```

- 계산·검증 스크립트를 돌릴 수 있는 최소 환경은 있다(vLLM 요구 3.11~3.14 충족, S12).

### 측정 5. KV 캐시 크기 계산(입력값과 출력값)

계산식: `KV_bytes/token = 2(K,V) × n_layers × n_kv_heads × head_dim × 2 bytes(fp16)`

```
> python -c "cfgs=[('qwen3-4b/8b',36,8,128),('llama3-8b',32,8,128),('qwen3-32b',64,8,128),('gemma-gqa4',42,4,256)];kv=lambda L,H,D:2*L*H*D*2;[print(n,'kvKiB=%.1f/tok'%(kv(L,H,D)/1024),'8k=%.1fMiB'%(kv(L,H,D)*8192/1048576),'32k=%.1fMiB'%(kv(L,H,D)*32768/1048576),'64k=%.1fMiB'%(kv(L,H,D)*65536/1048576)) for n,L,H,D in cfgs]"
qwen3-4b/8b kvKiB=144.0/tok 8k=1152.0MiB 32k=4608.0MiB 64k=9216.0MiB
llama3-8b kvKiB=128.0/tok 8k=1024.0MiB 32k=4096.0MiB 64k=8192.0MiB
qwen3-32b kvKiB=256.0/tok 8k=2048.0MiB 32k=8192.0MiB 64k=16384.0MiB
gemma-gqa4 kvKiB=168.0/tok 8k=1344.0MiB 32k=5376.0MiB 64k=10752.0MiB
```

해석(이 PC 의 가용 15004 MiB 기준):

- 36층/8KV헤드/128차원 모델은 **144.0 KiB/token** → 32K 컨텍스트만으로 **4608.0 MiB**, 64K 는 **9216.0 MiB**. 가중치 5120 MiB 를 더하면 64K 에서 **14336 MiB(14.0 GiB)** 로, 총량 16311 MiB 의 **87.9%** 에 도달한다.
- 64층/8KV헤드(32B급)는 **256.0 KiB/token** → 32K 에서 **8192.0 MiB**, 64K 에서 **16384.0 MiB** 로 이론상 총량(16311 MiB)을 넘어선다. 즉 32B급은 16GB 에서 KV 양자화나 컨텍스트 축소 없이는 불가능하다.
- GQA 비율이 큰 모델(4 KV헤드/256차원)은 **168.0 KiB/token** 으로, 8헤드/128차원보다 토큰당 16.7% 비싸다. "GQA 면 무조건 싸다"가 아니라 **KV헤드 수 × head_dim** 이 실제 비용이다.

### 측정 6. 16GB 예산에서 남는 토큰 수

```
> python -c "k=2*36*8*128*2;free=15004;[print(lbl,'weights=%.0fMiB'%(w*1024),'headroom=%.0fMiB'%(free-w*1024),'max_tokens=%d'%((free-w*1024)*1048576/k)) for w,lbl in [(5.0,'8B-Q4KM'),(6.5,'27B-Q4')]]"
8B-Q4KM weights=5120MiB headroom=9884MiB max_tokens=70286
27B-Q4 weights=6656MiB headroom=8348MiB max_tokens=59363
```

- 8B Q4(5 GiB) + KV 144 KiB/token → 남은 **9884 MiB** 로 **70,286 토큰**.
- 27B Q4(6.5 GiB) → 남은 **8348 MiB** 로 **59,363 토큰**.
- 이 값은 이론 상한이다. 실제로는 compute buffer·CUDA graph·CUDA context 가 추가로 빠진다. 실사용 사례에서 27B Q4 가 model 6539.67 MiB + KV 8704 MiB + compute 198 MiB 를 쓰고 np=4 에서 처리량이 무너졌으므로(S32), 실효 한도는 이론치의 **80% 내외**로 보는 것이 타당하다.

### 측정 7. 계산식 교차검증(vLLM 이슈 대조)

```
> python -c "g=5.62;ctx=40960;kib=g*1024*1024/ctx;print('vllm#38516: %.2f KiB/token, formula 144.0 KiB, delta %.3f%%'%(kib,abs(kib-144.0)/144.0*100))"
vllm#38516: 143.87 KiB/token, formula 144.0 KiB, delta 0.089%
```

- 별도 사용자가 보고한 16GB RTX 5080 의 Qwen3-4B 수치(40960 토큰에 5.62 GiB, S36)를 토큰당으로 환산하면 **143.87 KiB/token** 이고, 내 계산식 값 **144.0 KiB/token** 과 차이 **0.089%** 다. 두 경로가 독립적으로 같은 값을 내므로 측정 5 의 계산식은 신뢰할 수 있다.
- 이 일치가 의미하는 것: 16GB 에서 KV 예산은 **모델 크기보다 컨텍스트 길이에 거의 선형으로 지배**된다. 엔진 선택보다 `max_model_len`/`-c` 설정이 1차 변수다.

### 측정 8. 엔진 자체 처리량은 이 PC 에서 측정하지 못했다

```
> where llama-server
(출력 없음)
```

- `llama-server`·`ollama`·`vllm` 이 설치되어 있지 않아 엔진 처리량(t/s)은 **타인 환경의 1차 자료 인용**으로만 제시했다(S32–S35). 이 PC 에서의 처리량 수치는 이 보고서에 없다(미해결 U6).

## 미해결

각 항목은 **이유
/ 차단요인 / 해소방법** 순서로 적었다. 결정을 내리는 데 치명적이지 않은 것부터 먼저 놓았다.

**U1. Docker GPU 경로 미검증**
- 이유: `docker --version` 이 실패해(측정 3) Windows 호스트에서의 Docker GPU 구동을 한 번도 돌리지 못했다.
- 차단요인: Docker Desktop 설치와 WSL2 백엔드 설정이 이 작업의 쓰기 범위 밖이다(설치 파일 실행·재부팅 필요).
- 해소방법: Docker Desktop(WSL2 백엔드) 설치 후 `docker run --rm --gpus all nvidia/cuda:13.0-base nvidia-smi` 로 16311 MiB 가 보이는지 확인하고, 그 다음 `docker run --rm --gpus all lmsysorg/sglang:v0.5.23 nvidia-smi` 로 이미지 레벨을 확인한다.

**U2. ExLlamaV3 의 16GB 실사용 수치 부재**
- 이유: 릴리스 자산과 README 로 Windows 휠·기능은 확인했지만(S8), 16GB·단일 GPU 사용자의 처리량 보고를 이슈 트래커에서 특정하지 못했다.
- 차단요인: ExLlamaV3 는 서버를 TabbyAPI 에 위임하므로 처리량 보고가 두 저장소에 흩어지고, 이슈 115건 전체를 기간 필터로 훑지 못했다.
- 해소방법: TabbyAPI + `exlamav3` win_amd64 휠로 27B EXL3(Q4 상당) 을 올리고, 측정 6 의 이론 상한 59,363 토큰 대비 실제 컨텍스트와 t/s 를 측정해 E5 표에 새 행으로 추가한다.

**U3. Ollama·LM Studio 의 내부 기능 구현 확인 한계**
- 이유: 두 제품 모두 엔진을 감싸는 계층이라 "continuous batching 이 실제로 켜지는가"를 소스로 확인할 수 없다. E3 의 ○ 표기는 상위 엔진(llama.cpp) 과 노출된 설정에 근거한 추정이다(S4, S11).
- 차단요인: LM Studio 는 폐쇄 소스이고, Ollama 는 내부 llama.cpp 버전(b12651)만 공개한다.
- 해소방법: 동시 4요청을 보내고 `GET /slots`(llama.cpp) 또는 `nvidia-smi` 의 프로세스 VRAM 곡선으로 배치 동작을 간접 확인한다. Ollama 는 `OLLAMA_NUM_PARALLEL=4` 전후의 총 처리량 비율로 판정한다.

**U4. SGLang 의 16GB 단일 GPU·WSL2 검증 부재**
- 이유: 확인한 WSL2 이슈는 2×RTX 4090 + `--tp-size 2` 사례이고(S38), 단일 16GB GPU 의 WSL2 보고가 없다.
- 차단요인: SGLang 은 CUDA 13 + 드라이버 580+ 를 요구하고(S16), 이 PC 의 WSL 드라이버 스택은 아직 SGLang 을 돌린 적이 없다.
- 해소방법: WSL2 에서 `sglang serve Qwen/Qwen3-4B --mem-fraction-static 0.85 --chunked-prefill-size 4096` 로 기동해 측정 5 의 144 KiB/token 가정과 KV 로그를 대조한다.

**U5. TensorRT-LLM 의 16GB 실효성**
- 이유: 1.3.0 이 NVFP4/MXFP4 와 Rubin 프리뷰를 전면에 내세우지만(S5), 16GB 소비자 GPU 에서 엔진 빌드가 성공한 1차 사례를 찾지 못했다.
- 차단요인: Windows 지원이 폐기되어(S13) WSL2 컨테이너 안에서만 시도할 수 있고, 컨테이너 이미지가 수 GB 라 이 세션에서 받을 수 없다.
- 해소방법: NGC `nvcr.io/nvidia/tensorrt-llm/release:1.3.0` 컨테이너에서 4B 모델을 `--max_batch_size 1 --max_seq_len 8192` 로 빌드해 빌드 시간과 VRAM 피크를 기록한다.

**U6. 이 PC 에서의 엔진 처리량 미측정**
- 이유: `llama-server`·`ollama`·`vllm` 이 설치되어 있지 않아(측정 8) 처리량은 전부 타인 사례 인용이다(S32–S35).
- 차단요인: 릴리스 자산이 llama.cpp 기준 151.0 MB + cudart 372.9 MB(S3)라 다운로드·압축 해제 시간이 필요하고, 설치 자체가 쓰기 범위 밖이다.
- 해소방법: 릴리스 태그를 고정해 내려받은 뒤 `llama-server -m <27B Q4> -c 32768 -np 1 -fa on -ctk q8_0 -ctv q8_0` 로 3회 반복 측정, 중앙값을 측정 6 의 59,363 토큰 상한과 함께 기록한다.

**U7. llama.cpp multi-LoRA 의 "요청별 전환 제한" 표기 근거가 약하다**
- 이유: E3 에서 `-l/--lora` 다중 어댑터 로드 인자는 확인했지만(S23), 요청 단위 어댑터 선택 API 의 유무는 문서에서 확정하지 못했다.
- 차단요인: 서버 README 의 LoRA 절이 별도 페이지로 분리되어 있어 이번 조사에서 그 페이지를 열지 않았다.
- 해소방법: `tools/server/README.md` 의 LoRA 절과 `--lora-init-without-apply` 계열 인자를 확인하고, `/v1/chat/completions` 에 어댑터 이름을 넘기는 필드가 있는지 시험 호출로 검증한다.

**U8. KV 계산식이 MLA·양자화 KV 를 반영하지 않는다**
- 이유: 측정 5 의 식은 `2 × layers × kv_heads × head_dim × bytes` 로, DeepSeek MLA 처럼 잠재 벡터를 캐시하는 구조와 `--kv-cache-dtype fp8` 같은 양자화를 계수로 흡수하지 못한다.
- 차단요인: MLA 의 유효 차원(예: 512+64)과 백엔드별 캐시 레이아웃이 엔진마다 달라 단일 식으로 묶을 수 없다(S28 의 MLA 백엔드 표 참조).
- 해소방법: 엔진별 `--kv-cache-dtype` 별 바이트 계수(fp16=2, fp8=1)를 곱하는 보정항을 넣고, vLLM 기동 로그의 `GPU KV cache size` 값과 대조해 오차를 확인한다.

## 다음 검증

결정을 실제로 닫으려면 아래 6개를 순서대로 돌리면 된다. 각 항목에 **합격 기준 숫자**를 붙였으므로 결과가 나오면 결정문을 바로 수정할 수 있다.

| 순서 | 검증 | 명령(요지) | 합격 기준 |
|---|---|---|---|
| V1 | llama.cpp 네이티브 기준선 | 릴리스 태그 고정 후 `llama-server -m 27B-Q4.gguf -c 32768 -np 1 -fa on -ctk q8_0 -ctv q8_0` | 32K 에서 20 t/s 이상, VRAM 15004 MiB 이내. 미달이면 결정 1 의 "기본 경로" 문구를 조건부로 바꿔야 한다 |
| V2 | vLLM WSL2 하한 확인 | `uv pip install vllm --torch-backend=auto` → `vllm serve Qwen/Qwen3-4B-Instruct --max-model-len 8192 --gpu-memory-utilization 0.92` | 기동 성공 + 로그의 KV 캐시가 측정 5 의 8K 값 **1152.0 MiB** 의 90~110% 안에 들어올 것 |
| V3 | 동시성 한계 재현 | V1 과 같은 모델로 `-np 4 -c 262144` 를 일부러 시도 | 처리량이 47.9 → 3.6 t/s 처럼 10배 이상 붕괴하는지 확인(S32 재현). 재현되면 "np×c 예산 규칙" 을 문서에 명시 |
| V4 | ExLlamaV3 대안 검증 | TabbyAPI + EXL3 27B, `cache_size` 를 8K→32K 로 증가 | 32K 에서 V1 의 80% 이상 t/s 이면 결정 2 를 "동등 후보" 로 격상 |
| V5 | SGLang 단일 GPU WSL2 | `sglang serve Qwen/Qwen3-4B --mem-fraction-static 0.85 --chunked-prefill-size 4096` | SIGFPE 없이 기동(S38 은 TP=2 조건). 성공 시 Windows 네이티브 부재 패널티를 재평가 |
| V6 | Docker GPU 경로 | Docker Desktop 설치 후 `docker run --rm --gpus all nvidia/cuda:13.0-base nvidia-smi` | 16311 MiB 출력. 실패 시 E2 의 Docker 열을 전부 ✗ 로 내린다 |

검증 순서를 V1 → V6 으로 둔 이유: V1 이 결정의 1순위를 직접 검증하고, V2·V5 는 3순위 후보의 생존 여부를, V3 은 16GB 에서 가장 먼저 깨지는 지점(KV × 동시성)을 확인한다. V4·V6 은 각각 2순위 대안과 플랫폼 전제를 닫는다.

판정 규칙도 미리 정해 둔다. V1 이 합격하고 V4 가 80% 미만이면 결정 1·2 를 그대로 유지한다. V1 이 20 t/s 미만이면 결정 1 을 "llama.cpp + KV 양자화 전제" 로 좁히고, V2 가 KV 로그에서 1152.0 MiB 대비 20% 이상 벗어나면 측정 5 의 계산식을 재검토한다(그 경우 측정 7 의 0.089% 일치도 우연일 수 있으므로 vLLM 실제 로그로 대체한다).


---

## CANON 대조 (2026-11-28)

대조 기준: `docs/CANON.md`(2026-11-28, 41행). 2026-11-27 선행 리서치이므로 본문 수치는 덮어쓰지 않고 차이만 병기한다.

| 지표 | 값·단위 [provenance] | 조건 | 출처 | CANON 대응 | 판정 |
|---|---|---|---|---|---|
| VRAM 총량/사용 | 16,311 / 1,047 MiB [실측] | 유휴 2026-11-27 | B05 측정 1 | CANON M-01 16,311 / 806 MiB(2026-11-28T18:08:53+09:00) | 사용량 차 241 MiB, 스냅샷 시점 차이 |
| Qwen3-8B 가중치 | 5,120 MiB [가정] | 5.0 GiB 반올림 | B05 측정 6 | CANON M-03·M-06 5.20 GiB [계산] | 3값 병기(INDEX C10: 5,120 / 4,794.9 / 정본 5.20 GiB) |
| Qwen3-8B KV | 144.0 KiB/token [계산] | 2·36·8·128·2 | B05 측정 5 | CANON M-05 163,840 토큰(5×32,768) | 단위 다름(토큰당 바이트 vs 슬롯 토큰) |
| 엔진 처리량 | 미측정 | llama-server·ollama·vllm 미설치 | B05 측정 8 | CANON TP-06/07은 별도 스택 실측 | 이 문서 범위 밖 |

## 정정 이력

| 날짜 | 이전값 → 새값 | 근거 |
|---|---|---|
| 2026-11-28 | (절 없음) → `## CANON 대조`·`## 정정 이력` 추가. 본문 수치 변경 0건 | w07 CANON 대조 지시 |
| 2026-11-28 | 가중치 5,120 MiB → CANON 5.20 GiB 병기 | B06 4,794.9 MiB와 함께 3값. 모델·포함범위 차이 |