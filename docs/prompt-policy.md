# 프롬프트 정책 (prompt-policy)

> 범위: 이 저장소의 로컬 LLM 추론 스택(vLLM `v0.11.0`, LiteLLM, Qwen2.5-Coder-7B-Instruct-AWQ, ctx 32768, 슬롯 5)에 요청을 보내는 모든 에이전트·도구.
> 2026-12-03 모델 교체: 모델·토크나이저가 바뀌었으므로 기존 prefix cache는 재사용되지 않는다(§7.5). API 별칭 `local-7b`는 유지한다.
> 목적: 종단 JSON 경로의 **입력 비용**을 줄이고 prefix cache 이득을 안정적으로 얻는다.
> 이 문서는 규칙 문서다. 실측 근거는 각 절의 `근거` 행에 경로와 값을 적는다.

## 0. 세 줄 요약

1. 변하지 않는 고정부(시스템 프롬프트·도구 정의·고정 지시)를 **프롬프트 최선두**에 바이트 단위로 고정해 둔다.
2. 대화 이력은 **최근 N개만 원문**으로 두고, 그보다 오래된 턴은 **하나의 짧은 요약 노트**로 접는다.
3. `maxLength` 가 붙은 스키마는 **금지**한다. 이 환경에서 완료 지연이 약 9~10배로 관측됐다.

---

## 1. 고정부 선두 배치 규칙 (Fixed prefix first)

prefix cache 는 **앞에서부터 일치하는 토큰**에만 적중한다. 따라서 요청마다 달라지는 값이 고정부보다 앞에 오면 그 뒤 전체가 캐시 미스가 된다.

### 규칙

1. **순서 고정**: `[시스템 프롬프트] → [도구/함수 정의] → [고정 지시/예시] → [이력 요약 노트] → [최근 대화 원문] → [이번 턴 사용자 입력]`. 이 순서를 바꾸지 않는다.
2. **고정부는 verbatim**: 시스템 프롬프트와 도구 정의는 요청마다 1바이트도 바뀌지 않게 둔다. 공백·줄바꿈·필드 순서까지 고정한다. 모델명·세션 ID·타임스탬프 같은 가변 값을 고정부 안에 넣지 않는다.
3. **가변 값은 꼬리로**: nonce, 타임스탬프, 요청별 파라미터는 **사용자 메시지 맨 끝**에 붙인다. (측정 하네스도 `…\n[req-nonce:…]` 형태로 꼬리에 둔다.)
4. **블록 재정렬 금지**: 같은 논리 블록을 요청마다 다른 위치에 두지 않는다. 정렬이 흔들리면 캐시 적중 구간이 끊긴다.
5. **시스템 프롬프트는 짧고 안정적으로**: 고정부가 길수록 입력 토큰이 커진다. 8k 시스템은 2k 시스템보다 입력 비용이 크므로, 실제로 필요한 고정 지시만 남긴다(§2 변형 비교 참고).

### 근거

- `docs/CANON.md` L-12: 8k 시스템 프롬프트에서 prefix cache 적용 시 TTFT 3,048 → 91 ms (약 97% 감소). 고정부가 선두에 고정될 때만 이 이득이 나온다.
- `infra/README.md` "남은 결정" 항: "prefix cache 이득은 변하지 않는 앞부분이 선두에 몰려 있을 때만 나온다. 시스템 프롬프트·도구 정의·고정 지시를 앞에 두는 규약을 에이전트 쪽에서 정해야 한다."

---

## 2. 이력 요약 규칙 (History summarization)

대화 이력은 요청마다 길어지므로, 그대로 누적하면 입력 토큰이 선형으로 늘고 prefix 도 매 턴 달라진다.

### 규칙

1. **원문 보존 창**: 최근 **N개 메시지**(기본 16, 짧은 작업은 8)만 원문으로 둔다.
2. **오래된 턴은 요약**: N개를 넘는 이전 턴은 버리지 말고 **하나의 `[history-summary]` 노트**로 접는다. 요약 노트는 고정부 **뒤**, 최근 원문 **앞**에 둔다(§1 순서).
3. **요약은 짧고 결정적**: 요약 노트는 상한(기본 240자)을 두고, 결정적으로 생성한다(같은 이력 → 같은 요약). 요약이 매 요청 비결정적으로 바뀌면 캐시가 깨진다.
4. **요약 노트도 고정 위치**: 요약 내용이 바뀌더라도 위치(시스템 뒤, 최근 원문 앞)는 고정한다.
5. **요약이 불가능하면 절단**: 요약기를 못 쓰면 오래된 턴을 잘라낸다. 단, 잘라낸 사실을 로그에 남긴다.

### 구현 위치

- 게이트웨이 레벨 훅 구현: `infra/litellm/history_compaction.py` (`HistoryCompactor.async_pre_call_deployment_hook`). 이 훅은 요청이 배포로 가기 직전 `kwargs["messages"]`를 위 규칙대로 다시 쓴다.
- **현재 상태: 활성(기본 on).** 게이트웨이 훅이 등록돼 있고 모듈 기본값은 `enabled=True`, `max_messages=16`, `summary_chars=240`이다. Stage 2 ID5에서 22메시지 툴콜 fixture로 검증했다: ON8은 입력 토큰 **−39.2%**(559→340), tool_calls **18/18**, 품질 **10/10 ×3** (`docs/research/2026-12-bottleneck/H-stage2-compaction.md`). 8은 기본값으로 채택하지 않고 파일럿 후보로 둔다.
- 훅을 켜지 않는 동안에도, 클라이언트(에이전트) 쪽에서 같은 규칙으로 이력을 접어 보낸다.

---

## 3. 금지 패턴

### 3.1 `maxLength` 가 붙은 스키마 (금지)

`response_format.json_schema` 의 문자열 필드에 `maxLength` 를 넣지 않는다. 이 환경에서 `maxLength` 는 디코더를 사실상 "정확히 그 길이까지 채우는" 방향으로 몰아 완료 지연을 크게 만든다.

| 조건 | complete p50 | complete p95 | 경로 |
|---|---|---|---|
| direct vLLM, `with_maxlen` | 7,251 ms | 9,140 ms | `.opencode/state/engine3/e45/result.json` `combos.a.metrics` |
| direct vLLM, `without_maxlen` | 805 ms | 1,219 ms | 同上 `combos.b.metrics` |
| gateway, `with_maxlen` | 7,150 ms | 7,837 ms | 同上 `combos.c.metrics` |
| gateway, `without_maxlen` | 688 ms | 769 ms | 同上 `combos.d.metrics` |

→ `maxLength` 제거만으로 완료 지연이 약 **9~10배** 줄었다(direct p50 7,251→805 ms, gateway p50 7,150→688 ms).

대신 길이를 제한해야 하면:
- 출력 상한은 `max_tokens` 로 건다(디코더 종료 조건).
- 내용 길이는 프롬프트로 지시한다("2문장 이내").
- 스키마에는 `type: string` 만 두고 `maxLength`·`pattern` 같은 길이 구속을 넣지 않는다.

### 3.2 그 밖의 금지

1. **고정부 앞의 가변 값**: 시스템 프롬프트보다 앞(또는 안)에 nonce·타임스탬프·세션 ID를 두지 않는다(§1-3 위반).
2. **고정부 재작성**: 요청마다 시스템 프롬프트를 재생성·재정렬하지 않는다. 템플릿을 고정한다.
3. **무제한 이력**: 이력 상한 없이 전체 대화를 매번 붙이지 않는다(§2 위반).
4. **strict 스키마에 마크다운 펜스**: `strict: true` JSON 스키마 경로에서 응답을 ```json … ``` 로 감싸도록 지시하지 않는다(파싱 실패 원인).
5. **스키마에 불필요한 필드**: `additionalProperties: false` + `required` 최소화. 쓰지 않는 필드를 스키마에 두면 출력 토큰만 늘어난다.

---

## 4. 체크리스트 (요청 보내기 전)

- [ ] 시스템 프롬프트가 이번 요청에서 이전 요청과 바이트 단위로 같은가?
- [ ] 가변 값(nonce/시각/ID)이 사용자 메시지 **꼬리**에 있는가?
- [ ] 이력이 N개(기본 **16**, 짧은 작업은 8) 이하로 유지되고, 초과분은 요약/절단됐는가? — 운영 기본값은 **16**이다. **8은 파일럿 후보**로, Stage 2 ID5(22메시지 툴콜 fixture)에서 입력 토큰 −39.2%(559→340)·tool_calls 18/18·품질 10/10 ×3을 보였지만 기본값으로 채택하지 않았다(`docs/research/2026-12-bottleneck/H-stage2-compaction.md`).
- [ ] `response_format` 스키마에 `maxLength`(또는 길이 구속)가 없는가?
- [ ] 출력 상한은 `max_tokens` 로만 걸었는가?

## 5. 참고

- `docs/CANON.md` — L-12(prefix cache TTFT), L-01·L-07(콜드 스타트), L-04(길이 비례 지연).
- `docs/litellm-concurrency.md` — 게이트웨이 동시성/재시도 정책.
- `.opencode/state/p1/r4/hook_feasibility.md` — 게이트웨이 프리훅 지원 판정과 활성화 절차.
- `.opencode/state/p1/r4/variants.json` — 8k/2k 시스템 × 이력 8/4 변형의 p50·p95·TTFT·토큰 측정.

---

## APC/shared prefix 고정 바이트 계약

> 정본 데이터: `docs/research/2026-12-bottleneck/prefix-manifest.json`
> 검사기: `docs/research/2026-12-bottleneck/scripts/check_prefix_contract.py` (`--self-test`)
> 이 절은 **계약**이다. 이 계약은 서버(vLLM/LiteLLM)를 바꾸지 않는다. 클라이언트가 세션마다 **같은 바이트**를 보내야 APC가 적중한다 [B-apc §3.1, §3.3].

### 7.1 고정 순서

요청 프롬프트의 블록 순서를 바꾸지 않는다. 앞 3개가 shared prefix(고정부)이고, 뒤 3개는 고정부 뒤에 붙는 꼬리다.

| # | 블록 | 역할 |
|---|---|---|
| 1 | `system_prompt` | 고정 |
| 2 | `tool_definitions` | 고정 |
| 3 | `fixed_instructions` | 고정 |
| 4 | `history_summary` | 가변 |
| 5 | `recent_messages` | 가변 |
| 6 | `current_user` | 가변 |

`system_prompt → tool_definitions → fixed_instructions → history_summary → recent_messages → current_user` 순서를 고정한다. 블록을 재정렬하면 앞에서부터 일치하는 캐시 구간이 끊긴다 [B-apc §3.1].

### 7.2 정규화 (canonicalization)

고정부 해시는 다음 정규화 바이트에 대해서만 계산한다.

1. **인코딩**: UTF-8, **BOM 없음**.
2. **줄바꿈**: LF(`\n`). CRLF를 쓰지 않는다.
3. **JSON**: compact + key 정렬. 정확히 `json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))` 이고, 그 결과를 UTF-8로 인코딩한다.
4. **trailing whitespace**: 줄 끝·문서 끝에 공백을 두지 않는다.
5. **직렬화 단위**: `[{"block": <id>, "content": <내용>}, ...]` 배열. **배열 순서가 곧 7.1의 계약 순서**다. 각 블록의 `content`는 문자열이면 문자열 그대로, 구조면 위 JSON 규칙으로 직렬화한다.

### 7.3 고정부 금지 필드

고정부(`system_prompt`·`tool_definitions`·`fixed_instructions`) 안에 아래 가변 값을 넣지 않는다.

- `session_id`
- `timestamp`
- `nonce`
- `request_id`
- `model_name`

이 값들은 고정부 밖, 즉 `current_user` 꼬리에만 둔다. 하나라도 고정부에 들어가면 바이트가 요청마다 달라져 shared prefix가 깨진다.

### 7.4 prefix_version 과 블록별 SHA-256

`prefix_version = "apc-shared-prefix-v1"`. 아래 SHA-256은 7.2 정규화 바이트 기준이며 `prefix-manifest.json`에 고정한다.

| 블록 | SHA-256 |
|---|---|
| `system_prompt` | `43857e6ee76a06cf16e87ec5fe6314f15a44468e19a50feb37b5d1013affb44f` |
| `tool_definitions` | `e9cdb7add4512ce4a1c073473bf0685b3b2d0e84429e1bac7d0615b730da63c0` |
| `fixed_instructions` | `b6a5f7bef78401f5783edc7823b7f68b16bb1ac50ca474642ae274cccb99cf54` |
| `history_summary` | `b84a16d3e8b04498aa2171dfb09a3a4498b3b8a390e2046a0dd8e5c45215cedd` |
| `recent_messages` | `84c18f27ae02fbd3d8637404b7fdc3737342c1ed44fed82c3d26636499a269c6` |
| `current_user` | `a57401344fc3ca45f6900789d7bdacd7f2a7a1870b490088b4d49af8cade85a7` |

shared prefix(고정부 3블록 합성) 해시:

`fixed_region_sha256 = 8dcf37ef4a1aa238daaa31f539dbecee753e0c30ccafa534580cf3235d394846`

### 7.5 무효화 트리거 (invalidation)

다음 중 하나가 발생하면 새 prefix로 취급하고 `prefix_version`을 올린 뒤 캐시 적중을 다시 측정한다.

1. `prefix_version` 범프.
2. `system_prompt`·`tool_definitions`·`fixed_instructions` 중 한 바이트라도 변경.
3. 블록 순서 또는 블록 구분자 변경.
4. 정규화 규칙 변경(인코딩·줄바꿈·JSON separator·key 정렬).
5. 고정부에 금지 필드 추가/삭제.
6. 모델 또는 토크나이저 교체(같은 바이트라도 토큰 ID가 달라짐).

### 7.6 Stage 2 지표

계약 준수 여부는 아래 지표로 판정한다.

- **캐시**: `vllm:prefix_cache_hits` / `vllm:prefix_cache_queries` — 적중률이 아니라 **hits 절대 증가**를 본다.
- **지연**: TTFT p95.
- **용량**: `vllm:kv_cache_usage_perc` — KV 사용률.

`queries`는 전체 프롬프트 토큰을 세고 `hits`는 full block과 `request.num_tokens - 1` 상한을 받으므로 적중률은 구조적으로 100%에 닿지 않는다. 적중률만으로 "APC가 안 된다"고 판정하지 않고 hits 증가와 TTFT p95를 함께 본다 [B-apc §3.5].

### 7.7 worked example

**입력(고정부 3블록)**

```json
[
  {"block": "system_prompt", "content": "You are a coding assistant. Answer concisely."},
  {"block": "tool_definitions", "content": [{"name": "read_file", "description": "Read a file from disk", "parameters": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}}]},
  {"block": "fixed_instructions", "content": "Do not invent facts. Cite file paths and line numbers."}
]
```

**정규화 바이트(compact, 정렬된 key, LF)**

```text
[{"block":"system_prompt","content":"You are a coding assistant. Answer concisely."},{"block":"tool_definitions","content":[{"description":"Read a file from disk","name":"read_file","parameters":{"properties":{"path":{"type":"string"}},"required":["path"],"type":"object"}}]},{"block":"fixed_instructions","content":"Do not invent facts. Cite file paths and line numbers."}]
```

**SHA-256**

`8dcf37ef4a1aa238daaa31f539dbecee753e0c30ccafa534580cf3235d394846`

검사기는 같은 입력에서 이 해시를 재계산해 `worked_example.sha256`과 비교한다. 금지 필드(`session_id` 등)를 주입하면 해시가 달라지는 것을 음성 케이스로 확인한다.

