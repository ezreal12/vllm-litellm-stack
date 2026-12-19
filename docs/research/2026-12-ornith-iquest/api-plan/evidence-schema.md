# 원자료 스키마 — command.json / metrics.json / vllm.log / nvidia-smi.csv

- 작성: 2026-12-04 (task w5, wave 1, profile write)
- 범위: Ornith/IQuest 실험의 run 단위 원자료 계약. `experiment-plan.md`의 셀 ID와 `gpu-queue.md`의 직렬 큐 전이를 그대로 받는다.
- 원칙: **한 run = 한 디렉토리**, 필수 4파일, append-only, 비밀값 없음, 단위 명시, 검증 가능.
- 표기: `[파일:줄]`=저장소 문서, `[CMD]`=이 턴의 명령 출력, `미확인`=근거 없음.

---

## 1. 디렉토리 레이아웃

```text
.opencode/state/ornith-iquest/w5/
  queue/
    queue.lock
    ledger.csv
  compose/
    exp-<run_id>.yml
  runs/
    <run_id>/
      <cell_id>/
        r1/
          command.json          # 필수
          metrics.json          # 필수
          vllm.log              # 필수
          nvidia-smi.csv        # 필수
          stream.jsonl          # 선택
          prometheus.json       # 선택
          stdout.txt            # 선택
          stderr.txt            # 선택
          checksums.sha256      # 권장
        r2/
        r3/
```

- `run_id`: `run_inst_<...>` (부모가 준 값). 캠페인 전체를 식별한다.
- `cell_id`: `m0-awq-c32-n5`처럼 **반복 번호를 제외**한 셀 ID. 반복은 `r1/r2/r3` 디렉토리로 구분한다.
- 같은 셀을 재시도하면 `r4`가 아니라 `attempt2/r1`처럼 **새 attempt 디렉토리**를 만든다. 기존 파일을 덮어쓰지 않는다.

---

## 2. `command.json`

실행 조건을 재구성할 수 있어야 한다. **명령 문자열에 비밀값을 넣지 않는다.**

| 필드 | 타입 | 필수 | 단위/형식 | 설명 |
|---|---|---:|---|---|
| `schema_version` | string | Y | `"1.0"` | 스키마 버전 |
| `run_id` | string | Y | | 캠페인 run ID |
| `cell_id` | string | Y | | 셀 ID |
| `attempt` | integer | Y | ≥1 | 재시도 회차 |
| `rep` | integer | Y | 1..3 | 반복 번호 |
| `model_id` | string | Y | HF ID | 예: `IQuestLab/IQuest-Coder-V1-7B-Instruct` |
| `model_revision` | string | Y | commit hash | HF revision. 미확인이면 `"unknown"` |
| `quant` | string | Y | `bf16|fp8|awq|gptq|gguf` | 양자화 |
| `engine` | string | Y | `"vllm"` | |
| `engine_version` | string | Y | | 예: `0.11.0` `[CMD]` |
| `image` | string | Y | | `vllm/vllm-openai:v0.11.0` |
| `image_digest` | string | N | `sha256:...` | `docker inspect` |
| `parser` | string | Y | | `hermes|qwen3_xml|qwen3_coder|...` |
| `reasoning_parser` | string\|null | Y | | Ornith=`qwen3`, IQuest Instruct=`null` |
| `chat_template` | string\|null | N | path/name | |
| `served_model_name` | string | Y | | |
| `max_model_len` | integer | Y | tokens | 8192/15360/32768 |
| `max_num_seqs` | integer | Y | | 1..5 |
| `gpu_memory_utilization` | number | Y | 0..1 | 0.90 |
| `gpu` | object | Y | | `name`, `memory_total_mib`, `driver`, `compute_cap` |
| `argv` | array[string] | Y | | 비밀값 제거된 인자 |
| `cwd` | string | Y | | 저장소 루트 |
| `started_at` | string | Y | ISO8601 UTC | |
| `ended_at` | string | Y | ISO8601 UTC | |
| `exit_code` | integer | Y | | 0/비0 |
| `git_commit` | string | Y | short SHA | `[CMD]` 예: `0dfe6b9` |
| `compose_file` | string | Y | path | 임시 compose 경로 |
| `compose_sha256` | string | Y | hex | |
| `prod_compose_sha256` | string | Y | hex | `infra/docker-compose.yml` 해시(불변 확인) |
| `env_keys` | array[string] | N | | **이름만**. 값은 절대 기록하지 않음 |
| `notes` | string | N | | 사유 코드 등 |

예:

```json
{
  "schema_version": "1.0",
  "run_id": "run_inst_af82cb368efc40538611_65",
  "cell_id": "m2-awq-c32-n5",
  "attempt": 1,
  "rep": 1,
  "model_id": "IQuestLab/IQuest-Coder-V1-7B-Instruct",
  "model_revision": "unknown",
  "quant": "awq",
  "engine": "vllm",
  "engine_version": "0.11.0",
  "image": "vllm/vllm-openai:v0.11.0",
  "image_digest": "sha256:...",
  "parser": "qwen3_coder",
  "reasoning_parser": null,
  "served_model_name": "IQuest-Coder-V1-7B-Instruct",
  "max_model_len": 32768,
  "max_num_seqs": 5,
  "gpu_memory_utilization": 0.90,
  "gpu": {"name": "NVIDIA GeForce RTX 5060 Ti", "memory_total_mib": 16311, "driver": "610.88", "compute_cap": "12.0"},
  "argv": ["--model", "IQuestLab/IQuest-Coder-V1-7B-Instruct", "--max-model-len", "32768", "--max-num-seqs", "5"],
  "cwd": "C:/Users/<user>/Desktop/work/<workspace>",
  "started_at": "2026-12-04T05:36:19Z",
  "ended_at": "2026-12-04T05:41:02Z",
  "exit_code": 0,
  "git_commit": "0dfe6b9",
  "compose_file": ".opencode/state/ornith-iquest/w5/compose/exp-run_inst_....yml",
  "compose_sha256": "...",
  "prod_compose_sha256": "...",
  "env_keys": ["EXP_MODEL", "EXP_SERVED", "EXP_PARSER"],
  "notes": ""
}
```

**금지:** `Authorization`, `VLLM_API_KEY`, `LITELLM_MASTER_KEY`, `.env` 내용, 전체 환경변수 dump.

---

## 3. `metrics.json`

### 3.1 최상위

| 필드 | 타입 | 필수 | 설명 |
|---|---|---:|---|
| `schema_version` | string | Y | `"1.0"` |
| `run_id` | string | Y | |
| `cell_id` | string | Y | |
| `rep` | integer | Y | 1..3 |
| `streams` | integer | Y | 동시성 1..5 |
| `context_tokens` | integer | Y | 8192/15360/32768 |
| `max_tokens` | integer | Y | 1024 |
| `success` | integer | Y | 200 + choices |
| `failed` | integer | Y | |
| `requests` | array[object] | Y | 요청별 |
| `summary` | object | Y | 집계 |
| `tool` | object\|null | N | tool 셀 |
| `abort` | object\|null | N | `code`, `reason` |
| `started_at` | string | Y | ISO8601 UTC |
| `ended_at` | string | Y | ISO8601 UTC |

### 3.2 `requests[]`

| 필드 | 타입 | 필수 | 단위 | 설명 |
|---|---|---:|---|---|
| `index` | integer | Y | | 0..streams-1 |
| `ok` | boolean | Y | | |
| `status` | integer | Y | HTTP | |
| `error` | string\|null | Y | | |
| `prompt_tokens` | integer\|null | N | tokens | |
| `output_tokens` | integer\|null | N | tokens | |
| `ttft_ms` | number\|null | Y | ms | 요청 시작→첫 토큰 |
| `e2e_ms` | number\|null | Y | ms | 요청 시작→마지막 토큰 |
| `itl_ms` | array[number] | N | ms | 연속 토큰 간격 |
| `tok_per_s` | number\|null | Y | tok/s | TTFT 포함 |
| `finish_reason` | string\|null | Y | | `stop|length|tool_calls` |
| `tool_calls_count` | integer | Y | | 0 이상 |
| `tool_args_valid` | boolean\|null | N | | tool 셀 |
| `stream_chunks` | integer\|null | N | | |
| `first_token_at` | string\|null | N | ISO8601 | |
| `last_token_at` | string\|null | N | ISO8601 | |

### 3.3 `summary`

| 필드 | 타입 | 단위 | 필수 |
|---|---|---:|---|
| `success_rate` | number | 0..1 | Y |
| `ttft_ms_p50` | number\|null | ms | Y |
| `ttft_ms_p95` | number\|null | ms | Y |
| `ttft_ms_min` | number\|null | ms | Y |
| `ttft_ms_max` | number\|null | ms | Y |
| `itl_ms_p50` | number\|null | ms | Y |
| `itl_ms_p95` | number\|null | ms | Y |
| `tok_per_s_stream_min` | number\|null | tok/s | Y |
| `tok_per_s_stream_max` | number\|null | tok/s | Y |
| `tok_per_s_total` | number\|null | tok/s | Y |
| `queue_ms_p50/p95` | number\|null | ms | N |
| `prefill_ms_p50/p95` | number\|null | ms | N |
| `decode_ms_p50/p95` | number\|null | ms | N |
| `vram_free_min_mib` | integer\|null | MiB | Y |
| `vram_free_after_mib` | integer\|null | MiB | Y |
| `vram_used_peak_mib` | integer\|null | MiB | Y |
| `kv_cache_usage_peak` | number\|null | 0..1 | Y |
| `preempt_count` | integer | 회 | Y |
| `prefix_cache_queries` | integer\|null | tokens | N |
| `prefix_cache_hits` | integer\|null | tokens | N |
| `finish_reason_counts` | object | | Y |
| `http_5xx` | integer | | Y |
| `connection_errors` | integer | | Y |

### 3.4 `tool`

| 필드 | 타입 | 설명 |
|---|---|---|
| `enabled` | boolean | tool 셀 여부 |
| `tool_choice` | string | `auto|required|none` |
| `tool_calls_total` | integer | 전체 호출 수 |
| `tool_args_valid_total` | integer | 유효 JSON 인자 수 |
| `finish_reason_tool_calls` | integer | `tool_calls` 응답 수 |
| `reasoning_content_present` | boolean\|null | Ornith |
| `parser_errors` | integer | 서버 로그 기준 |

### 3.5 예

```json
{
  "schema_version": "1.0",
  "run_id": "run_inst_af82cb368efc40538611_65",
  "cell_id": "m2-awq-c32-n5",
  "rep": 1,
  "streams": 5,
  "context_tokens": 32768,
  "max_tokens": 1024,
  "success": 5,
  "failed": 0,
  "requests": [
    {
      "index": 0, "ok": true, "status": 200, "error": null,
      "prompt_tokens": 32710, "output_tokens": 1024,
      "ttft_ms": 21450.2, "e2e_ms": 54210.8,
      "itl_ms": [31.2, 29.8, 33.1],
      "tok_per_s": 18.9, "finish_reason": "length",
      "tool_calls_count": 0, "tool_args_valid": null
    }
  ],
  "summary": {
    "success_rate": 1.0,
    "ttft_ms_p50": 21450.2, "ttft_ms_p95": 22310.0,
    "ttft_ms_min": 20900.0, "ttft_ms_max": 22400.0,
    "itl_ms_p50": 31.0, "itl_ms_p95": 34.5,
    "tok_per_s_stream_min": 18.9, "tok_per_s_stream_max": 19.4,
    "tok_per_s_total": 96.2,
    "vram_free_min_mib": 780, "vram_free_after_mib": 1024,
    "vram_used_peak_mib": 15980,
    "kv_cache_usage_peak": 0.83,
    "preempt_count": 0,
    "prefix_cache_queries": 163550, "prefix_cache_hits": 0,
    "finish_reason_counts": {"length": 5},
    "http_5xx": 0, "connection_errors": 0
  },
  "tool": null,
  "abort": null,
  "started_at": "2026-12-04T05:36:19Z",
  "ended_at": "2026-12-04T05:41:02Z"
}
```

> 위 수치는 **형식 예시**이지 측정값이 아니다. 실제 run에서 나온 값으로 대체한다.

---

## 4. `nvidia-smi.csv`

헤더(고정):

```csv
timestamp_utc,index,name,memory_total_mib,memory_used_mib,memory_free_mib,utilization_gpu_pct,temperature_gpu_c,power_draw_w,clocks_sm_mhz,throttle_reasons
```

| 열 | 단위 | 설명 |
|---|---|---|
| `timestamp_utc` | ISO8601 | `nvidia-smi` timestamp |
| `index` | int | GPU index |
| `name` | string | GPU 이름 |
| `memory_total_mib` | MiB | 총량 |
| `memory_used_mib` | MiB | 사용 |
| `memory_free_mib` | MiB | 여유 |
| `utilization_gpu_pct` | % | 0..100 |
| `temperature_gpu_c` | °C | |
| `power_draw_w` | W | |
| `clocks_sm_mhz` | MHz | |
| `throttle_reasons` | string | `Not Active` 등 |

수집 주기: 1Hz. run 시작 전에 헤더를 쓰고, run 종료 후 루프를 멈춘다. `memory_free_mib`의 **최소**와 **종료 후 값**을 `metrics.json`에 넣는다.

---

## 5. `vllm.log`

- `docker logs`의 stdout/stderr를 **가공 없이** 저장한다.
- 최소 포함: 기동 인자, 모델 로드, `GPU KV cache size`, `Maximum concurrency`, health, 요청 오류, preempt, 종료.
- 로그에 `Authorization` 헤더/API key가 있으면 해당 줄을 **삭제하지 말고** `[REDACTED]`로 치환한 뒤, 원본은 접근 제한 디렉토리에 둔다. 이 실험은 API key를 쓰지 않으므로 원칙적으로 없어야 한다.
- `docker logs`는 stderr/stdout을 합친다. 구분이 필요하면 `stdout.txt`/`stderr.txt`를 별도로 남긴다.

---

## 6. 선택 파일

| 파일 | 내용 | 형식 |
|---|---|---|
| `stream.jsonl` | chunk 원문 1줄 1객체 | JSON Lines |
| `prometheus.json` | PromQL 결과 스냅샷 | JSON |
| `stdout.txt` / `stderr.txt` | 클라이언트 출력 | text |
| `checksums.sha256` | 필수 4파일 해시 | `sha256sum` 형식 |

`stream.jsonl` 예:

```json
{"t_ms": 120.4, "index": 0, "delta_content": null, "delta_tool_calls": [{"index": 0, "id": "call_...", "function": {"name": "read_file", "arguments": ""}}], "finish_reason": null}
```

---

## 7. 검증 규칙

run을 `DONE`으로 표시하기 전에 아래를 **기계적으로** 확인한다.

| # | 검사 | 실패 시 |
|---|---|---|
| V1 | 필수 4파일 존재, 크기 >0 | run 무효 |
| V2 | `command.json`/`metrics.json` JSON 파싱 | run 무효 |
| V3 | `schema_version == "1.0"` | run 무효 |
| V4 | `run_id`/`cell_id`/`rep`가 디렉토리와 일치 | run 무효 |
| V5 | `success + failed == streams` | run 무효 |
| V6 | `ttft_ms_p50 <= ttft_ms_p95 <= ttft_ms_max` (null 제외) | 재계산 |
| V7 | `itl_ms_p95 >= itl_ms_p50` | 재계산 |
| V8 | `0 <= kv_cache_usage_peak <= 1` | 재계산 |
| V9 | `memory_free_mib` ≥0, `memory_used_mib` ≤ `memory_total_mib` | 원자료 확인 |
| V10 | `started_at < ended_at` | run 무효 |
| V11 | `vllm.log`에 `GPU KV cache size` 또는 기동 인자 존재 | 로그 재수집 |
| V12 | 비밀값 패턴(`Bearer `, `sk-`, `VLLM_API_KEY=`) 없음 | 즉시 폐기·보고 |
| V13 | `checksums.sha256`이 실제 해시와 일치 | run 무효 |

검증 스크립트는 표준 라이브러리(`json`, `csv`, `hashlib`, `datetime`)만 쓴다.

---

## 8. 불변 조건

1. **덮어쓰기 금지.** 재실행은 새 `attempt` 디렉토리.
2. **원자료 우선.** 요약(`summary.md`)이 원자료와 다르면 원자료가 정본.
3. **단위 명시.** `_ms`, `_mib`, `_pct`, `_tok_per_s` 접미사를 쓴다.
4. **시각은 UTC ISO8601.** 로컬 시간은 `notes`에만.
5. **비밀값 없음.** `env_keys`는 이름만.
6. **프로덕션 파일 해시 기록.** `prod_compose_sha256`으로 불변 확인.
7. **실패도 자산.** `abort.code`(A1~A10)와 원자료를 남긴다.

---

## 9. `summary.md` 최소 형식

```markdown
# <cell_id> r<rep>

- run_id:
- model / quant / parser:
- engine / image:
- context / streams / max_tokens:
- started_at / ended_at:

| 지표 | 값 | 판정 | 근거 |
|---|---:|---|---|
| success | 5/5 | PASS | metrics.json |
| TTFT p95 | ... ms | PASS/FAIL | D01 ≤25,000ms |
| ITL p95 | ... ms | PASS/FAIL | ≤50ms |
| tok/s min | ... | PASS/FAIL | ≥10 |
| VRAM free min | ... MiB | PASS/FAIL | ≥1,024 (hard <512) |
| KV peak | ... | PASS/FAIL | ≤0.85 |
| queue p95 | ... ms | PASS/FAIL/NOISE | ≤200ms |
| preempt | ... | PASS/FAIL | 0 |
| tool_calls | ... | PASS/FAIL | ≥1 (tool 셀) |

- 중단 사유: A? (없으면 `-`)
- 무효 사유: (없으면 `-`)
```

---

## 10. 출처

- `[파일]` `docs/research/2026-12-ornith-iquest/api-plan/experiment-plan.md` §4, §5, §7, §9
- `[파일]` `docs/research/2026-12-ornith-iquest/api-plan/gpu-queue.md` §4, §8
- `[파일]` `docs/research/2026-12-ornith-iquest/api-plan/observability.md` §3, §4, §5
- `[파일]` `infra/scripts/measure_5stream.py:294-345` (기존 필드명)
- `[파일]` `docs/research/2026-12-bottleneck/B-metrics.md:68` (KV와 VRAM free 구분)
- `[CMD]` `git rev-parse --short HEAD` — `0dfe6b9`
- `[CMD]` `nvidia-smi` — RTX 5060 Ti, 16311 MiB total, driver 610.88, cc 12.0
