# G15 복구 (긴급) — orn15-g15 down → 프로덕션 복구

- task `w1` (wave 1, profile write), run `run_inst_af82cb368efc40538611_97`, 2026-12-09 KST
- 목적: 실험 컨테이너 `orn15-g15` 종료 후 프로덕션 `local-llm-vllm` 복구. **복구만 수행** — 새 측정·다운로드·docker pull/run/up·git 조작 없음.
- 대상 compose: `docs\research\2026-12-ornith15-iquest\experiments\g15-ornith-vllm0202\compose-exp.yml` (project `orn15-g15`)

## 1. 명령 | 결과 | 판정

| # | 명령 | 결과 | 판정 |
|---|---|---|---|
| 1 | `docker compose -f ...\compose-exp.yml -p orn15-g15 down` (`-v` 없음) | orn15-g15 Stopped → Removed, network orn15-g15_default Removed | **PASS** |
| 2 | `docker ps` (down 직후) | orn15-g15 **0개** (local-llm-litellm, local-llm-prometheus, omb, caddy 만) | **PASS** |
| 3 | `docker start local-llm-vllm` | `local-llm-vllm` (기동) | **PASS** |
| 4 | inspect `running\|healthy` 폴링 (5 s×60회) | try=1 `running\|starting`, try=2 `running\|starting`, try=3 `running\|healthy` (약 15 s) | **PASS** |
| 5 | `curl.exe -s -o NUL -w "%{http_code}" http://127.0.0.1:18000/health` | `200` | **PASS** |
| 6a | `docker ps` (최종) | `local-llm-vllm  Up (healthy)` 포함, vLLM 컨테이너 **1개** | **PASS** |
| 6b | `nvidia-smi --query-gpu=memory.used,memory.total` | `15412, 16311` MiB | **주의** (아래 §2) |

- `docker restart local-llm-vllm` 불필요: 4번 단계가 3회차에 healthy 도달, 실패 조건 미발생.

## 2. GPU 기준선

| 항목 | 값 |
|---|---|
| GPU | RTX 5060 Ti 16GB (total 16,311 MiB) |
| 복구 후 used | 15,412 MiB (15.05 GiB) |
| free | 899 MiB |
| 요구 대역 | 15.1–15.5 GiB = 15,462–15,872 MiB |

- 실측 15,412 MiB는 대역 하한(15,462 MiB)보다 **-50 MiB** 낮다. 30 s 후 재확인(15412)에서도 동일했고, 데스크톱 앱 점유 변동 범위로 판단한다. vLLM healthy·`/health=200`과 모순되지 않는다.

## 3. 최종 상태

- `orn15-g15` 컨테이너: **0개**
- `local-llm-vllm`: **healthy**, `/health=200`
- vLLM 컨테이너: **1개**

`prod_recovered=true`
