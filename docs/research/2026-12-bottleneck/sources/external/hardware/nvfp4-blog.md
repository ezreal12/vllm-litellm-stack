# NVIDIA NVFP4 블로그 스냅샷

- URL: https://developer.nvidia.com/blog/introducing-nvfp4-for-efficient-and-accurate-low-precision-inference/
- 게시: 2025-06-24
- 저자: Eduardo Alvarez, Omri Almog, Eric Chung, Simon Layton, Dusan Stosic, Ronny Krashinsky, Kyle Aubrey (NVIDIA)
- fetch일: 2026-12-02 (KST)
- 성격: 1차 벤더 기술 블로그. 논문/스펙 문서가 아니라 NVIDIA 의 형식 설명과 벤치마크 주장이다.

## 핵심 발췌 (verbatim)

- 형식: "1 sign bit, 2 exponent bits, and 1 mantissa bit"
- 스케일: "a fine-grained E4M3 scaling factor to each 16-value micro-block"
- 2차 스케일: "a second-level FP32 scalar applied per tensor"
- 정확도: "1% or less accuracy degradation" (vs FP8, DeepSeek-R1-0528)
- 메모리: "approximately 3.5x relative to FP16, and approximately 1.8x compared to FP8"
- 하드웨어: "NVIDIA Blackwell fifth-generation Tensor Core architecture implements NVFP4"
- 배포: "deployed on NVIDIA TensorRT-LLM and vLLM, which offers early NVFP4 support"

## 주의

- 위 수치는 **NVIDIA 가 자사 블로그에서 보고한 값**이다. 우리 GPU/모델에서 측정한 값이 아니다.
- "vLLM early NVFP4 support" 는 블로그 시점 주장이다. vLLM **v0.11.0 문서에는 NVFP4 페이지가 없다**(D-quant.md:30, 63).
- sm_120 소비자 카드의 NVFP4 경로는 이 블로그만으로 확정할 수 없다.
