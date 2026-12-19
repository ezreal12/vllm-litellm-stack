# S03 — Phi-4-mini-instruct (모델카드 + config 발췌 스냅샷)

- URL(카드): https://huggingface.co/microsoft/Phi-4-mini-instruct/raw/main/README.md
- URL(config): https://huggingface.co/microsoft/Phi-4-mini-instruct/raw/main/config.json
- fetch일: 2026-12-02 (KST)
- 버전/태그: HF `main` 스냅샷. 릴리스 2025-02.
- 유형: 1차(Microsoft)

## 카드 발췌 (축자)

> "Phi-4-mini-instruct is a lightweight open model built upon synthetic data and filtered publicly available websites"
> "3.8B parameters"
> "Context length: 128K tokens"
> "The model is intended for broad multilingual commercial and research use."
> "Tool-enabled function-calling format"
> "The model is licensed under the MIT license."
> license: mit

## config.json 발췌 (축자)

```json
{"hidden_size":3072,"num_attention_heads":24,"num_hidden_layers":32,
 "num_key_value_heads":8,"max_position_embeddings":131072,
 "original_max_position_embeddings":4096,
 "sliding_window":262144,"partial_rotary_factor":0.75,
 "torch_dtype":"bfloat16","vocab_size":200064}
```

## KV/token 계산 (우리 계산)

- bf16: `2 × 32 × 8 × 128 × 2 B = 131,072 B = 128 KiB/token`
- head_dim은 config에 없고 `3072/24 = 128`로 유도했다. **유도값**.
- fp8 KV: 64 KiB/token

## 인용 후보 (≤25 words)

1. "Phi-4-mini-instruct is a lightweight open model built upon synthetic data and filtered publicly available websites"
2. "Context length: 128K tokens"
3. "The model is intended for broad multilingual commercial and research use."
4. "Tool-enabled function-calling format"

## 주의

- 카드가 function calling 시 함수명/URL 환각 가능성을 명시한다.
- 3.8B지만 32층·8 KV헤드라 KV/token은 Qwen3-4B보다 약간 작다(128 vs 144 KiB).
