# B09. 에이전트 측 최적화 — 16GB VRAM 환경에서의 컨텍스트·토큰 절감 레버

작성일: 2026-11-27. 대상: 16GB VRAM 단일 GPU 로컬 LLM 에이전트 스택.
이 문서는 "모델 가중치를 줄이는" 축이 아니라 **"에이전트가 모델에 보내는 토큰을 줄이는"** 축만 다룬다.

## 결정

에이전트 측 최적화는 VRAM 절감 레버 1순위가 맞다. 근거는 4개 축으로 정리된다.

- **D1. 컨텍스트 상한을 설정값으로 고정한다.** 압축 시점은 "모델 창의 잔여 비율" 로 계산하고, 고정 토큰 수로 두지 않는다. OpenCode 기본값은 `keep.tokens=15000`, `buffer="15%"`(최소 16k) 이며, 128k 창이면 약 102k(=80%) 도달 시 압축이 시작된다.[S1]
- **D2. 정적 prefix(시스템 프롬프트 + 툴 스키마)를 앞에 고정하고 절대 중간에 바꾸지 않는다.** Anthropic 캐시는 `tools → system → messages` 순서의 prefix 계층이며, 툴 정의를 고치면 캐시 전체가 무효화된다.[S2] Claude Code 는 이 순서를 지켜 91.9% 의 실측 캐시 적중률을 기록했다.[S3]
- **D3. 대량 출력 작업은 서브에이전트로 격리한다.** Claude Code 서브에이전트는 부모 컨텍스트를 상속하지 않고 자기 창에서 작업한 뒤 요약만 반환한다.[S4] 공식 타임라인 예시에서 서브에이전트가 흡수한 토큰은 9,890 이고, 부모로 돌아온 요약은 420 토큰이었다.[S5]
- **D4. 계획/실행을 분리해 소형 모델로 내린다.** FrugalGPT 는 cascade 로 GPT-4 대비 비용 98.3%(HEADLINES), 73.3%(OVERRULING), 59.2%(COQA) 절감을 보고했다.[S6] RouteLLM 은 품질 유지 조건에서 비용 2배 이상 절감을 보고했다.[S7]
- **D5. 툴 출력은 프레임워크 수준에서 잘라낸다.** OpenAI Agents SDK 는 `ToolOutputTrimmer(recent_turns=2, max_output_chars=500, preview_chars=200)` 로 오래된 툴 출력을 500자 기준으로 절단한다.[S8]
- **D6. 스키마 강제로 재시도를 구조적으로 제거한다.** OpenAI Structured Outputs 는 복잡 스키마 준수 평가에서 100%, 비교 모델 `gpt-4-0613` 은 40% 미만이었다.[S9]

## 근거

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| OpenCode 자동 압축은 모델 창의 잔여 버퍼 비율로 발동한다 | `buffer="15%"`, 최소 16k, `keep.tokens=15000` | S1 | "`buffer` \| `\"15%\"`, at least 16k \| Share of the model's context window kept free." | 2026-11-27 |
| 128k 창에서 20% 버퍼 설정 시 압축 시작점 | 128k → 약 102k (80% 도달) | S1 | "\| 128k \| ~102k \|" | 2026-11-27 |
| 1M 창에서 20% 버퍼 설정 시 압축 시작점 | 1M → 800k | S1 | "\| 1M \| 800k \|" | 2026-11-27 |
| 압축이 도움되지 않는 조건이 존재한다 | 128k = 고정 지시·툴 120k + 대화 8k | S1 | "compaction cannot help here: 128k context = 120k fixed instructions and tools + 8k conversation" | 2026-11-27 |
| OpenCode 압축은 최근 대화를 요약 옆에 유지한다 | 기본 15,000 토큰 | S1 | "keeps the most recent conversation, about 15,000 tokens by default" | 2026-11-27 |
| Anthropic 캐시 prefix 순서는 tools → system → messages | 3계층 | S2 | "Prompt caching covers the full prefix: `tools`, `system`, and `messages` (in that order)" | 2026-11-27 |
| 툴 정의 변경은 캐시 전체를 무효화한다 | 캐시 3계층 전부 | S2 | "Modifying tool definitions \| Entire cache (tools, system, messages)" | 2026-11-27 |
| 캐시 읽기 단가는 기본 입력의 10% | 0.1배 | S2 | "Cache read tokens are 0.1 times the base input tokens price" | 2026-11-27 |
| 캐시 쓰기(5분 TTL)는 기본 입력의 1.25배 | 1.25배 | S2 | "Cache write tokens with a 5-minute TTL are 1.25 times the base input tokens price." | 2026-11-27 |
| 캐시 쓰기(1시간 TTL)는 기본 입력의 2배 | 2배 | S2 | "Cache write tokens with a 1-hour TTL are 2 times the base input tokens price." | 2026-11-27 |
| Claude Code 실측 캐시 적중률은 코딩 에이전트 중 최고 | 91.9% (2026-04 Requesty 데이터) | S3 | "Claude Code had the highest measured hit rate: 91.9%." | 2026-11-27 |
| OpenCode 실측 캐시 적중률 | 89.0% | S3 | "\| OpenCode \| 89.0% \|" | 2026-11-27 |
| Cline 실측 캐시 적중률(최하위권) | 61.4% | S3 | "\| Cline \| 61.4% \|" | 2026-11-27 |
| Claude Code 요청 계층은 변경 빈도 오름차순으로 정렬된다 | 시스템 프롬프트 → 프로젝트 컨텍스트 → 대화 | S10 | "content that rarely changes between turns comes first" | 2026-11-27 |
| 서브에이전트는 부모 대화 이력을 상속하지 않는다 | 비-fork 기본 | S4 | "Each subagent starts with a fresh, isolated context window." | 2026-11-27 |
| 서브에이전트 설명문 합계가 15k 토큰을 넘으면 경고한다 | 15,000 토큰 | S4 | "exceed 15,000 tokens, Claude Code shows a warning at startup" | 2026-11-27 |
| 서브에이전트 격리로 부모에서 제거된 토큰량(공식 예시) | 9,890 토큰이 서브 창에 격리 | S5 | "The subagent uses another 9,890 tokens in its own context window." | 2026-11-27 |
| 서브에이전트가 부모로 반환한 요약 크기(공식 예시) | 420 토큰 | S5 | "\| Follow-up prompt \| Subagent's summary \| 420 \|" | 2026-11-27 |
| 압축 후 세션 토큰(공식 예시) | 22,225 → 17,095 토큰 | S5 | "Before `/compact`, 22,225 tokens are in use... After `/compact`, 17,095 tokens are in use" | 2026-11-27 |
| LangChain 요약 미들웨어 기본 보존량 | `keep=("messages", 20)`, `trigger=("tokens", 4000)` | S11 | "trigger=(\"tokens\", 4000), keep=(\"messages\", 20)" | 2026-11-27 |
| LangChain 요약 입력 상한 기본값 | `trim_tokens_to_summarize=4000` | S11 | "trim_tokens_to_summarize `number` (default: 4000)" | 2026-11-27 |
| FrugalGPT 비용 절감(HEADLINES) | 98.3% (33.1 → 0.6) | S6 | "\| HEADLINES \| GPT-4 \| 33.1 \| 0.6 \| 98.3% \|" | 2026-11-27 |
| FrugalGPT 비용 절감(OVERRULING) | 73.3% (9.7 → 2.6) | S6 | "\| OVERULLING \| GPT-4 \| 9.7 \| 2.6 \| 73.3% \|" | 2026-11-27 |
| FrugalGPT 비용 절감(COQA) | 59.2% (72.5 → 29.6) | S6 | "\| COQA \| GPT-3 \| 72.5 \| 29.6 \| 59.2% \|" | 2026-11-27 |
| FrugalGPT cascade 길이 | 3 | S6 | "We focus on the LLM cascade approach with a cascade length of 3" | 2026-11-27 |
| RouteLLM 비용 절감 배수 | 최대 3.66배 (MT Bench) | S7 | "our routers achieve cost savings of up to 3.66x" | 2026-11-27 |
| RouteLLM MT Bench 비용비(품질 95% 유지) | CPT(50%) = 3.66 | S7 | "\| MT Bench \| 3.66 (95% GPT-4 quality) \| 2.49 \|" | 2026-11-27 |
| RouteLLM MMLU 비용비(품질 92% 유지) | CPT(50%) = 1.41 | S7 | "\| MMLU \| 1.41 (92% GPT-4 quality) \| 1.14 \|" | 2026-11-27 |
| RouteLLM GSM8K 비용비(품질 87% 유지) | CPT(50%) = 1.49 | S7 | "\| GSM8K \| 1.49 (87% GPT-4 quality) \| 1.27 \|" | 2026-11-27 |
| OpenAI Agents SDK 툴 출력 절단 기본 임계 | 500자 | S8 | "Tool outputs above this character count are candidates for trimming... Defaults to `500`." | 2026-11-27 |
| OpenAI Agents SDK 절단 시 보존 프리뷰 길이 | 200자 | S8 | "Maximum number of characters... to preserve as a preview... Defaults to `200`." | 2026-11-27 |
| OpenAI Agents SDK 절단 제외 최근 턴 수 | 2 턴 | S8 | "the last `recent_turns` user messages... are never modified" | 2026-11-27 |
| 스키마 강제 시 스키마 준수율 | 100% (`gpt-4o-2024-08-06`) | S9 | "scores a perfect 100%" | 2026-11-27 |
| 스키마 미강제 시 스키마 준수율 | 40% 미만 (`gpt-4-0613`) | S9 | "`gpt-4-0613` scores less than 40%" | 2026-11-27 |
| 신규 스키마 첫 요청 지연 | 통상 10초 미만, 복잡 스키마 최대 1분 | S9 | "Typical schemas take under 10 seconds to process on the first request, but more complex schemas may take up to a minute." | 2026-11-27 |
| OpenAI Agents SDK truncation 기본 동작 | `auto`(최오래 메시지부터 제거) | S12 | "\"auto\": Oldest messages in conversation history are removed first." | 2026-11-27 |
| GPT-5 컨텍스트 상한(참고) | 입력 272k / 출력 128k 토큰 | S13 | "this capacity is up to 272k input tokens and 128k output tokens" | 2026-11-27 |
| AG2 압축 임계 기본 단위 | `max_events=200`, `max_tokens=32_000`, `chars_per_token=4` | S15 | "trigger = CompactTrigger(max_events=200, max_tokens=32_000, chars_per_token=4)" | 2026-11-27 |
| LangChain trim 예시 상한 | `max_tokens=128` | S16 | "max_tokens=128, start_on=\"human\", end_on=(\"human\", \"tool\")" | 2026-11-27 |
| GPTCache 히트 지연(1,000 질의 실험) | 0.20초 | S17 | "Cache Hit 876 / Miss 124 ... Hit Latency 0.20 s" | 2026-11-27 |
| GPTCache 혼합 질의 히트율 | 약 50% (570/1,160) | S17 | "The hit ratio was about 50%" | 2026-11-27 |
| GPTCache 저자 본인의 한계 선언 | 최고 적중률 90% 미만 | S17 | "even the best cache hit rates do not exceed 90% with current embedding models" | 2026-11-27 |
| 캐시 히트 응답 시간(추론 회피) | SISO 17ms / GPTCache 27ms vs 미스 약 12초 | S18 | "SISO and GPTCache provide very short response times, 17ms and 27ms ... skipping about 12 seconds" | 2026-11-27 |
| SCALM 상대 개선 | 적중률 +63%, 토큰 절감 +77% | S19 | "a relative increase of 63% in cache hit ratio and a relative improvement of 77% in tokens savings" | 2026-11-27 |
| ContextCache 정밀도·재현율 개선 | +10.9% / +14.8% (GPTCache 대비) | S20 | "achieves 10.9% higher precision and 14.8% improved recall" | 2026-11-27 |
| CrewAI 메모리 복합 점수식 | 심층도·최신성·중요도 가중합 | S21 | "composite = semantic_weight * similarity + recency_weight * decay + importance_weight * importance" | 2026-11-27 |

## 출처

| ID | URL | 유형 | 확인일 |
|---|---|---|---|
| S1 | https://opencode.ai/docs/compaction/ | 공식문서 | 2026-11-27 |
| S2 | https://platform.claude.com/docs/en/build-with-claude/prompt-caching | 공식문서 | 2026-11-27 |
| S3 | https://www.requesty.ai/blog/anthropic-prompt-caching | 블로그 | 2026-11-27 |
| S4 | https://code.claude.com/docs/en/sub-agents | 공식문서 | 2026-11-27 |
| S5 | https://code.claude.com/docs/en/context-window | 공식문서 | 2026-11-27 |
| S6 | https://arxiv.org/abs/2305.05176 | 논문 | 2026-11-27 |
| S7 | https://arxiv.org/abs/2406.18665 | 논문 | 2026-11-27 |
| S8 | https://openai.github.io/openai-agents-python/ref/extensions/tool_output_trimmer/ | 공식문서 | 2026-11-27 |
| S9 | https://openai.com/index/introducing-structured-outputs-in-the-api/ | 공식문서 | 2026-11-27 |
| S10 | https://code.claude.com/docs/en/prompt-caching | 공식문서 | 2026-11-27 |
| S11 | https://docs.langchain.com/oss/python/langchain/middleware/built-in | 공식문서 | 2026-11-27 |
| S12 | https://github.com/openai/openai-agents-python/issues/1494 | 코드저장소 | 2026-11-27 |
| S13 | https://developers.openai.com/cookbook/examples/agents_sdk/session_memory | 공식문서 | 2026-11-27 |
| S14 | https://github.com/anomalyco/opencode/blob/dev/packages/core/src/session/compaction.ts | 코드저장소 | 2026-11-27 |
| S15 | https://docs.ag2.ai/docs/user-guide/advanced/compaction/ | 공식문서 | 2026-11-27 |
| S16 | https://docs.langchain.com/oss/python/langgraph/add-memory | 공식문서 | 2026-11-27 |
| S17 | https://aclanthology.org/2023.nlposs-1.24.pdf | 논문 | 2026-11-27 |
| S18 | https://arxiv.org/abs/2508.18736 | 논문 | 2026-11-27 |
| S19 | https://doi.org/10.1109/iwqos61813.2024.10682957 | 논문 | 2026-11-27 |
| S20 | https://arxiv.org/abs/2506.22791 | 논문 | 2026-11-27 |
| S21 | https://docs.crewai.com/edge/en/concepts/memory | 공식문서 | 2026-11-27 |


### A1. 컨텍스트 예산제 — 에이전트별 토큰 상한과 압축 시점 규칙

공개 프레임워크의 압축 규칙은 두 갈래다. (a) **비율 기반 버퍼** — 모델 창의 몇 %를 남기고 압축할지 설정한다. (b) **절대 토큰 임계** — 토큰 수가 N을 넘으면 요약한다. 실무적으로 (a)가 낫다. 같은 설정값이 128k 창과 1M 창 모두에 적용되기 때문이다.[S1]

- OpenCode: `compaction.buffer` 기본 `"15%"`(최소 16k), `compaction.keep.tokens` 기본 `15,000`. `buffer`는 "창의 몇 %를 비워둘지"이므로 `"20%"`는 80% 도달 시 압축이다. 128k 창이면 약 102k.[S1]
- OpenCode 코드: `calculateCeiling()`이 `window - max(floor(window*RESERVE_SHARE), RESERVE_MIN)`으로 상한을 계산한다. 즉 버퍼 미설정 시에도 창의 일정 비율과 최소 예약분을 동시에 뺀다.[S14]
- Claude Code: `/compact`가 대화를 구조화 요약으로 교체한다. 공식 예시 세션은 22,225 → 17,095 토큰(23.08% 감소)이었다.[S5]
- LangChain: `SummarizationMiddleware(trigger=("tokens", 4000), keep=("messages", 20))` 기본형. `trim_tokens_to_summarize` 기본 4,000 토큰.[S11]
- AG2: `CompactTrigger(max_events=200, max_tokens=32_000, chars_per_token=4)`. 임계 초과 시 발동하며, `TailWindowCompact`(LLM 비용 0)와 `SummarizeCompact`(LLM 1회) 두 전략을 제공한다.[S15]

**16GB 환경 함의.** 로컬 8k~32k 창 모델에서는 `buffer`를 비율이 아니라 **절대 토큰**으로 줘야 한다. 32k 창에 15% 버퍼면 4.8k만 남고, 이는 시스템 프롬프트 + 툴 스키마가 이미 먹는 양과 겹친다. OpenCode 문서도 "고정 지시·툴이 120k이고 대화가 8k인 128k 요청"에는 압축이 무효라고 명시한다.[S1]

**에이전트별 상한 분리.** Claude Code 서브에이전트는 "자기 모델이 정한 창"을 쓴다 — 작은 모델에 위임하면 그 서브에이전트는 작은 창을 받는다.[S4] 즉 상한은 세션 전역이 아니라 에이전트 단위로 정해진다.

### A2. 검색 우선 — 전체 파일 주입 대신 검색·요약 주입

핵심 수치는 Claude Code 공식 타임라인에서 직접 나온다. 같은 세션에서 파일 4개를 통째로 읽으면 `2,400 + 1,100 + 1,800 + 1,600 = 6,900` 토큰이 부모 컨텍스트에 들어간다. 반면 같은 조사를 서브에이전트에 맡기면 부모에 들어오는 것은 요약 420 토큰 + 호출 80 토큰 = 500 토큰이다.[S5]

- 절감률 계산(실행: `python -c "d=2400+1100+1800+1600; s=420+80; print(round((d-s)/d*100,2))"` → `92.75`): `(6,900 - 500) / 6,900 = 92.75%`.
- LangChain 은 `trim_messages(strategy="last", max_tokens=128)` 처럼 **모델에 보내는 사본만** 자르고 state 는 보존하는 패턴을 권한다.[S16] 원본을 지우지 않으므로 재조회가 가능하다.
- OpenAI Agents SDK 쿡북은 "redundant tool results, noisy retrievals" 가 큰 창조차 압도한다고 명시하고, 툴 출력 스니펫을 `tool_trim_limit=600` 자로 잘라 요약 입력으로 쓴다.[S13]

**주의.** 검색 우선은 왕복(latency) 비용을 만든다. Claude 공식 문서도 "서브에이전트는 새로 시작하므로 컨텍스트 수집 시간이 든다"고 적는다.[S4] 16GB 단일 GPU 에서는 왕복 1회가 곧 GPU 점유 시간이므로, 검색 호출 수를 줄이는 것이 곧 VRAM 시간 절약이다.

### A3. 시스템 프롬프트·툴 스키마 공유 — prefix cache 적중률 극대화

이 항목이 이 보고서에서 **가장 재현성 높은 레버**다. 이유는 단가가 명시되어 있기 때문이다: 캐시 읽기 = 기본 입력의 0.1배, 캐시 쓰기(5분) = 1.25배, 캐시 쓰기(1시간) = 2배.[S2]

구조 규칙 3개:

1. **순서 고정.** 캐시 계층은 `tools → system → messages`. 툴 정의가 바뀌면 3계층 전부 무효화된다.[S2]
2. **변경 빈도 오름차순 배치.** Claude Code 는 시스템 프롬프트 → 프로젝트 컨텍스트(CLAUDE.md) → 대화 순으로 요청을 조립한다. 대화에 추가되는 것은 앞 두 계층을 건드리지 않는다.[S10]
3. **동적 툴은 prefix 밖으로.** Anthropic 의 `defer_loading` 은 지연 로드 툴을 시스템 프롬프트 prefix 에 넣지 않고, 발견 시 대화 이력에 `tool_reference` 블록으로 덧붙인다. 따라서 prefix 캐시가 유지된다.[S2]

**실측 적중률.** 2026-04 Requesty 프로덕션 데이터(캐시 토큰 ÷ 입력 토큰): Claude Code 91.9%, OpenCode 89.0%, Aider 84.0%, Zed 80.1%, Roo Code 73.6%, Forge 63.9%, Cline 61.4%, Kilo Code 45.5%.[S3] 단 이 데이터는 에이전트별 모델 구성이 달라 순수 에이전트 효과가 아니다 — 같은 출처가 "hit rate depends on both agent architecture and provider" 라고 밝힌다.[S3]

**툴 스키마가 캐시를 깨는 흔한 경우.** 대화 중간에 `tool_choice` 를 바꾸면 messages 캐시가 무효화된다. 이미지 유무 토글도 messages 캐시를 깬다. thinking 파라미터 변경은 모델에 따라 tool/system 캐시까지 깬다.[S2] 즉 "동적 툴 활성화"를 구현할 때 prefix 안에서 켜고 끄면 캐시 이득이 전부 사라진다.

### A4. 서브에이전트 분해 — 좁은 컨텍스트의 작은 작업으로 쪼개기

Claude Code 공식 문서의 정의: 서브에이전트는 "자기 컨텍스트 창, 자기 시스템 프롬프트, 독립 권한"을 갖고, 중간 툴 호출·결과는 서브에이전트 안에 남으며 **최종 메시지만** 부모로 돌아간다.[S4]

- 부모가 상속되지 않는 것: 대화 이력, 이미 호출한 스킬, 이미 읽은 파일, output style, auto memory.[S4]
- 부모가 상속되는 것: CLAUDE.md 계층 전체(`~/.claude/CLAUDE.md`, 프로젝트 규칙, `CLAUDE.local.md`, `AGENTS.md`).[S4]
- 비용 경고: "서브에이전트 설명문 합계가 15,000 토큰을 넘으면 시작 시 경고"가 뜬다.[S4] 즉 서브에이전트를 많이 정의하는 것 자체가 상시 컨텍스트 비용이다.
- 반환 비용 경고: "많은 서브에이전트가 각각 상세 결과를 반환하면 상당한 컨텍스트를 소모한다."[S4]

**격리 효과의 실측(공식 예시).** 서브에이전트가 자기 창에서 9,890 토큰을 쓰는 동안 부모로 돌아온 것은 420 토큰이었다. 부모 세션은 같은 조사에도 22,225 토큰(압축 전)에 머물렀다.[S5]

**분해가 역효과인 조건(공식 문서 명시).**[S4]

- 순차 의존 작업: 2단계가 1단계 전체 출력을 필요로 하는 경우.
- 같은 파일 동시 편집: 충돌이 난다.
- 작은 작업: 위임 오버헤드가 이득을 넘는다.
- 너무 많은 전문 에이전트: 자동 위임 정확도가 떨어진다.

OpenCode 진영도 같은 구조를 쓴다 — 이 저장소의 `vs_plan`/`vs_start` 처럼 부모가 자식 Run 을 만들고 자식은 부모에게 `vs_report` 한 줄만 돌려주는 형태다.

### A5. 모델 라우팅/캐스케이드 — 계획은 대형, 실행은 소형, 실패 시 승급

두 논문이 서로 다른 축의 수치를 준다.

**FrugalGPT (cascade, 순차 승급).**[S6]

| 데이터셋 | 최고 단일 모델 | 그 모델 비용 | FrugalGPT 비용 | 절감 |
|---|---|---|---|---|
| HEADLINES | GPT-4 | 33.1 | 0.6 | 98.3% |
| OVERRULING | GPT-4 | 9.7 | 2.6 | 73.3% |
| COQA | GPT-3 | 72.5 | 29.6 | 59.2% |

cascade 길이는 3. 점수 임계(예: 0.96, 0.37)를 넘으면 승급을 멈춘다.[S6]

**RouteLLM (라우터, 사전 분기).** 품질 유지 조건의 비용 절감 배수 — MT Bench 3.66배(품질 95%), MMLU 1.41배(92%), GSM8K 1.49배(87%).[S7] 라우터는 쿼리 임베딩으로 강/약 모델을 고르며, 학습에 없던 모델 조합에도 일반화한다.[S7]

| 벤치마크 | CPT(50%) 비용비 | CPT(80%) 비용비 | 품질 기준 |
|---|---|---|---|
| MT Bench | 3.66 | 2.49 | GPT-4의 95% |
| MMLU | 1.41 | 1.14 | GPT-4의 92% |
| GSM8K | 1.49 | 1.27 | GPT-4의 87% |

**16GB 환경 함의.** 로컬에서는 "대형"이 클라우드 API가 아니라 14B~32B, "소형"이 1B~4B다. VRAM 관점에서 cascade 는 **동시 상주 모델 수**를 늘리므로 순수 VRAM 절감이 아니라 **평균 점유 시간 절감**이다. 계획 단계(14B)와 실행 단계(4B)를 시간 분할하면 한 시점에 한 모델만 올려도 되므로 16GB 에 유리하다. Claude Code 도 "Haiku 같은 빠르고 저렴한 모델로 라우팅해 비용을 통제"하는 용도를 공식 인정한다.[S4]

### A6. 응답 캐시 — 동일·유사 요청 캐시 적중률

prefix 캐시(A3)와 달리 응답 캐시는 **출력까지** 재사용한다. 대가는 오답 위험이다.

- GPTCache: 30,000개 양성 쌍을 캐시한 뒤 1,000개 질의 실험에서 히트 876 / 미스 124, 히트 지연 0.20초. 이후 50% 양성·50% 무관 혼합 1,160 질의에서는 히트 약 50%(570/1,160), 히트 지연 0.17초.[S17]
- GPTCache 저자 본인의 한계 진술: "현재 임베딩 모델로는 최고 캐시 적중률이 90%를 넘지 않는다", "양성 적중률은 캐시 적중을 줄이지 않고는 99% 같은 프로덕션 요구에 못 미친다".[S17]
- 지연 비교: 캐시 히트 시 LLM 추론 약 12초를 건너뛰고 17ms(SISO) / 27ms(GPTCache)에 응답.[S18]
- SCALM: GPTCache 대비 캐시 적중률 상대 63% 증가, 토큰 절감 상대 77% 개선.[S19]
- ContextCache: 멀티턴에서 GPTCache 대비 정밀도 10.9%, 재현율 14.8% 향상. 직접 LLM 호출 대비 약 10배 낮은 지연.[S20]

**16GB 환경 함의.** 로컬 추론은 API 보다 호출당 비용이 "전기+시간"이라 캐시 이득이 금전이 아니라 **GPU 점유 시간**으로 나타난다. 히트 1건이 12초 추론을 17ms로 바꾼다는 것은 곧 12초만큼 VRAM 을 비운다는 뜻이다.[S18] 다만 에이전트 루프는 같은 프롬프트를 거의 반복하지 않으므로(매 턴 툴 결과가 다름) **동일 요청 캐시의 적중률은 낮고**, 유사 요청 캐시는 오답 위험이 있다. 우선순위는 A3(prefix) > A7(툴 출력 절단) > A6(응답 캐시) 순이다.

### A7. 툴 출력 절단·요약 — 대형 툴 결과가 컨텍스트를 먹는 문제

OpenAI Agents SDK 는 이 문제를 1급 기능으로 다룬다. `ToolOutputTrimmer` 파라미터:[S8]

| 파라미터 | 기본값 | 동작 |
|---|---|---|
| `recent_turns` | 2 | 최근 2개 사용자 메시지 구간은 절대 자르지 않음 |
| `max_output_chars` | 500 | 이 글자 수를 넘는 오래된 툴 출력이 절단 대상 |
| `preview_chars` | 200 | 절단 시 보존하는 프리뷰 길이 |
| `trimmable_tools` | None | 특정 툴만 대상으로 제한 가능 |

절단 시 남기는 문자열 형식도 문서에 있다: `[Trimmed: <툴명> output — <원본> chars → ...]`.[S8] 즉 "무엇이 얼마나 잘렸는지"를 모델이 알 수 있게 한다.

보조 수단:

- `ModelSettings.truncation`: `"auto"` 면 가장 오래된 메시지부터 제거, `"disabled"` 면 `context_length_exceeded` 를 던진다.[S12]
- OpenAI 쿡북의 요약 입력 절단: `tool_trim_limit=600` 자, 요약 출력 `max_tokens=400`.[S13]
- Claude Code 는 압축 시 "최근 대화 옆에 유지되는 구간에서 긴 툴 출력을 단축하고 첨부 데이터를 짧은 설명으로 교체"한다.[S1]

**함정.** "최근 N턴 보존" 방식은 최근 턴에 거대 툴 출력이 있으면 그대로 터진다. OpenAI 쿡북이 직접 경고한다: "Token spikes still possible: If a recent turn includes huge tool payloads, your last-N can still blow up the context."[S13] 따라서 절단은 턴 기준이 아니라 **문자/토큰 기준 상한**을 함께 둬야 한다.

### A8. 재시도 감소 설계 — 스키마 강제, 검증 단계, 실패 유형별 처리

재시도 1회는 토큰 2배다. 스키마 강제는 이 2배를 구조적으로 없앤다.

**OpenAI Structured Outputs 실측.** 복잡 JSON 스키마 준수 평가에서 `gpt-4o-2024-08-06` + Structured Outputs = **100%**, `gpt-4-0613` = **40% 미만**.[S9] 같은 모델을 스키마 학습만으로 쓴 경우 93%였고, 결정론적 제약 디코딩을 더해 100%가 됐다.[S9] 즉 "학습만"으로는 7%가 남고, 그 7%가 재시도 비용이다.

**비용 구조.** 첫 요청은 스키마를 CFG 로 컴파일하므로 지연이 붙는다 — 통상 10초 미만, 복잡 스키마는 최대 1분. 이후 요청은 캐시된 아티팩트를 써서 지연이 없다.[S9] 즉 스키마를 **요청마다 바꾸지 않는 것**이 곧 재시도 절감이다.

**실패 유형 분리.** 스키마 강제가 못 막는 것도 문서에 명시돼 있다.[S9]

- 안전 거부(refusal): `refusal=true` 로 표시된다.
- `max_tokens` 도달로 생성이 중단된 경우.
- 값 자체의 오류(수식 계산 등): 스키마는 모양만 보장한다.
- 병렬 함수 호출: Structured Outputs 와 호환되지 않으므로 `parallel_tool_calls: false` 필요.

**검증 단계 배치.** AG2 는 압축 경계를 "턴 단위로 스냅"해서, 툴 결과만 있고 호출이 없는 이벤트, reasoning item 없는 builtin call 등을 **잘라내지 않고 경계를 옮긴다**. 이유는 "provider 가 그 4가지를 거부하거나 조용히 잃기 때문"이다.[S15] 이는 재시도 감소 설계의 한 형태 — 잘못된 이력을 애초에 만들지 않는다.

**16GB 환경 함의.** 로컬 모델은 클라우드보다 스키마 준수가 약하다. llama.cpp/Ollama 의 JSON 스키마 제약(GBNF)이나 vLLM 의 guided decoding 을 쓰면 재시도가 줄고, 재시도 감소는 곧 같은 VRAM 에서 처리량 증가다. 단 제약 디코딩은 매 토큰 마스크 계산이 붙으므로 복잡한 중첩 스키마에서는 오히려 느려질 수 있다 — 단순 스키마부터 적용한다.

## 대안 비교

### 표 1. 레버별 우선순위 (16GB 단일 GPU 기준)

| 대안 | 장점 | 단점 | 판정 |
|---|---|---|---|
| A3 prefix 캐시 고정 | VRAM/시간 절감 상 (토큰 단가 0.1배), 근거 높음 (단가 명시[S2], 실측 적중률[S3]), 구현 비용 낮음 (프롬프트 순서만 고정) | 툴 정의·tool_choice 변경 시 전체 무효[S2] | 1순위 |
| A7 툴 출력 절단 | VRAM/시간 절감 상 (문자 기준 상한), 근거 높음 (기본값 공개[S8]), 구현 비용 낮음 (필터 1개) | 최근 턴 거대 출력은 못 막음[S13] | 1순위 |
| A4 서브에이전트 분해 | VRAM/시간 절감 중~상, 근거 중 (공식 예시 1건[S5]), 구현 비용 중 (위임 설계) | 설명문 상시 비용 15k 경고[S4], 반환량 폭증[S4] | 2순위 |
| A1 컨텍스트 예산제 | VRAM/시간 절감 중, 근거 높음 (기본값·공식[S1][S15]), 구현 비용 낮음 (설정값) | 압축은 손실, 고정 지시가 큰 요청에는 무효[S1] | 2순위 |
| A8 스키마 강제 | VRAM/시간 절감 중 (재시도 제거), 근거 높음 (100% vs 40%[S9]), 구현 비용 중 (스키마 작성) | 로컬 모델 지원 편차, 복잡 스키마 오버헤드 | 2순위 |
| A5 모델 라우팅/캐스케이드 | VRAM/시간 절감 중 (평균 점유 시간), 근거 높음 (반복 재현[S6][S7]) | 구현 비용 높음 (2모델 운용), VRAM 동시 상주 위험, 라우팅 오판 | 3순위 |
| A2 검색 우선 | VRAM/시간 절감 중 (92.75% 감소)[S5], 근거 중 | 구현 비용 중 (검색 계층 필요), 왕복 지연, 검색 실패 시 재시도 | 3순위 |
| A6 응답 캐시 | VRAM/시간 절감 낮~중 (반복 요청 시만) | 근거 낮음 (부정 히트 위험[S17]), 구현 비용 중, 오답 반환, 멀티턴에서 정밀도 저하 | 4순위 |

### 표 2. 프레임워크 벌 컨텍스트 관리 방식

| 프레임워크 | 압축 트리거 | 보존 구간 | 툴 출력 처리 | 서브에이전트 격리 | 출처 |
|---|---|---|---|---|---|
| OpenCode | 모델 창 대비 `buffer` 비율(기본 15%, 최소 16k) | `keep.tokens` 15,000 | 압축 시 긴 툴 출력 단축, 첨부는 설명으로 교체 | 자식 Run(`vs_plan`/`vs_start`) | S1, S14 |
| Claude Code | `/compact` + 자동 | 구조화 요약 + 최근 구간 | 최근 구간에서 툴 출력 단축 | 전용 창, 요약만 반환 | S5, S4, S10 |
| LangChain | `trigger=(tokens / messages / fraction)` | `keep=('messages',20)` 기본 | 요약 입력을 `trim_tokens_to_summarize`로 제한 | 미들웨어로 직접 구현 | S11, S16 |
| AG2 | `CompactTrigger(max_events, max_tokens)` | `TailWindowCompact(target=50)` | 턴 경계 스냅으로 불완전 이벤트 제거 | 미들웨어(`KnowledgePlugin`) | S15 |
| OpenAI Agents SDK | `truncation='auto'` | `recent_turns=2` | `ToolOutputTrimmer(500/200)` | `Agent.as_tool()` | S8, S12, S13 |
| CrewAI | 프레임워크 자체 압축(`respect_context_window`) | 메모리 복합 점수로 회수 | 프레임워크 기본값 | Crew/Flow 단위 분리 | S21 |

**선택.** 16GB 단일 GPU 에서는 **A3 + A7 + A1** 조합이 비용 대비 효과가 가장 크다. 세 개 모두 설정·프롬프트 변경만으로 되고, 추가 모델을 올리지 않는다. A4·A5는 GPU 점유를 늘릴 수 있어 두 번째 단계로 미룬다.

## 반증

**반증 1. "컨텍스트 최적화는 항상 VRAM 절감으로 이어진다"는 주장은 부분적으로 거짓이다.**

- OpenCode 문서는 압축이 무효인 조건을 직접 적는다: "128k context = 120k fixed instructions and tools + 8k conversation".[S1] 즉 고정 지시·툴 스키마가 창의 대부분을 먹는 구성에서는 압축이 공간을 만들지 못한다. 16GB 로컬 모델(8k~32k 창)에서는 이 조건이 오히려 기본값에 가깝다.
- 압축은 공짜가 아니다. 백그라운드 요약은 "쓰이지 않아도 토큰을 소모한다"(임계 전에 세션이 끝나는 경우).[S1]
- A6 응답 캐시는 역효과 사례가 측정됐다: GPTCache 저자는 "최고 적중률이 90%를 넘지 않아 부정 히트가 눈에 띈다"고 썼다.[S17] 잘못된 답을 빠르게 반환하면 재작업으로 토큰을 더 쓴다.

**반증 2. "캐시 적중률 순위 = 에이전트 품질 순위"는 성립하지 않는다.** Requesty 스스로 "이 차이는 에이전트만의 통제된 비교가 아니다"라고 밝힌다. Claude Code 지출의 99.5%가 Claude 모델이었고 Zed는 59.0%였다.[S3] 즉 적중률 차이의 상당 부분이 모델·프로바이더 혼합 차이다.

**반증 3. 라우팅 절감 수치는 단가 가정에 의존한다.** RouteLLM 의 3.66배는 "GPT-4 100만 토큰당 $24.7, Mixtral 8x7B $0.24"라는 가정에서 계산된 비율이다.[S7] 로컬 16GB 환경에서는 두 모델의 비용이 모두 전기·시간이므로 이 배수를 그대로 쓸 수 없다. 로컬에서 유효한 지표는 **호출 수**와 **점유 초**다 — FrugalGPT 의 "cascade 길이 3"[S6] 같은 구조적 수치만 이전된다.

## 실측

모든 계산은 bash 인라인 한 줄로 실행했고, 결과를 아래에 그대로 적는다. 별도 출력 파일을 만들지 않은 이유는 이 Task 의 쓰기 범위가 `docs/research/16gb-agents/B09-agent-opt.md` 하나로 제한되기 때문이다.

**M1. A2 파일 주입 vs 서브에이전트 요약 반환**

```
python -c "d=2400+1100+1800+1600; s=420+80; print('A2_direct=',d,'A2_subagent=',s,'A2_reduction_pct=',round((d-s)/d*100,2))"
A2_direct= 6900 A2_subagent= 500 A2_reduction_pct= 92.75
```

입력: 파일 4개 토큰 `2400/1100/1800/1600`(S5 공식 타임라인). 서브에이전트 반환 `420 + 80`. 출력: 직접 6,900 토큰 → 위임 500 토큰, 감소 92.75%.

**M2. A1 압축 감소율 (Claude Code 공식 예시)**

```
python -c "print(round((22225-17095)/22225*100,2))"
23.08
```

입력: 압축 전 22,225 토큰, 후 17,095 토큰(S5). 출력: 23.08% 감소. 즉 압축 1회는 대화의 약 4분의 1만 회수한다 — 나머지는 재로드되는 고정 구간이다.

**M3. A7 ToolOutputTrimmer 절단률 (max_output_chars=500, preview_chars=200)**

```
python -c "f=lambda n,mx=500,pv=200:(n,0) if n<=mx else (pv,n-pv); [print('in=',n,'out=',f(n)[0],'saved=',f(n)[1],'pct=',round(f(n)[1]/n*100,2)) for n in (400,500,501,20000,120000)]"
in= 400 out= 400 saved= 0 pct= 0.0
in= 500 out= 500 saved= 0 pct= 0.0
in= 501 out= 200 saved= 301 pct= 60.08
in= 20000 out= 200 saved= 19800 pct= 99.0
in= 120000 out= 200 saved= 119800 pct= 99.83
```

임계 500자라는 날카로운 경계가 보인다: 500자는 보존, 501자는 200자로 줄어 60.08% 감소. 20,000자 출력이면 99.0% 감소. 즉 툴 출력이 클수록 절단 효율이 좋고, 500자 근처 소출력은 손대지 않는 설계다.

**M4. A3 prefix 캐시 손익분기 (10,000 토큰 prefix, 20턴, 읽기 0.1배/쓰기 1.25배)**

```
python -c "p=10000;t=20;nc=p*t;c=p*1.25+p*0.1*(t-1);print('nocache=',nc,'cache=',round(c,1),'pct=',round((nc-c)/nc*100,2))"
nocache= 200000 cache= 31500.0 pct= 84.25
```

입력: prefix 10,000 토큰을 20턴 반복. 캐시 없음 = `10000*20 = 200,000` 토큰상당. 캐시 있음 = 최초 쓰기 `10000*1.25 = 12,500` + 이후 19회 읽기 `10000*0.1*19 = 19,000` = 31,500. 출력: 84.25% 감소. **손익분기**: `1.25 + 0.1*(n-1) < n` → `n > 1.278` 이므로 **2턴만 되어도 이득**이다.

**M5. A5 cascade 기대 호출 수 (1단계 해결률 70% 가정)**

```
python -c "print('expected_calls=',round(0.7*1+0.3*2,3))"
expected_calls= 1.3
```

입력: 1단계 해결률 0.70(가정값, 실측 아님). 출력: 질의당 기대 호출 1.3회. 해결률이 0.9면 1.1회로 떨어진다 — 즉 cascade 이득은 **1단계 해결률**에 선형으로 민감하다. 이 0.70은 가정이며 실측하지 않았다(## 미해결 M-3).

## 미해결

**M-1. 로컬 추론 서버의 prefix 캐시 실효 적중률을 측정하지 못했다.**

- 이유: vLLM/llama.cpp 의 prefix caching 이 16GB 단일 GPU 에서 실제로 몇 % 적중하는지 공식 수치를 찾지 못했다. S2·S3·S10 은 모두 클라우드 API 기준이다.
- 차단요인: 16GB GPU 환경에서의 벤치마크 데이터 부재. 로컬 서버는 요청 스케줄링이 달라 클라우드 적중률(89~91.9%)[S3]을 그대로 이전할 수 없다.
- 해소방법: `vllm serve --enable-prefix-caching` 으로 동일 prefix + 가변 suffix 를 20회 보내고, 응답의 `usage.prompt_tokens_details.cached_tokens` 를 합산해 `캐시 히트 토큰 / 전체 프롬프트 토큰` 을 계산한다. M4 의 84.25% 를 상한으로 두고 실측치를 비교한다.

**M-2. 서브에이전트 병렬 실행의 KV 캐시 동시 점유량을 계산하지 못했다.**

- 이유: S4·S5 는 토큰 수만 주고 KV 캐시 바이트를 주지 않는다. KV 크기는 모델 레이어 수·헤드 수·`dtype` 에 의존하므로 모델별 계산이 필요하다.
- 차단요인: 대상 16GB 모델이 이 문서에서 특정되지 않았다(9부 이전 장에서 정해지는 값).
- 해소방법: `2 * n_layers * n_kv_heads * head_dim * seq_len * bytes_per_element` 로 모델별 1토큰당 KV 바이트를 구하고, 서브에이전트 4개 × 각 8k 토큰일 때의 합을 16GB 예산과 비교한다.

**M-3. A5 의 1단계 해결률 70%는 가정값이다.**

- 이유: 로컬 소형 모델이 어느 비율의 실행 작업을 오류 없이 끝내는지 측정한 공개 수치를 찾지 못했다. S6·S7 의 수치는 클라우드 API 조합(GPT-J/J1-L/GPT-4, GPT-4/Mixtral)이다.
- 차단요인: 로컬 모델·태스크 조합별 벤치마크 부재.
- 해소방법: 고정 태스크 50건을 4B 모델로 실행해 성공률을 세고, 그 값을 M5 식에 넣어 기대 호출 수를 다시 계산한다.

**M-4. 토큰 계수 정확도.** LangChain `count_tokens_approximately` 와 AG2 `chars_per_token=4`[S15] 는 근사치다. 한국어·코드에서는 문자당 토큰 비율이 4와 크게 다를 수 있어 A1 임계가 실제보다 늦게 발동할 수 있다. 해소방법: 대상 모델의 tokenizer 로 같은 문서를 세어 `chars_per_token` 실측치를 구하고 설정에 반영한다.

## 다음 검증

| # | 검증 항목 | 방법 | 판정 기준 |
|---|---|---|---|
| V1 | 로컬 prefix 캐시 적중률 | vLLM prefix caching 켜고 동일 prefix 20회 호출, `cached_tokens` 합산 | 적중률 ≥ 60% 이면 A3 를 1순위 유지 |
| V2 | 툴 출력 절단의 실제 토큰 효과 | 실제 `git diff`/테스트 로그 출력에 `max_output_chars=500` 적용 전후 토큰 비교 | 절단 후 세션 토큰 ≤ 절단 전의 50% |
| V3 | 압축 후 작업 연속성 | 32k 창 모델로 20턴 세션 후 `/compact` 상당 요약 적용, 후속 태스크 성공률 측정 | 요약 후 성공률 저하 ≤ 10%p |
| V4 | 로컬 소형 모델 1단계 해결률 | 고정 태스크 50건을 4B 모델로 실행 | 해결률 ≥ 70% 면 cascade 도입 |
| V5 | KV 캐시 동시 점유 | 대상 모델의 `2*n_layers*n_kv_heads*head_dim*seq*bytes` 계산 + 서브에이전트 4개 병렬 | 합계 ≤ 16GB의 80% |
| V6 | 스키마 강제의 재시도 감소 | 로컬 guided decoding on/off 로 같은 50건 실행, 파싱 실패 횟수 비교 | 실패 0건이면 A8 확정 |

우선순위는 V1 → V2 → V6 → V5 → V4 → V3 이다. V1·V2 는 설정만 바꿔 바로 측정되고, V1 결과가 A3 의 1순위 지위를 좌우한다.

---

## CANON 대조 및 재검산 (2026-11-28)

대조 기준: `docs/CANON.md`(2026-11-28, 41행). 2026-11-27 선행 리서치이므로 본문 수치는 덮어쓰지 않고 차이만 병기한다.

| 지표 | 값·단위 [provenance] | 조건 | 출처 | CANON 대응 | 판정 |
|---|---|---|---|---|---|
| FrugalGPT COQA 비용 절감 | 59.2% (72.5→29.6) [인용] | GPT-3→FrugalGPT (COQA) | S6 | CANON TP-08의 59.2는 tok/s(문서값→미측정) | 동일 숫자·다른 지표 — tok/s 아님 |
| A2 주입 감소 | 92.75% (6,900→500 토큰) [계산] | 파일 4개 합 6,900, 서브에이전트 500 | B09 M1 | CANON 미등재 | 재검산 일치 |
| 압축 감소 | 23.08% (22,225→17,095 토큰) [계산] | Claude Code 공식 예시 S5 | B09 M2 | CANON 미등재 | 재검산 일치 |
| ToolOutput 절단 | 20,000→200자 = 99.0% [계산] | max_output 500, preview 200 | B09 M3 | CANON 미등재 | 재검산 일치 |

## 정정 이력

| 날짜 | 이전값 → 새값 | 근거 |
|---|---|---|
| 2026-11-28 | (절 없음) → `## CANON 대조`·`## 정정 이력` 추가. 본문 수치 변경 0건 | w07 CANON 대조 지시 |
| 2026-11-28 | '59.2'의 의미 명시: 비용 절감률이며 tok/s 아님 | CANON TP-08 59.2 tok/s와 혼동 방지 |