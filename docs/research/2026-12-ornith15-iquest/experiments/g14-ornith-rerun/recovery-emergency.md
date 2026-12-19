# G14 긴급 복구 (recovery-emergency)

- 일시: 2026-12-09
- 범위: 복구만 수행. 새 측정·모델 다운로드·docker pull/run/up·git 조작 없음.
- compose 경로(정확): `docs\research\2026-12-ornith15-iquest\experiments\g14-ornith-rerun\compose-exp.yml` (`-v` 미사용)

## 명령 | 결과 | 판정

| # | 명령 | 결과 | 판정 |
|---|---|---|---|
| 0 | `docker ps --format "{{.Names}} {{.Status}}"` (복구 전) | `orn15-g14 Up 43 minutes`; `local-llm-vllm` 없음; litellm/prometheus/omb/caddy Up | 이상 상태 확인 |
| 0 | `curl.exe -s -o NUL -w "%{http_code}" http://127.0.0.1:18000/health` (복구 전) | `000` | health 불가 확인 |
| 0 | `nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits` (복구 전) | `13876` MiB | 참고값 |
| 1 | `docker compose -f "docs\research\2026-12-ornith15-iquest\experiments\g14-ornith-rerun\compose-exp.yml" -p orn15-g14 down` | orn15-g14 Stopped→Removed, network `orn15-g14_default` Removed | PASS |
| 2 | `docker ps -a --filter "name=orn15-g14" --format "{{.Names}} {{.Status}}"` | 출력 없음 = **0개** | PASS |
| 3 | `docker start local-llm-vllm` | `local-llm-vllm` | PASS |
| 3 | inspect 루프 `running|healthy` 5 s×60회 | try 1: `running|starting`, try 2: `running|healthy` | PASS (2회차, 약 10 s) |
| 4 | `curl.exe -s -o NUL -w "%{http_code}" http://127.0.0.1:18000/health` | `200` | PASS |
| 5 | `docker ps --format ... | findstr /i vllm` | `local-llm-vllm Up About a minute (healthy)` = **1개** | PASS |
| 5 | `nvidia-smi --query-gpu=memory.used ...` (복구 후, 2회 재측정) | `15410` MiB = 15.05 GiB (2회 동일) | 기준선 15.1-15.5 GiB 하한 대비 **-52 MiB**, 주의 |
| 6 | 실패 시 `docker restart local-llm-vllm` + 5분 대기 | 해당 없음 (실패 없음) | 미사용 |

## 확인 항목 요약

- orn15-g14: **0개** (컨테이너·네트워크 제거)
- local-llm-vllm: **healthy** (running|healthy)
- /health: **200**
- vLLM 컨테이너: **1개**
- GPU 기준선: 15410 MiB(15.05 GiB)로 15.1-15.5 GiB 밴드 하한에 52 MiB 미달. 재측정에도 동일. 데스크톱 GPU 점유(dwm, Chrome, Slack 등) 변동으로 판단하며 복구 실패로 보지 않음. 밴드 안으로 들어오지 않아 [주의]로 기록.
- nvidia-smi compute-apps 목록에 Windows 데스크톱 프로세스 다수 확인(추가 조치 없음).

## 판정

**prod_recovered=true**

근거: production API(/health=200)와 vLLM 컨테이너 1개(healthy)가 복구되었고 orn15-g14는 0개. GPU used는 기준선 밴드 하한에 52 MiB 미달(주의)이나 서빙 정상성 지표에는 영향 없음.
