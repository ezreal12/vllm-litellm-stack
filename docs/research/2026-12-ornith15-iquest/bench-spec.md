# Ornith-1.5-9B / IQuest-14B 16GB 벤치마크 하네스 명세

- 작성: 2026-12-07 (KST), task `w1` (wave 1, profile write), run `run_inst_af82cb368efc40538611_68`
- 산출물: `scripts/experiments/bench_5x15k.py` (하네스), 이 문서, `verify-01..05.md` (빈 체크리스트)
- 범위: 16GB 단일 GPU(RTX 5060 Ti, 16,311 MiB)에서 `Ornith-1.5-9B` / `IQuest-14B`를 **5동시 × 15,360 프롬프트 × 1,024 출력**으로 측정하기 위한 하네스 계약.
- 원칙: **요약이 아니라 원자료(JSON/CSV/nvidia-smi)로만 판정한다.** 이 문서의 수치는 스모크 실측이며 GPU 모델 성능 수치가 아니다.

## 0. 불변 조건 (A안)

1. 한 번에 GPU 컨테이너 **1개만** 실행한다. 각 GPU 작업 **시작 전** 프로덕션 `local-llm-vllm`을 `docker stop`, **종료 후** `docker start` + `/health=200` + `docker ps`에서 vLLM 컨테이너 **≤1개**를 확인한다.
2. 하드웨어 구매, GPU 추가, 클라우드 GPU, 유료 API를 쓰지 않는다. **현재 16GB GPU만** 사용한다.
3. `infra/docker-compose.yml`, `infra/.env`, `infra/litellm/config.yaml`을 **수정하지 않는다.** 실험은 임시 compose/project로만 띄운다(이전 r3 관례: `.opencode/state/.../compose-exp-*.yml`, `-p <project>`).
4. 각 실험은 **5×15K 5세션 기본 + 3 valid reps**를 요구한다. 불가능하면 **1회 이상 실행한 raw log + 원인 + 다음 단계**로 `blocked`를 기록한다.
5. 남기는 원자료: raw log(`vllm.log`), config snapshot(`command.json`), metrics JSON, `nvidia-smi` CSV, D01 표.
6. 이 하네스는 **프로덕션 컨테이너를 stop/start 하지 않는다.** A안 전이는 실행 래퍼(오케스트레이터)가 담당하고, 하네스는 실험 서버만 측정한다. 예외는 `--cold-reset docker-restart --vllm-container <실험컨테이너>`로, 이때도 이름이 명시된 컨테이너만 재시작한다.

## 1. 하네스 개요

`scripts/experiments/bench_5x15k.py` — 표준 라이브러리만 사용, `127.0.0.1` 전용.

| 기능 | 플래그/동작 |
|---|---|
| 5동시 기본 | `--streams 5` |
| 15K 프롬프트 기본 | `--prompt-tokens 15360` (`/tokenize`로 실제 토큰 보정) |
| 1,024 출력 기본 | `--max-tokens 1024` |
| 3 reps 기본 | `--reps 3` |
| shared-prefix | `--prompt-mode shared` — 고정 prefix + 요청별 nonce tail |
| unique-prefix | `--prompt-mode unique` — 요청마다 새 body, prefix cache 불가 |
| cold/warm | `--cold-mode cold` (rep1 cold, 나머지 warm) 또는 `warm` |
| 캐시 초기화 | `--cold-reset none|docker-restart` + `--vllm-container` |
| trace | `--trace` → `<label>-stream.jsonl` |
| GPU 샘플 | 기본 on, `--no-gpu`로 끔 |
| 스모크 | `--selftest` (in-process mock, 모델/GPU 연산 없음) |

출력: `<out-dir>/<label>.json`, `<label>-requests.csv`, `<label>-summary.csv`, `nvidia-smi.csv`, (옵션) `<label>-stream.jsonl`.

## 2. 지표 정의

| 지표 | 정의 | 단위 | 수집원 |
|---|---|---|---|
| `ttft_ms` | 요청 전송 → **첫 토큰을 담은 스트리밍 청크** 도착까지 | ms | 클라이언트 |
| `itl_ms` | 연속된 토큰 청크 사이 간격. rep 전체에서 모아 p50/p95 | ms | 클라이언트 |
| `tok_per_s` (stream) | `output_tokens / e2e_s` (TTFT 포함, 스트림별) | tok/s | 클라이언트 |
| `tok_per_s_total` | `sum(output_tokens) / wall_s` (5세션 전체 벽시계) | tok/s | 클라이언트 |
| `prefill_tok_s` | **metric 우선**: Δ`vllm:request_prompt_tokens_sum` / Δ`vllm:request_prefill_time_seconds_sum`. 카운터가 없으면 **클라이언트 추정**: median(`prompt_tokens / (ttft_ms/1000)`). `prefill_tok_s_source`에 `metrics`/`client` 기록 | tok/s | /metrics 또는 클라이언트 |
| `kv_cache_usage_peak` | rep 동안 `vllm:kv_cache_usage_perc`(없으면 `vllm:gpu_cache_usage_perc`) **최대** | 0..1 | /metrics 0.5s 폴링 |
| `waiting_max` | rep 동안 `vllm:num_requests_waiting` **최대** | 개 | /metrics 폴링 |
| `preempt_count` | rep 동안 `vllm:num_preemptions_total`(없으면 `vllm:preemptions_total`) **증가량** | 회 | /metrics 폴링 |
| `vram_free_min_mib` | rep 동안 `nvidia-smi` `memory.free` **최소** | MiB | nvidia-smi 1Hz |
| `vram_free_after_mib` | rep 종료 직후 `memory.free` | MiB | nvidia-smi |
| `output_tokens` | 토큰-bearing 청크 수. `usage.completion_tokens`가 있으면 그 값 우선 | 개 | 응답 |
| `prompt_tokens` | `/tokenize` 실제 값(shared는 prefix 실측, unique는 요청별) | 개 | /tokenize |
| `success`/`failed` | 스트림 성공/실패 수 | 개 | 클라이언트 |
| `finish_reason_counts` | `stop`/`length`/`tool_calls`/`none` 분포 | 개 | 응답 |

**주의**
- `kv_cache_usage_peak`는 KV 블록 풀 사용률이지 VRAM free가 아니다. 두 값을 같은 것으로 쓰지 않는다.
- `prefill_tok_s`의 metric 경로는 **rep 구간 카운터 증가분**이다. 폴링 간격(0.5s)보다 짧은 rep에서는 클라이언트 추정으로 떨어질 수 있으며, `prefill_tok_s_source`로 구분한다.
- TTFT는 **첫 청크**(role/usage만 있는 청크 제외) 기준이다. 서버가 첫 청크에 content를 싣지 않으면 그 다음 토큰 청크가 기준이 된다.

## 3. 프롬프트 모드

| 모드 | 구성 | 목적 |
|---|---|---|
| `shared` | 고정 prefix(≈15,360 tok, `/tokenize` 보정) + 요청별 `request_id: <nonce>` tail | 실제 에이전트 prefix cache 재사용 시나리오 |
| `unique` | 요청마다 새 랜덤 body(≈15,360 tok) | prefix cache 이점을 제거한 순수 prefill 비용 |

콜드/웜은 `--cold-mode cold`에서 **rep 1 = cold, rep 2..N = warm**으로 라벨링한다. 실제 캐시 초기화는 `--cold-reset docker-restart`일 때만 수행하며, `none`이면 라벨만 기록한다(A안 래퍼가 컨테이너를 새로 띄우는 경우 `none` + 새 프로세스가 곧 cold).

## 4. 실행 방법

### 4.1 스모크 (모델/GPU 없음, 필수 1회)

```bat
python scripts\experiments\bench_5x15k.py --selftest --out-dir .opencode\state\verifier-team-ornith15-iquest\smoke
```

- in-process mock 서버(`/health`, `/v1/models`, `/tokenize`, `/metrics`, SSE `/v1/chat/completions`)를 띄워 shared/unique 두 셀을 각 2 rep로 돌린다.
- 통과 기준: 40개 체크 전부 `OK`, 마지막 줄 `RESULT: OK (0 failure(s))`, 종료 코드 0.
- GPU 연산은 하지 않는다. `nvidia-smi`는 **읽기 전용** 샘플 1종(헤더 검증용)만 수행한다.

### 4.2 실제 측정 (A안 래퍼가 감싼다)

실험 서버를 임시 compose로 띄운 뒤(예: Ornith `127.0.0.1:18003`, IQuest `127.0.0.1:18004`), 3 reps:

```bat
python scripts\experiments\bench_5x15k.py ^
  --base-url http://127.0.0.1:18003/v1 ^
  --vllm-base-url http://127.0.0.1:18003 ^
  --model <served-model-name> ^
  --streams 5 --prompt-tokens 15360 --max-tokens 1024 --reps 3 ^
  --prompt-mode shared --cold-mode cold --cold-reset none ^
  --label ornith15-shared-c5 ^
  --trace ^
  --out-dir .opencode/state/verifier-team-ornith15-iquest/runs/<run_id>/ornith15-shared
```

unique 모드는 `--prompt-mode unique`로 같은 명령을 한 번 더 실행한다.

**A안 전이(래퍼, 하네스 밖)**

```text
1) docker stop local-llm-vllm
2) docker ps --filter name=vllm --format "{{.Names}}"   # 실험 전 vLLM 0개 확인
3) 실험 컨테이너 기동(임시 compose) + vllm.log 저장 + /health=200 대기
4) 위 하네스 실행 (rep 3)
5) 실험 컨테이너 down
6) docker start local-llm-vllm
7) /health=200 될 때까지 폴링
8) docker ps 에서 vLLM 컨테이너 ≤1개 확인, nvidia-smi free 복귀 확인
```

`/health` 확인 예: `curl -s -o NUL -w "%{http_code}" http://127.0.0.1:<prod_port>/health`.

## 5. 파일 스키마

### 5.1 `<label>.json`

```json
{
  "schema_version": "1.0",
  "tool": "bench_5x15k",
  "label": "ornith15-shared-c5",
  "timestamp": "2026-12-07T...Z",
  "command": "...",
  "script_sha256": "...",
  "config": {
    "base_url": "...", "vllm_base_url": "...", "model": "...",
    "streams": 5, "prompt_tokens_nominal": 15360,
    "prompt_prefix_tokens_actual": 15360, "max_tokens": 1024,
    "reps": 3, "prompt_mode": "shared", "cold_mode": "cold",
    "cold_reset": "none", "timeout_s": 600.0,
    "trace_enabled": true, "gpu_sampling": true
  },
  "runs": [
    {
      "rep": 0, "cold": true, "cache_state": "cold", "prompt_mode": "shared",
      "streams": 5, "success": 5, "failed": 0, "success_rate": 1.0,
      "prompt_tokens_p50": 15362, "output_tokens_p50": 1024,
      "output_tokens_p95": 1024,
      "ttft_ms_p50": 0.0, "ttft_ms_p95": 0.0, "ttft_ms_min": 0.0, "ttft_ms_max": 0.0,
      "itl_ms_p50": 0.0, "itl_ms_p95": 0.0,
      "tok_per_s_stream_min": 0.0, "tok_per_s_stream_max": 0.0,
      "tok_per_s_total": 0.0,
      "prefill_tok_s": 0.0, "prefill_tok_s_source": "metrics|client",
      "queue_ms_p95": null,
      "kv_cache_usage_peak": 0.0, "waiting_max": 0, "preempt_count": 0,
      "vram_free_min_mib": 0, "vram_free_after_mib": 0,
      "finish_reason_counts": {"length": 5},
      "http_5xx": 0, "connection_errors": 0,
      "wall_s": 0.0,
      "requests": [ /* §5.2 */ ],
      "d01": {"overall": false, "checks": { /* §6 */ }}
    }
  ],
  "aggregate": {
    "reps": 3, "streams_total": 15, "success_total": 15, "failed_total": 0,
    "ttft_ms_p95_min": 0.0, "ttft_ms_p95_max": 0.0,
    "itl_ms_p95_min": 0.0, "itl_ms_p95_max": 0.0,
    "tok_per_s_total_min": 0.0, "tok_per_s_total_max": 0.0,
    "prefill_tok_s_min": 0.0, "prefill_tok_s_max": 0.0,
    "kv_cache_usage_peak_max": 0.0, "waiting_max_peak": 0,
    "preempt_count_max": 0, "vram_free_min_mib": 0,
    "d01_all_reps_pass": false, "valid_reps": 3
  },
  "d01_thresholds": {"streams": 5, "prompt_tokens": 15360, "output_tokens": 1024, "ttft_ms_p95": 25000.0, "free_mib": 1024},
  "artifacts": {"json": "...", "requests_csv": "...", "summary_csv": "...", "stream_jsonl": "...", "nvidia_smi_csv": "..."}
}
```

> 위 JSON의 `0`/`null`은 **스키마 자리표시자**다. 실제 값은 실행 원자료에서만 채운다.

### 5.2 `requests[]` (JSON) / `<label>-requests.csv`

JSON 필드: `index, ok, status, error, prompt_tokens, output_tokens, ttft_ms, e2e_ms, itl_ms[], tok_per_s, prefill_tok_s_client, finish_reason, stream_chunks, first_token_at, last_token_at`.

CSV 헤더(고정, 행 1개 = rep×stream):

```csv
rep,index,ok,status,prompt_tokens,output_tokens,ttft_ms,e2e_ms,itl_p50_ms,itl_p95_ms,tok_per_s,prefill_tok_s_client,finish_reason,error
```

### 5.3 `<label>-summary.csv`

```csv
rep,cold,cache_state,prompt_mode,streams,success,failed,ttft_ms_p50,ttft_ms_p95,itl_ms_p50,itl_ms_p95,tok_per_s_total,prefill_tok_s,kv_cache_usage_peak,waiting_max,preempt_count,vram_free_min_mib,vram_free_after_mib,d01_overall
```

### 5.4 `nvidia-smi.csv`

```csv
timestamp_utc,index,name,memory_total_mib,memory_used_mib,memory_free_mib,utilization_gpu_pct,temperature_gpu_c,power_draw_w,clocks_sm_mhz,throttle_reasons
```

- 1Hz. rep가 여러 개면 **같은 파일에 append**하며 헤더는 1회만 쓴다.
- `nvidia-smi`가 없으면 파일을 만들지 않고 `artifacts.nvidia_smi_csv=null`, `config.gpu_sampling`은 true여도 샘플러 오류를 기록한다.

### 5.5 `<label>-stream.jsonl` (선택)

`{"rep":0,"t_ms":120.4,"index":0,"delta_content":"tok","finish_reason":null}` — 토큰 청크 1개당 1행.

## 6. D01 판정 표

하네스가 rep마다 `d01.checks`를 계산하고 summary CSV의 `d01_overall`에 기록한다.

| check | 값 | 기준 | PASS 조건 |
|---|---|---:|---|
| concurrency | `streams` | 5 | `>= 5` |
| prompt_tokens | `prompt_tokens_p50` | 15,360 | `>= 14,592` (95%) |
| output_tokens | `output_tokens_p95` | 1,024 | `>= 972` (95%) |
| success | `success_rate` | 1.0 | `>= 0.999` |
| ttft_p95 | `ttft_ms_p95` | 25,000 ms | `<= 25,000` |
| free_mib | `vram_free_min_mib` | 1,024 MiB | `>= 1,024` |

`d01.overall = 모든 check 통과`. **D01 표는 rep별 + aggregate로 남긴다.** 3 valid reps는 `success==streams`이고 TTFT 값이 존재하는 rep 수(`aggregate.valid_reps`)로 센다.

## 7. 검증 규칙 (원자료 기계 확인)

| # | 확인 | 실패 시 |
|---|---|---|
| V1 | JSON 파싱, `schema_version=="1.0"` | run 무효 |
| V2 | `success + failed == streams` (rep마다) | run 무효 |
| V3 | `ttft_ms_p50 <= ttft_ms_p95 <= ttft_ms_max` | 통계 오류 |
| V4 | `itl_ms_p95 >= itl_ms_p50` | 통계 오류 |
| V5 | `0 <= kv_cache_usage_peak <= 1` | 통계 오류 |
| V6 | `requests.csv` 행수 == `sum(streams)`, `summary.csv` 행수 == `reps` (+헤더) | 원자료 불일치 |
| V7 | `nvidia-smi.csv` 헤더 11열 일치 | 원자료 확인 |
| V8 | `vram_free_min_mib`가 null이 아니고 `<= memory_total_mib` | 원자료 확인 |
| V9 | 비밀값 패턴(`Bearer `, `sk-`, `VLLM_API_KEY=`) 없음 | 즉시 중단·보고 |
| V10 | `script_sha256` 존재 | 재현성 |

## 8. 스모크 실행 기록 (2026-12-07, 1회)

- 명령: `python scripts\experiments\bench_5x15k.py --selftest --out-dir .opencode\state\verifier-team-ornith15-iquest\smoke`
- 결과: **`RESULT: OK (0 failure(s))`**, 종료 코드 0. 40개 체크 전부 `OK`.
- shared 셀: rep1(cold) TTFT p95 `68.59 ms`, ITL p95 `4.30 ms`, tok/s `273.42`, prefill `1,311.05 tok/s`(client), KV `0.1000`, waiting `0`, preempt `0`, free `522 MiB`; rep2(warm) TTFT p95 `52.45 ms`, KV `0.1400`, waiting `2`.
- unique 셀: rep1(cold) TTFT p95 `52.03 ms`, ITL p95 `4.29 ms`, tok/s `310.42`, prefill `1,789.74 tok/s`, KV `0.1800`; rep2(warm) TTFT p95 `52.75 ms`, KV `0.2200`.
- `requests.csv` 각 5행(헤더+4), `summary.csv` 각 3행(헤더+2), `nvidia-smi.csv` 헤더 **11열** 일치.
- 산출물:
  - `.opencode/state/verifier-team-ornith15-iquest/smoke/selftest-shared.json`
  - `.opencode/state/verifier-team-ornith15-iquest/smoke/selftest-shared-requests.csv`
  - `.opencode/state/verifier-team-ornith15-iquest/smoke/selftest-shared-summary.csv`
  - `.opencode/state/verifier-team-ornith15-iquest/smoke/selftest-unique.json`
  - `.opencode/state/verifier-team-ornith15-iquest/smoke/selftest-unique-requests.csv`
  - `.opencode/state/verifier-team-ornith15-iquest/smoke/selftest-unique-summary.csv`
  - `.opencode/state/verifier-team-ornith15-iquest/smoke/nvidia-smi.csv`
- 스모크는 **모의 서버** 값이므로 D01 `overall=False`가 정상이다(프롬프트 64 tok). 실제 모델 성능으로 인용하지 않는다.

## 9. 다음 단계

1. A안 래퍼로 Ornith-1.5-9B를 임시 compose에 올리고 `bench_5x15k.py --prompt-mode shared|unique --reps 3`를 각각 실행한다. raw `vllm.log`, `command.json`(compose hash 포함), `nvidia-smi.csv`를 run 디렉터리에 함께 남긴다.
2. IQuest-14B도 동일 절차로 측정한다. A안 전이(stop→up→down→start→/health=200→docker ps≤1)를 매 cycle 기록한다.
3. 3 valid reps 미달 시 1회 이상 raw log + 원인 + 다음 단계로 `blocked`를 기록한다. 요약만으로 완료 보고하지 않는다.
4. D01 표를 `docs/research/2026-12-ornith15-iquest/`에 원자료 경로와 함께 남긴다.

## 10. 참고

- 스키마 정합: `docs/research/2026-12-ornith-iquest/api-plan/evidence-schema.md` (command.json/metrics.json/vllm.log/nvidia-smi.csv), `experiment-plan.md` §4·§5.
- 기존 하네스: `infra/scripts/measure_5stream_v3.py` (TTFT/ITL/KV/queue/prefix cache), `infra/scripts/selftest_mock.py` (mock SSE 검증).
- D01 고정값: `docs/JOURNAL.md:384`.
- KV와 VRAM free 구분: `docs/research/2026-12-bottleneck/B-metrics.md:68`.
