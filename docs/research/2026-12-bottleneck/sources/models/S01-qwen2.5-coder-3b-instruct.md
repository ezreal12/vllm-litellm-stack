# S01 — Qwen2.5-Coder-3B-Instruct (모델카드 + config 발췌 스냅샷)

- URL(카드): https://huggingface.co/Qwen/Qwen2.5-Coder-3B-Instruct/raw/main/README.md
- URL(config): https://huggingface.co/Qwen/Qwen2.5-Coder-3B-Instruct/raw/main/config.json
- fetch일: 2026-12-02 (KST)
- 버전/태그: HF `main` 스냅샷 (commit 미확인 — raw main). vLLM 기준 아님(모델 카드).
- 유형: 1차(모델 개발사 Alibaba Cloud)

## 카드 발췌 (축자)

> "Number of Parameters: 3.09B"
> "Number of Paramaters (Non-Embedding): 2.77B"
> "Number of Layers: 36"
> "Number of Attention Heads (GQA): 16 for Q and 2 for KV"
> "Context Length: Full 32,768 tokens"
> license: other / license_name: qwen-research

## config.json 발췌 (축자)

```json
{"hidden_size":2048,"num_attention_heads":16,"num_hidden_layers":36,
 "num_key_value_heads":2,"max_position_embeddings":32768,
 "sliding_window":32768,"use_sliding_window":false,
 "torch_dtype":"bfloat16","vocab_size":151936}
```

## KV/token 계산 (우리 계산, 모델값 아님)

- bf16: `2 × 36층 × 2 KV헤드 × 128 head_dim × 2 B = 36,864 B = 36 KiB/token`
- head_dim은 config에 없고 `hidden_size / num_attention_heads = 2048/16 = 128`로 유도했다. **유도값**이며 config의 명시 필드가 아니다.
- fp8 KV: 18,432 B = 18 KiB/token (절반)

## 인용 후보 (≤25 words)

1. "Number of Parameters: 3.09B"
2. "Number of Attention Heads (GQA): 16 for Q and 2 for KV"
3. "Context Length: Full 32,768 tokens"

## 도구호출 근거

- 모델카드 본문에 tool-call/function-calling 명시 문구 **없음**. `qwen2` chat template 사용. → D-models에서 tool-call `미확인`으로 표기.
