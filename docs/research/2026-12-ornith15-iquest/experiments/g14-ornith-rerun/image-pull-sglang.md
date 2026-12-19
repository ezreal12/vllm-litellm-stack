# image pull — SGLang v0.5.9 (w2)

- 작성: task **w2**, run `run_inst_af82cb368efc40538611_87` (2026-12-09)
- 대상 이미지 출처(원문): `experiments/g05-ornith-sglang/metrics/blocked.json` — `"images_required": ["lmsysorg/sglang:v0.5.9", ...]`, attempt `A2` = `docker pull lmsysorg/sglang:v0.5.9`
- Docker: server `29.9.3` (`docker version --format '{{.Server.Version}}'`)
- 실행 명령: `docker pull lmsysorg/sglang:v0.5.9` (1차 실패 → 지시대로 **1회만** 재시도 → 동일 실패, 추가 시도 없음)
- 프로덕션 컨테이너는 건드리지 않았다 (run/start/stop/compose 없음).

## 결과

| 이미지 | pull 결과 | 로컬 YES/NO | 크기 | 근거 |
|---|---|---|---|---|
| `lmsysorg/sglang:v0.5.9` | **실패** (exit 1, 1차와 재시도 1회 모두 동일 오류) | **NO** | **N/A** (pull 미완료 — 레이어를 받지 못해 크기 없음) | `docker pull` stderr 원문(아래) + `docker images` 목록에 sglang 항목 없음 |

## 에러 원문 (1차 = 재시도, 동일)

```text
error getting credentials - err: exit status 1, out: `A specified logon session does not exist. It may already have been terminated.`
```

## 로컬 존재 확인

- `docker images --format "{{.Repository}}:{{.Tag}}" | findstr /i "sglang"` → `NO_SGLANG_LOCAL`
- 로컬 이미지 목록(`docker images`)에 sglang 계열 없음. vLLM은 `vllm/vllm-openai:v0.19.1`, `vllm/vllm-openai:v0.11.0`만 존재.
- 즉 이미지가 이미 받아져 있어서 실패를 가릴 가능성은 없다.

## 판정

- 이미지 확보 실패. 원인은 특정 이미지/태그가 아니라 Windows credential helper 환경 오류로, 선행 G05/G07 원자료(`blocked.json` A0~A8: hello-world pull, `docker-credential-desktop list`, 빈 DOCKER_CONFIG, Docker Desktop 재기동 후 재시도까지 모두 동일 오류)와 일치한다.
- 재시도는 1회로 끝냈다. 추가 pull 반복은 하지 않았다.
