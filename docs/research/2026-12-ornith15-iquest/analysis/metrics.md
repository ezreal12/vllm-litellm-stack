# A01 metrics — G01~G13 원자료 기반 성능 표

- task **w5** (wave 2, profile write), run `run_inst_af82cb368efc40538611_70`, 작성 2026-12-08 KST
- 입력: `experiments/g01`~`g13`의 summary.md와 metrics JSON/CSV **원자료만** 인용했다. 요약만으로 수치를 만들지 않았고, 실행하지 않은 값은 `BLOCKED`/`N/A`로 둔다.
- 표기: `[raw:경로]`=원자료, `[파일:경로]`=이 턴에 읽은 요약 문서, `계산`=산술, `N/A`=미측정.
- 고정 부하: 5동시, `max_tokens=1,024`, `temperature=0`, shared prefix, cold=rep0/warm=rep1.. (unique 셀 제외), `localhost` 전용, vLLM 컨테이너 ≤1(A안).
- D01 임계: 동시성 5, prompt ≥14,592(15,360의 95%), output p95 ≥972(1,024의 95%), success ≥0.999, TTFT p95 ≤25,000 ms, free ≥1,024 MiB. free 미달은 중단이 아니라 **D01 FAIL**이다.

## 0. G번호 정합 (중요)

이 조사의 `matrix.md`는 사전등록 라벨(예: matrix G01=Ornith NVFP4 v0.20.2)을 썼으나, 실제 실행은 이미지/자산 제약으로 **vLLM 0.19.1 + 로컬 자산**으로 대체되었다. 아래 표의 G번호는 **실제 실행 디렉토리 `experiments/gNN-*` 및 w5 지시**를 따른다. matrix.md 사전등록 라벨과 다르므로, 결정·인용 시 이 문서의 G번호를 정본으로 쓴다.

| G | 실제 실행 (디렉토리) | matrix.md 사전등록 라벨(참고) |
|---|---|---|
| G01 | Ornith-1.5-9B bnb NF4, vLLM 0.19.1, shared baseline | G01 Ornith NVFP4 v0.20.2 |
| G02 | IQuest-14B int4, vLLM 0.19.1, shared baseline | G06 IQuest int4 |
| G03 | Ornith APC(shared vs unique) | G03 ctx 32768(대체) |
| G04 | IQuest APC(shared vs unique) | G07 batch4096(대체) |
| G05 | Ornith + SGLang v0.5.9 | G10 SGLang Ornith |
| G06 | IQuest + SGLang v0.5.9 | G11 SGLang IQuest |
| G07 | Ornith vLLM 0.19.1 vs 0.20.2 A/B | G04 v0.19.1(대체) |
| G08 | IQuest vLLM 0.19.1 vs 0.20.2 A/B | G09 v0.19.1 r3(대체) |
| G09 | Ornith GGUF Q4_K_M | G13 GGUF |
| G10 | Ornith NVFP4(modelopt) | G01/G02 NVFP4 |
| G11 | Ornith + DFlash draft(speculative) | G12 DFlash |
| G12 | batch×util 16 cell + best 3 reps | G02/G07 batch·util |
| G13 | IQuest int4 + fast tokenizer(`/tok/fast`) | (신규) |

## 1. D01 마스터 표 (G01~G13)

| G | 실험 (모델/엔진/모드) | 상태 | reps | TTFT p95 min–max (ms) | ITL p95 (ms) | prefill (tok/s) | KV peak | wait max | preempt | free min (MiB) | success | D01 | 원자료 |
|---|---|---|---:|---|---:|---|---:|---:|---:|---:|---|---|---|
| G01 | Ornith bnb NF4 / v0.19.1 / shared 15,340 | 측정 | 3 (15/15) | 1,343.3–1,656.3 | 86.86–87.23 | 15,027–19,680 | 0.1609 | 0 | 0 | 257 | 15/15 | **FAIL(free)** | `experiments/g01-ornith15-baseline/metrics/ornith15-shared-c5-15340.json` |
| G02 | IQuest int4 / v0.19.1 / shared 15,350 | 측정 | 3 (15/15) | 690.5–13,012.4 | 28.76–28.90 | 1,382–94,038 | 0.2067–0.2206 | 0 | 0 | 282 | 15/15 | **FAIL(free)** | `experiments/g02-iquest14-baseline/metrics/iquest14-shared-c5-15350.json` |
| G03a | Ornith APC shared | 측정 | 3 (15/15) | 1,343.3–1,656.3 | 86.86–87.23 | 15,027–19,680 | 0.1609 | 0 | 0 | 257 | 15/15 | **FAIL(free)** | `experiments/g01-ornith15-baseline/metrics/ornith15-shared-c5-15340.json` |
| G03b | Ornith APC unique | 측정 | 3 (15/15) | 28,321.0–28,414.2 | 87.94–88.17 | 1,431–1,557 | 0.4000–0.4043 | 4 | 0 | 256 | 15/15 | **FAIL(ttft·free)** | `experiments/g03-ornith-apc/metrics/ornith15-unique-c5-15340b.json` |
| G04a | IQuest APC shared | 측정 | 3 (15/15) | 690.5–13,012.4 | 28.76–28.90 | 1,382–94,038 | 0.2067–0.2206 | 0 | 0 | 282 | 15/15 | **FAIL(free)** | `experiments/g02-iquest14-baseline/metrics/iquest14-shared-c5-15350.json` |
| G04b | IQuest APC unique | 측정 | 3 (15/15) | 90,557.6–98,434.6 | 37.48–38.05 | 417–464 | 0.9994–0.9998 | 3 | 1 | 192 | 15/15 | **FAIL(ttft·free)** | `experiments/g04-iquest-apc/metrics/iquest14-unique-c5-15350.json` |
| G05 | Ornith + SGLang v0.5.9 | **BLOCKED** | 0 | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | **N/A** | `experiments/g05-ornith-sglang/metrics/blocked.json` |
| G06 | IQuest + SGLang v0.5.9 | **BLOCKED** | 0 | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | **N/A** | `experiments/g06-iquest-sglang/metrics/blocked.json` |
| G07 | Ornith v0.19.1 vs v0.20.2 A/B | **BLOCKED** | 0 | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | **N/A** | `experiments/g07-ornith-vllm0202/metrics/blocked.json` |
| G08 | IQuest v0.19.1 vs v0.20.2 A/B | **BLOCKED** | 0 | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | **N/A** | `experiments/g08-iquest-vllm0202/metrics/blocked.json` |
| G09 | Ornith GGUF Q4_K_M | **BLOCKED** | 0 | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | **N/A** | `experiments/g09-ornith-gguf/metrics/blocked.json` |
| G10 | Ornith NVFP4 (modelopt) | **BLOCKED** | 0 | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | **N/A** | `experiments/g10-ornith-nvfp4/metrics/blocked.json` |
| G11 | Ornith + DFlash draft | **BLOCKED** | 0 | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | **N/A** | `experiments/g11-ornith-dflash/metrics/blocked.json` |
| G12 | batch×util 16 cell | 측정 | 8 cfg×2 (80/80) | 1,328.4–24,492.8 | 28.59–86.52 | 1,168–164,687 | 0.1609–0.2420 | 0–4 | 0 | 27 | 80/80 | **cell PASS 1/16** | `experiments/g12-batch-util/metrics/g12-*.json` |
| G12b1 | Ornith best 3 reps (b4096 u0.90) | 측정 | 3 (15/15) | 1,339.6–8,541.5 | 86.52–86.63 | 7,863–21,328 | 0.1609 | 0–4 | 0 | 1,296 | 15/15 | **FAIL(3rep)** | `experiments/g12-batch-util/metrics/cycle-g12-ornith-best-b4096-u090-r3.json` |
| G12b2 | IQuest best 3 reps (b8192 u0.85) | 측정 | 3 (15/15) | 647.1–12,142.6 | 28.16–28.76 | 2,178–218,916 | 0.2313–0.2493 | 0 | 0 | 575 | 15/15 | **FAIL(free)** | `experiments/g12-batch-util/metrics/cycle-g12-iquest-best-b8192-u085-r3.json` |
| G13 | IQuest int4 + fast tokenizer | 측정 | 3 (15/15) | 305.0–11,774.1 | 28.81–28.88 | 2,745–143,076 | 0.2096–0.2235 | 0 | 0 | 237 | 15/15 | **FAIL(free)** | `experiments/g13-iquest-fast-tokenizer/metrics/g13-iquest-fast2.json` |

**요약: 3-rep 전부 D01 통과한 구성은 없다.** 측정된 9개 arm(G01,G02,G03x2,G04x2,G12b1,G12b2,G13)은 모두 `free`(일부 `ttft`·`output`)에서 D01 FAIL이다. G05~G11은 BLOCKED.

## 2. G01 — Ornith bnb NF4 (v0.19.1, shared 15,340)

| rep | state | succ | TTFT p50 | TTFT p95 | ITL p95 | tok/s | prefill | KV peak | wait | preempt | free min | out p95 | D01 |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 0 | cold | 5/5 | 1,654.5 | 1,656.3 | 87.14 | 52.14 | 15,027 | 0.1609 | 0 | 0 | 276 | 1,024 | FAIL(free) |
| 1 | warm | 5/5 | 1,336.9 | 1,343.3 | 87.23 | 43.51 | 19,680 | 0.1609 | 0 | 0 | 257 | 1,024 | FAIL(free) |
| 2 | warm | 5/5 | 1,416.7 | 1,418.5 | 86.86 | 43.15 | 15,734 | 0.1609 | 0 | 0 | 275 | 1,024 | FAIL(free) |

- 원자료: `experiments/g01-ornith15-baseline/metrics/ornith15-shared-c5-15340.json`, `...-summary.csv`, `...-requests.csv`, `...-stream.jsonl`, `metrics/nvidia-smi.csv`
- 기동: model load 7.8 GiB / 18.2 s, KV pool 60,192 tok (`g01/raw/vllm-startup.log`). 계측 사본: `.opencode/state/ornith15-iquest/bench_5x15k_fix.py` (원본 미수정).

## 3. G02 — IQuest int4 (v0.19.1, shared 15,350)

| rep | state | succ | TTFT p50 | TTFT p95 | ITL p95 | tok/s | prefill | KV peak | wait | preempt | free min | out p95 | D01 |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 0 | cold | 5/5 | 13,008.7 | 13,012.4 | 28.90 | 46.86 | 1,382 | 0.2067 | 0 | 0 | 382 | 1,024 | FAIL(free) |
| 1 | warm | 5/5 | 513.6 | 690.5 | 28.76 | 95.74 | 94,038 | 0.2206 | 0 | 0 | 380 | 1,024 | FAIL(free) |
| 2 | warm | 5/5 | 847.4 | 851.4 | 28.80 | 83.29 | 76,572 | 0.2128 | 0 | 0 | 282 | 1,024 | FAIL(free) |

- 원자료: `experiments/g02-iquest14-baseline/metrics/iquest14-shared-c5-15350.json`, `...-summary.csv`, `...-requests.csv`, `...-stream.jsonl`, `metrics/nvidia-smi.csv`
- 기동: weights 8.1 GiB / 9.9 s, KV 4.17 GiB / 78,048 tok / 4.76x@16K (`g02/raw/vllm-startup.log`).

## 4. G03 — Ornith APC (shared vs unique)

| cell | rep | state | succ | TTFT p95 | ITL p95 | prefill | KV peak | wait | preempt | free min | D01 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| shared | 0 | cold | 5/5 | 1,656.3 | 87.14 | 15,027 | 0.1609 | 0 | 0 | 276 | FAIL(free) |
| shared | 1 | warm | 5/5 | 1,343.3 | 87.23 | 19,680 | 0.1609 | 0 | 0 | 257 | FAIL(free) |
| shared | 2 | warm | 5/5 | 1,418.5 | 86.86 | 15,734 | 0.1609 | 0 | 0 | 275 | FAIL(free) |
| unique | 0 | cold | 5/5 | 28,321.0 | 88.13 | 1,557 | 0.4043 | 4 | 0 | 274 | FAIL(ttft·free) |
| unique | 1 | warm | 5/5 | 28,384.8 | 87.94 | 1,556 | 0.4000 | 4 | 0 | 256 | FAIL(ttft·free) |
| unique | 2 | warm | 5/5 | 28,414.2 | 88.17 | 1,431 | 0.4043 | 4 | 0 | 274 | FAIL(ttft·free) |

- 원자료: shared=`g01/metrics/ornith15-shared-c5-15340.json`, unique=`experiments/g03-ornith-apc/metrics/ornith15-unique-c5-15340b.json` (+`-summary.csv`)
- APC 효과: TTFT p95 18~21×, prefill 10~13× (shared 우위). waiting 0→4, KV 0.16→0.40.

## 5. G04 — IQuest APC (shared vs unique)

| cell | rep | state | succ | TTFT p95 | ITL p95 | prefill | KV peak | wait | preempt | free min | D01 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| shared | 0 | cold | 5/5 | 13,012.4 | 28.90 | 1,383 | 0.2067 | 0 | 0 | 382 | FAIL(free) |
| shared | 1 | warm | 5/5 | 690.5 | 28.76 | 94,038 | 0.2206 | 0 | 0 | 380 | FAIL(free) |
| shared | 2 | warm | 5/5 | 851.4 | 28.80 | 76,572 | 0.2128 | 0 | 0 | 282 | FAIL(free) |
| unique | 0 | cold | 5/5 | 98,434.6 | 38.05 | 417 | 0.99938 | 3 | 1 | 218 | FAIL(ttft·free) |
| unique | 1 | warm | 5/5 | 97,865.4 | 38.00 | 420 | 0.99979 | 3 | 1 | 209 | FAIL(ttft·free) |
| unique | 2 | warm | 5/5 | 90,557.6 | 37.48 | 464 | 0.99938 | 3 | 1 | 192 | FAIL(ttft·free) |

- 원자료: shared=`g02/metrics/iquest14-shared-c5-15350.json`, unique=`experiments/g04-iquest-apc/metrics/iquest14-unique-c5-15350.json` (+`-summary.csv`)
- APC 효과: TTFT warm 기준 ~100×, prefill ~170~200×. unique는 KV 포화(0.9994~0.9998)·preempt 1/rep·waiting 3.

## 6. G12 — batch × util 16 cell + best 3 reps

### 6.1 16 cell (8 config × 2 reps, cold/warm)

| # | config | rep | state | succ | TTFT p95 | ITL p95 | tok/s | prefill | KV peak | wait | preempt | free | out p95 | D01 | 원자료 |
|---:|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| 1 | ornith b4096 u0.85 | 0 | cold | 5/5 | 8,907.4 | 86.52 | 45.66 | 7,840 | 0.2044 | 4 | 0 | 2,112 | 681.8 | FAIL(output) | `g12-ornith-b4096-u085.json` |
| 2 | ornith b4096 u0.85 | 1 | warm | 5/5 | 1,383.2 | 86.30 | 35.64 | 16,569 | 0.2044 | 0 | 0 | 2,130 | 1,023.0 | **PASS** | `g12-ornith-b4096-u085.json` |
| 3 | ornith b4096 u0.90 | 0 | cold | 5/5 | 8,551.2 | 86.52 | 41.26 | 7,771 | 0.1609 | 4 | 0 | 1,314 | 874.8 | FAIL(output) | `g12-ornith-b4096-u090.json` |
| 4 | ornith b4096 u0.90 | 1 | warm | 5/5 | 1,328.4 | 86.37 | 49.45 | 19,680 | 0.1609 | 0 | 0 | 1,314 | 890.4 | FAIL(output) | `g12-ornith-b4096-u090.json` |
| 5 | ornith b8192 u0.85 | 0 | cold | 5/5 | 8,433.7 | 86.25 | 37.24 | 3,329 | 0.2044 | 4 | 0 | 1,226 | 954.6 | FAIL(output) | `g12-ornith-b8192-u085.json` |
| 6 | ornith b8192 u0.85 | 1 | warm | 5/5 | 1,330.8 | 86.29 | 45.92 | 16,261 | 0.2044 | 0 | 0 | 1,244 | 801.6 | FAIL(output) | `g12-ornith-b8192-u085.json` |
| 7 | ornith b8192 u0.90 | 0 | cold | 5/5 | 8,213.5 | 86.30 | 37.84 | 4,689 | 0.1652 | 4 | 0 | 428 | 1,023.8 | FAIL(free) | `g12-ornith-b8192-u090.json` |
| 8 | ornith b8192 u0.90 | 1 | warm | 5/5 | 1,620.5 | 86.40 | 47.64 | 15,089 | 0.1609 | 0 | 0 | 428 | 545.4 | FAIL(output·free) | `g12-ornith-b8192-u090.json` |
| 9 | iquest b4096 u0.85 | 0 | cold | 5/5 | 11,901.0 | 28.78 | 72.51 | 2,054 | 0.2034 | 4 | 0 | 490 | 1,024 | FAIL(free) | `g12-iquest-b4096-u085.json` |
| 10 | iquest b4096 u0.85 | 1 | warm | 5/5 | 709.3 | 28.96 | 124.72 | 100,838 | 0.2034 | 0 | 0 | 490 | 1,024 | FAIL(free) | `g12-iquest-b4096-u085.json` |
| 11 | iquest b4096 u0.90 | 0 | cold | 5/5 | 24,492.8 | 29.03 | 54.29 | 1,168 | 0.1701 | 4 | 0 | 87 | 991.2 | FAIL(free) | `g12-iquest-b4096-u090.json` |
| 12 | iquest b4096 u0.90 | 1 | warm | 5/5 | 935.2 | 28.95 | 113.54 | 78,565 | 0.1732 | 0 | 0 | 100 | 1,023.4 | FAIL(free) | `g12-iquest-b4096-u090.json` |
| 13 | iquest b8192 u0.85 | 0 | cold | 5/5 | 12,099.0 | 28.97 | 70.47 | 2,164 | 0.2400 | 0 | 0 | 382 | 945.8 | FAIL(output·free) | `g12-iquest-b8192-u085.json` |
| 14 | iquest b8192 u0.85 | 1 | warm | 5/5 | 707.9 | 28.59 | 126.56 | 164,687 | 0.2420 | 0 | 0 | 362 | 1,024 | FAIL(free) | `g12-iquest-b8192-u085.json` |
| 15 | iquest b8192 u0.90 | 0 | cold | 5/5 | 24,223.5 | 28.71 | 35.63 | 1,212 | 0.1884 | 0 | 0 | 27 | 882.4 | FAIL(output·free) | `g12-iquest-b8192-u090.json` |
| 16 | iquest b8192 u0.90 | 1 | warm | 5/5 | 728.3 | 29.03 | 74.75 | 98,882 | 0.1882 | 0 | 0 | 28 | 883.0 | FAIL(output·free) | `g12-iquest-b8192-u090.json` |

- 경로 접두어: `experiments/g12-batch-util/metrics/` (표의 원자료 열은 그 아래 파일명).
- **16 cell 중 D01 PASS는 1개** (#2 ornith b4096/u0.85 warm). 나머지 15개 FAIL. 실패 축: `free`(전부)·`output_tokens`(조기 stop)·`ttft`(전부 통과, 최대 24,492.8 ms).

### 6.2 best 3 reps

| config | rep | state | succ | TTFT p95 | ITL p95 | tok/s | prefill | KV peak | wait | preempt | free | out p95 | D01 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| ornith b4096 u0.90 | 0 | cold | 5/5 | 8,541.5 | 86.56 | 42.82 | 7,863 | 0.1609 | 4 | 0 | 1,296 | 552.4 | FAIL(output) |
| ornith b4096 u0.90 | 1 | warm | 5/5 | 1,472.5 | 86.63 | 47.78 | 15,763 | 0.1609 | 0 | 0 | 1,314 | 767.8 | FAIL(output) |
| ornith b4096 u0.90 | 2 | warm | 5/5 | 1,339.6 | 86.52 | 43.49 | 21,328 | 0.1609 | 0 | 0 | 1,314 | 1,023.8 | **PASS** |
| iquest b8192 u0.85 | 0 | cold | 5/5 | 12,142.6 | 28.76 | 60.73 | 2,178 | 0.2313 | 0 | 0 | 579 | 902.4 | FAIL(output·free) |
| iquest b8192 u0.85 | 1 | warm | 5/5 | 647.1 | 28.69 | 132.82 | 161,642 | 0.2493 | 0 | 0 | 577 | 1,023.0 | FAIL(free) |
| iquest b8192 u0.85 | 2 | warm | 5/5 | 684.2 | 28.16 | 105.46 | 218,916 | 0.2416 | 0 | 0 | 575 | 1,022.2 | FAIL(free) |

- 원자료: ornith=`experiments/g12-batch-util/metrics/cycle-g12-ornith-best-b4096-u090-r3.json` (+`g12-ornith-best-b4096-u090-r3-{requests,summary}.csv`), iquest=`.../cycle-g12-iquest-best-b8192-u085-r3.json` (+`-summary.csv`)
- cycle JSON 요약: ornith `valid_reps=3, ttft_p95_max=8,541.5, free_min=1,296, preempt_max=0, prod_recovered=true`; iquest `valid_reps=3, ttft_p95_max=12,142.6, free_min=575, preempt_max=0, prod_recovered=true`.
- **주의**: 16-cell 유일 PASS는 ornith b4096/**u0.85** warm 1회였으나, best 3 reps는 ornith b4096/**u0.90**으로 수행되어 3-rep D01 PASS는 확보되지 않았다. free는 1,296 MiB로 PASS지만 output p95가 rep0/1에서 미달이다. (G12 재실행 금지 지시에 따라 재측정하지 않았다.)

## 7. G13 — IQuest int4 + fast tokenizer (v0.19.1)

| rep | state | succ | TTFT p50 | TTFT p95 | ITL p95 | tok/s | prefill | KV peak | wait | preempt | free min | out p95 | D01 |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 0 | cold | 5/5 | 11,772.7 | 11,774.1 | 28.81 | 79.58 | 2,745 | 0.2235 | 0 | 0 | 239 | 1,024 | FAIL(free) |
| 1 | warm | 5/5 | 512.5 | 520.9 | 28.83 | 98.25 | 84,521 | 0.2096 | 0 | 0 | 239 | 1,024 | FAIL(free) |
| 2 | warm | 5/5 | 228.7 | 305.0 | 28.88 | 120.40 | 143,076 | 0.2231 | 0 | 0 | 237 | 1,024 | FAIL(free) |

- 원자료: `experiments/g13-iquest-fast-tokenizer/metrics/g13-iquest-fast2.json`, `...-summary.csv`, `...-requests.csv`, `...-stream.jsonl`, `metrics/nvidia-smi.csv`, `raw/vllm-g13-iquest-fast{,2}.log`
- 1차 실패(마운트 경로 `/tok/fast` 부재 → HFValidationError) 후 1회 재기동으로 3 reps 성공. 3차 없음(재시도 1회 규칙).
- G02 대비(통제된 A/B 아님): TTFT p95 warm −24.6%/−64.2%, tok/s +2.6%/+44.6%, free 282→237 MiB. D01은 여전히 free 단일 FAIL.

## 8. G05~G11 — BLOCKED 원자료

| G | 차단 사유 | 시도/증거 | 원자료 |
|---|---|---|---|
| G05 | SGLang `v0.5.9` 이미지 pull 불가(Windows credential helper) | A0~A8 시도, hello-world도 동일 오류 | `experiments/g05-ornith-sglang/metrics/blocked.json`, `raw/pull-attempt.log` |
| G06 | 동일 이미지 pull 불가 | 동일 | `experiments/g06-iquest-sglang/metrics/blocked.json`, `raw/pull-attempt.log` |
| G07 | vLLM `v0.20.2` 이미지 pull 불가 | 동일 | `experiments/g07-ornith-vllm0202/metrics/blocked.json`, `raw/pull-attempt.log` |
| G08 | 동일 이미지 pull 불가 | 동일 | `experiments/g08-iquest-vllm0202/metrics/blocked.json`, `raw/pull-attempt.log` |
| G09 | GGUF Q4_K_M 자산 로컬 부재 | `probe-assets`/`probe-files` 공백, v0.20.2 pull 불가 | `experiments/g09-ornith-gguf/metrics/blocked.json`, `raw/blocked-evidence.txt` |
| G10 | NVFP4 자산 로컬 부재 | 동일 | `experiments/g10-ornith-nvfp4/metrics/blocked.json`, `raw/blocked-evidence.txt` |
| G11 | DFlash draft 자산 로컬 부재 | 동일 | `experiments/g11-ornith-dflash/metrics/blocked.json`, `raw/blocked-evidence.txt` |

- 공통 blocker 원문: `error getting credentials - err: exit status 1, out: A specified logon session does not exist. It may already have been terminated.` (`g05/metrics/blocked.json:9`). A3(hello-world)·A4(credential helper)도 실패 → 이미지·레지스트리 특정 문제가 아님.
- A안 복구 공통 확인: `local-llm-vllm` 1개 healthy, `/health=200`, 동시 vLLM 2개 0회, 실험 컨테이너 기동 0회(G05~G08). G09~G11은 프로덕션 used 14,992/16,311 MiB.

## 9. 원자료 색인 (전체)

- G01: `experiments/g01-ornith15-baseline/{summary.md,metrics/,raw/}`
- G02: `experiments/g02-iquest14-baseline/{summary.md,metrics/,raw/}`
- G03: `experiments/g03-ornith-apc/{summary.md,metrics/,raw/}`
- G04: `experiments/g04-iquest-apc/{summary.md,metrics/,raw/}`
- G05~G08: `experiments/g0{5,6,7,8}-*/{summary.md,metrics/blocked.json,raw/pull-attempt.log}`
- G09~G11: `experiments/g{09,10,11}-*/{summary.md,metrics/blocked.json,raw/blocked-evidence.txt}`
- G12: `experiments/g12-batch-util/{summary.md,metrics/cycle-*.json,metrics/g12-*.json,raw/}`
- G13: `experiments/g13-iquest-fast-tokenizer/{summary.md,metrics/,raw/}`
- 하네스: `scripts/experiments/bench_5x15k.py`, 계측 사본 `.opencode/state/ornith15-iquest/bench_5x15k_fix.py`
