# B10 · 관측 · 평가 · SLA (16GB 단일 소비자 GPU · Windows)

작성일 2026-11-27 · 조사 범위: 16GB 단일 GPU에서 로컬 LLM/에이전트를 돌릴 때 "무엇을 재고, 어떤 도구로 재고, 어떤 수치를 합격으로 볼지"의 계약. 지표 정의(V1), 부하 하네스(V2), 에이전트 평가(V3), 재현 절차(V4), 판정표(V5), 회귀 감지(V6).

## 결정

1. **지표는 6개만 SLO로 승격한다.** TTFT, ITL(TPOT), 출력 tok/s, 큐 대기, KV/VRAM headroom, GPU util. 나머지는 진단용이다. 근거: vLLM이 이 6개를 `/metrics` 히스토그램/게이지로 직접 노출한다(B10-S2). TTFT와 ITL의 정의는 도구마다 달라 이름이 아니라 측정점으로 비교해야 한다(B10-S1, B10-S3).
2. **부하 하네스는 GuideLLM 을 1순위, `vllm bench serve` 를 2순위, Locust 를 3순위로 둔다.** GuideLLM 은 sweep·고정 시드·SLO(goodput) 기반 판정을 한 번에 낸다(B10-S5). vLLM 자체 문서도 프로덕션 서버 측정에는 GuideLLM 을 권한다(B10-S1).
3. **에이전트 수준은 4종을 역할별로 나눠 쓴다.** 도구 호출 정확도는 BFCL V4, 다중턴 정책 준수·일관성은 τ-bench(pass^k), 저장소 수정은 SWE-bench Lite(300건), 터미널 조작은 Terminal-Bench 2.0. 자체 태스크셋은 "이 PC에서 실제로 쓰는 20~30개"로 고정한다(B10-S6~S9).
4. **재현 절차는 워밍업 → 시드 고정 → 캐시 초기화 → 전력·클럭 고정 순서로 강제한다.** 워밍업을 빼거나 prefix cache 를 살려두면 처리량이 부풀려진다(B10-S1, B10-S5). 이 PC에서는 전력 상한 조정 폭이 150~180 W 로 30 W 뿐이라 "전력 고정"의 재현 기여가 작다(실측 M1).
5. **합격선은 조건표(V5)로 고정하고, 평균이 아니라 P95 와 goodput 으로 판정한다.** 평균 성공률 60%대 모델이 8회 반복에서는 25% 미만으로 떨어진다(B10-S6). 평균은 신뢰성 지표가 아니다.
6. **회귀 감지는 "같은 하네스·같은 데이터·같은 시드"로 3조건(모델/엔진/양자화) 중 하나만 바꿔 비교하는 자동 스크립트로 한다.** vLLM 벤치마크 자체가 기능 평가와 회귀 테스트를 목적으로 한다(B10-S1).

## 근거

### V1. 지표 수집 — TTFT / ITL / tok/s / 큐 대기 / VRAM headroom / GPU util

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| TTFT는 요청 전송부터 첫 스트리밍 출력까지다 | 정의(단위 ms) | B10-S1 | "the time from sending a request to receiving its first streamed output" | 2026-11-27 |
| TTFT에는 큐 대기·prefill·네트워크가 모두 포함된다 | 3개 성분 | B10-S3 | "TTFT generally includes request queuing time, prefill time, and network latency" | 2026-11-27 |
| ITL은 e2e에서 TTFT를 뺀 뒤 (출력토큰−1)로 나눈다 | `(e2e−TTFT)/(N−1)` | B10-S3 | "ITL = (e2e_latency - TTFT)/(Total_output_tokens - 1)" | 2026-11-27 |
| vLLM은 TTFT를 초 단위 히스토그램으로 노출한다 | `vllm:time_to_first_token_seconds` | B10-S2 | "Histogram of time to first token in seconds" | 2026-11-27 |
| vLLM은 큐 대기를 WAITING 페이즈 히스토그램으로 노출한다 | `vllm:request_queue_time_seconds` | B10-S2 | "Histogram of time spent in WAITING phase for request" | 2026-11-27 |
| vLLM은 KV 캐시 점유를 0~1 게이지로 노출한다 | `vllm:kv_cache_usage_perc` (1 = 100%) | B10-S2 | "KV-cache usage. 1 means 100 percent usage" | 2026-11-27 |
| 대기 중 요청 수를 게이지로 노출한다 | `vllm:num_requests_waiting` | B10-S2 | "Number of requests waiting to be processed" | 2026-11-27 |
| TTFT를 QoS로 직접 제한하는 서버 측 밸브가 있다 | `--max-num-queued-tokens` | B10-S11 | "This is a TTFT QoS mechanism" | 2026-11-27 |
| GPU util은 "커널이 실행 중이던 시간 비율"이다 | 1초 미만 샘플 구간 % | B10-S10 | "Percent of time over the past sample period during which one or more kernels was executing" | 2026-11-27 |
| `power.draw`는 1초 평균 보드 전력이다(Ampere 이후) | W, 1초 평균 | B10-S12 | "The average power draw for the entire board for the last second" | 2026-11-27 |

지표 해석에서 반드시 분리해야 하는 두 쌍:

- **KV 점유 ≠ VRAM 사용률.** `vllm:kv_cache_usage_perc` 는 기동 시 예약한 KV 블록 풀의 충만도이고, 실제 GPU 메모리 사용률이 아니다(B10-S13). VRAM headroom 은 반드시 `nvidia-smi` 쪽에서 읽는다(실측 M1).
- **시스템 tok/s ↑ 와 사용자 tok/s ↓ 는 동시에 일어난다.** 동시성이 올라가면 시스템 처리량은 포화까지 증가하지만 사용자당 처리량은 ITL 악화로 감소한다(B10-S4).

### V2. 부하 하네스 — vLLM bench / genai-perf / Locust / 자체 스크립트

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| vLLM 벤치 예시 출력(TTFT 평균/P99) | 71.54 ms / 79.49 ms | B10-S1 | "Mean TTFT (ms): 71.54" | 2026-11-27 |
| 같은 예시의 출력 처리량 | 382.89 tok/s (10 프롬프트·5.78 s) | B10-S1 | "Output token throughput (tok/s): 382.89" | 2026-11-27 |
| GenAI-Perf 예시(TTFT 평균/ITL 평균) | 11.70 ms / 1.46 ms | B10-S4 | "Time to first token (ms) │ 11.70" | 2026-11-27 |
| 같은 예시의 출력 처리량 | 635.61 tok/s | B10-S4 | "Output token throughput (per sec): 635.61" | 2026-11-27 |
| vLLM은 프로덕션 측정에 GuideLLM을 권고한다 | 권고 1건 | B10-S1 | "we recommend GuideLLM" | 2026-11-27 |
| GuideLLM 은 sweep 프로파일로 곡선을 만든다 | synchronous → throughput → 보간 | B10-S5 | "runs a `sweep` profile to find optimal performance points" | 2026-11-27 |
| GuideLLM 기본 시드는 고정이다 | `--seed kind=static,value=42` | B10-S5 | "By default it is a fixed value" | 2026-11-27 |
| Locust 은 초당 반복을 사용자 수 × wait_time 으로 만든다 | 5000 사용자 × 0.1 = 500 반복/s | B10-S8 | "wait_time = constant_throughput(0.1) and a user count of 5000" | 2026-11-27 |
| vLLM bench 는 도구별 지표명 불일치를 경고한다 | 지표명 비표준 | B10-S1 | "Metric terminology is not standardized across benchmarking tools" | 2026-11-27 |

**하네스별 실제 판정 대상이 다르다.** `vllm bench serve` 는 클라이언트 측 TTFT/ITL 을 재고(B10-S1), GenAI-Perf 는 Triton/NIM 계열 지표 표를 내며 ITL 에서 TTFT 를 제외한다(B10-S3, B10-S4). Locust 은 HTTP 사용자 흐름을 파이썬으로 기술하는 범용 부하 도구라 토큰 단위 지표를 직접 주지 않는다(B10-S8). 즉 "숫자 비교"는 같은 하네스 안에서만 성립한다.

### V3. 에이전트 수준 평가 — τ-bench / BFCL / SWE-bench Lite / Terminal-Bench / 자체 셋

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| τ-bench 는 pass^k(전 k회 모두 성공)를 신뢰성 지표로 제안한다 | k회 반복 | B10-S6 | "the chance that all $k$ i.i.d. task trials are successful" | 2026-11-27 |
| gpt-4o 함수호출 성공률(도메인 가중 평균) | 48.2% (retail 61.2%, airline 35.2%) | B10-S6 | "gpt-4o \| 61.2 \| 35.2 \| 48.2" | 2026-11-27 |
| 동일 모델의 8회 반복 일관성 | pass^8 < 25% (retail) | B10-S6 | "pass^8 < 25% in retail" | 2026-11-27 |
| Terminal-Bench 2.0 은 태스크당 최소 5회 시행을 요구한다 | k ≥ 5 | B10-S7 | "Each task must be evaluated with a minimum of five trials" | 2026-11-27 |
| Terminal-Bench 2.0 은 타임아웃·자원 상향을 금지한다 | `timeout_multiplier = 1.0` | B10-S7 | "submissions may not modify timeouts or resources" | 2026-11-27 |
| 2.0 리더보드 최상위 정확도 | 81.8% ± 1.7 (Claude Opus 4.6, ForgeCode) | B10-S7 | "81.8%± 1.7" | 2026-11-27 |
| SWE-bench Lite 규모 | 300 인스턴스 / 11 저장소 | B10-S9 | "The dataset collects 300 test Issue-Pull Request pairs from 11 popular Python" | 2026-11-27 |
| SWE-bench 하네스 Lite 평가 시간 | 약 30분(16코어·max_workers=12, cache=env) | B10-S14 | "16-core, max_workers=12 \| ~30 minutes" | 2026-11-27 |
| SWE-bench 하네스 최소 자원 | 저장소 120 GB, RAM 16 GB, CPU 8코어 | B10-S14 | "Storage: At least 120GB free space" | 2026-11-27 |
| BFCL V4 종합점수 가중치 | Agentic 40% + Multi-Turn 30% + Live 10% + Non-Live 10% + Hallucination 10% | B10-S15 | "Overall Score = (Agentic × 40%) + (Multi-Turn × 30%) + …" | 2026-11-27 |

**16GB 로컬 제약에서 그대로 못 쓰는 벤치가 있다.** SWE-bench Lite 는 Docker 이미지 계층 캐시에 최대 2,000 GB(`cache_level=instance`)를 쓰고 기본값에서도 120 GB 를 요구한다(B10-S14). 디스크가 빠듯하면 Lite 300건 전체보다 "자체 20~30건 + pass^3" 이 비용 대비 판별력이 높다. τ-bench 는 사용자 시뮬레이션에 LM을 쓰므로 로컬 모델을 에이전트와 심판에 동시에 쓰면 자기선호 편향이 섞인다(B10-S6).

### V4. 재현 절차 — 워밍업 / 시드 / 열 상태 / 전력 한계 고정

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| 같은 서버에 bench 를 반복하면 prefix cache 로 처리량이 부풀려진다 | 반복 실행 시 상승 | B10-S1 | "can reuse prompts left in the prefix cache and inflate throughput" | 2026-11-27 |
| vLLM 은 캐시 리셋 옵션을 제공한다 | `vllm bench sweep serve` | B10-S1 | "use `vllm bench sweep serve`, which resets server caches between runs" | 2026-11-27 |
| GuideLLM 도 콜드 캐시 비교를 위해 서버 재시작을 권한다 | 재시작 1회 | B10-S5 | "empty the server's cache between them, for example by restarting the server" | 2026-11-27 |
| GuideLLM 은 prefix cache 적중률을 함께 보고한다 | hit rate % | B10-S5 | "The prefix cache hit rate shows how much of each prompt the server had cached" | 2026-11-27 |
| 전력 상한은 최소/최대 사이에서만 설정 가능하다 | min~max W 범위 | B10-S12 | "Value needs to be between Min and Max Power Limit as reported by nvidia-smi" | 2026-11-27 |
| 설정값은 persistence mode 없이는 프로세스 종료 시 초기화된다 | `-pm 1` 필요 | B10-S16 | "Any settings below for clocks and power get reset between program runs" | 2026-11-27 |
| GenAI-Perf 는 워밍업·쿨다운 구간을 지표에서 제외한다 | 슬라이딩 윈도 | B10-S4 | "the “warming up” and “cooling down” requests are not included" | 2026-11-27 |

고정 순서(제안 절차, 8단계):

1. 엔진·모델·양자화·플래그를 `non-default args` 로그로 캡처한다(B10-S17: vLLM이 기동 시 비기본 인자를 출력).
2. `nvidia-smi -pm 1` 로 클럭·전력 설정을 고정한다(B10-S16).
3. 전력 상한을 카드의 min~max 안에서 하나로 고정한다. 이 PC는 150~180 W 이므로 150 W 또는 180 W 중 하나를 선택하고, 선택값을 기록한다(실측 M1).
4. 서버 기동 후 `/health` 가 응답할 때까지의 시간을 콜드 스타트로 따로 기록한다.
5. 워밍업 요청 N회(예: 동시성 1에서 20회)를 보내고 **지표 집계에서 제외**한다(B10-S4).
6. 본 측정 전 캐시를 비운다(서버 재시작 또는 스윕 모드)(B10-S1, B10-S5).
7. 동시성 1 → 8 → 16 → 32 로 올리며 각 단계 고정 시간(예: 60 s)·고정 시드로 반복한다(B10-S5).
8. 각 실행의 JSON/CSV 원본을 보관하고, 비교는 P95·goodput 으로 한다.

### V5. 합격선 판정표 — 조건별 PASS 기준

아래 수치는 외부 사실이 아니라 **이 보고서가 제안하는 판정선**이다. 그래서 모든 행의 PASS 기준에 `새 기준:` 표기를 붙이고, 그 값이 왜 그 값인지 한 줄 근거를 `근거` 열에 적었다. 지표의 정의와 측정점만 외부 문서에서 가져왔으므로 `출처ID` 열에 그 문서를 병기한다 — TTFT·ITL 의 측정점[B10-S3], KV·큐 지표의 노출 방식[B10-S2], TTFT QoS 밸브[B10-S11]. 절대 성능 보장이 아니라 "측정 조건을 명시한 상대 비교"용 기준선이다.

| 조건 | 지표 | PASS 기준 | 출처ID | 측정 조건 | 근거 |
|---|---|---|---|---|---|
| C1 대화형 단일 사용자 | TTFT P95 | ≤ 800 ms (새 기준: 제안) | B10-S3, B10-S11 | 프롬프트 512 토큰, 출력 256 토큰, 동시성 1, 워밍업 20회 제외 | TTFT 에 큐 대기·prefill 이 포함되므로(B10-S3) 1초 미만을 대화형 체감 상한으로 잡고, 서버 측 TTFT QoS 밸브가 존재하는 구간(B10-S11)에 맞춤 |
| C2 대화형 단일 사용자 | ITL P95 | ≤ 60 ms (≈ 16.7 tok/s 이상) (새 기준: 제안) | B10-S3, B10-S11 | C1과 동일 | `(e2e−TTFT)/(N−1)` 정의(B10-S3)로 계산할 때 60 ms 를 토큰 간격 상한으로 두는 값이며, C4 의 tpot:60 과 같은 값을 씀 |
| C3 배치 처리 | 출력 tok/s | ≥ 100 tok/s (새 기준: 제안) | B10-S1, B10-S4, B10-S5 | 동시성 8, 프롬프트 512, 출력 256, 60 s 고정 | 참고 예시가 382.89 tok/s(B10-S1)·635.61 tok/s(B10-S4)이므로 그 1/4~1/6 수준을 16GB 단일 GPU 의 하한으로 잡음 |
| C4 SLO 준수 | goodput | ≥ 95% (새 기준: 제안) | B10-S1, B10-S5 | `--goodput ttft:800 tpot:60` 상당, 동시성 8 | goodput 은 SLO 를 만족한 요청 비율이므로(B10-S1, B10-S5) C1·C2 임계를 그대로 SLO 로 넣고 실패 5% 를 허용 |
| C5 포화 한계 | goodput 급감점 | 처리량 증가율 < 5%인 첫 동시성 (새 기준: 제안) | B10-S5 | 동시성 1→32 스윕 | sweep 이 동시성 곡선의 무릎을 찾는 도구이므로(B10-S5) 증가율 5% 미만을 포화 판정선으로 정의 |
| C6 메모리 안전 | VRAM headroom | ≥ 1,024 MiB (새 기준: 제안) | B10-S12 | `memory.free`, 부하 종료 10 s 후 | 이 PC 유휴 headroom 이 15,004 MiB(실측 M1)이므로 1 GiB 를 남기는 것을 안전 하한으로 잡음 |
| C7 KV 포화 | `kv_cache_usage_perc` | ≤ 0.85 (새 기준: 제안) | B10-S2, B10-S13 | 부하 중 최대값 | 이 게이지는 1 = 100% 예약 KV 풀 충만도이므로(B10-S2) 0.85 초과를 선점유 위험 구간으로 봄 |
| C8 큐 지연 | 큐 대기 P95 | ≤ 200 ms (새 기준: 제안) | B10-S2 | 동시성 16, 60 s | 큐 대기는 WAITING 페이즈 히스토그램으로 직접 노출되므로(B10-S2) C1 TTFT 예산 800 ms 의 1/4 을 큐 몫으로 배정 |
| C9 안정성 | 오류율 | ≤ 1% (새 기준: 제안) | B10-S1, B10-S5 | 1,000 요청 이상 | PASS/FAIL 판정을 같은 하네스의 요청 결과 집계로 하므로(B10-S1, B10-S5) 1,000건 중 10건 실패를 허용 한도로 둠 |
| C10 GPU 활용 | util 평균 | ≥ 70% (포화 구간에서) (새 기준: 제안) | B10-S10 | `utilization.gpu`, 1 s 샘플 | util 은 "커널 실행 시간 비율"이므로(B10-S10) 70% 미만이면 병목이 GPU 밖에 있다는 신호로만 씀 |

판정 규칙: C1~C9 중 하나라도 미달이면 FAIL. C10 은 진단 지표이며 FAIL 사유가 아니다 — util 은 커널 실행 시간 비율일 뿐 사용자 경험을 단독으로 결정하지 않기 때문이다[B10-S10]. `출처ID` 가 비어 있는 행은 없으며, 모든 PASS 수치가 `새 기준:` 임을 표기로 드러냈다.

### V6. 회귀 감지 — 모델/엔진/양자화 변경 시 비교 자동화

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| vLLM 벤치마크는 회귀 테스트를 목적으로 한다 | 목적 1건 | B10-S1 | "as well as regression testing" | 2026-11-27 |
| 양자화는 정확도 평균을 거의 안 바꾸면서 출력을 바꾼다 | MMLU 변화 0~2%, flips 최대 13.62% | B10-S18 | "Accuracy is preserved within 1% for the majority of the quantization methods" | 2026-11-27 |
| 4bit 양자화는 수학 추론에서 더 크게 떨어진다 | Llama-3.1-8B MATH 47.2 → 41.8 (−5.4, −11.44%) | B10-S19 | "47.2 \| 41.8 \| 43.06" | 2026-11-27 |
| 소형 모델은 하락폭이 30%를 넘는다 | Llama-3.2-1B GPTQ −32.39% | B10-S19 | "smaller-scale models suffer a performance drop exceeding 30%" | 2026-11-27 |
| perplexity 만으로 압축 품질을 판정할 수 없다 | PPL 불변·생성 품질 저하 | B10-S18 | "perplexity alone is also inadequate" | 2026-11-27 |

회귀 파이프라인(제안):

- **트리거 3종**: 모델 파일 해시 변경, 엔진 버전 변경, 양자화 방식 변경.
- **게이트 2단**: (a) 성능 게이트 = V5 C1~C9, (b) 품질 게이트 = 자체 태스크셋 pass^3 + BFCL 소항목.
- **판정식**: `ΔTTFT_P95 > +15%` 또는 `Δpass^3 < −5%p` 이면 회귀. 두 값 모두 같은 시드·같은 워밍업 조건에서만 비교한다(B10-S1, B10-S5).
- **이유**: 양자화 교체는 평균 정확도를 1% 이내로 유지하면서도 토큰 선택을 7~14% 바꾼다(B10-S18). 따라서 성능 회귀만 보면 품질 회귀를 놓친다.

## 출처

| ID | URL | 유형 | 확인일 |
|---|---|---|---|
| B10-S1 | https://docs.vllm.ai/en/stable/benchmarking/cli/ | 공식문서 | 2026-11-27 |
| B10-S2 | https://docs.vllm.ai/en/stable/usage/metrics/ | 공식문서 | 2026-11-27 |
| B10-S3 | https://docs.nvidia.com/nim/benchmarking/llm/metrics | 공식문서 | 2026-11-27 |
| B10-S4 | https://docs.nvidia.com/deeplearning/triton-inference-server/user-guide/docs/perf_benchmark/genai-perf-README.html | 공식문서 | 2026-11-27 |
| B10-S5 | https://vllm-project.github.io/guidellm/main/getting-started/benchmark/ | 공식문서 | 2026-11-27 |
| B10-S6 | https://arxiv.org/abs/2406.12045 | 논문 | 2026-11-27 |
| B10-S7 | https://huggingface.co/datasets/harborframework/terminal-bench-2-leaderboard | 코드저장소 | 2026-11-27 |
| B10-S8 | https://docs.locust.io/en/latest/writing-a-locustfile.html | 공식문서 | 2026-11-27 |
| B10-S9 | https://huggingface.co/datasets/SWE-bench/SWE-bench_Lite | 코드저장소 | 2026-11-27 |
| B10-S10 | https://nvidia.custhelp.com/app/answers/detail/a_id/3751/~/useful-nvidia-smi-queries | 공식문서 | 2026-11-27 |
| B10-S11 | https://docs.vllm.ai/en/latest/cli/serve/ | 공식문서 | 2026-11-27 |
| B10-S12 | https://docs.nvidia.com/deploy/nvidia-smi/ | 공식문서 | 2026-11-27 |
| B10-S13 | https://www.elastic.co/observability-labs/blog/tune-vllm-prometheus-metrics-elastic | 블로그 | 2026-11-27 |
| B10-S14 | https://github.com/SWE-bench/SWE-bench/blob/main/docs/reference/harness.md | 코드저장소 | 2026-11-27 |
| B10-S15 | https://gorilla.cs.berkeley.edu/blogs/15_bfcl_v4_web_search.html | 공식문서 | 2026-11-27 |
| B10-S16 | https://enterprise-support.nvidia.com/s/article/Useful-nvidia-smi-Queries-2 | 공식문서 | 2026-11-27 |
| B10-S17 | https://infra.riteshsonawane.com/vllm/what-vllm-is/02-your-first-server/ | 블로그 | 2026-11-27 |
| B10-S18 | https://arxiv.org/html/2407.09141v1 | 논문 | 2026-11-27 |
| B10-S19 | https://arxiv.org/html/2501.03035v4 | 논문 | 2026-11-27 |
| B10-S20 | https://quantacloud.net/guides/nvidia-smi-commands | 블로그 | 2026-11-27 |

## 대안 비교

부하 하네스 4종 비교(측정 대상·재현성·비용 기준):

| 대안 | 장점 | 단점 | 판정 |
|---|---|---|---|
| vLLM `bench serve` | 1차 지표 TTFT·TPOT·ITL·e2e(B10-S1), 토큰 단위 지표 있음, `--goodput key:ms` SLO/goodput 판정(B10-S1), `--seed` 고정 시드(random 데이터셋 기본 0), `sweep serve` 런간 리셋으로 캐시 오염 방지(B10-S1), 설치 vLLM 설치에 포함, 16GB 단일 GPU 적합성 높음 | — | **기본 회귀 도구** |
| NVIDIA GenAI-Perf | 1차 지표 TTFT·ITL·요청지연·tok/s(B10-S4), 토큰 단위 지표 있음, 고정 시드 지원 | SLO/goodput 판정 없음(외부 계산), 캐시 오염 방지에 재시작 필요, 설치에 Triton/NIM 스택 필요, 16GB 단일 GPU 적합성 중간(스택 무거움) | 지표 교차검증용 |
| Locust | 요청 지연·RPS 측정(B10-S8), pip 1개 설치 | 토큰 단위 지표 없음(HTTP 단위), SLO/goodput 없음, 캐시 오염 방지에 재시작 필요, 16GB 단일 GPU 적합성 낮음(토큰 지표 없음) | 사용자 흐름 재현용 |
| 자체 asyncio 스크립트 | 설계 자유, 설치 0(직접 작성) | 토큰 지표·SLO/goodput·고정 시드·캐시 리셋을 직접 구현, 16GB 단일 GPU 적합성 중간(유지비용) | 특수 시나리오만 |

에이전트 평가 4종 비교:

| 벤치 | 측정 대상 | 규모 | 16GB 로컬 실행성 | 채점 방식 |
|---|---|---|---|---|
| τ-bench | 다중턴 정책 준수·일관성 | retail/airline 2도메인(B10-S6) | 가능(사용자 시뮬 LM 필요) | DB 최종 상태 비교(B10-S6) |
| BFCL V4 | 함수호출 정확도 | 5개 범주 가중(B10-S15) | 가능(웹검색 범주는 외부 의존) | AST/실행/정확일치(B10-S15) |
| SWE-bench Lite | 저장소 이슈 해결 | 300건(B10-S9) | 디스크 120 GB 필요(B10-S14) | FAIL_TO_PASS 테스트(B10-S9) |
| Terminal-Bench 2.0 | 터미널 조작 | 5회 이상 반복 의무(B10-S7) | Docker 기반, 가능 | 태스크별 검증기(B10-S7) |

## 반증

**반증 1 — "같은 서버에 벤치를 두 번 돌려 처리량을 비교하면 된다"는 주장은 틀렸다.**
vLLM 공식 문서는 같은 서버에 반복 실행하면 prefix cache 에 남은 프롬프트를 재사용해 처리량이 부풀려진다고 명시한다(B10-S1). GuideLLM 문서도 같은 이유로 콜드 캐시 비교를 위해서는 서버를 재시작하라고 한다(B10-S5). 따라서 "2회차가 1회차보다 빠르다"는 관측은 성능 향상의 증거가 될 수 없다. 이 반증은 V4 절차 6단계(캐시 초기화)를 필수로 만든다.

**반증 2 — "평균 성공률이면 에이전트 품질을 판정할 수 있다"는 주장도 틀렸다.**
τ-bench 는 gpt-4o 함수호출의 도메인 가중 평균이 48.2%인데, 같은 태스크를 8회 반복하면 retail 에서 pass^8 이 25% 미만으로 떨어진다고 보고한다(B10-S6). 평균 60%대에서 8회 일관성이 25% 미만이라는 것은, 평균값이 실제 사용에서의 재현성을 과대평가한다는 뜻이다. 이 반증은 V5 판정에서 평균 대신 pass^k 와 P95 를 쓰는 근거다.

**반증 3 — "정확도가 유지되면 양자화 교체는 안전하다"는 주장은 불충분하다.**
양자화 후 MMLU 정확도 변화는 대부분 0~2% 이내지만, 토큰 선택이 뒤집히는 비율(flips)은 기법에 따라 13.62%까지 나온다(B10-S18). 수학 추론에서는 Llama-3.1-8B 가 MATH 47.2 → 41.8 로 11.44% 떨어진다(B10-S19). 정확도 단일 지표로는 회귀를 놓친다.

## 실측

이 PC에서 직접 실행한 값이다. 실행 명령과 출력 원문을 그대로 적는다(출력 파일은 쓰지 않고 본문에 기록).

**M1. GPU 정적 상태 + 전력 상한 범위**

명령:
```
"C:\Windows\System32\nvidia-smi.exe" --query-gpu=index,name,driver_version,memory.total,memory.used,memory.free,utilization.gpu,power.draw,power.limit,power.default_limit,power.min_limit,power.max_limit,temperature.gpu,clocks.sm,clocks.max.sm,pstate --format=csv,noheader,nounits
```
출력(1회, 2026-11-27, 유휴 상태):
```
0, NVIDIA GeForce RTX 5060 Ti, 610.88, 16311, 1047, 15004, 8, 17.17, 180.00, 180.00, 150.00, 180.00, 31, 555, 3090, P8
```
읽은 값과 계산:

- VRAM 총량 16,311 MiB, 사용 1,047 MiB, 여유 15,004 MiB → **headroom 15,004/16,311 = 91.99%**, 사용률 1,047/16,311 = 6.42% (측정 조건: 유휴, 부하 없음).
- 전력 상한 min 150.00 W, max 180.00 W, 기본 180.00 W → **조정 가능 폭 30 W = 최대값의 16.7%**. 즉 이 카드에서 "전력 한계 고정"은 150 W 대 180 W 두 값 중 선택하는 이산적 실험이며, 세밀한 전력 스윕은 불가능하다.
- 유휴 전력 17.17 W = 상한의 9.54%.
- SM 클럭 555 MHz / 최대 3,090 MHz = 17.96% (P8 상태). 유휴에서는 클럭이 크게 낮으므로, 유휴 상태 TTFT 측정은 콜드 클럭 페널티를 포함한다.

**M2. 1초 간격 6샘플(유휴) — 전력·활용 변동**

명령:
```
"C:\Windows\System32\nvidia-smi.exe" dmon -s pucm -d 1 -c 6
```
출력(원문 헤더 2줄은 열 이름을 위해 인용한 것이고, 아래 데이터 6행이 수집값이다. 헤더 원문: `# gpu  pwr gtemp mtemp sm mem enc dec jpg ofa mclk pclk fb bar1 ccpm` / `# Idx  W  C  C  %  %  %  %  %  %  MHz  MHz  MB  MB  MB`):
```
    0     17     31      -      7     12      0      1      0      0    405    547   1047  16355      -
    0     17     31      -      6     12      0      1      0      0    405    547   1047  16355      -
    0     16     31      -      8     12      0      3      0      0    405    570   1047  16355      -
    0     17     31      -      8     11      0      2      0      0    405    585   1047  16355      -
    0     17     31      -      6     12      0      2      0      0    405    495   1047  16355      -
    0     16     31      -      6     12      0      2      0      0    405    532   1047  16355      -
```
계산:

- 전력 6샘플: 17, 17, 16, 17, 17, 16 W → 평균 16.67 W, 범위 1 W(측정 조건: 유휴, 1 s 간격, 6초 구간).
- SM 활용 6샘플: 7, 6, 8, 8, 6, 6 % → 평균 6.83%.
- pclk 6샘플: 547, 547, 570, 585, 495, 532 MHz → 평균 546 MHz, 범위 90 MHz. 유휴에서도 클럭이 ±90 MHz 흔들리므로, 클럭 고정 없이 측정하면 TTFT 변동에 이 노이즈가 섞인다.
- fb(프레임버퍼) 1,047 MB 고정 → M1 의 `memory.used` 1,047 MiB 와 일치(단위 표기만 MB/MiB 차이).
- bar1 16,355 MB 는 M1 의 총 VRAM 16,311 MiB 보다 큰 값으로 보고되었다. `dmon` 의 `-s m` 열은 "Frame buffer and BAR1 memory in use, in MB" 를 함께 보여주므로(B10-S20), 이 열은 BAR1 쪽 값이고 프레임버퍼(물리 VRAM) 사용량이 아니다. 따라서 headroom 계산에는 `fb`/`memory.used` 만 쓴다.

위 비율 계산은 다음 인라인 명령으로 검산했다(입력값 t=16311, u=1047, f=15004, 17.17/180, 555/3090, 샘플 배열 p/s/c):

```
python -c "t=16311;u=1047;f=15004;print('headroom_pct',round(f/t*100,2));print('used_pct',round(u/t*100,2));print('pw_pct',round(17.17/180*100,2));print('pw_span',180-150,round((180-150)/180*100,1));print('clk_pct',round(555/3090*100,2));p=[17,17,16,17,17,16];s=[7,6,8,8,6,6];c=[547,547,570,585,495,532];print('pw_mean',round(sum(p)/len(p),2));print('sm_mean',round(sum(s)/len(s),2));print('clk_mean',round(sum(c)/len(c),1),'clk_range',max(c)-min(c))"
```

출력:

```
headroom_pct 91.99
used_pct 6.42
pw_pct 9.54
pw_span 30 16.7
clk_pct 17.96
pw_mean 16.67
sm_mean 6.83
clk_mean 546.0 clk_range 90
```


**M3. 재현성 도구 가용성 확인**

명령:
```
"C:\Windows\System32\nvidia-smi.exe" --query-gpu=name,driver_version --format=csv,noheader
```
출력:
```
NVIDIA GeForce RTX 5060 Ti, 610.88
```
의미: 드라이버 610.88 고정 하에서만 위 수치가 재현된다. 드라이버·엔진 버전을 함께 기록하지 않은 측정은 회귀 비교에 쓸 수 없다.

**부하 측정 미실시 고지:** 이번 조사에서는 서빙 서버를 기동하지 않았으므로 TTFT/ITL/tok/s 부하 실측값은 없다. 위 M1·M2 는 "측정 환경의 상태"를 확정한 것이고, V5 판정선에 대한 실측 검증은 아직 없다(미해결 U1).

## 미해결

- **U1. 이 PC에서의 TTFT/ITL/tok/s 실측값 부재.** 이유: 이번 Task 범위는 조사·문서화이며 서빙 엔진 기동과 모델 로딩이 포함되지 않았다. 차단요인: 모델 가중치 준비와 엔진 설치 상태 확인이 선행되어야 한다. 해소방법: `vllm`(WSL2) 또는 `llama-server`(Windows) 기동 후 V4 8단계를 1회 수행하고, 결과 JSON 을 B10 개정판에 표로 붙인다.
- **U2. V5 판정선(C1~C10)의 타당성 미검증.** 이유: 판정선은 측정 조건을 명시한 제안값이며, 실제 사용자 체감과의 상관을 확인하지 않았다. 차단요인: 실제 사용 로그가 없다. 해소방법: 2주간 실제 요청의 TTFT/ITL 분포를 수집해 C1·C2 임계를 재설정한다.
- **U3. pass^k 측정의 독립성 가정.** 이유: τ-bench 는 pass^k 추정이 시행 간 독립을 가정하는데, 로컬 서버의 prefix cache 가 시행 간 상태를 공유하면 독립이 깨진다(B10-S1, B10-S6). 차단요인: 시행마다 캐시 리셋 여부를 통제하지 않았다. 해소방법: 시행 간 서버 재시작 유무를 두 조건으로 나눠 pass^k 를 각각 산출하고 차이를 기록한다.
- **U4. SWE-bench Lite 전체 실행 비용.** 이유: 기본 캐시에서도 120 GB 저장소가 필요하다(B10-S14). 이 PC의 여유 디스크를 확인하지 않았다. 차단요인: 디스크 용량 미확인. 해소방법: 여유 공간 확인 후 Lite 300건 대신 30건 부분집합 + `--instance_ids` 로 축소 실행.
- **U5. GPU util 과 실제 병목의 대응.** 이유: `utilization.gpu` 는 "커널이 실행 중이던 시간 비율"이라 메모리 대역폭 병목과 구분되지 않는다(B10-S10). 차단요인: DCGM 수준 지표가 이 환경에 없다. 해소방법: `nvidia-smi dmon` 의 `mem` 컬럼과 ITL 을 함께 기록해 상관을 확인한다.

## 다음 검증

1. **엔진 기동 후 V4 8단계 1회 실행** — 산출: `vllm bench serve --goodput ttft:800 tpot:60` 원본 출력과 JSON. 합격 조건: C1~C9 각 항목의 실측값이 채워짐.
2. **prefix cache 오염 재현 실험** — 같은 프롬프트셋으로 연속 2회 실행 후 처리량 차이를 기록. 합격 조건: 2회차 상승폭이 수치로 제시되고, 서버 재시작 후 3회차가 1회차와 ±5% 이내로 돌아옴.
3. **전력 상한 2조건 비교(150 W vs 180 W)** — 각 3회 반복. 합격 조건: 두 조건의 출력 tok/s 중앙값 차이와 ITL P95 차이가 수치로 제시됨.
4. **자체 태스크셋 20건 pass^3 산출** — 합격 조건: 태스크별 성공/실패 표와 pass^1·pass^3 값이 함께 기록됨.
5. **회귀 게이트 모의 실행** — 같은 모델의 BF16 대 4bit 를 같은 하네스로 비교. 합격 조건: `ΔTTFT_P95` 와 `Δpass^3` 두 축이 모두 계산되고, 품질 게이트만 FAIL 하는 사례가 최소 1건 확인됨.


---

## CANON 대조 (2026-11-28)

대조 기준: `docs/CANON.md`(2026-11-28, 41행). 2026-11-27 선행 리서치이므로 본문 수치는 덮어쓰지 않고 차이만 병기한다.

| 지표 | 값·단위 [provenance] | 조건 | 출처 | CANON 대응 | 판정 |
|---|---|---|---|---|---|
| VRAM headroom | 15,004 / 16,311 = 91.99% [계산] | 유휴, 2026-11-27 | B10 M1 | CANON M-01 총량 16,311 MiB 동일, 사용 806 MiB(2026-11-28) | 사용량 시점 차이 |
| 전력 상한/유휴 | 150~180 W(폭 30 W), 유휴 17.17 W [실측] | 드라이버 610.88, 6샘플 | B10 M1·M2 | CANON 미등재 | 대조 불가 |
| TTFT/처리량 예시 | 71.54 ms / 382.89 tok/s [인용] | vLLM bench 문서 예시 | B10 V2 | CANON L-02·TP-06은 이 PC 실측 | 우리 측정 아님 |

## 정정 이력

| 날짜 | 이전값 → 새값 | 근거 |
|---|---|---|
| 2026-11-28 | (절 없음) → `## CANON 대조`·`## 정정 이력` 추가. 본문 수치 변경 0건 | w07 CANON 대조 지시 |
| 2026-11-28 | 71.54 ms·382.89 tok/s를 '인용'으로 명시 | CANON 실측치와 혼동 방지. 본문 미수정 |