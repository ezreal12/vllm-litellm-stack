# EXP-02 — IPv4 재기준선: 21.3초 정지는 엔진이 아니라 클라이언트 IPv6 접속 타임아웃

- 근거 실험: EXP-01 `docs/apply-2026-11/EXP-01-h01h03.md` (이 문서는 EXP-01 을 **수정하지 않는다**).
- 측정 task: w8 / r2 (write scope `.opencode/state/apply2026-11/r2/**`). 이 문서 작성: w9.
- 측정 일시: 2026-11-28 22:12 KST. 실행 명령 전문은 `.opencode/state/apply2026-11/r2/cmd_w4.log`, 이 문서 작성 명령은 `docs/apply-2026-11/cmd_w9.log`.
- 환경: RTX 5060 Ti 16311 MiB / vLLM 0.11.0 / served-model-name `local-7b` / max_model_len 32768 / WSL2 + Docker Desktop. 포트는 vLLM `18000 -> 8000` 직결, LiteLLM `14000 -> 4000`, prometheus `19090 -> 9090`.

## 조건

측정 조건(w8 r2, 전 회차 공통). 이 문서는 w8 이 남긴 r2 산출물의 값을 옮겨 적으며, w9 는 새 측정을 하지 않았다(GPU 경합 방지, write 전용).

| 항목 | 값 |
|---|---|
| base URL | `http://127.0.0.1:14000/v1` 고정. 호스트 별칭 문자열은 어떤 명령에도 쓰지 않았다. |
| model | `local-7b` |
| max_tokens | 256 |
| 스트림·프롬프트 | MS-01b: 1 stream × 512 / 8000 / 16000 / 24000 토큰. MS-02b: 5 stream × 24000 토큰 2회. MS-03b: 512 토큰 × 1 stream, 5 stream |
| nonce | 회차마다 16 hex 상이. 프롬프트 첫 줄에 선두 삽입 → 회차 간 prefix cache 공유 차단 |
| 워밍업 | 각 측정 직전 `127.0.0.1:14000/v1` 에 1회 요청. `infra/scripts/warmup.py` 에 `--base-url` 플래그가 없어 단일 요청 대체 경로를 썼다. |
| 실행 순서 | 512→8000→16000→24000, MS-02b R1→R2, MS-03b s1→s5. MS-01b→02b→03b 전체 직렬, 동시 측정 0건 |
| 측정 도구 | `infra/scripts/measure_5stream.py` 무수정. `run_nonced.py` 래퍼가 `build_prompt` 만 nonce 선두 삽입으로 교체하고 `--base-url` 을 IPv4 로 고정 |
| 검증 | `infra/scripts/phase2_check.py` 3회. 전 측정 완료 후에만 실행, 회차 사이 약 5초 대기 |

## 관측

**MS-01b — 1 stream, 512/8000/16000/24000** (전 회차 `failed=0`, `exit_code=0`)

| prompt tokens | TTFT p50 (ms) | ITL p95 (ms) | tok/s total | nonce |
|---:|---:|---:|---:|---|
| 512 | 217.29 | 28.92 | 41.02 | c9bb1b34e78c90f3 |
| 8000 | 1761.36 | 27.97 | 32.14 | 76d090a1f79a5ad8 |
| 16000 | 3734.91 | 27.84 | 22.74 | 0d7500edaa6e45ba |
| 24000 | 5918.91 | 29.43 | 15.10 | 016260ad64aec016 |

**MS-02b — 5 stream, 24000, nonce 상이 2회** (전 회차 success 5, `failed=0`, `exit_code=0`)

| 회차 | nonce | TTFT p50 (ms) | ITL p95 (ms) | tok/s total |
|---|---|---:|---:|---:|
| R1 | 9afd35b5ec006a65 | 6096.82 | 30.97 | 73.58 |
| R2 | ad4794a2a1722c7a | 6126.88 | 33.37 | 71.37 |

R1→R2 TTFT 차이는 30.06 ms 다. nonce 가 달라 prefix 를 공유하지 않았고, 이전 베이스라인의 R1→R2 하락(27,185→21,417 ms)은 캐시 재사용이었음이 확인된다.

**MS-03b — 512 토큰, streams 1 vs 5** (전 회차 `failed=0`, `exit_code=0`)

| streams | nonce | TTFT p50 (ms) | ITL p95 (ms) | tok/s total | per-stream tok/s |
|---:|---|---:|---:|---:|---|
| 1 | e175d5aef2a047ea | 195.73 | 31.17 | 43.76 | 43.76 |
| 5 | 87b3926bfbcb6839 | 353.69 | 32.37 | 154.19 | 36.08–38.74 (5개 전부 10 이상) |

**phase2_check 3회** — 전 측정 완료 후 실행

| 회차 | 결과 | exit | P02 | P10 |
|---|---|---|---:|---|---|
| r2_1 | 10 pass / 0 fail / 0 skip | 0 | vllm=running/healthy litellm=running/- prometheus=running/- | memory.used=15958 MiB (limit 16000) |
| r2_2 | 10 pass / 0 fail / 0 skip | 0 | 동일 | 15958 MiB |
| r2_3 | 10 pass / 0 fail / 0 skip | 0 | 동일 | 15958 MiB |

**정정 이력** — 이전값은 삭제하지 않았다. 이전값 출처는 `.opencode/state/apply2026-11/ms01/ms01.json`, `ms02/ms02.json`, `ms03/ms03.json` 이며, 아래는 `r2/ms01b.json`·`ms02b.json`·`ms03b.json` 의 `correction_history` 와 같은 값이다.

| task | 항목 | 이전 (localhost 경로) | 새 (IPv4 경로) |
|---|---|---:|---:|
| MS-01b | TTFT p50 @512 | 21427.05 | 217.29 |
| MS-01b | TTFT p50 @8000 | 22772.61 | 1761.36 |
| MS-01b | TTFT p50 @16000 | 24786.22 | 3734.91 |
| MS-01b | TTFT p50 @24000 | 26904.05 | 5918.91 |
| MS-01b | tok/s total @512 | 3.80 | 41.02 |
| MS-01b | tok/s total @8000 | 6.72 | 32.14 |
| MS-01b | tok/s total @16000 | 5.94 | 22.74 |
| MS-01b | tok/s total @24000 | 4.84 | 15.10 |
| MS-02b | TTFT p50 R1 | 27185.06 | 6096.82 |
| MS-02b | TTFT p50 R2 | 21417.45 | 6126.88 |
| MS-02b | ITL p95 R1 | 30.42 | 30.97 |
| MS-02b | ITL p95 R2 | 29.33 | 33.37 |
| MS-02b | tok/s total R1 | 25.47 | 73.58 |
| MS-02b | tok/s total R2 | 31.90 | 71.37 |
| MS-03b | TTFT p50 s1 | 21342.65 | 195.73 |
| MS-03b | TTFT p50 s5 | 21480.51 | 353.69 |
| MS-03b | ITL p95 s1 | 28.01 | 31.17 |
| MS-03b | ITL p95 s5 | 32.15 | 32.37 |
| MS-03b | tok/s total s1 | 9.76 | 43.76 |
| MS-03b | tok/s total s5 | 30.26 | 154.19 |
| MS-03b | per-stream tok/s s5 | 3.68–9.47 (5개 전부 10 미만) | 36.08–38.74 (5개 전부 10 이상) |

**부수 기록(부정 결과 아님, 폐기 1건)** — 1차 측정 호출은 cmd 같은 줄 `%VAR%` 조기 확장으로 경로가 확장되지 않아 python 이 파일을 열지 못했다. 측정 스크립트는 실행되지 않았고(GPU 작업·네트워크 요청 0회), 전체 경로로 재실행해 위 값을 얻었다. 상세는 `r2/cmd_w4.log` §8.

**무변경 확인** — `infra/docker-compose.yml` SHA256 `47c3a603be6bfa8e461e4bacffc425ba00b51979bbd4326bd7271edf7db7d4fb` 는 prep 기준선과 동일하고, `git status --porcelain -- infra/docker-compose.yml infra/.env` 출력은 없다(w9 재확인). `.env` 는 열람·출력하지 않았다. `local-llm-vllm` 은 `running/healthy`, `StartedAt 2026-11-28T11:58:40.439310583Z`, `RestartCount 0` 로 재시작이 없다.

## 비교

EXP-01 의 M6(`localhost`)와 C1(`127.0.0.1`)은 **같은 스크립트·같은 인자**(5 streams, 512 입력 / 32 출력)이고 base_url 의 호스트명만 다르다. 이 쌍이 호스트명 효과를 직접 분리한다.

| 지표 | localhost (EXP-01 M6) | 127.0.0.1 (EXP-01 C1) | 차이 | 배율 |
|---|---:|---:|---:|---:|
| TTFT p50 (ms) | 21,291.66 | 452.14 | −20,839.52 | 47.09× |
| TTFT p95 (ms) | 21,292.18 | 453.60 | −20,838.58 | 46.94× |
| ITL p50 (ms) | 23.77 | 19.65 | −4.12 | 1.21× |
| ITL p95 (ms) | 31.34 | 28.85 | −2.49 | 1.09× |
| 합산 tok/s | 7.26 | 142.71 | +135.45 | 19.66× |

- TTFT 차이 20,839.52 ms 는 localhost TTFT 의 **97.88%** 다. 접속 계층에서 사라진 시간이 사실상 전부다.
- 스트림당 tok/s 는 M6 이 평균 1.45, C1 이 최대 29.61 로 집계 방식이 달라 표에서 제외했다(직접 비교 아님).
- r2 의 IPv4 값은 별도 회차·다른 `max_tokens`(256)라 위 표에 섞지 않는다. 방향만 보면 MS-03b s5 512 가 TTFT 353.69 ms / 154.19 tok/s 로, EXP-01 C1(452.14 ms / 142.71 tok/s)과 같은 자릿수다. `max_tokens` 가 32→256 으로 커져 wall window 가 달라진 차이이며, 21초대 고정항은 양쪽 모두 없다.
- 길이·동시성 축에서도 고정항이 사라졌다. localhost 경로는 512~24k, 1~5 stream 전 구간에서 TTFT 가 21.3~27.2초에 몰려 있었지만(ms01/02/03 이전값), IPv4 에서는 217.29 → 1761.36 → 3734.91 → 5918.91 ms 로 길이에 비례해 증가한다(기울기 약 0.20–0.27 ms/1k 토큰). 이는 prefill 계산 형태이고, 21초 고정항이 덧셈으로 얹히던 이전 형태와 다르다.

## 판정

**21.3초는 엔진 성능이 아니라 클라이언트 접속 결함이다.** Windows 에서 `localhost` 가 `::1`(IPv6)을 먼저 돌려주고, Docker Desktop 이 게시한 포트에 대한 `::1` TCP connect 가 약 21.0초 뒤 WinError 10060 으로 실패한 뒤에야 IPv4 로 폴백한다. EXP-01 P2 의 접속 측정값은 다음과 같다.

| 대상 | TCP connect 3회 (ms) | 결과 |
|---|---|---|
| `localhost:14000` | 21,057.9 / 21,027.9 / 21,028.1 | 성공, peer=`127.0.0.1` |
| `127.0.0.1:14000` | 19.1 / 10.4 / 20.4 | 성공 |
| `::1:14000` | **21,019.1 / 21,028.8 / 21,022.5** | **FAIL, WinError 10060(timeout)** |
| `localhost:18000` | 21,023.5 / 21,063.9 / 21,036.3 | 성공 |
| `127.0.0.1:18000` | 1.2 / 0.0 / 18.9 | 성공 |
| `::1:18000` | **21,038.6 / 21,042.9 / 21,033.1** | **FAIL, WinError 10060(timeout)** |

- `::1` TCP connect 타임아웃은 **21,019~21,064 ms**(WinError 10060), IPv4 폴백은 **0.0~20.4 ms**(요약 0~20 ms)다. 이 합이 localhost 경로의 21.3초와 일치한다. 포트 14000(LiteLLM)과 18000(vLLM 직결) 양쪽에서 같은 값이 나왔으므로 특정 게이트웨이의 결함이 아니라 IPv6 루프백 접속 자체의 결함이다.
- 엔진 내부는 느리지 않다. 컨테이너 `127.0.0.1:8000` 첫 content 35~37 ms(단일 512토큰/소형), 8동시 평균 944.00~1,060.62 ms(EXP-01), IPv4 외부 1 stream 217.29~5,918.91 ms·5 stream 24k 6,096.82~6,126.88 ms(r2). 21초 고정항은 어디에도 없다.
- 따라서 **엔진 성능 결함이 아니라 클라이언트 접속 결함**이며, 이 값으로 계산한 TTFT 개선율·목표치는 엔진 성능 기준선으로 쓸 수 없다. 엔진 기준선은 IPv4/내부 값(단일 512 195.73~217.29 ms, 24k 5 stream 약 6.1초)으로 다시 잡아야 한다.
- 정직한 한계: r2 는 제약상 localhost 대조군을 돌리지 않았으므로, 호스트명 효과의 직접 분리는 EXP-01 의 동일 인자 쌍(M6/C1)에 의존한다. r2 는 IPv4 절대값과 길이 의존성의 재현을 제공한다. 두 실험은 날짜·회차가 다르고 `max_tokens` 도 32 vs 256 으로 달라, 452.14 ms 와 353.69 ms 의 차이는 조건 차이로 남겨 둔다(둘 다 21초대가 아님).

## 롤백

**상태 롤백: 없음.** 이 task 는 측정·설정·컨테이너를 바꾸지 않았다. `infra/docker-compose.yml`·`infra/.env` 수정 0건, 컨테이너 재시작 0건, 커밋·푸시 0건, 삭제한 측정값 0건. EXP-01 은 수정하지 않았고 그 수치(21,291.66 / 452.14 / ::1 타임아웃)를 인용만 했다.

**잘못된 전제로 계산된 문서 목록** — 아래 문서들은 `TTFT 21,300 ms`(또는 21.3초)를 **엔진 성능 기준선**으로 두고 개선율·목표·상한을 계산했다. 이 전제가 EXP-02 로 무효가 되었으므로 재기준선이 필요하다. 이 task 의 write scope 밖이므로 **수정하지 않았다**.

| 문서 | 위치 | 잘못된 전제 사용 |
|---|---|---|
| `docs/research/2026-11-speed/MASTER.md` | 39, 41, 70, 72, 165, 219 | 21,300 ms 를 기준으로 ≤1,000 / ≤15,000 / ≤10,650 ms 목표와 −30% / −50% 계산 |
| `docs/research/2026-11-speed/MATRIX.md` | 23, 24, 34, 35, 63, 64 | 21,300→5,325(−75%), →10,650(−50%), →12,529(−41%), →42,600(+100%) 등 후보 영향 계산 |
| `docs/research/2026-11-speed/W02-ttft.md` | 39–45 | H01~H07 판정 기준을 21,300→1,000 / 3,000 / 8,500 / 15,000 ms 로 설정 |
| `docs/research/2026-11-speed/W08-platform.md` | 80 | 21,300→20,950~21,280 ms(−0.1~−1.6%) 플랫폼 상한 계산 |
| `docs/research/2026-11-speed/W04-serving.md` | 30, 45, 52 | "21300/60 ≈ 355 ms/청크" 추정과 spec decode 무효 판정의 분모 |
| `docs/research/2026-11-speed/W03-engines.md` | 6, 168, 330 | baseline 21,300 ms 를 엔진 비교 전제로 사용 |
| `docs/research/2026-11-speed/W05-quant.md` | 6, 255 | 21.3초(콜드+prefill) 전제로 양자화 이득 논의 |
| `docs/research/2026-11-speed/W06-models.md` | 6, 65 | baseline 21,300 ms 전제 |
| `docs/research/2026-11-speed/W07-training.md` | 7, 159, 162, 183 | 21,300 ms 를 학습 프레임워크 무관 기준선으로 사용 |
| `docs/research/2026-11-speed/W09-workload.md` | 6, 117, 118 | 콜드 21.3초를 워크로드·워밍업 설계 입력으로 사용 |
| `docs/research/2026-11-speed/W01-engine.md` | 4, 71, 88 | 21,300 ms 를 eager 실행 값으로 해석 |
| `docs/research/2026-11-speed/REPORT.md` | 49, 207, 235, 249, 385 | 21,300 기준 개선율·실험 목표 |
| `docs/research/2026-11-speed/README.md` | 48 | baseline TTFT 21,300 ms 표기 |
| `docs/CANON.md` | 45, 46, 49 | L-10·L-11·L-14 를 21,300 대비 %로 확정 |
| `docs/consistency/ARITHMETIC.md` | 23, 27, 49, 66, 96 | A12·A16 의 분모가 21,300 |
| `docs/consistency/RESOLUTION.md` | 114, 164, 192 | 21,300 전제 대조 |
| `docs/consistency/CONTRADICTIONS.md` | 137, 200, 236 | 21,300 전제 대조 |
| `infra/PHASE3-RESULT.md` | 82 | 21,427 ms 를 "콜드 포함" 첫 요청으로 원인 표기 |

- `PHASE3-RESULT.md:82` 는 **원시 관측**이므로 값 자체를 삭제·정정하지 않는다. 원인 귀속("콜드 포함")만 EXP-02 로 대체한다.
- `ms01/ms02/ms03` JSON 의 이전값도 삭제하지 않았다. 정정은 `r2` JSON 의 `correction_history` 와 이 문서 ## 관측 표에 이전값→새값으로 남겼다.
- 후속 수정 시 최소 롤백 대상: 위 표의 % 계산을 IPv4/내부 기준선(단일 512 195.73~217.29 ms, 24k 5 stream 약 6.1초)으로 다시 계산하고, 21.3초는 "클라이언트 IPv6 접속 타임아웃"으로 원인을 바꿔 적는다.
