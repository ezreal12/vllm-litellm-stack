# G03 — Ornith-1.5-9B APC (shared prefix vs unique prefix, cold vs warm)

- run: `run_inst_af82cb368efc40538611_68`, task `w2`
- 측정일: 2026-12-07 KST
- 동일 config(G01과 동일): vLLM 0.19.1, bnb NF4, 16384/5/8192, util 0.90, kv fp8, prefix caching on, qwen3_xml+qwen3
- 동일 프롬프트: recorded **15,340**(실서버 입력 ~15,360), 5동시 × max_tokens 1,024, 3 reps each

## 셀 매핑

| cell | 근거 run | prompt | reps |
|---|---|---|---|
| shared (cold=rep0, warm=rep1·2) | `g01/metrics/ornith15-shared-c5-15340.json` (동일 컨테이너·동일 config) | 15,340 | 3 |
| unique (요청마다 선두 `uniq-<hex>`로 prefix 상이) | `g03/metrics/ornith15-unique-c5-15340b.json` | 15,340 | 3 |

- shared 셀은 G01 확정 run과 같은 컨테이너·같은 config·같은 프롬프트라 3 rep을 그대로 근거로 쓰고 원자료를 `raw/shared-cell-*` 로 복사했다.
- unique body는 `uniq-<hex> + " the"*N` 으로 토큰 수를 15,331로 정확히 고정(선두 hex로 prefix cache 재사용 차단). w1 harness의 랜덤 hex body는 토큰 변동(15,337~15,463)으로 400이 잦아(4/15) write_scope 사본에서 결정론적으로 바꿨다.

## 결과 — shared (3 rep, 각 5/5)

| rep | state | success | TTFT p95 (ms) | ITL p95 | prefill (tok/s) | KV peak | waiting | free_min |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | cold | 5/5 | 1,656.3 | 87.14 | 15,027 | 0.1609 | 0 | 276 |
| 1 | warm | 5/5 | 1,343.3 | 87.23 | 19,680 | 0.1609 | 0 | 257 |
| 2 | warm | 5/5 | 1,418.5 | 86.86 | 15,734 | 0.1609 | 0 | 275 |

## 결과 — unique (3 rep, 각 5/5)

| rep | state | success | TTFT p95 (ms) | ITL p95 | prefill (tok/s) | KV peak | waiting | free_min |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | cold | 5/5 | 28,321.0 | 88.13 | 1,557 | 0.4043 | 4 | 274 |
| 1 | warm | 5/5 | 28,384.8 | 87.94 | 1,556 | 0.4000 | 4 | 256 |
| 2 | warm | 5/5 | 28,414.2 | 88.17 | 1,431 | 0.4043 | 4 | 274 |

## APC 비교 (cache 효과)

| 지표 | shared (cache hit) | unique (no cache) | 배수 |
|---|---:|---:|---:|
| TTFT p95 | 1,343~1,656 ms | 28,321~28,414 ms | **~18~21×** |
| prefill tok/s | 15,027~19,680 | 1,431~1,557 | **~10~13×** |
| KV peak | 0.1609 | 0.4000~0.4043 | shared가 0.40배 |
| waiting_max | 0 | 4 | — |

해석: 동일 15,340토큰 프롬프트에서 prefix cache(shared)가 TTFT를 ~28s→~1.5s로, prefill을 ~1.5K→~17K tok/s로 끌어올렸다. unique는 5요청이 모두 15K prefill을 개별 수행해 waiting 4·TTFT 28s.

## D01 판정

- shared: TTFT·success·prompt·output·concurrency PASS, **free 257~276 MiB < 1,024 FAIL** → D01 FAIL(free).
- unique: success/5·prompt/output PASS, **ttft p95 28.3s > 25,000 FAIL**, **free FAIL** → D01 FAIL(ttft·free).

## 산출물

- shared: `raw/shared-cell-ornith15-shared-c5-15340.json`, `raw/shared-cell-summary.csv` (원본 `../g01-ornith15-baseline/metrics/`)
- unique: `metrics/ornith15-unique-c5-15340b.json` / `-requests.csv` / `-summary.csv` / `-stream.jsonl`
- `metrics/nvidia-smi.csv`, `raw/nvidia-smi-15340b.csv`, `raw/nvidia-smi-15340.csv`, `raw/vllm-startup.log`
- 실패 원자료: `metrics/ornith15-unique-c5-15200.*`(34.5K→400), `ornith15-unique-c5.json`(15.2K, 9/15), `ornith15-unique-c5-15340.json`(랜덤 body 변동, 4/15)
