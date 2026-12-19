# quality-tool — tool_calls · coding · reasoning parser · proxy

- run: `run_inst_af82cb368efc40538611_70`, task `w4b` (wave 1, profile write)
- 범위: G09–G13 wave의 품질 근거를 한 문서로 고정한다. **이번 wave에서 품질 프로브를 새로 실행하지 않았다.** 아래 수치는 기존 원자료의 재인용이며, 출처 경로를 함께 적는다.
- 표기: `[raw:경로]`=원자료, `[파일:줄]`=이 턴에 읽은 문서, `미확인`=근거 없음, `BLOCKED`=제약으로 실행 불가.

## 1. tool_calls — IQuest 5/5 PASS, Ornith 1/1 PASS

### IQuest-14B int4

| # | 기대 도구 | HTTP | tool_calls | args | finish_reason | 판정 |
|---:|---|---:|---:|---|---|---|
| 1 | read_file | 200 | 1 | `{"path": "/etc/hostname"}` | tool_calls | PASS |
| 2 | list_directory | 200 | 1 | `{"path": "/workspace"}` | tool_calls | PASS |
| 3 | get_weather | 200 | 1 | `{"city": "Seoul", "unit": "celsius"}` | tool_calls | PASS |
| 4 | search_code | 200 | 1 | `{"query": "TODO", "path": "/workspace"}` | tool_calls | PASS |
| 5 | run_tests | 200 | 1 | `{"suite": "unit_tests", "timeout_s": 60}` | tool_calls | PASS |

- 집계: **5/5** (`ok_count=5`, `total=5`) — `[raw:docs/research/2026-12-ornith-iquest/experiments/iquest-r3/raw/tool-probes-5.json]`, 문서 `[파일:docs/research/2026-12-ornith-iquest/experiments/iquest-r3/tool-quality-r3.md:15-24]`.
- 판정 기준: HTTP 200 + `message.tool_calls` ≥1 + arguments가 `json.loads` 가능 + `finish_reason=="tool_calls"`.
- 구성: `vllm/vllm-openai:v0.19.1`, int4 compressed-tensors, FP8 KV, `--enable-auto-tool-choice --tool-call-parser qwen3_coder`, temperature 0, seed 42.
- **미시험**: tool 결과(`role:"tool"`) roundtrip, streaming `delta.tool_calls`, `parallel_tool_calls`, `tool_choice:"required"/"none"`, 잘못된 도구명/인자 에러.

### Ornith-1.5-9B

- 단일 tool 프로브 **1/1 PASS** (`read_file`, `finish_reason=tool_calls`, args JSON 유효) — `[raw:docs/research/2026-12-ornith-iquest/experiments/ornith-r3/raw/tool-probe.json]`, 요약 `[파일:docs/research/2026-12-ornith-iquest/README.md:14]`.
- 5회 프로브는 미실행이다. 따라서 "Ornith tool 5/5"라고 쓰지 않는다.

## 2. coding — objective check 12/12 PASS (구조 체크)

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

- 집계: **12/12** — `[raw:docs/research/2026-12-ornith-iquest/experiments/iquest-r3/raw/quality-coding.json]`, 문서 `[파일:.../tool-quality-r3.md:35-52]`.
- **의미론적 품질은 미확인**이다. check는 `ast.parse` 성공 또는 요구 키워드/API 존재 여부다. "동작 정확성", "baseline보다 우수"는 이 수치로 주장할 수 없다.
- Ornith coding 12문항은 **미실행**이다.

## 3. reasoning parser — 모델별 명시

| 모델 | 설정 | 근거 |
|---|---|---|
| Ornith-1.5-9B | `--reasoning-parser qwen3` + `--tool-call-parser qwen3_xml` | G01 config `[파일:docs/research/2026-12-ornith15-iquest/experiments/g01-ornith15-baseline/summary.md:7]`, compose `[파일:.opencode/state/ornith15-iquest/ornith-compose.yml]` |
| IQuest-14B Instruct | **reasoning parser 없음** (`--tool-call-parser qwen3_coder`만) | `[파일:docs/research/2026-12-ornith-iquest/models/iquest/native-iquest-runtime.md:100]` — "Instruct에는 `--reasoning-parser`를 붙이지 않는다. … 설정하면 예기치 않은 오류" |
| IQuest Thinking 변형 | `qwen3` (해당 변형만) | 같은 파일 `:116` |

- vLLM 0.19.1의 qwen3 reasoning 출력 키는 `delta.reasoning`이다. G01 계측 사본이 이를 토큰으로 세도록 수정됐다 `[파일:.../g01-ornith15-baseline/summary.md:15-17]`.
- IQuest instruct에 reasoning parser를 붙이면 오류가 난다는 모델 카드 제약 때문에, G02/G12/G13은 붙이지 않았다.

## 4. proxy (LiteLLM) — 명시

| 항목 | 값 | 근거 |
|---|---|---|
| 게이트웨이 | `local-llm-litellm` (`ghcr.io/berriai/litellm:main-latest`), 포트 14000 | `docker ps` (this turn) |
| 공개 모델 alias | `local-7b` | `[파일:infra/litellm/config.yaml:6-9]` |
| backend | `openai/local-7b` → `http://vllm:8000/v1` | `[파일:infra/litellm/config.yaml:8-10]` |
| 동시성 상한 | `max_parallel_requests: 5` (초과 시 429, 큐잉 아님) | `[파일:infra/litellm/config.yaml:23-27]` |
| 인증 | `master_key: os.environ/LITELLM_MASTER_KEY`; backend key도 env 참조 | `[파일:infra/litellm/config.yaml:52,11]` |
| 키 없는 호출 | `GET /v1/models` → **401** | 이번 턴 `curl 127.0.0.1:14000/v1/models` = 401; `[raw:.../iquest-r3/raw/32-baseline-access.txt]` |
| 프로덕션 vLLM 직결 | `127.0.0.1:18000/health` = 200, `/v1/models`는 key 필요(과거 401) | 이번 턴 health 200; 과거 `[raw:.../32-baseline-access.txt]` |

- **baseline 비교는 BLOCKED**: LiteLLM(14000)·프로덕션 vLLM(18000) 모두 API key가 필요하고, 이 task는 비밀값 열람·출력을 금지한다. A안 때문에 baseline과 IQuest를 동시에 올릴 수도 없다.
- 따라서 `local-7b`(Qwen2.5-Coder-7B-Instruct-AWQ) 대비 우열은 **미확인**이다. `quality-coding.json`에 프롬프트·응답이 있으므로 키가 허가된 후속 실행에서 동일 세트로 비교하면 된다.
- `infra/litellm/config.yaml`은 읽기만 했고 수정하지 않았다.

## 5. G12/G13과의 관계 (한계)

- G12(batch/util)와 G13(fast tokenizer)는 **성능 실험**이며 품질 프로브를 다시 돌리지 않았다.
- G13은 토크나이저만 `/tok/fast`로 교체했다. 프롬프트 토큰 수는 15,350으로 baseline(G02)과 일치했지만, vocab 전체 ID 매핑·출력 품질 동등성은 **미검증**이다. `[파일:.../g13-iquest-fast-tokenizer/summary.md §2]`
- G09/G10/G11은 자산 부재로 측정 0회이므로 품질 수치가 없다.

## 6. 원자료 색인

| 파일 | 내용 |
|---|---|
| `docs/research/2026-12-ornith-iquest/experiments/iquest-r3/raw/tool-probes-5.json` | tool 5개 전체 응답, `ok_count=5/5` |
| `docs/research/2026-12-ornith-iquest/experiments/iquest-r3/raw/quality-coding.json` | coding 12문항 원문·응답·체크 |
| `docs/research/2026-12-ornith-iquest/experiments/iquest-r3/raw/client.log` | tool/quality 실행 로그 |
| `docs/research/2026-12-ornith-iquest/experiments/iquest-r3/raw/32-baseline-access.txt` | 401 증거 |
| `docs/research/2026-12-ornith-iquest/experiments/ornith-r3/raw/tool-probe.json` | Ornith tool 1/1 |
| `infra/litellm/config.yaml` | proxy 구성(읽기 전용) |
