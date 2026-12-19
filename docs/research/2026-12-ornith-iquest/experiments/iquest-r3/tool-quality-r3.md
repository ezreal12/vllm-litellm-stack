# IQuest r3 tool_calls·coding 품질 프로브 — w2 (2026-12-04)

- Task `w2`, run `run_inst_af82cb368efc40538611_67`. 동일 구성: `vllm/vllm-openai:v0.19.1` + `xhxlb/IQuest-Coder-V1-14B-Instruct-int4` + FP8 KV, `--max-model-len 16384`, `--max-num-seqs 5`, `--max-num-batched-tokens 8192`, `--gpu-memory-utilization 0.87`, `--enable-auto-tool-choice --tool-call-parser qwen3_coder`, `127.0.0.1:18004`.
- 범위: (1) tool_calls 5회 프로브, (2) 12개 coding 프롬프트 품질, (3) baseline Coder-7B 비교 시도.
- 표기: `[raw/...]`=원자료, `[CMD]`=명령 출력, `계산`=산술, `미확인`=근거 없음, **BLOCKED**=제약으로 실행 불가.

**결론 먼저: tool_calls 프로브는 5/5 통과(모두 `finish_reason=tool_calls`, arguments 유효 JSON). 12개 coding 프롬프트는 구조적 objective check 12/12를 통과했으나 의미론적 품질은 미확인. baseline Coder-7B 비교는 프로덕션·litellm 모두 401이고 비밀값 열람이 금지되어 BLOCKED다.**

---

## 1. tool_calls 5회 프로브 (P4형, stream=false)

도구 카탈로그 5개(`read_file`, `list_directory`, `get_weather`, `search_code`, `run_tests`)를 함께 주고, 각 프롬프트에서 특정 도구 호출을 요구했다. `tool_choice="auto"`, temperature 0, seed 42.

| # | 기대 도구 | HTTP | tool_calls | first tool | arguments | finish_reason | 판정 | 근거 |
|---:|---|---:|---:|---|---|---|---|---|
| 1 | read_file | 200 | 1 | `read_file` | `{"path": "/etc/hostname"}` | `tool_calls` | **PASS** | `[raw/tool-probes-5.json]` |
| 2 | list_directory | 200 | 1 | `list_directory` | `{"path": "/workspace"}` | `tool_calls` | **PASS** | 〃 |
| 3 | get_weather | 200 | 1 | `get_weather` | `{"city": "Seoul", "unit": "celsius"}` | `tool_calls` | **PASS** | 〃 |
| 4 | search_code | 200 | 1 | `search_code` | `{"query": "TODO", "path": "/workspace"}` | `tool_calls` | **PASS** | 〃 |
| 5 | run_tests | 200 | 1 | `run_tests` | `{"suite": "unit_tests", "timeout_s": 60}` | `tool_calls` | **PASS** | 〃 |

- 집계: **5/5** (`ok_count=5`, `total=5`) `[raw/tool-probes-5.json]`, 콘솔 로그 `[raw/client.log]`.
- 판정 기준: HTTP 200 + `message.tool_calls` ≥1 + `function.arguments`가 `json.loads` 가능 + `finish_reason=="tool_calls"`. 5개 모두 충족.
- 각 도구 이름이 기대와 일치하고 인자가 스키마에 맞는 형태로 생성됐다(예: `unit="celsius"`).

**미시험**: tool 결과(`role:"tool"`)를 다시 넣는 multi-turn roundtrip, streaming `delta.tool_calls`, `parallel_tool_calls`, `tool_choice:"required"/"none"`, 잘못된 도구명/인자 에러 경로. 이 문서의 5/5는 **단일 턴 P4 conformance**다.

---

## 2. coding 품질 프로브 12개

동일 프롬프트 세트를 baseline에도 그대로 쓸 수 있도록 `[raw/quality-coding.json]`에 프롬프트 원문과 전체 응답을 저장했다. temperature 0, seed 42, `max_tokens=700`, 순차(concurrency 1) 실행.

| # | 이름 | 요구 | content chars | finish | objective checks | 판정 |
|---:|---|---|---:|---|---|---|
| 1 | py_fib | iterative fib(n) | 213 | stop | python_syntax, has_def_fib | PASS |
| 2 | py_dedupe | order-preserving dedupe | 194 | stop | python_syntax, has_def_dedupe | PASS |
| 3 | py_regex_email | regex email extractor | 156 | stop | python_syntax, has_def_extract_emails, has_re | PASS |
| 4 | py_wordcount | word frequency from file | 295 | stop | python_syntax | PASS |
| 5 | py_retry | retry decorator | 543 | stop | python_syntax, has_decorator | PASS |
| 6 | py_bst | BST insert/contains | 1,223 | stop | python_syntax, has_class_bst, has_insert_contains | PASS |
| 7 | js_debounce | JS debounce | 305 | stop | has_debounce, has_settimeout | PASS |
| 8 | ts_interface | `ApiResult<T>` + `fetchJson<T>` | 551 | stop | has_apiresult, has_fetchjson | PASS |
| 9 | go_http | Go health handler | 271 | stop | has_package_main, has_net_http | PASS |
| 10 | rust_parse | Rust `parse_port` | 253 | stop | has_result, has_parse | PASS |
| 11 | sql_groupby | GROUP BY/HAVING/ORDER BY | 224 | stop | has_select, has_group_by, has_having, has_order_by | PASS |
| 12 | bugfix_offbyone | off-by-one 설명+수정 | 246 | stop | mentions_bug, has_def_total | PASS |

- 집계: **objective checks 12/12** `[raw/quality-coding.json]`, 실행 로그 `[raw/client.log]`.
- check는 **구조적/존재 기반**이다: Python은 `ast.parse` 성공, 나머지는 요구 키워드/API 존재. 의미론적 정확성(예: 실제로 동작하는지, 엣지케이스, SQL 실행 계획)은 **미확인**이다. 전체 응답은 JSON에 있으므로 사람이 직접 읽고 평가할 수 있다.
- 모든 응답이 `finish_reason="stop"`으로 정상 종료됐고 700토큰 절단은 없었다.

---

## 3. baseline Coder-7B 비교 — **BLOCKED**

목표: 같은 12개 프롬프트를 프로덕션 baseline `Qwen2.5-Coder-7B-Instruct-AWQ`(vLLM 0.11.0)에 실행해 응답을 나란히 비교.

| 경로 | 결과 | 근거 |
|---|---|---|
| `http://127.0.0.1:18000/v1/models` (프로덕션 vLLM 직결, no key) | **HTTP 401** | `[raw/32-baseline-access.txt]` |
| `http://127.0.0.1:14000/v1/models` (litellm, no key) | **HTTP 401** | 〃 |

- 프로덕션 vLLM과 litellm 모두 API key를 요구한다. 이 Task의 제약은 **"비밀값을 읽거나 출력하지 않는다"** 이므로 키를 꺼내 인증할 수 없다.
- 실험 window 중에는 A안(한 번에 한 모델) 때문에 baseline을 동시에 올릴 수 없고, 프로덕션 복구 후에는 키 없이는 baseline API를 호출할 수 없다.
- 따라서 baseline 비교는 **BLOCKED**이며, "측정 누락"이 아니라 **접근 제약**이다. 비교용 프롬프트·IQuest 응답은 `[raw/quality-coding.json]`에 그대로 저장돼 있으므로, 키 사용이 허가된 후속 실행에서 동일 프롬프트로 baseline을 측정하면 된다.

**비교 대체물로 쓰면 안 되는 것**: §2의 12/12는 baseline 대비 우열이 아니라 IQuest 단독 구조 체크다. "baseline보다 낫다/같다"는 주장은 **미확인**이다.

---

## 4. 한계

1. tool 프로브는 단일 턴 5개이며, tool 결과 roundtrip·streaming tool_calls·병렬 호출은 미시험.
2. 품질 체크는 구조적이며 의미론적 정확도·난이도·baseline 우열은 미확인.
3. 12개 프롬프트는 이 Task에서 새로 정의한 것으로, 기존 프로젝트 표준 평가셋이 아니다. baseline과 비교하려면 동일 세트를 그대로 써야 한다.
4. int4 커뮤니티 체크포인트(`xhxlb`)의 정확도 손실은 미측정.

---

## 5. 원자료·재현

| 파일 | 내용 |
|---|---|
| `raw/tool-probes-5.json` | 5개 tool 프로브 전체 응답, `ok_count=5/5` |
| `raw/quality-coding.json` | 12개 프롬프트 원문 + 전체 응답 + 체크 결과 |
| `raw/client.log` | tool/quality 실행 로그 |
| `raw/32-baseline-access.txt` | 18000/14000 `/v1/models` 401 증거 |
| `raw/vllm-startup-r3.log` | auto tool choice/parser 활성, 모델 구성 |

```bat
python .opencode\state\ornith-iquest-r3\w2\bench_iquest_r3.py --outdir raw --mode tool5
python .opencode\state\ornith-iquest-r3\w2\bench_iquest_r3.py --outdir raw --mode quality
```
