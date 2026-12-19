# S02 — Qwen3-4B (모델카드 + config 발췌 스냅샷)

- URL(카드): https://huggingface.co/Qwen/Qwen3-4B/raw/main/README.md
- URL(config): https://huggingface.co/Qwen/Qwen3-4B/raw/main/config.json
- fetch일: 2026-12-02 (KST)
- 버전/태그: HF `main` 스냅샷. 모델 공개 2025-04-29(Qwen3 blog).
- 유형: 1차(Alibaba Cloud)

## 카드 발췌 (축자)

> "Number of Parameters: 4.0B"
> "Number of Paramaters (Non-Embedding): 3.6B"
> "Number of Layers: 36"
> "Number of Attention Heads (GQA): 32 for Q and 8 for KV"
> "Context Length: 32,768 natively and 131,072 tokens with YaRN"
> "Qwen3 excels in tool calling capabilities."
> license: apache-2.0

## config.json 발췌 (축자)

```json
{"head_dim":128,"hidden_size":2560,"num_attention_heads":32,
 "num_hidden_layers":36,"num_key_value_heads":8,
 "max_position_embeddings":40960,"sliding_window":null,
 "torch_dtype":"bfloat16","vocab_size":151936}
```

## KV/token 계산 (우리 계산)

- bf16: `2 × 36 × 8 × 128 × 2 B = 147,456 B = 144 KiB/token`
- fp8 KV: 72 KiB/token
- 비교: Qwen2.5-Coder-3B(36 KiB)의 4배. 16GB에서 4B라도 KV가 3B보다 훨씬 비싸다.

## 인용 후보 (≤25 words)

1. "Number of Attention Heads (GQA): 32 for Q and 8 for KV"
2. "Context Length: 32,768 natively and 131,072 tokens with YaRN"
3. "Qwen3 excels in tool calling capabilities."

## 주의

- `max_position_embeddings`는 40,960(출력 32,768 + 프롬프트 8,192 예약)이라고 카드가 설명한다. 네이티브 컨텍스트 32,768과 혼동하지 않는다.
- thinking 모드 기본 on. greedy 금지 권고(카드).
