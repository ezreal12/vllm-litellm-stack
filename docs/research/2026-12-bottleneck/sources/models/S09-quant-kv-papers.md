# S09 — 양자화·KV 압축 1차 논문 초록 스냅샷 (8편)

- fetch일: 2026-12-02 (KST)
- 유형: 1차(arXiv 초록). 인용은 각 25단어 이내.

## P1. AWQ — arXiv:2306.00978 (v6 2026-04-25, MLSys 2024 Best Paper)

- URL: https://arxiv.org/abs/2306.00978
- 축자: "Protecting only 1% salient weights can greatly reduce quantization error."
- 축자: "AWQ does not rely on any backpropagation or reconstruction"
- 축자: "more than 3x speedup over the Huggingface FP16 implementation"
- 축자: "outperforms existing work on various language modeling and domain-specific benchmarks (coding and math)"

## P2. GPTQ — arXiv:2210.17323 (v2 2023-03-22, ICLR 2023)

- URL: https://arxiv.org/abs/2210.17323
- 축자: "reducing the bitwidth down to 3 or 4 bits per weight, with negligible accuracy degradation"
- 축자: "approximately four GPU hours" (175B)
- 축자: "around 3.25x when using high-end GPUs (NVIDIA A100) and 4.5x when using more cost-effective ones (NVIDIA A6000)"

## P3. SmoothQuant — arXiv:2211.10438 (v7 2024-03-29, ICML 2023)

- URL: https://arxiv.org/abs/2211.10438
- 축자: "enable 8-bit weight, 8-bit activation (W8A8) quantization for LLMs"
- 축자: "smooths the activation outliers by offline migrating the quantization difficulty from activations to weights"
- 축자: "up to 1.56x speedup and 2x memory reduction for LLMs with negligible loss in accuracy"

## P4. QServe (QoQ, W4A8KV4) — arXiv:2405.04532 (v3 2025-05-01)

- URL: https://arxiv.org/abs/2405.04532
- 축자: "a W4A8KV4 quantization algorithm with 4-bit weight, 8-bit activation, and 4-bit KV cache"
- 축자: "existing INT4 quantization methods suffer from significant runtime overhead (20-90%)"
- 축자: "SmoothAttention to effectively mitigate the accuracy degradation incurred by 4-bit KV quantization"
- 축자: "improves the maximum achievable serving throughput of Llama-3-8B by 1.2x on A100, 1.4x on L40S"
- 주의: QServe는 **자체 서빙 라이브러리(omniserve)** 이며 vLLM 0.11.0 경로가 아니다.

## P5. KIVI — arXiv:2402.02750 (v2 2024-07-25, ICML 2024)

- URL: https://arxiv.org/abs/2402.02750
- 축자: "the key cache should be quantized per-channel ... the value cache should be quantized per-token"
- 축자: "tuning-free 2bit KV cache quantization algorithm named KIVI"
- 축자: "2.6× less peak memory (including model weight)"
- 축자: "up to 4× larger batch size, bringing 2.35× ~ 3.47× throughput"
- vLLM 0.11.0 네이티브 지원: **없음**(문서에 KIVI 없음).

## P6. KVQuant — arXiv:2401.18079 (v6 2025-05-28, NeurIPS 2024)

- URL: https://arxiv.org/abs/2401.18079
- 축자: "Per-Channel Key Quantization"
- 축자: "Pre-RoPE Key Quantization"
- 축자: "< 0.1 perplexity degradation with 3-bit quantization on both Wikitext-2 and C4"
- 축자: "up to ~1.7x speedups, compared to baseline fp16 matrix-vector multiplications"
- vLLM 0.11.0 네이티브 지원: **없음**.

## P7. H2O — arXiv:2306.14048 (v3 2023-12-18)

- URL: https://arxiv.org/abs/2306.14048
- 축자: "a small portion of tokens contributes most of the value when computing attention scores"
- 축자: "a KV cache eviction policy that dynamically retains a balance of recent and H2 tokens"
- 축자: "20% heavy hitters improves the throughput ... by up to 29×, 29×, and 3×"
- 주의: **폐기(eviction)** 이며 압축 저장이 아니다. 폐기된 토큰은 복원 불가.

## P8. StreamingLLM — arXiv:2309.17453 (v4 2024-04-07, ICLR 2024)

- URL: https://arxiv.org/abs/2309.17453
- 축자: "keeping the KV of initial tokens will largely recover the performance of window attention"
- 축자: "generalize to infinite sequence lengths without any fine-tuning"
- 축자: "up to 4 million tokens and more"
- 축자: "outperforms the sliding window recomputation baseline by up to 22.2x speedup"
- 주의: attention sink + 최근 창만 유지. **장문 전체 검색 품질은 구조적으로 제한**된다.

## 공통 한계

- 8편 모두 서로 다른 GPU·모델·하네스에서 측정됐다. 수치를 우리 16GB·sm_120에 직접 이식하지 않는다.
