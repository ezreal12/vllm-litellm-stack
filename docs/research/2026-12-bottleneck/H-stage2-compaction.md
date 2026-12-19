# H — Stage 2 / ID5 · history compaction on/off + 16 vs 8 (22-message tool-call fixture)

- run: `run_inst_af82cb368efc40538611_64`
- task: `w3` · wave 3 · profile write
- 작성일: 2026-12-03
- git HEAD: `f04d2acd3fa3bf2e989a9663f6c40e72d4266ec4` (수정은 working tree, 미커밋)
- 수정 파일: `infra/litellm/history_compaction.py`
  - `module_sha256` = `db5835744115892f52f468bd83f3bdf0fae044fc4433bb02c916b893921d83af` (3개 매트릭스 JSON의 `config_container.module_sha256`과 동일)
  - BEFORE_FIX(git HEAD 원본) = `f210c4d912308b0ea06721e9f0cd7c261a35a6969271e2a4d1977e067826d363`
- `config.yaml` 은 **변경하지 않음**(`git diff --quiet -- infra/litellm/config.yaml` → 무변경). 콜백은 이미 등록돼 있었다.
- 판정 권한: 이 문서의 PASS/FAIL은 **작업자 초안**이다. 최종 PASS/FAIL/BLOCKED는 Verifier-Team-Member가 아래 원자료 JSON을 직접 읽고 판정한다. 작업자 자기보고는 증거가 아니다.

## 0. 요약

- compaction on/off·16/8 3개 설정을 각 3회 측정했다(22메시지 fixture + 기존 13 아이템 중 툴콜 6·멀티턴 4, needle 3은 BLOCKED).
- **핵심 결함 발견·수정**: `_flatten`/`_summarize`가 assistant `tool_calls`의 `content=None`을 빈 문자열로 처리해 **오래된 툴콜 name+arguments를 요약에서 통째로 버렸다**. 22메시지 fixture의 canary `ALPHA-7`(최초 툴콜 인자에만 존재)로 재현했고, 요약기가 툴콜을 렌더하도록 고친 뒤 단위·E2E 모두 통과했다(§3).
- **prompt_tokens**(vLLM `usage` 기준, chars/4 아님):

  | 설정 | fixture 22msg | 툴콜 6 | 멀티턴 4 |
  |---|---:|---:|---:|
  | OFF | 559 | 809.0 | 598.2 |
  | ON · MAX=16 | 528 (−5.6%) | 778.0 (−3.8%) | 463.2 (−22.6%) |
  | ON · MAX=8 | **340 (−39.2%)** | **590.0 (−27.1%)** | **275.2 (−54.0%)** |

- **품질**: 3개 설정 모두 툴콜 `6/6`, 멀티턴 `4/4` (3회 반복 전부), fixture canary `3/3` (수정 후). 즉 이 범위에서는 on/off·16/8 품질 회귀가 관측되지 않았다.
- **TTFT**: 프롬프트가 작아(340~809 tok) TTFT 차이는 노이즈 수준이다. 첫 반복은 콜드(≈614~826 ms), warm p95는 42~75 ms. **TTFT는 이 실험의 판별 지표로 쓰지 않는다**(§5 한계).
- **권고**: 운영 기본값은 **16 유지**(현 기본값, 승인 없이 변경 금지). 8은 토큰 절감이 크지만(−39% vs −5.6%) verbatim 윈도가 8메시지로 줄어 장기 실제 세션 품질은 미검증이다. 비용이 병목이면 8을 플래그 뒤 파일럿으로만 검토.
- **복구**: `docker compose ps` vllm healthy / litellm·prometheus Up, `phase2_check.py` **10/10 PASS (exit 0)**. 운영 기본값·config.yaml·compose 불변.

## 1. 실험 설계

### 1-1. 왜 22메시지 fixture + 13 아이템인가

`HISTORY_MAX_MESSAGES`는 "system을 제외한 body 메시지 수 > 임계"일 때만 발동한다. 기존 하네스 아이템은 짧아서(툴콜 2, 멀티턴 6메시지) 16/8에서 **단독으로는 절대 발동하지 않는다**. 그래서:

- **A. 22메시지 fixture**(`fixture_22msg.json`, system 1 + body 20 + final user 1 = 22): compaction 발동 + tool_calls 보존을 정면으로 측정.
- **B. 기존 13 아이템**: 툴콜 6·멀티턴 4는 fixture의 20메시지 history body를 앞에 붙여(총 body 21/25) 16·8에서 실제 compaction이 발동하게 했다. 각 아이템의 마지막 지시는 verbatim 윈도(최근 16/8)에 남는다. needle 3은 32k 초과라 prefix 불가(§6).
- canary: fixture의 `ALPHA-7`은 **최초 assistant `tool_calls` 인자에만** 존재하도록 사용자 텍스트에서 제거했다(오염 방지). 최근 윈도(16/8)에도 없다. 따라서 요약기가 툴콜을 보존해야만 회수된다.

### 1-2. 측정 방법

- 모든 요청: LiteLLM `127.0.0.1:14000` 경유, `temperature=0`, `n=1`, `stream=true`, `stream_options.include_usage=true`.
- **prompt_tokens**: 스트림 마지막 usage 청크의 `prompt_tokens`(vLLM이 실제 처리한 토큰 = compaction 적용 후). chars/4 추정 아님.
- **TTFT**: 요청 시작 ~ 첫 `delta.content` 도착(라이브 측정). p50/p95는 nearest-rank.
- **tool_calls**: 툴콜 6문항 `name`+`arguments` 엄격 일치(기존 채점기) + fixture canary(툴콜 인자 회수). 6/6·3/3이 상한.
- **quality**: 툴콜 6 + 멀티턴 4 = 측정 가능 10문항/회차. needle 3은 BLOCKED.
- 3개 설정 × 3회 반복 = 설정당 툴콜 18·멀티턴 12·fixture 3요청 + needle 3(첫 회차만).
- 컨테이너 환경은 compose override로 설정하고, `up --no-start --force-recreate --no-deps` → `docker cp history_compaction.py` → `docker start` 순서로 **crash-loop 없이** 적용했다. 각 설정의 실제 env·module sha는 매트릭스 JSON `config_container`에 기록됐다.

## 2. 도구 결함과 수정 (tool_calls)

### 2-1. 결함

원본(`history_compaction.py`, BEFORE_FIX)의 `_flatten(content)`는 `content`만 본다. assistant 툴콜 메시지는 `content=None`이고 name/arguments가 `tool_calls`에 있으므로:

- `_summarize`가 assistant 툴콜 메시지를 `if not text: continue`로 **건너뛴다** → 툴콜 이름·인자가 요약에서 사라진다.
- 추가로 요약 절단이 `joined[-summary_chars:]`(tail-only)여서, 임계가 작을수록 가장 이른 툴콜이 잘린다.

### 2-2. 수정

`infra/litellm/history_compaction.py`:

- `_render_tool_calls()`: `tool_calls`를 `name(arguments)`로 렌더(인자 160자 상한).
- `_render_message()`: `content` + `tool_call ...`을 합쳐 요약 한 줄 생성 → `role`·`content`·툴콜 출처를 모두 보존.
- `_summarize()`: 렌더된 메시지로 조립하고, 절단을 **head+tail**로 바꿔 가장 이른 툴콜이 tail-only 절단으로 사라지지 않게 함. 토큰 추정도 렌더 기준으로.
- fail-safe(오류 시 `None` 반환)·env knob·로그 형식은 유지.

### 2-3. 증거 (수정 전 → 후)

단위 테스트(`unit_toolcall_preserve.py`, 실제 repo 모듈 직접 호출, 22메시지 fixture):

| 모듈 | MAX=16 canary/name | MAX=8 canary/name | pass |
|---|---|---|---|
| BEFORE_FIX | False / False | False / False | **FAIL** |
| 수정 후 | True / True | True / True | **PASS** |

- BEFORE_FIX: `unit_toolcall_preserve_BEFORE_FIX.json`
- 수정 후: `unit_toolcall_preserve.json`

E2E canary(`canary_once.py`, 동일 fixture, 현재 컨테이너 MAX=8, 수정 전/후 모듈만 교체):

| 시점 | status | prompt_tokens | 응답 | canary |
|---|---:|---:|---|---|
| BEFORE_FIX | 200 | 347 | `{"order_id": 1001}` | **False** |
| 수정 후 | 200 | 340 | `ALPHA-7` | **True** |

- 원자료: `canary_before_fix.json`, `canary_after_fix.json`.
- 해석: 수정 전에는 최초 툴콜(`get_order(order_id=1000, note=ALPHA-7)`)이 요약에서 사라져 모델이 다른 주문(1001)을 답했다. 수정 후에는 요약의 `assistant: tool_call get_order({"order_id": 1000, "note": "ALPHA-7"})`에서 canary를 회수했다. → **tool_calls 손실은 수정으로 해결됨**.

## 3. 결과 — on/off 표

원자료: `matrix_off.json`, `matrix_on16.json`, `matrix_on8.json`, 집계 `summary.json`.
모든 수치는 3회 반복. `config_container`는 각 파일에 기록.

### 3-1. prompt_tokens (vLLM usage)

| 축 | OFF | ON·16 | ON·8 | OFF→16 | OFF→8 |
|---|---:|---:|---:|---:|---:|
| fixture 22msg | 559 | 528 | 340 | −5.6% | **−39.2%** |
| 툴콜 6 (prefix 포함) | 809.0 | 778.0 | 590.0 | −3.8% | **−27.1%** |
| 멀티턴 4 (prefix 포함) | 598.2 | 463.2 | 275.2 | −22.6% | **−54.0%** |

### 3-2. 품질 / tool_calls

| 설정 | fixture canary | 툴콜 (3회) | 멀티턴 (3회) | 측정가능 품질 |
|---|---|---:|---:|---:|
| OFF | 3/3 | 6/6, 6/6, 6/6 | 4/4, 4/4, 4/4 | 10/10 ×3 |
| ON·16 | 3/3 | 6/6, 6/6, 6/6 | 4/4, 4/4, 4/4 | 10/10 ×3 |
| ON·8 | 3/3 | 6/6, 6/6, 6/6 | 4/4, 4/4, 4/4 | 10/10 ×3 |

- `tool_calls` 지표 = 툴콜 6문항 name+arguments 엄격 일치 + fixture canary. **전 설정 상한 유지**.

### 3-3. TTFT (참고용, 소형 프롬프트)

| 축 | OFF p50 / p95(all) / p95(warm) | ON·16 | ON·8 |
|---|---|---|---|
| fixture (3회) | 75.96 / 825.75 / 75.96 ms | 44.98 / 615.0 / 44.98 ms | 42.93 / 614.68 / 42.93 ms |
| 툴콜 (18회) | — / 280.6 / 63.17 ms | — / 264.58 / 57.33 ms | — / 194.72 / 65.33 ms |
| 멀티턴 (12회) | — / 231.58 / 70.33 ms | — / 189.34 / 70.16 ms | — / 126.23 / 63.25 ms |

- `p95(all)`은 첫 반복의 콜드(클럭/prefix 캐시) 값(≈615~826 ms)을 포함한다. warm p95는 42~75 ms로 설정 간 차이가 노이즈 범위다. **프롬프트가 작아 TTFT로 on/off를 판별하지 않는다.** 토큰 절감이 실제 이득이며, 긴 프롬프트에서 TTFT 이득이 커진다는 것은 이 실험에서 **미측정**이다.

## 4. 16 vs 8 권고

- **운영 기본값: 16 유지(변경 없음).** 근거: (a) 16은 현재 기본값이고, (b) 이 실험의 8의 추가 절감은 22메시지에서 −5.6%→−39.2%, 멀티턴에서 −22.6%→−54.0%로 크지만, **verbatim 윈도가 8메시지로 줄어** 최근 툴 결과·지시를 더 많이 요약에 의존한다. (c) 30메시지 초과 장기 실제 에이전트 세션, 최근 툴 결과 추론, 다단 툴체인은 **미검증**이다.
- **8은 후보**: 토큰 비용이 병목이면 `HISTORY_MAX_MESSAGES=8`을 기본값으로 바꾸지 말고 플래그/파일럿으로 실제 세션에 적용해 장기 품질을 먼저 측정한다. 이번 수정으로 8에서도 tool_calls 보존은 확보됐다(§2).
- **금지**: 사용자 승인 없이 model/util/KV dtype/slots/batch/compaction 기본값을 영구 변경하지 않는다. 이번 작업은 기본값을 바꾸지 않았다(§7).

## 5. 한계 / 미측정

- **TTFT 효과 미측정(긴 프롬프트)**: 측정 프롬프트가 340~809 tok로 작아 TTFT 차이가 노이즈에 묻혔다. compaction의 TTFT 이득은 수천~수만 토큰 history에서 커지며, 그 조건은 이번에 재지 않았다.
- **장기 세션 미검증**: 22메시지/단발 13아이템만 측정. 30+ 메시지, 다턴 툴체인, 최근 툴 결과 의존 과제는 미측정.
- **needle 3문항: BLOCKED/미측정** (§6).
- **비용/처리량(tok/s)·KV·VRAM**: 이번 축이 아니며 미측정.
- **단일 모델/단일 GPU**: `Qwen2.5-7B-Instruct-AWQ`, RTX 5060 Ti 16GB. 다른 모델·하드웨어로 일반화하지 않는다.
- 요약 `summary_chars=240` 고정. 다른 요약 예산은 미측정.

## 6. needle 3문항 BLOCKED (숨기지 않음)

- 기존 `items_needle.json`의 프롬프트는 cl100k proxy 약 **33,174~33,177 토큰**(`needle_lengths.json`)이고, 실제 서빙 요청은 **33,192 input tokens**로 측정됐다.
- vLLM 서빙 `max_model_len = 32768` → `litellm.ContextWindowExceededError ... maximum context length is 32768 tokens. However, your request has 33192 input tokens` → **HTTP 400**. 전 설정 3/3 실패(`matrix_*.json`의 `needle.status_counts = {"400":3}`).
- 따라서 needle 품질은 **BLOCKED/미측정**이다. 또한 needle은 단일 user 메시지라 애초에 16/8 compaction이 발동하지 않으므로 compaction 효과 축도 아니다. (원 아이템을 임의로 줄여 통과시키지 않았다 — 다른 시험이 되기 때문.)

## 7. 복구·서버 상태 (측정 후)

- 원복 절차: base `docker-compose.yml`로 `up --no-start --force-recreate --no-deps litellm` → `docker cp infra/litellm/history_compaction.py local-llm-litellm:/app/history_compaction.py` → `docker start`. `config.yaml`·`docker-compose.yml`·`.env` 무변경.
- 복구 후 확인(원자료: `compose_ps_restore.json`, `phase2_check_restore.log`):

  | 항목 | 결과 |
  |---|---|
  | `docker compose ps` | vllm `running (healthy)`, litellm `running`, prometheus `running` |
  | 컨테이너 env `HISTORY_*` | **unset** → 모듈 기본값 `enabled=True, max_messages=16, summary_chars=240` |
  | `/app/history_compaction.py` sha256 | `db5835…3af` = repo 수정본과 일치 |
  | `infra/litellm/config.yaml` | HEAD 대비 **무변경** |
  | `python infra/scripts/phase2_check.py` | **RESULT: OK (10 pass, 0 fail, 0 skip), exit 0** |

- P09(5동시) PASS, P10 `memory.used=15919 MiB` ≤ 16000. (문서 작성 중 두 번 실행 모두 10/10.)

## 8. 적용/미변경 플래그

- 실험 중 **일시 변경**(compose override, 이후 원복):
  - `HISTORY_COMPACTION_ENABLED`: `0`(OFF) / `1`(ON)
  - `HISTORY_MAX_MESSAGES`: `16` / `8`
  - `HISTORY_SUMMARY_CHARS`: `240` 고정
- **변경하지 않음**: model(`Qwen/Qwen2.5-7B-Instruct-AWQ`), `--gpu-memory-utilization`, KV dtype(기본 bf16), `--max-num-seqs`, `--max-num-batched-tokens`, `--max-model-len`(32768), `config.yaml`, `docker-compose.yml`, `.env`.
- **하지 않음**: 커밋·푸시·강제 리셋·볼륨 삭제. `infra/.env`·API 키 읽기/출력 없음(키는 스크립트가 환경/`infra/.env`에서 프로세스 내로만 로드, 마스킹·미출력; `key_present`만 기록).

## 9. 원자료·재현

디렉토리: `docs/research/2026-12-bottleneck/data/stage2/compaction/`

| 파일 | 내용 |
|---|---|
| `probe.json`, `probe_comp.py` | usage/스트림 usage/22msg 발동/needle fit 진단 |
| `fixture_22msg.json` | 22메시지 fixture(canary `ALPHA-7`는 최초 툴콜 인자에만) |
| `unit_toolcall_preserve.py` | 요약기 단위 테스트(`--module`, `--out`) |
| `unit_toolcall_preserve_BEFORE_FIX.json` | 수정 전: 16/8 canary·name 소실(FAIL) |
| `unit_toolcall_preserve.json` | 수정 후: 16/8 보존(PASS) |
| `history_compaction_BEFORE_FIX.py` | git HEAD 원본 모듈(비교용) |
| `canary_once.py` | E2E canary 1회 |
| `canary_before_fix.json` / `canary_after_fix.json` | E2E 손실/복구 증거 |
| `run_matrix.py` | 3설정 매트릭스 러너(stdlib) |
| `matrix_off.json` / `matrix_on16.json` / `matrix_on8.json` | 설정별 원자료 |
| `summarize.py` / `summary.json` | 3설정 집계 |
| `override_off.yml` / `override_on16.yml` / `override_on8.yml` / `override_template.yml` | compose env override(원복 후 미사용) |
| `compose_ps_restore.json` / `phase2_check_restore.log` | 복구 후 서버 상태 |
| `_probe.py` | 초기 draft(미사용, `probe_comp.py`로 대체) |

주요 `script_sha256`(원자료 JSON에도 기록):

| 파일 | sha256 |
|---|---|
| `infra/litellm/history_compaction.py` | `db5835744115892f52f468bd83f3bdf0fae044fc4433bb02c916b893921d83af` |
| `run_matrix.py` | `94e7adeca55c9ade1f60007999905c55b762598670d21178e86d3de670f5444e` |
| `unit_toolcall_preserve.py` | `b9cecd0caedffcaa96b20f91ddcc5497d9fa5d308daf11fcf434936ebc46988b` |
| `canary_once.py` | `2bef00ddd72262b2b1ed64a13deedb75e22e6ea1c0f66b42c284b1be7b5b29f7` |
| `fixture_22msg.json` | `dceb992c6e800b4719b2fdd69bd835f825710f449e18263d4936f1f76f6e1f1b` |
| `history_compaction_BEFORE_FIX.py` | `f210c4d912308b0ea06721e9f0cd7c261a35a6969271e2a4d1977e067826d363` |

재현:

```bat
rem (1) 설정 적용 (예: ON8)
cd infra
docker compose -f docker-compose.yml -f ..\docs\research\2026-12-bottleneck\data\stage2\compaction\override_on8.yml up --no-start --force-recreate --no-deps litellm
docker cp ..\infra\litellm\history_compaction.py local-llm-litellm:/app/history_compaction.py
docker start local-llm-litellm

rem (2) 측정
python docs\research\2026-12-bottleneck\data\stage2\compaction\run_matrix.py --setting on8 --repeats 3 --out docs\research\2026-12-bottleneck\data\stage2\compaction\matrix_on8.json

rem (3) 원복 (base compose + docker cp + start) 후
python infra\scripts\phase2_check.py
```

## 10. 판정 권한

- 위 PASS/FAIL은 작업자 초안이다. Verifier-Team-Member는 `matrix_off.json`/`matrix_on16.json`/`matrix_on8.json`의 `aggregate`, `unit_toolcall_preserve*.json`, `canary_*.json`, `config_container`, `phase2_check_restore.log`, `compose_ps_restore.json`을 직접 읽고 독립 판정한다.
- 특히 확인: (a) 3개 설정의 prompt_tokens·품질·canary, (b) BEFORE_FIX vs 수정 후 tool_calls 보존, (c) needle 400 BLOCKED의 정당성, (d) 복구 후 10/10·health, (e) 운영 기본값 미변경.
