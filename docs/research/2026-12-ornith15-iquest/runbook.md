# runbook — A안(직렬 1컨테이너) 실행·복구 명령

- task **w1b**, run `run_inst_af82cb368efc40538611_68`, 2026-12-07 KST
- 순서: **프로덕션 stop → 실험 up → health → 측정 → down → 프로덕션 start → healthy/200/≤1 확인**
- 금지: `infra/docker-compose.yml`·`infra/.env`·`infra/litellm/config.yaml` 수정, `--force`, git 변경, GPU 동시 2개.

## 0. 변수

| 변수 | 값 |
|---|---|
| 프로덕션 | `local-llm-vllm` (`vllm/vllm-openai:v0.11.0`) |
| 실험 compose | `.opencode/state/ornith15-iquest/gNN/compose-exp.yml` |
| 포트 | Ornith `127.0.0.1:18011`, IQuest `18012`, SGLang `18013` |
| health 상한 | 600 s |
| 측정 | 5동시, counted 15,306, `max_tokens=1024` |

## 1. stop (프로덕션 정지)

```bat
docker inspect local-llm-vllm --format "{{.State.Health.Status}}"
docker stop local-llm-vllm
docker ps --filter "ancestor=vllm/vllm-openai:v0.11.0" --format "{{.Names}}"
nvidia-smi --query-gpu=memory.used,memory.free --format=csv
```

통과: vLLM 실행 컨테이너 0개, used가 12 GiB 이상 감소. 30 s 내 미종료면 `docker kill local-llm-vllm` 1회만.

## 2. 실험 up + health

```bat
docker compose -f "%EXP_ROOT%\gNN\compose-exp.yml" -p orn15-gNN up -d
powershell -NoProfile -Command "$ok=$false; for($i=0;$i -lt 60;$i++){ Start-Sleep -Seconds 10; $c=(curl.exe -s -o NUL -w '%{http_code}' http://127.0.0.1:18011/health); if($c -eq '200'){ $ok=$true; Write-Output ('HEALTH_200 '+(($i+1)*10)+'s'); break } }; if(-not $ok){ Write-Output 'HEALTH_TIMEOUT' }"
curl -s http://127.0.0.1:18011/v1/models
```

통과: `/health` 200(≤600 s), `/v1/models` 200이고 id가 `--served-model-name`과 일치, 기동 로그에 KV 캐시 줄 존재. 실험 컨테이너는 API key 없이 localhost 전용.

## 3. 측정 (요약)

- 워밍업 1회(집계 제외) 후 5스트림 동시 전송, rep 사이 60 s.
- rep: matrix의 3회/1회 값. 1회 실험도 실패 시 **raw log + 원인 + 다음 단계**를 남기고 `blocked`.
- 기록: `12-vllm-startup.log`, `20-config-snapshot.yml`, `30-perf-c5-rN.json`, `31-metrics-c5-rN.json`, `32-nvidia-smi-c5-rN.csv`, `33-summary.json`, `d01.md`.

## 4. down (실험 종료)

```bat
docker compose -f "%EXP_ROOT%\gNN\compose-exp.yml" -p orn15-gNN down
docker ps --filter "ancestor=vllm/vllm-openai:v0.20.2" --format "{{.Names}}"
```

`-v` 금지(모델 캐시 유지). 실험 컨테이너 0개 확인.

## 5. 프로덕션 start + 확인

```bat
docker start local-llm-vllm
powershell -NoProfile -Command "$ok=$false; for($i=0;$i -lt 60;$i++){ Start-Sleep -Seconds 5; if((docker inspect local-llm-vllm --format '{{.State.Health.Status}}') -eq 'healthy'){ $ok=$true; Write-Output ('PROD_HEALTHY '+(($i+1)*5)+'s'); break } }; if(-not $ok){ Write-Output 'PROD_UNHEALTHY' }"
```

S8 확인(전부 통과해야 cycle 종료):

1. `docker inspect local-llm-vllm` → `running|healthy`.
2. `curl -o NUL -w "%{http_code}" http://127.0.0.1:<VLLM_PORT>/health` → `200` (`VLLM_PORT`는 `infra/.env`에서 읽되 값은 출력하지 않는다).
3. `docker ps`의 vLLM 컨테이너 **1개 이하**.
4. `nvidia-smi` used가 프로덕션 기준선(약 15.1–15.5 GiB)으로 복귀.

## 6. 롤백·복구

| 증상 | 조치 |
|---|---|
| OOM / 기동 실패 | 실험 down → 프로덕션 start. 해당 G `blocked(OOM)`, 로그 tail 보존 |
| HTTP 400 (context) | counted를 15,200으로 낮춰 **1회** 재시도, 재발 시 `blocked` |
| `/health` 600 s 초과 | 로그에서 `OutOfMemory`·`not supported`·`KV cache` 확인. 다운로드 지연이면 1회 1,200 s 연장, 미지원이면 `blocked` |
| vLLM 2개 | 즉시 실험 컨테이너 stop, 프로덕션만 남기고 S1부터 재시작 |
| 5스트림 실패 | 그 rep 폐기, 2 rep 연속이면 G `failed` |
| 프로덕션 unhealthy | 실험 전부 down → `docker restart local-llm-vllm` → 5분 대기 → 실패 시 `blocked` 보고 |
| Docker 데몬 사망 | Desktop 재기동(≤160 s), `docker ps` 확인 후 S1부터 |
| 포트 점유 | `netstat -ano`로 PID 확인, 실험 컨테이너만 정리 |

중단(S9): vLLM 2개, 프로덕션 복구 실패, GPU 미인식, 동일 원인 3회 반복, 디스크 <10 GiB → 즉시 down→start.
