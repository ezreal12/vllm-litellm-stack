# S05 — Llama-3.2-3B-Instruct (MODEL_CARD + HF API + 라이선스 발췌 스냅샷)

- URL(MODEL_CARD): https://raw.githubusercontent.com/meta-llama/llama-models/main/models/llama3_2/MODEL_CARD.md
- URL(HF API): https://huggingface.co/api/models/meta-llama/Llama-3.2-3B-Instruct
- URL(라이선스): https://github.com/meta-llama/llama-models/blob/main/models/llama3_2/LICENSE
- fetch일: 2026-12-02 (KST)
- 버전/태그: Llama 3.2, 공개 2024-10-24. HF 원본 gated(config raw 401).
- 유형: 1차(Meta)

## MODEL_CARD 발췌 (축자)

> "Llama 3.2 collection of multilingual large language models (LLMs)"
> "3B (3.21B)"
> "Context Length: 128k"
> "All model versions use Grouped-Query Attention (GQA)"
> "Use of Llama 3.2 is governed by the Llama 3.2 Community License"

## HF API 발췌 (축자)

```json
{"id":"meta-llama/Llama-3.2-3B-Instruct","gated":"manual",
 "license":"llama3.2","createdAt":"2024-09-18T15:19:20.000Z",
 "safetensors":{"parameters":{"BF16":3212749824},"total":3212749824}}
```

## 라이선스 발췌 (축자)

> "you shall (A) provide a copy of this Agreement with any such Llama Materials; and (B) prominently display “Built with Llama”"
> "If ... the monthly active users ... is greater than 700 million monthly active users ... you must request a license from Meta"

## KV/token (주의: config 미확보)

- 원본 `config.json`은 401로 받지 못했다. 층수·KV헤드·head_dim을 **1차 출처로 확정하지 못했다.**
- D-models 표에는 KV/token을 `미확인`으로 적고, 공개 아키텍처 기반 추정치를 쓰지 않는다. (W05/B02의 Llama-3.1-8B 값과 혼동 금지)

## 인용 후보 (≤25 words)

1. "3B (3.21B)"
2. "Context Length: 128k"
3. "All model versions use Grouped-Query Attention (GQA)"
4. "prominently display “Built with Llama”"

## 도구호출

- HF API의 chat_template에 `tools`/`tool_calls` 처리 블록이 있다(축자: "This model only supports single tool-calls at once!"). 단일 툴콜만 지원.
