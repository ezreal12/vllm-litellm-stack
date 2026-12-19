# G01 — Ornith-1.5-9B (BF16 → bitsandbytes NF4), vLLM 0.19.1 기준선

- run: `run_inst_af82cb368efc40538611_68`, task `w2` (wave 2)
- 측정일: 2026-12-07 KST
- 모델: `ornith-ai/Ornith-1.5-9B` (BF16 18.0 GiB, `Qwen3_5ForConditionalGeneration`) → on-the-fly `--quantization bitsandbytes` (= **NF4**, vLLM 소스 `quantize_4bit(..., quant_type="nf4")` `path:line` 확인)
- 엔진: `vllm/vllm-openai:v0.19.1`
- config: `max-model-len 16384`, `max-num-seqs 5`, `max-num-batched-tokens 8192`, `gpu-memory-utilization 0.90`, `kv-cache-dtype fp8`, `--enable-prefix-caching`, `--tool-call-parser qwen3_xml --reasoning-parser qwen3`
- 부하: 5동시 × prompt ~15,340(실서버 입력 ~15,360) × max_tokens 1,024, 3 reps, cold=rep0

## 프롬프트 크기 메모 (중요)

- `max-model-len 16,384 − max_tokens 1,024 = 15,360` 이 실입력 상한이다.
- w1 harness는 `prompt_tokens`를 **prefix-only**로 기록하고, 실제 요청은 prefix + nonce tail + chat template 오버헤드가 붙는다. usage 프로브(`probe_usage.py`)로 `usage.prompt_tokens − /tokenize(prefix) = 23` 측정.
- 따라서 prefix-only 15,360은 실입력 15,383 → HTTP 400(1토큰 초과). 15,200(preliminary)·15,359·15,350·15,355 시도는 400으로 실패(원자료 보존). 최대 안전값으로 **recorded 15,340(실입력 ~15,360)** 을 사용했다. D01 15,360 대비 −20토큰(0.13%), 95% 허용(14,592) 내.

## 계측 수정 (사유·범위)

- 원본 `scripts/experiments/bench_5x15k.py`는 `delta.content`/`reasoning_content`만 토큰으로 세지만, vLLM 0.19.1의 qwen3 reasoning 파서는 **`delta.reasoning`** 으로 내보낸다(프로브: 161청크 전부 `reasoning`, `content` 0).
- 그 결과 원본 계측은 첫 `content` 토큰까지 기다려 TTFT를 48~59s로 과대측정했다(회귀 아님). write_scope 내 사본 `.opencode/state/ornith15-iquest/bench_5x15k_fix.py` 에 2가지만 수정: (1) 카운트 키에 `reasoning` 추가 (2) shared/unique 프롬프트를 토큰 목표에 정확히 수렴(shared `" the"` 패딩, unique `uniq-<hex>+" the"*N`). 원본 파일은 수정하지 않았다.

## 결과 (3 rep, 전부 success=5/5 → 15/15 valid)

| rep | state | success | TTFT p50 (ms) | TTFT p95 (ms) | ITL p95 (ms) | prefill (tok/s) | KV peak | waiting | preempt | free_min (MiB) | tok/s total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | cold | 5/5 | 1,654.5 | 1,656.3 | 87.14 | 15,027 | 0.1609 | 0 | 0 | 276 | 52.14 |
| 1 | warm | 5/5 | 1,336.9 | 1,343.3 | 87.23 | 19,680 | 0.1609 | 0 | 0 | 257 | 43.51 |
| 2 | warm | 5/5 | 1,416.7 | 1,418.5 | 86.86 | 15,734 | 0.1609 | 0 | 0 | 275 | 43.15 |

## D01 판정 (rep별)

| check | 기준 | rep0 | rep1 | rep2 | 판정 |
|---|---|---:|---:|---:|---|
| concurrency | ≥5 | 5 | 5 | 5 | PASS |
| prompt_tokens | ≥14,592 | 15,340 | 15,340 | 15,340 | PASS |
| output_tokens p95 | ≥972 | 1,024 | 1,024 | 1,024 | PASS |
| success | ≥0.999 | 1.0 | 1.0 | 1.0 | PASS |
| ttft p95 | ≤25,000 ms | 1,656 | 1,343 | 1,419 | PASS |
| free_mib | ≥1,024 | 276 | 257 | 275 | **FAIL** |

**D01 overall = FAIL** (free_mib 단일 항목, WDDM+모델+KV로 여유 257~276 MiB). 그 외 5항목 PASS. D01 FAIL은 실패가 아니라 결과다.

## 산출물

- `metrics/ornith15-shared-c5-15340.json` / `-requests.csv` / `-summary.csv` / `-stream.jsonl`
- `metrics/nvidia-smi.csv` (1Hz), `raw/nvidia-smi-15340.csv`, `raw/nvidia-smi-pre.csv`
- `raw/vllm-startup.log` (기동: `Model loading took 7.8 GiB / 18.2s`, KV pool 60,192 tok, prefix-caching Mamba `align` 실험적), `raw/container-inspect.json`, `raw/compose-exp.yml`
- preliminary/blocked 원자료: `metrics/ornith15-shared-c5.json`(400), `ornith15-shared-c5-15200.*`(15,200 5/5, 구 계측), `-15359.*`/`-15350.*`/`-15355b.*`(400), `-15355.json`(1/15)
- 계측 사본: `.opencode/state/ornith15-iquest/bench_5x15k_fix.py`, `probe_usage.py`, `probe_unique.py`

## 다음 단계

G03(APC)에서 같은 15,340 프롬프트로 shared vs unique를 비교했다(G03 summary 참조). D01 free 미달은 util 0.90 유지 시 구조적이므로, free 확보가 필요하면 util을 낮춘 별도 G(G02류)가 필요하다.
