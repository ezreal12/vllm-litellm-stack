# G15 Ornith `b4096` / util 0.85 3-rep (vLLM v0.20.2) 요약

- task `w2` (wave 2, profile write), run `run_inst_af82cb368efc40538611_96`, 2026-12-09 KST
- 실험 컨테이너: `orn15-g15` = `vllm/vllm-openai:v0.20.2`, `127.0.0.1:18011`, 모델 `ornith15` (`ornith-ai/Ornith-1.5-9B`, bnb NF4), `b4096`, util 0.85, max-model-len 16,384, max-num-seqs 5, KV fp8, prefix caching.
- 하네스: `.opencode\state\ornith15-iquest\bench_5x15k_fix.py`, 5동시, prompt 15,340(`--shared-overhead 23`), `--max-tokens 1024`, `--prompt-mode shared`, `--cold-reset none`, rep별 `--reps 1` + 사이 60 s.
- 워밍업 1회는 집계 제외(`metrics/warmup/`).

## 1. 3-rep 표 (D01 6축)

D01 기준: 동시성 ≥5 · prompt p50 ≥14,592 · output p95 ≥972 · success ≥0.999 · TTFT p95 ≤25,000 ms · free ≥1,024 MiB.

| rep | cache | output p95 | TTFT p95 | free (MiB) | success | 동시성 | prompt | output | success | TTFT | free | D01 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r0 | cold | 959.6 | 1,485.0 ms | 2,559 | 5/5 (1.000) | PASS | PASS | **FAIL** | PASS | PASS | PASS | **FAIL** |
| r1 | warm | 713.0 | 1,479.0 ms | 2,559 | 5/5 (1.000) | PASS | PASS | **FAIL** | PASS | PASS | PASS | **FAIL** |
| r2 | warm | 1,024.0 | 1,539.3 ms | 2,541 | 5/5 (1.000) | PASS | PASS | PASS | PASS | PASS | PASS | **PASS** |
| **전 rep 종합** | | 713.0~1,024.0 | 1,479.0~1,539.3 ms | 2,541 | 15/15 | | | | | | | **FAIL** (`d01_all_reps_pass=false`, strict=false) |

- aggregate(r3.json): streams/success 15/15, success_rate 1.0, vram_free_min 2,541 MiB, preempt 0, waiting peak 0.
- 실패는 output 축에 한정: r0 finish `{stop:4, length:1}`, r1 finish `{stop:5}`(전 스트림 조기 stop), r2 finish `{stop:3, length:2}`. free·TTFT·success는 3 rep 모두 만족.
- 워밍업(집계 제외): success 5/5, TTFT p95 8,836.75 ms, free 2,559 MiB (콜드 첫 실행).

## 2. 원자료

- `metrics/g15-ornith-vllm0202-b4096-u085-r3.json` (3-rep 집계: runs[] 3개, aggregate = 하네스 자체 `aggregate()`, `d01_strict.reps[]`에 6축)
- `metrics/g15-ornith-vllm0202-b4096-u085-r3-rep{0,1,2}.json` + `-summary.csv` / `-requests.csv` / `-stream.jsonl`
- `metrics/warmup/g15-ornith-vllm0202-b4096-u085-warmup.json`
- `metrics/nvidia-smi.csv` (하네스 통합 샘플)
- `raw/12-vllm-startup.log`, `raw/20-config-snapshot.yml`, `raw/container-inspect.json`, `raw/nvidia-smi-*.csv` (w1 산출물)
- `s4-compose.py`, `run-rep.ps1`

## 3. 상태

- 측정 후 `orn15-g15` down, `local-llm-vllm` healthy, `/health=200`, vLLM 1개로 복구(`prod_recovered=true`; 근거 `recovery-emergency.md` §3).
- `.opencode/state/verifier-team-g14/verify-29.md` = 0 bytes.
