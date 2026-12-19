# 통합 계획 — A안 단일 모델, compose profile/model swap, LiteLLM alias, health, rollback

- 작성: 2026-12-04 (KST), task w7
- 전제: `decision/decision.md`의 D-1~D-6. 프로덕션 파일은 **읽기만** 한다.
- 표기: `[파일:줄]`=이 턴에 읽은 문서, `[CMD]`=이 턴의 명령 출력, `계산`=산술, `미확인`=근거 없음.

## 1. 불변 조건

1. GPU에는 vLLM 컨테이너가 **0개 또는 1개**만 존재한다 `[파일 api-plan/gpu-queue.md:12-21]`.
2. `infra/docker-compose.yml`, `infra/.env`, `infra/litellm/config.yaml`을 수정하지 않는다.
3. 실험은 별도 project 이름(`ornith-exp`)과 별도 compose 파일로만 한다.
4. 실험 포트는 모델군별 localhost 1개만 쓴다. **Ornith `127.0.0.1:18001:8000`, IQuest `127.0.0.1:18002:8000`**(r3 실측은 Ornith 18003, IQuest 18004). `0.0.0.0` publish 금지 `[파일 api-plan/gpu-queue.md:52-55]`.
5. 실험 서버에는 API key를 두지 않는다(localhost 전용). `.env`를 읽지 않는다.
6. 모델 교체는 **컨테이너 교체**다. 같은 컨테이너에서 `--model`만 바꾸지 않는다.
7. 각 전이마다 `docker ps`, `nvidia-smi`, 컨테이너 ID, 시각을 원자료에 남긴다.

## 2. 현재 프로덕션 기준선

| 항목 | 값 | 근거 |
|---|---|---|
| 이미지 | `vllm/vllm-openai:v0.11.0` | `[파일 infra/docker-compose.yml:14]` |
| 모델 | `Qwen/Qwen2.5-Coder-7B-Instruct-AWQ` | `[파일 infra/docker-compose.yml:24]` |
| served name | `${MODEL_NAME}` (LiteLLM 별칭 `local-7b`) | `[파일 infra/docker-compose.yml:25-26]`, `[파일 infra/litellm/config.yaml:6]` |
| 컨텍스트/슬롯/util | `.env`의 `MAX_MODEL_LEN`/`MAX_NUM_SEQS`/`GPU_MEM_UTIL` | `[파일 infra/docker-compose.yml:27-34]` |
| parser | `--enable-auto-tool-choice --tool-call-parser hermes` | `[파일 infra/docker-compose.yml:45-47]` |
| healthcheck | `/health`를 bearer key로 polling, 30s 간격, start_period 300s | `[파일 infra/docker-compose.yml:51-64]` |
| LiteLLM | `model_name: local-7b` → `model: openai/local-7b` → `api_base: http://vllm:8000/v1` | `[파일 infra/litellm/config.yaml:6-9]` |

**금지:** `docker compose -f infra/docker-compose.yml up -d`는 `.env`를 읽고 컨테이너를 재생성할 수 있다. 복구는 `docker start local-llm-vllm`로 한다 `[파일 api-plan/gpu-queue.md:282,290]`.

**예산 표기:** 16GB 판정은 util 0.90 실측 **14.33GiB**, idle free **14.65GiB**, WDDM-safe **12.8–13.3GiB**를 구분해 쓴다. health의 free ≥15,000MiB는 부하 전 기준이다.

## 3. 실험 토폴로지

```text
[호스트 127.0.0.1:18001] -> [ornith-exp-vllm (1개)] -> GPU
프로덕션: local-llm-vllm (중지) / LiteLLM·Prometheus는 그대로
```

- 실험 컨테이너는 LiteLLM 네트워크에 붙이지 않는다. 클라이언트는 실험 중 `127.0.0.1:18001`을 직접 호출한다.
- 프로덕션 LiteLLM 별칭은 실험 중에도 `local-7b` 그대로 둔다. 실험 모델을 alias에 연결하지 않는다.

## 4. compose profile 계약

프로덕션 compose를 고치지 않고, **실험 전용 compose 한 파일**에 profile 4개를 둔다. 실측 계약 경로는 `.opencode/state/ornith-iquest-r3/w1/compose-exp-ornith-r3.yml`, `.opencode/state/ornith-iquest-r3/w2/compose-exp-iquest-r3*.yml`이다(이전 r2는 `ornith-iquest-r2/w{2,3}`). 이 문서는 그 파일을 만들지 않는다.

```yaml
# 실험 전용. infra/ 아래 파일은 참조·수정하지 않는다.
services:
  vllm-baseline:
    profiles: ["baseline"]
    image: vllm/vllm-openai:v0.11.0
    container_name: ornith-exp-vllm
    ports: ["127.0.0.1:18001:8000"]
    volumes: ["ornith-exp-models:/root/.cache/huggingface"]
    command: ["--model","Qwen/Qwen2.5-Coder-7B-Instruct-AWQ",
              "--served-model-name","local-7b","--max-model-len","16384",
              "--max-num-seqs","5","--gpu-memory-utilization","0.90",
              "--enable-auto-tool-choice","--tool-call-parser","hermes"]

  vllm-ornith:
    profiles: ["ornith"]
    image: vllm/vllm-openai:v0.19.1
    container_name: ornith-exp-vllm
    ports: ["127.0.0.1:18001:8000"]
    volumes: ["ornith-exp-models:/root/.cache/huggingface"]
    command: ["--model","<4BIT_REPO>","--served-model-name","ornith-9b",
              "--max-model-len","16384","--max-num-seqs","5",
              "--max-num-batched-tokens","8192","--quantization","bitsandbytes",
              "--gpu-memory-utilization","0.90","--kv-cache-dtype","fp8",
              "--enable-auto-tool-choice","--tool-call-parser","qwen3_xml",
              "--reasoning-parser","qwen3"]

  vllm-iquest7:
    profiles: ["iquest7"]
    image: vllm/vllm-openai:<fe86be6-이후-태그>
    container_name: ornith-exp-vllm
    ports: ["127.0.0.1:18002:8000"]
    volumes: ["ornith-exp-models:/root/.cache/huggingface"]
    command: ["--model","IQuestLab/IQuest-Coder-V1-7B-Instruct",
              "--served-model-name","iquest-7b","--max-model-len","20480",
              "--max-num-seqs","5","--gpu-memory-utilization","0.90",
              "--trust-remote-code","--enable-auto-tool-choice",
              "--tool-call-parser","qwen3_coder"]

  vllm-iquest14:
    profiles: ["iquest14"]
    image: vllm/vllm-openai:<fe86be6-이후-태그>
    container_name: ornith-exp-vllm
    ports: ["127.0.0.1:18002:8000"]
    volumes: ["ornith-exp-models:/root/.cache/huggingface"]
    command: ["--model","IQuestLab/IQuest-Coder-V1-14B-Instruct",
              "--served-model-name","iquest-14b","--max-model-len","16384",
              "--max-num-seqs","3","--gpu-memory-utilization","0.90",
              "--trust-remote-code","--enable-auto-tool-choice",
              "--tool-call-parser","qwen3_coder"]

volumes:
  ornith-exp-models:
```

규칙:

1. **한 번에 profile 하나만** 활성화한다. `COMPOSE_PROFILES`를 단일 값으로 두거나 `--profile <name>`을 하나만 준다.
2. profile은 배타성을 강제하지 않는다. 배타성은 §1의 `docker ps` preflight와 큐 잠금이 강제한다.
3. Ornith parser는 **vLLM에서 `qwen3_xml`**이다(`hermes` 아님, `[파일 models/ornith/native-ornith-arch.md:280-291]`). 현재 `experiments/raw/compose-exp-ornith.yml:28-29`도 `qwen3_xml`이므로 **K1은 해소**됐다.
4. IQuest Instruct에는 **reasoning parser를 붙이지 않는다** `[파일 api-plan/tool-api.md:109]`.
5. 이미지 태그는 고정한다. `latest` 금지. IQuest는 PR `fe86be6` 포함 태그를 확인해 채운다 `[파일 models/iquest/native-iquest-runtime.md:85-87]`.
6. 실험 볼륨은 프로덕션 `vllm-models`와 분리한다. baseline만 예외적으로 `external: true, name: infra_vllm-models` 재사용이 가능하다 `[파일 api-plan/gpu-queue.md:195]`.

## 5. model swap 절차

### 5.1 사전 (프로덕션 → 실험)

```bat
docker ps --format "{{.Names}} | {{.Image}} | {{.Status}}" | findstr /i "vllm"
nvidia-smi --query-gpu=memory.total,memory.used,memory.free --format=csv,noheader
```

통과: vLLM running 0개, free ≥15,000MiB `[파일 api-plan/gpu-queue.md:217-224]`.

프로덕션이 떠 있으면 **파일 수정 없이** 중지한다.

```bat
docker stop local-llm-vllm
```

### 5.2 실험 기동

```bat
set EXP_PROFILE=ornith
docker compose -p ornith-r3 -f .opencode\state\ornith-iquest-r3\w1\compose-exp-ornith-r3.yml --profile %EXP_PROFILE% up -d
docker ps --filter "name=ornith-exp-vllm" --format "{{.Names}} | {{.Status}}"
nvidia-smi --query-gpu=memory.used,memory.free --format=csv,noheader
```

통과: 컨테이너 정확히 1개, healthcheck healthy, free >0(경고 <1,024MiB, 중단 <512MiB).

### 5.3 측정 → 종료

```bat
docker compose -p ornith-r3 -f .opencode\state\ornith-iquest-r3\w1\compose-exp-ornith-r3.yml --profile %EXP_PROFILE% down
docker ps --format "{{.Names}} | {{.Status}}" | findstr /i "ornith-exp-vllm"
nvidia-smi --query-gpu=memory.total,memory.used,memory.free --format=csv,noheader
```

통과: 실험 컨테이너 0개, free ≥15,000MiB. 복귀하지 않으면 다음 run을 시작하지 않는다 `[파일 api-plan/gpu-queue.md:235-242]`.

### 5.4 프로덕션 복구

```bat
docker start local-llm-vllm
docker inspect -f "{{.State.Status}} health={{.State.Health.Status}}" local-llm-vllm
docker ps --filter "name=local-llm-vllm" --format "{{.Names}} | {{.Status}}"
```

통과: `running health=healthy`, `Up (healthy)`. 추가로 LiteLLM 별칭이 그대로인지 파일을 읽어 확인한다.

## 6. LiteLLM alias 정책

- 공개 별칭은 **`local-7b`로 고정**한다. 기존 클라이언트 호환 때문이다 `[파일 infra/litellm/config.yaml:2,6]`.
- 백엔드는 `openai/local-7b` → `http://vllm:8000/v1`이다 `[파일 infra/litellm/config.yaml:8-9]`.
- 실험 모델은 LiteLLM에 등록하지 않는다. alias를 실험 컨테이너로 돌리면 (a) 실험 중 클라이언트가 새 모델을 맞고, (b) 컨테이너 DNS/네트워크가 다르며, (c) 롤백 시 설정 복구가 필요해진다.
- 프로덕션 모델을 바꾸는 결정이 나면 그때도 **alias 이름은 `local-7b` 유지**, `model`/`api_base`만 별도 승인 변경으로 바꾼다.
- `infra/litellm/config.yaml`은 이 계획에서 **변경하지 않는다**. 변경이 필요하면 git diff를 남기고 롤백 커밋을 준비한다.

## 7. Health 계약

| 시점 | 검사 | 통과 기준 | 근거 |
|---|---|---|---|
| 기동 전 | `docker ps` | vLLM 0개 | `[파일 gpu-queue.md:224]` |
| 기동 전 | `nvidia-smi` free | ≥15,000MiB | `[파일 gpu-queue.md:224]` |
| 기동 후 | docker health | `healthy` (≤900s) | `[파일 gpu-queue.md:92]` |
| 기동 후 | `/v1/models` | 모델 1개 | `[파일 gpu-queue.md:92]` |
| 워밍업 | 1요청 | HTTP 200, 비어 있지 않은 content | `[파일 experiment-plan.md:39]` |
| 부하 중 | `nvidia-smi` free | ≥1,024MiB 목표, <512MiB 중단 | `[파일 infra/README.md` 합격선] |
| 부하 중 | `vllm:kv_cache_usage_perc` | ≤0.85 목표 | `[파일 experiment-plan.md:142]` |
| 부하 중 | preempt | 0 | `[파일 experiment-plan.md:144]` |
| 종료 후 | `docker ps` + free | 0개, ≥15,000MiB | `[파일 gpu-queue.md:242]` |

주의: `kv_cache_usage_perc`는 KV 블록 풀 사용률이지 VRAM free가 아니다 `[파일 api-plan/observability.md:69,219]`.

## 8. Rollback 매트릭스

| 실패 | 즉시 조치 | 복구 확인 | 데이터 |
|---|---|---|---|
| 실험 OOM/로드 실패 | 로그 캡처 → `down` | free ≥15,000 | `vllm.log` 보존, 셀 `BLOCKED(A1)` |
| `/health` 900s 미달 | 로그 캡처 → `down` | free 복귀 | `BLOCKED(A2)` |
| 측정 중 success <100% | 남은 반복 중단 → `down` | free 복귀 | `ABORTED(A4)` 원자료 보존 |
| preempt >0 | 중단 → `down` | free 복귀 | `ABORTED(A7)` |
| 종료 후 free 미복귀 | 다음 run 금지, `docker ps -a` 확인 | free ≥15,000 | 원인 기록 |
| 프로덕션 중지 | `docker start local-llm-vllm` | `healthy` + LiteLLM alias 확인 | 변경 없음 |
| LiteLLM 설정이 바뀜(금지 행위) | `git diff` 확인 → `git checkout -- infra/litellm/config.yaml` | alias `local-7b` 확인 | 변경 전 diff 보존 |
| 이미지 회귀 | 프로덕션은 `v0.11.0` pin 유지, 실험 이미지만 교체 | healthy | 실험 태그 기록 |

**원칙:** 실패한 컨테이너를 방치하지 않는다. `down` 후 `docker ps -a`에 `ornith-exp-vllm`이 남으면 `docker rm`으로 제거한다 `[파일 gpu-queue.md:284]`.

## 9. 변경 통제·증거

- 실험 전후 `certutil -hashfile infra\docker-compose.yml SHA256`로 해시를 남긴다. `.env`는 읽지 않는다 `[파일 gpu-queue.md:59-66]`.
- 각 run은 `command.json`, `metrics.json`, `vllm.log`, `nvidia-smi.csv`를 남긴다 `[파일 experiment-plan.md:228-235]`.
- `queue/ledger.csv`에 전이·free·container id를 기록한다 `[파일 gpu-queue.md:250-261]`.
- 문서에 쓰는 수치는 원자료 경로를 함께 적는다. 원자료가 없으면 `미확인`으로 쓴다.

## 10. 이 계획의 미해결 항목

1. IQuest용 vLLM 이미지의 정확한 태그(PR `fe86be6` 포함) — **미확인**.
2. Ornith/IQuest 4-bit 체크포인트의 실제 repo·크기 — **미확인**.
3. `experiments/raw/compose-exp-ornith.yml`은 **K1/K2 충족**: `:28-29`=`qwen3_xml`, `:8-9`=`127.0.0.1:18001:8000`(localhost 전용). `:24-25`의 `--host 0.0.0.0`은 컨테이너 내부 바인드일 뿐 호스트 노출이 아니다. **추가 수정 불필요.**
4. 실험 원자료 — **존재**. Ornith r3는 `experiments/ornith-r3/raw/`에 5×15K 15/15(perf-summary, TTFT p95 28.2s FAIL) → C12 **PASS(용량)/FAIL(D01)**. IQuest r3는 `experiments/iquest-r3/raw/`에 5×15K 15/15(TTFT p95 57.8s FAIL) → C13 **PASS(용량)/FAIL(D01)**. 상세는 `README.md` §6–§7.
5. 프로덕션 복구 — **완료**: Ornith r3 `09:22:17 healthy(t=30s)` 15,136/915MiB `[raw:experiments/ornith-r3/raw/health-poll-prod-r3.log:1-4]`; IQuest r3 최종 `10:14:00 Up 51s(healthy)` 15,094/957MiB `[raw:experiments/iquest-r3/raw/41-prod-final-r3b.txt:3-9]`.
