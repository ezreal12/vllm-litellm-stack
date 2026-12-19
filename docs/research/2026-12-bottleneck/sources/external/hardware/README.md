# 하드웨어 1차 문서 스냅샷 인덱스

- fetch일: 2026-12-02 (KST)
- 방식: NVIDIA 공식 문서/제품 페이지를 `curl` 로 HTML 저장(이 폴더의 `.html`) + 일부 페이지는 websearch highlight 로 확인.
- 실행 금지: GPU 질의, 드라이버 설치, 벤치마크, 프로파일링을 하지 않았다. 문서 값만 기록한다.

## 1. 저장 파일

| 파일 | 원본 URL | 문서 버전/날짜 | 용도 |
|---|---|---|---|
| `nvidia-rtx-5060-family.html` | https://www.nvidia.com/en-us/geforce/graphics-cards/50-series/rtx-5060-family/ | 제품 페이지 (fetch 2026-12-02) | RTX 5060 Ti/5060 스펙 |
| `nvidia-cuda-gpus.html` | https://developer.nvidia.com/cuda-gpus | fetch 2026-12-02 | compute capability 표 |
| `nvidia-wsl-user-guide.html` | https://docs.nvidia.com/cuda/wsl-user-guide/index.html | "CUDA on WSL 13.5 documentation" | WSL2 제약 |
| `nvidia-cuda-release-notes.html` | https://docs.nvidia.com/cuda/cuda-toolkit-release-notes/index.html | CUDA 13.x 문서 (fetch 2026-12-02) | CUDA 12.8/13.x, CC 12.x 이슈 |
| `nvfp4-blog.md` | https://developer.nvidia.com/blog/introducing-nvfp4-for-efficient-and-accurate-low-precision-inference/ | 2025-06-24 | NVFP4 형식/주장 |
| `rtx5090-rtx6000ada.md` | NVIDIA 제품/데이터시트 URL | fetch 2026-12-02 | 업그레이드 옵션 |
| `vllm-parallelism.md` | vLLM docs | v0.11.0 + stable delta | TP=2 요구사항 |

## 2. RTX 5060 Ti 핵심 값 (파일:줄)

- CUDA 코어 4608 (16GB 모델) / 3840 (8GB 모델): `nvidia-rtx-5060-family.html:11808-11809`
- 5th Generation Tensor Cores, 759 AI TOPS (16GB) / 614 AI TOPS (8GB): `:11819-11825`
- 메모리 16 GB / 8 GB GDDR7, 128-bit: `:11857-11864`
- 아키텍처 Blackwell: `:11874`
- NVLink (SLI-Ready) **No**: `:12015-12017`
- "Max AI performance with FP4": `:4867` (마케팅 문구)
- 전원: 1x PCIe 8-pin 또는 300 W 이상 PCIe Gen5 케이블: `:12139-12144`

## 3. compute capability

- 표의 `12.0` 행에 GeForce RTX 5090/5080/5070 Ti/5070/5060 Ti/5060/5050 이 포함된다: `nvidia-cuda-gpus.html:183-188`
- 즉 RTX 5060 Ti 는 **compute capability 12.0 = sm_120** 이다.

## 4. WSL2 제약 (파일:줄)

- CUDA 지원은 WSL 2 이상 필요, WSL 1 은 GPU 가속 불가: `nvidia-wsl-user-guide.html:173-174`
- GPU 가속은 **WDDM 모드의 GeForce/RTX** 만. TCC 모드 RTX 및 데이터센터 GPU 는 불가: `:374`
- CUDA Toolkit 13.x 는 Turing 이후 아키텍처 지원: `:375`
- Windows 11 또는 Windows 10 21H2 이상 권장: `:376`
- Unified Memory 전체 기능 미지원: `:397-401`
- Pinned system memory 가 제한되어 일부 학습 워크로드가 한계를 넘을 수 있음: `:405-406`
- root/bare metal 에서 `nvidia-smi` 경로가 다름: `/usr/lib/wsl/lib/nvidia-smi` 또는 PATH 추가: `:409-410`
- WSL 안에 Linux GPU 드라이버(`cuda-drivers`, `nvidia-open`)를 설치하면 안 됨: `:315`

## 5. CUDA/CC 12.x 관련 이슈 (파일:줄)

- CUDA 12.8 GA / 12.8 Update 1 / 12.9 GA 존재: `nvidia-cuda-release-notes.html:596-610`
- compute capability 12.0/12.1 에서 strided batched GEMM out-of-bounds read 이슈(CUDA 13.0 Update 2 이후 도입): `:1350`
- compute capability 12.0/12.1 에서 GEMV-like 연산 오답 가능(CUDA 13.3 Update 1 이후 도입): `:1352`
- "Fixed FP8 matmuls potentially failing to launch on multi-device Blackwell GeForce systems": `:1525`
- 위 이슈의 회피책으로 "run a separate process per device" 가 적혀 있다: `:1562`

## 6. 주의

- 제품 페이지의 AI TOPS/FP4 문구는 **마케팅 수치**다. 추론 tok/s 로 환산하지 않는다.
- WSL 문서 버전은 "13.5" 로, 우리가 쓸 CUDA 버전과 다를 수 있다. 버전 차이는 E-hardware 한계 절에 적는다.
- RTX 5090/6000 Ada 값은 `rtx5090-rtx6000ada.md` 에 별도 기록했다(websearch highlight 기반).
