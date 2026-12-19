# 16GB 단일 GPU 적재 후보 — 오픈웨이트 모델 목록

- 작성: 2026-11-30 (task w1b, wave 1)
- 범위: 단일 16GB GPU 한 장에 적재 가능성을 따질 수 있는 **오픈웨이트** 모델 후보. 코딩 특화 9개 + 범용 6개 = **15개**.
- 이 파일이 답하는 것: 모델 ID / 파라미터 수 / 배포된 양자화 형식 / 라이선스 / 최대 컨텍스트 / 1차 출처 2개 / 적재 가설.
- 이 파일이 답하지 않는 것: **VRAM 실측·추정 수치**(별도 작업 계산), 벤치 점수, 처리 속도, 서빙 엔진 설정.

## 표기 규칙

| 표기 | 의미 |
|---|---|
| 가능 | 공식 또는 신뢰할 수 있는 양자화 배포본이 있고, 구조상 단일 16GB 예산 안에서 컨텍스트를 줄여 쓸 수 있다고 판단 |
| 조건부 | 적재는 되지만 (a) 양자화 단계를 더 낮추거나 (b) 컨텍스트를 크게 줄이거나 (c) 일부 레이어를 호스트 메모리로 넘겨야 한다고 판단 |
| 불가 | 4bit 이하로도 단일 16GB 예산에 맞추기 어렵다고 판단 |
| 미확인 | 확인하지 못한 값. 추정으로 채우지 않았다 |

- **실측 / 추정 / 미확인 구분**: 이 파일의 파라미터·컨텍스트·라이선스는 모두 **1차 출처 기재값**이다(실측 아님, 문서값). 적재 가설만 **추정**이다. 확인하지 못한 항목은 `미확인`으로 적었다.
- **날짜의 의미**: 아래 날짜는 **출처 접근·확인일**이다. 벤치 측정일이 아니다. 이 파일에는 벤치 점수를 쓰지 않았다(별도 작업 소관).
- **금지 준수**: 파인튜닝·LoRA 학습은 실행하지 않았다. `infra/` 와 `.env`, API 키는 열지 않았다.
- **`16GB`의 지위**: 과제가 고정한 대상 GPU 메모리 예산이다(측정값 아님). 이 파일은 모델별 VRAM 수치를 쓰지 않는다.

## 후보 표

| # | 모델 ID | 파라미터 | 배포된 양자화 형식 | 라이선스 | 최대 컨텍스트 | 출처 1 / 출처 2 | 적재 가설 |
|---|---|---|---|---|---|---|---|
| C01 | `Qwen/Qwen2.5-Coder-7B-Instruct` | 7.61B (비임베딩 6.53B, 28층) | AWQ 4bit(공식), GPTQ-Int4·Int8(공식), GGUF q2_K~q8_0(공식) | Apache-2.0 | 32,768 (config) / 131,072 (YaRN 적용 시, 카드 기재) | S01 / S02 | **가능** — 공식 4bit 배포본이 있고 GQA KV 헤드가 4개라 32k 구간을 감당 |
| C02 | `Qwen/Qwen2.5-Coder-3B-Instruct` | 3.09B (36층, 16Q/2KV) | AWQ 4bit(공식), GGUF(공식) | Qwen Research License | 32,768 | S03 / S02 | **가능** — 공식 AWQ·GGUF가 있고 KV 헤드가 2개로 가장 가벼움 |
| C03 | `Qwen/Qwen3-Coder-30B-A3B-Instruct` | 30.5B 총 / 3.3B 활성 (128 experts, 8 active) | FP8(공식), GGUF(unsloth·ggml-org, 커뮤니티), AWQ(커뮤니티) | Apache-2.0 | 262,144 (네이티브) | S04 / S05 | **조건부** — 총 파라미터가 30.5B라 4bit로도 단일 16GB 예산에 맞추기 어려워 Q3 이하 또는 부분 오프로드 필요 |
| C04 | `deepseek-ai/DeepSeek-Coder-V2-Lite-Instruct` | 16B 총 / 2.4B 활성 (DeepSeekMoE, MLA) | AWQ(커뮤니티), GGUF(커뮤니티) | DeepSeek Model License (코드 MIT, 상업 이용 허용 명시) | 128K | S06 / S07 | **조건부** — 4bit 적재는 되나 총 16B + 128k KV까지 쓰면 여유가 작아 컨텍스트 축소 전제 |
| C05 | `mistralai/Codestral-22B-v0.1` | 22.2B (56층, 48Q/8KV) | AWQ(커뮤니티), GGUF(커뮤니티) | MNPL-0.1 (비상업) | 32,768 | S08 / S09 | **조건부** — 4bit 적재는 되지만 비상업 라이선스이고 22B라 컨텍스트 여유가 작음 |
| C06 | `bigcode/starcoder2-15b-instruct-v0.1` | 15.96B (40층, 48Q/4KV) | GGUF(커뮤니티), AWQ `미확인` | bigcode-openrail-m | 16,384 | S10 / S11 | **조건부** — 4bit 적재는 되나 컨텍스트 상한이 16,384로 고정 |
| C07 | `ByteDance-Seed/Seed-Coder-8B-Instruct` | 8B | GGUF(커뮤니티), AWQ `미확인` | MIT | 32,768 | S12 / S13 | **가능** — 8B + 32k, 4bit GGUF 배포본 존재 |
| C08 | `ibm-granite/granite-8b-code-instruct-128k` | 8B | GGUF(커뮤니티), AWQ `미확인` | Apache-2.0 | 131,072 | S14 / S15 | **가능** — 8B 4bit로 적재 가능. 단 IBM이 "New applications/projects should use the latest mainline Granite language model family"라고 카드에 명시 |
| C09 | `mistralai/Devstral-Small-2507` | 24B | GGUF Q8_0·Q5_K_M·Q4_K_M(공식), AWQ(커뮤니티) | Apache-2.0 | 131,072 | S16 / S17 | **조건부** — 공식 GGUF가 있으나 24B라 4bit에서도 컨텍스트를 크게 줄여야 함 |
| C10 | `Qwen/Qwen3-8B` | 8.2B (36층, 32Q/8KV) | GGUF(공식), AWQ `미확인` | Apache-2.0 | 32,768 (네이티브) / 131,072 (YaRN) | S18 / S19 | **가능** — 8B + 공식 GGUF |
| C11 | `Qwen/Qwen3-14B` | 14.8B (40층, 40Q/8KV) | GGUF(공식), FP8(공식) | Apache-2.0 | 32,768 (네이티브) / 131,072 (YaRN) | S20 / S19 | **조건부** — 4bit 적재는 되나 32k KV까지 함께 두면 여유가 작아 8k~16k 운용 전제 |
| C12 | `Qwen/Qwen3-30B-A3B` | 30.5B 총 / 3.3B 활성 (128 experts, 8 active) | GGUF(공식) | Apache-2.0 | 32,768 (네이티브) / 131,072 (YaRN) | S21 / S19 | **조건부** — 총 30.5B라 4bit로도 단일 16GB 예산에 맞추기 어려워 Q3 이하 또는 오프로드 필요 |
| C13 | `meta-llama/Llama-3.1-8B-Instruct` | 8B | AWQ 4bit(커뮤니티), GGUF(커뮤니티). **공식 양자화 배포 없음** | Llama 3.1 Community License | 131,072 | S22 / S23 | **가능** — 8B 4bit 커뮤니티 배포본으로 적재, 단 라이선스 고지 의무 있음 |
| C14 | `google/gemma-3-12b-it` | 12B | GGUF QAT Q4_0(공식), AWQ `미확인` | Gemma Terms of Use | 131,072 입력 / 8,192 출력 | S24 / S25 | **조건부** — 12B 4bit 적재는 되나 128k 전 구간 사용 가능 여부는 `미확인` |
| C15 | `microsoft/Phi-4-mini-instruct` | 3.8B (32층, 24Q/8KV) | GGUF(커뮤니티), ONNX(공식). AWQ `미확인` | MIT | 131,072 | S26 / S27 | **가능** — 3.8B + GQA 8 KV 헤드로 여유가 가장 큼 |

## 후보별 1차 출처와 접근 기록

접근일은 모두 **2026-11-30**. 모델 카드는 Hugging Face 페이지 본문, 논문은 arXiv 초록·본문, 블로그는 공식 발행 페이지를 확인했다. HF Hub API(`https://huggingface.co/api/models?search=...`)는 **양자화 리포의 실제 존재 여부**를 확인하는 데만 썼다(존재 확인이며 품질 검증 아님).

| ID | 출처 1 (URL) | 출처 2 (URL) | 발표일 (출처1 / 출처2) | 확인한 내용 |
|---|---|---|---|---|
| S01 | https://huggingface.co/Qwen/Qwen2.5-Coder-7B-Instruct | https://qwenlm.github.io/blog/qwen2.5-coder-family/ | 미확인 / 2024-11-12 | 7.61B, 28층, 28Q/4KV, 32,768, Apache-2.0 |
| S02 | https://qwenlm.github.io/blog/qwen2.5-coder-family/ | — | 2024-11-12 / — | 같은 블로그의 모델 표. 0.5B~32B 파라미터·층·KV·컨텍스트·라이선스. 3B만 Qwen Research License |
| S03 | https://huggingface.co/Qwen/Qwen2.5-Coder-3B-Instruct | https://huggingface.co/api/models?search=Qwen2.5-Coder-3B-Instruct-AWQ | 미확인 / —(조회) | 3.09B, 36층, 16Q/2KV, 32,768. 공식 AWQ 리포 존재 |
| S04 | https://huggingface.co/Qwen/Qwen3-Coder-30B-A3B-Instruct | https://huggingface.co/api/models?search=Qwen3-Coder-30B-A3B-Instruct | 2025-07-31 / —(조회) | 30.5B 총/3.3B 활성, 128 experts·8 active, 262,144, Apache-2.0. 공식 FP8 리포·커뮤니티 GGUF/AWQ 존재 |
| S05 | https://arxiv.org/abs/2505.09388 | — | 미확인 / — | Qwen3 기술보고서. 모델 리포 태그(`arxiv:2505.09388`)로 대응 확인 |
| S06 | https://huggingface.co/deepseek-ai/DeepSeek-Coder-V2-Lite-Instruct | https://huggingface.co/api/models?search=DeepSeek-Coder-V2-Lite-Instruct-AWQ | 2024-06 (일자 미확인) / —(조회) | 16B/2.4B 활성, 128k, DeepSeek Model License(상업 이용 허용). 커뮤니티 AWQ·GGUF 존재 |
| S07 | https://arxiv.org/abs/2406.11931 | — | 2024-06-17 / — | DeepSeek-Coder-V2 논문. 16B/2.4B, 128K, 338개 언어 |
| S08 | https://huggingface.co/mistralai/Codestral-22B-v0.1 | https://huggingface.co/api/models?search=Codestral-22B-v0.1-AWQ | 2024-05-29 / —(조회) | MNPL-0.1, 80+ 언어, 22B. 커뮤니티 AWQ 존재 |
| S09 | https://mistral.ai/news/codestral/ | — | 2024-05-29 / — | 22B, 32k 컨텍스트, MNPL(연구·테스트용, 상업은 별도 계약) |
| S10 | https://huggingface.co/bigcode/starcoder2-15b-instruct-v0.1 | https://huggingface.co/api/models?search=starcoder2-15b-instruct-v0.1-GGUF | 2024-04-23 / —(조회) | 15.96B, 40층, 16,384, bigcode-openrail-m. 커뮤니티 GGUF 존재 |
| S11 | https://arxiv.org/abs/2402.19173 | — | 2024-02-29 / — | StarCoder2·The Stack v2 논문. 3B/7B/15B, OpenRAIL 배포 |
| S12 | https://huggingface.co/ByteDance-Seed/Seed-Coder-8B-Instruct | https://huggingface.co/api/models?search=Seed-Coder-8B-Instruct-GGUF | 2025-05-19 / —(조회) | 8B, 32,768, MIT. 커뮤니티 GGUF 존재 |
| S13 | https://arxiv.org/abs/2506.03524 | — | 2025-06-05 / — | Seed-Coder 기술보고서. 8B base/instruct/reasoning |
| S14 | https://huggingface.co/ibm-granite/granite-8b-code-instruct-128k | https://huggingface.co/api/models?search=granite-8b-code-instruct-128k-GGUF | 2024-07-18 / —(조회) | 8B, 128K, Apache-2.0, "New applications/projects should use the latest mainline Granite language model family" 표시. 커뮤니티 GGUF 존재 |
| S15 | https://arxiv.org/abs/2407.13739 | — | 2024-07-18 / — | Granite 128K 확장 논문. 3B/8B를 128K로 연장, Apache-2.0 |
| S16 | https://huggingface.co/mistralai/Devstral-Small-2507 | https://huggingface.co/mistralai/Devstral-Small-2507_gguf | 2025-07-10 / 2025-07-10 | 24B, 128k, Apache-2.0. 공식 GGUF Q8_0·Q5_K_M·Q4_K_M |
| S17 | https://mistral.ai/news/devstral/ | — | 2025-05-21 / — | Devstral 공개 배경(All Hands AI 협업, Apache-2.0, 에이전트형 코딩) |
| S18 | https://huggingface.co/Qwen/Qwen3-8B | https://huggingface.co/api/models?search=Qwen3-8B-GGUF | 2025-04-29 / —(조회) | 8.2B, 36층, 32Q/8KV, 32,768(네이티브)/131,072(YaRN). 공식 GGUF 존재 |
| S19 | https://qwenlm.github.io/blog/qwen3/ | — | 2025-04-29 / — | Qwen3 계열 표(8B·14B·30B-A3B 등), Apache-2.0, 32K/128K |
| S20 | https://huggingface.co/Qwen/Qwen3-14B | https://huggingface.co/Qwen/Qwen3-14B-FP8 | 2025-04-29 / 미확인 | 14.8B, 40층, 40Q/8KV. 공식 FP8·GGUF 존재 |
| S21 | https://huggingface.co/Qwen/Qwen3-30B-A3B | https://huggingface.co/Qwen/Qwen3-30B-A3B-GGUF | 2025-04-29 / 미확인 | 30.5B 총/3.3B 활성, 128 experts·8 active, 공식 GGUF |
| S22 | https://huggingface.co/meta-llama/Llama-3.1-8B-Instruct | https://huggingface.co/api/models?search=Llama-3.1-8B-Instruct-AWQ | 2024-07-23 / —(조회) | 8B, 128k, Llama 3.1 Community License. 커뮤니티 AWQ 존재 |
| S23 | https://github.com/meta-llama/llama-models/blob/main/models/llama3_1/MODEL_CARD.md | — | 2024-07-23 / — | 8B/70B/405B, 128k, GQA, 라이선스 조항 |
| S24 | https://huggingface.co/google/gemma-3-12b-it | https://huggingface.co/api/models?search=gemma-3-12b-it-GGUF | 2025-03-12 / —(조회) | 12B, 128K 입력/8,192 출력, Gemma Terms of Use. 공식 QAT Q4_0 GGUF 존재 |
| S25 | https://gemma.ai/models/gemma-3/ | — | 2025-03-12 / — | Gemma 3 모델 카드. 4B/12B/27B 128K, 1B 32K |
| S26 | https://huggingface.co/microsoft/Phi-4-mini-instruct | https://huggingface.co/api/models?search=Phi-4-mini-instruct-GGUF | 2025-02-19 (HF 리포 생성일; 카드에 발표일 표기 없음) / —(조회) | 3.8B, 128K, MIT. 커뮤니티 GGUF 존재 |
| S27 | https://arxiv.org/abs/2503.01743 | — | 2025-03-03 / — | Phi-4-Mini 기술보고서. 3.8B, 32층, 24Q/8KV, 128K(LongRoPE) |

**고유 URL 집계**: 위 표의 URL을 중복 제거하면 **41개**다. `미확인`으로 적은 발표일은 확인하지 못한 값이며 추정으로 채우지 않았다.

## 집계

| 항목 | 값 | 내역 |
|---|---|---|
| 후보 수 | **15** | C01~C15 |
| 코딩 특화 | **9** | C01, C02, C03, C04, C05, C06, C07, C08, C09 |
| 범용 | 6 | C10, C11, C12, C13, C14, C15 |
| MoE | **3** | C03(30.5B/3.3B), C04(16B/2.4B), C12(30.5B/3.3B) |
| 적재 "가능" | 7 | C01, C02, C07, C08, C10, C13, C15 |
| 적재 "조건부" | 8 | C03, C04, C05, C06, C09, C11, C12, C14 |
| 적재 "불가" | 0 | — |
| 공식 양자화 배포 있음 | 9 | C01, C02, C03(FP8), C09(GGUF), C10, C11, C12, C14(QAT GGUF), C15(ONNX) |
| 공식 양자화 없음(커뮤니티만) | 6 | C04, C05, C06, C07, C08, C13 |

## 미확인 목록

아래는 확인하지 못한 값이다. 추정으로 채우지 않았다.

| 항목 | 상태 |
|---|---|
| C06 StarCoder2-15B-Instruct AWQ 배포본 | 미확인 (GGUF만 확인) |
| C07 Seed-Coder-8B-Instruct AWQ 배포본 | 미확인 |
| C08 granite-8b-code-instruct-128k AWQ 배포본 | 미확인 |
| C10 Qwen3-8B AWQ 배포본 | 미확인 (GGUF만 확인) |
| C14 gemma-3-12b-it AWQ 배포본 | 미확인 |
| C14 128k 전 구간 실사용 가능 여부 | 미확인 (구조상 KV 부담이 커 별도 검증 필요) |
| C15 Phi-4-mini AWQ 배포본 | 미확인 |
| C02 Qwen2.5-Coder-3B-Instruct GPTQ 배포본 | 미확인 (AWQ·GGUF만 확인) |
| 커뮤니티 양자화본의 품질(정확도 손실) | 미확인 — 존재만 확인했고 재현 평가는 하지 않음 |

## 재개 조건 메모

- 학습(파인튜닝·LoRA)은 이번 조사 범위 밖이며 **실행하지 않았다**. 재개하려면 (1) 대상 후보를 3개 이하로 좁히고, (2) 라이선스가 상업 사용을 허용하는지 확인하고(C05는 비상업, C13은 고지 의무), (3) 별도 작업에서 VRAM 실측을 먼저 받은 뒤 착수한다.
- 이 파일의 적재 가설은 VRAM 계산 결과와 독립적으로 쓰였다. 계산 작업 결과가 나오면 가설 열만 갱신하고, 나머지 열(파라미터·양자화·라이선스·컨텍스트)은 1차 출처 기준으로 유지한다.
- 라이선스 판단은 법률 자문이 아니다. 상업 배포 전에는 각 라이선스 원문을 직접 확인해야 한다.
