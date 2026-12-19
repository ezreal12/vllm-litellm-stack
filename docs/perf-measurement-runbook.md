# 성능 측정 런북 (3축)

이 문서는 이 프로젝트의 세 가지 성능 목표를 어떻게 재고, 어디서 합격/불합격을 가르며, 각 임계값이 어디서 왔는지를 한 곳에 모은다. 세 목표는 (1) 더 나은 추론 모델 품질, (2) 더 빠른 속도, (3) 다섯 동시 요청을 막힘 없이 처리하는 것이다. 목표는 각각 하나의 층에 대응한다. 층 1은 다섯 동시 무막힘(목표 3)을 게이트로 잠그고, 층 2는 속도(목표 2)를 재며, 층 3은 품질(목표 1)을 잰다. 스택은 16GB 단일 GPU 한 장에서 vLLM(Qwen2.5-Coder-7B-Instruct-AWQ)을 돌리고, 그 앞에 LiteLLM 게이트웨이를 두며, 관측은 Prometheus로 한다. 측정 자체는 표준 라이브러리 스크립트로만 한다. 비밀값은 `infra/.env` 에만 있고, 이 문서도 측정 절차도 그 값을 읽거나 출력하지 않는다.

현재 운영 상한은 `max_parallel_requests: 5` 다 (`.opencode/state/p1r3/summary/final_config.md:11`). 이 값은 `infra/litellm/config.yaml` 의 `litellm_params.max_parallel_requests` 로 적재된다 (지원 키 확인: `docs/litellm-concurrency.md:22`). 같은 문서 15행은 이 작업과 동시에 cap=5로 갱신되는 중이라 아직 3으로 보일 수 있다. 측정 전에 컨테이너가 실제로 로드한 상한을 확인하고, `.env` 는 열지 않는다.

---

## 0. 측정 전 고정 조건

아래 조건을 매 회차 지키지 않으면 숫자가 흔들려 비교가 성립하지 않는다.

- **단일 GPU이므로 배치는 직렬이다.** GPU는 한 장뿐이라( `infra/README.md:11` ), 어떤 측정이든 GPU에서 실제로는 순차 실행된다. 실행 계층은 `gpu_serial true` 로 못박혀 있다 (`.opencode/state/p1/precommit.json:29`). 여러 측정을 겹쳐 돌리지 않는다.
- **호출자 동시성은 게이트웨이 상한을 넘기지 않는다.** 상한은 게이트웨이 전체 한도이고 여러 워커가 나눠 쓴다. 워커 수가 N이면 워커별 동시성은 `floor(cap / N)` 이하로 두거나 시간 분할로 직렬화한다 (`docs/litellm-concurrency.md:102-104`).
- **회차마다 고유한 nonce를 쓴다.** 워밍업과 요청에 회차별 nonce를 붙여, prefix cache 재사용과 이전 회차 잔재를 구분한다 (`precommit.json:26` nonce "회차 고유", `infra/README.md:130` 의 `--nonce up-<시각>` 형태).
- **3회 반복하고 중앙값으로 판정한다.** 평균이 아니라 3회 중앙값을 쓴다 (`precommit.json:24` repeats 3). 순서는 `new -> old -> new` 를 포함한다 (`precommit.json:25`). 모든 회차마다 `phase2_check.py` 를 함께 돌린다 (`precommit.json:28` phase2_each true).
- **절댓값 5% 미만 변화는 판정이 아니다.** 노이즈로 본다 (`.opencode/state/p1r3/summary/final_config.md:23` 의 "절대값 5% 미만은 noise" 취지, 그리고 같은 파일 13행의 FAIL_NOISE 사례).
- **비교가 필요하면 vLLM을 재시작해 캐시를 비운다.** 같은 서버에 연속 실행하면 prefix cache 때문에 2회차가 부풀려진다. 비교 회차 사이에는 `docker compose restart vllm` 으로 캐시를 비운 뒤 잰다 (`infra/README.md:187`).
- **다른 워커가 게이트웨이를 쓰는 동안에는 재지 않는다.** 다른 호출자가 슬롯을 점유하면 실효 동시성이 상한보다 작아져 지연 수치가 오염된다 (`docs/litellm-concurrency.md:93-96`, `131-132`). 게이트웨이 단독 사용 시간대에만 잰다.

---

## 1. 층 1: 5 동시 무막힘 (게이트)

이 층은 목표 3을 게이트로 잠근다. 네 명령을 모두 통과해야 층 2로 넘어간다. 명령은 저장소 루트에서 실행한다. `phase2_check.py` 는 `.env` 의 포트를 스스로 읽으므로( `infra/scripts/phase2_check.py:83-94`, `135-141` ) 별도 포트 플래그가 필요 없고, `127.0.0.1` 만 쓴다. `probe_concurrency_429.py` 와 `leak_test.py` 는 기본 base URL이 `http://127.0.0.1:14000/v1` 이다 (`probe_concurrency_429.py:37`, `leak_test.py:38`). LiteLLM 포트가 14000이 아니면 `--base-url` 로 바꾼다. `.env` 는 읽지 않는다.

| # | 명령 (저장소 루트) | 통과 조건 | 현재 기준선 (출처) |
|---|---|---|---|
| 1 | `python infra/scripts/phase2_check.py` | exit 0, P01~P10 중 FAIL 0건 (`phase2_check.py:26-29`). 특히 P09는 5동시가 5/5 모두 HTTP 200 (`phase2_check.py:151`, `576-585`) | cap=5에서 exit0 10/10 (`final_config.md:21`) |
| 2 | `python infra/scripts/probe_concurrency_429.py --concurrency 5 --cap 5 --out .opencode/state/perf/layer1/probe_n5_r1.json` (r1~r3 세 번) | 3회 모두 5건 전부 200, 429 0건. 주의: 이 조건에서 스크립트 exit는 1(429 없음)이 정상이므로 exit 코드로 판정하지 않는다 (`probe_concurrency_429.py:294`) | 최종 5-probe 200 (`final_config.md:43`), cap=5 accepted 5 (`final_config.md:11`) |
| 3 | `python infra/scripts/probe_concurrency_429.py --concurrency 20 --cap 5 --out .opencode/state/perf/layer1/probe_n20_r1.json` | 5건 200 + 15건 429, 429가 전부 `429_max_parallel_requests` 사유 (`probe_concurrency_429.py:100-111`). 이때는 exit 0이 정상 | cap=5 20동시 429 15건 (`final_config.md:11`). cap이 3이면 17건 (`final_config.md:11`) |
| 4 | `python infra/scripts/leak_test.py --cap 5 --cycles 3 --idle 60 --out .opencode/state/perf/layer1/leak_cap5.json` | exit 0, `leak_detected false`, 매 사이클 두 번째 배치가 cap=5 전건 200 (`leak_test.py:203`, `236`) | cap=3에서 3사이클 전건 200 (`litellm-concurrency.md:58`). **cap=5 누수 시험은 현재 기준선이 없다** |

읽는 법 두 가지.

- 2번과 3번은 `--cap` 이 라벨일 뿐이다 (`probe_concurrency_429.py:177`). 실제 강제는 컨테이너가 로드한 `max_parallel_requests` 가 한다. 상한을 5로 올리면 P09(5동시 5/5)는 통과하고, 상한이 5 미만이면 P09는 설계상 FAIL이 된다 (`.opencode/state/p1r3/summary/final_config.md:11` 의 cap=3 exit1 9/1, `docs/litellm-concurrency.md:64-66`).
- 3번의 기대 분포는 상한에 종속된다. 상한 5면 5+15, 상한 3이면 3+17이다. 측정 전에 적재 상한을 먼저 확인한다.

---

## 2. 층 2: 속도

이 층은 목표 2를 잰다. 먼저 용어를 한 줄씩 정의한다. **TTFT**는 요청을 보낸 시각부터 첫 토큰 조각이 도착할 때까지의 시간(ms)이다 (`infra/scripts/measure_5stream.py:9`). **ITL**은 토큰을 담은 연속 조각 사이의 간격(ms)이고, p95는 그 분포의 95백분위다 (`measure_5stream.py:10`, `305`). **tok/s**는 스트림당이면 토큰 수를 (종료 시각 − 시작 시각)으로 나눈 값(TTFT 포함, end-to-end)이고, 총합이면 전체 토큰을 (가장 늦은 종료 − 가장 이른 시작)으로 나눈 집계 처리량이다 (`measure_5stream.py:11-13`).

`measure_5stream.py` 는 기본 base URL이 `http://localhost:.../v1` 이다 (`measure_5stream.py:76`). `localhost` 는 `::1` 로 해석되어 지연을 왜곡하므로(아래 6절), 반드시 `--base-url http://127.0.0.1:14000/v1` 을 명시한다. 포트가 다르면 `LITELLM_PORT` 값으로 치환한다. 아래 명령의 출력 JSON에서 `itl_ms_p95`, `ttft_ms_p95`, `tok_per_s_total`, `tok_per_s_stream_min` 을 읽는다.

| 항목 | 명령 | 임계값 | 임계값 출처 | 현재 기준선 |
|---|---|---|---|---|
| 스트림당 출력 처리량 (5동시, 24k) | `python infra/scripts/measure_5stream.py --base-url http://127.0.0.1:14000/v1 --streams 5 --prompt-tokens 24000 --max-tokens 256` | 각 스트림 10 tok/s 이상 | `infra/README.md:228` (목표, CANON C22) | 이 조건의 per-stream 값은 최근 라운드에 별도 기록 없음. 아래 2k×5 집계만 기록됨 |
| ITL p95 | 위와 같은 5동시 실행의 `itl_ms_p95` | 50 ms 이하 | `infra/README.md:229`, `.opencode/state/p1/precommit.json:17` (`r3_itl_p95_standard_max_ms: 50`) | p95 27.48 ms (CANON L-08, `infra/README.md:229`) |
| 5 동시 성공률 | 위와 같은 실행의 `success` 와 `failed` | 100% (재시도 성공은 실패로 셈) | `infra/README.md:230` | cap=5에서 P09 5/5 200 (`final_config.md:21`) |
| 단일 스트림 TTFT p95 (프롬프트 512, 출력 256) | `python infra/scripts/measure_5stream.py --base-url http://127.0.0.1:14000/v1 --streams 1 --prompt-tokens 512 --max-tokens 256` 의 `ttft_ms_p95` | 800 ms 이하 (동시성 1, 워밍업 제외) | `infra/README.md:231` (판정선, B10-eval C1) | **워밍 512 TTFT는 미측정** (CANON L-05, `infra/README.md:231`) |
| 2k×5 집계 처리량 | `python infra/scripts/measure_5stream.py --base-url http://127.0.0.1:14000/v1 --streams 5 --prompt-tokens 2048 --max-tokens 256` 의 `tok_per_s_total` | 100 ~ 130 tok/s | `.opencode/state/p1/precommit.json:6-9` (`r1_2k5_tput_expected_range`) | 중앙 260.525 tok/s, 집계 269.897 tok/s (cap=5, `final_config.md:22`). 사전 기대 범위 100~130보다 높음 |
| 재기동 첫 요청 지연 | `docker compose restart vllm` 직후 `python infra/scripts/measure_5stream.py --base-url http://127.0.0.1:14000/v1 --streams 1 --prompt-tokens 512 --max-tokens 64` 의 `ttft_ms_p95` (프록시) | 첫 요청 ≤ 1500 ms, 첫 1분 내 2초 초과 0건 | `.opencode/state/p1/precommit.json:10` (`r5_first_request_max_ms`), `:11` (`r5_first_minute_over2s_max`) | 자동 워밍업 p50 332.001 ms, 워밍업 생략 p50 2371.248 ms, over2s 0 vs 1 (`final_config.md:13`) |
| JSON end-to-end p95 | 이 런북이 읽은 4개 스크립트에는 JSON 전용 하네스가 없다. 스크립트 미정 | 16347 ms 이하 | `.opencode/state/p1/precommit.json:19` (`d2_json_p95_max_ms`). 보조 상한 `r4_json_p95_max_ms: 13623` (`precommit.json:13`), `r4_json_p50_max_ms: 5371` (`precommit.json:12`) | **미측정**. 전용 JSON 하네스가 이 네 스크립트에 없음 |

위 표의 재기동 첫 요청 행은 프록시 측정이다. r5 기준선을 만든 정확한 하네스는 이 네 스크립트에 없으므로, `measure_5stream.py --streams 1` 의 TTFT를 프록시로 쓰고, 정확한 r5 하네스 재현은 별도 하네스가 필요하다. JSON end-to-end p95도 같은 이유로 미정이며, 그 수치는 `r2`/`r4` 계열 하네스에서 나온다 (`precommit.json:12-16`).

아래 세 진단 지표는 합격선 표에 있으나 위 7개 측정과 별도로 본다. 셋 다 현재 기준선이 기록되어 있지 않다.

| 진단 항목 | 명령 | 임계값 | 출처 | 현재 기준선 |
|---|---|---|---|---|
| VRAM 여유 | 부하 종료 10초 후 `nvidia-smi --query-gpu=memory.free --format=csv` | 1,024 MiB 이상 | `infra/README.md:232` (B10-eval C6) | 관측 사용 피크 15,628 / 15,749 / 15,859 MiB (`phase2_check.py:147-148`). 여유 기준선은 미기록 |
| VRAM 사용 상한 | 부하 중 `docker compose exec -T vllm nvidia-smi --query-gpu=memory.used --format=csv` (P10과 동일) | 16,000 MiB 이하 | `phase2_check.py:149` (`MAX_GPU_USED_MIB = 16000`), `precommit.json:21` (`d3_vram_p10_max_mib: 16000`) | 관측 피크 15,859 MiB (`phase2_check.py:147-148`) |
| `kv_cache_usage_perc` | `curl -s "http://127.0.0.1:19090/api/v1/query?query=max_over_time(vllm:kv_cache_usage_perc[10m])"` | 0.85 이하 | `infra/README.md:233` | 미기록 |
| 큐 대기 p95 | `curl -s "http://127.0.0.1:19090/api/v1/query?query=histogram_quantile(0.95,sum(rate(vllm:request_queue_time_seconds_bucket[5m]))by(le))"` | 200 ms 이하 | `infra/README.md:234` (B10-eval C8, 동시성 16 기준 준용) | 미기록 |

Prometheus 주소의 `19090` 은 스택 설정값이다. `.env` 의 `PROM_PORT` 를 바꿨다면 그 값으로 치환한다 (`infra/README.md:204`). README 원문은 아직 `9090` 으로 적혀 있으니 그대로 베끼지 않는다. 접속 호스트는 `127.0.0.1` 로 고정한다.

---

## 3. 층 3: 품질 (미구축)

이 층은 목표 1(더 나은 추론 모델)을 잰다. 지금은 품질 하네스가 없다. 측정 스크립트 네 개 어디에도 품질 채점 기능이 없고, 사전등록 파일도 게이트 한 줄만 선언한다. 선언은 `.opencode/state/p1/precommit.json:22` 의 `d3_quality_gate: "20문항 정확도 >= 기준선"` 하나뿐이다. 그 외에 문항, 정답 키, 채점 방식, 기준선 수치는 이 저장소에 아직 없다. 그러므로 품질은 현재 "미구축, 미측정"이다. 숫자를 지어내지 않는다.

최소 설계는 아래 다섯 가지로 고정한다. 이 설계를 만들기 전에는 어떤 속도 비교도 "개선"으로 인정하지 않는다.

1. **문항은 20개 고정.** 문항 텍스트를 파일에 한 번 박아 두고 회차마다 바꾸지 않는다. 모델이나 설정을 바꿔도 같은 20문항을 쓴다.
2. **모든 문항에 동일 조건.** 프롬프트, `max_tokens`, `temperature=0`, 시스템 메시지를 문항 간에 똑같이 둔다. `temperature=0` 은 재현성을 위한 것이다 (측정 스크립트들이 쓰는 값과 같은 취지: `phase2_check.py:365`, `leak_test.py:186`).
3. **정답 키로만 채점.** 사람이 자유롭게 판정하지 않고, 미리 만든 정답 키와 기계적으로 대조한다. 부분 점수 규칙도 키에 미리 적는다.
4. **후보는 기준선 이상이어야 한다.** 후보 모델이나 설정이 기준선 정확도 이상을 받아야만 속도 비교가 의미를 갖는다. `d3_quality_gate` 의 "기준선"이 여기서 정해진다 (`precommit.json:22`).
5. **기준선을 먼저 고정한다.** 첫 측정값을 기준선으로 박고, 이후 후보는 그 기준선과 같은 20문항, 같은 조건으로 비교한다.

기준선 수치는 아직 없다. 채점 스크립트, 문항 파일, 정답 키를 만든 뒤 첫 측정으로 기준선을 채우고, 그 값을 `precommit.json` 의 `d3_quality_gate` 옆에 별도 키로 기록한다.

---

## 4. 결과 기록 규칙

원자료 JSON은 층별 디렉터리에 둔다: `.opencode/state/perf/layer1/`, `.opencode/state/perf/layer2/`, `.opencode/state/perf/layer3/`. 각 스크립트의 `--out` 으로 그 경로를 지정한다.

층마다 `notes.md` 를 하나 남기고 아래를 빠짐없이 적는다.

- **정확한 명령.** 실행한 그대로 복사한다. 플래그, 포트, 회차 번호까지 포함한다.
- **타임스탬프.** 회차 시작과 종료 시각을 적는다. 스크립트 JSON에도 `started_at`/`finished_at` 이 있으면 함께 인용한다 (`probe_concurrency_429.py:247-248`).
- **환경.** (a) 적재 설정의 sha256: `infra/litellm/config.yaml` 과 `infra/docker-compose.yml` 의 sha256을 계산해 적는다 (예: 종료 시 `17c6c975...` 형태, `final_config.md:24`). 사전등록 파일 자체의 해시는 `precommit.json:32-33` 에 있다. (b) 컨테이너 이미지 태그: `vllm/vllm-openai:v0.11.0` (`infra/README.md:71`), LiteLLM `ghcr.io/berriai/litellm:main-latest` (`infra/README.md:5`). (c) NVIDIA 드라이버 버전: 회귀 비교는 같은 드라이버에서만 성립하므로 반드시 적는다 (`infra/README.md:33`).
- **원자료 값.** 스크립트가 낸 JSON 줄과 핵심 출력 값을 그대로 붙인다. 요약만 적지 않는다.
- **항목별 판정.** 각 항목에 PASS, FAIL, NOISE 중 하나를 적고, 그 근거가 된 임계값 출처(`파일:줄` 또는 `precommit.json` 키)를 함께 적는다.
- **무효 사유.** 회차를 버렸다면 `무효: <이유>` 를 명시한다. 예: 다른 워커가 게이트웨이 슬롯을 점유해 지연이 오염됨 (`docs/litellm-concurrency.md:93-96`), 절댓값 5% 미만이라 노이즈, prefix cache로 2회차가 부풀려짐. 무효 회차도 삭제하지 않고 남긴다.

---

## 5. 판정표 템플릿

측정이 끝나면 아래 표를 채운다. 측정값은 3회 중앙값을 넣는다. 판정은 PASS, FAIL, NOISE 중 하나다.

| 축 | 항목 | 임계값 | 측정값(3회 중앙값) | 판정(PASS/FAIL/NOISE) | 근거 파일 |
|---|---|---|---|---|---|
| 층 1 | phase2 전체 | exit 0, FAIL 0 | | | `phase2_check.py:26-29` |
| 층 1 | probe n=5 (3회) | 5×200, 429 0 | | | `final_config.md:43` |
| 층 1 | probe n=20 | 5×200 + 15×429 (`max_parallel_requests`) | | | `final_config.md:11` |
| 층 1 | leak test | exit 0, leak false | | | `litellm-concurrency.md:58` |
| 층 2 | 스트림당 tok/s | 각 ≥ 10 | | | `infra/README.md:228` |
| 층 2 | ITL p95 | ≤ 50 ms | | | `infra/README.md:229` |
| 층 2 | 5동시 성공률 | 100% | | | `infra/README.md:230` |
| 층 2 | 단일 TTFT p95 | ≤ 800 ms | | | `infra/README.md:231` |
| 층 2 | 2k×5 집계 tok/s | 100 ~ 130 | | | `precommit.json:6-9` |
| 층 2 | 재기동 첫 요청 | ≤ 1500 ms, over2s 0 | | | `precommit.json:10-11` |
| 층 2 | JSON e2e p95 | ≤ 16347 ms | | | `precommit.json:19` |
| 층 2 | VRAM 여유 | ≥ 1024 MiB | | | `infra/README.md:232` |
| 층 2 | kv_cache_usage_perc | ≤ 0.85 | | | `infra/README.md:233` |
| 층 2 | 큐 대기 p95 | ≤ 200 ms | | | `infra/README.md:234` |
| 층 3 | 20문항 정확도 | 기준선 이상 | | | `precommit.json:22` |

---

## 6. 알려진 함정

- **게이트웨이 슬롯 공유가 지연을 오염시킨다.** 상한은 배포 전역 한도라 다른 호출자가 슬롯을 가져가면 내 동시성과 무관하게 429가 나고 지연이 늘어난다. 실제로 어떤 재시도 정책 측정 두 개가 다른 워커 사용 시간대에 찍혀 p50이 13~14배 부풀었고, 그 값들은 무효로 분류됐다 (`docs/litellm-concurrency.md:93-96`). 같은 증상이 "유령 점유"와 구분되지 않으므로(`litellm-concurrency.md:131-132`), 게이트웨이 단독 사용 시간대에만 잰다.
- **`localhost` 는 `::1` 로 해석되어 약 21초를 더 쓴다.** 유휴 60초 뒤 첫 요청이 약 21초 걸리는 것은 연산이 아니라 대기다 (`infra/README.md:6`). `localhost` 는 `::1` 로 풀릴 수 있어 피하고 `127.0.0.1` 을 쓴다 (`docs/litellm-concurrency.md:122-123`, `infra/README.md:125`). 특히 `measure_5stream.py` 의 기본 base URL이 `localhost` 이므로 (`measure_5stream.py:76`) 반드시 `--base-url http://127.0.0.1:...` 로 덮어쓴다.
- **history-compaction 훅은 컨테이너 쓰기 레이어에 있다.** 현재 훅은 켜져 있고 (`final_config.md:12` hook expected on, prompt_tokens p50 8962 vs 10106), 그 모듈이 컨테이너 쓰기 레이어에 있어 `docker compose up -d --force-recreate` 로 컨테이너를 재생성하면 훅이 조용히 사라질 수 있다. 재생성 뒤에는 훅 발동 로그(`est_tokens ... -> ...`, `final_config.md:12`)로 존재를 확인한 뒤 측정한다.
- **P09는 5/5를 요구하므로 상한이 5 미만이면 설계상 실패한다.** 게이트는 `CONCURRENCY = 5` 이고 5건 전부 200이어야 PASS다 (`phase2_check.py:151`, `576-585`). 상한 3에서는 P09가 `3/5 ... status=429` 로 FAIL하는 것이 정상이며, 그 상태로 게이트를 통과시키려 하지 않는다 (`docs/litellm-concurrency.md:64-66`, `final_config.md:11` 의 cap=3 exit1 9/1). 상한을 낮출 거면 P09와의 구조적 충돌을 먼저 결정한다.
- **n=cap에서 probe의 exit 코드는 반대다.** `probe_concurrency_429.py` 는 429가 하나라도 보이면 exit 0, 없으면 exit 1을 낸다 (`probe_concurrency_429.py:294`). 상한과 같은 n=5로 발사하면 429가 0인 것이 정상이므로 exit 1이 나온다. 이 경우 exit 코드가 아니라 상태 분포(5×200, 0×429)로 판정한다.
- **연속 실행은 prefix cache로 부풀려진다.** 비교 회차 사이에는 `docker compose restart vllm` 으로 캐시를 비운다 (`infra/README.md:187`).
