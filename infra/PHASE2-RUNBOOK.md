# Phase 2 런북 — 설치 직후 검증

`infra/docker-compose.yml` 의 3개 서비스(vLLM · LiteLLM · Prometheus)를 설치한 직후, **이 순서대로** 실행하고 **P01~P10 10개 조건**으로 판정한다.

## 이 문서의 지위

- 여기 적힌 **통과 기준은 사전에 정의한 판정선**이다. 실행 결과가 아니다.
- 실제 PASS/FAIL 은 각 명령을 실행해 나온 출력으로만 정한다. 실행하지 않은 항목을 PASS 로 적지 않는다.
- 모든 명령은 저장소 루트에서 `infra` 로 이동한 뒤 실행한다. 셸은 Windows `cmd` 전제다.

```bat
cd infra
```

## 변수 준비 (모든 단계 공통)

표의 명령에 나오는 `%VLLM_PORT%` `%LITELLM_PORT%` `%PROM_PORT%` `%MODEL_NAME%` `%VLLM_API_KEY%` `%LITELLM_MASTER_KEY%` 는 `infra/.env` 값을 현재 셸로 읽어와 확장한다. 매 세션 시작 시 한 번 실행한다.

```bat
for /f "usebackq tokens=1,* delims==" %A in (`findstr /b "VLLM_PORT=" .env`) do set "VLLM_PORT=%B"
for /f "usebackq tokens=1,* delims==" %A in (`findstr /b "LITELLM_PORT=" .env`) do set "LITELLM_PORT=%B"
for /f "usebackq tokens=1,* delims==" %A in (`findstr /b "PROM_PORT=" .env`) do set "PROM_PORT=%B"
for /f "usebackq tokens=1,* delims==" %A in (`findstr /b "MODEL_NAME=" .env`) do set "MODEL_NAME=%B"
for /f "usebackq tokens=1,* delims==" %A in (`findstr /b "VLLM_API_KEY=" .env`) do set "VLLM_API_KEY=%B"
for /f "usebackq tokens=1,* delims==" %A in (`findstr /b "LITELLM_MASTER_KEY=" .env`) do set "LITELLM_MASTER_KEY=%B"
```

> `.env` 가 아직 없으면 이 블록은 실패한다. 먼저 `## 기동` 1)~2) 로 `.env` 를 만든 뒤 돌아온다.

---

## 설치 확인

설치 직후 아래 3개만 확인한다. 하나라도 실패하면 기동으로 넘어가지 않는다.

```bat
docker --version
docker compose version
docker run --rm --gpus all nvidia/cuda:12.4.0-base-ubuntu22.04 nvidia-smi
```

- 1번: Docker 엔진이 설치되어 버전 문자열이 출력된다.
- 2번: Compose **v2** 플러그인(`docker compose ...`, 하이픈 없는 형태)이 응답한다. `docker-compose`(v1) 가 아니라 `docker compose` 다.
- 3번: 컨테이너 안에서 GPU 이름 · 드라이버 · 메모리가 출력된다. 여기서 비면 GPU 패스스루가 안 된 것이고, 그 상태로는 이후 단계가 모두 무의미하다.

---

## 기동

### 1) `.env` 생성

```bat
copy .env.example .env
```

### 2) 키 두 개 채우기

`.env.example` 의 `VLLM_API_KEY=` 와 `LITELLM_MASTER_KEY=` 는 비어 있다. 표준 라이브러리로 값을 만들고 `.env` 에 붙여 넣는다.

```bat
python -c "import secrets;print('VLLM_API_KEY='+secrets.token_hex(32));print('LITELLM_MASTER_KEY='+secrets.token_hex(32))"
```

값이 들어갔는지는 **키를 출력하지 않고** 확인한다(둘 다 `SET` 이어야 한다).

```bat
python -c "import re;t=open('.env',encoding='utf-8').read();[print(k,'SET' if re.search('^'+k+'=.+',t,re.M) else 'EMPTY') for k in ['VLLM_API_KEY','LITELLM_MASTER_KEY']]"
```

`infra/.env` 는 저장소에 커밋하지 않는다.

```bat
git status --short infra
```

### 3) 기동

```bat
docker compose up -d
docker compose ps
```

### 4) healthy 대기

첫 기동은 named volume `vllm-models` 에 모델 가중치를 내려받으므로 수 분이 걸린다. compose 의 vLLM healthcheck 는 `start_period: 300s`, `interval: 30s` 다. `vllm` 이 `healthy` 가 될 때까지 기다린다.

```bat
docker compose ps --format "table {{.Name}}\t{{.Status}}"
docker compose logs --tail 60 vllm
```

기대 상태(판정선): `vllm` = `healthy`, `litellm` = `Up`(vLLM healthy 이후 시작), `prometheus` = `Up`.

---

## 자동 점검

자동 점검 러너는 `infra/scripts/phase2_check.py` 다. 먼저 존재를 확인한다.

```bat
dir infra\scripts\phase2_check.py
```

- **존재하면** 아래 두 명령으로 P01~P10 을 자동 판정한다.

```bat
python infra/scripts/phase2_check.py --list
python infra/scripts/phase2_check.py
```

- `--list` 는 점검 항목 ID 와 점검 내용만 출력하고 아무 것도 실행하지 않는다. 무엇을 검사하는지 먼저 확인할 때 쓴다.
- 인자 없이 실행하면 P01~P10 을 순서대로 실행하고, 항목별 `PASS`/`FAIL` 과 최종 `RESULT` 를 출력한다.
- 종료 코드 계약: `0` = 10개 전부 PASS, `1` = 하나 이상 FAIL. (`infra/scripts/check_config.py` 와 같은 규약)

- **없으면** 자동 점검을 건너뛰고 `## 항목별 수동 점검` 표를 P01 부터 순서대로 직접 실행한다. 없는 스크립트를 실행한 것으로 적지 않는다.

> `phase2_check.py` 의 판정 항목은 아래 `## 항목별 수동 점검` 표와 같은 P01~P10 이어야 한다. 두 곳이 어긋나면 **이 표를 기준**으로 삼고 스크립트를 맞춘다.

---

## 항목별 수동 점검

자동 점검이 FAIL 이거나 스크립트가 없을 때, 아래 표를 위에서 아래로 실행한다. 열: `ID | 점검 내용 | 명령 | 통과 기준`.

| ID | 점검 내용 | 명령 | 통과 기준 |
|---|---|---|---|
| P01 | Docker 엔진 동작 | `docker --version` 및 `docker info --format "{{.ServerVersion}}"` | 버전 문자열이 출력되고 `ServerVersion` 이 비어 있지 않다 |
| P02 | Compose v2 플러그인 | `docker compose version` | `Docker Compose version v2...` 형태로 응답한다 (v1 `docker-compose` 아님) |
| P03 | GPU 패스스루 | `docker run --rm --gpus all nvidia/cuda:12.4.0-base-ubuntu22.04 nvidia-smi` | 컨테이너 안에서 GPU 이름 · 드라이버 · 메모리가 출력된다 |
| P04 | `.env` 필수 키 채워짐 | `python -c "import re;t=open('.env',encoding='utf-8').read();[print(k,'SET' if re.search('^'+k+'=.+',t,re.M) else 'EMPTY') for k in ['VLLM_API_KEY','LITELLM_MASTER_KEY']]"` | 두 줄 모두 `SET` (키 값 자체는 출력하지 않는다) |
| P05 | compose 구성 유효 | `docker compose config` | 오류 없이 해석된 구성이 출력된다(종료 코드 0). 3개 서비스와 `${...}` 가 `.env` 값으로 치환되어 보인다 |
| P06 | 3개 서비스 기동 · healthy | `docker compose ps --format "table {{.Name}}\t{{.Status}}"` | `vllm` = `healthy`, `litellm` = `Up`, `prometheus` = `Up` |
| P07 | vLLM 직접 요청 | `curl -s -o NUL -w "%{http_code}\n" http://localhost:%VLLM_PORT%/v1/chat/completions -H "Content-Type: application/json" -H "Authorization: Bearer %VLLM_API_KEY%" -d "{\"model\":\"%MODEL_NAME%\",\"messages\":[{\"role\":\"user\",\"content\":\"ping\"}],\"max_tokens\":16,\"stream\":false}"` | HTTP `200`. 본문 확인 시 `choices[0].message.content` 가 비어 있지 않다 |
| P08 | LiteLLM 경유 요청 | `curl -s -o NUL -w "%{http_code}\n" http://localhost:%LITELLM_PORT%/v1/chat/completions -H "Content-Type: application/json" -H "Authorization: Bearer %LITELLM_MASTER_KEY%" -d "{\"model\":\"%MODEL_NAME%\",\"messages\":[{\"role\":\"user\",\"content\":\"ping\"}],\"max_tokens\":16,\"stream\":false}"` | HTTP `200`, `choices[0].message.content` 가 비어 있지 않다 |
| P09 | Prometheus 스크레이프 UP | `curl -s http://localhost:%PROM_PORT%/api/v1/targets` 및 `curl -s -o NUL -w "%{http_code}\n" http://localhost:%VLLM_PORT%/metrics` | `job="vllm"` 타깃의 `health` 가 `up` 이고, `/metrics` 가 `200` (vLLM 키 미들웨어가 앞에 있으면 `401` — 이 경우도 지표 경로는 살아 있으므로 §`## 실패 시 조치` P09 로 처리) |
| P10 | 5 동시 스트림 | `python scripts\measure_5stream.py` | 종료 코드 `0`(5/5 성공) **이고** 5개 스트림 전부 출력 처리량이 `10 tok/s` 이상 [목표, CANON C22] |

판정에 쓰는 수치 기준(10 tok/s [CANON C22 목표], 5 동시 100% 성공, ITL p95 50 ms [판정선; CANON L-08 실측 p95 27.48 ms는 이내])은 `infra/README.md` 의 `## 합격선` 과 같은 값이다. P10 은 성공률과 스트림당 처리량(end-to-end)만 본다. 세부 ITL·TTFT 분포는 `measure_5stream.py` 출력에서 함께 읽어 `## 판정` 기록에 남긴다.

---

## 실패 시 조치

항목별 대표 원인과 확인 명령이다. 명령은 진단용이며, 설정을 바꾼 뒤에는 캐시를 비우고 해당 항목부터 다시 잰다.

### P03 GPU 가 안 보인다

원인: Docker Desktop 이 WSL2 백엔드가 아니거나 GPU 가상화가 꺼져 있다.

```bat
wsl --status
wsl -l -v
docker info --format "{{.ServerVersion}}"
docker run --rm --gpus all nvidia/cuda:12.4.0-base-ubuntu22.04 nvidia-smi -L
```

`nvidia-smi -L` 이 비면 모델 문제가 아니라 컨테이너 런타임 문제다.

### P04 `.env` 키가 EMPTY

원인: `.env` 를 만들고 키를 채우지 않았거나, 채운 뒤 컨테이너를 재생성하지 않았다.

```bat
python -c "import re;t=open('.env',encoding='utf-8').read();print('VLLM_API_KEY',bool(re.search('^VLLM_API_KEY=.+',t,re.M)));print('LITELLM_MASTER_KEY',bool(re.search('^LITELLM_MASTER_KEY=.+',t,re.M)))"
docker compose config
docker compose up -d --force-recreate
```

### P05 `docker compose config` 가 오류

원인: `.env` 의 포트 값이 비었거나 숫자가 아니거나, compose 문법이 깨졌다.

```bat
docker compose config
findstr /b "VLLM_PORT= LITELLM_PORT= PROM_PORT=" .env
```

### P06 `vllm` 이 계속 `starting` / `unhealthy`

원인: 가중치 다운로드 중이거나, KV 캐시가 `MAX_MODEL_LEN` 을 담지 못하거나, 포트 충돌.

```bat
docker compose ps
docker compose logs --tail 100 vllm
docker compose logs --tail 100 vllm | findstr /i "KV cache max_model_len out of memory"
docker volume ls | findstr vllm-models
nvidia-smi --query-gpu=memory.free,memory.used --format=csv
netstat -ano | findstr ":%VLLM_PORT% :%LITELLM_PORT% :%PROM_PORT%"
```

첫 기동은 `start_period` 300초 안에 끝나지 않을 수 있다. 볼륨이 비면 매번 다시 받는다. Windows 경로 바인드 마운트로 우회하지 않는다.

### P07 vLLM 직접 요청이 401 / 404 / 연결 실패

원인: `401` 은 키 불일치, `404` 는 `model` 이름 불일치, 연결 실패는 컨테이너 미기동.

```bat
docker inspect local-llm-vllm --format "{{.Config.Env}}"
curl -s http://localhost:%VLLM_PORT%/v1/models -H "Authorization: Bearer %VLLM_API_KEY%"
docker compose ps
```

`/v1/models` 의 `id` 가 `.env` 의 `MODEL_NAME` 과 같은지 확인한다.

### P08 LiteLLM 경유가 `model not found` / 연결 실패

원인: `litellm/config.yaml` 은 백엔드를 `http://vllm:8000/v1`(서비스 이름)로 본다. LiteLLM 이 vLLM healthy 전에 떴거나 마스터 키가 틀렸다.

```bat
docker compose logs --tail 60 litellm
docker inspect local-llm-litellm --format "{{.Config.Env}}"
docker compose restart litellm
```

### P09 Prometheus 타깃이 `DOWN` 또는 `/metrics` 가 `401`

원인: vLLM 키 미들웨어가 `/metrics` 앞에 있거나, 스크레이프 타깃 이름이 틀렸다.

```bat
curl -s http://localhost:%PROM_PORT%/api/v1/targets
curl -s -o NUL -w "%{http_code}\n" http://localhost:%VLLM_PORT%/metrics
docker compose logs --tail 60 prometheus
```

`401` 이면 `infra/prometheus/prometheus.yml` 스크레이프에 bearer 토큰을 넣어야 한다. 지표를 못 읽어도 P10 핵심 지표는 `measure_5stream.py` 산출값으로 판정할 수 있다.

### P10 5 동시에서 실패 / 처리량 미달

원인: 실제 동시성이 KV 보다 크거나(`preempt`), 워밍업 없이 잰 콜드 값이거나, 앞선 실행의 prefix cache 가 남아 있다.

```bat
curl -s http://localhost:%PROM_PORT%/api/v1/query?query=vllm:num_requests_waiting
docker compose logs --tail 100 vllm | findstr /i "preempt"
nvidia-smi --query-gpu=memory.free,utilization.gpu,temperature.gpu,power.draw --format=csv
docker compose restart vllm
python scripts\measure_5stream.py
```

`preempt` 가 반복되면 `MAX_NUM_SEQS` 또는 `MAX_MODEL_LEN` 을 낮춘다. 비교가 필요하면 `docker compose restart vllm` 으로 캐시를 비운 뒤 다시 잰다.

---

## 판정

- **P01~P10 전부 PASS** → 다음 단계로 넘어간다.
- **하나라도 FAIL** → 어느 항목인지 **ID 로 기록**하고, 해당 항목의 `## 실패 시 조치` 로 원인을 좁힌다. 고친 뒤에는 그 항목부터 다시 잰다.

기록 양식(항목별로 출력에서 본 값을 그대로 적는다. 보기 좋게 쓰지 않는다):

| ID | 결과 | 관측값(명령 출력에서 그대로) | 시각 |
|---|---|---|---|
| P01 | PASS / FAIL | 예: `Docker version 27.x.y, build ...` | |
| P02 | PASS / FAIL | 예: `Docker Compose version v2.x.y` | |
| P03 | PASS / FAIL | 예: GPU 이름 · 메모리 · 드라이버 줄 | |
| P04 | PASS / FAIL | 예: `VLLM_API_KEY SET` / `LITELLM_MASTER_KEY SET` | |
| P05 | PASS / FAIL | 예: 종료 코드, 오류 유무 | |
| P06 | PASS / FAIL | 예: `vllm healthy` / `litellm Up` / `prometheus Up` | |
| P07 | PASS / FAIL | 예: `200` | |
| P08 | PASS / FAIL | 예: `200` | |
| P09 | PASS / FAIL | 예: `health=up`, `/metrics` `200` | |
| P10 | PASS / FAIL | 예: 종료 코드, 스트림별 tok/s (end-to-end), ITL p95 | |

판정 금지 사항:

- 실행하지 않은 항목을 PASS 로 적지 않는다.
- FAIL 을 "대충 될 것" 으로 넘기지 않는다. 원인을 좁힌 결과와 다음 조치를 함께 남긴다.
- 포트가 `.env` 에서 바뀌었으면 표의 `%...%` 값이 실제 값인지 먼저 확인한다. 컨테이너 내부 포트(8000 / 4000 / 9090)는 고정이다.

---

## 정정 이력

| 날짜 | 문서/절 | 이전 서술 → 새 서술 | 근거 |
|---|---|---|---|
| 2026-11-28 | `infra/PHASE2-RUNBOOK.md` P10 | '10 tok/s' → '[CANON C22 목표]'로 성격 명시 | CANON C22 |
| 2026-11-28 | §판정 | ITL p95 50 ms 기준에 CANON L-08 실측(27.48 ms) 병기, tok/s를 end-to-end로 명시 | CANON L-08·C22 |

- 이 문서는 사전 판정선 문서다. 실측값은 CANON을 따르며, 측정 결과 기록은 삭제하지 않았다.
