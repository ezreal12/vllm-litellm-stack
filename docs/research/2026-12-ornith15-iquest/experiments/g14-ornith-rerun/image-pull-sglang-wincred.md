# G14 - Docker 이미지 pull (wincred 자격증명 저장소, Windows)

- 날짜: 2026-12-09
- 호스트: Windows (win32), Docker 29.9.3 (Docker Desktop)
- 임시 config: `.opencode/state/verifier-team-g14/docker-wincred-sglang/config.json` = `{"credsStore":"wincred"}`
- 금지 영역 준수: 사용자 전역 `~/.docker/config.json` 과 `C:\config.json` 은 읽지도 쓰지도 않았다.
- 허용 범위: 이미지 pull 만 수행. 컨테이너 run/start/stop, 추론, 모델 다운로드, git 조작 없음.

## 결과 표

| 단계 | 결과 | 로컬 YES/NO | 크기 | 근거 |
|---|---|---|---|---|
| 임시 config 작성 `{"credsStore":"wincred"}` | OK | - | - | `.opencode/state/verifier-team-g14/docker-wincred-sglang/config.json` |
| wincred helper 존재 확인 `Get-Command docker-credential-wincred` | 존재 | - | - | `C:\Program Files\Docker\Docker\resources\bin\docker-credential-wincred.exe` |
| `docker-credential-wincred list` (helper 직접 실행) | 실패 | - | - | `A specified logon session does not exist. It may already have been terminated.` |
| `DOCKER_CONFIG=<임시> docker pull hello-world` 1차 | 실패 | YES (기존 로컬 이미지) | 25.9 kB | `error getting credentials - err: exit status 1, out: \`A specified logon session does not exist. It may already have been terminated.\`` |
| `docker pull hello-world` 재시도 (1회) | 실패 | YES | 25.9 kB | 위와 동일 에러 |
| `docker pull lmsysorg/sglang:v0.5.9` 1차 | 실패 | NO | 로컬 n/a (원격 압축 16.43 GiB) | 위와 동일 에러 |
| `docker pull lmsysorg/sglang:v0.5.9` 재시도 (1회) | 실패 | NO | - | 위와 동일 에러 |
| 대조: config `{}` (credsStore 제거) 후 `docker pull hello-world` | 실패 (동일 에러) | YES | 25.9 kB | `PULL_EXIT=1` + 동일 에러 - 임시 wincred config 가 원인이 아님을 시사 |
| 대조: `docker manifest inspect lmsysorg/sglang:v0.5.9` (config `{}`) | 성공 (exit 0) | NO | linux/amd64: 46 layers, 17,639,689,518 B = 16.43 GiB (압축) | manifest list 4 entries, amd64 digest `sha256:f337dfb36971becc98d12768f356af3c6c12ba57c9aebede0e6948da5ad37da7` |
| `docker images` 최종 확인 | - | hello-world YES / sglang NO | hello-world 25.9 kB | `hello-world:latest` 만 존재, `lmsysorg/sglang` 없음 |

## 판정

- **`lmsysorg/sglang:v0.5.9` pull: 실패 (로컬 NO).** wincred 자격증명 저장소 접근이 `A specified logon session does not exist. It may already have been terminated.` 로 거부된다. helper 실행 자체(`list`)도 같은 에러다.
- credsStore 를 제거한 대조 config 에서도 pull 은 같은 에러로 실패했다. 즉 원인은 이 임시 config 가 아니라 세션/사용자 자격증명 보관소(wincred vault) 접근 환경에 있다. 전역 `~/.docker/config.json` 은 수정 금지 범위라 건드리지 않았다.
- Docker Hub 익명 접근 자체는 가능하다: `docker manifest inspect` 는 성공했고 SGLang 이미지 원격 크기를 얻었다.
- 재시도는 각 pull 마다 1회만 수행했다.
