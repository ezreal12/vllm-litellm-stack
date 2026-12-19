# 로컬 LLM 추론 스택 — 실행 안내서
> **실측 후 갱신 (2026-11-27)**
> - 이 PC의 WSL이 8000·4000·9090 포트를 이미 쓰고 있었다. 그래서 호스트 포트를 **18000·14000·19090** 으로 바꿨다. 실제 값은 `infra/.env` 가 정본이다.
> - LiteLLM 모델명은 vLLM의 `--served-model-name` 과 같아야 한다(`openai/local-7b`). 다르면 404가 난다.
> - LiteLLM 이미지는 `ghcr.io/berriai/litellm:main-latest` 를 쓴다. `v1.77.0` 태그는 존재하지 않는다.
> - 첫 요청은 약 21초가 걸린다. 유휴 60초 이상 뒤 첫 요청이며 연산이 아니라 대기다(GPU 17 W, 실측) [CANON L-01·L-07, 실측]. 그 뒤 요청은 길이에 비례해 빠르다 [CANON L-04, 실측]. (24k×5 조건의 TTFT는 별도로 27,301 ms다 [CANON L-02].)
> - 기동 직후 `python infra\scripts\warmup.py --once` 를 한 번 돌리면 콜드 스타트를 흡수한다. 계속 유지하려면 `--interval 45` 로 띄워 둔다.
> - 상세 수치와 해석: `PHASE3-RESULT.md`.
> - **2026-12-03 모델 교체**: 백엔드 기본 모델을 `Qwen/Qwen2.5-Coder-7B-Instruct-AWQ`로 바꿨다. API 별칭 `local-7b`는 기존 클라이언트 호환을 위해 유지한다.


로컬 LAN 전용 단일 GPU 추론 스택이다. 대상 하드웨어는 16GB 단일 NVIDIA GPU(RTX 5060 Ti 16GB, sm_120)이고, 모델은 Qwen2.5-Coder-7B-Instruct-AWQ, 엔진은 vLLM, 앞단은 LiteLLM, 관측은 Prometheus 다.

- 확정된 구성: Docker Desktop, vLLM, Qwen2.5-Coder-7B-Instruct-AWQ, 컨텍스트 32768, 슬롯 5, 대기열 8, 로컬 LAN, LiteLLM, Prometheus
- 이 문서의 모든 수치는 **판정선 또는 산술 계산**이다. 실제 달성 여부는 `## 실행 순서` 6단계 측정으로만 확정된다.
- 비밀값은 `infra/.env` 에만 둔다. 이 문서·`docker-compose.yml`·`.env.example` 에는 실제 키를 쓰지 않는다.
- 측정·판정에 쓰는 명령은 표준 라이브러리(`json`, `urllib`, `asyncio`, `statistics`, `secrets`)만 사용한다. 별도 패키지를 설치하지 않는다.

## 파일 구성

| 파일 | 역할 |
|---|---|
| `infra/docker-compose.yml` | vLLM·LiteLLM·Prometheus 3개 서비스, 이미지 태그와 플래그 고정 |
| `infra/.env.example` | 호스트별 값(포트·키·모델명·컨텍스트·슬롯)의 원본. 실제 값은 `infra/.env` 로 복사해 채운다 |
| `infra/litellm/config.yaml` | LiteLLM 단일 백엔드(`http://vllm:8000/v1`)와 마스터 키 참조 |
| `infra/prometheus/prometheus.yml` | `vllm:8000/metrics` 스크레이프(15초 간격) |
| `infra/scripts/measure_5stream.py` | 5 동시 스트림 측정 스크립트의 경로. 6단계에서 존재를 확인한 뒤 실행한다 |

모델 가중치는 `vllm-models` **named volume** 에만 저장한다. Windows 호스트 경로를 컨테이너에 바인드 마운트하지 않는다 — 경로 변환·권한·WDDM 공유 메모리 문제를 피하기 위해서다.

## 사전 조건

1. Windows 11 (WSL2 사용 가능 상태)
2. NVIDIA 드라이버 설치. 드라이버 버전을 기록해 둔다. 회귀 비교는 같은 드라이버에서만 성립한다.
3. WSL2 + Ubuntu-24.04 배포판
4. Docker Desktop 설치, 설정에서 **WSL2 백엔드** 사용, `Resources > WSL integration` 에서 Ubuntu-24.04 활성화
5. GPU 가상화가 WSL2 로 전달되는지 확인

```bat
wsl --status
wsl -l -v
nvidia-smi --query-gpu=name,memory.total,memory.free,driver_version,compute_cap --format=csv
```

기대 상태: `wsl --status` 의 기본 버전이 2, `wsl -l -v` 의 `VERSION` 열이 2, `nvidia-smi` 가 GPU 이름과 16,311 MiB 급 총량을 보고. `compute_cap` 은 12.0 이다(vLLM 최소 요구 7.5 이상).

공개 포트는 로컬 LAN 에서만 닿아야 한다. 인터넷 구간에 그대로 노출하지 않는다.

> Docker Desktop 이 WSL2 백엔드가 아니면 `--gpus all` 이 GPU 를 못 본다. 이 경우 1단계가 실패하고, 그 상태로는 이후 단계가 모두 무의미하다.

## 실행 순서

모든 명령은 저장소 루트에서 `infra` 로 이동한 뒤 실행한다.

```bat
cd infra
```

### 1) GPU 확인 (컨테이너에서 GPU 가 보이는가)

```bat
docker run --rm --gpus all nvidia/cuda:12.4.0-base-ubuntu22.04 nvidia-smi
```

통과 조건: 컨테이너 안에서 GPU 이름·드라이버·메모리가 출력된다. 여기서 실패하면 `## 실패 시 확인` 1번으로 간다.

### 2) vLLM 플래그 이름 확인 (이미지 태그 고정)

vLLM 은 마이너 버전마다 serve 인자 이름이 바뀐다. `docker-compose.yml` 이 쓰는 플래그가 이 이미지에 존재하는지 먼저 확인한다.

```bat
docker run --rm vllm/vllm-openai:v0.11.0 --help | findstr max-model-len
docker run --rm vllm/vllm-openai:v0.11.0 --help | findstr /i "max-num-seqs gpu-memory-utilization served-model-name api-key host port max-num-queued"
```

이미지에 존재하지 않는 이름이 있으면 compose 를 고치기 전에 그 이미지의 실제 이름을 확인한다. 이름을 추측해서 넣지 않는다.

확장 경로에서만 쓰는 플래그도 같은 방법으로 확인한다(현재 compose 에는 없다).

```bat
docker run --rm vllm/vllm-openai:v0.11.0 --help | findstr /i "kv-cache-dtype tensor-parallel-size"
```

대기열 상한(`## 설정값과 근거` 의 "대기열 8" 행)은 여기서 후보 플래그의 존재를 확인한 뒤 채택 여부를 정한다.

### 3) `.env` 생성

```bat
copy .env.example .env
```

키 두 개를 채운다. 생성은 표준 라이브러리로 한다(별도 도구 불필요).

```bat
python -c "import secrets;print('VLLM_API_KEY='+secrets.token_hex(32));print('LITELLM_MASTER_KEY='+secrets.token_hex(32))"
```

출력된 두 줄을 `infra/.env` 의 해당 항목에 붙여 넣는다. 채워졌는지는 값 없이 확인한다.

```bat
python -c "import re;t=open('.env',encoding='utf-8').read();[print(k,'SET' if re.search('^'+k+'=.+',t,re.M) else 'EMPTY') for k in ['VLLM_API_KEY','LITELLM_MASTER_KEY']]"
```

둘 다 `SET` 이어야 한다. `infra/.env` 는 저장소에 커밋하지 않는다.

```bat
git status --short infra
```

### 4) 기동 및 healthy 확인

```bat
docker compose up -d
docker compose ps
```

`vllm` 이 `healthy` 가 될 때까지 기다린다. 첫 기동은 named volume 에 모델 가중치를 내려받으므로 수 분이 걸린다(healthcheck `start_period` 300초). 진행 상황은 로그로 본다.

```bat
docker compose logs --tail 60 vllm
docker compose ps --format "table {{.Name}}\t{{.Status}}"
```

통과 조건: `vllm` 이 `healthy`, `litellm` 이 `Up`(vLLM healthy 이후 시작), `prometheus` 가 `Up`. 기동 로그에 KV 캐시 크기 줄이 찍히면 그 값을 기록한다 — 5단계 이후 판정의 기준값이 된다.

기동 직후 **워밍업 1회**: `python scripts\warmup.py --once` — 기본 base URL 은 `http://127.0.0.1:14000/v1`(localhost 는 거부), 첫 요청의 콜드 스타트를 흡수한다. 계속 유지하려면 `--interval 45` 로 띄워 둔다.

#### 4-1) 자동 기동 스크립트 (권장)

`up.ps1` 은 위 4단계를 한 번에 처리한다: `docker compose up -d` → `vllm` healthy 대기 →
LiteLLM 이 200 을 줄 때까지 대기 → `warmup.py --once --nonce up-<시각>` 1회.
실행 시각·vLLM healthy 소요·워밍업 소요를 표준출력으로 남기므로 로그로 떠 두면 추적이 된다.

```bat
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\up.ps1
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\up.ps1 -SkipComposeUp   # 컨테이너는 그대로 두고 대기+워밍업만
```

| 옵션 | 기본값 | 역할 |
|---|---|---|
| `-SkipComposeUp` | 꺼짐 | `docker compose up -d` 생략. 다른 워커가 측정 중일 때 컨테이너 재생성 위험을 피한다 |
| `-VllmTimeout` | 900 | vLLM healthy 대기 상한(초) |
| `-GatewayTimeout` | 240 | LiteLLM `/health/liveliness` 대기 상한(초) |

`-SkipComposeUp` 이 없을 때도 `docker compose up -d` 는 설정이 바뀌지 않은 컨테이너를 재생성하지 않는다
(`docker compose up -d --dry-run` 으로 사전 확인 가능). 파일은 **UTF-8 BOM** 으로 저장한다
(PowerShell 5.1 이 BOM 없는 한글 스크립트를 파싱하지 못한다).

### 5) 단일 요청 (비스트리밍)

`.env` 의 키를 현재 셸로 읽어 온 뒤 요청한다.

```bat
for /f "usebackq tokens=1,* delims==" %A in (`findstr /b "VLLM_API_KEY=" .env`) do set "VLLM_API_KEY=%B"
for /f "usebackq tokens=1,* delims==" %A in (`findstr /b "VLLM_PORT=" .env`) do set "VLLM_PORT=%B"
for /f "usebackq tokens=1,* delims==" %A in (`findstr /b "LITELLM_PORT=" .env`) do set "LITELLM_PORT=%B"
for /f "usebackq tokens=1,* delims==" %A in (`findstr /b "LITELLM_MASTER_KEY=" .env`) do set "LITELLM_MASTER_KEY=%B"
for /f "usebackq tokens=1,* delims==" %A in (`findstr /b "MODEL_NAME=" .env`) do set "MODEL_NAME=%B"
```

```bat
curl -s http://localhost:%VLLM_PORT%/v1/chat/completions ^
  -H "Content-Type: application/json" ^
  -H "Authorization: Bearer %VLLM_API_KEY%" ^
  -d "{\"model\":\"%MODEL_NAME%\",\"messages\":[{\"role\":\"user\",\"content\":\"한 문장으로 자기소개를 해줘\"}],\"max_tokens\":64,\"stream\":false}"
```

통과 조건: HTTP 200, `choices[0].message.content` 가 비어 있지 않다. 401 이면 `## 실패 시 확인` 3번, 404 이면 `model` 이름 불일치다.

LiteLLM 경유도 같은 형태로 확인한다(포트만 `LITELLM_PORT`, 키는 `LITELLM_MASTER_KEY`).

```bat
curl -s http://localhost:%LITELLM_PORT%/v1/chat/completions -H "Content-Type: application/json" -H "Authorization: Bearer %LITELLM_MASTER_KEY%" -d "{\"model\":\"%MODEL_NAME%\",\"messages\":[{\"role\":\"user\",\"content\":\"ping\"}],\"max_tokens\":16,\"stream\":false}"
```

### 6) 5 동시 측정

측정 스크립트가 있는지 먼저 확인한 뒤 실행한다. 이 스크립트는 vLLM 에 5개 요청을 동시에 보내고, 요청별 TTFT·ITL·출력 토큰 수를 남긴다.

```bat
dir scripts\measure_5stream.py
python scripts\measure_5stream.py
```

측정 전후 조건을 고정한다.

- 워밍업 요청은 집계에서 제외한다. 워밍업 없이 잰 첫 묶음은 콜드 클럭·콜드 캐시 값이다.
- 판정은 평균이 아니라 p95 로 한다. 같은 서버에 연속 실행하면 prefix cache 때문에 2회차가 부풀려지므로, 비교가 필요하면 `docker compose restart vllm` 으로 캐시를 비운 뒤 잰다.
- 실행마다 `nvidia-smi --query-gpu=memory.free,utilization.gpu,temperature.gpu,power.draw --format=csv` 를 함께 기록한다.

```bat
nvidia-smi --query-gpu=memory.free,utilization.gpu,temperature.gpu,power.draw --format=csv
```

### 7) 합격선 판정

6단계 산출값을 `## 합격선` 표와 1행씩 대조한다. 세 지표(스트림당 처리량·ITL p95·5 동시 성공률)를 모두 만족해야 합격이다.

```bat
curl -s http://localhost:9090/api/v1/query?query=vllm:kv_cache_usage_perc
curl -s http://localhost:9090/api/v1/query?query=vllm:num_requests_waiting
curl -s http://localhost:9090/api/v1/query?query=histogram_quantile(0.95,sum(rate(vllm:time_to_first_token_seconds_bucket[5m]))by(le))
```

Prometheus 가 401 을 받으면 vLLM 의 API 키 미들웨어가 `/metrics` 앞에 있는 것이다. 이 경우 `infra/prometheus/prometheus.yml` 의 스크레이프 설정에 bearer 토큰을 추가해야 한다. 지표를 못 읽어도 3개 핵심 지표는 6단계 산출값으로 판정할 수 있다. 위 명령의 `9090` 은 `.env` 의 `PROM_PORT` 를 바꿨다면 그 값으로 바꾼다.

## 설정값과 근거

| 값 | 설정 위치 | 근거 문서 |
|---|---|---|
| `Qwen/Qwen2.5-Coder-7B-Instruct-AWQ` | `docker-compose.yml` `vllm.command` 의 `--model` | `docs/research/2026-11-agentic-ide/capacity.md` — 28층·4 KV head로 5×32k KV 8.75 GiB, 5×15k 약 4.1 GiB; `quality.md` — HumanEval 88.4, Aider 51.9 |
| AWQ 4비트 | 위 `--model` (사전 양자화 체크포인트) | `docs/research/16gb-agents/B04-quantization.md` — 4비트에서 AWQ/GPTQ 는 사실상 같은 체크포인트이고 vLLM 동일 커널로 돈다. AutoAWQ 아카이브(2025-05) 이후 지원은 vLLM llm-compressor 로 이동 |
| 컨텍스트 32768 | `.env` `MAX_MODEL_LEN` → `--max-model-len` | `B02-capacity.md` — 5×32k 표. `B06-fork.md` — `max_model_len` 1건을 담지 못하면 엔진이 기동을 거부하므로, 상한을 낮추는 것이 조각 조각 늘리는 것보다 안전 |
| 슬롯 5 | `.env` `MAX_NUM_SEQS` → `--max-num-seqs` | `B08-policy.md` — `max_num_seqs` 는 상한일 뿐 실제 동시성은 KV 가 결정. `B02-capacity.md` — 5×32k 8.750 GiB + 가중치 4.7 GiB = 13.45 GiB 로 예산 14.65 GiB 대비 1.20 GiB 여유 |
| 대기열 8 | LiteLLM 가상키 레이트리밋, 또는 2단계에서 이름을 확인한 vLLM 큐 상한 플래그 | `B08-policy.md` — 대기 큐 기본값은 무제한이라 과부하 시 OOM 이 된다. 상한 초과는 429 가 아니라 503 으로 돌려 클라이언트가 다른 인스턴스로 재시도하게 한다 |
| `GPU_MEM_UTIL=0.90` | `.env` → `--gpu-memory-utilization` | `B08-policy.md` — 0.7 초과 시 뜨는 경고는 "여유를 KV 로 넣으라"는 의미이며 정상. `B02-capacity.md` — WDDM 은 데스크톱과 VRAM 을 공유하므로 1~1.5 GiB 를 남긴다 |
| KV dtype 기본(bf16) | 미설정(엔진 기본값) | `B04-quantization.md` — FP8 KV 는 30k 하드검색에서 유의차가 없었고 64k 단독 측정은 없다. 32k·5스트림은 bf16 으로 예산 안이므로 낮출 이유가 아직 없다 |
| 이미지 `vllm/vllm-openai:v0.11.0` | `docker-compose.yml` `image` | `B05-engines.md` — 같은 하드웨어에서 빌드만 바뀌어도 처리량이 붕괴한 사례가 있어 버전 pin 은 전제. `B06-fork.md` — v0.11 에서 prefix 캐시 기본 해시가 sha256 이다 |
| prefix caching 기본 on | 미설정(엔진 기본값) | `B06-fork.md` — V1 APC 는 적중률 0% 에서도 처리량 감소가 1% 미만. `B02-capacity.md` — 8k 공유 prefix 재사용 시 TTFT 5~6.5배 감소 [인용, B02. 우리 APC 실측은 CANON L-12 3,048→91 ms] |
| LiteLLM `v1.77.0` + 마스터 키 | `docker-compose.yml` `litellm`, `litellm/config.yaml` | `B08-policy.md` — 백프레셔와 테넌트별 동시 요청 제한은 엔진이 아니라 API 서버 앞단에서 건다. 키는 환경변수 참조만 |
| Prometheus `v3.0.0`, `/metrics` 15초 | `prometheus/prometheus.yml` | `B10-eval.md` — TTFT·ITL·tok/s·큐 대기·KV 점유·GPU util 6개를 vLLM 이 `/metrics` 히스토그램/게이지로 직접 노출 |

## 합격선

측정은 5 동시·컨텍스트 32768 조건에서 한다. 1~5번을 모두 만족해야 합격이고, 6~7번은 진단 지표다.

| 측정 항목 | 기준 | 판정 방법 |
|---|---|---|
| 스트림당 출력 처리량 | 10 tok/s 이상 (각 스트림) [목표, CANON C22] | 요청별 `출력 토큰 수 ÷ (마지막 토큰 시각 − 첫 토큰 시각)`. 5개 스트림 전부가 10 이상이어야 한다 (end-to-end 지표) |
| ITL p95 | 50 ms 이하 [판정선. CANON L-08 실측 p95 27.48 ms는 이내] | 요청별 `(e2e − TTFT) ÷ (출력 토큰 수 − 1)` 를 모아 p95. 5 동시 묶음 전체에서 계산한다. 이 기준이 스트림당 10 tok/s(≈100 ms 간격)보다 엄격하므로, 둘 다 만족해야 한다 |
| 5 동시 성공률 | 100% | 5 동시 묶음을 반복해 HTTP 200 + 비어 있지 않은 `choices` 인 요청 수 ÷ 전체 요청 수. 재시도로 성공한 요청은 실패로 센다 |
| TTFT p95 (단일 스트림) | 800 ms 이하 (프롬프트 512 / 출력 256, 동시성 1, 워밍업 제외) [판정선, B10-eval C1. 웜 512 TTFT는 CANON L-05에서 미측정] | `B10-eval.md` C1 제안 기준. 측정 스크립트의 TTFT 분포 p95 |
| VRAM headroom | 1,024 MiB 이상 | 부하 종료 10초 후 `nvidia-smi --query-gpu=memory.free --format=csv`. `B10-eval.md` C6 |
| `kv_cache_usage_perc` | 0.85 이하 | 부하 중 최대값. `curl -s http://localhost:9090/api/v1/query?query=max_over_time(vllm:kv_cache_usage_perc[10m])` |
| 큐 대기 p95 | 200 ms 이하 | `vllm:request_queue_time_seconds` 히스토그램 p95. `B10-eval.md` C8 의 제안값(동시성 16 기준)을 이 환경의 진단값으로 준용한다. 대기열 8 이 실제로 지연을 만드는지 보는 항목이다 |

판정 규칙: 1~5번 중 하나라도 미달이면 불합격. 미달 항목은 `## 실패 시 확인` 으로 원인을 좁힌 뒤, 설정을 바꿨다면 캐시를 비우고 다시 6단계부터 잰다.

## 실패 시 확인

1. **1단계에서 GPU 가 안 보인다**
   ```bat
   wsl --status
   docker info --format "{{.ServerVersion}}"
   docker run --rm --gpus all nvidia/cuda:12.4.0-base-ubuntu22.04 nvidia-smi -L
   ```
   Docker Desktop 이 WSL2 백엔드인지, GPU 가상화가 켜져 있는지 확인한다. `nvidia-smi -L` 이 비면 컨테이너 런타임 문제이지 모델 문제가 아니다.

2. **vLLM 이 기동 중 죽거나 KV 캐시 부족을 말한다**
   ```bat
   docker compose logs --tail 100 vllm | findstr /i "KV cache memory max_model_len out of memory"
   nvidia-smi --query-gpu=memory.free,memory.used --format=csv
   ```
   KV 풀이 `MAX_MODEL_LEN` 1건조차 담지 못하면 엔진이 기동을 거부한다(`B06-fork.md`). 5건 전량을 담지 못하면 기동은 되지만 `preempt` 가 늘어난다. `GPU_MEM_UTIL` 을 조금 올리거나 `MAX_MODEL_LEN` 을 낮춘다. 호스트 데스크톱이 VRAM 을 많이 잡고 있으면 브라우저 탭을 닫고 다시 잰다.

3. **401 / 403**
   ```bat
   docker compose config
   python -c "import re;t=open('.env',encoding='utf-8').read();print('VLLM_API_KEY',bool(re.search('^VLLM_API_KEY=.+',t,re.M)));print('LITELLM_MASTER_KEY',bool(re.search('^LITELLM_MASTER_KEY=.+',t,re.M)))"
   ```
   `.env` 가 빈 값이면 컨테이너에 빈 키가 들어간다. 값을 채운 뒤 `docker compose up -d --force-recreate` 로 재생성한다. LiteLLM 은 마스터 키, vLLM 은 백엔드 키를 각각 본다.

4. **`vllm` 이 계속 `starting` / `unhealthy`**
   ```bat
   docker compose ps
   docker compose logs --tail 100 vllm
   docker volume ls | findstr vllm-models
   ```
   첫 기동은 가중치 다운로드 때문에 오래 걸린다. 볼륨이 비어 있으면 매번 다시 받는다. 네트워크가 막혀 있으면 named volume 에 가중치를 미리 넣어야 한다 — Windows 경로 바인드 마운트로 우회하지 않는다.

5. **LiteLLM 이 `model not found` 또는 연결 실패**
   ```bat
   docker compose logs --tail 60 litellm
   docker inspect local-llm-litellm --format "{{.Config.Env}}"
   ```
   `litellm/config.yaml` 의 `api_base` 는 서비스 이름 `http://vllm:8000/v1` 이어야 한다. 호스트의 `localhost` 를 쓰면 컨테이너 안에서 자기 자신을 가리킨다.

6. **포트 충돌로 기동 실패**
   ```bat
   netstat -ano | findstr ":8000 :4000 :9090"
   ```
   이미 쓰는 프로세스가 있으면 `.env` 의 `VLLM_PORT`·`LITELLM_PORT`·`PROM_PORT` 를 바꾼다. 컨테이너 내부 포트는 고정이다.

7. **5 동시에서 일부 요청이 실패하거나 느려진다**
   ```bat
   curl -s http://localhost:9090/api/v1/query?query=vllm:num_requests_waiting
   curl -s http://localhost:9090/api/v1/query?query=rate(vllm:prefix_cache_hits[5m])/rate(vllm:prefix_cache_queries[5m])
   docker compose logs --tail 100 vllm | findstr /i "preempt"
   ```
   `preempt` 가 반복되면 실제 동시성이 KV 보다 큰 것이다. `MAX_NUM_SEQS` 를 낮추거나 `MAX_MODEL_LEN` 을 낮춘다. 대기 중 요청이 8을 넘으면 앞단에서 503 으로 끊어야 한다.

8. **Prometheus 타깃이 `DOWN`**
   ```bat
   curl -s http://localhost:9090/api/v1/targets
   curl -s -o NUL -w "%{http_code}\n" http://localhost:8000/metrics
   ```
   401 이면 vLLM 키 미들웨어가 `/metrics` 앞에 있다. 스크레이프 쪽에 bearer 토큰을 넣어야 한다.

## 남은 결정

- **대기열 8의 강제 지점.** vLLM 큐 상한 플래그(2단계에서 이름 확인)로 걸지, LiteLLM 가상키 레이트리밋으로 걸지 정해야 한다. 전자는 엔진이 503 을 직접 돌려주고, 후자는 에이전트별 쿼터를 함께 걸 수 있다.
- **에이전트별 가상키 숫자.** `litellm/config.yaml` 은 키 슬롯의 형태만 두고 rpm/tpm 값을 비워 두었다. 에이전트 수와 턴 빈도가 정해지면 채운다.
- **키 배포 방식.** `.env` 파일을 호스트마다 수동으로 두는 방식과, Docker secret/외부 시크릿 저장소를 쓰는 방식 중 하나를 고른다.
- **프롬프트 선두 구조.** prefix cache 이득은 변하지 않는 앞부분이 선두에 몰려 있을 때만 나온다. 시스템 프롬프트·도구 정의·고정 지시를 앞에 두는 규약을 에이전트 쪽에서 정해야 한다.
- **KV dtype 을 fp8 로 내릴지.** 32k·5스트림은 bf16 으로 예산 안이다. 동시성이나 컨텍스트를 올릴 때만 fp8 을 검토하고, 그때는 64k 품질 측정이 선행되어야 한다.
- **30분 이상 상시 운용 시 열 관리.** 섀시 횡류가 약하면 같은 GPU 에서 열 스로틀 플래그가 관측된 사례가 있다. 무인 운용 전에 케이스 팬 하한을 정한다.
- **Prometheus 보존 기간과 대시보드.** 기본 보존값으로 두면 회귀 비교 구간이 짧다. 보존 기간과 조회 화면을 정해야 한다.

## 확장

### 14B 로 올릴 때

바꾸는 지점은 `.env` 2개와 compose 의 모델 이름·KV dtype 플래그다.

| 항목 | 현재 | 14B 전환 시 |
|---|---|---|
| `--model` | `Qwen/Qwen2.5-Coder-7B-Instruct-AWQ` | `Qwen/Qwen2.5-14B-Instruct-AWQ` |
| `MAX_NUM_SEQS` | 5 | 2 이하 |
| `MAX_MODEL_LEN` | 32768 | 32768 유지 |
| KV dtype | 기본(bf16) | `--kv-cache-dtype fp8` (`B04-quantization.md` 의 14B 수치가 FP8 KV 전제) |

근거: 14B 의 토큰당 KV 는 bf16 에서 192 KiB 로 7B 의 3.4배다. 5×32k 면 30.000 GiB 로 예산 14.65 GiB 를 크게 넘고, 32k 1스트림만 6.000 GiB 다(`B02-capacity.md`). 가중치 7.334 GiB(`B04-quantization.md` 의 14B Q4 값)를 얹으면 bf16 KV 로는 2스트림도 예산을 넘는다. FP8 KV 로 절반(3.000 GiB/스트림)으로 내리면 2스트림이 산술 범위에 들어오지만, CUDA context·graph 를 빼면 여유가 0.5 GiB 미만이므로 2스트림은 6단계 측정으로 확정한다. 즉 14B 는 "동시 5" 전제를 버리는 선택이다. 슬롯을 낮출 때 LiteLLM 쿼터와 에이전트 동시성도 같이 낮춰야 한다.

### GPU 2장으로 갈 때

- 컨테이너에 GPU 2장이 보이는지 먼저 확인한다: `docker run --rm --gpus all nvidia/cuda:12.4.0-base-ubuntu22.04 nvidia-smi -L`, 호스트에서 `nvidia-smi topo -m`.
- compose 에 `--tensor-parallel-size 2` 를 추가한다. TP 를 켜면 KV 풀이 두 GPU 에 나뉘므로 같은 컨텍스트에서 수용 스트림 여유가 늘어난다. 이때 `MAX_NUM_SEQS` 를 올리되, 올린 값은 6단계 측정으로 다시 판정한다.
- `deploy.resources.reservations.devices` 의 `count: all` 은 그대로 두어도 되지만, 특정 2장만 쓰려면 `device_ids` 로 고정한다.
- **선검증 항목**: WSL2 의 GPU 파라미터화에는 CUDA multicast 객체가 없어 SGLang 의 TP=2 가 SIGFPE 로 죽은 사례가 있다(`B05-engines.md`). vLLM 의 TP 경로는 이 환경에서 검증된 기록이 없으므로, 2장 구성은 1단계와 4단계를 먼저 통과시킨 뒤에 진행한다.
- 모델 볼륨은 그대로 공유한다. GPU 별 KV 분할 때문에 `GPU_MEM_UTIL` 은 두 GPU 모두에 적용되므로, 0.90 을 유지한 채 기동 로그의 KV 풀 크기를 확인한다.

---

## 정정 이력

| 날짜 | 문서/절 | 이전 서술 → 새 서술 | 근거 |
|---|---|---|---|
| 2026-11-28 | `infra/README.md` 서두 | '약 21초'를 조건 없이 표기 → 콜드 스타트 CANON L-01·L-07 명시, 24k×5 TTFT 27,301 ms [L-02] 병기 | CANON L-01·L-02·L-07 |
| 2026-11-28 | 설정값 표 prefix caching | 'TTFT 5~6.5배 감소' → [인용, B02] 명시 + 우리 APC 실측 CANON L-12 병기 | CANON L-12 |
| 2026-11-28 | 합격선 표 | '10 tok/s' → [CANON C22 목표], '800 ms' → 판정선(B10-eval C1)·웜512 미측정(L-05) | CANON C22·L-05 |
| 2026-12-03 | 기본 모델 | `Qwen2.5-7B-Instruct-AWQ` → `Qwen2.5-Coder-7B-Instruct-AWQ` (API 별칭 `local-7b` 유지) | `docs/JOURNAL.md` §11, `docs/research/2026-11-agentic-ide/quality.md` |

- 이 문서는 판정선·산출 계산 문서다. 실측값은 CANON을 따르며, 기존 측정 기록은 삭제하지 않았다.
