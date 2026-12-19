# G12 — Ornith / IQuest batch × util 16 cell + best 3 reps

- run: `run_inst_af82cb368efc40538611_70`, task `w4b` (wave 1, profile write)
- 측정일: 2026-12-07 KST (raw 로그 타임스탬프), 문서 작성 2026-12-08 KST
- 모델/엔진: `vllm/vllm-openai:v0.19.1`, `localhost` 전용, A안(실험 vLLM 1개)
  - Ornith: `ornith-ai/Ornith-1.5-9B`, `--quantization bitsandbytes`(NF4), port `18011`, recorded prompt **15,340**, `--tool-call-parser qwen3_xml --reasoning-parser qwen3`
  - IQuest: `IQuest-Coder-V1-14B-Instruct-int4`(compressed-tensors W4A16), port `18012`, recorded prompt **15,350**, `--tool-call-parser qwen3_coder`
- 공통: `max-model-len 16384`, `max-num-seqs 5`, `kv-cache-dtype fp8`, `--enable-prefix-caching`, `max_tokens 1024`, shared prefix, cold=rep0/warm=rep1.., 5동시.
- **재실행 금지**: 이 문서는 기존 원자료를 재집계한 것이다. 16 cell과 best 3 reps를 다시 돌리지 않았다.

## 1. 16 cell (8 config × 2 reps)

| # | config | rep | state | success | TTFT p95 (ms) | ITL p95 (ms) | tok/s | prefill (tok/s) | KV peak | wait | preempt | free (MiB) | out p95 | D01 FAIL 항목 | d01 |
|---:|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| 1 | ornith b4096 u0.85 | 0 | cold | 5/5 | 8,907.4 | 86.52 | 45.66 | 7,840.2 | 0.2044 | 4 | 0 | 2,112 | 681.8 | output_tokens | FAIL |
| 2 | ornith b4096 u0.85 | 1 | warm | 5/5 | 1,383.2 | 86.30 | 35.64 | 16,569.2 | 0.2044 | 0 | 0 | 2,130 | 1,023.0 | — | **PASS** |
| 3 | ornith b4096 u0.90 | 0 | cold | 5/5 | 8,551.2 | 86.52 | 41.26 | 7,770.6 | 0.1609 | 4 | 0 | 1,314 | 874.8 | output_tokens | FAIL |
| 4 | ornith b4096 u0.90 | 1 | warm | 5/5 | 1,328.4 | 86.37 | 49.45 | 19,680.1 | 0.1609 | 0 | 0 | 1,314 | 890.4 | output_tokens | FAIL |
| 5 | ornith b8192 u0.85 | 0 | cold | 5/5 | 8,433.7 | 86.25 | 37.24 | 3,328.6 | 0.2044 | 4 | 0 | 1,226 | 954.6 | output_tokens | FAIL |
| 6 | ornith b8192 u0.85 | 1 | warm | 5/5 | 1,330.8 | 86.29 | 45.92 | 16,260.8 | 0.2044 | 0 | 0 | 1,244 | 801.6 | output_tokens | FAIL |
| 7 | ornith b8192 u0.90 | 0 | cold | 5/5 | 8,213.5 | 86.30 | 37.84 | 4,688.9 | 0.1652 | 4 | 0 | 428 | 1,023.8 | free_mib | FAIL |
| 8 | ornith b8192 u0.90 | 1 | warm | 5/5 | 1,620.5 | 86.40 | 47.64 | 15,089.1 | 0.1609 | 0 | 0 | 428 | 545.4 | output_tokens, free_mib | FAIL |
| 9 | iquest b4096 u0.85 | 0 | cold | 5/5 | 11,901.0 | 28.78 | 72.51 | 2,053.9 | 0.2034 | 4 | 0 | 490 | 1,024 | free_mib | FAIL |
| 10 | iquest b4096 u0.85 | 1 | warm | 5/5 | 709.3 | 28.96 | 124.72 | 100,837.5 | 0.2034 | 0 | 0 | 490 | 1,024 | free_mib | FAIL |
| 11 | iquest b4096 u0.90 | 0 | cold | 5/5 | 24,492.8 | 29.03 | 54.29 | 1,168.4 | 0.1701 | 4 | 0 | 87 | 991.2 | free_mib | FAIL |
| 12 | iquest b4096 u0.90 | 1 | warm | 5/5 | 935.2 | 28.95 | 113.54 | 78,564.7 | 0.1732 | 0 | 0 | 100 | 1,023.4 | free_mib | FAIL |
| 13 | iquest b8192 u0.85 | 0 | cold | 5/5 | 12,099.0 | 28.97 | 70.47 | 2,163.7 | 0.2400 | 0 | 0 | 382 | 945.8 | output_tokens, free_mib | FAIL |
| 14 | iquest b8192 u0.85 | 1 | warm | 5/5 | 707.9 | 28.59 | 126.56 | 164,687.1 | 0.2420 | 0 | 0 | 362 | 1,024 | free_mib | FAIL |
| 15 | iquest b8192 u0.90 | 0 | cold | 5/5 | 24,223.5 | 28.71 | 35.63 | 1,211.5 | 0.1884 | 0 | 0 | 27 | 882.4 | output_tokens, free_mib | FAIL |
| 16 | iquest b8192 u0.90 | 1 | warm | 5/5 | 728.3 | 29.03 | 74.75 | 98,882.2 | 0.1882 | 0 | 0 | 28 | 883.0 | output_tokens, free_mib | FAIL |

**16 cell 중 D01 PASS는 1개**(#2 ornith b4096/u0.85 warm rep). 나머지 15개는 FAIL이며, 실패 항목은 `free_mib`(전부) 또는 `output_tokens`(조기 stop으로 p95 < 972)다. TTFT p95는 16 cell 전부 ≤25,000 ms(최대 24,492.8 ms)로 통과했다.

## 2. best 3 reps (config별 재실행, 보존)

### 2.1 Ornith best — `b4096 u0.90`

| rep | state | success | TTFT p95 (ms) | ITL p95 (ms) | tok/s | prefill (tok/s) | KV peak | wait | preempt | free (MiB) | out p95 | D01 FAIL | d01 |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| 0 | cold | 5/5 | 8,541.5 | 86.56 | 42.82 | 7,862.5 | 0.1609 | 4 | 0 | 1,296 | 552.4 | output_tokens | FAIL |
| 1 | warm | 5/5 | 1,472.5 | 86.63 | 47.78 | 15,762.6 | 0.1609 | 0 | 0 | 1,314 | 767.8 | output_tokens | FAIL |
| 2 | warm | 5/5 | 1,339.6 | 86.52 | 43.49 | 21,327.9 | 0.1609 | 0 | 0 | 1,314 | 1,023.8 | — | **PASS** |

aggregate: success 15/15, ttft_p95 1,339.6–8,541.5 ms, itl_p95 86.52–86.63 ms, tok/s 42.82–47.78, free_min 1,296 MiB, `d01_all_reps_pass=false`.
D01: concurrency PASS, prompt 15,340 PASS(≥14,592), output FAIL(rep0/1 조기 stop; rep2 1,023.8 PASS), success PASS, TTFT PASS, free 1,296 PASS.

### 2.2 IQuest best — `b8192 u0.85`

| rep | state | success | TTFT p95 (ms) | ITL p95 (ms) | tok/s | prefill (tok/s) | KV peak | wait | preempt | free (MiB) | out p95 | D01 FAIL | d01 |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| 0 | cold | 5/5 | 12,142.6 | 28.76 | 60.73 | 2,178.2 | 0.2313 | 0 | 0 | 579 | 902.4 | output_tokens, free_mib | FAIL |
| 1 | warm | 5/5 | 647.1 | 28.69 | 132.82 | 161,642.0 | 0.2493 | 0 | 0 | 577 | 1,023.0 | free_mib | FAIL |
| 2 | warm | 5/5 | 684.2 | 28.16 | 105.46 | 218,915.8 | 0.2416 | 0 | 0 | 575 | 1,022.2 | free_mib | FAIL |

aggregate: success 15/15, ttft_p95 647.1–12,142.6 ms, itl_p95 28.16–28.76 ms, tok/s 60.73–132.82, free_min 575 MiB, `d01_all_reps_pass=false`.
D01: concurrency PASS, prompt 15,350 PASS(≥14,592), output FAIL(rep0) / PASS(rep1–2), success PASS, TTFT PASS, **free 575–579 MiB FAIL**.

## 3. 해석

1. **batch/util 튜닝으로 D01을 통과한 셀은 ornith b4096/u0.85 warm 1개뿐**이다. free_mib는 util 0.85여도 ornith 2,112–2,130 MiB(통과), iquest 362–490 MiB(실패)로 모델 크기 차이가 지배한다.
2. IQuest는 util 0.90에서 free가 27–100 MiB까지 내려가고 cold TTFT가 24.2–24.5 s로 D01 경계(25 s)에 근접했다. util 0.85가 안전하다.
3. Ornith는 `output_tokens` 조기 stop이 D01 실패의 주 원인이다(max_tokens 1,024를 채우지 않음). TTFT/ITL/free는 b4096/u0.85에서 D01을 만족한다.
4. prefill은 cold에서 1,168–7,840 tok/s, warm에서 최대 218,916 tok/s(클라이언트 추정, prefix cache 이득). cold/warm 차이가 10–100×다.

## 4. 원자료 경로 (전부 보존)

- metrics JSON: `metrics/g12-{ornith,iquest}-b{4096,8192}-u{085,090}.json` (8개), `metrics/g12-{ornith-best-b4096-u090,iquest-best-b8192-u085}-r3.json` (2개)
- requests/summary CSV, stream JSONL: 같은 `metrics/` 접두어
- raw: `raw/bench-g12-*.stdout.txt`, `raw/bench-g12-*.stderr.txt`, `raw/compose-g12-*.yml`, `raw/container-inspect-*.json`, `raw/nvidia-smi-{pre,up,post}-*.csv`
- GPU 통합 샘플: `metrics/nvidia-smi.csv`
- D01 임계: `scripts/experiments/bench_5x15k.py:77-82` (streams 5, prompt 15360, output 1024, ttft 25000, free 1024)

## 5. A안·프로덕션 복구

- 측정 후 실험 컨테이너는 `down`, 프로덕션 `local-llm-vllm`은 `start` 상태다.
- 작성 시점 확인: `docker ps`의 vLLM 실행 컨테이너 = `local-llm-vllm` **1개**, `Up (healthy)`; `curl 127.0.0.1:18000/health` = **200**; `nvidia-smi` used 14,992 MiB / 16,311 MiB.
- `infra/docker-compose.yml`, `infra/.env`, `infra/litellm/config.yaml` 수정 없음. git 변경 없음.
