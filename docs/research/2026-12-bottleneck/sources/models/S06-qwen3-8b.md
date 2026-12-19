# S06 — Qwen3-8B (증류 교사 후보, config + 카드 발췌)

- URL(카드): https://huggingface.co/Qwen/Qwen3-8B/raw/main/README.md
- URL(config): https://huggingface.co/Qwen/Qwen3-8B/raw/main/config.json
- fetch일: 2026-12-02 (KST)
- 유형: 1차(Alibaba Cloud)

## config 발췌 (축자)

```json
{"head_dim":128,"hidden_size":4096,"num_attention_heads":32,
 "num_hidden_layers":36,"num_key_value_heads":8,
 "max_position_embeddings":40960,"sliding_window":null,
 "tie_word_embeddings":false,"torch_dtype":"bfloat16",
 "vocab_size":151936}
```

## 카드 발췌 (축자)

> "Context Length: 32,768 natively and 131,072 tokens with YaRN"
> "Qwen3 excels in tool calling capabilities."
> license: apache-2.0

## KV/token 계산 (우리 계산)

- bf16: `2 × 36 × 8 × 128 × 2 B = 147,456 B = 144 KiB/token` (Qwen3-4B와 동일)

## 용도

- D-distill-qlora의 교사 모델 후보. 동일 토크나이저 계열(151,936 vocab)이라 4B/8B 간 logit 증류가 상대적으로 단순하다. **토크나이저 동일성은 vocab_size만 확인했고 토큰 매핑 전체 동일성은 미확인.**
