# G09 — Ornith-1.5-9B GGUF (Q4_K_M) — BLOCKED (자산 부재)

- run: `run_inst_af82cb368efc40538611_70`, task `w4b` (wave 1, profile write)
- 판정: **BLOCKED — 측정 0회**. 실험 컨테이너를 기동하지 않았다.
- blocked 사유: **GGUF 자산이 로컬 볼륨에 없다.** 새 이미지 pull은 credential 오류로 환경 blocker.

## 1. planned config (실행하지 않음)

| 항목 | 계획값 | 출처 |
|---|---|---|
| 모델 자산 | Ornith-1.5-9B GGUF Q4_K_M (약 5.38 GiB) | `docs/research/2026-12-ornith15-iquest/matrix.md` G13 행(현 task 명명 G09) |
| 엔진 | vLLM GGUF loader (계획은 v0.20.2) | 동일 |
| ctx / seqs / batched | 16384 / 5 / 8192 | 동일 |
| util / KV | 0.90 / fp8 | 동일 |
| parser | `qwen3_xml` + `qwen3` | `matrix.md` |
| port | 127.0.0.1:18011 | 동일 |
| rep | 1 | 동일 |
| 로컬 대안 | v0.19.1 GGUF 로더 지원 여부 **미확인** | 이미지 목록에 0.19.1만 존재 |

- 스냅샷: `raw/planned-config.json` (실행 명령이 아니라 계획값이다).

## 2. 자산·이미지 확인 (이번 턴)

| 확인 | 결과 | 근거 |
|---|---|---|
| 로컬 이미지 | `vllm/vllm-openai:v0.19.1`, `vllm/vllm-openai:v0.11.0`만 존재. `v0.20.2`·sglang 없음 | `docker images` (this turn) |
| v0.20.2 pull | `error getting credentials - err: exit status 1 ... logon session does not exist` | `.opencode/state/ornith15-iquest/logs/pull-vllm-v0.20.2.log` |
| GGUF 파일 | **0개** (`==GGUF==`, `== gguf ==` 모두 공백) | `docker logs probe-assets`, `docker logs probe-files` (this turn) |
| orn15 볼륨 내용 | `models--ornith-ai--Ornith-1.5-9B` BF16 safetensors 4샤드(4.91/4.95/4.99/4.45 GB) + tokenizer/template. GGUF·양자화 변형 없음 | `docker logs probe-files`, `docker volume` probe |
| 기타 Ornith 자산 | `Ornith-1.0-9B`(BF16)만 존재 | `docker logs probe-vols` |

증거 원문: `raw/blocked-evidence.txt`.

## 3. D01 표 (측정 불가)

| check | 기준 | 값 | 판정 |
|---|---|---:|---|
| concurrency | ≥5 | 미측정 | N/A |
| prompt_tokens | ≥14,592 | 미측정 | N/A |
| output_tokens p95 | ≥972 | 미측정 | N/A |
| success | ≥0.999 | 미측정 | N/A |
| ttft p95 | ≤25,000 ms | 미측정 | N/A |
| free_mib | ≥1,024 | 미측정 | N/A |
| **D01 overall** | — | — | **N/A (blocked)** |

- `metrics/blocked.json`에 상태·사유·증거 경로를 기록했다.
- nvidia-smi는 실험을 기동하지 않아 실험용 CSV가 없다. 호스트 idle 스냅샷만 `raw/nvidia-smi-idle.csv`에 남겼다(실험 수치 아님).

## 4. 복구 상태 (A안)

- 실험 컨테이너 기동 0회 → GPU 컨테이너 전이는 없었다.
- 프로덕션: `local-llm-vllm` **1개 (healthy)**, `curl 127.0.0.1:18000/health` = **200**, `nvidia-smi` used 14,992 / 16,311 MiB (작성 시점).
- `infra/docker-compose.yml`, `infra/.env`, `infra/litellm/config.yaml` 수정 없음. git 변경 없음.

## 5. 다음 단계

1. GGUF Q4_K_M 파일을 오프라인으로 확보(대화형 세션 다운로드 또는 `docker save/load`).
2. 로컬 v0.19.1에서 GGUF 로더 지원 여부를 `vllm serve --help`/소스로 확인. 미지원이면 이미지 확보 후 재개.
3. 자산 확보 후 A안 cycle(stop → up → /health 200 → 1 rep → down → start → 복구 확인)을 수행하고 raw/metrics/D01을 남긴다.
