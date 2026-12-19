# IQuest-Coder-V1-14B-Instruct 5×15K 동시성 — w3 (2026-12-04)

- Task `w3`, run `run_inst_af82cb368efc40538611_66`.
- 구성: `vllm/vllm-openai:v0.19.1` + `xhxlb/IQuest-Coder-V1-14B-Instruct-int4`(compressed-tensors W4A16 group128) + `--kv-cache-dtype fp8`, `--dtype bfloat16`, `--max-model-len 32768`, `--max-num-seqs 5`, `--max-num-batched-tokens 2048`, `--gpu-memory-utilization 0.90`, `--enable-prefix-caching`, `--tool-call-parser qwen3_coder`, `127.0.0.1:18002`.
- 표기: `[raw/...]`=원자료, `[CMD]`=명령 출력, `계산`=산술, `미확인`=근거 없음.
- **판정: 5×15K 5동시는 성공했다(5/5). 단 TTFT p95는 53.9초로 D01 목표(≤25초)를 초과한다.** 실패/BLOCKED가 아니라 **용량·동시성 성공 + 지연 목표 미달**이다.

---

## 1. 요구 지표별 결과 (핵심 run: 5동시, 출력 1024 강제)

| 지표 | 값 | 근거 |
|---|---:|---|
| 동시 요청 수 | **5** | `[raw/attempt2-int4/perf-c5-long-r1.json]` |
| 성공 (HTTP 200 + 비어 있지 않은 choices) | **5 / 5 (100%)** | 〃 (`finish_reasons: ["length"]`) |
| 프롬프트 토큰 (요청별) | **15,354** ×5 | 〃 (`prompts`) |
| 출력 토큰 (요청별) | **1,024** ×5 (총 5,120) | 〃 (`total_completion_tokens: 5120`) |
| TTFT p50 | **34,313.4 ms** | 〃 |
| TTFT p95 | **53,873.0 ms** | 〃 |
| TTFT min / max | 12,328.7 / 55,841.3 ms | 〃 |
| ITL p50 | **32.24 ms** | 〃 |
| ITL p95 | **33.24 ms** | 〃 |
| ITL max | 1,665.33 ms | 〃 |
| 스트림당 tok/s (TTFT 포함) p50 | **11.6** | 〃 |
| 전체 tok/s (wall) | **57.59** | 〃 |
| wall time (5요청 동시) | 88.91 s | 〃 |
| KV 사용률 max (`kv_cache_usage_perc`) | **0.8075** | 〃 |
| preempt (`num_preemptions_total` max) | **0** | 〃 |
| queue: waiting max / running max | 4 / 5 | 〃 |
| VRAM used max | 15,382 MiB | 〃 |
| VRAM free min / 10s 후 | 669 / 669 MiB | 〃 |

`계산`: 5요청이 동시에 KV에 상주했다는 정합성 검사. 요청당 15,354+1,024 = 16,378 토큰, 5×16,378 = 81,890 토큰. KV 풀 101,232 토큰 `[raw/vllm-startup-int4.log:49]`. 81,890 / 101,232 = **0.8089**. 측정 `kv_max=0.8075`와 일치 → 5요청이 실제로 동시 resident였다.

D01(`docs/JOURNAL.md:384`, 5동시·프롬프트 p95 15,360·출력 p95 1,024·TTFT p95 25s) 대조:

| D01 항목 | 요구 | 측정 | 판정 |
|---|---:|---:|---|
| 동시성 | 5 | 5 | **PASS** |
| 프롬프트 p95 | 15,360 | 15,354 | **PASS**(0.04% 차) |
| 출력 p95 | 1,024 | 1,024 | **PASS** |
| 성공률 | 5/5 | 5/5 | **PASS** |
| TTFT p95 | ≤ 25,000 ms | **53,873 ms** | **FAIL** |

---

## 2. 보조 run (동일 구성)

### 2.1 1스트림 (c=1, 15,342토큰, 출력은 조기 stop)

| 지표 | 값 | 근거 |
|---|---:|---|
| 성공 | 1/1 | `[raw/attempt2-int4/perf-c1-r1.json]` |
| TTFT | 11,279.4 ms | 〃 |
| ITL p50 / p95 | 22.26 / 23.45 ms | 〃 |
| tok/s (TTFT 포함) | 7.16 | 〃 |
| 출력 토큰 | 96 (`finish=stop`) | 〃 |
| wall | 13.41 s | 〃 |
| KV max | 0.1524 | 〃 |
| VRAM used max / free min | 15,372 / 679 MiB | 〃 |

### 2.2 5동시 1차 run (출력 조기 stop — 참고)

첫 5동시 run은 프롬프트가 "한 단락으로 요약"이라 모델이 ~92토큰에서 `stop`했다. 이 run의 JSON은 뒤이은 long-output run이 덮어썼고, 수치는 콘솔 캡처로만 남았다.

| 지표 | 값 |
|---|---:|
| 성공 | 5/5 (`finish=stop`, 총 462토큰) |
| TTFT p50 / p95 | 33,991.8 / 53,237.7 ms |
| ITL p50 / p95 | 31.98 / 1,543.35 ms |
| 전체 tok/s | 7.94 |
| KV max | 0.7608 |
| preempt | 0 |
| VRAM used max / free min | 15,354 / 697 MiB |

근거: `[raw/attempt2-int4/perf-c5-short-console.txt]` (JSON 덮어쓰기 전 콘솔 전사).

> 출력이 짧으면 prefill이 끝난 뒤 decode 구간이 짧아 ITL p95가 prefill 중 stall에 지배된다(p95 1.5s). 출력 1024를 강제한 §1 run이 D01 프로파일에 맞는 정본이다.

---

## 3. 왜 5동시가 성립했나 (용량 근거)

- int4 로드: **8.1 GiB**, 6.32s `[raw/vllm-startup-int4.log:36]`.
- KV 예산: `Available KV cache memory: 5.41 GiB`, `GPU KV cache size: 101,232 tokens` `[raw/vllm-startup-int4.log:47,49]`.
- `Maximum concurrency for 32,768 tokens per request: 3.09x` `[raw/vllm-startup-int4.log:50]`.
- 15K 요청 기준: `101,232 / 15,360 = 6.59x` `계산`. 즉 5×15K(76,800토큰)는 KV 풀 안에 들어간다. 출력 1024까지 포함하면 81,890토큰 = 80.9%로, 측정 KV max 80.7%와 일치.
- FP8 가중치(attempt 1)는 로드 14.21 GiB로 KV 풀이 `-0.5 GiB`가 되어 기동 실패했다 `[raw/vllm-startup-fp8.log:44,55,81]`. 4-bit가 이 워크로드 성립의 결정적 조건이다.

---

## 4. 해석과 한계

1. **용량/동시성은 성립**한다. 5요청이 동시에 KV에 상주하고 5/5 완료, preempt 0, OOM 0.
2. **TTFT p95 53.9초**는 D01 25초의 약 2.2배다. 원인은 5×15K prefill을 `--max-num-batched-tokens 2048`로 chunked prefill 하면서 요청들이 순차적으로 prefill되기 때문이다(로그: prefill 중 `Running 4/Waiting 1`, 이후 `Running 5/Waiting 0`). prefill 처리량 자체는 로그에서 `Avg prompt throughput: 1534.1 tokens/s`로 보고됐다.
3. **ITL p95 33ms(출력 1024 run)** 는 decode 구간이 안정화된 뒤 값이다. 전체 tok/s 57.59는 14B int4 단일 16GB GPU로는 낮은 편이나, 이 task의 판정 대상은 동시성 성립 여부다.
4. **free min 669 MiB**는 1 GiB 게이트 미만이다. 데스크톱 VRAM 공유가 커지면 OOM 위험이 있다.
5. **미확인**: fast tokenizer 사용 시 TTFT 변화, 2–3회 반복의 분산, int4 양자화 품질(정확도), tool_calls 동시 부하에서의 지연. 이번 run은 각 조건 1회다.
6. 출력 1024 run은 `finish_reasons=["length"]`이므로 1,024에서 절단됐다. 정상 종료가 아니라 max_tokens 도달이다(의도된 부하 고정).

---

## 5. 원자료

| 파일 | 내용 |
|---|---|
| `raw/attempt2-int4/perf-c1-r1.json` | c=1, 15,342토큰, 출력 96, TTFT/ITL/KV/VRAM |
| `raw/attempt2-int4/nvidia-smi-c1-r1.csv` | c=1 1Hz VRAM/util/temp/power |
| `raw/attempt2-int4/metrics-c1-r1.json` | c=1 `/metrics` 마지막 스크랩 |
| `raw/attempt2-int4/perf-c5-short-console.txt` | 5동시 1차(조기 stop) 콘솔 전사 |
| `raw/attempt2-int4/perf-c5-long-r1.json` | **5동시 정본**: 5/5, 15,354토큰, 출력 1024, TTFT/ITL/tok/s/KV/preempt/VRAM |
| `raw/attempt2-int4/perf-summary-long.json` | 위 run의 summary |
| `raw/attempt2-int4/nvidia-smi-c5-long-r1.csv` | 5동시 1Hz VRAM/util/temp/power |
| `raw/attempt2-int4/metrics-c5-long-r1.json` | 5동시 `/metrics` 마지막 스크랩 |
| `raw/attempt2-int4/client.log` | 클라이언트 로그(양 run 누적) |
| `raw/attempt2-int4/models.json`, `tokenize-smoke.json`, `smoke-1stream.json` | `/v1/models`, tokenize, 1스트림 smoke |
| `raw/vllm-startup-int4.log:36,47,49,50` | 8.1 GiB 로드, KV 5.41 GiB, 101,232토큰, 3.09x@32K |
| `raw/vllm-startup-fp8.log:44,55,81` | fp8 로드 14.21 GiB, KV -0.5 GiB, 기동 실패 |
| `raw/42-prod-final-long.txt` | 실험 후 프로덕션 healthy, `/health=200` |

## 6. 재현 (성공 구성)

```bat
docker compose -p iquest-exp -f .opencode\state\ornith-iquest-r2\w3\compose-exp-iquest-int4.yml up -d
python .opencode\state\ornith-iquest-r2\w3\poll_health.py iquest-exp-vllm 1200 raw\health-poll-int4.log http://127.0.0.1:18002/health
set IQUEST_LONG=1
python .opencode\state\ornith-iquest-r2\w3\bench_iquest.py --outdir raw\attempt2-int4 --mode perf --concurrency 5 --reps 1 --target-tokens 15360 --max-tokens 1024
```
