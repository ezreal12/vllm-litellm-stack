# Ornith-1.0-9B 4-bit 5×15K 동시성 — w1 / ornith-r3 (2026-12-04)

- Task `w1`, run `run_inst_af82cb368efc40538611_67`
- 요구: 프롬프트 15,360 토큰 × 5 동시, 출력 상한 1,024, 3회. TTFT/ITL/tok/s/free/queue/preempt/KV 기록.
- **판정: 5동시 용량은 PASS, D01 지연 목표는 FAIL.**
  - 5동시 3회 모두 **5/5 성공(15/15)**, preempt 0.
  - 5동시 **TTFT p95 28,212.8–28,238.5 ms** → D01 TTFT p95 25,000 ms **FAIL**.
  - 부하 중 **VRAM free min 169–187 MiB** → free≥1 GiB **FAIL**.
  - 부수: `max_tokens=1024` 상한이었으나 모델이 조기 stop해 실제 완료는 440–904 tok/stream 이었다(아래 §2.2).

---

## 1. 측정 조건

| 항목 | 값 | 근거 |
|---|---|---|
| 서버 | 4-bit Ornith, `batched 8192`/`util 0.90`/`fp8 KV`/`max-num-seqs 5` | `bringup-ornith-r3.md` §3 |
| 엔드포인트 | `http://127.0.0.1:18003` | `[raw/perf-run.out]` |
| 프롬프트 | 요청별 nonce로 **prefix 공유 배제**, `/tokenize`로 15,360 이하 보정. 실측 15,346–15,348 tok | `[raw/perf-c*.json]` |
| 출력 | `max_tokens=1024`, `temperature=0`, `seed=42`, `top_p=1.0` | `bench_ornith.py` |
| 동시성 | `threading.Barrier(5)`로 동시 시작 | `[raw/perf-run.out]` |
| 반복 | 5동시 ×3회, 1스트림 ×3회(비교) | `[raw/perf-summary.json]` |
| 샘플링 | nvidia-smi 1 Hz, `/metrics` 2 s | `[raw/nvidia-smi-c5-r*.csv]`, `[raw/metrics-c5-r*.json]` |

- 클라이언트: `.opencode/state/ornith-iquest-r3/w1/bench_ornith.py`
- 300초 무활동은 stop 사유로 쓰지 않았고, 각 run은 완료까지 관찰했다.

---

## 2. 결과

### 2.1 요약 표

`[raw/perf-summary.json]`, `[raw/perf-run.out]`

| run | 성공 | TTFT p50 (ms) | TTFT p95 (ms) | TTFT max (ms) | ITL p95 (ms) | 스트림 tok/s p50 | 전체 tok/s | KV max | waiting max | preempt | free min (MiB) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1스트림 r1 | 1/1 | 6,226.6 | 6,226.6 | 6,226.6 | 18.15 | 35.56 | 35.57 | 0.091 | 0 | 0 | 749 |
| 1스트림 r2 | 1/1 | 5,868.0 | 5,868.0 | 5,868.0 | 18.11 | 33.64 | 33.63 | 0.087 | 0 | 0 | 749 |
| 1스트림 r3 | 1/1 | 5,868.6 | 5,868.6 | 5,868.6 | 18.18 | 36.77 | 36.77 | 0.087 | 0 | 0 | 749 |
| **5동시 r1** | **5/5** | 20,774.5 | **28,238.5** | 28,685.1 | 88.22 | 6.92 | 33.96 | 0.40 | 4 | 0 | **169** |
| **5동시 r2** | **5/5** | 20,739.4 | **28,216.5** | 28,661.9 | 88.15 | 6.77 | 35.94 | 0.40 | 4 | 0 | **187** |
| **5동시 r3** | **5/5** | 20,715.9 | **28,212.8** | 28,658.9 | 87.85 | 7.10 | 33.55 | 0.40 | 4 | 0 | **187** |

- `preempt` = `vllm:num_preemptions_total` 값. 모든 run에서 0. (`num_preemptions_created`는 카운터가 아니라 생성 시각 게이지이므로 집계에서 제외.)
- `KV max` = `vllm:kv_cache_usage_perc` 최대값.
- `waiting max`/`running max` = `vllm:num_requests_waiting` / `vllm:num_requests_running` 최대값. 5동시에서 **running 5.0, waiting 4.0**(초기 admission 후 모두 running).
- `free min` = 1 Hz nvidia-smi `memory.free` 최소값.
- 5동시 wall time 76.77–82.13 s, 총 완료 토큰 2,536–2,759.

### 2.2 5동시 rep1 스트림별 (admission 순서 효과)

`[raw/perf-c5-r1.json]`

| seq | prompt tok | completion tok | TTFT (ms) | e2e (ms) | finish |
|---:|---:|---:|---:|---:|---|
| 0 | 15,346 | 644 | 15,102.0 | 74,669.2 | stop |
| 1 | 15,346 | 503 | 28,685.1 | 72,234.7 | stop |
| 2 | 15,346 | 459 | 26,452.1 | 68,356.7 | stop |
| 3 | 15,346 | 490 | 20,774.5 | 70,810.7 | stop |
| 4 | 15,346 | 440 | 9,449.8 | 66,222.9 | stop |

- KV 풀이 5×15,360을 한 번에 담지 못해(60,192 tok < 76,800 tok) 먼저 admitted된 요청이 끝나며 다음 요청의 TTFT가 길어지는 **queueing**이 발생했다. 첫 요청 9.4초, 마지막 28.7초.
- 그래도 **preempt 0, 5/5 완료**. vLLM이 KV 부족 시 preempt 대신 chunked prefill/queue로 처리했다.
- 실제 완료 토큰이 1,024 미만인 이유는 모델이 reasoning+content를 마치고 EOS(`finish=stop`)로 조기 종료했기 때문이다. 3회 중 904 tok(rep2 seq4)가 최대였다. **출력 p95 1,024를 강제한 측정은 아니다** — 상한만 1,024다.

### 2.3 1스트림 (참고)

- 3/3 성공, TTFT 5,868–6,227 ms, ITL p95 18.1 ms, 33.6–36.8 tok/s, 완료 479–606 tok, `finish=stop`.
- 4-bit bring-up 자체는 정상 동작하며, 5동시에서 TTFT가 4.7–4.8배 늘어난다(계산: 28,238.5 / 5,868.6 ≈ 4.81).

---

## 3. D01 판정

| D01 항목 | 임계 | 측정 | 판정 | 근거 |
|---|---:|---:|---|---|
| 5동시 5/5 | 5/5 | 15/15 (3회) | **PASS** | `[raw/perf-summary.json]` |
| TTFT p95 | ≤ 25,000 ms | 28,212.8–28,238.5 ms | **FAIL** | `[raw/perf-summary.json]` |
| ITL p95 | (참고) | 87.85–88.22 ms | 기록 | 동일 |
| 출력 | p95 1,024 tok | 상한 1,024, 실제 440–904 | **미달/대체 측정** | `[raw/perf-c5-r*.json]` |
| VRAM free | ≥ 1 GiB | 169–187 MiB | **FAIL** | `[raw/nvidia-smi-c5-r*.csv]` |
| preempt | 0 목표 | 0 | **PASS** | `[raw/metrics-c5-r*.json]` |

> 4-bit로 KV를 5.3배 늘려 5/5 완료는 달성했지만, 25초 TTFT와 1GiB free는 이 GPU/구성에서 동시에 만족하지 못했다. 5동시에서 free가 169–187 MiB까지 내려가는 것은 모델(7.8 GiB) + KV(3.74 GiB) + CUDA graph/activation이 util 0.90 예산을 거의 채우기 때문이다(세부 분해 **미확인**).

---

## 4. 지시 #276 추가 1회 — `batched 16384`/`util 0.87` (실패, 최종 아님)

| run | 성공 | TTFT p95 (ms) | ITL p95 (ms) | 전체 tok/s | KV max | waiting max | free min (MiB) |
|---|---:|---:|---:|---:|---:|---:|---:|
| 5동시 r1 | 5/5 | 99,525.98 | 89.30 | 17.15 | 0.568 | 3 | 58 |
| 5동시 r2 | 5/5 | 103,366.82 | 90.59 | 16.47 | 0.586 | 2 | 75 |
| 5동시 r3 | 5/5 | 100,023.26 | 90.14 | 17.17 | 0.568 | 3 | 57 |

- KV 2.63 GiB(42,240 tok, 7.41x)로 최종 구성(3.74 GiB/60,192 tok/10.50x)보다 작아져 TTFT p95가 ~100초로 악화됐다.
- 목표(TTFT p95<25s, free≥1GiB) 둘 다 실패 → 지시대로 **기존 `batched 8192`/`util 0.90` 결과를 최종으로 유지**한다.
- 원자료: `[raw/d276/perf-c5-r1.json]`, `[raw/d276/perf-c5-r2.json]`, `[raw/d276/perf-c5-r3.json]`, `[raw/vllm-ornith-r3b-d276-healthy.log]`, `[raw/health-poll-d276.log]`.

---

## 5. 미확인·한계

1. `kv_cache_usage_perc`가 5×15K에서 0.40에 그친 이유(hybrid mamba page 회계)는 **미확인**. 다만 `running 5.0`, `waiting 4.0`, 5/5 완료로 실제 동시 수행은 확인됐다.
2. prefix cache hit/query 총계는 계측기 집계 오류(`_created` 게이지 혼입)로 **미확인**. 이번 측정은 nonce로 prefix 공유를 배제했으므로 hit 효과는 의도적으로 0에 가깝다.
3. 4-bit 양자화의 품질 손실은 이번 perf 측정에서 평가하지 않았다. smoke/tool 프로브만 통과(→ `bringup-ornith-r3.md` §2).
4. TTFT는 "첫 스트리밍 청크(reasoning 또는 content) 도착" 기준이다. vLLM이 reasoning을 먼저 내보내므로 prefill 완료 직후 값에 가깝다.
5. 출력 1,024 토큰을 강제하려면 `min_tokens`/stop 억제가 필요하나, 이번 지시 범위는 `max_tokens 1024`였다. 따라서 표의 tok/s는 실제 완료 토큰 기준이다.

---

## 6. 원자료 인덱스 (`experiments/ornith-r3/raw/`)

| 파일 | 내용 |
|---|---|
| `perf-run.out` | 1스트림/5동시 각 run 로그(성공 수, TTFT p95, ITL, tok/s, KV, waiting, free) |
| `perf-summary.json` | 6 run 요약 원자료 |
| `perf-c1-r1.json` … `perf-c5-r3.json` | run별 스트림 단위 원자료 |
| `nvidia-smi-c1-r*.csv`, `nvidia-smi-c5-r*.csv` | 1 Hz VRAM used/free/util/temp/power/clocks |
| `metrics-c1-r*.json`, `metrics-c5-r*.json` | `/metrics` 스크랩(마지막 원문 포함) |
| `d276/perf-c5-r*.json`, `d276/perf-run.out` | 지시 #276 추가 1회 원자료 |
| `vllm-ornith-r3-healthy.log` | 최종 구성 기동 로그(KV 3.74 GiB, 60,192 tok, 10.50x) |
