# S08 — vLLM latest(main) 양자화 문서 — 0.11.0 대비 delta

- URL: https://docs.vllm.ai/en/latest/features/quantization/index.html
- fetch일: 2026-12-02 (KST)
- 페이지 표기: November 23, 2026 (main 브랜치 문서)
- 용도: **0.11.0과 다른 점만** 기록. main 값은 0.11.0에 그대로 적용하지 않는다.

## delta 1 — NVFP4 등장

- 축자: "Compressed-tensors NVFP4 checkpoints with a QuIP-style Hadamard input transform ... run on the Humming backend by default on compute capability 10.0 and newer."
- 축자: "NVFP4 W4A4" (activation fallback 설명)
- 해석: main에는 NVFP4 경로가 있다. 단 **compute capability 10.0+** 조건이며 sm_120(12.0)은 10.0 이상이지만, 0.11.0에는 이 문서/경로가 없다.

## delta 2 — Marlin 표기 변경

- 0.11.0: "Marlin (GPTQ/AWQ/FP8)"
- main: "Marlin (GPTQ/AWQ/FP8/FP4)"
- main 축자: "Marlin kernels no longer quantize activations to INT8 or FP8"

## delta 3 — INT8 W4A8 Arm CPU 추가

- main 지원표: "llm-compressor INT8 (W4A8) | ... | ✅︎" (Arm CPU 열)
- 0.11.0 지원표에는 W4A8 행이 없다.

## delta 4 — 'fp_quant' 제거

- main 축자: "The `fp_quant` quantization method and the QuTLASS backend have been removed."

## 결론

- 0.11.0 기준 문서에는 NVFP4·FP4 Marlin이 없다. "vLLM이 NVFP4를 지원한다"는 주장은 **버전을 명시하지 않으면 거짓**이 된다.
- 본 리서치의 판정은 0.11.0 기준으로 하고, main 기능은 delta로만 병기한다.
