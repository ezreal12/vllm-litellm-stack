# G16 @ 15,200 — IQuest-14B int4 / vLLM v0.20.2 (b8192, util 0.85), 1 warm rep

- 작성: task `w1` (wave 1, profile write), run `run_inst_af82cb368efc40538611_121`, 2026-12-09 KST
- 실행: `run-measure-15200.ps1` (try/finally) → `powershell -File`, 2026-12-09 20:5x
- config: `compose-exp.yml` — `iq14-g16`, `vllm/vllm-openai:v0.20.2`, `127.0.0.1:18012`, `--max-model-len 16384`, `--max-num-seqs 5`, `--max-num-batched-tokens 8192`, `--gpu-memory-utilization 0.85`, fp8 KV, prefix caching, `qwen3_coder`, served model `iquest14`.

## 1. 측정 파라미터

`bench_5x15k_fix.py --streams=5 --prompt-tokens=15200 --shared-overhead=23 --max-tokens=1024 --reps=1 --prompt-mode=shared --cold-mode=warm --cold-reset=none --label=g16-iquest-vllm0202-b8192-u085-r1-15200 --trace`

- 워밍업 1회(제외): success 5/5, ttft_p95 11,535.22 ms, itl_p95 28.67 ms, free 855 MiB → 60 s 후 본 rep.
- 본 rep는 HTTP 400 없음 → 15,000 재시도 불필요(`RETRIED_15000=False`).

## 2. D01 6축 (warm rep 1회, 요구 고정 D01)

| # | 축 | 값 | 임계 | 판정 |
|---|---|---:|---:|---|
| 1 | concurrency | 5 | 5 | **PASS** |
| 2 | prompt_tokens | 15,200 | ≥ 14,592 (0.95 × 15,360) | **PASS** |
| 3 | output_tokens p95 | 923.2 | ≥ 1,024 | **FAIL** |
| 4 | success | 1.0 (5/5) | ≥ 0.999 | **PASS** |
| 5 | TTFT p95 | 808.79 ms | ≤ 25,000 ms | **PASS** |
| 6 | free MiB (min) | 873 | ≥ 1,024 | **FAIL** |

**D01 overall: FAIL** (output, free). 원자료 `metrics-15200/g16-iquest-vllm0202-b8192-u085-r1-15200.json` (`runs[0].d01.checks`).

## 3. 부가 지표 (warm rep)

| 항목 | 값 | 출처 |
|---|---:|---|
| TTFT p50 / p95 | 798.33 / 808.79 ms | `-summary.csv` |
| ITL p50 / p95 | 28.01 / 29.02 ms | `-summary.csv` |
| tok/s (total) | 97.02 | `-summary.csv` |
| prefill tok/s | 98,735.14 | `-summary.csv` |
| KV cache peak | 0.2616 | `-summary.csv` |
| waiting max / preempt | 0 / 0 | `-summary.csv` |
| VRAM free min / after | 873 / 873 MiB | `-summary.csv`, `nvidia-smi.csv` |

요청별(5): output 284 / 520 / 372 / 281 / 1024 (마지막 1건 `finish_reason=length`), 전부 status 200, error 없음 (`-requests.csv`).

## 4. finally 복구

| 단계 | 명령 | 결과 |
|---|---|---|
| F1 | `docker compose -f ...\compose-exp.yml -p iq14-g16 down` | iq14-g16 Stopped/Removed, network `iq14-g16_default` Removed |
| F2 | `docker start local-llm-vllm` | `local-llm-vllm` started |
| F3 | health poll 5 s × ≤60 `http://127.0.0.1:18000/health` | attempt 8 → **200** |
| F4 | `curl /health` | **200** (`PROD_HEALTH=200`) |
| F5 | `docker ps` | `local-llm-vllm` Up (health: starting at ps time, /health=200), vLLM 컨테이너 1개 |
| F6 | `nvidia-smi` | RTX 5060 Ti, used 15,144 / 16,311 MiB, GPU 0% |

**prod_recovered=true** (`PROD_RECOVERED=True`). 프로덕션은 내린 채 끝나지 않았다.

## 5. 원자료

- `metrics-15200/g16-iquest-vllm0202-b8192-u085-r1-15200.json` / `-summary.csv` / `-requests.csv` / `-stream.jsonl` / `nvidia-smi.csv`
- `metrics-15200/warmup/...` (제외된 워밍업 1회)
- 스크립트: `run-measure-15200.ps1`

## 6. 메모

- 선행 g16 r1 @15,320(참고): free 612, output p95 301.2 → 이번 15,200 warm rep는 output p95 923.2, free 873. 둘 다 free FAIL은 구조적(IQuest-14B int4 weights + KV + WDDM)이라는 기존 분석과 일치한다.
- 400 미발생은 §2 산식(15,200 + 1,024 + overhead ≤ 16,384, 여유 ≥137)과 일치한다.
