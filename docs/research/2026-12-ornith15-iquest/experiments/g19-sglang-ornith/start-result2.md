# G19 SGLang bring-up (start only) — 결과 2 (스크립트 수정 후)

- 실행: `run-start-only.ps1` **수정 후 1회** (2026-12-09 15:38:26 ~ 15:40:12 KST)
- 명령: `powershell -NoProfile -ExecutionPolicy Bypass -File docs\research\2026-12-ornith15-iquest\experiments\g19-sglang-ornith\run-start-only.ps1`
- 종합: **BLOCKED** (SGLang 기동 실패: KV pool 초기화 시 메모리 부족). finally 복구는 **성공** (`prod_recovered=true`).

## 수정 내용 (run-start-only.ps1)

1. `Invoke-Docker` 헬퍼 추가: `& docker @args 2>&1 | Tee-Object -FilePath <log>` 로 실행하고 `$LASTEXITCODE` 를 반환한다. 함수 안에서 `$ErrorActionPreference='Continue'` 를 써서 docker 의 stderr 진행줄을 terminating `NativeCommandError` 로 승격하지 않는다.
2. `docker compose up -d` 는 `$LASTEXITCODE` 로 판정하고 0이 아니면 `throw` 한다.
3. finally 의 `docker compose down` 은 try/catch 로 감싸 실패를 notes 에만 남기고, `docker start local-llm-vllm` 과 healthy·`/health=200` 확인은 무조건 실행한다.
4. 파일·PowerShell 오류는 여전히 `$ErrorActionPreference='Stop'` 이 잡고, 외부 docker 호출만 exit code 로 판정한다.

## 결과 표

| 항목 | 결과 | 근거 |
|---|---|---|
| production stop | `true` | `raw/result.json` `production_stopped: true` |
| 실험 전 vLLM 컨테이너 | 0 | `raw/result.json` `vllm_containers: ""` |
| 실험 전 GPU | used 402 / free 15,649 MiB | `raw/result.json` `gpu_used_mib`/`gpu_free_mib`; `raw/nvidia-smi-pre.csv` |
| compose up | **exit 0, 성공** | `raw/result.json` `compose_up: true`; stderr 진행줄은 `raw/compose-up.log` 에만 기록되고 오류로 승격되지 않음 |
| SGLang 컨테이너 수 | 기동 중 **1**, 종료 후 0 | `raw/result.json` `container_count: 1`; `raw/docker-ps-post.txt` 에 `orn15-g19` 없음 |
| /health 200 여부 | **false** — 시간초과 아님, **메모리 부족으로 컨테이너 종료** | `raw/result.json` `health_200: false`, `health_seconds: 50`, `container_exited: true`; `raw/startup.log` 마지막: `RuntimeError: Not enough memory. Please try to increase --mem-fraction-static. Current value: self.server_args.mem_fraction_static=0.9` |
| SGLang 종료 원인 상세 | `Load weight end. elapsed=21.21 s, type=Qwen3_5ForConditionalGeneration, dtype=torch.bfloat16, avail mem=0.00 GB, mem usage=14.77 GB` → KV cache pool 할당 불가 | `raw/startup.log` |
| KV 줄 | `Using KV cache dtype: torch.bfloat16` 후 KV pool 초기화 실패. `max_total_num_tokens` 는 없음(KV 할당 전 종료) | `raw/kv-log.txt`; `raw/result.json` `kv_log_found: true`(문자열 "KV" 매칭) |
| blocked_reason 표기 | `health` — 실제 원인은 메모리 부족. 스크립트의 OOM 판정 패턴(`OutOfMemory\|OOM\|out of memory`)이 "Not enough memory" 문구를 잡지 못함 | `raw/result.json` `blocked_reason: "health"`; run-start-only.ps1 의 catch/if 분기 |
| finally: 실험 compose down | `exp_down=true` | `raw/result.json`; `raw/compose-down.log` (`Container orn15-g19 Stopping/Removing`) |
| finally: production start | `prod_start=true` | `raw/result.json`; `raw/prod-start.txt` = `local-llm-vllm` |
| finally: production healthy | `prod_healthy=true` | `raw/result.json`; `raw/docker-ps-post.txt` `Up 44 seconds (healthy)` |
| finally: production /health | **200** | `raw/result.json` `prod_health_code: "200"` |
| **prod_recovered** | **`true`** | `raw/result.json`; 콘솔 `prod_recovered=True healthy=True health_code=200` |
| 복구 후 vLLM 수 | **1** (`local-llm-vllm`, healthy) | `raw/docker-ps-post.txt` |
| 복구 후 /health 코드 (재확인) | **200** | 실행 후 `curl.exe http://127.0.0.1:18000/health` = 200, `docker ps` = `Up 2 minutes (healthy)` |
| 콘솔 로그 | 전체 기록 | `raw/console-start2.log` |

## 해석

- 스크립트 수정은 목적대로 동작했다: compose up 의 stderr 진행줄이 더 이상 오류로 승격되지 않았고(`compose_up=true`), finally 의 down/start/health 단계가 전부 실행되어 프로덕션이 복구됐다.
- SGLang 은 기동 후 50초 안에 스스로 종료했다. BF16 9B weights 가 14.77 GB 를 차지해 16 GB GPU 에 KV cache 공간이 남지 않았고, `--mem-fraction-static 0.90` 으로는 KV pool 을 만들 수 없었다는 것이 로그의 직접 증거다.
- 이번 결과는 `/health` 응답 미측정이며, OOM/메모리 계열 실패로 분류한다(스크립트 자체의 blocked_reason 표기는 `health`).
