# G02 — IQuest-Coder-V1-14B-Instruct-int4, vLLM 0.19.1 기준선

- run: `run_inst_af82cb368efc40538611_68`, task `w2`; 측정일 2026-12-07 KST
- 모델: `IQuest-Coder-V1-14B-Instruct-int4` (`IQuestCoderForCausalLM`), **compressed-tensors W4A16**(MarlinLinearKernel), `--trust-remote-code`
- 엔진: `vllm/vllm-openai:v0.19.1`; config: 16384/5/8192, util 0.87, kv fp8, `--enable-prefix-caching`, `--tool-call-parser qwen3_coder`
- 기동: weights 8.1 GiB / 9.9 s, `Available KV cache memory 4.17 GiB`, `GPU KV cache size 78,048 tokens`, `max concurrency 4.76x @16K`
- 부하: 5동시 × recorded **15,350**(실서버 입력 ~15,350) × max_tokens 1,024, 3 reps. IQuest 템플릿 오버헤드 측정(usage 프로브): shared 51 / unique 31 → `--prompt-tokens 15,350`로 실입력 15,350 고정(16,384−1,024 상한 내).

## 결과 (3 rep, 전부 5/5 → 15/15 valid)

| rep | state | success | TTFT p50 (ms) | TTFT p95 (ms) | ITL p95 (ms) | prefill (tok/s) | KV peak | waiting | preempt | free_min (MiB) | tok/s total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | cold | 5/5 | 13,008.7 | 13,012.4 | 28.90 | 1,382.5 | 0.2067 | 0 | 0 | 382 | 46.86 |
| 1 | warm | 5/5 | 513.6 | 690.5 | 28.76 | 94,037.9 | 0.2206 | 0 | 0 | 380 | 95.74 |
| 2 | warm | 5/5 | 847.4 | 851.4 | 28.80 | 76,571.8 | 0.2128 | 0 | 0 | 282 | 83.29 |

## D01 판정

| check | 기준 | rep0 | rep1 | rep2 | 판정 |
|---|---|---:|---:|---:|---|
| concurrency | ≥5 | 5 | 5 | 5 | PASS |
| prompt_tokens | ≥14,592 | 15,350 | 15,350 | 15,350 | PASS |
| output_tokens p95 | ≥972 | 1,024 | 1,024 | 1,024 | PASS |
| success | ≥0.999 | 1.0 | 1.0 | 1.0 | PASS |
| ttft p95 | ≤25,000 ms | 13,012 | 690 | 851 | PASS |
| free_mib | ≥1,024 | 382 | 380 | 282 | **FAIL** |

**D01 overall = FAIL** (free_mib 단일). cold rep0 TTFT 13.0 s(첫 실행·캐시 없음), warm rep1·2는 0.69/0.85 s로 prefix cache 이득이 큼.

## 산출물

- `metrics/iquest14-shared-c5-15350.json` / `-requests.csv` / `-summary.csv` / `-stream.jsonl`
- `metrics/nvidia-smi.csv`, `raw/nvidia-smi-15350.csv`, `raw/nvidia-smi-pre.csv`
- `raw/vllm-startup.log`(compressed-tensors/W4A16·KV 78,048·prefix caching), `raw/container-inspect.json`, `raw/compose-exp.yml`
- `.opencode/state/ornith15-iquest/probe_usage_iquest.py` (오버헤드 측정)
