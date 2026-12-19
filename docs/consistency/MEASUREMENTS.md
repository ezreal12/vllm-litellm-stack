# MEASUREMENTS — 웜 TTFT 곡선 / 웜 5동시 / 동일 조건 처리량 비교

- 작성: 2026-11-28T18:10+09:00 (KST), task w09
- 산출물: 이 파일 1개. 이 Task 는 다른 `docs/consistency/*` 파일을 만들지 않았고, 같은 디렉토리에 다른 Task 산출물이 동시에 존재할 수 있다(그 파일은 수정하지 않았다).
- 금지 준수: `infra/docker-compose.yml`, `infra/.env` 를 수정하지 않았다. `infra/.env` 는 열지 않았다(비밀값).
- 표기 규칙: **실측** = 이 문서에서 직접 관측, **계산** = 관측값의 산술, **인용** = 기존 문서 값, **미측정** = 관측하지 않음. 모든 수치는 지표·값·단위·조건·출처 5요소를 §5 근거표(E번호)로 갖는다.

## 결론

세 항목 모두 **미측정**이다. 2026-11-28T18:08:37+09:00 기준 Docker 데몬이 응답하지 않고(`docker ps`/`docker compose ps` 연결 실패, E1·E7), WSL 배포판 `docker-desktop` 이 Stopped 이며(E3), 스택의 호스트 포트 18000·14000·19090 이 모두 닫혀 있다(E4). 지시에 따라 스택을 기동하지 않았고, 각 항목에 `스택 미기동 + 확인 시각` 행을 남긴다. **이 경우는 실패가 아니다.**

## 1. 측정 항목 3개 요약

| 측정ID | 항목 | 상태 | 확인 시각 | 근거 |
|---|---|---|---|---|
| M1 | 웜 TTFT 곡선 (streams 1, prompt 512/8000/16000/24000) | 스택 미기동 · 미측정 | 2026-11-28T18:08:37+09:00 | E1,E3,E4 |
| M2 | 웜 5동시 (streams 5, prompt 24000) | 스택 미기동 · 미측정 | 2026-11-28T18:08:37+09:00 | E1,E3,E4 |
| M3 | 동일 조건 처리량 비교 (prompt 512 / max 256, streams 1 vs 5) | 스택 미기동 · 미측정 | 2026-11-28T18:08:37+09:00 | E1,E3,E4 |

## 2. 측정 1 — 웜 TTFT 곡선

- 조건(계획): `warmup.py --once` 1회 후 `measure_5stream.py` 로 스트림 1, 프롬프트 512/8000/16000/24000 토큰 각 1회. 실행마다 프롬프트가 달라야 한다(E9).
- 명령(실행하지 않음):

```bat
python infra/scripts/warmup.py --once
python infra/scripts/measure_5stream.py --streams 1 --prompt-tokens 512   --max-tokens 256
python infra/scripts/measure_5stream.py --streams 1 --prompt-tokens 8000  --max-tokens 256
python infra/scripts/measure_5stream.py --streams 1 --prompt-tokens 16000 --max-tokens 256
python infra/scripts/measure_5stream.py --streams 1 --prompt-tokens 24000 --max-tokens 256
```

| 측정ID | 조건 | 명령 | TTFT p50/p95 | ITL p50/p95 | 스트림당 tok/s | 합산 tok/s | 시각 | 근거 |
|---|---|---|---|---|---|---|---|---|
| M1-512 | streams 1, prompt 512, warmup 선행 | 위 2번째 줄 | 미측정 | 미측정 | 미측정 | 미측정 | 스택 미기동 2026-11-28T18:08:37+09:00 | E1,E3,E4 |
| M1-8000 | streams 1, prompt 8000, warmup 선행 | 위 3번째 줄 | 미측정 | 미측정 | 미측정 | 미측정 | 스택 미기동 2026-11-28T18:08:37+09:00 | E1,E3,E4 |
| M1-16000 | streams 1, prompt 16000, warmup 선행 | 위 4번째 줄 | 미측정 | 미측정 | 미측정 | 미측정 | 스택 미기동 2026-11-28T18:08:37+09:00 | E1,E3,E4 |
| M1-24000 | streams 1, prompt 24000, warmup 선행 | 위 5번째 줄 | 미측정 | 미측정 | 미측정 | 미측정 | 스택 미기동 2026-11-28T18:08:37+09:00 | E1,E3,E4 |

비고:
- `--max-tokens 256` 은 스크립트 기본값(`infra/scripts/measure_5stream.py:80`)을 쓰는 계획 파라미터이며 측정값이 아니다(E8).
- 기본 base URL 은 `infra/.env` 의 `LITELLM_PORT` 를 먼저 읽고, 없으면 14000 이다(`infra/scripts/measure_5stream.py:76`). 이 문서는 `.env` 를 읽지 않았으므로 실제 포트를 단정하지 않는다(§10).
- `warmup.py --once` 는 LiteLLM 경유·비스트리밍·`max_tokens=8` 1회다(`infra/scripts/warmup.py:48-60`). 따라서 8000/16000/24000 실행의 TTFT 에는 해당 길이의 prefill 이 그대로 포함된다(계산: 짧은 워밍업은 긴 프롬프트를 미리 채우지 않음).

## 3. 측정 2 — 웜 5동시

- 조건(계획): `warmup.py --once` 후 `--streams 5 --prompt-tokens 24000`(E9).
- 명령(실행하지 않음):

```bat
python infra/scripts/warmup.py --once
python infra/scripts/measure_5stream.py --streams 5 --prompt-tokens 24000 --max-tokens 256
```

| 측정ID | 조건 | 명령 | TTFT p50/p95 | ITL p50/p95 | 스트림당 tok/s | 합산 tok/s | 시각 | 근거 |
|---|---|---|---|---|---|---|---|---|
| M2-5x24k | streams 5, prompt 24000, max 256, warmup 선행 | 위 2번째 줄 | 미측정 | 미측정 | 미측정 | 미측정 | 스택 미기동 2026-11-28T18:08:37+09:00 | E1,E3,E4 |

## 4. 측정 3 — 동일 조건 처리량 비교

- 조건(계획): streams 1 과 streams 5 를 **둘 다** `--prompt-tokens 512 --max-tokens 256` 으로 실행(E9).
- 명령(실행하지 않음):

```bat
python infra/scripts/measure_5stream.py --streams 1 --prompt-tokens 512 --max-tokens 256
python infra/scripts/measure_5stream.py --streams 5 --prompt-tokens 512 --max-tokens 256
```

| 측정ID | 조건 | 명령 | TTFT p50/p95 | ITL p50/p95 | 스트림당 tok/s | 합산 tok/s | 시각 | 근거 |
|---|---|---|---|---|---|---|---|---|
| M3-s1 | streams 1, prompt 512, max 256 | 위 1번째 줄 | 미측정 | 미측정 | 미측정 | 미측정 | 스택 미기동 2026-11-28T18:08:37+09:00 | E1,E3,E4 |
| M3-s5 | streams 5, prompt 512, max 256 | 위 2번째 줄 | 미측정 | 미측정 | 미측정 | 미측정 | 스택 미기동 2026-11-28T18:08:37+09:00 | E1,E3,E4 |

## 5. 근거표 (E번호)

| E | 지표 | 값 | 단위 | 조건 | 출처 | 유형 |
|---|---|---|---|---|---|---|
| E1 | Docker 데몬 연결 | 실패 — "failed to connect to the docker API at npipe:////./pipe/dockerDesktopLinuxEngine … The system cannot find the file specified." | 상태 | Windows npipe, 2026-11-28T18:08:37+09:00 | `docker ps` 출력(직접 실행) | 실측 |
| E2 | Docker 서버 버전 조회 | 실패 — E1 과 동일 메시지 | 상태 | `docker version`, 2026-11-28T18:08:37+09:00 | `docker version` 출력(직접 실행) | 실측 |
| E3 | WSL 배포판 상태 | Ubuntu-24.04 = Running, docker-desktop = Stopped | 상태 | `wsl -l -v`, 2026-11-28T18:08:37+09:00 | `wsl -l -v` 출력(직접 실행) | 실측 |
| E4 | 127.0.0.1 TCP 포트 상태 | 18000 CLOSED / 14000 CLOSED / 19090 CLOSED / 8000 OPEN / 4000 CLOSED / 9090 CLOSED | 상태 | 1200 ms 연결 타임아웃, 2026-11-28T18:08:38+09:00 | TCP connect 프로브(직접 실행) | 실측 |
| E5 | 8000 포트 점유 프로세스 | pid 196, etime 1-06:47:58, `/home/<user>/work/<project>/server/.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000`, cwd `/home/<user>/work/<project>/server` | 프로세스 | WSL Ubuntu-24.04, 2026-11-28T18:09:31+09:00 | `ps -p 196 -o pid,etime,cmd` + `/proc/196/cwd`(직접 실행) | 실측 |
| E6 | GPU 상태 | RTX 5060 Ti, total 16311 MiB, used 806 MiB, driver 610.88, compute_cap 12.0 | MiB / 버전 | `nvidia-smi --query-gpu=…`, 2026-11-28T18:08:53+09:00 | `nvidia-smi` 출력(직접 실행) | 실측 |
| E7 | compose 스택 상태 조회 | 실패 — E1 과 동일 메시지, exit code 1 | 상태 | `docker compose ps`, cwd `infra`, 2026-11-28T18:09:32+09:00 | `docker compose ps` 출력(직접 실행) | 실측 |
| E8 | 계획 파라미터의 코드 출처 | `--streams` 기본 5, `--prompt-tokens` 기본 24000, `--max-tokens` 기본 256, base URL 은 `.env` 의 `LITELLM_PORT` 우선(없으면 14000) | 값 | 소스 정적 확인 | `infra/scripts/measure_5stream.py:76`, `:78-80`; `infra/scripts/warmup.py:48-60`; `infra/docker-compose.yml:12-18` | 인용(코드) |
| E9 | 과업 조건 파라미터 | prompt 512/8000/16000/24000, streams 1·5, max_tokens 256, warmup 선행, 실행별 프롬프트 상이 | 값 | task w09 지시 | 과업 지시문(task w09) | 인용 |

E6 의 compute apps 목록에는 vLLM·python 컨테이너 프로세스가 없고 데스크톱 앱만 있었다(직접 실행, 2026-11-28T18:08:53+09:00). 이는 스택 미기동 판정의 보조 근거다.

## 6. 스크립트 JSON 요약

스크립트를 실행하지 않았으므로 `measure_5stream.py:494` 가 출력하는 JSON 요약은 **없다**. 측정값처럼 보이는 빈 요약을 만들지 않는다. 아래는 실행 판정 기록이며 **측정값이 아니다**(E1~E5).

```json
{
  "measured": false,
  "reason": "stack_not_running",
  "checked_at": "2026-11-28T18:08:37+09:00",
  "docker_daemon": "unreachable",
  "wsl_docker_desktop": "Stopped",
  "ports": {"18000": "closed", "14000": "closed", "19090": "closed", "8000": "open_other_project_uvicorn", "4000": "closed", "9090": "closed"},
  "containers_seen": null
}
```

## 7. 기존 기록과의 관계 (덮어쓰지 않음)

이 문서는 기존 측정 기록을 수정·대체하지 않는다. 아래는 인용이며, 값의 출처는 괄호의 파일:줄이다.

- 24,000 토큰 × 5 스트림: TTFT p50 27,301 ms / p95 27,302 ms, ITL p50 25.63 ms / p95 27.48 ms, 스트림당 5.01~6.24 tok/s, 합산 27.31 tok/s (인용, `infra/PHASE3-RESULT.md:47-50`).
- 2,000 토큰 × 5 스트림: TTFT p50 21,445 ms / p95 21,447 ms, ITL p50 17.25 ms / p95 19.83 ms, 합산 28.89 tok/s (인용, `infra/PHASE3-RESULT.md:57-60`).
- 콜드 스타트: 동일 본문 3회 연속 21,416 ms → 90 ms → 114 ms (인용, `infra/PHASE3-RESULT.md:75-77`).
- G01 스트림당 10 tok/s 판정: FAIL, 4.73 / 5.36 tok/s (인용, `docs/JOURNAL.md:295`).
- 프롬프트 길이별 nonce 회피 측정(538/2,039/8,039/16,039 토큰) (인용, `infra/PHASE3-RESULT.md:141-149`; `docs/JOURNAL.md:141`).

새 측정이 없으므로 기존 기록과의 수치 충돌은 발생하지 않았다. 충돌 판정 대상 없음.

## 8. 재실행 절차 (스택이 기동된 뒤)

1. `docker compose ps` 로 `local-llm-vllm` 이 `healthy` 인지 확인한다(`infra/docker-compose.yml:15`).
2. `python infra/scripts/warmup.py --once` 를 1회 실행한다.
3. §2·§3·§4 의 명령을 순서대로 실행하고, 각 실행의 표준출력 **마지막 JSON 줄**(`infra/scripts/measure_5stream.py:494`)을 §6 에 그대로 붙인다.
4. 실행마다 프롬프트를 다르게 해야 한다는 요구(E9)는 현재 스크립트로는 지킬 수 없다. `build_prompt` 가 입력 길이만으로 결정되고(`infra/scripts/measure_5stream.py:91-101`), `nonce`/`seed`/`uuid` 옵션이 없다(소스 grep 일치 0건). 같은 길이를 연속 실행하면 prefix cache 가 적중한다. 요구를 지키려면 스크립트에 nonce 옵션을 추가해야 하나, 이 Task 의 쓰기 범위(`docs/consistency/MEASUREMENTS.md`) 밖이라 변경하지 않았다. 기존 `docs/JOURNAL.md:141` 은 nonce 로 회피한 별도 측정이다.

## 9. 판정

- `done_when` 충족: 3개 측정 항목(M1·M2·M3) 각각에 `스택 미기동 + 확인 시각` 행이 있다(§2·§3·§4).
- 지시에 따라 스택 미기동은 실패가 아니다. 스택을 기동하지 않았고 구성 파일을 수정하지 않았다.
- 미측정으로 남은 것: TTFT p50/p95, ITL p50/p95, 스트림당 tok/s, 합산 tok/s 전부.

## 10. 포트 해석 (충돌 양쪽 보존)

- `infra/.env.example:6,9,12` 는 8000/4000/9090 을 예시값으로 둔다.
- `infra/README.md:3` 은 이 PC의 WSL이 8000·4000·9090 을 이미 쓰고 있어 실제 호스트 포트를 18000·14000·19090 으로 바꿨다고 기록한다.
- 실제 값의 정본은 `infra/.env` 이나, 이 Task 는 그 파일을 읽지 않았다(비밀값 지시). 따라서 위 두 출처를 **둘 다 남기고** 실제 포트는 **미확인**으로 둔다. §5 E4 는 두 포트 집합을 모두 프로브한 결과다.

## 정정 이력

| 날짜 | 대상 | 이전값 → 새값 | 근거 |
|---|---|---|---|
| 2026-11-28 | 이 파일 | (파일 없음) → 신규 생성 | task w09 `done_when`, 스택 미기동 확인 E1~E7 |
| 2026-11-28 | 포트 해석 | 단일값 단정 → `infra/.env.example:6,9,12`(8000/4000/9090)와 `infra/README.md:3`(18000/14000/19090) 병기, 실제 포트 미확인 | `infra/.env` 미열람 지시, 양쪽 출처 보존 |

기존 측정 문서(`infra/PHASE3-RESULT.md`, `docs/JOURNAL.md`) 수정 0건.
