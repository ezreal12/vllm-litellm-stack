# 7B~20B 코딩/에이전트 오픈웨이트 LLM 후보 조사 (2026-12)

- 작성일: 2026-12-04
- 상태: **리서치 스냅샷**. 이 문서의 모델은 아직 이 서버에서 실측하지 않았다.
- 목적: 기본 모델 교체 후보를 고르기 전에, 2026년에 공개된 7B~20B 오픈웨이트 모델의 코딩/에이전트 근거를 한곳에 모은다.
- 전제: 현재 서버는 16GB 단일 GPU, vLLM `v0.11.0`, `Qwen2.5-Coder-7B-Instruct-AWQ`, 5동시, 32,768 컨텍스트, 5×15K worst-case를 기준으로 한다.

> **주의**: 아래 벤치마크는 모델 제작사가 공개한 값이거나 서로 다른 harness에서 측정된 값이다. 같은 이름의 벤치마크도 scaffold·context·sampling·도구 구성이 다르면 비교가 깨진다. 이 문서는 **shortlist** 용도이며, 최종 채택은 같은 조건에서 다시 측정해야 한다.

---

## 0. 세 줄 요약

1. **에이전트 코딩 성능만 보면** `Ornith-1.0-9B`(MIT), `IQuest-Coder-V1-14B`(Modified MIT), `gpt-oss-20b`(Apache, 20.9B 경계)가 가장 앞선다.
2. **라이선스 안정성과 범용성을 함께 보면** `Qwen3.5-9B`, `Gemma 4 12B`, `Granite 4.2 8B`, `Ministral 3 14B`, `SERA-14B`가 Apache-2.0으로 무난하다.
3. **현재 16GB/5×15K 서버 적재성까지 보면** `IQuest-Coder-V1-7B`가 가장 먼저 계산해볼 후보다. 단 vLLM 지원과 라이선스 조건을 먼저 확인해야 한다.

---

## 1. 조사 범위와 방법

- 기준일: 2026-12-04.
- 범위: 공개된 오픈웨이트 모델 중 총 파라미터 **7B 이상 20B 이하**. MoE는 총 파라미터 기준.
- 우선 확인한 것:
  - 공식 Hugging Face 모델카드의 파라미터 수·컨텍스트·라이선스·벤치마크.
  - 기술 보고서/모델카드의 SWE-bench, Terminal-Bench, LiveCodeBench, BFCL, Tau2, Aider 결과.
  - vLLM/SGLang에서 요구하는 버전과 tool-call parser.
- 제외한 것:
  - 폐쇄 API 모델.
  - 총 파라미터가 20B를 크게 넘는 모델.
  - 공식 카드가 확인되지 않은 3자 목록만의 모델.
- 표기:
  - `공식`: 모델 제작사 카드/기술 보고서.
  - `3자`: 다른 모델 카드나 외부 비교표.
  - `계산`: 이 문서에서 구조 값으로 계산한 추정.

---

## 2. Shortlist

| 모델 | 크기 | 라이선스 | 핵심 코딩/에이전트 벤치 | 한 줄 평가 |
|---|---:|---|---|---|
| **Ornith-1.0-9B** | 9B dense | **MIT** | SWE-bench Verified **69.4**, Terminal-Bench 2.1 **43.1**, SWE-bench Pro 42.9 | 9B급 에이전트 코딩 최상위. 단 bf16 약 19GB |
| **IQuest-Coder-V1-14B-Instruct** | 14B | **Modified MIT** | SWE-bench Verified **66.2**, Terminal-Bench **36.3**, BFCL V3 55.1 | 14B 코딩 에이전트 최상위권. 상업 UI에 "IQuest Coder" 표시 조건 |
| **gpt-oss-20b** | 20.9B total / 3.6B active | **Apache-2.0** | SWE-bench Verified **60.7**, Tau-Bench Retail 54.8, Aider 34.2 | 20B 경계. 에이전트 도구 사용 강함 |
| **Qwen3.5-9B** | 9B | **Apache-2.0** | LiveCodeBench v6 **65.6**, BFCL-V4 **66.1**, Tau2-Bench **79.1** | Apache 9B 중 균형 최고. tool parser `qwen3_coder` |
| **Gemma 4 12B** | 11.95B | **Apache-2.0** | LiveCodeBench v6 **72.0**, Tau2 **69.0** | native function calling, 256K. 코딩+에이전트 균형형 |
| **IQuest-Coder-V1-7B-Instruct** | 7B | **Modified MIT** | SWE-bench Verified **45.0**, Terminal-Bench **22.5** | 7B 중 SWE 성능 최상위권. 16GB에 가장 가까운 후보 |
| **Granite-4.2-8B** | 8B | **Apache-2.0** | SWE-bench Verified **47.67**, Terminal-Bench 2.1 **20.56**, BFCL 52.39 | IBM의 8B reasoning/agent 모델 |
| **Ministral 3 14B Instruct** | 13.5B LM + 0.4B vision | **Apache-2.0** | LiveCodeBench **64.6** | native function calling, 256K, vision |
| **SERA-14B** | 14B | **Apache-2.0** | SWE-bench Verified **41.7** (32K) | Ai2의 SWE 특화 코딩 에이전트 |

### 크기 경계

- `gpt-oss-20b`는 이름과 달리 **20.9B total**이다. "20B 이하"를 엄격 적용하면 제외 대상이다.
- `Qwen3.5-9B`는 공식 카드상 9B다. HF 컬렉션 메타데이터에 10B로 표시될 수 있으나, 모델카드 본문은 9B다.
- `Ministral 3 14B`는 13.5B 언어 모델 + 0.4B 비전 인코더다.

---

## 3. 모델별 상세

### 3.1 Ornith-1.0-9B

- 개발: Ornith AI / DeepReinforce.
- 공개: 2026-06 (HF 커밋 기준).
- 구조: 9B dense, reasoning model, 128K/256K 계열.
- 라이선스: **MIT**.
- 핵심 수치:
  - Terminal-Bench 2.1 (Terminus-2): **43.1**
  - Terminal-Bench 2.1 (Claude Code): 40.6
  - SWE-bench Verified: **69.4**
  - SWE-bench Pro: 42.9
  - SWE-bench Multilingual: 52.0
  - NL2Repo: 27.2
- 장점:
  - 9B급에서 SWE-bench/Terminal-Bench가 매우 높다.
  - MIT라 상업 사용과 수정이 자유롭다.
  - tool calling과 reasoning trace를 분리하는 serving recipe를 제공한다.
- 주의:
  - 모델카드는 bf16 약 **19GB**라고 적는다. 16GB에서는 4-bit 양자화가 필요하다.
  - serving에 **vLLM >= 0.19.1** 또는 SGLang >= 0.5.9가 필요하다. 현재 서버의 vLLM 0.11.0으로는 바로 못 올린다.
  - 5×15K KV 적재성은 별도 계산·실측이 필요하다.
- 공식 출처: https://huggingface.co/ornith-ai/Ornith-1.0-9B

### 3.2 IQuest-Coder-V1-14B-Instruct

- 개발: IQuest Lab.
- 공개: 2026-01 ~ 2026-03 (모델군 업데이트 기준).
- 구조: 14B, 28층, hidden 5120, 40 Q / 8 KV heads, 128K context.
- 라이선스: **Modified MIT**. 상업 제품/서비스에 쓰면 UI에 "IQuest Coder"를 눈에 띄게 표시해야 한다.
- 핵심 수치:
  - SWE-bench Verified: **66.2**
  - Terminal-Bench: **36.3**
  - Terminal-Bench 2.0: 16.9
  - BFCL V3: 55.1
  - Mind2Web: 47.1
- 장점:
  - 14B 중 SWE/Terminal 조합이 매우 강하다.
  - 128K context, CLI agent(Claude Code/OpenCode) 사용을 전제로 한 tool parser를 제공한다.
- 주의:
  - vLLM 카드가 "vLLM PR 참고"라고 적는다. 현재 vLLM 0.11.0에 바로 포함됐는지 확인이 필요하다.
  - 5×15K KV는 구조상 약 **8.2GiB**(계산)이고, 4-bit weights까지 더하면 16GB 경계다.
  - 라이선스 UI 표시 조건이 있다.
- 공식 출처:
  - https://huggingface.co/IQuestLab/IQuest-Coder-V1-14B-Instruct
  - https://arxiv.org/html/2603.16733

### 3.3 IQuest-Coder-V1-7B-Instruct

- 구조: 7B, 14층, hidden 5120, 40 Q / 8 KV heads, 128K context.
- 라이선스: **Modified MIT** (UI에 "IQuest Coder" 표시 조건).
- 핵심 수치:
  - SWE-bench Verified: **45.0**
  - Terminal-Bench: **22.5**
  - Terminal-Bench 2.0: 11.2
  - BFCL V3: 34.0
  - Mind2Web: 40.5
- 장점:
  - 7B 중 SWE-bench 45.0은 매우 높은 편이다.
  - 14층·8 KV head라 KV/token이 **56KiB**로 현재 Qwen2.5-7B와 같은 수준이다(계산: 2 × 14 × 8 × 128 × 2 = 57,344 B).
  - 5×15,360 KV는 약 **4.10GiB**(계산)라 16GB에서 가장 현실적이다.
- 주의:
  - vLLM custom modeling code/PR 확인이 필요하다.
  - 라이선스 UI 표시 조건.
  - tool-call 품질은 공식 수치가 34.0(BFCL)으로 14B보다 낮다.
- 공식 출처:
  - https://huggingface.co/IQuestLab/IQuest-Coder-V1-7B-Instruct
  - https://arxiv.org/html/2603.16733

### 3.4 gpt-oss-20b

- 개발: OpenAI.
- 공개: 2025-08.
- 구조: 20.9B total, 3.6B active MoE, 24층.
- 라이선스: **Apache-2.0**.
- 핵심 수치 (high reasoning):
  - SWE-bench Verified: **60.7**
  - Tau-Bench Retail: 54.8
  - Tau-Bench Airline: 38.0
  - Aider Polyglot: 34.2
  - Codeforces: 2160 (no tools) / 2516 (with tools)
- 장점:
  - 20B급에서 SWE/Tau/Aider 균형이 좋다.
  - Apache-2.0, native function calling, structured outputs.
  - MXFP4 기준 약 12GB로 알려져 있다.
- 주의:
  - **20.9B total**이라 엄격한 20B 이하 기준을 넘는다.
  - 5×15K KV까지 포함한 16GB 적재성은 미확인이며, 가능성이 낮다.
  - reasoning high는 출력이 길어 TTFT/ITL에 불리할 수 있다.
- 공식 출처:
  - https://huggingface.co/openai/gpt-oss-20b
  - https://arxiv.org/html/2508.10925

### 3.5 Qwen3.5-9B

- 개발: Alibaba Qwen.
- 공개: 2026-02 ~ 2026-03.
- 구조: 9B, 32층, hybrid Gated DeltaNet + Gated Attention, 4 KV heads, 262K context.
- 라이선스: **Apache-2.0**.
- 핵심 수치:
  - LiveCodeBench v6: **65.6**
  - BFCL-V4: **66.1**
  - Tau2-Bench: **79.1**
  - SWE-bench Verified: 53.2 (3자 비교, Ornith 카드)
  - MMLU-Pro: 82.5
- 장점:
  - Apache-2.0 9B 중 코딩·툴콜·장문맥 균형이 좋다.
  - 공식 tool-call parser `qwen3_coder`를 제공한다.
  - hybrid attention이라 KV가 순수 GQA보다 유리할 수 있다.
- 주의:
  - 공식 카드가 **vLLM main branch/nightly**를 요구한다. 현재 vLLM 0.11.0에서는 바로 못 올릴 수 있다.
  - 5×15K KV는 hybrid 구조라 단순 계산이 어렵다. 실측 필요.
- 공식 출처:
  - https://huggingface.co/Qwen/Qwen3.5-9B
  - https://huggingface.co/collections/Qwen/qwen35

### 3.6 Gemma 4 12B

- 개발: Google DeepMind.
- 공개: 2026-04.
- 구조: 11.95B dense, 48층, sliding window 1024, 256K context, multimodal.
- 라이선스: **Apache-2.0**.
- 핵심 수치:
  - LiveCodeBench v6: **72.0**
  - Tau2 (average over 3): **69.0**
  - MMLU Pro: 77.2
  - GPQA Diamond: 78.8
- 장점:
  - 12B에서 LiveCodeBench 72.0은 매우 강하다.
  - native function calling, 256K, system prompt 지원.
  - Apache-2.0.
- 주의:
  - 공식 카드에 SWE-bench/Aider 수치가 없다.
  - 12B bf16은 약 24GB라 16GB에서는 4-bit 양자화가 필요하다.
  - hybrid attention의 실제 KV와 5×15K 적재성은 미확인.
  - 새 아키텍처라 현재 vLLM 0.11.0 지원 여부를 확인해야 한다.
- 공식 출처: https://huggingface.co/google/gemma-4-12B-it

### 3.7 Granite-4.2-8B

- 개발: IBM.
- 공개: 2026-08-25.
- 구조: 8B dense, 40층, 8 KV heads, head_dim 128, 128K native (512K extension).
- 라이선스: **Apache-2.0**.
- 핵심 수치:
  - SWE-bench Verified: **47.67**
  - SWE-bench Multilingual: 30.78
  - SWE-bench Pro: 19.11
  - Terminal-Bench 2.1: **20.56**
  - BFCL v4: 52.39
  - Tau3 average: 58.06
  - LiveCodeBench v6: 73.24
- 장점:
  - 8B Apache-2.0 모델 중 SWE/툴콜 근거가 좋다.
  - reasoning mode와 tool calling을 모두 지원한다.
- 주의:
  - KV/token은 구조상 **160KiB**(계산: 2 × 40 × 8 × 128 × 2 = 163,840 B)다. 5×15K KV만 약 **11.7GiB**라 16GB 5동시는 어렵다.
  - reasoning parser는 별도 custom parser가 필요하고 vLLM 0.20+를 요구한다.
- 공식 출처: https://huggingface.co/ibm-granite/granite-4.2-8b

### 3.8 Ministral 3 14B Instruct

- 개발: Mistral AI.
- 공개: 2025-12 (2512).
- 구조: 13.5B 언어 모델 + 0.4B 비전 인코더, 256K context.
- 라이선스: **Apache-2.0**.
- 핵심 수치:
  - LiveCodeBench: **64.6**
  - AIME25: 85.0
  - GPQA Diamond: 71.2
- 장점:
  - native function calling과 JSON output을 지원한다.
  - 14B급 edge agent 후보.
  - Apache-2.0.
- 주의:
  - 공식 카드에 SWE-bench/Aider 수치가 없다.
  - 14B FP8이 24GB VRAM을 전제로 한다. 16GB에서는 더 낮은 양자화가 필요하다.
  - 5×15K KV 적재성 미확인.
- 공식 출처: https://huggingface.co/mistralai/Ministral-3-14B-Instruct-2512

### 3.9 SERA-14B

- 개발: Allen Institute for AI (Ai2).
- 공개: 2026-02-03.
- 구조: Qwen3-14B 기반, 14B, 32K context.
- 라이선스: **Apache-2.0**.
- 핵심 수치:
  - SWE-bench Verified: **41.7% ± 0.5%** (32K, 3 seeds)
  - 비교: SERA-8B 31.7%, DeepSWE 42.2%, SERA-32B 49.5%
- 장점:
  - 저장소 이슈 해결형 코딩 에이전트에 특화되어 있다.
  - 학습 데이터/코드/가중치가 공개된 open-source 계열.
  - Apache-2.0.
- 주의:
  - Python SWE-bench 중심이라 다른 언어·일반 코딩 성능은 미확인.
  - 32K context로 5×15K는 가능하지만, Qwen3-14B KV 구조상 5동시는 16GB에서 어렵다.
  - `submit` 도구를 호출하는 training artifact가 있어 CLI proxy가 필요할 수 있다.
- 공식 출처: https://huggingface.co/allenai/SERA-14B

---

## 4. 축별 비교

### 4.1 에이전트 코딩(SWE/Terminal) 중심

1. **Ornith-1.0-9B** — SWE 69.4, Terminal 43.1. 9B 최상위.
2. **IQuest-Coder-V1-14B** — SWE 66.2, Terminal 36.3. 14B 최상위.
3. **gpt-oss-20b** — SWE 60.7, Tau 54.8. 20.9B 경계.
4. **IQuest-Coder-V1-7B** — SWE 45.0, Terminal 22.5. 7B 최상위.
5. **SERA-14B** — SWE 41.7. SWE 특화.
6. **Granite-4.2-8B** — SWE 47.67, Terminal 20.56. 8B 균형.

### 4.2 일반 코딩/툴콜 균형

1. **Gemma 4 12B** — LiveCodeBench 72.0, Tau2 69.0.
2. **Qwen3.5-9B** — LiveCodeBench 65.6, BFCL 66.1, Tau2 79.1.
3. **Ministral 3 14B** — LiveCodeBench 64.6, native function calling.
4. **Granite-4.2-8B** — LiveCodeBench 73.24, BFCL 52.39.
5. **gpt-oss-20b** — Aider 34.2, Tau 54.8.

### 4.3 라이선스 안정성

- **MIT**: Ornith-1.0-9B.
- **Apache-2.0**: Qwen3.5-9B, Gemma 4 12B, Granite 4.2 8B, Ministral 3 14B, SERA-14B, gpt-oss-20b.
- **Modified MIT**: IQuest-Coder-V1 7B/14B. 상업 UI에 "IQuest Coder" 표시 조건.

### 4.4 현재 vLLM 0.11.0과의 궁합

| 모델 | 현재 vLLM 0.11.0 | 필요한 조치 |
|---|---|---|
| Ornith-1.0-9B | 어려움 | vLLM >= 0.19.1 필요 |
| IQuest-Coder-V1 7B/14B | 미확인 | vLLM PR/custom modeling code 확인 |
| gpt-oss-20b | 가능성 있음 | gpt-oss 지원 버전 확인 |
| Qwen3.5-9B | 어려움 | vLLM main/nightly 필요 |
| Gemma 4 12B | 미확인 | 새 아키텍처 지원 버전 확인 |
| Granite-4.2-8B | 어려움 | reasoning parser에 vLLM 0.20+ 필요 |
| Ministral 3 14B | 미확인 | 새 비전/툴 템플릿 지원 확인 |
| SERA-14B | 가능성 높음 | Qwen3-14B 기반, `hermes` parser |

> 이 표는 "지금 compose의 vLLM 0.11.0으로 바로 뜨는가"를 뜻한다. 모델 성능과는 별개다. 2026년 모델 다수는 엔진 업그레이드가 선행되어야 한다.

---

## 5. 16GB / 5×15K 적재성 (산술 추정)

`5×15,360 = 76,800 tokens` 기준. 실제 vLLM은 CUDA context/graph로 0.5~1.5GiB를 더 쓴다.

| 모델 | KV/token | 5×15K KV | 4-bit weights 대략 | 판정 |
|---|---:|---:|---:|---|
| IQuest-Coder-V1-7B | 56KiB | 4.10GiB | ~4GB | **가능성 높음** |
| Qwen3.5-9B | hybrid, 미확인 | 미확인 | ~5GB | **조건부** (hybrid KV 실측 필요) |
| Ornith-1.0-9B | 미확인 | 미확인 | ~5GB | **조건부** (bf16 19GB, 4-bit 필수) |
| Gemma 4 12B | hybrid, 미확인 | 미확인 | ~7GB | **조건부/미확인** |
| Granite-4.2-8B | 160KiB | 11.72GiB | ~5GB | **어려움** |
| IQuest-Coder-V1-14B | 112KiB | 8.20GiB | ~8GB | **경계/어려움** |
| SERA-14B | Qwen3-14B 기준 160KiB | 11.72GiB | ~8GB | **어려움** |
| Ministral 3 14B | 미확인 | 미확인 | ~8GB | **미확인/어려움** |
| gpt-oss-20b | 미확인 | 미확인 | ~12GB (MXFP4) | **어려움** |

- 계산식: `KV bytes/token = 2 × layers × KV heads × head_dim × 2 bytes`.
- `IQuest 7B`: 2 × 14 × 8 × 128 × 2 = 57,344 B = 56KiB.
- `IQuest 14B`: 2 × 28 × 8 × 128 × 2 = 114,688 B = 112KiB.
- `Granite 8B`: 2 × 40 × 8 × 128 × 2 = 163,840 B = 160KiB.
- `SERA 14B`: Qwen3-14B 구조(40층·8 KV·128) 기준 160KiB.
- `Ornith`, `Qwen3.5`, `Gemma 4`는 hybrid attention/linear attention이라 단순 KV/token 계산이 성립하지 않는다. 반드시 실제 기동 로그의 `GPU KV cache size`로 확인해야 한다.

---

## 6. 제외한 모델과 이유

### 크기 초과

- `Qwen3-Coder-Next` — 80B.
- `Qwen3-Coder-30B-A3B-Instruct` — 30.5B.
- `Qwen3.5-27B` — 27B.
- `Qwen3.6-27B` — 27B.
- `Qwen3.8-27B` — 27B.
- `Gemma 4 26B-A4B` — 26B total.
- `Devstral Small 2` — 24B.
- `GLM-4.7-Flash` — 30B.
- `IQuest-Coder-V1-40B` — 40B.
- `Ornith-1.0-31B/35B/397B` — 31B 이상.

### 공식 확인 부족

- `Qwen3.5-Coder-7B` — 일부 3자 목록에 보이지만, 공식 Qwen3.5 컬렉션/모델카드에서 확인되지 않았다. **공식 카드 확인 전까지 제외**.
- `Llama`/`Gemma`의 일부 게이트 모델 — config 401 등으로 구조·KV 확인 불가.

### 참고: 2024~2025 기준선

- `Qwen2.5-Coder-7B/14B`, `DeepSeek-Coder-V2-Lite`는 여전히 비교 기준으로 유효하지만, 이 문서의 "최신" 목록에서는 제외했다.
- 현재 서버의 `Qwen2.5-Coder-7B-Instruct-AWQ`는 5×15K에서 KV 4.1GiB로 안전한 기준선이다.

---

## 7. 추천 실험 순서

### 7.1 16GB/5×15K 적재성 우선

1. **IQuest-Coder-V1-7B-Instruct** — KV 56KiB/token, 5×15K 약 4.1GiB. 가장 먼저 vLLM 지원·라이선스·tool_calls를 확인한다.
2. **Qwen3.5-9B** — Apache-2.0, hybrid KV. vLLM nightly에서 기동 로그의 KV 크기를 확인한다.
3. **Ornith-1.0-9B (4-bit)** — 성능 최상위. 4-bit weights + hybrid KV가 5×15K에 들어가는지 확인한다.
4. **Granite-4.2-8B** — KV 160KiB/token이라 5동시는 어렵다. 3동시 이하 품질 모드 후보로 본다.
5. **IQuest-Coder-V1-14B** — 5×15K는 경계. 2~3동시 품질 모드 후보.

### 7.2 성능 우선(동시성 완화 허용)

1. **Ornith-1.0-9B**
2. **IQuest-Coder-V1-14B**
3. **gpt-oss-20b** (20.9B 허용 시)
4. **SERA-14B** (SWE 특화)
5. **Gemma 4 12B**

### 7.3 Apache-2.0만 허용

1. **Qwen3.5-9B**
2. **Gemma 4 12B**
3. **Granite-4.2-8B**
4. **Ministral 3 14B**
5. **SERA-14B**
6. **gpt-oss-20b** (20.9B 경계)

---

## 8. 채택 전 게이트

1. **라이선스 게이트**: Apache/MIT인지, 상업 UI 표시 의무가 있는지.
2. **엔진 게이트**: 현재 vLLM 0.11.0으로 기동되는지. 안 되면 업그레이드 비용을 먼저 계산한다.
3. **tool_calls 게이트**: `tool_choice:auto`에서 `message.tool_calls`가 나오고, `finish_reason:"tool_calls"`가 오는지. parser 이름은 모델별로 다르다(`qwen3_coder`, `qwen3_xml`, `gemma4`, `mistral`, `openai`, `hermes`).
4. **KV 게이트**: 5×15K 동시 적재 후 free ≥ 1GiB, preempt 0에 가까운지.
5. **속도 게이트**: TTFT p95 ≤ 25s, ITL p95, 스트림당 tok/s.
6. **품질 게이트**: 같은 harness에서 SWE-bench/LiveCodeBench/Aider 중 최소 1개 이상. 서로 다른 벤치 점수만으로 채택하지 않는다.
7. **롤백 게이트**: 실패 시 `Qwen2.5-Coder-7B-Instruct-AWQ`로 되돌릴 수 있는지.

---

## 9. 출처

이번 조사에서 직접 확인한 1차 출처:

- Ornith-1.0-9B: https://huggingface.co/ornith-ai/Ornith-1.0-9B
- IQuest-Coder-V1-7B-Instruct: https://huggingface.co/IQuestLab/IQuest-Coder-V1-7B-Instruct
- IQuest-Coder-V1-14B-Instruct: https://huggingface.co/IQuestLab/IQuest-Coder-V1-14B-Instruct
- IQuest-Coder-V1 Technical Report: https://arxiv.org/html/2603.16733
- IQuest-Coder-V1 LICENSE: https://github.com/IQuestLab/IQuest-Coder-V1/blob/main/LICENSE
- gpt-oss-20b: https://huggingface.co/openai/gpt-oss-20b
- gpt-oss model card: https://arxiv.org/html/2508.10925
- Qwen3.5-9B: https://huggingface.co/Qwen/Qwen3.5-9B
- Qwen3.5 collection: https://huggingface.co/collections/Qwen/qwen35
- Gemma 4 12B: https://huggingface.co/google/gemma-4-12B-it
- Granite-4.2-8B: https://huggingface.co/ibm-granite/granite-4.2-8b
- Ministral 3 14B: https://huggingface.co/mistralai/Ministral-3-14B-Instruct-2512
- SERA-14B: https://huggingface.co/allenai/SERA-14B

보조 출처(3자 비교/리더보드):

- Ornith card comparison table (Qwen3.5-9B/Gemma4-12B 비교): https://huggingface.co/ornith-ai/Ornith-1.0-9B
- Local Agent Bench (2026-10/11): https://localagentbench.com/results/
- Terminal-Bench/Artificial Analysis 비교: https://quantacloud.net/guides/best-open-source-llm-for-coding
- IQuest-Coder-V1 paper page: https://huggingface.co/papers/2603.16733

---

## 10. 변경 이력

| 날짜 | 변경 | 근거 |
|---|---|---|
| 2026-12-04 | 최초 작성. 2026년 공개 7B~20B 오픈웨이트 코딩/에이전트 후보 9개와 제외 목록 정리 | 이번 턴에 확인한 공식 HF 카드/기술 보고서 |
