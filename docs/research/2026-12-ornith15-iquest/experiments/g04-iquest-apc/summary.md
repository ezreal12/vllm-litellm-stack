# G04 — IQuest-14B APC (shared prefix vs unique prefix, cold vs warm)

- run: `run_inst_af82cb368efc40538611_68`, task `w2`; 측정일 2026-12-07 KST
- G02와 동일 config: vLLM 0.19.1, compressed-tensors W4A16, 16384/5/8192, util 0.87, kv fp8, prefix caching on, qwen3_coder
- 동일 프롬프트: recorded **15,350**(실입력 ~15,350), 5동시 × max_tokens 1,024, 3 reps each

## 셀 매핑

| cell | 근거 run | prompt | reps |
|---|---|---|---|
| shared (cold=rep0, warm=rep1·2) | `g02/metrics/iquest14-shared-c5-15350.json` (동일 컨테이너·config) | 15,350 | 3 |
| unique (요청마다 선두 `uniq-<hex>`로 prefix 상이) | `g04/metrics/iquest14-unique-c5-15350.json` | 15,350 | 3 |

- shared 셀은 G02 확정 run을 그대로 근거로 쓰고 원자료를 `raw/shared-cell-*` 로 복사.
- unique body는 사본 harness에서 `uniq-<hex> + " the"*N` 으로 토큰 수 정확히 고정(선두 hex로 prefix 재사용 차단).

## 결과 — shared (3 rep, 각 5/5)

| rep | state | TTFT p95 (ms) | ITL p95 | prefill (tok/s) | KV peak | waiting | preempt | free_min |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | cold | 13,012.4 | 28.90 | 1,382.5 | 0.2067 | 0 | 0 | 382 |
| 1 | warm | 690.5 | 28.76 | 94,037.9 | 0.2206 | 0 | 0 | 380 |
| 2 | warm | 851.4 | 28.80 | 76,571.8 | 0.2128 | 0 | 0 | 282 |

## 결과 — unique (3 rep, 각 5/5)

| rep | state | TTFT p95 (ms) | ITL p95 | prefill (tok/s) | KV peak | waiting | preempt | free_min |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | cold | 98,434.6 | 38.05 | 417.4 | 0.99938 | 3 | 1 | 218 |
| 1 | warm | 97,865.4 | 38.00 | 420.3 | 0.99979 | 3 | 1 | 209 |
| 2 | warm | 90,557.6 | 37.48 | 463.7 | 0.99938 | 3 | 1 | 192 |

## APC 비교 (cache 효과)

| 지표 | shared | unique | 배수 |
|---|---:|---:|---:|
| TTFT p95 | 690~851 ms (warm), 13,012(cold) | 90,558~98,435 ms | **~100× (warm 기준)** |
| prefill tok/s | 76,572~94,038 (warm), 1,382(cold) | 417~464 | **~170~200× (warm)** |
| KV peak | 0.207~0.221 | 0.9994~0.9998 (포화) | — |
| waiting_max | 0 | 3 | — |
| preempt | 0 | 1/rep | — |

해석: IQuest int4는 KV pool 78,048토큰 대비 5×15,350=76,750이 98%로 **KV 포화** → unique에서는 preempt 1회·waiting 3·TTFT ~90-98 s. shared(prefix cache)에서는 KV 0.21·TTFT 0.7-0.9 s로 붕괴적 이득. G03(Ornith)와 같은 방향, IQuest가 KV 여유가 적어 unique가 더 극단적.

## D01 판정

- shared: prompt/output/success/concurrency/TTFT(≤25 s) PASS, **free 282~382 < 1,024 FAIL** → D01 FAIL(free).
- unique: success/propmt/output/concurrency PASS, **ttft p95 90~98 s > 25,000 FAIL**, **free FAIL** → D01 FAIL(ttft·free).

## 산출물

- shared: `raw/shared-cell-iquest14-shared-c5-15350.json`, `raw/shared-cell-summary.csv` (원본 `../g02-iquest14-baseline/metrics/`)
- unique: `metrics/iquest14-unique-c5-15350.json` / `-requests.csv` / `-summary.csv` / `-stream.jsonl`
- `metrics/nvidia-smi.csv`, `raw/nvidia-smi-15350.csv`, `raw/vllm-startup.log`
