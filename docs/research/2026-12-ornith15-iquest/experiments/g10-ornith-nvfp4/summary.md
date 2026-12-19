# G10 — Ornith-1.5-9B NVFP4 — BLOCKED (자산·이미지 부재)

- run: `run_inst_af82cb368efc40538611_70`, task `w4b` (wave 1, profile write)
- 판정: **BLOCKED — 측정 0회**. 실험 컨테이너를 기동하지 않았다.
- blocked 사유: **Ornith NVFP4 체크포인트가 로컬 볼륨에 없고**, 계획된 vLLM 0.20.2 이미지도 pull 불가(credential 환경 blocker).

## 1. planned config (실행하지 않음)

| 항목 | 계획값 | 출처 |
|---|---|---|
| 모델 자산 | Ornith NVFP4 (modelopt 계열) | `matrix.md` G01/G02 계열(현 task 명명 G10) |
| 엔진 | vLLM v0.20.2 (NVFP4/modelopt) | 동일 |
| ctx / seqs / batched | 16384 / 5 / 8192 | 동일 |
| util / KV | 0.90(또는 0.80) / fp8 | 동일 |
| parser | `qwen3_xml` + `qwen3` | 동일 |
| port | 127.0.0.1:18011 | 동일 |
| rep | 계획 3 | 동일 |

- 로컬 v0.19.1은 modelopt NVFP4 로딩 경로가 **미확인**이며, matrix.md도 "modelopt 미지원이면 BLOCKED"로 적고 있다.
- 스냅샷: `raw/planned-config.json` (계획값, 실행 아님).

## 2. 자산·이미지 확인 (이번 턴)

| 확인 | 결과 | 근거 |
|---|---|---|
| NVFP4 자산 | **0개** (`==NVFP4==`, `== nvfp4 ==` 모두 공백) | `docker logs probe-assets` (this turn) |
| orn15 볼륨 | BF16 safetensors 4샤드만 존재, NVFP4/양자화 변형 없음 | `docker logs probe-files` |
| 로컬 이미지 | v0.19.1 / v0.11.0만. v0.20.2 없음 | `docker images` |
| v0.20.2 pull | `error getting credentials ... logon session does not exist` | `logs/pull-vllm-v0.20.2.log` |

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

- `metrics/blocked.json` 기록. 실험 nvidia-smi CSV 없음(기동 0회). 호스트 idle 스냅샷만 `raw/nvidia-smi-idle.csv`.

## 4. 복구 상태 (A안)

- 실험 컨테이너 0회 → GPU 전이 없음.
- 프로덕션: `local-llm-vllm` 1개 healthy, `/health` 200, GPU 14,992/16,311 MiB.
- `infra/*` 3파일 수정 없음, git 변경 없음.

## 5. 다음 단계

1. NVFP4 체크포인트 확보(오프라인) + vLLM 0.20.2 이미지 확보(`docker save/load` 또는 대화형 pull).
2. 로컬 0.19.1에서 modelopt NVFP4 지원 여부 확인(미지원이면 0.20.2 필수).
3. 자산 확보 후 A안 cycle과 3 reps, raw/metrics/D01 기록.
