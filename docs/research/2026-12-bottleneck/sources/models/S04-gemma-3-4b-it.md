# S04 — Gemma-3-4B-IT (모델카드 + config + 약관 발췌 스냅샷)

- URL(HF API): https://huggingface.co/api/models/google/gemma-3-4b-it
- URL(config 미러): https://huggingface.co/unsloth/gemma-3-4b-it/raw/main/config.json
- URL(공식 카드): https://ai.google.dev/gemma/docs/core/model_card_3
- URL(약관): https://ai.google.dev/gemma/terms
- fetch일: 2026-12-02 (KST)
- 버전/태그: HF gated(원본 카드/README 401). config는 **비게이트 미러**에서 받았고 원본과 동일하다고 가정하지 않는다. 공식 카드·약관은 Google 문서.
- 유형: 1차(Google) + config만 2차(미러)

## HF API 발췌 (축자)

```json
{"id":"google/gemma-3-4b-it","gated":"manual",
 "license":"gemma","createdAt":"2025-02-20T21:20:07.000Z",
 "safetensors":{"parameters":{"BF16":4300079472},"total":4300079472}}
```

## config(미러) 발췌 (축자)

```json
{"text_config":{"head_dim":256,"hidden_size":2560,
 "num_attention_heads":8,"num_hidden_layers":34,
 "num_key_value_heads":4,"max_position_embeddings":131072,
 "sliding_window":1024,"sliding_window_pattern":6,
 "torch_dtype":"bfloat16","vocab_size":262208}}
```

## 공식 카드 발췌 (축자)

> "Total input context of 128K tokens for the 4B, 12B, and 27B sizes"
> "Total output context up to 128K tokens for the 4B, 12B, and 27B sizes"

## 약관 발췌 (축자, 2026-04-01 개정)

> "You may use, reproduce, modify, Distribute, perform or display any of the Gemma Services only in accordance with the terms of this Agreement"
> "Google claims no rights in Outputs you generate using Gemma."

## KV/token 계산 (우리 계산, 주의)

- 전역 6번째 층만 full attention, 나머지 5/6은 sliding window 1024다(`sliding_window_pattern:6`).
- **전 구간 full attention 가정** bf16: `2 × 34 × 4 × 256 × 2 B = 139,264 B = 136 KiB/token`
- 실제 캐시는 sliding 층이 1024 토큰으로 상한되므로 32k 문맥에서 유효 KV/token은 이보다 훨씬 작다. **정확한 유효값은 런타임 구현 의존 → 미확인.**
- head_dim 256은 config 명시값.

## 인용 후보 (≤25 words)

1. "Total input context of 128K tokens for the 4B, 12B, and 27B sizes"
2. "Google claims no rights in Outputs you generate using Gemma."
3. "You may use, reproduce, modify, Distribute, perform or display any of the Gemma Services only in accordance with the terms of this Agreement"

## 도구호출

- Gemma 3 공식 문서에 function calling 가이드가 별도로 존재한다(https://ai.google.dev/gemma/docs/function-calling). 모델카드 본문에는 tool-call 성능 수치 없음 → D-models에서 "지원 문서 있음/수치 미확인"으로 표기.
