# sources.md — 출처 대장

- 작성: 2026-11-30 (task w2, wave 2)
- 정정: 2026-11-30 (task c1, r3 — 1차 출처 미등록 10건 보강, 발표일 채움/사유 기재, Phi-4-mini 정본 명시, 인용 규칙 절 추가)
- 접근일: 전 행 **2026-11-30** (같은 날 직접 조회)
- 유형: **1차** = 모델 개발사·논문 저자 발표. **2차** = 제3자 측정·집계.

## 인용 규칙

1. **축자만**: 원문 인용은 출처 문장을 글자 그대로 옮긴다. 어미·철자·대소문자를 바꾸거나 단어를 몰래 빼면 인용이 아니다. 생략은 `…` 로 표시한다.
2. **번역 인용**: 원문이 한국어가 아니어서 옮겨 적은 경우에는 앞에 `[번역]` 을 붙이고 원문 언어를 명시한다(예: `[번역·영어 원문] "..."`). 번역문을 원문인 것처럼 적지 않는다.
3. **길이**: 인용은 **25단어 이내**. 넘으면 인용이 아니라 `[요약]` 이다.
4. **요약 표기**: 인용이 아닌 재서술은 `[요약]` 으로 시작하고 인용부호를 쓰지 않는다.
5. **미확보 인용**: 원문을 직접 열지 못한 행(예: 게이트 리포 HTTP 401)은 인용 칸에 `미확인` 과 사유를 적는다. 기억으로 문장을 채우지 않는다.

## 날짜 표기 규칙

- **발표일** = 논문 arXiv v1 제출일 또는 개발사 공개일. 둘 다 없으면 **HF 리포 생성일**(Hugging Face API `created_at`)을 쓰고 `HF 리포 생성일` 이라고 병기한다. 리포 생성일을 발표일로 승격하지 않는다.
- 확인 불가 행은 빈칸으로 두지 않고 `미확인` + **왜 확인할 수 없는지**를 적는다.
- 정본 규칙: 같은 값이 `models.md` 와 이 파일에서 다르면 **이 파일**을 정본으로 삼는다(§날짜 정본·불일치 참조).

## 출처 표 (37행 · 독립 고유 36개 — S27 은 S11 의 ar5iv 미러)

| ID | 유형 | 제목 | URL 또는 arXiv ID | 발표일 | 접근일 | 원문 인용 (≤25단어) | 쓰인 주장 |
|---|---|---|---|---|---|---|---|
| S01 | 1차 | Qwen2.5-Coder Technical Report | arXiv:2409.12186 (https://arxiv.org/html/2409.12186v1) | 2024-09-18 | 2026-11-30 | "the Qwen-2.5-Coder-7B-Instruct model achieved an impressive Pass@1 accuracy of 37.6%" | C01/C02 Aider·CRUXEval·BigCodeBench-Instruct·LCB(2407–2409) |
| S02 | 1차 | Qwen2.5-Coder Series (blog) | https://qwenlm.github.io/blog/qwen2.5-coder-family/ | 2024-11-12 | 2026-11-30 | "Qwen2.5-Coder-32B-Instruct scored 73.7, performing comparably to GPT-4o on Aider." | 32B Aider 기준점, 3B 라이선스(Qwen Research) |
| S03 | 1차 | Qwen2.5-Coder-7B-Instruct 모델 카드 | https://huggingface.co/Qwen/Qwen2.5-Coder-7B-Instruct/raw/main/README.md | 2024-09-17 (HF 리포 생성일; 카드에 발표일 표기 없음) | 2026-11-30 | "Context Length: Full 131,072 tokens" | C01 문맥·YaRN 경고 |
| S04 | 1차 | Qwen2.5-Coder-3B-Instruct 모델 카드 | https://huggingface.co/Qwen/Qwen2.5-Coder-3B-Instruct/raw/main/README.md | 2024-11-06 (HF 리포 생성일; 카드에 발표일 표기 없음) | 2026-11-30 | "Context Length: Full 32,768 tokens" | C02 문맥 상한 |
| S05 | 1차 | DeepSeek-Coder-V2 | arXiv:2406.11931 (https://arxiv.org/html/2406.11931v1) | 2024-06-17 | 2026-11-30 | "we achieve a 90.2% score on HumanEval" | C04 HumanEval·MBPP+·LCB·Aider·SWE-bench, C05 타사 측정치 |
| S06 | 1차 | DeepSeek-Coder-V2-Lite-Instruct 모델 카드 | https://huggingface.co/deepseek-ai/DeepSeek-Coder-V2-Lite-Instruct/raw/main/README.md | 2024-06-14 (HF 리포 생성일; 카드에 발표일 표기 없음) | 2026-11-30 | "DeepSeek-Coder-V2 series (including Base and Instruct) supports commercial use." | C04 라이선스(상업 허용) |
| S07 | 1차 | Codestral (Mistral blog) | https://mistral.ai/news/codestral | 2024-05-29 | 2026-11-30 | "Codestral is a 22B open-weight model licensed under the new Mistral AI Non-Production License" | C05 라이선스 반증, 22B·80+언어 |
| S08 | 1차 | Devstral (Mistral blog) | https://mistral.ai/news/devstral | 2025-05-21 | 2026-11-30 | "Devstral achieves a score of 46.8% on SWE-Bench Verified" | C09 agentic 점수, Apache-2.0, 단일 4090 적재 주장 |
| S09 | 1차 | Qwen3-Coder-30B-A3B-Instruct 모델 카드 | https://huggingface.co/Qwen/Qwen3-Coder-30B-A3B-Instruct/raw/main/README.md | 2025-07-31 | 2026-11-30 | "Context Length: 262,144 natively." | C03 문맥, OOM 시 32,768 축소 안내 |
| S10 | 1차 | Qwen3-Coder (blog) | https://qwenlm.github.io/blog/qwen3-coder/ | 2025-07-22 | 2026-11-30 | "Qwen3-Coder achieves state-of-the-art performance among open-source models on SWE-Bench Verified without test-time scaling." | C03 agentic 서사(숫자 없음) |
| S11 | 1차 | Qwen3 Technical Report | arXiv:2505.09388 (https://arxiv.org/html/2505.09388v1) | 2025-05-14 | 2026-11-30 | "the flagship model Qwen3-235B-A22B achieves 85.7 on AIME'24" | C10 base EvalPlus, C11/C12 표 출처, 아키텍처 |
| S12 | 1차 | Qwen3 (blog) | https://qwenlm.github.io/blog/qwen3/ | 2025-04-29 | 2026-11-30 | "the small MoE model, Qwen3-30B-A3B, outcompetes QwQ-32B with 10 times of activated parameters" | C10/C11/C12 MoE 규모·문맥 |
| S13 | 1차 | Qwen3-8B 모델 카드 | https://huggingface.co/Qwen/Qwen3-8B/raw/main/README.md | 2025-04-29 | 2026-11-30 | "Context Length: 32,768 natively and 131,072 tokens with YaRN" | C10 문맥, greedy 금지 권고 |
| S14 | 1차 | Llama 3.1 MODEL_CARD | https://raw.githubusercontent.com/meta-llama/llama-models/main/models/llama3_1/MODEL_CARD.md | 2024-07-23 | 2026-11-30 | "For all the evaluations, we use our internal evaluations library." | C13 HumanEval·MBPP·MultiPL-E·BFCL |
| S15 | 1차 | Seed-Coder-8B-Instruct 모델 카드 | https://huggingface.co/ByteDance-Seed/Seed-Coder-8B-Instruct/raw/main/README.md | 2025-05-19 | 2026-11-30 | "Seed-Coder-8B-Instruct has been evaluated on a wide range of coding tasks" | C07 자체 점수, C01/C10/C13 교차 측정표 |
| S16 | 1차 | StarCoder2-15B-Instruct-v0.1 모델 카드 | https://huggingface.co/bigcode/starcoder2-15b-instruct-v0.1/raw/main/README.md | 2024-04-23 (HF 리포 생성일; 카드에 발표일 표기 없음) | 2026-11-30 | "We introduce StarCoder2-15B-Instruct-v0.1, the very first entirely self-aligned code Language Model" | C06 HumanEval(+)/MBPP(+)/DS-1000/LCB |
| S17 | 1차 | StarCoder 2 and The Stack v2 | arXiv:2402.19173 (https://arxiv.org/html/2402.19173v1) | 2024-02-29 | 2026-11-30 | "We train StarCoder2 models with 3B, 7B, and 15B parameters" | C06 계열 규모·OpenRAIL |
| S18 | 1차 | granite-8b-code-instruct-128k 모델 카드 | https://huggingface.co/ibm-granite/granite-8b-code-instruct-128k/raw/main/README.md | 2024-07-18 | 2026-11-30 | "New applications/projects should use the latest mainline Granite language model family" | C08 벤치, 신규 사용 비권장 반증 |
| S19 | 1차 | Phi-4-mini-instruct 모델 카드 | https://huggingface.co/microsoft/Phi-4-mini-instruct/raw/main/README.md | 2025-02-19 (HF 리포 생성일; 카드에 발표일 표기 없음) | 2026-11-30 | "Phi-4-mini-instruct is a lightweight open model built upon synthetic data and filtered publicly available websites" | C15 규격·128K, 코드 수치 부재 확인 |
| S20 | 1차 | Phi-4-Mini Technical Report | arXiv:2503.01743 (https://arxiv.org/html/2503.01743v1) | **2025-03-03 (정본)** | 2026-11-30 | "Phi-4-Mini is a 3.8-billion-parameter language model trained on high-quality web and synthetic data" | C15 3.8B·32층·GQA 8KV |
| S21 | 2차 | Benchmark Almanac — Qwen3-14B | https://www.benchmarkalmanac.com/models/qwen3-14b/ | 2026 (동적 집계 페이지 — 게시일 미확인) | 2026-11-30 | "Qwen3-14B ranks first on 4 of the 132 benchmarks with five or more models scored." | C11 LCB 63.5·Codeforces 1766·Multi-LCB 42.4·BFCL 70.4 |
| S22 | 2차 | Benchmark Almanac — Qwen3-30B-A3B | https://www.benchmarkalmanac.com/models/qwen3-30b-a3b/ | 2026 (동적 집계 페이지 — 게시일 미확인) | 2026-11-30 | "Qwen3-30B-A3B places in the top three on ProOPF-B." | C12 LCB 62.6·Codeforces 1974·Multi-LCB 45.5·SWE-Dev 24.3 |
| S23 | 2차 | Benchmark Almanac — Gemma 3 12B | https://www.benchmarkalmanac.com/models/gemma-3-12b/ | 2026 (동적 집계 페이지 — 게시일 미확인) | 2026-11-30 | "Gemma 3 12B ranks first on 3 of the 227 benchmarks with five or more models scored." | C14 HumanEval 85.4·MBPP 73·LCB 24.6·Natural2Code 80.7 |
| S24 | 2차 | Benchmark Almanac — Qwen3-Coder-30B-A3B-Instruct | https://www.benchmarkalmanac.com/models/qwen3-coder-30b-a3b-instruct/ | 2026 (동적 집계 페이지 — 게시일 미확인) | 2026-11-30 | "Its best score on each benchmark, and where that ranks among every model with a score there." | C03 SWE-bench 51.6·Terminal-Bench Pro 18.6·Multi-LCB 31.4 |
| S25 | 2차 | HF 토론 — SWE-bench Verified Repro | https://huggingface.co/Qwen/Qwen3-Coder-30B-A3B-Instruct/discussions/30 | 2025-10-22 | 2026-11-30 | "how the score of 51.6 was obtained for Qwen3-Coder-30B-A3B-Instruct on SWE-bench Verified with Openhands (100 turns) scaffolding" | C03 스캐폴드·조건 불명(재현 미확인) |
| S26 | 2차 | AI Atlas — Qwen3-Coder-30B-A3B-Instruct | https://www.ai-atlas.co/models/qwen3-coder-30b-a3b-instruct | 2026 (동적 집계 페이지 — 게시일 미확인) | 2026-11-30 | "Benchmark results grouped by comparability group" | C03 Terminal-Bench 15.2·tau²-bench 34.5·SWE-bench 51.6(OpenHands) |
| S27 | 2차 | Qwen3 Technical Report (ar5iv 재배포) | https://ar5iv.labs.arxiv.org/html/2505.09388 | 2025-05-14 | 2026-11-30 | "Qwen3 comprises a series of large language models (LLMs) designed to advance performance, efficiency, and multilingual capabilities." | S11 표 교차 확인용 |
| S28 | 1차 | Qwen3-14B 모델 카드 | https://huggingface.co/Qwen/Qwen3-14B/raw/main/README.md | 2025-04-29 (공개일; HF 리포 생성 2025-04-27) | 2026-11-30 | "Context Length: 32,768 natively and 131,072 tokens with YaRN" | C11 규격(14.8B·40층·40Q/8KV·32,768/YaRN) |
| S29 | 1차 | Qwen3-30B-A3B 모델 카드 | https://huggingface.co/Qwen/Qwen3-30B-A3B/raw/main/README.md | 2025-04-29 (공개일; HF 리포 생성 2025-04-27) | 2026-11-30 | "Context Length: 32,768 natively and 131,072 tokens with YaRN" | C12 규격(30.5B 총/3.3B 활성·128 experts·32,768/YaRN), YaRN 시 품질 저하 경고 |
| S30 | 1차 | Llama-3.1-8B-Instruct 모델 카드 | https://huggingface.co/meta-llama/Llama-3.1-8B-Instruct | 2024-07-23 (공개일; HF 리포 생성 2024-07-18) | 2026-11-30 | 미확인 — 본문 페이지 HTTP 401(게이트). HF API `/api/models/meta-llama/Llama-3.1-8B-Instruct` 조회는 200(리포 존재·created_at 확인). 규격은 S14 MODEL_CARD 로 확인 | C13 규격·131,072 문맥·커뮤니티 양자화 전제 |
| S31 | 1차 | gemma-3-12b-it 모델 카드 | https://huggingface.co/google/gemma-3-12b-it | 2025-03-12 (공개일; HF 리포 생성 2025-03-01) | 2026-11-30 | 미확인 — 본문 페이지 HTTP 401(게이트). HF API `/api/models/google/gemma-3-12b-it` 조회는 200(리포 존재·created_at 확인). 규격은 S32 문서로 확인 | C14 규격(12B·128K 입력/8,192 출력·Gemma Terms), QAT Q4_0 공식 GGUF |
| S32 | 1차 | Gemma 3 model card (Gemma Docs) | https://gemma.ai/models/gemma-3/ | 미확인 (문서에 게시일 표기 없음) — 모델 공개일은 2025-03-12(S31) | 2026-11-30 | "Total input context of 128K tokens for the 4B, 12B, and 27B sizes, and 32K tokens for the 1B and 270M sizes." | C14 입력 문맥 128K·크기별 차등(1B 32K) |
| S33 | 1차 | Seed-Coder 기술보고서 | arXiv:2506.03524 (https://arxiv.org/abs/2506.03524) | 2025-06-04 (arXiv v1 제출일) | 2026-11-30 | "Current open-source LLMs often heavily rely on human effort to produce their code pretraining data" | C07 8B base/instruct/reasoning 계열·데이터 필터 서사 |
| S34 | 1차 | Scaling Granite Code Models to 128K Context | arXiv:2407.13739 (https://arxiv.org/abs/2407.13739) | 2024-07-18 | 2026-11-30 | "This paper introduces long-context Granite code models that support effective context windows of up to 128K tokens." | C08 128K 확장 방식(continual pretraining·RoPE base 증분) |
| S35 | 1차 | Codestral-22B-v0.1 모델 카드 | https://huggingface.co/mistralai/Codestral-22B-v0.1/raw/main/README.md | 2024-05-29 (HF 리포 생성일; 카드에 발표일 표기 없음) | 2026-11-30 | "Codestral-22B-v0.1 is trained on a diverse dataset of 80+ programming languages" | C05 22B·80+언어·MNPL-0.1 라이선스 |
| S36 | 1차 | Devstral-Small-2507 모델 카드 | https://huggingface.co/mistralai/Devstral-Small-2507/raw/main/README.md | 2025-07-10 (공개일; HF 리포 생성 2025-07-04) | 2026-11-30 | "therefore it has a long context window of up to 128k tokens" | C09 24B·128k·Apache-2.0·Mistral-Small-3.1 파인튜닝 |
| S37 | 1차 | Devstral-Small-2507 공식 GGUF 리포 | https://huggingface.co/mistralai/Devstral-Small-2507_gguf/raw/main/README.md | 2025-07-10 (공개일; HF 리포 생성 2025-07-07) | 2026-11-30 | "[목록 인용] Q8_0 / Q5_K_M / Q4_K_M" | C09 공식 GGUF 양자화 변형 3종 존재 |

## 날짜 정본·불일치

- **S20 Phi-4-mini (arXiv:2503.01743) = 2025-03-03 이 정본이다.** arXiv abs 페이지의 v1 제출 표기("Submitted on 3 Mar 2025")와 일치한다. `models.md` 는 같은 논문을 2025-03-07 로 적고 있으나, 이 파일의 2025-03-03 을 정본으로 삼는다(`models.md` 는 쓰기 범위 밖이라 이번 작업에서 고치지 않았다 — 후속 작업에서 이 값으로 맞춘다).
- **S33 Seed-Coder arXiv:2506.03524 = 2025-06-04.** arXiv v1 제출 표기("Submitted on 4 Jun 2025") 기준. `models.md` 의 2025-06-05 와 1일 차이가 있으며 이 파일을 정본으로 삼는다.
- **S04 Qwen2.5-Coder-3B 카드 = 2024-11-06.** 종전 기재 "미확인(모델 2024-09)" 는 계열 초기 공개 시점을 옮긴 값으로, 카드 리포 생성일과 맞지 않아 HF API `created_at` 값으로 교체했다. 발표일 자체는 카드에 표기되지 않아 `미확인` 이다.
- **HF 리포 생성일**은 Hugging Face API(`/api/models/<id>` 의 `created_at`)로 2026-11-30 에 조회한 값이다. 발표일이 카드에 없는 행(S03·S04·S06·S16·S19·S35)에만 병기했고, 발표일로 승격하지 않았다.
- **동적 집계 페이지**(S21·S22·S23·S24·S26)는 페이지에 게시일이 없어 연도(2026)만 확인되고 발표일은 `미확인` 이다. 조회일은 접근일 열(2026-11-30)로만 남긴다.

## 발표일 12개월 이내 비율

- 기준일: **2026-11-30**. "12개월 이내" = 발표일이 **2025-11-30 이후**.
- 해당: S21, S22, S23, S24, S26 = **5개** (모두 2026년 조회 페이지 — 게시일 자체는 미확인, 연도만 확인)
- 전체: **37행** (독립 고유 **36개** — S27 은 S11 의 ar5iv 재배포라 독립 출처로 세지 않음).
- 비율: 행 기준 5 ÷ 37 = **13.5%**, 독립 기준 5 ÷ 36 = **13.9%** (둘 다 "고유 25개 이상" 요건 충족).
- 해석: 이 라운드의 벤치 근거는 대부분 2024~2025년 모델 발표 자료다. 12개월 이내 출처가 5개뿐인 이유는 (a) 후보 모델 자체가 2024~2025년 공개이고, (b) 2026년 신규 출처는 집계 사이트뿐이기 때문이다. **최신성 부족을 게이트 완화로 상쇄하지 않는다.**

## 후보별 1차 출처 수 (C10)

15개 후보 전원이 **1차 출처 2개 이상**을 갖는다. 2개 미만 후보는 **0개**다.

| 후보 | 1차 출처 (sources.md ID) | 개수 |
|---|---|---|
| C01 Qwen2.5-Coder-7B | S01, S02, S03 | 3 |
| C02 Qwen2.5-Coder-3B | S01, S02, S04 | 3 |
| C03 Qwen3-Coder-30B-A3B | S09, S10 | 2 |
| C04 DeepSeek-Coder-V2-Lite | S05, S06 | 2 |
| C05 Codestral-22B | S07, S35 | 2 |
| C06 StarCoder2-15B-Instruct | S16, S17 | 2 |
| C07 Seed-Coder-8B | S15, S33 | 2 |
| C08 granite-8b-code-instruct-128k | S18, S34 | 2 |
| C09 Devstral-Small-2507 | S08, S36, S37 | 3 |
| C10 Qwen3-8B | S12, S13 | 2 |
| C11 Qwen3-14B | S11, S12, S28 | 3 |
| C12 Qwen3-30B-A3B | S11, S12, S29 | 3 |
| C13 Llama-3.1-8B-Instruct | S14, S30 | 2 |
| C14 Gemma-3-12B-IT | S31, S32 | 2 |
| C15 Phi-4-mini | S19, S20 | 2 |

- 비고 1: 1차 출처가 **수치를 담고 있는지**는 별개 문제다. C03·C05 처럼 1차 출처 2개를 갖췄어도 자체 벤치 수치가 없는 후보는 `models.md`·`ranking.md` 에서 `미확인`·2차 인용으로 표기한다. 이 표는 **출처 개수**만 센다.
- 비고 2: S30·S31 은 게이트 리포라 본문이 HTTP 401 이다. 리포 존재는 HF API(`/api/models/<id>`) **200 응답·`created_at` 값**으로 확인했고, 본문만 읽지 못해 인용 칸은 `미확인` 이다.

## 내부 근거 파일 (URL 아님)

| 파일 | 쓰인 주장 |
|---|---|
| `docs/research/2026-11-agentic-ide/models.md` | 후보 15개 정의, 양자화 배포 형식, 라이선스 |
| `docs/research/2026-11-agentic-ide/reuse-audit.md` | 재조사 제외 목록, C03 4bit 용량 초과(B04:11 인용) |
| `docs/research/16gb-agents/B04-quantization.md` | 30B-MoE 4bit 17.28 GiB > 14 GiB |
| `docs/research/2026-11-agentic-ide/README.md` | 게이트 G1~G5, 조건 C1~C23 정의 |

## 정정 이력

| 날짜 | 내용 | 근거 |
|---|---|---|
| 2026-11-30 | 최초 작성 — 27행 | task w2 (run_inst_af82cb368efc40538611_36) |
| 2026-11-30 | 1차 출처 10건 추가(S28~S37), 발표일 5행 보강·1행 정본 표시·6행 `미확인` 사유 기재, 후보별 1차 출처 수 표 신설, 인용 규칙·날짜 규칙 절 추가 | task c1 (run run_inst_af82cb368efc40538611_38), 검증자 b10·b11 지적 |
