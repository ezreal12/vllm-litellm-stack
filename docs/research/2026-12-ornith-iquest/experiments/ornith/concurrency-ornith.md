# Ornith-1.0-9B 5×15K 동시성 — w2 (2026-12-04)

- Task `w2`, run `run_inst_af82cb368efc40538611_66`
- 요구: 프롬프트 15,360 토큰 × 5 동시, 출력 1,024, TTFT p95/ITL/tok/s/free/preempt/KV 기록.
- **판정: BLOCKED.** 5×15K 5동시를 실제로 실행한 유효 run이 없다. 따라서 `5/5`, `TTFT p95`, `ITL`, `tok/s`, 부하 중 `free`, `preempt`, `queue`, 부하 중 `KV`는 **미확인**이다. 아래에는 왜 실행하지 못했는지, 그리고 기동 로그에서 확인된 KV 용량 상한만 기록한다.

---

## 1. 요구 지표별 상태

| 지표 | 값 | 상태 | 근거 |
|---|---|---|---|
| 5동시 성공 (5/5) | – | **미확인** | 5×15K run 없음 |
| TTFT p95 | – | **미확인** | 〃 |
| ITL p95 | – | **미확인** | 〃 |
| 스트림당 tok/s | – | **미확인** | 〃 |
| 전체 tok/s | – | **미확인** | 〃 |
| VRAM free (부하 중/종료 10s) | – | **미확인** | 부하 run 없음. 기동/healthy 시점 값만 있음 |
| preempt 횟수 | – | **미확인** | 부하 run 없음 |
| queue 대기 | – | **미확인** | 부하 run 없음 |
| KV 사용률 (`kv_cache_usage_perc`) | – | **미확인** | 부하 run 없음 |
| KV 할당 가능량 (기동 시) | **0.71 GiB** | 확인 | `raw/vllm-20064-healthy.log:57` |
| vLLM 자체 최대 동시성 (20,064토큰 요청 기준) | **1.00x** | 확인 | `raw/vllm-20064-healthy.log:60` |

> 표의 "미확인"은 추정으로 채우지 않는다. 이 문서 어디에도 TTFT/ITL/tok/s의 숫자 주장은 없다.

---

## 2. 왜 5×15K를 실행하지 못했나

### 2.1 요청 구성(32768/util 0.90)은 기동 거부

`--max-model-len 32768`은 모델 로드 전 KV 검사에서 거부됐다.

```
ValueError: To serve at least one request with the models's max seq len (32768),
(1.11 GiB KV cache is needed, which is larger than the available KV cache memory (0.72 GiB).
Based on the available memory, the estimated maximum model length is 20064.
```
`raw/vllm-startup-fail.log:83`

`20480`도 같은 검사에서 `0.73 GiB 필요 > 0.72 GiB 가용`으로 거부됐다 `raw/vllm-startup-20480.log:83`. vLLM이 계산한 이 구성의 최대치는 **20,064 토큰**이었다.

### 2.2 유일하게 healthy가 된 구성(20064/util 0.90)도 동시성 1.00x

20064 구성은 t=242s에 healthy가 됐다 `raw/health-poll-ornith.log`. 기동 로그:

```
Available KV cache memory: 0.71 GiB                                  # raw/vllm-20064-healthy.log:57
GPU KV cache size: 5,808 tokens                                      # raw/vllm-20064-healthy.log:59
Maximum concurrency for 20,064 tokens per request: 1.00x             # raw/vllm-20064-healthy.log:60
```

- vLLM의 스케줄링 기준 문장은 **"20,064토큰 요청 1개 = 1.00x"**다. 즉 20K 요청 하나가 KV 풀을 사실상 전부 쓴다.
- `GPU KV cache size: 5,808 tokens`와 `1.00x`의 산정 기준이 서로 맞지 않아 보이나(하이브리드 mamba page 회계), **스케줄러가 보고한 1.00x를 상한으로 취급**한다. 5,808의 회계 기준은 **미확인**이다.
- 20064 healthy 시점 `nvidia-smi`: used 13,463 MiB, free 2,588 MiB `raw/vllm-20064-healthy.log:112-113`. 이 free 2.59 GiB는 vLLM의 util 0.90 예산 밖이며 KV로 자동 전용되지 않는다(이유: vLLM 내부 activation/encoder 예약, 세부 **미확인**).

### 2.3 5×15K 필요량 (계산)

- 페이지 크기 528 토큰 `raw/vllm-20064-healthy.log:14`.
- 20,064토큰 = 38 pages (20,064 / 528 = 38).
- 5 × 15,360 = 76,800 토큰 = 145.45 pages.
- 145.45 / 38 = **3.83x**. 즉 5×15K를 동시 상주시키려면 현재 KV 풀의 약 **3.8배**가 필요하다 `계산`.
- 따라서 이 구성에서 5요청을 동시에 보내면 5개가 모두 resident가 되지 못하고 **대기(queue)** 한다. vLLM은 KV가 찰 때까지 admission을 미루므로, 뒤 요청의 TTFT는 앞 요청 완료 시간에 종속된다. 실제 TTFT는 **미확인**(run 없음).

### 2.4 지시 #275의 대체 구성도 기동 실패

`--max-model-len 16384 --kv-cache-dtype fp8 --gpu-memory-utilization 0.95` 1회 시도:

```
ValueError: Free memory on device cuda:0 (14.8/15.93 GiB) on startup is less than
desired GPU memory utilization (0.95, 15.13 GiB).
```
`raw/vllm-startup-16384-fp8kv.log:57`

- 실패 지점이 **모델 로드 이전 `request_memory`**이므로, `--kv-cache-dtype fp8`이 KV를 얼마나 늘렸을지는 **미확인**이다. 실험이 그 지점에 도달하지 못했다.
- 원인은 WDDM 데스크톱 점유다. GPU 총 15.93 GiB 중 기동 시 free가 14.8 GiB였고, util 0.95는 15.13 GiB를 요구했다.
- 지시 #275는 "health 실패 시 더 낮추지 말고 BLOCKED"였으므로 util을 0.90으로 되돌리는 재시도도 하지 않았다.

---

## 3. 측정을 위해 준비했으나 실행하지 않은 것

- 클라이언트: `.opencode/state/ornith-iquest-r2/w2/bench_ornith.py`
  - 모드: `smoke`(/v1/models, /tokenize, 1스트림), `tool`(tool_calls), `quality`(코드/JSON/추론), `perf`(1→5 동시 × 3회, TTFT/ITL/tok/s, nvidia-smi 1Hz, /metrics scrape).
  - 프롬프트는 `/tokenize`로 15,360 이하로 보정하고, 요청별 nonce로 prefix cache 공유를 배제하도록 작성했다.
- **실행하지 않았다.** 20064가 healthy였던 시점에 지시 #275가 도착해 16384/fp8 KV/0.95 구성으로 교체·1회 시도하라고 했고, 그 시도가 admission에서 실패한 뒤 추가 시도가 금지됐다.
- 따라서 위 클라이언트의 perf/tool/quality 출력 파일은 존재하지 않는다. `raw/perf-*`, `raw/tool-*`, `raw/quality-*`는 **미생성**이다.

---

## 4. 다음 run을 위한 unblock 조건 (실행 없이 제안만)

1. **가중치 축소(4-bit)**: 10.8 GiB 모델 로드를 줄여 KV에 더 배정. 공식 4-bit 체크포인트 유무 **미확인**. 이번 task 범위 밖.
2. **encoder cache 축소**: 기동 로그가 `Encoder cache ... budget of 16384 tokens`를 예약한다 `raw/vllm-20064-healthy.log:42`. 멀티모달 입력을 쓰지 않는 워크로드라면 이 예약을 줄이는 옵션이 있는지 확인 필요(옵션명/효과 **미확인**).
3. **util 상한 현실화**: 이 PC에서 util 0.95는 불가(2.4). 0.90이 사실상 상한이며, 그 예산에서 KV 0.71 GiB가 한계다.
4. **동시성 목표 하향**: 20064/util 0.90에서 실제 가능한 동시성은 1 전후로 추정되나 **미측정**. 1~2 동시 측정은 별도 승인 시 가능.
5. **prefix 공유**: 5요청이 같은 15K prefix를 공유하면 APC로 KV를 절감할 수 있으나, Qwen3.5 mamba align 모드의 prefix caching은 experimental 경고가 있다 `raw/vllm-20064-healthy.log:11-12`. 효과 **미확인**.

---

## 5. 원자료

| 파일 | 내용 |
|---|---|
| `raw/vllm-startup-fail.log:83` | 32768 KV 부족 ValueError |
| `raw/vllm-startup-20480.log:83` | 20480 KV 부족 ValueError |
| `raw/vllm-20064-healthy.log:14,42,57,59,60,112-114` | page 528, encoder budget, KV 0.71 GiB, 5,808, 1.00x, healthy nvidia-smi, /v1/models |
| `raw/vllm-startup-16384-fp8kv.log:12,57` | fp8 KV 선택 로그, util 0.95 admission 실패 |
| `raw/health-poll-ornith.log` | 20064 healthy t=242s 포함 전체 poll |
| `raw/before.txt` | 실험 전 vLLM 2개 동시 running 및 VRAM |
| `raw/restore-vllm.log` | 실험 종료 후 프로덕션 healthy |
