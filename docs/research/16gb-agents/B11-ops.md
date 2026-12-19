# B11 · 운영 (16GB 단일 소비자 GPU · Windows)

작성일 2026-11-27 · 조사 범위: 서비스화(P1), 모델 교체(P2), 멀티유저·쿼터(P3), 비용 회계(P4). 대상 환경은 Windows 11 + RTX 5060 Ti 16GB, 엔진은 WSL2(Docker 불가 시 네이티브 llama.cpp) 전제.

## 결정

1. **P1 — 서비스는 "NSSM(Windows) → wsl.exe → systemd 유닛(vLLM)" 3층으로 세운다.** NSSM 이 Windows 서비스 등록·자동 재시작을 맡고, `wsl.exe` 를 감싸 WSL 인스턴스를 살려두며, 엔진은 WSL 내부 systemd 유닛으로 관리한다(B11-S1, B11-S4).
2. **P1 — 자동 재시작은 프로세스 종료 감지(NSSM)와 HTTP 헬스체크(외부 워치독)를 둘 다 쓴다.** NSSM 은 자식 프로세스 종료만 감지하지, "프로세스는 살아있는데 추론이 죽은" 상태는 감지하지 못한다(B11-S2).
3. **P2 — 모델 교체는 "콜드 스타트 시간을 먼저 재고, 그 다음 sleep mode 로 줄인다" 순서다.** 이 카드에서 콜드 스타트는 수십 초~수 분이며, 원인은 대부분 가중치 로딩이다(B11-S14, B11-S15). sleep mode 는 재로딩 대비 18~200배 빠르다(B11-S8).
4. **P2 — 단일 GPU 에서 "진짜 무중단"은 불가능하다고 본다.** sleep mode level 2 는 가중치를 폐기하므로 교체 구간에는 새 요청을 받을 수 없다(B11-S7). 따라서 목표는 "무중단"이 아니라 **"교체 창(window) 최소화 + 교체 중 503 명시"** 다(B11-S9).
5. **P3 — 인증은 vLLM `--api-key` 단독으로 쓰지 않는다.** 이 플래그는 `/v1`·`/v2`·`/inference`·`/cohere` 경로만 보호하고 `/invocations`·`/pause`·`/update_weights` 는 무인증으로 남는다(B11-S6). 앞단 리버스 프록시 화이트리스트가 필수다.
6. **P3 — 쿼터·감사는 게이트웨이(LiteLLM) 계층에 둔다.** 가상 키별 `max_budget`·`budget_duration`·TPM/RPM 과 요청 단위 spend 로그를 제공한다(B11-S11, B11-S12, B11-S13).
7. **P4 — 비용은 3계정(토큰·GPU시간·전력)으로 나눠 기록한다.** 토큰은 vLLM 카운터, GPU시간은 프로세스 가동 시간, 전력은 `power.draw` 적분 × 단가다(B11-S18, B11-S17, B11-S10).

## 근거

### P1. 서비스화 — Windows 서비스/NSSM, WSL2 systemd, 자동 재시작

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| NSSM 은 앱 종료 시 기본적으로 재시작한다 | 기본 동작 = Restart | B11-S2 | "Prior to version 2.2 nssm always did this and it is now the default behaviour" | 2026-11-27 |
| 종료 코드별로 다른 조치를 지정할 수 있다 | `AppExit\<code>` 레지스트리 | B11-S2 | "To specify a different action for particular exit codes" | 2026-11-27 |
| 종료 시 최대 4단계로 정상 종료를 시도한다 | Ctrl-C → WM_CLOSE → WM_QUIT → TerminateProcess | B11-S1 | "There are four stages which nssm can use to shut down the application" | 2026-11-27 |
| 단계 비활성화는 비트 합으로 지정한다 | 1/2/4/8 합 | B11-S1 | "set it to the sum of one or more of the numbers below" | 2026-11-27 |
| 서비스 설치·시작·중지 CLI 를 제공한다 | `nssm install/start/stop/restart` | B11-S3 | "nssm install <servicename> <program>" | 2026-11-27 |
| WSL systemd 는 `wsl.conf` 의 boot 절로 켠다 | `[boot] systemd=true` | B11-S4 | "Add these lines in the wsl.conf file" | 2026-11-27 |
| systemd 지원에는 최소 WSL 버전이 있다 | WSL ≥ 0.67.6 | B11-S4 | "Ensure that your WSL version is 0.67.6 or newer" | 2026-11-27 |
| systemd 초기화 대기 한도 기본값 | 10,000 ms | B11-S5 | "initTimeout … default 10000" | 2026-11-27 |
| 설정 변경 반영에는 종료 후 대기가 필요하다 | 약 8초 | B11-S5 | "This typically takes about 8 seconds" | 2026-11-27 |
| **systemd 서비스는 WSL 인스턴스를 살려두지 않는다** | 보장 없음 | B11-S4 | "systemd services will NOT keep your WSL instance alive" | 2026-11-27 |
| WSL 을 서비스로 감쌀 때 `wsl.exe` 를 대상으로 등록한다 | 실행 파일 1개 | B11-S16 | "Use NSSM … to wrap as a service" | 2026-11-27 |

**설계 함정 3개(위 근거에서 직접 따라온다).**

- WSL 은 "마지막 터미널이 닫히고 일정 시간이 지나면" 스스로 종료될 수 있다. 따라서 `wsl.exe` 를 NSSM 으로 감쌀 때 `sleep infinity` 같은 keep-alive 인자를 주지 않으면, 서비스가 RUNNING 인데 내부 엔진은 죽은 상태가 된다(B11-S16, B11-S4).
- NSSM 은 자식 프로세스 종료를 감지하지만, vLLM 이 살아있는데 CUDA OOM 으로 요청만 실패하는 상태는 정상 종료가 아니므로 재시작이 걸리지 않는다(B11-S2). → `/health` 를 30초 간격으로 호출하는 외부 워치독이 필요하다.
- WSL 설정 변경은 즉시 반영되지 않고 약 8초 뒤 인스턴스 재시작 시 적용된다(B11-S5). `wsl.conf` 를 고친 뒤 `wsl --shutdown` 없이 재시작을 기대하면 이전 설정으로 계속 돈다.

**서비스 유닛 골격(제안).** 값은 위 출처의 기본값을 그대로 쓰고, 나머지는 이 환경에 맞춘 제안이다.

경로: `/etc/systemd/system/vllm.service` (WSL 내부)

```ini
[Unit]
Description=vLLM OpenAI server
After=network-online.target
StartLimitIntervalSec=300
StartLimitBurst=3

[Service]
Type=simple
Environment=VLLM_API_KEY=...          # 앞단 프록시 뒤에서만 사용 (B11-S6)
ExecStart=/usr/local/bin/vllm serve <model> --port 8000 \
          --max-num-queued-reqs 32     # 초과 시 503 (B11-S9)
Restart=always
RestartSec=10
TimeoutStopSec=90

[Install]
WantedBy=multi-user.target
```

```bat
:: Windows 측 (관리자)
nssm install vllm "C:\Program Files\WSL\wsl.exe" -d Ubuntu -u root -e /bin/sh -lc "/usr/bin/systemctl start vllm; sleep infinity"
nssm set vllm AppExit Default Restart
nssm set vllm AppStopMethodSkip 0
nssm set vllm AppThrottle 5000
nssm set vllm Start SERVICE_AUTO_START
```

### P2. 모델 교체 — 콜드 스타트 시간, 무중단 교체

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| 8B 모델·1×L40S 콜드 스타트(launch→healthy) | 134 s | B11-S14 | "Launch to healthy \| 134 s \| 70 s \| 103 s \| 33 s" | 2026-11-27 |
| 같은 모델 재기동(가중치 페이지 캐시 적중) | 70 s (콜드 대비 −47.8%) | B11-S14 | "the page cache alone took Qwen3-8B from 134 s to 70 s" | 2026-11-27 |
| 커널 캐시까지 적중 | 33 s (콜드 대비 −75.4%) | B11-S14 | "Both … 33 s" | 2026-11-27 |
| 단계 분해(콜드): 부팅/가중치/컴파일/KV 프로파일/그래프 | 55 / 48 / 20 / 8.4 / 2.0 s | B11-S14 | "Boot: Python, processes, CUDA \| 55 s" | 2026-11-27 |
| 117B MoE 1대 로딩 실측 | 가중치 545.24 s, 65.97 GiB, 총 600.4 s | B11-S15 | "Loading weights took 545.24 seconds" | 2026-11-27 |
| sleep level 1 은 가중치를 CPU 로 옮기고 KV 를 버린다 | 1단계 | B11-S7 | "Level 1 sleep will offload the model weights and discard the KV cache" | 2026-11-27 |
| sleep 은 전체 재로딩보다 18~200배 빠르다 | 18–200× | B11-S8 | "Both levels are 18-200x faster than full reload" | 2026-11-27 |
| 3모드 총 소요(2모델 교대 시나리오) | 357.1 s / 112.6 s / 124.6 s | B11-S8 | "No Sleep \| 357.1s" | 2026-11-27 |
| level 1 wake 시간(소/대형 모델) | 0.26 s / 0.82 s | B11-S8 | "Wake Time (A/B) … 0.26s / 0.82s" | 2026-11-27 |
| level 2 wake 시간(소형 모델) | 0.85 s / 2.58 s (level 1 대비 약 3배) | B11-S8 | "Level 2 wake is ~3x slower than Level 1" | 2026-11-27 |
| sleep 모드 서버 기동에는 개발 모드 플래그가 필요하다 | `VLLM_SERVER_DEV_MODE=1` | B11-S7 | "you enable development endpoints, and these endpoints should not be exposed to users" | 2026-11-27 |

**교체 전략 3가지와 이 환경의 선택.**

| 전략 | 교체 창 | 메모리 요구 | 요구 사항 | 판정 |
|---|---|---|---|---|
| A. 풀 재시작(서비스 restart) | 콜드 스타트 전체 = 수십 초~수 분(B11-S14, B11-S15) | 1모델분 | 없음 | 최후 수단 |
| B. sleep level 1 → wake | wake 0.26~0.82 s + 라우팅 전환(B11-S8) | 모델 2개분 CPU RAM | CPU RAM 충분 | **2순위** |
| C. sleep level 2 → reload_weights | 0.85~2.58 s + 가중치 재적재(B11-S8) | CPU RAM 최소 | 디스크 가중치 유지 | **1순위(16GB 단일 GPU)** |

16GB 단일 GPU 에서는 두 모델이 동시에 VRAM 에 상주할 수 없으므로, 교체 시점에는 반드시 한쪽이 sleep 상태여야 한다(B11-S7). 이때 "무중단"은 성립하지 않는다. 대신 리버스 프록시 업스트림을 8001↔8002 로 바꾸는 동안 들어오는 요청은 503 으로 즉시 반환하고, 클라이언트가 재시도하도록 계약한다(B11-S9 의 503 의미와 동일한 패턴).

**교체 절차(제안, 7단계).**

1. 새 모델을 별도 포트(8002)에서 `--enable-sleep-mode` 로 기동하고 `/health` 대기.
2. 기동 완료 시간을 콜드 스타트로 기록(B11-S14 방식: launch→/health).
3. 프록시 업스트림을 8002 로 전환.
4. 구 모델(8001)에 `POST /sleep?level=2`(B11-S7).
5. 전환 후 첫 요청 TTFT 를 별도 기록(콜드 클럭·빈 캐시 영향 분리).
6. prefix cache 리셋 필요 여부 확인 — level 2 에서 wake 한 경우 `reset_prefix_cache` 가 필요하다(B11-S8).
7. 실패 시 롤백: 업스트림을 8001 로 되돌리고 `wake_up`.

### P3. 멀티유저 · 쿼터 — 인증, 사용량 제한, 감사 로그

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| `--api-key` 는 4개 경로 접두만 보호한다 | `/v1`, `/v2`, `/inference`, `/cohere` | B11-S6 | "only for endpoints under the `/v1`, `/v2`, `/inference`, and `/cohere` path prefixes" | 2026-11-27 |
| `/invocations` 는 같은 추론 기능을 무인증으로 노출한다 | 보호 0 | B11-S6 | "provides unauthenticated access to the same inference capabilities" | 2026-11-27 |
| 운영 제어 엔드포인트도 무인증이다 | `/pause`, `/update_weights` 등 | B11-S6 | "Operational control endpoints (only when "generate" task is supported)" | 2026-11-27 |
| 요청당 시퀀스 수 상한이 있다 | 기본 16,384, 권고 64~128 | B11-S6 | "VLLM_MAX_N_SEQUENCES environment variable (default: 16384)" | 2026-11-27 |
| 큐 상한 초과 시 503 으로 거절한다 | HTTP 503 | B11-S9 | "new requests are rejected with HTTP 503" | 2026-11-27 |
| 가상 키별 예산을 걸 수 있다 | `max_budget: 10` | B11-S12 | "After the key crosses it's `max_budget`, requests fail" | 2026-11-27 |
| 예산은 기간별로 리셋된다 | `budget_duration: "30d"` | B11-S12 | "Budget is reset at the end of specified duration" | 2026-11-27 |
| 다중 예산 창을 동시에 걸 수 있다 | 일 $10 + 월 $100 | B11-S12 | "capping a key at $10/day AND $100/month" | 2026-11-27 |
| **예산은 DB 없이는 강제되지 않는다(실패 시 열림)** | DB 필수 | B11-S12 | "none of them cap anything on a DB-less deployment" | 2026-11-27 |
| 요청 단위 감사 로그 테이블이 있다 | `LiteLLM_SpendLogs` | B11-S13 | "Records token usage, spend, and timing information" | 2026-11-27 |
| 로그 페이지 상한 | page_size 최대 1,000, total 10,000 상한 | B11-S13 | "`page_size` accepts up to 1000 rows per page" | 2026-11-27 |

**인증 계층 설계(제안).**

- **L1 네트워크**: vLLM 포트를 `127.0.0.1` 에만 바인딩. 외부는 리버스 프록시만 접근.
- **L2 프록시 화이트리스트**: `/v1/chat/completions` 등 필요한 경로만 허용, `/invocations`·`/pause`·`/update_weights`·`/collective_rpc` 는 404/403(B11-S6).
- **L3 키**: 사용자별 가상 키 발급 + `max_budget` + TPM/RPM(B11-S11, B11-S12).
- **L4 감사**: 요청별 spend 로그를 DB 에 적재하고 일 단위로 내보낸다(B11-S13).

주의: 예산 기능은 DB 가 없으면 조용히 통과한다(B11-S12). "쿼터를 걸었다"는 주장은 DB 연결 상태를 확인한 뒤에만 성립한다.

### P4. 비용 회계 — 토큰 · GPU시간 · 전력

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| 토큰 계정은 엔진 카운터에서 직접 얻는다 | `vllm:prompt_tokens`, `vllm:generation_tokens` | B11-S18 | "Number of generation tokens processed" | 2026-11-27 |
| 전력은 1초 평균 보드 전력으로 읽는다 | W, 1초 평균(Ampere 이후) | B11-S17 | "The average power draw for the entire board for the last second" | 2026-11-27 |
| 전력 상한은 min~max 사이에서만 설정된다 | min~max W | B11-S17 | "Value needs to be between Min and Max Power Limit" | 2026-11-27 |
| 미국 상업용 평균 전기요금(2025) | 13.41 ¢/kWh(본문 요약) · 13.37 ¢/kWh(Table 2.7) | B11-S10 | "commercial 13.41¢ per kWh" | 2026-11-27 |
| 미국 산업용 평균 전기요금(2025) | 8.62 ¢/kWh(본문 요약) · 8.51 ¢/kWh(Table 2.7) | B11-S10 | "industrial 8.62¢ per kWh" | 2026-11-27 |

전기요금 원문은 같은 해 값을 두 곳에서 조금 다르게 제시한다: 본문 요약은 상업 13.41 ¢/kWh·산업 8.62 ¢/kWh, 연간표(Table 2.7)는 상업 13.37 ¢/kWh·산업 8.51 ¢/kWh 이다(B11-S10). 차이는 각각 0.04 ¢/kWh·0.11 ¢/kWh 로 1% 미만이다. 회계에는 **표 값을 쓰고, 요약값과의 차이를 각주로 남긴다.**

**3계정 정의(제안).**

| 계정 | 단위 | 원천 | 집계 주기 |
|---|---|---|---|
| 토큰 | 입력/출력 토큰 수 | `vllm:prompt_tokens`, `vllm:generation_tokens`(B11-S18) | 1분 |
| GPU시간 | GPU·시간 | 프로세스 가동 구간 × GPU 수(1) | 1시간 |
| 전력 | kWh | `power.draw`(W) 1초 샘플 평균 × 가동시간(B11-S17) | 1시간 |

**계산식과 결과(입력값 → 출력값).** 단가 13.37 ¢/kWh, 이 PC 실측 상한 180 W, 유휴 17.17 W(실측 M1: `nvidia-smi --query-gpu` 출력의 `power.draw`=17.17, `power.limit`=180.00).

| 항목 | 식 | 입력 | 출력 |
|---|---|---|---|
| 하루 풀가동 전력 | 0.180 kW × 24 h | 180 W | 4.32 kWh → **$0.5776** |
| 하루 유휴 전력 | 0.01717 kW × 24 h | 17.17 W | 0.412 kWh → **$0.0551** |
| 8 h/일 × 30일 | 0.180 kW × 8 h × 30 | 180 W | 43.2 kWh → **$5.776** |
| GPU시간 단가(상업) | 0.180 kW × 0.1337 $/kWh | 180 W | **$0.024066/GPU·h** |
| GPU시간 단가(산업) | 0.180 kW × 0.0851 $/kWh | 180 W | **$0.015318/GPU·h** |
| GPU시간 단가(유휴) | 0.01717 kW × 0.1337 | 17.17 W | **$0.002296/GPU·h** |
| 출력 100만 토큰당 전력 | (1e6/382.89 s)/3600 × 0.180 kW | 382.89 tok/s | 0.7255 h → 0.1306 kWh → **$0.017459** |
| 8 h 부하 + 16 h 유휴 하루 | 0.180×8 + 0.01717×16 | 180/17.17 W | 1.7147 kWh → **$0.2293**, 유휴 비중 **16.0%** |

검산 명령(인라인, 파일 미생성):
```
python -c "pr=0.1337;pi=0.0851;pl=180.0;pd=17.17;print('a',round(pl/1000*24,3),round(pl/1000*24*pr,4));print('b',round(pd/1000*24,3),round(pd/1000*24*pr,4));print('c',round(pl/1000*8*30,2),round(pl/1000*8*30*pr,3));print('d',round(pl/1000*pr,6),round(pl/1000*pi,6));print('e',round(pd/1000*pr,6));print('f',round(1e6/382.89/3600,4),round(1e6/382.89/3600*pl/1000,4),round(1e6/382.89/3600*pl/1000*pr,6));print('g',round(0.18*8+0.01717*16,4),round((0.18*8+0.01717*16)*pr,4),round(0.01717*16/(0.18*8+0.01717*16)*100,1))"
```
출력:
```
a 4.32 0.5776
b 0.412 0.0551
c 43.2 5.776
d 0.024066 0.015318
e 0.002296
f 0.7255 0.1306 0.017459
g 1.7147 0.2293 16.0
```

해석: 이 카드의 전력비는 하루 8시간 가동 기준 월 $5.78 수준으로, 인건비·하드웨어 감가상각 대비 작다. 반면 **유휴 비중이 16.0%** 이므로 "필요할 때만 켜기"의 절감 효과는 월 $0.92(=0.0551×16.0%) 수준이다. 비용 최적화의 우선순위는 전력이 아니라 가동시간과 토큰 효율이다.

## 출처

| ID | URL | 유형 | 확인일 |
|---|---|---|---|
| B11-S1 | https://nssm.cc/usage | 공식문서 | 2026-11-27 |
| B11-S2 | https://nssm.cc/description | 공식문서 | 2026-11-27 |
| B11-S3 | https://nssm.cc/commands | 공식문서 | 2026-11-27 |
| B11-S4 | https://learn.microsoft.com/en-us/windows/wsl/systemd | 공식문서 | 2026-11-27 |
| B11-S5 | https://learn.microsoft.com/en-us/windows/wsl/wsl-config | 공식문서 | 2026-11-27 |
| B11-S6 | https://docs.vllm.ai/en/stable/usage/security/ | 공식문서 | 2026-11-27 |
| B11-S7 | https://docs.vllm.ai/en/stable/features/sleep_mode/ | 공식문서 | 2026-11-27 |
| B11-S8 | https://vllm.ai/blog/2025-10-26-sleep-mode | 블로그 | 2026-11-27 |
| B11-S9 | https://docs.vllm.ai/en/latest/cli/serve/ | 공식문서 | 2026-11-27 |
| B11-S10 | https://www.eia.gov/energyexplained/electricity/prices-and-factors-affecting-prices.php | 공식문서 | 2026-11-27 |
| B11-S11 | https://docs.litellm.ai/docs/proxy/virtual_keys | 공식문서 | 2026-11-27 |
| B11-S12 | https://docs.litellm.ai/docs/proxy/users | 공식문서 | 2026-11-27 |
| B11-S13 | https://docs.litellm.ai/docs/proxy/cost_tracking | 공식문서 | 2026-11-27 |
| B11-S14 | https://warmctl.io/blog/vllm-cold-start/ | 블로그 | 2026-11-27 |
| B11-S15 | https://blog.huikang.dev/2025/12/28/vllm-logs.html | 블로그 | 2026-11-27 |
| B11-S16 | https://github.com/microsoft/WSL/discussions/14261 | 코드저장소 | 2026-11-27 |
| B11-S17 | https://docs.nvidia.com/deploy/nvidia-smi/ | 공식문서 | 2026-11-27 |
| B11-S18 | https://docs.vllm.ai/en/stable/usage/metrics/ | 공식문서 | 2026-11-27 |
| B11-S19 | https://github.com/vllm-project/vllm/issues/58144 | 코드저장소 | 2026-11-27 |
| B11-S20 | https://github.com/microsoft/WSL/issues/13416 | 코드저장소 | 2026-11-27 |
| B11-S21 | https://docs.litellm.ai/docs/proxy/docker_quick_start | 공식문서 | 2026-11-27 |

## 대안 비교

서비스 호스팅 4안 비교(Windows 11 + 16GB GPU 전제):

| 대안 | 장점 | 단점 | 판정 |
|---|---|---|---|
| A. NSSM + wsl.exe + systemd | 자동 재시작 NSSM AppExit=Restart(B11-S2), 부팅 시 로그인 불필요(서비스 계정), vLLM 사용 가능(Linux), GPU WSL 패스스루, systemd 유닛 재사용 가능(B11-S4), 로그 NSSM I/O 리다이렉트(B11-S1) | WSL 생존 보장에 keep-alive 인자 필요(B11-S4) | **1순위** |
| B. Windows 작업 스케줄러 | 자동 재시작(작업 실패 시 재시도 설정), vLLM 사용 가능, GPU 동일, 로그 파일 리다이렉트 | 부팅 시 사용자 로그온 의존 위험, WSL 생존 취약, systemd 유닛 재사용 불가 | 2순위(간이) |
| C. Docker Desktop | 정책 기반 재시작(`restart: always`), 컨테이너가 유지, vLLM 가능, GPU WSL2 백엔드, `docker logs` | 사용자 세션 의존, systemd 유닛 재사용 불가 | 3순위(오버헤드) |
| D. 네이티브 llama.cpp + NSSM | NSSM 자동 재시작 동일, 부팅 시 로그인 불필요, GPU 네이티브, 로그 파일 | vLLM 불가(Windows 휠 없음), systemd 유닛 재사용 불가 | 대안 경로 |

모델 교체 4안 비교:

| 항목 | 풀 재시작 | sleep L1 | sleep L2 | 2모델 상주 |
|---|---|---|---|---|
| 교체 창 | 134 s(콜드, 8B/L40S)(B11-S14) | wake 0.26~0.82 s(B11-S8) | 0.85~2.58 s(B11-S8) | 0(즉시) |
| VRAM 요구 | 1모델 | 1모델 | 1모델 | 2모델(16GB에서 불가) |
| CPU RAM 요구 | 낮음 | 높음(가중치 백업) | 낮음 | 중간 |
| 구현 난이도 | 낮음 | 중간 | 중간+ | 높음 |
| 16GB 적합성 | 낮음 | 중간 | **높음** | 불가 |

## 반증

**반증 1 — "vLLM `--api-key` 를 걸면 인증이 된다"는 주장은 틀렸다.**
독립 재현 보고가 `--api-key SECRET-KEY-123` 상태에서 인증 헤더 없이 보낸 요청을 측정했다: `POST /v1/chat/completions` 는 401 인데 `POST /invocations` 는 같은 본문으로 "200, full completion" 을 반환한다(B11-S19). 보고서는 원인을 경로 접두 검사(`GUARDED_PREFIX`)로 지목하며 "The same requests are served when posted to `/invocations`, which dispatches to the same handlers and is not covered by the guard" 라고 적는다(B11-S19). 즉 키를 걸어도 포트에 도달 가능한 사용자는 무인증 추론을 할 수 있다. 이 반증이 P3 결정 5(프록시 화이트리스트 필수)의 직접 근거다.

**반증 2 — "systemd 유닛을 enable 하면 WSL 서비스가 항상 살아있다"는 주장도 틀렸다.**
WSL 2.6.1.0 에서 systemd 서비스가 active (running) 인 상태로 마지막 터미널을 닫으면 15~20초 뒤 인스턴스가 Stopped 로 바뀐다는 재현 보고가 있다: "the WSL2 VM instance shuts down approximately 15-20 seconds after the last terminal window is closed, even when a systemd service is in a stable active (running) state"(B11-S20). 즉 systemd `enable` 은 WSL 인스턴스 수명을 보장하지 않는다. 따라서 부팅 후 무인 운영을 기대하려면 `wsl.exe` 를 keep-alive 로 감싸는 층이 필요하다(B11-S16).

**반증 3 — "쿼터를 설정했으니 지출이 상한된다"는 주장은 조건부로만 참이다.**
LiteLLM 퀵스타트 문서는 DB 없는 실행을 별도 절로 두고 "Budgets are not enforced without a database" 라고 제목에 적은 뒤 "Without one, max_budget: 100 keeps serving requests past $100 with no request error or budget alert" 라고 명시한다(B11-S21). 즉 DB 연결이 없는 배포에서 예산 설정은 지출을 막지 않는다.

## 실측

이 PC에서 직접 실행한 값이다. 실행 명령과 출력 원문을 본문에 기록한다(파일 생성 없음, 부모 지시 #11).

**M1. GPU 상한·유휴 상태(비용 회계 입력값)**

명령:
```
"C:\Windows\System32\nvidia-smi.exe" --query-gpu=index,name,driver_version,memory.total,memory.used,memory.free,utilization.gpu,power.draw,power.limit,power.default_limit,power.min_limit,power.max_limit,temperature.gpu,clocks.sm,clocks.max.sm,pstate --format=csv,noheader,nounits
```
출력(2026-11-27, 유휴):
```
0, NVIDIA GeForce RTX 5060 Ti, 610.88, 16311, 1047, 15004, 8, 17.17, 180.00, 180.00, 150.00, 180.00, 31, 555, 3090, P8
```
회계에 쓰는 값:

- 상한 180.00 W, 최소 150.00 W → **전력 상한으로 만들 수 있는 최대 절감은 30 W = 16.7%**. 전력 기반 비용 최적화의 천장이 여기서 결정된다.
- 유휴 17.17 W = 상한의 9.54%. 24시간 상시 가동 시 유휴만으로 0.412 kWh/일(B11 P4 표).
- VRAM 여유 15,004 MiB(91.99%). 16GB 카드에서 두 모델 상주가 불가능하다는 P2 판단과 일치한다.

**M2. 1초 간격 6샘플(유휴) — 계측 안정성**

명령:
```
"C:\Windows\System32\nvidia-smi.exe" dmon -s pucm -d 1 -c 6
```
출력 요약(6행): pwr 17,17,16,17,17,16 W(평균 16.67 W, 범위 1 W), sm 7,6,8,8,6,6 %(평균 6.83%), pclk 547,547,570,585,495,532 MHz(평균 546 MHz, 범위 90 MHz), fb 1,047 MB 고정.

의미: 1초 샘플링에서 전력은 ±0.5 W 수준으로 안정적이지만 클럭은 ±90 MHz 흔들린다. **전력 적분에는 1초 샘플이 충분하고, 지연 측정에는 클럭 고정이 필요하다.**

**M3. 서비스 층 가용성 확인(파일 경로·존재만)**

| 확인 항목 | 결과 | 근거 |
|---|---|---|
| `nvidia-smi` 경로 | `C:\Windows\System32\nvidia-smi.exe` | `where nvidia-smi` 출력 |
| 드라이버 | 610.88 | M1 출력 3번째 필드 |
| 전력 상한 범위 | 150.00–180.00 W | M1 출력 `power.min_limit`, `power.max_limit` |

**미실시 고지:** NSSM 설치·서비스 등록·WSL systemd 유닛 기동·모델 교체·게이트웨이 쿼터는 이번 조사에서 실행하지 않았다. 따라서 P1·P2·P3 의 절차는 문서 근거 기반 설계이며, 이 환경에서의 실제 재시작 시간·교체 창·503 발생률은 측정값이 아니다(미해결 U1~U4).

## 미해결

- **U1. 이 PC에서의 실제 콜드 스타트·교체 창.** 이유: 서버를 기동하지 않았고 B11-S14·S15 의 수치는 다른 하드웨어(L40S, Kaggle GPU) 측정이다. 차단요인: 모델 가중치 준비와 WSL vLLM 설치 상태 확인이 선행되어야 한다. 해소방법: `t0=$(date +%s.%N); vllm serve ... &; until curl -sf localhost:8000/health; do sleep 0.2; done` 로 launch→healthy 를 3회 측정하고 중앙값을 기록한다(B11-S14 방식).
- **U2. NSSM 이 `wsl.exe` 를 감쌀 때의 재시작 신뢰성.** 이유: 문서상 NSSM 은 자식 프로세스 종료를 감지하지만(B11-S2), WSL 이 keep-alive 를 무시하고 종료되는 조건(절전 복귀, WSL 업데이트)을 이 환경에서 재현하지 않았다. 차단요인: 장시간 관측이 필요하다. 해소방법: 72시간 동안 30초 간격 `/health` 로그를 남기고 실패 구간 길이를 측정한다.
- **U3. sleep mode 의 16GB 실효성.** 이유: B11-S8 의 wake 시간(0.26~2.58 s)은 A100·소형 모델 기준이다. 16GB 카드에서 CPU RAM 백업(level 1)이 가능한 모델 크기 상한을 확인하지 않았다. 차단요인: 시스템 RAM 용량 미확인. 해소방법: `wmic ComputerSystem get TotalPhysicalMemory` 로 RAM 확인 후, level 1 이 가능한 최대 파라미터 크기를 계산한다.
- **U4. 게이트웨이 쿼터의 실제 강제 여부.** 이유: LiteLLM 예산은 DB 없으면 fail-open 이므로(B11-S12), DB 구성 여부가 결론을 바꾼다. 차단요인: Postgres 등 DB 구성이 이번 범위 밖이다. 해소방법: DB 연결 후 `max_budget` 초과 요청이 실제로 거절되는지 1건 재현한다.
- **U5. 전기요금 단가의 지역 의존성.** 이유: 회계에 미국 평균(13.37 ¢/kWh)을 썼다(B11-S10). 실제 청구서 단가가 다르면 P4 표 전체가 비례 이동한다. 차단요인: 실제 계약 단가 미확인. 해소방법: 청구서 단가를 입력값으로 하는 1행 계산으로 대체하고, 평균값은 기본값으로만 남긴다.

## 다음 검증

1. **NSSM 서비스 등록 후 재부팅 3회** — 합격 조건: 재부팅 후 30초 이내 `/health` 200 응답, 실패 시 자동 재시작 1회 발생이 이벤트 로그에 기록됨.
2. **모델 교체 창 측정(sleep L2)** — 합격 조건: 업스트림 전환~첫 정상 응답까지의 시간이 3회 측정으로 제시되고, 그 사이 503 응답 수가 집계됨.
3. **무인증 우회 재현** — 합격 조건: `--api-key` 설정 상태에서 `/invocations` 호출이 200 을 반환하는지 1건 확인(반증 1의 재현). 확인 후 프록시에서 403 이 되는지 검증.
4. **DB 연결 상태에서 예산 초과 거절 재현** — 합격 조건: `max_budget` 초과 시 응답 본문에 예산 초과 오류가 포함됨(B11-S12 형식).
5. **전력 적분 정확도 검증** — 합격 조건: 1시간 가동 동안 1초 샘플 평균 전력 × 1 h 로 계산한 kWh 와, 10분 단위 적분값의 차이가 5% 이내.


---

## CANON 대조 (2026-11-28)

대조 기준: `docs/CANON.md`(2026-11-28, 41행). 2026-11-27 선행 리서치이므로 본문 수치는 덮어쓰지 않고 차이만 병기한다.

| 지표 | 값·단위 [provenance] | 조건 | 출처 | CANON 대응 | 판정 |
|---|---|---|---|---|---|
| VRAM 총량/사용/가용 | 16,311 / 1,047 / 15,004 MiB [실측] | 유휴, 2026-11-27 | B11 M1 | CANON M-01 16,311 / 806 MiB | 사용량 차 241 MiB, 시점 차이 |
| 전력·비용 | 180 W → $0.0241/GPU·h, 8h/일 $5.78/월 [계산] | 단가 $0.1337/kWh | B11 §P4 | CANON 미등재 | 대조 불가 |
| 유휴 전력 | 17.17 W = 9.54% (6샘플 평균 16.67 W) [실측] | 드라이버 610.88 | B11 M2 | CANON 미등재 | 대조 불가 |

## 정정 이력

| 날짜 | 이전값 → 새값 | 근거 |
|---|---|---|
| 2026-11-28 | (절 없음) → `## CANON 대조`·`## 정정 이력` 추가. 본문 수치 변경 0건 | w07 CANON 대조 지시 |
| 2026-11-28 | VRAM 사용 1,047 MiB(당시) → 806 MiB(CANON M-01) 병기 | 스냅샷 시점 차이. 본문 미수정 |