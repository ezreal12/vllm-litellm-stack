# vllm-litellm-stack

단일 GPU에서 로컬 LLM 추론 스택(vLLM + LiteLLM + Prometheus)을 Docker Compose로 운영하기 위한 저장소다.

Last updated: 2026-12-20

## 주요 기능과 용도

- **vLLM**: OpenAI 호환 API 서버. `docker-compose.yml`에 이미지(`vllm/vllm-openai:v0.11.0`), 모델, 플래그가 고정되어 있다.
- **LiteLLM**: vLLM 앞단 게이트웨이. 모델 별칭 `local-7b`를 제공하고, 동시 요청 상한(`max_parallel_requests: 5`) 초과 시 큐잉 없이 HTTP 429를 반환한다(`infra/litellm/config.yaml`, `docs/litellm-concurrency.md`).
- **Prometheus**: `vllm:8000/metrics`를 15초 간격으로 스크레이프한다(`infra/prometheus/prometheus.yml`).
- **운영·검증 스크립트**: 기동 대기·워밍업(`infra/scripts/up.ps1`, `warmup.py`), 동시성/성능 측정(`measure_5stream.py`, `phase2_check.py`, `probe_concurrency_429.py`, `leak_test.py`), 설정 검사(`check_config.py`)를 제공한다. `scripts/experiments/bench_5x15k.py`는 5동시·긴 프롬프트 벤치마크 하네스다.

현재 Compose에 고정된 백엔드 모델은 `Qwen/Qwen2.5-Coder-7B-Instruct-AWQ`이며, API 별칭은 `local-7b`다. 컨텍스트 32,768, 슬롯 5, `GPU_MEM_UTIL=0.90`, tool-call 파서 `hermes`, 구조화 출력 백엔드 `xgrammar` 설정이 들어 있다.

## 사용법

모든 명령은 저장소의 `infra` 디렉터리에서 실행한다.

1. `.env` 준비: `infra/.env.example`을 `infra/.env`로 복사하고 빈 키(`VLLM_API_KEY`, `LITELLM_MASTER_KEY`)를 채운다. `.env.example`의 기본 포트는 `VLLM_PORT=8000`, `LITELLM_PORT=4000`, `PROM_PORT=9090`이며, 호스트별 실제 값은 `infra/.env`가 정본이다(원 개발 PC에서는 포트 충돌로 18000·14000·19090을 사용했다고 `infra/README.md`에 기록되어 있다).

```bat
copy .env.example .env
```

2. 기동 및 상태 확인:

```bat
docker compose up -d
docker compose ps
```

또는 기동·vLLM healthy 대기·LiteLLM 준비 대기·워밍업 1회를 한 번에 처리하는 스크립트를 쓴다:

```bat
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\up.ps1
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\up.ps1 -SkipComposeUp
```

3. 워밍업(콜드 스타트 흡수):

```bat
python scripts\warmup.py --once
python scripts\warmup.py --interval 45
```

`warmup.py`의 기본 base URL은 `http://127.0.0.1:14000/v1`(LiteLLM)이며 `localhost`는 거부한다.

4. 요청 예시(LiteLLM 경유, 포트와 키는 `infra/.env` 값에 맞춘다):

```bat
curl -s http://127.0.0.1:%LITELLM_PORT%/v1/chat/completions ^
  -H "Content-Type: application/json" ^
  -H "Authorization: Bearer %LITELLM_MASTER_KEY%" ^
  -d "{\"model\":\"local-7b\",\"messages\":[{\"role\":\"user\",\"content\":\"ping\"}],\"max_tokens\":16,\"stream\":false}"
```

5. 설정 검사와 측정:

```bat
python scripts\check_config.py
python scripts\phase2_check.py --list
python scripts\measure_5stream.py
```

세부 절차, 합격선, 실패 시 확인 항목은 `infra/README.md`, `docs/perf-measurement-runbook.md`를 참고한다.

## 저장소 구조

| 경로 | 내용 |
|---|---|
| `infra/docker-compose.yml` | vLLM·LiteLLM·Prometheus 서비스 정의, 이미지 태그와 플래그 |
| `infra/.env.example` | 호스트별 값(포트·키·모델명·컨텍스트·슬롯) 원본 |
| `infra/litellm/config.yaml` | LiteLLM 모델 목록(`local-7b`)과 동시성·재시도 설정 |
| `infra/litellm/history_compaction.py` | 요청 전 이력 압축 콜백(오류 시 원본 통과) |
| `infra/prometheus/prometheus.yml` | Prometheus 스크레이프 설정 |
| `infra/scripts/` | 기동(`up.ps1`), 워밍업, 측정·검사 스크립트 |
| `infra/README.md` | 실행 안내서(사전 조건, 실행 순서, 합격선, 문제 해결) |
| `infra/INSTALL-OPTIONS.md` | Docker Desktop 경로와 WSL Ubuntu + Docker CE 경로 비교 |
| `scripts/experiments/bench_5x15k.py` | 5동시·15k 프롬프트 벤치마크 하네스 |
| `docs/JOURNAL.md` | 작업·판정 기록 |
| `docs/CANON.md` | 인용 수치의 단일 정본 |
| `docs/product-requirements.md` | 제품 요구사항(D01) |
| `docs/research/` | 모델·엔진·병목 조사 기록 |

## 요구사항과 주의사항

- **하드웨어/환경**: 16GB 단일 NVIDIA GPU(RTX 5060 Ti 16GB, sm_120), NVIDIA 드라이버, WSL2(+Ubuntu-24.04), Docker Desktop(WSL2 백엔드 및 WSL integration) 또는 WSL Ubuntu에 별도 설치한 Docker CE. 설치는 `infra/README.md`와 `infra/INSTALL-OPTIONS.md`를 따른다.
- **Python**: 측정·검사 스크립트는 표준 라이브러리만 사용한다.
- **네트워크**: 로컬 LAN 전용이다. 인터넷에 노출하지 않는다.
- **비밀값**: 실제 키는 `infra/.env`에만 둔다. `.env.example`과 `docker-compose.yml`에는 키를 쓰지 않으며 `infra/.env`는 커밋하지 않는다.
- **모델 가중치**: `vllm-models` named volume에 저장한다. Windows 호스트 경로를 바인드 마운트하지 않는다.
- **호스트 이름**: 클라이언트는 `localhost` 대신 `127.0.0.1`을 사용한다(`localhost`가 IPv6 `::1`로 해석되어 지연이 발생한 사례가 `docs/apply-2026-11/EXP-02-ipv4-baseline.md`에 기록되어 있다).
- **콜드 스타트**: 유휴 후 첫 요청은 약 21초가 걸린다고 `infra/README.md`에 기록되어 있다. 워밍업으로 흡수한다.
- **LiteLLM 이미지 태그**: `ghcr.io/berriai/litellm:main-latest`를 사용한다(`infra/README.md`에 `v1.77.0` 태그가 존재하지 않는다고 기록되어 있다).
- **PowerShell 스크립트**: `infra/scripts/up.ps1`은 PowerShell 5.1 한글 파싱 문제를 피하려고 UTF-8 BOM으로 저장한다.
- **범위**: 이 저장소의 제품은 클라이언트(opencode·Claude Code 등)가 쓰는 LLM 추론 서버이며, 에이전트 하네스 구축은 범위 밖이다(`AGENTS.md`).
