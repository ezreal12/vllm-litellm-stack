# g14 · DOCKER_AUTH_CONFIG 우회 이미지 pull 시험 (vLLM)

- 날짜: 2026-12-09
- 환경: Windows (cmd.exe), Docker 29.9.3 (Docker Desktop)
- 전제: 전역 `~/.docker/config.json` 과 `C:\config.json` 은 읽지도 쓰지도 않았다. 파일을 만들지 않았고, 환경변수만 설정했다.

## 설정

PowerShell 로 `DOCKER_AUTH_CONFIG` 를 JSON `{"auths":{}}` 로 설정했다. cmd 경유 시 큰따옴표가 argv 에서 소실되어 첫 시도는 `{auths:{}}` 로 전달됐고, `[char]34` 로 조립해 재시도에서 정확히 `{"auths":{}}` 가 들어간 것을 `VAL={"auths":{}}` 출력으로 확인했다.

## 결과 표

| 단계 | 결과 | 로컬 YES/NO | 크기 | 근거 |
|---|---|---|---|---|
| DOCKER_AUTH_CONFIG 설정 | 성공 (`{"auths":{}}`) | - | - | `VAL={"auths":{}}` 출력. 첫 시도는 quote 소실로 `{auths:{}}` 가 되어 실패했고 `[char]34` 조립으로 해결 |
| docker pull hello-world (1차) | 실패 | YES (기존 로컬 이미지 존재) | 25.9kB | `error getting credentials - err: exit status 1, out: \`A specified logon session does not exist. It may already have been terminated.\`` |
| docker pull hello-world (재시도 1회) | 실패 (동일 에러) | YES | 25.9kB | 동일 원문: `error getting credentials - err: exit status 1, out: \`A specified logon session does not exist. It may already have been terminated.\`` (exit 1) |
| docker pull vllm/vllm-openai:v0.20.2 | 시도 안 함 | NO | - | 규칙상 hello-world 성공 시에만 대상 pull 을 시도한다. hello-world 가 실패했으므로 시도하지 않았다 |
| docker images 확인 | 완료 | NO (v0.20.2 부재) | - | 로컬에는 `vllm/vllm-openai:v0.19.1`(32.4GB), `vllm/vllm-openai:v0.11.0`(38.5GB), `hello-world:latest`(25.9kB) 만 존재. v0.20.2 는 없다 |

## 판정

- DOCKER_AUTH_CONFIG 만으로 우회 실패. 에러는 인증 JSON 파싱이 아니라 Windows 자격 증명 저장소(credential helper/logon session) 문제다.
- hello-world 자체는 이전부터 로컬에 있었으나 이번 pull 은 성공하지 못했으므로, 절차 규칙에 따라 vLLM 대상 pull 을 진행하지 않았다.
- vllm/vllm-openai:v0.20.2 의 로컬 존재 여부: NO.
