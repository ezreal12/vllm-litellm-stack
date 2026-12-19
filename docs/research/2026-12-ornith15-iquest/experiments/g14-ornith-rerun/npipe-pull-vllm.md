# npipe pull — vllm/vllm-openai:v0.20.2

- 날짜: 2026-12-09
- 호스트: Windows, Docker Desktop 4.100.1 (247138), Engine 29.9.3 (linux/amd64, WSL2 kernel 6.6.114.1)
- 스크립트: `docker-npipe-pull-vllm.ps1` (PowerShell .NET `NamedPipeClientStream`)
- 원문 로그: `raw/npipe-pull-vllm.log`
- 방식: Docker CLI `docker pull` 대신 npipe HTTP API 직접 호출. 전역 `~/.docker/config.json` / `C:\config.json` 읽기·쓰기 없음. 컨테이너 run/start/stop 없음.

## npipe 이름

`docker context inspect desktop-linux` →

```
"Host": "npipe:////./pipe/dockerDesktopLinuxEngine"
```

→ pipe 이름 `dockerDesktopLinuxEngine` (실제 접속 경로 `\\.\pipe\dockerDesktopLinuxEngine`).

## 단계 | 결과 | 로컬 YES/NO | 크기 | 근거

| 단계 | 결과 | 로컬 YES/NO | 크기 | 근거 |
|---|---|---|---|---|
| 1. npipe 이름 확인 | `dockerDesktopLinuxEngine` | — | — | `docker context inspect desktop-linux` → `npipe:////./pipe/dockerDesktopLinuxEngine` |
| 2. `GET /version` | HTTP/1.1 200 OK, ApiVersion 1.56, Docker/29.9.3 (linux) | — | — | raw log `=== GET /version ===` (Header `Api-Version: 1.56`, body `"ApiVersion":"1.56"`) |
| 3. `POST /images/create?fromImage=vllm/vllm-openai&tag=v0.20.2` (헤더 `X-Registry-Auth: e30=`, `Content-Length: 0`) | HTTP/1.1 200 OK, body 12,774 lines, `"error"` 0건, elapsed 331 s | pull 전: **NO** → pull 후: **YES** | 31.8GB | raw log `=== POST /images/create... ===` 이후 스트림 (`STATUS: HTTP/1.1 200 OK`, `ERROR_LINES: 0`) |
| 4. `docker images vllm/vllm-openai` | `v0.20.2 31.8GB` 표시 (기존 v0.19.1 32.4GB, v0.11.0 38.5GB 유지) | **YES** | 31.8GB | `docker images vllm/vllm-openai --format "{{.Tag}} {{.Size}}"` → `v0.20.2 31.8GB` |

## 결론

- npipe HTTP API만으로 `vllm/vllm-openai:v0.20.2` 를 성공적으로 pull 했다 (HTTP 200, error 0건).
- 로컬 이미지 존재 확인: YES (`docker images` 에 `v0.20.2`, 31.8GB).
- 실패 지점 없음. 전역 Docker config는 읽거나 쓰지 않았다.
