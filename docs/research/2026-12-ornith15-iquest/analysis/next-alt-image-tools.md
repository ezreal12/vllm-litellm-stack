# 대체 이미지 도구 확인 (w1)

- 날짜: 2026-12-09
- 방식: 읽기 전용. 이미지 pull/copy/save/load 없음, 전역 Docker config 읽기/수정 없음.
- 대상 이미지(조회 시도 대상): `vllm/vllm-openai:v0.20.2`, `lmsysorg/sglang:v0.5.9`
- 확인 명령: `Get-Command skopeo,crane,oras,podman,docker -ErrorAction SilentlyContinue | Select Name,Source`

## 결과 표

| 도구 | 설치 YES/NO | 경로/버전 | registry 조회 결과 |
|---|---|---|---|
| skopeo | NO | - | NOT INSTALLED |
| crane | NO | - | NOT INSTALLED |
| oras | NO | - | NOT INSTALLED |
| podman | NO | - | NOT INSTALLED |
| docker | YES | `C:\Program Files\Docker\Docker\resources\bin\docker.exe` / Docker version 29.9.3, build 5457199 | 조회 안 함 (설치·버전 확인만; registry 조회는 skopeo/crane/oras 지시 대상) |

## 우회 가능/불가

- 우회 불가: skopeo/crane/oras 가 모두 없어 `vllm/vllm-openai:v0.20.2`, `lmsysorg/sglang:v0.5.9` 의 registry 조회(manifest/inspect)를 수행하지 못했다.
- 우회 불가: 도구 설치·다운로드가 금지되어 있어 조회 도구를 새로 들일 수 없다.
- 우회 가능(조건부): docker 29.9.3 이 설치되어 있어 읽기 전용 manifest 조회는 원리상 가능하지만, 전역 Docker config 접근 금지 제약 때문에 이번 Task 에서는 실행하지 않았다.
