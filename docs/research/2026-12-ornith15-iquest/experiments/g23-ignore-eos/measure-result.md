# G23 SGLang v0.5.9 + IQuest-14B int4 (mem-fraction 0.85) - ignore_eos warm 3-rep measurement

| item | value |
|---|---|
| label | g23-ignore-eos |
| prompt_tokens nominal | 15200 |
| ignore_eos | True (payload ignore_eos=true) |
| warmup_done (excluded) | True |
| warmup_exit | 0 |
| reps_done | 3/3 |
| aggregate all-reps pass | True |

## Reps

| rep | cache | output p95 | TTFT p95 | free MiB | success | D01 overall |
|---|---|---|---|---|---|---|
| 0 | warm | 1024.00 | 720.83 | 1637 | 5/5 | True |
| 1 | warm | 1023.60 | 384.52 | 1637 | 5/5 | True |
| 2 | warm | 1023.80 | 509.85 | 1637 | 5/5 | True |

## D01 six axes

| rep | axis | value | threshold | pass |
|---|---|---|---|---|
| 0 | concurrency | 5.00 | 5.00 | True |
| 0 | prompt_tokens | 15200.00 | 15360.00 | True |
| 0 | output_tokens | 1024.00 | 1024.00 | True |
| 0 | success | 1.00 | 1.00 | True |
| 0 | ttft_p95 | 720.83 | 25000.00 | True |
| 0 | free_mib | 1637.00 | 1024.00 | True |
| 1 | concurrency | 5.00 | 5.00 | True |
| 1 | prompt_tokens | 15200.00 | 15360.00 | True |
| 1 | output_tokens | 1023.60 | 1024.00 | True |
| 1 | success | 1.00 | 1.00 | True |
| 1 | ttft_p95 | 384.52 | 25000.00 | True |
| 1 | free_mib | 1637.00 | 1024.00 | True |
| 2 | concurrency | 5.00 | 5.00 | True |
| 2 | prompt_tokens | 15200.00 | 15360.00 | True |
| 2 | output_tokens | 1023.80 | 1024.00 | True |
| 2 | success | 1.00 | 1.00 | True |
| 2 | ttft_p95 | 509.85 | 25000.00 | True |
| 2 | free_mib | 1637.00 | 1024.00 | True |

## Aggregate

| item | value |
|---|---|
| reps_done | 3/3 |
| aggregate all-reps pass | True |
| success total | 15/15 |
| output p95 min..max | 1023.60..1024.00 |
| TTFT p95 min..max | 384.52..720.83 |
| free MiB min | 1637 |

## Per-rep detail

| rep | label | prompt | http_400_seen | retried_15000 | bench_exit | json | error |
|---|---|---|---|---|---|---|---|
| 0 | g23-ignore-eos-rep0 | 15200 | False | False | 0 | g23-ignore-eos-rep0.json |  |
| 1 | g23-ignore-eos-rep1 | 15200 | False | False | 0 | g23-ignore-eos-rep1.json |  |
| 2 | g23-ignore-eos-rep2 | 15200 | False | False | 0 | g23-ignore-eos-rep2.json |  |

## finally recovery

| item | value |
|---|---|
| exp_down | True |
| prod_start | True |
| prod_healthy | True |
| prod_health_code | 200 |
| prod_recovered | True |
| finished_at | 2026-12-09T19:24:18.2660097+09:00 |

raw logs: raw/bench-warmup.stdout.txt, raw/bench-rep*.stdout.txt, raw/compose-up-run.log, raw/compose-down-run.log, raw/prod-start-run.txt, raw/docker-ps-post-run.txt, raw/nvidia-smi-post-run.csv, raw/result-run.json
