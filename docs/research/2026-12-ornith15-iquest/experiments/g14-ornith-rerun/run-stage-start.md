# g14-ornith-rerun — run stage S1-S3 (start)

- task: `w1` (wave 1, profile write), run `run_inst_af82cb368efc40538611_80`, 2026-12-09 KST
- 정본 명령: `execute-commands.md` S1-S3, `compose-exp.yml`
- 승인: 사용자의 '작업을 이어서 재개' 지시를 A1-A7 승인으로 해석. A2 `ignore_eos` 미사용. A6 출력 경로는 `g14-ornith-rerun/`.
- 중단 창: w1~w3. 복구 책임자: w3 (w1/w2도 실패 시 즉시 복구).

## 사전 확인 (S1 전)

| 확인 | 결과 | 판정 |
|---|---|---|
| 이미지 `vllm/vllm-openai:v0.19.1` 로컬 | `2622f38a0aa6 32.4GB` | OK (pull 불필요) |
| 볼륨 `orn15-models` | 존재 (`local` driver) | OK |
| 포트 18011 | `netstat` 점유 없음 | OK |
| GPU 기준선 | used 15,410 / free 641 MiB | 기준선 기록 |
| 디스크 여유 | C: 465.1 GiB (≥10 GiB) | OK |

## S1 — 프로덕션 stop (gate G-stop)

| # | 명령 | 결과 | 판정 |
|---|---|---|---|
| 1 | `docker inspect local-llm-vllm --format "{{.State.Health.Status}}"` | `healthy` | 사전 상태 |
| 2 | `docker stop local-llm-vllm` | `local-llm-vllm` (정상 종료, 30 s 내. kill 미사용) | OK |
| 3 | `docker ps --filter ancestor=vllm/vllm-openai:v0.11.0` | 실행 중 0개 (`local-llm-vllm Exited (0) 34 seconds ago`) | OK |
| 4 | `nvidia-smi --query-gpu=memory.used,memory.free --format=csv` | used 603 / free 15,448 MiB | used 15,410 → 603, **감소 14,807 MiB (≥12 GiB)** |

**G-stop 판정: PASS** (vLLM 실행 컨테이너 0개, used 12 GiB 이상 감소).

## S2 — 실험 컨테이너 기동 (gate)

| # | 명령 | 결과 | 판정 |
|---|---|---|---|
| 1 | `docker compose -f ...\g14-ornith-rerun\compose-exp.yml -p orn15-g14 up -d` | `Container orn15-g14 Started` | OK |
| 2 | `docker ps --filter name=orn15-g14` | `orn15-g14 vllm/vllm-openai:v0.19.1 Up 1 second 127.0.0.1:18011->8000/tcp` | 실험 컨테이너 **1개**, 18011 publish, localhost 전용 |

**S2 gate 판정: PASS** (실험 1개, `127.0.0.1:18011` publish, API key 없는 localhost 전용 compose).

## S3 — health / ready (gate G-health)

| # | 명령 | 결과 | 판정 |
|---|---|---|---|
| 1 | `/health` 폴링 10 s × 최대 60회 | attempt 1-9 `noresp`, **attempt 10: 200** (약 100 s ≤ 600 s) | OK |
| 2 | `curl.exe -s http://127.0.0.1:18011/v1/models` | 200, `"id":"ornith15"`, `root: ornith-ai/Ornith-1.5-9B`, `max_model_len: 16384` | id가 `--served-model-name`(ornith15)과 일치 |
| 3 | `docker logs orn15-g14` → `raw/12-vllm-startup.log` | KV cache 줄 존재: `Available KV cache memory: 2.94 GiB`, `GPU KV cache size: 47,520 tokens`, `Maximum concurrency for 16,384 tokens per request: 8.27x` | OK |
| 4 | 비고 (log) | `Mamba cache mode 'align'` + prefix caching 실험적 경고, `num_gpu_blocks_override=8`, init 133.99 s | 기록만 |
| 5 | `nvidia-smi` (기동 후) | used 13,380 / free 2,671 MiB | 기준선 대비 감소 2,030 MiB |

**G-health 판정: PASS** (`/health` 200 ≤600 s, `/v1/models` 200·id 일치, KV 캐시 로그 존재).

## 산출물 (raw)

- `raw/12-vllm-startup.log` (17,860 B) — `docker logs orn15-g14`
- `raw/20-config-snapshot.yml` (1,349 B) — `docker compose config`
- `raw/container-inspect.json` (14,396 B) — `docker inspect orn15-g14`

## 현재 상태

- 실험 컨테이너 `orn15-g14` 1개 실행 중(healthy endpoint). 프로덕션 `local-llm-vllm`은 **정지 상태**.
- 다음: S4 3-rep 측정(w2/w3). 측정 후 S5 down → S6 start → S7 verify로 프로덕션 복구.
