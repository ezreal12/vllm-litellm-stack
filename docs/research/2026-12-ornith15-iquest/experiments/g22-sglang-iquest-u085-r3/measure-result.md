# G22 SGLang v0.5.9 + IQuest-14B int4 (mem-fraction 0.85) - warm 3-rep measurement

| item | value |
|---|---|
| label | g22-iquest-sglang-b8192-u085-r3 |
| prompt_tokens nominal | 15200 |
| warmup_done (excluded) | True |
| warmup_exit | 0 |
| reps_done | 3/3 |
| aggregate all-reps pass | False |

## Reps

| rep | cache | output p95 | TTFT p95 | free MiB | success | D01 overall |
|---|---|---|---|---|---|---|
| 0 | warm | 936.20 | 588.68 | 1651 | 5/5 | False |
| 1 | warm | 947.00 | 409.77 | 1633 | 5/5 | False |
| 2 | warm | 937.40 | 416.17 | 1649 | 5/5 | False |

## D01 six axes

| rep | axis | value | threshold | pass |
|---|---|---|---|---|
| 0 | concurrency | 5.00 | 5.00 | True |
| 0 | prompt_tokens | 15200.00 | 15360.00 | True |
| 0 | output_tokens | 936.20 | 1024.00 | False |
| 0 | success | 1.00 | 1.00 | True |
| 0 | ttft_p95 | 588.68 | 25000.00 | True |
| 0 | free_mib | 1651.00 | 1024.00 | True |
| 1 | concurrency | 5.00 | 5.00 | True |
| 1 | prompt_tokens | 15200.00 | 15360.00 | True |
| 1 | output_tokens | 947.00 | 1024.00 | False |
| 1 | success | 1.00 | 1.00 | True |
| 1 | ttft_p95 | 409.77 | 25000.00 | True |
| 1 | free_mib | 1633.00 | 1024.00 | True |
| 2 | concurrency | 5.00 | 5.00 | True |
| 2 | prompt_tokens | 15200.00 | 15360.00 | True |
| 2 | output_tokens | 937.40 | 1024.00 | False |
| 2 | success | 1.00 | 1.00 | True |
| 2 | ttft_p95 | 416.17 | 25000.00 | True |
| 2 | free_mib | 1649.00 | 1024.00 | True |

## Per-rep detail

| rep | label | prompt | http_400_seen | retried_15000 | bench_exit | json | error |
|---|---|---|---|---|---|---|---|
| 0 | g22-iquest-sglang-b8192-u085-r3-rep0 | 15200 | False | False | 0 | g22-iquest-sglang-b8192-u085-r3-rep0.json |  |
| 1 | g22-iquest-sglang-b8192-u085-r3-rep1 | 15200 | False | False | 0 | g22-iquest-sglang-b8192-u085-r3-rep1.json |  |
| 2 | g22-iquest-sglang-b8192-u085-r3-rep2 | 15200 | False | False | 0 | g22-iquest-sglang-b8192-u085-r3-rep2.json |  |

## finally recovery

| item | value |
|---|---|
| exp_down | True |
| prod_start | True |
| prod_healthy | True |
| prod_health_code | 200 |
| prod_recovered | True |
| finished_at | 2026-12-09T18:18:15.2334251+09:00 |

raw logs: raw/bench-warmup.stdout.txt, raw/bench-rep*.stdout.txt, raw/compose-up-run.log, raw/compose-down-run.log, raw/prod-start-run.txt, raw/docker-ps-post-run.txt, raw/nvidia-smi-post-run.csv, raw/result-run.json
