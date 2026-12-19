# A02 quality — tool · coding · reasoning · semantic 한계

- task **w5** (wave 2, profile write), run `run_inst_af82cb368efc40538611_70`, 작성 2026-12-08 KST
- 근거: 이 wave는 **품질 프로브를 새로 실행하지 않았다.** 기존 원자료(`docs/research/2026-12-ornith-iquest/experiments/*-r3/raw/`)와 본 조사 문서(`quality-tool.md`)의 재인용이다. 수치 없는 항목은 `미확인` 또는 `BLOCKED`로 둔다.
- 표기: `[raw:경로]`=원자료, `[파일:경로]`=이 턴에 읽은 문서, `N/A`=미측정.

## 0. 한 줄 요약

**tool_calls는 IQuest 5/5·Ornith 1/1로 PASS, coding은 IQuest objective 12/12 PASS, reasoning parser는 모델별로 명시적으로만 설정됐다. 의미론적 품질·동작 정확성·baseline 우열은 전부 미확인(BLOCKED)이다.** G12·G13과 G05~G11은 품질 데이터가 없다.

## 1. tool_calls

### 1.1 IQuest-14B int4 — 5/5 PASS

| # | 기대 도구 | HTTP | tool_calls | args | finish_reason | 판정 |
|---:|---|---:|---:|---|---|---|
| 1 | read_file | 200 | 1 | `{"path": "/etc/hostname"}` | tool_calls | PASS |
| 2 | list_directory | 200 | 1 | `{"path": "/workspace"}` | tool_calls | PASS |
| 3 | get_weather | 200 | 1 | `{"city": "Seoul", "unit": "celsius"}` | tool_calls | PASS |
| 4 | search_code | 200 | 1 | `{"query": "TODO", "path": "/workspace"}` | tool_calls | PASS |
| 5 | run_tests | 200 | 1 | `{"suite": "unit_tests", "timeout_s": 60}` | tool_calls | PASS |

- 집계: **5/5** (`ok_count=5/5`) — `[raw:docs/research/2026-12-ornith-iquest/experiments/iquest-r3/raw/tool-probes-5.json]`, `[파일:docs/research/2026-12-ornith-iquest/experiments/iquest-r3/tool-quality-r3.md]`
- 구성: `vllm/vllm-openai:v0.19.1`, int4 compressed-tensors, FP8 KV, `--enable-auto-tool-choice --tool-call-parser qwen3_coder`, temperature 0, seed 42.

### 1.2 Ornith-1.5-9B — 1/1 PASS (5회 아님)

- 단일 tool 프로브 `read_file`, `finish_reason=tool_calls`, args JSON 유효 → **1/1 PASS** — `[raw:docs/research/2026-12-ornith-iquest/experiments/ornith-r3/raw/tool-probe.json]`
- **5회 프로브는 미실행**이다. "Ornith tool 5/5"라고 쓰지 않는다.

### 1.3 tool_calls 한계 (미시험)

- tool 결과(`role:"tool"`) roundtrip, streaming `delta.tool_calls`, `parallel_tool_calls`, `tool_choice:"required"/"none"`, 잘못된 도구명/인자 에러 — 전부 **미시험**이다.
- G01~G04(성능 실험)는 tool 프로브를 재실행하지 않았다. tool/성능이 같은 컨테이너·같은 config라는 것만 보장한다(엔진·모델 동일).

## 2. coding — objective check 12/12 PASS (구조 체크, 의미론 아님)

12개 프롬프트(온도 0, seed 42, `max_tokens=700`, 순차) 전부 `finish_reason=stop`:

| # | 이름 | check | 판정 |
|---:|---|---|---|
| 1 | py_fib | python_syntax, has_def_fib | PASS |
| 2 | py_dedupe | python_syntax, has_def_dedupe | PASS |
| 3 | py_regex_email | python_syntax, has_def_extract_emails, has_re | PASS |
| 4 | py_wordcount | python_syntax | PASS |
| 5 | py_retry | python_syntax, has_decorator | PASS |
| 6 | py_bst | python_syntax, has_class_bst, has_insert_contains | PASS |
| 7 | js_debounce | has_debounce, has_settimeout | PASS |
| 8 | ts_interface | has_apiresult, has_fetchjson | PASS |
| 9 | go_http | has_package_main, has_net_http | PASS |
| 10 | rust_parse | has_result, has_parse | PASS |
| 11 | sql_groupby | has_select, has_group_by, has_having, has_order_by | PASS |
| 12 | bugfix_offbyone | mentions_bug, has_def_total | PASS |

- 집계: **12/12** — `[raw:docs/research/2026-12-ornith-iquest/experiments/iquest-r3/raw/quality-coding.json]`
- **한계**: check는 `ast.parse` 성공 또는 요구 키워드/API 존재 여부다. **동작 정확성·엣지케이스·baseline 대비 우수성은 주장할 수 없다.**
- Ornith coding 12문항은 **미실행**이다.

## 3. reasoning parser — 모델별 명시

| 모델 | 설정 | 근거 |
|---|---|---|
| Ornith-1.5-9B | `--reasoning-parser qwen3` + `--tool-call-parser qwen3_xml` | `[파일:experiments/g01-ornith15-baseline/summary.md]` config |
| IQuest-14B Instruct | **reasoning parser 없음** (`--tool-call-parser qwen3_coder`만) | `[파일:docs/research/2026-12-ornith-iquest/models/iquest/native-iquest-runtime.md]` |
| IQuest Thinking 변형 | `qwen3` (해당 변형만) | 같은 파일 |

- vLLM 0.19.1의 qwen3 reasoning 출력 키는 `delta.reasoning`이다. G01 계측 사본은 `reasoning`을 토큰으로 세도록 수정됐다(`g01 summary.md`). 이 수정 없이는 TTFT가 48~59 s로 과대측정됐다.
- IQuest Instruct에 reasoning parser를 붙이면 오류가 나므로 G02/G12/G13은 붙이지 않았다.
- **reasoning 품질(사고 과정 정확성)은 미측정**이다. parser 배선만 확인했다.

## 4. semantic — BLOCKED

- baseline 비교는 **BLOCKED**: LiteLLM(14000)·프로덕션 vLLM(18000) 모두 API key가 필요하고, 본 task는 비밀값 열람·출력을 금지한다. A안 때문에 baseline과 실험 모델을 동시에 올릴 수도 없다.
- 근거: `GET /v1/models` → **401** (`[raw:docs/research/2026-12-ornith-iquest/experiments/iquest-r3/raw/32-baseline-access.txt]`), `infra/litellm/config.yaml`은 읽기만 함.
- 따라서 `local-7b`(Qwen2.5-Coder-7B-Instruct-AWQ) 대비 우열, hallucination, 지시 준수, 장문 일관성은 **전부 미확인**이다.
- `quality-coding.json`에 프롬프트·응답이 보존되어 있으므로, 키 사용이 허가된 후속 wave에서 동일 세트로 baseline을 측정하면 된다.

## 5. G12/G13/G05~G11과 품질의 관계

| G | 품질 데이터 | 한계 |
|---|---|---|
| G01~G04 | 재프로브 없음 | tool/coding 수치는 §1·§2의 기존 r3 원자료다. 성능 표의 success=5/5는 HTTP 성공이며 품질 아님 |
| G05~G08 | 없음 | BLOCKED(이미지 부재), 측정 0회 |
| G09~G11 | 없음 | BLOCKED(자산 부재), 측정 0회 |
| G12 | 없음 | batch/util **성능** 실험이며 품질 프로브 미실행 |
| G13 | 없음 | fast tokenizer 교체. recorded prompt 15,350이 G02와 일치하나 vocab 전체 ID 매핑·출력 동등성은 **미검증** |

- G13 토크나이저 검증 범위: `PreTrainedTokenizerFast` 로드, special tokens(`<s>`, `<|im_end|>`, `<unk>`, `<|endoftext|>`), 모델 원본 `chat_template.jinja` 사용, `/tokenize` 200, 프롬프트 토큰 수 정합까지. **의미론적 동등성은 아님** (`[파일:experiments/g13-iquest-fast-tokenizer/summary.md]`).

## 6. 품질 원자료 색인

| 파일 | 내용 |
|---|---|
| `docs/research/2026-12-ornith-iquest/experiments/iquest-r3/raw/tool-probes-5.json` | IQuest tool 5개 전체 응답, `ok_count=5/5` |
| `docs/research/2026-12-ornith-iquest/experiments/iquest-r3/raw/quality-coding.json` | coding 12문항 원문·응답·체크 |
| `docs/research/2026-12-ornith-iquest/experiments/iquest-r3/raw/client.log` | tool/quality 실행 로그 |
| `docs/research/2026-12-ornith-iquest/experiments/iquest-r3/raw/32-baseline-access.txt` | baseline 401 증거 |
| `docs/research/2026-12-ornith-iquest/experiments/ornith-r3/raw/tool-probe.json` | Ornith tool 1/1 |
| `infra/litellm/config.yaml` | proxy 구성(읽기 전용) |

## 7. 결론 (품질)

- **PASS**: IQuest tool 5/5, IQuest coding objective 12/12, Ornith tool 1/1.
- **미확인**: semantic 정확성, 동작 정확성, reasoning 품질, baseline 우열, Ornith coding.
- **데이터 없음**: G05~G11(blocked), G12·G13(성능 전용).
- 어떤 수치도 "모델이 더 똑똑하다"로 확장하지 않는다. objective check와 HTTP 성공은 품질의 필요조건이지 충분조건이 아니다.
