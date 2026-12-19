# npipe pull — lmsysorg/sglang:v0.5.9

- 날짜: 2026-12-09
- 호스트: Windows, Docker Desktop 4.100.1 (247138), Engine 29.9.3 (linux/amd64, WSL2 kernel 6.6.114.1)
- 스크립트: `docker-npipe-pull-sglang.ps1` (PowerShell .NET `NamedPipeClientStream`)
- 원문 로그: `raw/npipe-pull-sglang.log` (41,837 B, 457줄, `"error"` 문자열 0건)
- 방식: Docker CLI `docker pull` 대신 npipe HTTP API 직접 호출. 전역 `~/.docker/config.json` / `C:\config.json` 읽기·쓰기 없음. 컨테이너 run/start/stop 없음. 추가 pull 없음(이미 받은 이미지와 기존 로그만 확인).

## npipe 이름

`\\.\pipe\dockerDesktopLinuxEngine` (로그 2행 `# pipe: \\.\pipe\dockerDesktopLinuxEngine`, 스크립트 `$pipeName = 'dockerDesktopLinuxEngine'`). vLLM pull 문서와 같은 pipe 다.

## 단계 | 결과 | 로컬 YES/NO | 크기 | 근거

| 단계 | 결과 | 로컬 YES/NO | 크기 | 근거 |
|---|---|---|---|---|
| 1. npipe 이름 확인 | `dockerDesktopLinuxEngine` | — | — | 로그 2행 `# pipe: \\.\pipe\dockerDesktopLinuxEngine`; 스크립트 `$pipeName = 'dockerDesktopLinuxEngine'` |
| 2. `GET /version` | HTTP/1.1 200 OK, ApiVersion 1.56, Docker/29.9.3 (linux) | — | — | 로그 4–16행: `HTTP/1.1 200 OK`(6), `Api-Version: 1.56`(7), body `"ApiVersion":"1.56"`(16). 21행 요약의 `ApiVersion:`은 스크립트 파싱 누락으로 빈 값이지만 헤더/바디 값은 1.56이다 |
| 3. `POST /images/create?fromImage=lmsysorg/sglang&tag=v0.5.9` (헤더 `X-Registry-Auth: e30=`, `Content-Length: 0`) | HTTP/1.1 200 OK, chunked, 스트림 JSON 1,411,673 B, `"error"` 0건, pull elapsed 735.4 s | pull 전: **NO** → pull 후: **YES** | 압축 layers 17,639,689,518 B (16.43 GiB / 17.6GB) | 로그 23–26행 요청/`HTTP/1.1 200 OK`(26); 455행 `bytes=1411673 elapsed_s=735.4`; error 0건은 455행 `error=` 및 로그 전체 `"error"` 0건. 압축 크기는 `image-pull-sglang-wincred.md:21`(manifest 46 layers 합계) |
| 4. `docker images lmsysorg/sglang` | `v0.5.9 57.2GB e216b7dc4ac1` | **YES** | 57.2GB (disk 표시), inspect `.Size` 57,236,990,912 B | 이번 세션 `docker images lmsysorg/sglang --format "{{.Tag}} {{.Size}} {{.ID}}"` → `v0.5.9 57.2GB e216b7dc4ac1`; `docker image inspect ... --format "{{.Size}} {{.Id}}"` → `57236990912 sha256:e216b7dc4ac1...` |
| 5. 스크립트 종료 코드 | **exit 1** (`# EXCEPTION: pull did not report success`) — 스크립트 쪽 판정 오판, daemon pull은 성공 | **YES**(이미지 존재) | — | 로그 455행 `success=False`, 456행 EXCEPTION, 457행 `total elapsed_s=737`. 아래 해석 절 참조 |

## 스크립트 exit 1 해석 — `Status: ` 접두어 정규식 오판

- 453행: `{"status":"Digest: sha256:e216b7dc4ac1938b599b982233ccf7eb2b11dd1f07fc2e00a7b9841052c553be"}`
- 454행: `{"status":"Status: Downloaded newer image for lmsysorg/sglang:v0.5.9"}`
- 455–457행: `# pull stream ended: ... success=False error=` → `# EXCEPTION: pull did not report success (error=)` → `# total elapsed_s=737`

daemon 은 성공 줄(454행)과 digest(453행)를 보냈지만, 스크립트의 성공 판정 정규식이 `Status: ` 접두어가 붙은 status 줄을 성공으로 인정하지 못해 `success=False` 가 됐고 exit 1로 끝났다. 즉 **exit 1은 스크립트의 정규식 오판(false negative)** 이며, daemon 쪽 pull 자체는 성공했다. 증거: 로컬 `docker images` 에 `v0.5.9` 존재, 이미지 ID `e216b7dc4ac1` 이 453행 digest 접두어와 일치.

## 결론

- npipe HTTP API만으로 `lmsysorg/sglang:v0.5.9` 를 성공적으로 pull 했다 (HTTP 200, error 0건, `Status: Downloaded newer image`, digest–로컬 ID 일치).
- 로컬 이미지 존재 확인: **YES** (`v0.5.9`, 57.2GB disk, Id `e216b7dc4ac1`).
- 실패 지점 없음(스크립트 exit 1은 판정 오판). 전역 Docker config는 읽거나 쓰지 않았다 (`X-Registry-Auth: e30=` = `{}`, npipe 직접 접속).
