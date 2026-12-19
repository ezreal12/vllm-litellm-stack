# quality.md — 후보 15개의 코딩 벤치마크와 조건

- 작성: 2026-11-30 (task w2, wave 2)
- 입력: `docs/research/2026-11-agentic-ide/models.md` 의 후보 C01~C15 (15개)
- 이 파일이 답하는 것: 후보별 코딩 벤치 3종 이상의 점수·조건(양자화/컨텍스트/도구)·출처, 벤치 간 순위 상충, 상위 3개 반증, 게이트 판정
- 이 파일이 답하지 않는 것: 이 PC 실측(별도 작업), VRAM 산출, 서빙 속도

## 표기 규칙

| 표기 | 의미 |
|---|---|
| 실측 | 이 PC 에서 직접 실행한 값. 본문 벤치 표에는 없고, wave 7 §10 에만 있다 |
| 1차 | 모델 개발사·논문 저자가 직접 발표한 값 |
| 2차 | 제3자(타 연구소·집계 사이트)가 측정·정리한 값 |
| 미확인 | 확인하지 못한 값. 추정으로 채우지 않았다 |

**측정일 주의**: 원문이 벤치 측정일을 따로 밝히지 않는 경우가 대부분이라, 아래 표의 날짜는 **출처 발표일**이다(측정일 아님). 접근일은 모두 **2026-11-30** 이다. 측정일이 원문에 명시된 경우만 "측정일"로 적었다.

**양자화 주의(전 후보 공통)**: 이 라운드에서 확인한 점수는 모두 원문이 밝힌 설정(대개 BF16 또는 FP8, 일부 미기재)이다. **AWQ/GPTQ/GGUF 4bit 등 양자화 후 재측정한 점수는 어느 후보에서도 확인하지 못했다.** 따라서 모든 후보의 "양자화 후 점수"는 **미확인**이며, 아래 표의 양자화 열이 `미확인(원문 미기재)` 인 행은 "양자화하지 않은 원본 평가"로 읽어야 한다. 16GB 적재는 4bit 를 전제하므로(models.md 적재 가설), **이 파일의 점수를 4bit 성능으로 인용하면 안 된다.**

## 집계

| 항목 | 값 |
|---|---|
| 후보 수 | **15** (C01~C15) |
| 벤치 행 수 | **84** (미확인 행 4 포함) |
| 벤치 3종 이상 확보 후보 | **14** (C01, C02, C03, C04, C05, C06, C07, C08, C10, C11, C12, C13, C14, C15) |
| 벤치 3종 미달 후보 | **1** (C09) |
| agentic(SWE-bench Verified·Aider Polyglot·tau-bench) 점수 보유 | **6** (C01, C02, C03, C04, C05, C09) |
| agentic 점수 미확인 | **9** (C06, C07, C08, C10, C11, C12, C13, C14, C15) |
| 양자화 후 점수 보유 | **0** (전 후보 미확인) |

---

## C01 `Qwen/Qwen2.5-Coder-7B-Instruct`

| 벤치 | 점수 | 양자화 | 컨텍스트 | 도구 | 출처 | 날짜 | 유형 |
|---|---|---|---|---|---|---|---|
| HumanEval | 88.4 | 미확인(원문 미기재) | 미확인 | 없음 | S15 | 2025-05-19 | 2차 |
| MBPP | 83.5 | 미확인(원문 미기재) | 미확인 | 없음 | S15 | 2025-05-19 | 2차 |
| BigCodeBench Full / Hard | 48.8 / 20.3 | 미확인(원문 미기재) | 미확인 | 없음 | S15 | 2025-05-19 | 2차 |
| LiveCodeBench (2410–2502) | 17.3 | 미확인(원문 미기재) | 미확인 | 없음 | S15 | 2025-05-19 | 2차 |
| LiveCodeBench (2407–2409) | 37.6 | 미확인(원문 미기재) | 미확인 | 없음 | S01 | 2024-09-18 | 1차 |
| Aider pass@1 / pass@2 | 51.9 / 57.9 | 미확인(원문 미기재) | 미확인 | 없음(whole edit-format) | S01 | 2024-09-18 | 1차 |
| CRUXEval Input/Output CoT | 65.8 / 65.9 | 미확인(원문 미기재) | 미확인 | 없음 | S01 | 2024-09-18 | 1차 |
| BigCodeBench-Instruct Full / Hard | 41.0 / 18.2 | 미확인(원문 미기재) | 미확인 | 없음 | S01 | 2024-09-18 | 1차 |

- agentic 충족: **Aider(51.9)**. 도구 사용 없이 파일 편집만 수행하는 벤치다.
- 양자화 후 점수: **미확인**. AWQ 4bit 배포본은 존재하나 재평가 수치가 없다(models.md C01).

## C02 `Qwen/Qwen2.5-Coder-3B-Instruct`

| 벤치 | 점수 | 양자화 | 컨텍스트 | 도구 | 출처 | 날짜 | 유형 |
|---|---|---|---|---|---|---|---|
| Aider pass@1 / pass@2 | 33.8 / 39.1 | 미확인(원문 미기재) | 미확인 | 없음(whole edit-format) | S01 | 2024-09-18 | 1차 |
| CRUXEval Input/Output CoT | 45.4 / 37.5 | 미확인(원문 미기재) | 미확인 | 없음 | S01 | 2024-09-18 | 1차 |
| HumanEval | 84.1 | 미확인(원문 미기재) | 미확인 | 없음 | S01(v3) | 2024-11-12 | 1차 |
| MBPP | 73.6 | 미확인(원문 미기재) | 미확인 | 없음 | S01(v3) | 2024-11-12 | 1차 |
| BigCodeBench Full / Hard | 35.8 / 14.2 | 미확인(원문 미기재) | 미확인 | 없음 | S01(v3) | 2024-11-12 | 1차 |
| LiveCodeBench (Pass@1) | 10.8 | 미확인(원문 미기재) | 미확인 | 없음 | S01(v3) | 2024-11-12 | 1차 |
| MultiPL-E (8언어 평균) | 미확인 | — | — | — | S01(v3) | — | — |

- agentic 충족: **Aider(33.8)**.
- 게이트 충족: 벤치 3종 이상 확보(HumanEval·MBPP·BigCodeBench·LiveCodeBench + Aider·CRUXEval). HumanEval 84.1·MBPP 73.6·BigCodeBench Full/Hard 35.8/14.2·LiveCodeBench 10.8 은 **arXiv 2409.12186v3**(2024-11-12 개정판) Table 16 에서 확인. MultiPL-E 는 v3 Table 17 이 8개 언어별 값만 실어 단일 평균이 없어 **미확인**.
- 양자화 후 점수: **미확인**.

## C03 `Qwen/Qwen3-Coder-30B-A3B-Instruct`

| 벤치 | 점수 | 양자화 | 컨텍스트 | 도구 | 출처 | 날짜 | 유형 |
|---|---|---|---|---|---|---|---|
| SWE-bench Verified | 51.6 | 미확인(원문 미기재) | 미확인 | 있음(OpenHands, 100턴) | S24·S25 | 2025-10-22 | 2차 |
| Terminal-Bench Pro | 18.6 | 미확인 | 미확인 | 있음(터미널 조작) | S24 | 2026(동적) | 2차 |
| Terminal-Bench (hard, AA 평가) | 15.2 | 미확인 | 미확인 | 있음 | S26 | 2026(동적) | 2차 |
| tau²-bench (Telecom) pass^1 | 34.5 | 미확인 | 미확인 | 있음(에이전트 루프) | S26 | 2026(동적) | 2차 |
| Multi-LCB | 31.4 | 미확인 | 미확인 | 없음 | S24 | 2026(동적) | 2차 |

- agentic 충족: **SWE-bench Verified 51.6**(OpenHands 스캐폴드), tau²-bench 34.5.
- 1차 수치 없음: 개발사 카드(S09)·블로그(S10)는 SWE-Bench Verified 성능이 앞선다고만 쓰고([요약]) 숫자를 싣지 않는다. 위 숫자는 전부 2차다.
- 양자화 후 점수: **미확인**.

## C04 `deepseek-ai/DeepSeek-Coder-V2-Lite-Instruct`

| 벤치 | 점수 | 양자화 | 컨텍스트 | 도구 | 출처 | 날짜 | 유형 |
|---|---|---|---|---|---|---|---|
| HumanEval (Python) | 81.1 | 미확인(원문 미기재) | 128K | 없음(zero-shot, greedy) | S05 | 2024-06-17 | 1차 |
| MBPP+ | 68.8 | 미확인(원문 미기재) | 128K | 없음 | S05 | 2024-06-17 | 1차 |
| LiveCodeBench (2401–0601) | 24.3 | 미확인(원문 미기재) | 128K | 없음 | S05 | 2024-06-17 | 1차 |
| Aider (whole format) | 44.4 | 미확인(원문 미기재) | 128K | 없음 | S05 | 2024-06-17 | 1차 |
| SWE-bench | 0.0 | 미확인(원문 미기재) | 128K | 있음(패치 생성) | S05 | 2024-06-17 | 1차 |

- agentic 충족: **Aider 44.4**, SWE-bench 0.0.
- 양자화 후 점수: **미확인**. 커뮤니티 AWQ·GGUF만 존재.

## C05 `mistralai/Codestral-22B-v0.1`

| 벤치 | 점수 | 양자화 | 컨텍스트 | 도구 | 출처 | 날짜 | 유형 |
|---|---|---|---|---|---|---|---|
| HumanEval (Python) | 78.1 | 미확인(원문 미기재) | 미확인 | 없음(greedy) | S05 | 2024-06-17 | 1차(타사 측정) |
| MBPP+ | 68.2 | 미확인(원문 미기재) | 미확인 | 없음 | S05 | 2024-06-17 | 1차(타사 측정) |
| LiveCodeBench (2401–0601) | 31.0 | 미확인(원문 미기재) | 미확인 | 없음 | S05 | 2024-06-17 | 1차(타사 측정) |
| Aider (whole format) | 51.1 | 미확인(원문 미기재) | 미확인 | 없음 | S05 | 2024-06-17 | 1차(타사 측정) |
| SWE-bench | 2.7 | 미확인(원문 미기재) | 미확인 | 있음(패치 생성) | S05 | 2024-06-17 | 1차(타사 측정) |

- 주의: 위 수치는 **Mistral 이 아니라 DeepSeek-AI 가 동일 스크립트로 측정**한 값이다(S05 Table 3·4·7). Mistral 자체 블로그(S07)는 숫자 표를 싣지 않는다.
- agentic 충족: **Aider 51.1**.
- 양자화 후 점수: **미확인**.

## C06 `bigcode/starcoder2-15b-instruct-v0.1`

| 벤치 | 점수 | 양자화 | 컨텍스트 | 도구 | 출처 | 날짜 | 유형 |
|---|---|---|---|---|---|---|---|
| HumanEval | 72.6 | 미확인(원문 미기재) | 미확인 | 없음 | S16 | 2024(일자 미확인) | 1차 |
| HumanEval+ | 63.4 | 미확인(원문 미기재) | 미확인 | 없음 | S16 | 2024(일자 미확인) | 1차 |
| MBPP | 75.2 | 미확인(원문 미기재) | 미확인 | 없음 | S16 | 2024(일자 미확인) | 1차 |
| MBPP+ | 61.2 | 미확인(원문 미기재) | 미확인 | 없음 | S16 | 2024(일자 미확인) | 1차 |
| DS-1000 | 40.6 | 미확인(원문 미기재) | 미확인 | 없음 | S16 | 2024(일자 미확인) | 1차 |
| LiveCodeBench (code generation) | 20.4 | 미확인(원문 미기재) | 미확인 | 없음 | S16 | 2024(일자 미확인) | 1차 |
| Aider | 미확인 | — | — | — | S01 | 2024-09-18 | 1차(원문 "-") |

- agentic 충족: **미확인**. Qwen2.5-Coder 보고서의 Aider 표가 이 모델을 `-`(미평가)로 둔다(S01 Table 19).
- 양자화 후 점수: **미확인**.

## C07 `ByteDance-Seed/Seed-Coder-8B-Instruct`

| 벤치 | 점수 | 양자화 | 컨텍스트 | 도구 | 출처 | 날짜 | 유형 |
|---|---|---|---|---|---|---|---|
| HumanEval | 84.8 | 미확인(원문 미기재) | 미확인 | 없음 | S15 | 2025-05-19 | 1차 |
| MBPP | 85.2 | 미확인(원문 미기재) | 미확인 | 없음 | S15 | 2025-05-19 | 1차 |
| MHPP | 36.2 | 미확인(원문 미기재) | 미확인 | 없음 | S15 | 2025-05-19 | 1차 |
| BigCodeBench Full / Hard | 53.3 / 26.4 | 미확인(원문 미기재) | 미확인 | 없음 | S15 | 2025-05-19 | 1차 |
| LiveCodeBench (2410–2502) | 24.7 | 미확인(원문 미기재) | 미확인 | 없음 | S15 | 2025-05-19 | 1차 |

- agentic 충족: **미확인**(SWE-bench/Aider/tau 계열 수치 없음).
- 양자화 후 점수: **미확인**.

## C08 `ibm-granite/granite-8b-code-instruct-128k`

| 벤치 | 점수 | 양자화 | 컨텍스트 | 도구 | 출처 | 날짜 | 유형 |
|---|---|---|---|---|---|---|---|
| HumanEvalSynthesis (Python) | 62.2 | 미확인(원문 미기재) | 128K | 없음 | S18 | 2024-07-18 | 1차 |
| HumanEvalSynthesis (평균) | 51.4 | 미확인(원문 미기재) | 128K | 없음 | S18 | 2024-07-18 | 1차 |
| HumanEvalExplain (평균) | 38.9 | 미확인(원문 미기재) | 128K | 없음 | S18 | 2024-07-18 | 1차 |
| HumanEvalFix (평균) | 38.3 | 미확인(원문 미기재) | 128K | 없음 | S18 | 2024-07-18 | 1차 |
| RepoQA (Python@16K) | 73.0 | 미확인(원문 미기재) | 16K | 없음 | S18 | 2024-07-18 | 1차 |

- agentic 충족: **미확인**.
- 카드가 "New applications/projects should use the latest mainline Granite language model family"라고 명시한다(S18). 후보 유지 이유는 128K 문맥뿐이다.
- 양자화 후 점수: **미확인**.

## C09 `mistralai/Devstral-Small-2507`

| 벤치 | 점수 | 양자화 | 컨텍스트 | 도구 | 출처 | 날짜 | 유형 |
|---|---|---|---|---|---|---|---|
| SWE-bench Verified | 46.8 | 미확인(원문 미기재) | 미확인 | 있음(OpenHands 스캐폴드) | S08 | 2025-05-21 | 1차 |
| HumanEval | 미확인 | — | — | — | S36 | — | — |
| LiveCodeBench | 미확인 | — | — | — | S36 | — | — |

- agentic 충족: **SWE-bench Verified 46.8**.
- **게이트 미달(유지)**: 벤치 1종만 확보. 모델 카드 원문을 **2026-11-30 재확인**했으나 'Benchmark Results' 절에 SWE-Bench Verified 표만 있고 HumanEval·LiveCodeBench 수치가 없다(S36). 제3자 측정도 확인하지 못했다.
- 양자화 후 점수: **미확인**. 공식 GGUF(Q4_K_M 등)는 존재하나 재평가 수치가 없다.

## C10 `Qwen/Qwen3-8B`

| 벤치 | 점수 | 양자화 | 컨텍스트 | 도구 | 출처 | 날짜 | 유형 |
|---|---|---|---|---|---|---|---|
| HumanEval | 84.8 | 미확인(원문 미기재) | 미확인 | 없음 | S15 | 2025-05-19 | 2차 |
| MBPP | 77.0 | 미확인(원문 미기재) | 미확인 | 없음 | S15 | 2025-05-19 | 2차 |
| BigCodeBench Full / Hard | 51.7 / 23.0 | 미확인(원문 미기재) | 미확인 | 없음 | S15 | 2025-05-19 | 2차 |
| LiveCodeBench (2410–2502) | 23.5 | 미확인(원문 미기재) | 미확인 | 없음 | S15 | 2025-05-19 | 2차 |
| EvalPlus (base 모델, 참고) | 67.65 | 미확인(원문 미기재) | 미확인 | 없음 | S11 | 2025-05-14 | 1차(base) |

- agentic 충족: **미확인**. BFCL(도구 호출)은 있으나 요구된 3종(SWE-bench/Aider/tau)이 아니다.
- 양자화 후 점수: **미확인**.

## C11 `Qwen/Qwen3-14B`

| 벤치 | 점수 | 양자화 | 컨텍스트 | 도구 | 출처 | 날짜 | 유형 |
|---|---|---|---|---|---|---|---|
| LiveCodeBench v5 (thinking) | 63.5 | 미확인(원문 미기재) | 미확인 | 없음 | S21 | 2026(동적) | 2차(1차 표 인용) |
| Codeforces rating (thinking) | 1766 | 미확인(원문 미기재) | 미확인 | 없음 | S21 | 2026(동적) | 2차(1차 표 인용) |
| Multi-LCB | 42.4 | 미확인(원문 미기재) | 미확인 | 없음 | S21 | 2026(동적) | 2차 |
| BFCL (thinking) | 70.4 | 미확인(원문 미기재) | 미확인 | 있음(함수 호출) | S21 | 2026(동적) | 2차(1차 표 인용) |

- agentic 충족: **미확인**. AppWorld(86.9 Test-Normal)는 에이전트 벤치이나 요구 3종이 아니다.
- 양자화 후 점수: **미확인**.

## C12 `Qwen/Qwen3-30B-A3B`

| 벤치 | 점수 | 양자화 | 컨텍스트 | 도구 | 출처 | 날짜 | 유형 |
|---|---|---|---|---|---|---|---|
| LiveCodeBench v5 (thinking) | 62.6 | 미확인(원문 미기재) | 미확인 | 없음 | S22 | 2026(동적) | 2차(1차 표 인용) |
| Codeforces rating (thinking) | 1974 | 미확인(원문 미기재) | 미확인 | 없음 | S22 | 2026(동적) | 2차(1차 표 인용) |
| Multi-LCB | 45.5 | 미확인(원문 미기재) | 미확인 | 없음 | S22 | 2026(동적) | 2차 |
| SWE-Dev | 24.3 | 미확인(원문 미기재) | 미확인 | 있음 | S22 | 2026(동적) | 2차 |

- agentic 충족: **미확인**(SWE-Dev 는 요구 3종이 아님).
- 양자화 후 점수: **미확인**.

## C13 `meta-llama/Llama-3.1-8B-Instruct`

| 벤치 | 점수 | 양자화 | 컨텍스트 | 도구 | 출처 | 날짜 | 유형 |
|---|---|---|---|---|---|---|---|
| HumanEval | 72.6 | 미확인(원문 미기재) | 128K | 없음(0-shot, pass@1) | S14 | 2024-07-23 | 1차 |
| MBPP | 72.8 | 미확인(원문 미기재) | 128K | 없음(0-shot) | S14 | 2024-07-23 | 1차 |
| MultiPL-E HumanEval | 50.8 | 미확인(원문 미기재) | 128K | 없음 | S14 | 2024-07-23 | 1차 |
| MultiPL-E MBPP | 52.4 | 미확인(원문 미기재) | 128K | 없음 | S14 | 2024-07-23 | 1차 |
| BFCL | 76.1 | 미확인(원문 미기재) | 128K | 있음(함수 호출) | S14 | 2024-07-23 | 1차 |
| HumanEval / MBPP (타사) | 68.3 / 70.1 | 미확인(원문 미기재) | 미확인 | 없음 | S15 | 2025-05-19 | 2차 |
| BigCodeBench / LCB (타사) | 40.5 / 11.5 | 미확인(원문 미기재) | 미확인 | 없음 | S15 | 2025-05-19 | 2차 |

- agentic 충족: **미확인**. BFCL 은 요구 3종이 아니다.
- 양자화 후 점수: **미확인**. 공식 양자화 배포본 자체가 없다(models.md C13).

## C14 `google/gemma-3-12b-it`

| 벤치 | 점수 | 양자화 | 컨텍스트 | 도구 | 출처 | 날짜 | 유형 |
|---|---|---|---|---|---|---|---|
| HumanEval | 85.4 | 미확인(원문 미기재) | 미확인 | 없음(IT, 0-shot) | S23 | 2026(동적) | 2차(1차 표 인용) |
| MBPP | 73 | 미확인(원문 미기재) | 미확인 | 없음(IT, 0-shot) | S23 | 2026(동적) | 2차(1차 표 인용) |
| LiveCodeBench | 24.6 | 미확인(원문 미기재) | 미확인 | 없음 | S23 | 2026(동적) | 2차(1차 표 인용) |
| Natural2Code | 80.7 | 미확인(원문 미기재) | 미확인 | 없음 | S23 | 2026(동적) | 2차(1차 표 인용) |
| Bird-SQL | 47.9 | 미확인(원문 미기재) | 미확인 | 없음 | S23 | 2026(동적) | 2차(1차 표 인용) |

- agentic 충족: **미확인**.
- 양자화 후 점수: **미확인**. 공식 QAT Q4_0 GGUF 는 있으나 재평가 수치가 없다.

## C15 `microsoft/Phi-4-mini-instruct`

| 벤치 | 점수 | 양자화 | 컨텍스트 | 도구 | 출처 | 날짜 | 유형 |
|---|---|---|---|---|---|---|---|
| HumanEval (0-shot) | 74.4 | 미확인(원문 미기재) | 미확인 | 없음 | S20 | 2025-03-03 | 1차 |
| HumanEval+ (0-shot) | 68.3 | 미확인(원문 미기재) | 미확인 | 없음 | S20 | 2025-03-03 | 1차 |
| MBPP (3-shot) | 65.3 | 미확인(원문 미기재) | 미확인 | 없음 | S20 | 2025-03-03 | 1차 |
| MBPP+ (3-shot) | 63.8 | 미확인(원문 미기재) | 미확인 | 없음 | S20 | 2025-03-03 | 1차 |
| BigCodeBench (Completion, 0-shot) | 43.0 | 미확인(원문 미기재) | 미확인 | 없음 | S20 | 2025-03-03 | 1차 |
| BigCodeBench (instruct, 0-shot) | 33.8 | 미확인(원문 미기재) | 미확인 | 없음 | S20 | 2025-03-03 | 1차 |
| LiveCodeBench (LCB) | 19.9 | 미확인(원문 미기재) | 미확인 | 없음 | S20 | 2025-03-03 | 1차 |
| LiveBench | 30.5 | 미확인(원문 미기재) | 미확인 | 없음 | S20 | 2025-03-03 | 1차 |
| Spider (4-shot) | 42.2 | 미확인(원문 미기재) | 미확인 | 없음 | S20 | 2025-03-03 | 1차 |

- 게이트 충족: 벤치 3종 이상. 위 9개 코딩 벤치 수치는 **Phi-4-Mini 기술보고서 arXiv 2503.01743v1 §4.2.2 Table 8** 의 Phi-4-Mini(3.8B) 열에서 2026-11-30 직접 확인했다. 원문 표의 9종 평균은 49.0 이다.
- agentic 충족: **미확인**(SWE-bench·Aider·tau 계열 수치 없음).
- 양자화 후 점수: **미확인**.

## 미달 후보 — 결손 벤치와 사유 (한 줄씩)

| 후보 | 없는 벤치 | 사유 |
|---|---|---|
| C09 Devstral-Small-2507 | HumanEval·LiveCodeBench | 모델 카드(S36)를 2026-11-30 재확인했으나 SWE-Bench Verified 표만 존재. 개발사가 SWE-bench 외 코딩 벤치를 공개하지 않음. 제3자 측정도 미확인 |
---

## 벤치 간 순위 상충

### 상충 1 — C01 vs C07 (HumanEval 은 C01 우위, 나머지는 C07 우위)

| 벤치 | C01 Qwen2.5-Coder-7B | C07 Seed-Coder-8B | 우위 |
|---|---|---|---|
| HumanEval | **88.4** | 84.8 | C01 |
| MBPP | 83.5 | **85.2** | C07 |
| BigCodeBench Full | 48.8 | **53.3** | C07 |
| LiveCodeBench (2410–2502) | 17.3 | **24.7** | C07 |

**해석**: HumanEval 은 함수 하나를 닫힌 조건에서 완성하는 단일 파일 과제다. 반면 BigCodeBench·LiveCodeBench 는 라이브러리 조합과 최신 문제를 다뤄 OOD 일반화를 더 강하게 요구한다. C01 의 HumanEval 우위는 SFT 데이터가 HumanEval 유사 과제에 두껍게 깔린 결과일 수 있고, 실제 IDE 백엔드가 마주치는 "낯선 라이브러리 + 최신 API" 조건에서는 C07 이 앞선다. 따라서 HumanEval 단일 수치로 후보를 정렬하면 안 된다. 이 라운드의 목표(에이전틱 IDE)에는 **LiveCodeBench·BigCodeBench 쪽 가중치가 더 높다**.

### 상충 2 — C11 vs C12 (LiveCodeBench 는 C11 우위, Codeforces 는 C12 우위)

| 벤치 | C11 Qwen3-14B | C12 Qwen3-30B-A3B | 우위 |
|---|---|---|---|
| LiveCodeBench v5 | **63.5** | 62.6 | C11 |
| Codeforces rating | 1766 | **1974** | C12 |
| Multi-LCB | 42.4 | **45.5** | C12 |

**해석**: LiveCodeBench v5 는 고정된 최근 문제 집합의 pass@1 이고, Codeforces rating 은 실제 대회 레이팅 추정치다. MoE 인 C12 는 활성 파라미터가 3.3B 뿐이지만 총 파라미터가 30.5B 라 지식 저장량이 크고, 대회형 문제에서 총 파라미터 이점이 드러난다. 반대로 짧은 함수 단위 pass@1 에서는 dense 14B 와 차이가 사라진다. 즉 "MoE 30B 는 dense 14B 보다 항상 낫다"도, 그 반대도 성립하지 않는다. 16GB 적재에서는 C12 가 4bit 로도 예산을 넘기 쉬워(models.md), 이 상충은 "성능 우위가 적재 가능성 우위를 뜻하지 않는다"는 사례로 남긴다.

### 부수 상충 — 같은 모델, 다른 하네스

- C03 Terminal-Bench: 18.6(S24) vs 15.2(S26). 평가자·변형(hard)이 달라 직접 비교 불가.
- C01 LiveCodeBench: 37.6(S01, 2407–2409) vs 17.3(S15, 2410–2502). 문제 구간이 다르다.
- C13 HumanEval: 72.6(S14, Meta) vs 68.3(S15, ByteDance). 프롬프트·파서 차이.

**결론**: 벤치 점수는 하네스에 민감하다. 이 라운드의 게이트(G1~G5)는 자체 실측으로만 판정하며, 위 표의 점수는 후보 **선별**에만 쓴다.

---

## 상위 3개 후보의 반증

상위 3개는 "agentic 점수가 확인된 후보 중 해당 벤치 계열 최고점" 기준으로 골랐다: C03(SWE-bench 51.6), C01(Aider 51.9), C05(Aider 51.1).

### C03 Qwen3-Coder-30B-A3B — 반증 2건

1. **적재 불가에 가까운 총 파라미터**: 30.5B 총 파라미터는 4bit 배포본(Q4_K_M, 실효 약 4.867 bpw) 기준 약 17.28 GiB 로, 16GB 예산(가용 약 14 GiB)을 넘는다(`capacity.md:133` 가 정본, `docs/research/16gb-agents/B04-quantization.md:11` 근거). Q3 이하 또는 부분 오프로드가 필요하다.
2. **네이티브 262K 문맥은 16GB 에서 유지 불가**: 카드가 OOM 시 32,768 로 줄이도록 안내한다(S09). [요약] 목표 1(32k 이상)은 만족하지만, 카드의 최대치를 성능 근거로 쓰면 안 된다.
3. **터미널 조작 약함**: Terminal-Bench Pro 18.6% 는 23개 중 22위다(S24). 에이전틱 IDE 의 셸 작업에서 기대를 낮춰야 한다.
4. **1차 수치 부재**: SWE-bench 51.6 은 2차 집계·커뮤니티 확인뿐이다(S24·S25·S26).

### C01 Qwen2.5-Coder-7B-Instruct — 반증 2건

1. **에이전트 상한**: Aider 51.9 는 같은 계열 32B 의 60.9 보다 9점 낮다(S01 Table 19). 다단계 편집에서 7B 의 한계가 드러난다.
2. **128K 는 YaRN 전제**: 카드가 정적 YaRN 이 짧은 텍스트 성능에 영향을 줄 수 있다고 경고한다(S03). [요약] 32k 기본 설정과 128k 확장을 같은 성능으로 취급할 수 없다.
3. **4bit 품질 미확인**: AWQ 4bit 배포본은 있으나 정확도 손실 측정치가 없다(models.md C01).

### C05 Codestral-22B-v0.1 — 반증 2건

1. **비상업 라이선스**: MNPL-0.1 은 연구·테스트용이며 상업 사용은 별도 계약이다(S07). 제품 백엔드로 쓰려면 라이선스가 후보를 탈락시킨다.
2. **저장소 수준 실패**: SWE-bench 2.7% 로, 실제 이슈 해결형 에이전트 작업은 사실상 불가하다(S05 Table 7).
3. **하네스 의존**: Aider 51.1 은 DeepSeek-AI 가 whole 포맷으로 측정한 값이며(S05), Mistral 자체 발표 수치가 아니다.

---

## 게이트 판정 (완화 없음)

| 조건 | 판정 | 근거 |
|---|---|---|
| C2 — 후보당 벤치 3종 이상 | **FAIL** | 14/15 충족. C09 미달 |
| C2 — agentic 1종 이상 | **FAIL** | 6/15 충족. C06·C07·C08·C10·C11·C12·C13·C14·C15 미확인 |
| C13 — 벤치 조건 표기 | **PASS** | 84행 전부 양자화/컨텍스트/도구 열 기재(미확인 포함) |
| C17 — 상위3 반증 2건 | **PASS** | C03 4건, C01 3건, C05 3건 |
| C18 — 벤치 상충 1건+해석 | **PASS** | 상충 2건 + 부수 3건 |
| 양자화 후 점수 | **FAIL** | 0/15. 어느 후보도 4bit 재평가 수치 없음 |

미달은 미달로 남긴다. 위 FAIL 을 PASS 로 바꾸려면 새 1차 출처가 필요하며, 추정으로 채우지 않는다.

## 미확인 목록

| 항목 | 상태 |
|---|---|
| 전 후보의 4bit/AWQ/GGUF 양자화 후 벤치 점수 | 미확인 (재평가 문헌 없음) |
| C02 MultiPL-E (8언어 평균) | 미확인 (v3 Table 17 은 언어별 값만 있어 단일 평균 없음) |
| C09 HumanEval·LiveCodeBench | 미확인 (모델 카드 2026-11-30 재확인, SWE-Bench 외 표 없음) |
| C06 Aider | 미확인 (원문 "-") |
| C07·C08·C10~C15 의 SWE-bench/Aider/tau | 미확인 |
| 각 벤치의 실제 측정일 | 대부분 미확인 (출처 발표일로 대체) |
| C03 SWE-bench 51.6 의 vLLM 버전·max_seq_len·툴파서 | 미확인 (S25 가 질문만 남김) |

## 재개 조건 메모

- 학습(파인튜닝·LoRA)은 **실행하지 않았다**. 재개하려면 상위 3개를 3개 이하로 좁히고, C05 는 라이선스 때문에 제외하는 것이 기본이다.
- 양자화 후 품질을 판정하려면 이 PC 에서 4bit 적재 후 HumanEval·Aider 를 **동일 스크립트**로 재측정해야 한다. 그 전까지 4bit 성능은 미확인이다.
- 이번에 C02(arXiv 2409.12186v3 Table 16)·C15(Phi-4-Mini 보고서 §4.2.2 Table 8) 원문 표를 확보했다. 남은 미달은 C09 하나이며, Devstral 후속 보고서나 제3자 측정을 확보하기 전에는 FAIL 로 둔다.


## 10. wave 7 — 로컬 품질 비교·Q8 확보 벤치·3후보 재판정 (2026-12-01)

> 게이트 임계는 낮추지 않았다. 미확보·미측정은 FAIL/미확인으로 남긴다. 이 절의 숫자는 `.opencode/state/agentic-r4/{quality,q8}` 원자료에서 옮긴 것뿐이다.

### 10-1. 로컬 품질 비교 (task w25, `quality/compare.md`)

하네스: `.opencode/state/agentic-r4/harness/` (reasoning 20 + coding 10), `temperature 0`, `n 1`, `max_tokens 512`, 3회 반복, 회차마다 엔진 재생성. `harness_sha256 = ea7b35e7d791836415bbb2bbbc5050895e7203faf33a7b0121e152690b1bc96a`.

| 후보 | 모델 | reasoning (/20) | coding (/10) | 측정 | 3회 점수 |
|---|---|---|---|---|---|
| **C01** | `Qwen/Qwen2.5-Coder-7B-Instruct-AWQ` | **15** | **9** | 완료 3/3 | r 15/15/15 · c 9/9/9 |
| **C02** | `Qwen/Qwen2.5-Coder-3B-Instruct-AWQ` | **9** | **9** | 완료 3/3 | r 9/9/9 · c 9/9/9 |
| **C04** | `TechxGenus/DeepSeek-Coder-V2-Lite-Instruct-AWQ`(커뮤니티 AWQ 4bit) | **6** | **9** | 완료 3/3 | r 6/6/6 · c 9/9/9 |
| C04(공식 bf16) | `deepseek-ai/DeepSeek-Coder-V2-Lite-Instruct` | — | — | **미측정** | 29.261 GiB > 16 GiB, 적재 3회 stall/OOM → **AWQ 로 적재되면 측정 가능**(아래 실측이 그 결과) |

- C01 이 reasoning 축에서 C02 대비 +6(+30%p) 우위, coding 은 9=9 동률. 두 후보 모두 3회 완전 재현(회차 간 diff 0, 문항 단위 불일치 0).
- **C04 AWQ 4bit 실측(신규)**: reasoning **6/20**, coding **9/10**, 3회 동일(6/6/6 · 9/9/9), 3/3 valid. C01(15)보다 reasoning −9, coding 9=9 동률; C02(9)보다 reasoning −3.
- C04 AWQ 적재 조건: `TechxGenus/DeepSeek-Coder-V2-Lite-Instruct-AWQ`, 이미지 `vllm/vllm-openai:v0.11.0`, `--gpu-memory-utilization 0.72`, `--max-model-len 32768`, 가중치 8.6367 GiB(모델 로드 211.6 s), 적재 완료까지 334.6 s, `GPU KV cache size: 78,384 tokens`, 32k 요청 최대 동시 2.39x(`quality/c04/summary.json`, `attempts.json`, `vllm.log`).
- C04 공식 bf16(29.261 GiB)은 3회 시도 전부 stall/OOM 으로 서버 미기동 → 그 정밀도로는 미측정이다. **AWQ 로 적재되면 측정 가능**하며, 위 실측이 그 결과다. bf16 실패 기록은 `summary.pre_w30_unmeasured.json` 에 보존했다.
- 이 표는 **이 PC·AWQ 4bit 적재·이 하네스 조건의 상대 비교**이며, 원본 정밀도 외부 벤치 점수나 "4bit 후 벤치 점수"로 승격하지 않는다. 같은 하네스의 원본 정밀도 기준선이 없어 손실 폭은 미확인이다.
- 원자료: `quality/c01/summary.json`, `quality/c02/summary.json`, `quality/c04/summary.json`(`measured=true`), `quality/c04/{attempts.json,vllm.log,summary.pre_w30_unmeasured.json}`, `quality/repeat.json`, `quality/compare.md`.

### 10-2. Q8 확보 벤치 반영 (task w07, `q8/sources.md`)

C02·C09·C15 × 3계열(HumanEval·MBPP / BigCodeBench / LiveCodeBench) = 9셀: **확보 6 / 미확보 3(C09 전부) / 빈 셀 0**. 2026-11-30 직접 조회.

| 후보 | 1차 출처 좌표 | HE / HE+ | MBPP / MBPP+ | BigCodeBench | LiveCodeBench |
|---|---|---|---|---|---|
| **C02** Qwen2.5-Coder-3B-Instruct | arXiv 2409.12186v3 §7.1 Table 16 | 84.1 / 80.5 | 73.6 / 62.4 | Full 35.8 / Hard 14.2 (Instruct) | 10.8 |
| **C15** Phi-4-mini-instruct | arXiv 2503.01743v1 §4.2.2 Table 8 | 74.4 / 68.3 | 65.3 / 63.8 | Completion 43.0 / Instruct 33.8 | 19.9 (LiveBench 30.5·Spider 42.2) |
| **C09** Devstral-Small-2507 | 카드(S36)·블로그(S08) | 미확보 | 미확보 | 미확보 | 미확보 |

- C02·C15 의 본문 표(§C02·§C15) 수치와 Q8 재확인이 일치한다. C09 는 개발사가 SWE-Bench 외 코딩 벤치를 공개하지 않아 3계열 전부 **미확보**다.
- C09 SWE-bench 값 귀속 불일치(정정 보류): 본문은 46.8(S08, 2025-05-21)로 적었으나, q8 재확인에서 2507 카드가 `1.1 = 53.6 / 1.0 = 46.8` 로 분리한다. 어느 쪽이 2507 값인지 확정하지 못했으므로 값을 바꾸지 않고 불일치만 남긴다. 9셀 표에는 영향 없음.
- 원자료: `q8/sources.md`, `q8/{qwen_v3,phi4mini_v1,devstral_blog}.{html,txt}`.

### 10-3. 3후보 재판정 (미확보는 FAIL 유지, 완화 없음)

| 후보 | Q1 벤치 3종 | Q2 agentic 1종 | Q3 조건 표기 | 판정 |
|---|---|---|---|---|
| C02 | ✅ 3계열 확보 | ✅ Aider 33.8 | ✅ | **3/3 충족** (기존 유지) |
| C15 | ✅ 3계열 확보 | ❌ agentic 미확인 | ✅ | **Q2 미달 → FAIL 유지** |
| C09 | ❌ 1종(SWE-bench)만 | ✅ SWE-bench(값 귀속 불일치) | ✅ | **Q1 미달 → FAIL 유지** |

- 재판정 결과 §게이트 판정 표의 집계(벤치 3종 14/15, agentic 6/15)는 **바뀌지 않는다**: C09 Q1 미달·C15 Q2 미달 그대로다. 미확보를 추정으로 채우지 않았다.
- 위 FAIL 을 PASS 로 바꾸려면 C09 의 3계열 1차 출처와 C15 의 agentic 출처가 추가로 필요하다.

## 11. 채점 증거의 추적성 한계 (2026-12-01)

> 이 절은 점수 변경이 아니라 **기록 형식의 한계** 기록이다. 측정·재채점은 하지 않았고, 저장 형식만 확인했다(2026-12-01).

- `quality/cNN/raw.jsonl`(예: `quality/c01/raw.jsonl`)은 회차별 **문항 단위 true/false 와 점수**, 그리고 적재 상태·GPU 메모리만 담는다(`reasoning_items`/`coding_items` = 문항별 bool, `reasoning_score`/`coding_score` = 합계). 모형이 실제로 생성한 **응답 원문은 저장하지 않는다**.
- 따라서 사후에 "그 문항의 응답 문장이 적합했는가"를 **원문으로 재검증할 수 없다**. 이 파일이 보증하는 추적성은 **점수 수준**(어느 문항이 true/false 였는지, 몇 점인지)이며 채점 근거 문장 수준이 아니다.
- 원문 보존본은 `quality/raw_text/` 에 **별도**로 둔다(task w43 이 하네스를 재실행해 모형 응답 원문을 이 디렉터리에 보존). `quality/c01·c02·c04/` 의 기존 `raw.jsonl`·`summary.json` 은 덮어쓰지 않는다.
- 귀결: §10-1 의 점수(예: C01 15/20·9/10)는 **재현 가능하지만 원문 대조는 불가**하다. 원문 대조가 필요하면 `quality/raw_text/` 를 봐야 한다. 본 절 추가로 점수·게이트 판정은 변하지 않는다.

## 정정 이력

| 날짜 | 내용 | 근거 |
|---|---|---|
| 2026-12-01 | wave 7 반영 — 로컬 품질 하네스(C01 15/9, C02 9/9, C04 OOM 미측정), Q8 확보 벤치(C02·C15 3계열/ C09 미확보), 3후보 재판정(미확보 FAIL 유지). 게이트 임계 변경 없음 | task w26 (run_inst_af82cb368efc40538611_40), `.opencode/state/agentic-r4/{quality,q8}` |
| 2026-12-01 | C04 AWQ 4bit 실측 추가 — reasoning 6/20, coding 9/10, 3/3 동일, util 0.72, KV 78,384 tokens, 2.39x, 가중치 8.6367 GiB, 로드 334.6 s. 공식 bf16 3회 stall/OOM 기록은 유지. C01·C02 수치·게이트 임계 변경 0건 | task w33 (run_inst_af82cb368efc40538611_43), `.opencode/state/agentic-r4/quality/c04/{summary,attempts}.json`, `vllm.log` |
| 2026-12-01 | 채점 증거 추적성 한계 절(§11) 추가 — `quality/cNN/raw.jsonl` 은 문항별 true/false·점수만 저장하고 응답 원문은 미저장, 원문 보존본은 `quality/raw_text/`(w43). 점수(C01 15/20·9/10, C02 9/20·9/10, C04 6/20·9/10)·게이트 판정 변경 0건 | task w44 (run_inst_af82cb368efc40538611_48), `quality/raw_text/`, `quality/c01·c02·c04/raw.jsonl` |

## 12. wave 8 — fp8 KV 품질 붕괴·C02 4bit 무손실·M6 불가 (2026-12-01)

게이트 임계는 바꾸지 않았다. 원자료는 `.opencode/state/agentic-r5/`.

### 12-1. H2 — 16bit KV vs fp8 KV (같은 모델·같은 하네스)

모델은 `Qwen/Qwen2.5-7B-Instruct-AWQ`(Coder 아님), 이미지 `vllm/vllm-openai:v0.11.0`, util 0.55, max-model-len 32768, max-num-seqs 5, batch 2048. 조건 차이는 `--kv-cache-dtype` 하나다.

| 조건 | reasoning 중앙 | coding 중앙 | 30점 | 원자료 |
|---|---|---|---|---|
| 16bit KV | **15/20** | **9/10** | 24/30 | `h2/16bit/summary.json` |
| fp8 KV | **8/20**(8,8,9) | **0/10** | 8/30 | `h2/fp8/summary.json` |

- **Δ = reasoning −7, coding −9.** coding 10과제 전부 구문 붕괴(SyntaxError/깨진 코드). 3회 반복 재현.
- **fp8 KV 기각.** KV 용량 2.00x 는 얻지만 품질 손실이 하네스 그레인을 넘는다.
- **교란 변수**: fp8 KV 에서 attention backend 가 FlashAttention → Triton 으로 바뀌었다(로그). "fp8 단독 효과"와 "백엔드 변경"을 분리하지 못했다.

### 12-2. H4 — C02 bf16 vs 4bit AWQ (Q1)

| 조건 | reasoning | coding | 30점 | 원자료 |
|---|---|---|---|---|
| bf16 | 9/20 | 8/10 | **17/30** | `h4/coder3b_bf16/summary.json` |
| 4bit AWQ | 9/20 | 9/10 | **18/30** | `agentic-r4/quality/c02/summary.json` |

- **Δ(AWQ−bf16) = +1**(B03 1건), reasoning Δ **0**. 하네스 그레인(±1과제)에서 **4bit 손실 0(측정상 무손실)**.
- C01 7B bf16: 가중치 **14.2488 GiB** 로드 후 KV 가용 **−0.40 GiB** → 기동 실패. C01 의 Δ는 **계산 불가**(bf16 기준선 없음).
- 4bit AWQ C01 24/30 은 유지되나 원본 정밀도 기준선이 아니다.

### 12-3. M6 — 재양자화·명확도

- **불가(환경).** host `torch 2.12.1+cpu`(cuda False), 컨테이너 `local-llm-vllm` 에 llmcompressor/autoawq/auto_round 부재, 7B bf16 KV −0.40, host RAM 9.8 GiB free, GPU free 883 MiB, 다운로드 24.86 MB/s. 산출 0. 방법은 A1(호스트 cu128 venv + llm-compressor oneshot)로 이관.

### 12-4. 하네스 확장 (w03)

- 43문항(기존 30 + 신규 13: toolcall 6, multiturn 4, needle32k 3).
- selfcheck: toolcall 6/6, multiturn 4/4, needle32k 3/3. 오답: 0/6, 0/4, 0/3. sha before=after.
- 모델 채점은 별도 실행이며, 이 하네스는 채점기·변별력 증명이다.

### 가치 5필드 (quality §12)
- **V1**: `--kv-cache-dtype fp8` 을 기각하고 16bit KV 를 유지한다. C02 는 4bit AWQ 로 확정한다.
- **V2**: coding **9/10→0/10**, reasoning **15→8** (fp8 악화). C02 4bit **18/30 vs 17/30**(Δ+1).
- **V3**: fp8 을 재시도하려면 calibrated scales 또는 TRITON_MLA fp8 패치(미병합)를 먼저 검증한다.
- **V4**: H2 약 6시간(3+3회+복구), H4 약 70~90분. 얻은 것 — fp8 품질 붕괴 수치, C02 4bit 무손실, C01 bf16 불가.
- **V5**: `h2/{16bit,fp8}/{reasoning,coding}_r{1,2,3}.json` 의 `.score`, `h4/verdict.md:59`, `harness/selfcheck_new.json`.

### 정정 이력 (wave 8, 계속)

| 날짜 | 내용 | 근거 |
|---|---|---|
| 2026-12-01 | wave 8 반영 — fp8 KV 품질 붕괴(15/9→8/0), C02 4bit 무손실(17→18), C01 bf16 KV −0.40 불가, M6 불가, 하네스 43문항. 게이트 임계 변경 0건 | task w09 (run_inst_af82cb368efc40538611_49), `.opencode/state/agentic-r5/{h2,h4,m6,harness}` |
