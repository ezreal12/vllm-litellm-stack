# G19 SGLang bring-up (start only) — 결과

- 실행: `run-start-only.ps1` **1회**, 수정 없음 (2026-12-09 15:19:58 ~ 15:20:55 KST)
- 명령: `powershell -NoProfile -ExecutionPolicy Bypass -File docs\research\2026-12-15-ornith15-iquest\...` → 실제 경로는 `docs\research\2026-12-ornith15-iquest\experiments\g19-sglang-ornith\run-start-only.ps1`
- 종합: **BLOCKED** (SGLang `/health` 미확인). finally 복구는 **성공** (`prod_recovered=true`).

| 항목 | 결과 | 근거 |
|---|---|---|
| production stop | `true` | `raw/result.json` `production_stopped: true`; `raw/prod-stop.txt` = `local-llm-vllm` |
| 실험 전 vLLM 컨테이너 | 0 | `raw/result.json` `vllm_containers: ""` |
| 실험 전 GPU | used 403 / free 15,648 MiB | `raw/result.json` `gpu_used_mib`/`gpu_free_mib` |
| SGLang 컨테이너 기동 여부 | **생성·기동됨**, 단 `/health` 확인 전 스크립트 중단, finally `compose down` 으로 제거됨 | `raw/compose-down.log`: `Container orn15-g19 Stopping/Stopped/Removing/Removed`, `Network orn15-g19_default Removed`; `raw/docker-ps-post.txt` 에 `orn15-g19` 없음 |
| /health 200 여부 | **미확인** (OOM 아님, 미지원 아님) | `raw/result.json` `health_200: false`, `health_seconds: null`; 콘솔 15:20:07 `BLOCKED(health)` 로 S4/S5(카운트·health poll) 미도달 |
| 실제 중단 원인 | `docker compose up` 의 stderr 진행줄(`Network orn15-g19_default Creating`)을 `$ErrorActionPreference='Stop'` 이 `NativeCommandError` 로 승격 | `raw/result.json` `error: " Network orn15-g19_default Creating "`, `notes[0]` 동일; 콘솔 예외 메시지 |
| blocked_reason 표기 | `health` — **catch 기본값이며 실제 원인과 다름** | 스크립트 catch: `$blockedReason` 미설정 시 `"health"` 로 대입 (run-start-only.ps1:155) |
| OOM / 미지원 | 해당 없음 | 이번 실행 로그에 `OutOfMemory|OOM|not supported` 문구 없음; `raw/result.json` `kv_log_found: false` |
| KV 줄 | **이번 실행에서 새 KV 로그 없음** (S6 미도달) | `raw/kv-log.txt`(11,269 B)·`raw/startup.log`(15,222 B)는 이전 G05 실행 산출물(파일 시각 02:21~02:22, `raw/compose-up.log` 가 `run-g05.ps1:74` 참조) → 이번 run 과 무관 |
| compose-up 로그 원자료 | 이번 run 것은 파일로 남지 않음 | `raw/compose-up.log` 는 G05 실행 잔재(위와 동일); 이번 run 출력은 콘솔에만 있음 |
| finally: 실험 compose down | `exp_down=true` | `summary-start.md` Recovery 표; `raw/compose-down.log` |
| finally: production start | `prod_start=true` | `raw/prod-start.txt` = `local-llm-vllm` |
| finally: production healthy | `prod_healthy=true` | `summary-start.md`, `raw/result.json` |
| finally: production /health | **200** | `raw/result.json` `prod_health_code: "200"` |
| **prod_recovered** | **`true`** | `raw/result.json`; 콘솔 `prod_recovered=True healthy=True health_code=200` |
| 복구 후 vLLM 수 | **1** (`local-llm-vllm`, Up 41s healthy) | `raw/docker-ps-post.txt` |
| 복구 후 GPU | used 15,210 / free 841 MiB | `raw/nvidia-smi-post.csv` |

## 해석

- SGLang 컨테이너는 실제로 기동되었다(finally 의 `down` 이 그 컨테이너를 중지·제거한 것이 증거). 그러나 스크립트가 `compose up` 직후 stderr 진행줄을 예외로 처리해 멈추는 바람에 `/health` 200 여부·KV 로그·`/v1/models` 는 얻지 못했다.
- 즉 이번 결과는 "SGLang 이 OOM/미지원" 의 증거가 **아니다**. `/health` 결과는 미측정이다.
- finally 복구는 완전히 성공했다: 실험 컨테이너 제거, `local-llm-vllm` 재기동 healthy, `/health=200`, vLLM 1개.
- 스크립트 수정은 이 Task 범위 밖이라 하지 않았다. 같은 실패가 반복될 것으로 보이며(원인은 PowerShell stderr 처리), 다음 실행 시에는 stderr 래핑/`$PSNativeCommandUseErrorActionPreference` 등 별도 처리가 필요하다는 점만 데이터로 남긴다.
