# RTX 5090 / RTX 6000 Ada 스펙 스냅샷

- fetch일: 2026-12-02 (KST)
- 방식: websearch highlight 로 NVIDIA 공식 페이지/데이터시트의 표 값을 확인했다. 원문 HTML 전체를 저장하지는 않았다.
- 실행 금지: GPU 실측 없음.

## 1. GeForce RTX 5090

- URL: https://www.nvidia.com/en-us/geforce/graphics-cards/50-series/rtx-5090/
- 보조 URL(아키텍처 PDF): https://images.nvidia.com/aem-dam/Solutions/geforce/blackwell/nvidia-rtx-blackwell-gpu-architecture.pdf

확인된 값(verbatim highlight):

- "32 GB of super-fast GDDR7 memory"
- "NVIDIA CUDA® Cores | 21760"
- "Tensor Cores (AI) | 5th Generation 3352 AI TOPS"
- "Standard Memory Config | 32 GB GDDR7"
- "Memory Interface Width | 512-bit"
- "NVIDIA NVLink™ (SLI-Ready) | No"
- "CUDA Capability | 12.0"
- "Total Graphics Power (W) | 575"
- "Required System Power (W) | 1000"
- 아키텍처 PDF: "1.792 TB/sec peak memory bandwidth"

## 2. NVIDIA RTX 6000 Ada Generation

- URL: https://www.nvidia.com/en-us/products/workstations/rtx-6000/
- 데이터시트: https://www.nvidia.com/content/dam/en-zz/Solutions/design-visualization/rtx-6000/proviz-print-rtx6000-datasheet-web-2504660.pdf

확인된 값(verbatim highlight):

- "48GB of graphics memory"
- "48GB GDDR6 with error-correcting code (ECC)"
- "Memory interface | 384-bit"
- "Memory bandwidth | 960 GB/s"
- "NVIDIA Ada Lovelace architecture-based CUDA Cores | 18,176"
- "System interface | PCIe 4.0 x16"
- "Power consumption | Total board power: 300 W"
- "NVIDIA NVLink® | No"
- "Tensor performance | 1457.0 TFLOPS" (데이터시트; FP8 스파시티 기준이라고 페이지에 표기)

## 3. 비교 메모

- 세 카드 모두 **NVLink 없음**이 스펙에 명시된다(RTX 5060 Ti, RTX 5090, RTX 6000 Ada).
- RTX 5090 은 CC 12.0, RTX 6000 Ada 는 Ada(CC 8.9) 세대다. sm_120 기준에 맞는 것은 50 시리즈다.
- 가격은 이 스냅샷에 근거가 없으므로 문서에서 가격을 주장하지 않는다.
