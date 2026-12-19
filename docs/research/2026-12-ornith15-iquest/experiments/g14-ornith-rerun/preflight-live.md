# G14 Ornith15 재실행 — Live Preflight

- 실행일: 2026-12-09 (local PC, Windows)
- 작업자: w4 (Verifier-Worker, read-only live preflight)
- 원칙: 읽기 전용 조회만 수행했다. 컨테이너·볼륨·이미지는 변경하지 않았다.
- 허용 명령: `docker ps`, `docker inspect local-llm-vllm`, `docker volume ls`, `docker volume inspect orn15-models`, `nvidia-smi`, `curl -s http://127.0.0.1:18000/{health,v1/models}`

## 항목별 결과

| # | 항목 | 명령 | 결과 | 판정 |
|---|---|---|---|---|
| ① | vLLM 실행 컨테이너 수 | `docker ps` (timeout 30s) | docker API 연결 실패: `npipe:////./pipe/dockerDesktopLinuxEngine` 없음 → 실행 컨테이너 확인 불가 | FAIL (Docker 엔진 미실행) |
| ② | local-llm-vllm healthy | `docker inspect local-llm-vllm` (timeout 30s) | DENIED — 권한 규칙으로 호출 거부 | DENIED |
| ③ | /health | `curl -s http://127.0.0.1:18000/health` (timeout 30s, 2회) | 빈 응답 (본문 없음, 2회 동일) | FAIL |
| ④ | /v1/models | `curl -s http://127.0.0.1:18000/v1/models` (timeout 30s, 2회) | 빈 응답 (모델 목록 없음, 2회 동일) | FAIL |
| ⑤ | orn15-models 볼륨 | `docker volume ls`, `docker volume inspect orn15-models` (timeout 30s) | docker API 연결 실패 → 볼륨 존재 확인 불가 | FAIL (Docker 엔진 미실행) |
| ⑥ | GPU free/used | `nvidia-smi` (timeout 60s) | RTX 5060 Ti 16,311MiB 중 578MiB 사용 / 약 15,733MiB 여유, util 0%, 29°C | PASS |
| ⑦ | 디스크 여유 | (허용 명령 없음) | 측정 불가 — 허용된 read-only 명령에 디스크 조회가 없음 | N/A |

## GO/NO-GO

- **NO-GO** — Docker Desktop Linux 엔진이 미실행(npipe 연결 실패)이라 ①②⑤ 를 확인할 수 없다.
- **NO-GO** — vLLM(:18000) `/health`·`/v1/models` 가 빈 응답으로 서버 미기동·비정상이 의심된다.
- **재판정 조건** — Docker 엔진 기동 후 재-preflight 에서 ①②⑤ PASS 와 ③④ 정상 응답을 확인하면 GO (⑥ GPU 는 현재 PASS, 여유 약 15.7GiB).
