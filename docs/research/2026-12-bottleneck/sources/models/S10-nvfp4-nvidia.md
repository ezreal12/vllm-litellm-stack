# S10 — NVIDIA NVFP4 공식 블로그 발췌 스냅샷

- URL: https://developer.nvidia.com/blog/introducing-nvfp4-for-efficient-and-accurate-low-precision-inference/
- 게시일: 2025-06-24
- fetch일: 2026-12-02 (KST)
- 유형: 1차(NVIDIA)

## 형식 (축자)

> "4 bits (1 sign, 2 exponent, 1 mantissa) plus 1 shared FP8 scale per 16 value block"
> "a second-level FP32 scalar applied per tensor"
> "The value in the format ranges approximately -6 to 6."
> "NVFP4 stores one 4-bit value plus minor overhead of one FP8 scale per 16 values (4.5 bits per value)"

## 정확도 (축자)

> "1% or less accuracy degradation versus FP8 on DeepSeek-R1-0528 benchmarks"
> "NVFP4 is even 2% better in accuracy" (AIME 2024)

## 메모리 (축자)

> "approximately 3.5x relative to FP16 and 1.8x compared to FP8"

## 하드웨어·도구 (축자)

> "introduced with the NVIDIA Blackwell GPU architecture"
> "vLLM ... which offers early NVFP4 support"

## 우리 환경 적용 시 주의

- RTX 5060 Ti는 Blackwell(sm_120)이지만 **데이터센터 Blackwell(CC 10.0)과 같은 FP4 텐서코어 경로인지 이 문서로는 확인되지 않는다.**
- vLLM 0.11.0 문서에는 NVFP4가 없다(S07). "early support"는 버전 미지정 주장이다.
- 따라서 D-quant에서 NVFP4는 **sm_120·vLLM 0.11.0 기준 미확인**으로 판정한다.
