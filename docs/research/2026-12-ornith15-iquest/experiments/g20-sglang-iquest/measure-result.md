# G20 SGLang v0.5.9 + IQuest-14B int4 - warm 1-rep measurement

| item | value |
|---|---|
| label | g20-iquest-sglang-b8192-u085-r1 |
| prompt_tokens nominal | 15200 |
| http_400_seen | False |
| retried_with_15000 | False |
| warmup_done (excluded) | True |
| rep_done | True |
| bench_exit | prefix: target=15200 recorded=15200 |

## Measured rep

| rep | cache | output p95 | TTFT p95 | free MiB | success | D01 overall |
|---|---|---|---|---|---|---|
| 0 | warm | 1024.00 | 597.85 | 875 | 5/5 | False |

## D01 six axes

| axis | value | threshold | pass |
|---|---|---|---|
| concurrency | 5.00 | 5.00 | True |
| prompt_tokens | 15200.00 | 15360.00 | True |
| output_tokens | 1024.00 | 1024.00 | True |
| success | 1.00 | 1.00 | True |
| ttft_p95 | 597.85 | 25000.00 | True |
| free_mib | 875.00 | 1024.00 | False |

## finally recovery

| item | value |
|---|---|
| exp_down | True |
| prod_start | True |
| prod_healthy | True |
| prod_health_code | 200 |
| prod_recovered | True |
| finished_at | 2026-12-09T17:16:12.3695642+09:00 |

raw logs: raw/bench-warmup.stdout.txt, raw/bench-r1*.stdout.txt, raw/compose-up-measure.log, raw/compose-down-measure.log, raw/prod-start-measure.txt, raw/docker-ps-post-measure.txt, raw/nvidia-smi-post-measure.csv
