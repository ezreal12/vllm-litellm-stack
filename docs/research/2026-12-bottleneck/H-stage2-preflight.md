# H — Stage 2 Preflight (wave 1)

- run: `run_inst_af82cb368efc40538611_64`
- task: w1 · wave 1 · profile write
- 작성일: 2026-12-03 (captured_at `2026-12-03T02:25:23+09:00`)
- 성격: **preflight only**. 설정 변경 0건, 컨테이너 기동 0건, HTTP 호출 0건, `infra/.env` 열람 0건.
- 판정 권한: 이 문서는 **사실 기록**이다. ID4–ID10의 PASS/FAIL/BLOCKED는 Verifier-Team-Member가 원자료를 직접 읽어 판정한다. 아래 GO/NO-GO는 "지금 실행 가능한가"라는 preflight 게이트일 뿐 verdict가 아니다.
- 원자료: `docs/research/2026-12-bottleneck/data/stage2/preflight/preflight-raw.json`

## 1. 서버 상태 — 사용 불가 (Docker daemon 미기동)

Docker CLI는 있으나 **desktop-linux 엔진이 응답하지 않는다**. 따라서 vLLM·LiteLLM·Prometheus의 실행 상태를 조회할 수 없고, 추론 서버도 서비스되지 않는 상태다.

| 확인 | 실제 출력 | 해석 |
|---|---|---|
| `docker context ls` | active = `desktop-linux` → `npipe:////./pipe/dockerDesktopLinuxEngine` | 컨텍스트는 정상, 엔진만 미기동 |
| `docker compose ps` (repo root) | `no configuration file provided: not found` | compose 정본은 root가 아니라 `infra/docker-compose.yml` |
| `docker compose -f infra/docker-compose.yml ps` | `failed to connect to the docker API at npipe:////./pipe/dockerDesktopLinuxEngine; ... The system cannot find the file specified.` | **daemon unreachable → 컨테이너 상태 미측정** |
| `docker compose -f infra/docker-compose.yml logs --tail 40 vllm` | 같은 daemon 연결 오류 | vLLM 로그 미확보 |
| `docker volume ls` | 같은 daemon 연결 오류 | 볼륨 목록 미확보 |

- 서버 상태 표기: **unavailable / container state 미측정** (daemon down). "컨테이너가 stopped"라고 단정하지 않는다 — 조회 자체가 불가능했다.
- `docker compose ps`는 실패했고, `phase2_check.py`는 실행하지 않았다. 이유: (a) 선행조건인 서버 healthy 불충족, (b) 이 스크립트는 `infra/.env`를 직접 읽으므로 이 Task의 금지 범위와 충돌. 서버 변경 Task에서는 기동 후 `docker compose ps` + `phase2_check.py`로 확인해야 한다.

### 기동 명령 (기록만, 실행하지 않음)

선행: **Docker Desktop을 시작**해 `desktop-linux` 엔진이 응답하게 만든다.

```bat
cd infra
docker compose up -d
```

권장 래퍼(compose up → vLLM healthy 대기 → LiteLLM 200 대기 → 워밍업 1회):

```bat
cd infra
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\up.ps1
```

출처: `infra/README.md` §실행 순서 4)·4-1, `infra/docker-compose.yml` healthcheck(`start_period: 300s`). `scripts/up.ps1` 존재 확인함(`infra/scripts/up.ps1`).

## 2. GPU

| 항목 | 값 | 출처 |
|---|---|---|
| GPU 수 | **1** | `nvidia-smi -L` → `GPU 0: NVIDIA GeForce RTX 5060 Ti` 1줄 |
| 이름 | NVIDIA GeForce RTX 5060 Ti | `nvidia-smi --query-gpu=name,...` |
| memory.total | 16,311 MiB | 같은 쿼리 |
| memory.free (idle) | **15,387 MiB** | 같은 쿼리, 컨테이너 미기동 상태 |
| driver_version | 610.88 | 같은 쿼리 |
| compute_cap | 12.0 (sm_120) | 같은 쿼리 |

GPU는 1장뿐이다. 두 번째 GPU는 `nvidia-smi -L`에 없다 → ID10(TP=2)의 물리 전제 미충족.

## 3. 현재 vLLM 플래그 (선언값)

정본은 `infra/docker-compose.yml`. **런타임 관측값은 미측정**(서버 down). `${...}` 항목의 실제 값은 `infra/.env`에 있으며 이 Task에서는 열지 않았다. 아래 "example default"는 `infra/.env.example`의 문서화된 기본값일 뿐 실제 값이 아니다.

| 플래그 | compose 선언 | 실제 런타임 값 | 비고 |
|---|---|---|---|
| `--model` | `Qwen/Qwen2.5-7B-Instruct-AWQ` | 미측정 | compose에 하드코딩(24행) |
| `--served-model-name` | `${MODEL_NAME}` | 미열람(`infra/.env`) | example `local-7b`(README는 `openai/local-7b`로 기술) |
| `--max-model-len` | `${MAX_MODEL_LEN}` | 미열람(`infra/.env`) | example `32768` |
| `--max-num-seqs` | `${MAX_NUM_SEQS}` | 미열람(`infra/.env`) | example `5` |
| `--max-num-batched-tokens` | `2048` | 미측정 | compose 하드코딩(32행) |
| `--gpu-memory-utilization` | `${GPU_MEM_UTIL}` | 미열람(`infra/.env`) | example `0.90` |
| `--kv-cache-dtype` | **미설정** | 미측정 | 엔진 기본(README 기록: bf16). fp8 아님 |
| prefix caching | **미설정** | 미측정 | 엔진 기본 on(README 기록: V1 APC) |
| 기타 | `--host 0.0.0.0`, `--port 8000`, `--api-key ${VLLM_API_KEY}`, `--structured-outputs-config {"backend":"xgrammar"}` | 미측정 | 키 값은 기록하지 않음 |
| 이미지 | `vllm/vllm-openai:v0.11.0` | 미측정 | |
| GPU 예약 | `deploy...devices.count: all` | — | 1장 환경에서는 1장 |
| HF_HOME(컨테이너) | `/root/.cache/huggingface` | — | named volume `vllm-models` 마운트 |

## 4. 모델 캐시 상태

| 대상 | 상태 | 근거 |
|---|---|---|
| 서빙 캐시 (named volume `vllm-models` → `/root/.cache/huggingface`) | **미측정** | `docker volume ls` 불가(daemon down). 볼륨 내부는 확인하지 못했다 |
| `Qwen/Qwen2.5-Coder-3B-Instruct` | **MISSING** (호스트 기본 캐시 기준) | `%USERPROFILE%\.cache\huggingface\hub`에 `models--Qwen--Qwen2.5-Coder-3B-Instruct` 없음 |
| `Qwen/Qwen3-4B` | **MISSING** (호스트 기본 캐시 기준) | `models--Qwen--Qwen3-4B` 없음 |
| `microsoft/Phi-4-mini-instruct` | **MISSING** (호스트 기본 캐시 기준) | `models--microsoft--Phi-4-mini-instruct` 없음 |

- 호스트 기본 캐시에 있는 항목은 `ModernBERT-base`, `kompress-v2-base`, `laya`, `mdeberta-v3-base`, `roberta-large` 등이며 위 3개 모델과 현재 서빙 모델은 없다.
- 중요 한계: vLLM은 **호스트 캐시가 아니라 named volume**을 쓴다. 따라서 "MISSING"은 호스트 캐시 사실이고, 서빙 볼륨 안의 존재 여부는 **미측정**이다. ID7 착수 전에는 볼륨 내부를 직접 확인해야 한다.

## 5. git_sha

| 항목 | 값 |
|---|---|
| HEAD | `f04d2acd3fa3bf2e989a9663f6c40e72d4266ec4` |
| commit date | 2026-12-03 01:45:11 +0900 |
| subject | `chore: commit stage 1 application and pending research artifacts` |
| worktree | 미커밋(untracked) 2건: `H-stage2-plan-evidence.md`, `data/stage2/` (이번 preflight 산출물 포함) |

## 6. ID4–ID10 Go/No-Go (preflight 게이트)

공통 전제: 서버 변경이 필요한 실험은 **같은 Task 안에 원복 절차**를 넣고, 종료 시 `docker compose ps` + `phase2_check.py`로 확인한다. 운영 기본값(model·util·KV dtype·slots·batch)은 사용자 승인 없이 영구 변경하지 않는다.

| ID | 실험 | 지금 실행? | 막는 것 / 선행조건 |
|---|---|---|---|
| ID4 | APC 적중률·TTFT (공유 prefix 8k/12k/16k) | **NO-GO** | 서버 down. healthy vLLM + 5×15k 부하 하네스 필요. APC는 기본 on이라 플래그 변경은 불필요할 수 있으나 런타임 확인은 미측정 |
| ID5 | compaction on/off (16 vs 8) | **NO-GO** | 서버 down. compaction은 클라이언트 측이지만 측정에는 healthy 서버 필요. 품질·tool_calls 보존은 미측정 |
| ID6 | 5×15k · util 0.70 | **NO-GO** | 서버 down + **설정 변경**(`GPU_MEM_UTIL` 0.90→0.70)과 재기동 필요. 승인 + 원복 + `docker compose ps`/`phase2_check.py` 확인 필수 |
| ID7 | 3B/4B 모델 평가 (Coder-3B, Qwen3-4B, Phi-4-mini) | **NO-GO** | 서버 down. 3개 모델이 호스트 캐시에 없음(서빙 볼륨은 미측정). 모델 교체는 사용자 승인 필요, Coder-3B는 비상업 라이선스 |
| ID8 | FP8/NVFP4 커널 스모크 (sm_120) | **NO-GO** | 서버 down + 플래그 변경·재기동·원복 필요. cc 12.0(sm_120) 하드웨어는 존재하나 vLLM 0.11.0 실제 경로는 미확인. fp8 KV 채택 결정과 분리된 스모크 |
| ID9 | KV 오프로드 | **NO-GO** | 서버 down. vLLM 0.11.0에 "설정만 켜는" 네이티브 경로 없음(계획 근거: `docs/JOURNAL.md:200`, `D-kv-compression.md`). 커넥터 경로만 존재 |
| ID10 | TP=2 / GPU 2장 | **NO-GO** | **GPU 1장뿐**(`nvidia-smi -L`). 2장 구매 미결정, 5×32k 기본 약속 제외 상태. WSL2 vLLM TP 경로 미검증 |

판정 요약(사실 기준): 실행 가능 **0건**, 차단 **7건**. 차단 사유는 (a) 서버 down 4건(ID4·ID5·ID7·ID9 공통), (b) 설정 변경+원복 필요 3건(ID6·ID8), (c) 하드웨어 부재 1건(ID10, ID8과 중복 계상 가능).

## 7. 비밀값 취급

- `infra/.env`를 읽거나 출력하지 않았다. API 키는 `VLLM_API_KEY`·`LITELLM_MASTER_KEY` 같은 **환경변수 참조 이름**으로만 등장하며 값은 어디에도 기록하지 않았다.
- 이 문서와 `preflight-raw.json`에 키·토큰·포트 실값은 없다. 포트는 `.env` 정본이므로 미열람으로 표기했다.

## 8. 미측정 항목 (명시)

- 컨테이너 실행 상태, vLLM 기동 로그, KV 캐시 크기: Docker daemon down → **미측정**.
- `infra/.env` 기반 실제 플래그 값(max-model-len, max-num-seqs, gpu-mem-util, served-model-name): **미열람**.
- named volume `vllm-models` 내부 모델 캐시: **미측정**.
- 서버 응답(HTTP 200, TTFT, ITL, tok/s): **미측정** — 이 Task는 HTTP를 호출하지 않는다.
