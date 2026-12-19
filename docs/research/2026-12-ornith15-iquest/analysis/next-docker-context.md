# Docker context / credential preflight (읽기 전용)

- 실행일: 2026-12-09
- 실행 명령: `docker context ls`, `docker info --format '{{json .}}'` (발췌만 기록), `docker ps --format '{{.Names}}'`
- 전역 `~/.docker/config.json` 은 읽지 않았다 (이번 Task 금지 범위).
- 읽기 전용: pull/copy/load/save/컨테이너 변경/다운로드/git 조작 없음.

## 1. Context 목록 (`docker context ls`)

| NAME | DESCRIPTION | DOCKER ENDPOINT | ERROR |
|---|---|---|---|
| default | Current DOCKER_HOST based configuration | `npipe:////./pipe/docker_engine` | (없음) |
| desktop-linux * | Docker Desktop | `npipe:////./pipe/dockerDesktopLinuxEngine` | (없음) |

`*` = 현재 active context 는 `desktop-linux`.

## 2. Docker 정보 발췌 (`docker info --format '{{json .}}'` 중 5개 항목만)

| 항목 | 값 | 의미 |
|---|---|---|
| Name | `docker-desktop` | 데몬 이름. Docker Desktop(WSL2) 엔진임을 나타낸다. |
| ServerVersion | `29.9.3` | 데몬(서버) 버전. |
| OperatingSystem | `Docker Desktop` | 데몬이 보고하는 OS 문자열(실제 커널은 WSL2 Linux). |
| DockerRootDir | `/var/lib/docker` | 이미지/컨테이너/볼륨이 저장되는 데몬 루트(컨테이너 내부 경로 관점). |
| RegistryConfig | `InsecureRegistryCIDRs`: `127.0.0.0/8`, `::1/128`; `IndexConfigs`: `docker.io`(Secure=true, Official=true), `hubproxy.docker.internal:5555`(Secure=false); `Mirrors`: 없음 | 기본 docker.io 는 공식·secure 레지스트리이며 mirror 는 설정되지 않았다. `hubproxy` 는 Docker Desktop 내부 프록시(비보안)다. |

보조 관찰(같은 출력에서): `OSType=linux`, `Architecture=x86_64`, `ClientInfo.Context=desktop-linux`, `HttpProxy/HttpsProxy=http(s).docker.internal:3128`, `NoProxy=hubproxy.docker.internal`.

## 3. 실행 중 컨테이너 (`docker ps --format '{{.Names}}'`)

- `local-llm-vllm`
- `local-llm-litellm`
- `local-llm-prometheus`
- `omb`
- `caddy`

(참고: `ContainersRunning=5`, `ContainersStopped=60`.)

## 4. 판정: context 변경이 credential 문제를 풀 수 있는가

- 가능: 두 context(`default`, `desktop-linux`)는 모두 같은 PC의 로컬 Docker Desktop npipe 엔드포인트라, 전환해도 registry 인증이 달라질 근거가 없다.
- 불가: registry credential 은 context/daemon이 아니라 CLI 측 credential store/config에서 해석되므로 context 전환이 credential 해석 경로를 바꾸지 못한다.
- 미확인: `~/.docker/config.json`(credential helper·auths)은 금지 범위라 읽지 않았고, 실제 credential 실패 원인은 이번 자료만으로 확인하지 못했다.
