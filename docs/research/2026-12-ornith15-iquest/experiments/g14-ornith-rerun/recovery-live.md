# g14 recovery-live — Docker 엔진 + 프로덕션 vLLM 복구 기록

- 실행: w1 (Verifier-Worker), model `opencode-go/subq-savant-1.4-free`
- 허용 범위: Docker Desktop 시작, docker info/ps/inspect, local-llm-vllm start(1회), curl health
- 금지 준수: docker stop/run/compose/pull/rm, 다른 컨테이너 변경, 모델 다운로드, 추론 — 실행하지 않음

## 단계별 결과

| 단계 | 명령 | 결과 | 판정 |
|---|---|---|---|
| 1-a | `docker info --format "{{.ServerVersion}}"` | `failed to connect to the docker API at npipe:////./pipe/dockerDesktopLinuxEngine ... daemon running` | FAIL (엔진 미실행) |
| 1-b | `Test-Path 'C:\Program Files\Docker\Docker\Docker Desktop.exe'` | `True` | OK (실행 파일 존재) |
| 1-c | `Start-Process 'C:\Program Files\Docker\Docker\Docker Desktop.exe'` (1회) | `STARTED_ONCE` | OK (1회만 시작) |
| 2 | `docker info` 5 s 간격 최대 36회(180 s) 재확인 | `READY attempt=1` | OK |
| 3-a | `docker info --format "ServerVersion=... Containers=..."` | `ServerVersion=29.9.3 Containers=65 Running=5 Paused=0 Stopped=60` | OK |
| 3-b | `docker ps --format "{{.Names}}"` | `local-llm-vllm, local-llm-litellm, local-llm-prometheus, omb, caddy` | OK |
| 3-c | `docker start local-llm-vllm` | 실행하지 않음 — `local-llm-vllm` 이 이미 실행 중 | N/A (불필요) |
| 4-1 | `curl -s http://127.0.0.1:18000/health` (PowerShell loop, `-m` 사용) | `Invoke-WebRequest : 매개 변수 이름 'm'과 일치하는 매개 변수를 찾을 수 없습니다` ×60 → `UNHEALTHY after 60 attempts` | INVALID (PowerShell 에서 `curl` 은 Invoke-WebRequest 별칭 — 측정 무효, 서버 상태 판정 아님) |
| 4-2 | `curl.exe -sf -m 3 http://127.0.0.1:18000/health` 5 s 간격 최대 60회(300 s) | `HEALTHY attempt=1` | PASS |
| 5-a | `docker ps --format "{{.Names}} \| {{.Status}} \| {{.Image}}"` | `local-llm-vllm \| Up 10 minutes (healthy) \| vllm/vllm-openai:v0.11.0`; `local-llm-litellm \| Up 10 minutes`; `local-llm-prometheus \| Up 10 minutes`; `omb \| Up 10 minutes (healthy)`; `caddy \| Up 10 minutes` | OK |
| 5-b | `nvidia-smi --query-gpu=... --format=csv` | `NVIDIA GeForce RTX 5060 Ti, 16311 MiB total, 15420 MiB used, 631 MiB free, 0 % util` | OK (기록) |

## 참고

- 첫 health 루프(4-1)는 PowerShell 별칭 문제로 유효한 측정이 아니었다. `curl.exe` 로 재측정(4-2)했고 첫 시도에 healthy 였다. 측정 무효 사실을 숨기지 않고 그대로 남긴다.
- Docker Desktop 은 1회만 시작했고, vLLM 컨테이너는 이미 실행 중이라 `docker start` 를 쓰지 않았다.

## 최종 판정

RECOVERED: Docker 엔진 정상(ServerVersion 29.9.3) — 초기 미실행에서 1회 시작 후 복구.
RECOVERED: 프로덕션 vLLM(`local-llm-vllm`, v0.11.0) healthy, `/health` 200 (curl.exe, 첫 시도).
BLOCKED 없음. GPU: RTX 5060 Ti 16311 MiB 중 15420 MiB 사용, free 631 MiB, util 0 %.
