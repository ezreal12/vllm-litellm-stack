# GPU 직렬 큐 — A안(한 번에 한 모델) 실행 절차

- 작성: 2026-12-04 (task w5, wave 1, profile write)
- 범위: 16GB 단일 GPU에서 vLLM 컨테이너를 **한 번에 1개만** 띄우고, 종료 후 `docker ps`와 `nvidia-smi`로 VRAM free를 확인하는 직렬 큐.
- 금지: `infra/docker-compose.yml`과 `infra/.env`를 **수정하지 않는다**. 실험은 임시 project/override/compose 파일로만 한다.
- 표기: `[CMD]`=이 턴의 읽기 전용 명령 출력, `[파일:줄]`=저장소 문서, `[URL]`=1차 문서, `미확인`=근거 없음.

> **경로 정정:** 계획 artifacts에는 `docs/research/2026-12-iquest/api-plan/gpu-queue.md`로 적혀 있었으나, write_scope는 `docs/research/2026-12-ornith-iquest/api-plan/**`만 허용한다. 부모 지시에 따라 이 문서는 **허용 범위 경로에만** 쓴다. `docs/research/2026-12-iquest/`는 만들지 않는다.

---

## 1. A안 고정 규칙

1. **한 번에 한 모델만 GPU에 올린다.** Ornith와 IQuest를 동시에 상주시키지 않는다.
2. **vLLM 컨테이너는 항상 0개 또는 1개다.** 측정 중 2개가 보이면 즉시 중단한다.
3. **모델 교체는 컨테이너 교체다.** 같은 컨테이너에서 모델만 바꾸지 않는다.
4. **프로덕션 파일은 읽기만 한다.** `infra/docker-compose.yml`, `infra/.env`, `infra/litellm/config.yaml`을 수정하지 않는다.
5. **임시 compose는 state 디렉토리에 둔다.** 프로젝트 이름을 분리해 프로덕션 컨테이너를 건드리지 않는다.
6. **포트는 127.0.0.1에만 바인드한다.** 로컬 LAN/인터넷에 노출하지 않는다.
7. **비밀값을 만들지 않는다.** 실험 서버는 API key 없이 localhost 전용으로 띄운다. `.env`를 읽지 않는다.
8. **각 전이마다 증거를 남긴다.** `docker ps`, `nvidia-smi`, 컨테이너 ID, 시각.

---

## 2. 현재 상태 스냅샷 (2026-12-04 05:36–05:40 KST)

| 항목 | 값 | 근거 |
|---|---|---|
| GPU | NVIDIA GeForce RTX 5060 Ti, 16,311 MiB | `[CMD]` |
| 드라이버 / compute capability | 610.88 / 12.0 | `[CMD]` |
| vLLM 적재 시 VRAM | used 15,496 MiB, free 555 MiB | `[CMD]` |
| vLLM 중지 후 VRAM | used 545 MiB, free 15,506 MiB | `[CMD]` |
| 실행 중 컨테이너 | `local-llm-vllm`(healthy), `local-llm-litellm`, `local-llm-prometheus`, `omb`, `caddy` | `[CMD] docker ps` |
| 중지/생성된 vLLM 컨테이너 | `local-llm-vllm`(Exited 0), `local-llm-vllm-phi4mini`(Exited), `tmp-phi4-parser`(Created), `local-llm-vllm-qwen3-4b`(Exited), `local-llm-vllm-coder3b`(Exited), `h4-dl7`(Exited), `h4-dl3`(Exited), `c04dl`(Exited) | `[CMD] docker ps -a` |
| compose project / volume | `infra` / `infra_vllm-models` | `[CMD] docker inspect`, `docker volume ls` |
| 포트 18001 | 사용 중 아님 | `[CMD] netstat` |

> **시점:** 같은 세션에서 05:36에는 `local-llm-vllm`이 healthy(used 15,496 / free 555 MiB)였고, 05:38에는 Exited 0(free 15,506 MiB)이었다 `[CMD]`. 위 표는 두 시점을 함께 기록한 것이다. 실험 시작 전에는 반드시 새로 측정한다.

**해석:**

- vLLM 컨테이너가 내려가면 free가 15,506MiB로 돌아온다. 따라서 **컨테이너 종료 + free 복귀**를 둘 다 확인해야 한다.
- 중지된 vLLM 컨테이너가 여러 개 남아 있다. VRAM은 쓰지 않지만 이름·볼륨·로그가 섞일 수 있으므로 preflight에서 정리 대상으로 본다.
- 이 스냅샷은 **시점 값**이다. 실험 시작 전에 반드시 다시 측정한다.

---

## 3. 불변 조건(invariants)

| ID | 불변 조건 | 위반 시 |
|---|---|---|
| I1 | running vLLM 컨테이너 수 ≤1 | 즉시 중단, 큐 잠금 유지, 원인 기록 |
| I2 | 실험 시작 전 free ≥15,000MiB | 시작 금지, 데스크톱/다른 컨테이너 확인 |
| I3 | 프로덕션 compose/.env 해시 불변 | 캠페인 중단, 변경 주체 확인 |
| I4 | 임시 compose의 project ≠ `infra` | 시작 금지 |
| I5 | 포트 publish는 `127.0.0.1:18001:8000`만 | 시작 금지 |
| I6 | `--api-key` 없음, `Authorization` 로그 없음 | 즉시 중단, 로그 폐기 |
| I7 | 각 run은 `command.json`/`metrics.json`/`vllm.log`/`nvidia-smi.csv`를 남김 | run 무효 |
| I8 | 큐 잠금 없이 시작 금지 | 시작 금지 |

I3 확인 명령(값을 출력하지 않고 해시만):

```bat
certutil -hashfile infra\docker-compose.yml SHA256
certutil -hashfile infra\.env.example SHA256
```

`infra/.env`는 **읽지 않는다**. 해시가 필요하면 파일 내용을 출력하지 않는 도구를 쓰되, 이 계획에서는 `.env` 해시를 요구하지 않는다.

---

## 4. 큐 상태 기계

```text
IDLE
  -> RESERVE        (잠금 획득, run_id 기록)
  -> STOP_PROD      (프로덕션 vLLM 중지, 승인된 창)
  -> VERIFY_EMPTY   (docker ps 0개 + nvidia-smi free >= 15,000MiB)
  -> START          (임시 compose up -d, 컨테이너 1개)
  -> HEALTHY        (/health 200, /v1/models 1개)
  -> WARMUP         (1회 요청, 집계 제외)
  -> MEASURE        (셀 실행, 원자료 기록)
  -> STOP           (임시 컨테이너 중지/제거)
  -> VERIFY_EMPTY   (다시 0개 + free 복귀)
  -> RELEASE        (잠금 해제, ledger 기록)
```

| 전이 | 통과 조건 | 실패 시 |
|---|---|---|
| RESERVE | 잠금 파일 생성, 기존 잠금 없음/만료 | IDLE로 복귀, 이유 기록 |
| STOP_PROD | `local-llm-vllm` Exited | 중단, 수동 확인 |
| VERIFY_EMPTY | `docker ps`에 vLLM 0개, free ≥15,000MiB | 시작 금지 |
| START | `docker ps`에 실험 컨테이너 1개, exit 없음 | 로그 캡처 후 STOP |
| HEALTHY | `/health` 200, `/v1/models` 1개, 900초 이내 | 로그 캡처 후 STOP, `BLOCKED` |
| WARMUP | 1요청 200 | `BLOCKED` |
| MEASURE | §7 중단 조건 없음 | `ABORTED`, 원자료 보존 |
| STOP | 컨테이너 Exited/Removed | 강제 중지, free 재확인 |
| VERIFY_EMPTY | 0개 + free ≥15,000MiB | 캠페인 중단 |
| RELEASE | ledger 기록, 잠금 삭제 | 잠금 유지, 수동 확인 |

---

## 5. 잠금(lock) 프로토콜

잠금 파일: `.opencode/state/ornith-iquest/w5/queue/queue.lock`

```text
owner=<agent/task id>
run_id=<run_inst_...>
cell_id=<m2-awq-c32-n5-r1>
started_at=<ISO8601>
pid=<optional>
```

규칙:

1. 시작 전 잠금 파일이 없으면 생성한다. 이미 있으면 **시작하지 않는다**.
2. 잠금 파일의 `started_at`이 2시간을 넘고, `docker ps`에 실험 컨테이너가 없고, free ≥15,000MiB이면 **stale**로 판정한다. 삭제 전에 `docker ps -a`와 `nvidia-smi`를 다시 확인하고 사유를 ledger에 남긴다.
3. 정상 종료 시 잠금을 삭제한다. 실패 시에도 STOP/VERIFY_EMPTY를 거친 뒤 삭제한다.
4. 잠금은 파일 시스템 기준이다. 네트워크 공유/다중 PC는 가정하지 않는다.

ledger: `.opencode/state/ornith-iquest/w5/queue/ledger.csv`

```text
timestamp_utc,run_id,cell_id,event,container_id,free_mib,used_mib,note
```

---

## 6. 임시 compose 규칙

### 6.1 원칙

- 파일 위치: `.opencode/state/ornith-iquest/w5/compose/exp-<run_id>.yml`
- project 이름: `ornith-exp` (프로덕션 `infra`와 분리)
- container 이름: `ornith-exp-vllm`
- 이미지: `vllm/vllm-openai:v0.11.0` (baseline). M1/M2는 엔진 업그레이드 후 별도 태그를 쓴다.
- 포트: `127.0.0.1:18001:8000`
- API key: 없음. localhost 전용.
- 볼륨:
  - M0 baseline: `infra_vllm-models`를 external로 재사용(이미 캐시됨) `[CMD]`.
  - M1/M2: `ornith-exp-models` 새 볼륨(프로덕션 캐시 오염 방지). 다운로드 비용을 감수한다.
- `env_file`을 쓰지 않는다. 환경변수는 명령 셸에서 명시한다.

### 6.2 골격

```yaml
# .opencode/state/ornith-iquest/w5/compose/exp-<run_id>.yml
services:
  vllm-exp:
    image: vllm/vllm-openai:v0.11.0
    container_name: ornith-exp-vllm
    restart: "no"
    ports:
      - "127.0.0.1:18001:8000"
    volumes:
      - ornith-exp-models:/root/.cache/huggingface
    command:
      - "--model"
      - "${EXP_MODEL:?set EXP_MODEL}"
      - "--served-model-name"
      - "${EXP_SERVED:?set EXP_SERVED}"
      - "--max-model-len"
      - "${EXP_MAX_LEN:-32768}"
      - "--max-num-seqs"
      - "${EXP_SEQS:-5}"
      - "--gpu-memory-utilization"
      - "${EXP_UTIL:-0.90}"
      - "--host"
      - "0.0.0.0"
      - "--port"
      - "8000"
      - "--enable-auto-tool-choice"
      - "--tool-call-parser"
      - "${EXP_PARSER:?set EXP_PARSER}"
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: all
              capabilities: [gpu]
    logging:
      driver: json-file
      options:
        max-size: "20m"
        max-file: "3"

volumes:
  ornith-exp-models:
```

- M0 baseline은 `--model Qwen/Qwen2.5-Coder-7B-Instruct-AWQ`, `--served-model-name local-7b`, `--tool-call-parser hermes`.
- M1 Ornith는 `--model ornith-ai/Ornith-1.0-9B`, `--tool-call-parser qwen3_xml`, `--reasoning-parser qwen3`, `--trust-remote-code`. 단 vLLM ≥0.19.1 필요 `[URL Ornith]`.
- M2 IQuest는 `--model IQuestLab/IQuest-Coder-V1-7B-Instruct`, `--tool-call-parser qwen3_coder`, `--trust-remote-code`. 단 custom code/PR 필요 `[URL IQuest]`.
- `reasoning-parser`는 Ornith에만 붙인다. IQuest Instruct에는 붙이지 않는다 `[URL IQuest]`.
- baseline 볼륨을 재사용하려면 `ornith-exp-models` 대신 `external: true, name: infra_vllm-models`로 바꾼다. 어느 쪽이든 **프로덕션 compose 파일은 건드리지 않는다**.

### 6.3 기동·종료

```bat
set EXP_MODEL=Qwen/Qwen2.5-Coder-7B-Instruct-AWQ
set EXP_SERVED=local-7b
set EXP_PARSER=hermes
docker compose -p ornith-exp -f .opencode\state\ornith-iquest\w5\compose\exp-<run_id>.yml up -d

docker compose -p ornith-exp -f .opencode\state\ornith-iquest\w5\compose\exp-<run_id>.yml ps
docker compose -p ornith-exp -f .opencode\state\ornith-iquest\w5\compose\exp-<run_id>.yml logs --tail 100 vllm-exp

docker compose -p ornith-exp -f .opencode\state\ornith-iquest\w5\compose\exp-<run_id>.yml down
```

`down`은 컨테이너와 네트워크를 제거한다. 볼륨은 `-v` 없이는 유지된다.

---

## 7. VRAM·컨테이너 검증

### 7.1 시작 전

```bat
docker ps --format "{{.Names}} | {{.Image}} | {{.Status}}" | findstr /i "vllm"
nvidia-smi --query-gpu=memory.total,memory.used,memory.free --format=csv,noheader
```

통과: vLLM running 0개, free ≥15,000MiB.

### 7.2 시작 후

```bat
docker ps --format "{{.Names}} | {{.Image}} | {{.Status}}" | findstr /i "ornith-exp-vllm"
nvidia-smi --query-gpu=memory.used,memory.free --format=csv,noheader
```

통과: 실험 컨테이너 정확히 1개, free >0. free가 512MiB 미만이면 §9 A3/A10으로 중단.

### 7.3 종료 후

```bat
docker ps --format "{{.Names}} | {{.Image}} | {{.Status}}" | findstr /i "vllm"
nvidia-smi --query-gpu=memory.total,memory.used,memory.free --format=csv,noheader
```

통과: vLLM running 0개, free ≥15,000MiB. free가 복귀하지 않으면 다음 run을 시작하지 않는다. 데스크톱 앱/다른 WSL 프로세스를 확인한다.

**해석 주의:** `vllm:kv_cache_usage_perc`는 KV 블록 풀 사용률이고 VRAM free와 다르다 `[파일 docs/research/2026-12-bottleneck/B-metrics.md:68]`. 종료 후 free는 반드시 `nvidia-smi`로 본다.

---

## 8. 증거 기록

각 전이마다 아래를 `queue/ledger.csv`에 남긴다.

| 필드 | 예 |
|---|---|
| `timestamp_utc` | `2026-12-04T05:36:19Z` |
| `run_id` | `run_inst_...` |
| `cell_id` | `m0-awq-c32-n5-r1` |
| `event` | `RESERVE/STOP_PROD/VERIFY_EMPTY/START/HEALTHY/WARMUP/MEASURE/STOP/RELEASE` |
| `container_id` | `docker inspect -f '{{.Id}}' ornith-exp-vllm` |
| `free_mib` | `nvidia-smi` free |
| `used_mib` | `nvidia-smi` used |
| `note` | 실패 사유 코드(A1~A10) |

원자료는 `docs/research/2026-12-ornith-iquest/api-plan/evidence-schema.md`의 4파일 규칙을 따른다.

---

## 9. 실패·복구

| 상황 | 처리 |
|---|---|
| 모델 로드 OOM | 로그 캡처 → `down` → free 확인 → 셀 `BLOCKED(A1)` |
| `/health` 900초 미달 | 로그 캡처 → `down` → `BLOCKED(A2)` |
| 시작 전 free <15,000MiB | 시작 금지. 데스크톱/다른 컨테이너 확인. `BLOCKED(A3)` |
| 측정 중 success <100% | 남은 반복 중단 → `ABORTED(A4)` |
| TTFT p95 >25s | 1회차 원자료 보존 → `ABORTED(A5)` |
| ITL p95 >50ms | `ABORTED(A6)` |
| preempt >0 | `ABORTED(A7)` |
| GPU temp >85°C/throttle | `ABORTED(A8)`, 냉각 확인 |
| 5xx/연결 오류 | `ABORTED(A9)` |
| 종료 후 free 미복귀 | 다음 run 금지, `docker ps -a`, WSL/Docker 재시작은 승인 후 |
| 잠금 stale | 2시간 경과 + 컨테이너 0 + free 정상 확인 후 삭제, ledger 기록 |
| 프로덕션 vLLM 복구 | `docker start local-llm-vllm` 또는 `docker compose -f infra/docker-compose.yml start vllm` (파일 수정 없음) |

**복구 원칙:** 실패한 컨테이너를 방치하지 않는다. `down` 후 `docker ps -a`에서 `ornith-exp-vllm`이 남아 있으면 `docker rm`으로 제거한다.

---

## 10. 금지 행위

- `docker compose -f infra/docker-compose.yml up -d` — 프로덕션 `.env`를 읽고 컨테이너를 재생성할 수 있다. **금지.**
- `infra/docker-compose.yml`, `infra/.env`, `infra/litellm/config.yaml` 수정 — **금지.**
- 두 vLLM 컨테이너 동시 실행 — **금지.**
- `0.0.0.0:18001` 또는 `18000` publish — **금지.**
- API key를 compose/command/log에 기록 — **금지.**
- 측정 중 다른 모델 로드 — **금지.**
- `.env` 값 읽기/출력 — **금지.**
- 실패한 run의 원자료 삭제 — **금지.**

---

## 11. 실행 체크리스트

```text
[ ] 1. 잠금 획득 (queue.lock)
[ ] 2. 프로덕션 vLLM 중지 (승인된 창)
[ ] 3. docker ps: vLLM 0개
[ ] 4. nvidia-smi: free >= 15,000MiB
[ ] 5. 임시 compose 파일 생성 (state 디렉토리)
[ ] 6. docker compose -p ornith-exp up -d
[ ] 7. docker ps: ornith-exp-vllm 1개
[ ] 8. /health 200, /v1/models 1개
[ ] 9. warmup 1회 (집계 제외)
[ ] 10. §7 중단 조건 확인
[ ] 11. 측정 + 원자료 4파일
[ ] 12. docker compose -p ornith-exp down
[ ] 13. docker ps: vLLM 0개
[ ] 14. nvidia-smi: free >= 15,000MiB
[ ] 15. ledger 기록, 잠금 해제
[ ] 16. (캠페인 종료 시) 프로덕션 vLLM 복구 + healthy 확인
```

---

## 12. 출처

- `[CMD]` `nvidia-smi --query-gpu=name,memory.total,memory.used,memory.free,driver_version,compute_cap --format=csv,noheader` — 2026-12-04 05:36:19 KST, RTX 5060 Ti, 16311/15496/555 MiB, 610.88, 12.0
- `[CMD]` `docker ps` — `local-llm-vllm | vllm/vllm-openai:v0.11.0 | Up (healthy)`
- `[CMD]` `docker ps -a` — 중지/생성된 vLLM 컨테이너 목록
- `[CMD]` `docker inspect local-llm-vllm` — project=`infra`, service=`vllm`, Exited 0
- `[CMD]` `docker volume ls` — `infra_vllm-models`, `vllm-models`, `vllm-compile-cache`
- `[파일]` `docs/research/2026-12-bottleneck/B-metrics.md:68`
- `[파일]` `infra/README.md:12,29,188`
- `[URL]` Ornith-1.0-9B — https://huggingface.co/ornith-ai/Ornith-1.0-9B (vLLM ≥0.19.1, qwen3_xml, qwen3 reasoning)
- `[URL]` IQuest-Coder-V1-7B-Instruct — https://huggingface.co/IQuestLab/IQuest-Coder-V1-7B-Instruct (qwen3_coder, Instruct에 reasoning parser 금지)
