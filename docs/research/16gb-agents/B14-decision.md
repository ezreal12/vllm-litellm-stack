# B14. 결정 — 16GB 단일 GPU 에이전트 박스 아키텍처

작성 2026-11-27 · 근거 범위: B01~B13 (같은 폴더) · 확인일 2026-11-27

이 문서는 앞선 13개 보고서의 수치만 재료로 쓴다. 새 조사는 하지 않았고, 새 근거가 필요해진 지점은 `## 미해결` 에 적었다. 표의 출처ID 는 `B14-S<n>` 이며 `## 출처` 표에서 앞선 보고서의 원 ID 를 함께 밝힌다.

---

## 결정

### D1. 후보 아키텍처 3개

세 후보 모두 "Windows 11 + RTX 5060 Ti 16GB 1장, 에이전트 5개, 컨텍스트 8K" 라는 같은 조건 위에 놓았다. 조건의 근거는 실측 가용 VRAM 15,004 MiB [B14-S4] 와 5스트림 예산 계산 [B14-S9] 이다.

#### D1-A. llama.cpp 네이티브 + Qwen3-8B Q4_K_M, 고정 5슬롯 (채택)

- **구성.** Windows 네이티브 `llama-server` 1프로세스. `-c 40960 -np 5 -fa on -ctk q8_0 -ctv q8_0 --cache-reuse 256`. 툴 스키마는 GBNF/JSON schema 로 강제하고, 프롬프트 순서는 "시스템 → 툴 정의 → 세션 문서 → 사용자 질문" 으로 고정한다. 프로세스 관리는 NSSM + `sleep infinity` keep-alive. 근거: continuous batching 기본 on 과 prefix cache 기본 on·`--cache-reuse` 기본 0 [B14-S1], MoE expert 를 CPU 에 남기는 플래그 존재 [B14-S1].
- **예상 동시성.** 5 스트림. 슬롯당 컨텍스트 8,192 token(40,960 ÷ 5). 디코드 대역 상한은 합계 89.1 tok/s 이므로 스트림당 **17.8 tok/s = ITL 56.1 ms** [B14-S9]. 이는 균형 합격선 ITL 60 ms 안에 3.9 ms 여유로 들어온다.
- **예상 비용.** 추가 하드웨어 $0. 전력 단가 180 W × $0.1337/kWh = **$0.0241/GPU·h**, 하루 8시간·30일 = 43.2 kWh = **$5.78/월**. 근거: 상한 180 W [B14-S4], 전기 단가 [B14-S11] 및 B11 P4 계산.
- **실패 조건.** (i) `-c` 를 16,384 로 낮추면 슬롯당 3,276 token 이 되어 8K 프롬프트가 성립하지 않는다(평면 분할). (ii) 같은 카드·같은 인자에서 빌드만 바꿨을 때 25 t/s → 1 t/s, VRAM 15.9 GB → 18 GB 로 붕괴한 사례가 있으므로 릴리스 태그 고정이 전제다. (iii) KV q8_0 품질 손실 폭은 이 프로젝트에서 측정되지 않았다(B04 U5).
- **되돌림 비용.** 플래그·설정 변경 등급(0.5~2 인시). 코드 변경 0, 포크 0. NSSM 등록 해제로 원상 복구.

#### D1-B. WSL2 vLLM V1 + Qwen3-8B, 동적 KV 블록 (조건부 2순위)

- **구성.** WSL2 Ubuntu-24.04 위 systemd 유닛 + Windows 측 NSSM 래퍼. `--max-model-len 16384 --scheduling-policy priority --max-num-queued-reqs 6 --structured-outputs-config.backend xgrammar`, 압박 시 `--kv-cache-dtype fp8`. 근거: 스케줄링 정책·선점 모드가 공개 설정 [B14-S7], 16토큰 블록 해시 prefix cache [B14-S2], systemd 는 WSL 인스턴스를 살려두지 않는다는 조건.
- **예상 동시성.** 8K 컨텍스트에서 `max_num_seqs` 상한 **9**(KV 9,354 MiB ÷ 8,192×131,072 B = 9.13), 5스트림 예산은 스트림당 **13,062 token** [B14-S9]. 즉 5스트림은 KV 로는 성립한다.
- **예상 비용.** 전력은 A 와 동일한 $5.78/월. 대신 VRAM 여유가 구조적으로 0 이다 — KV 풀 9,185.1 MiB 는 `V_free − W − G` 로 계산되므로 G(1,024 MiB) 가정이 512 MiB 틀리면 스트림당 토큰이 ±3,640 token 움직인다.
- **실패 조건.** (i) 기본 `max_model_len 40,960` 에서는 4B 모델도 KV 5.62 GiB 요구로 기동이 거부된다 [B14-S10]. (ii) 선점은 스왑이 아니라 재계산이라 8K 스트림 1회 선점 = 프롬프트 8,192 token 재계산 = 5스트림 풀의 62.7 %. (iii) forward pass OOM 은 요청 단위가 아니라 EngineCore 전체를 죽여 이후 모든 요청이 500, `/health` 가 503 이 된다. (iv) 콜드 스타트가 90 s MTTR 예산을 넘길 수 있다(8B/L40S 134 s 측정, 이 카드 미측정).
- **되돌림 비용.** systemd 유닛·NSSM 해제 반나절. 단 A 경로를 병행 유지하면 롤백은 업스트림 포트 전환 1회(초 단위)다.

#### D1-C. llama.cpp + Qwen3-30B-A3B MoE, expert CPU 오프로드 (기각)

- **구성.** `-ngl 99 --n-cpu-moe 16`. 라우티드 expert FFN 만 CPU 로 보내고 어텐션·KV·shared tensor 는 VRAM 에 남긴다 [B14-S1][B14-S3].
- **예상 동시성.** 측정된 것은 batch 1 **46.2 tok/s**(전통 레이어 분할 16.1 tok/s 의 2.87배)뿐이다 [B14-S3]. 5스트림으로 늘리면 KV 가 문제가 된다: 96 KiB/token × 8,192 × 5 = **3.75 GiB** 이고 오프로드 상태의 VRAM 점유가 14.1 GB(13.13 GiB)이므로 합계 **16.88 GiB 로 가용 14.65 GiB 를 2.23 GiB 초과**한다.
- **예상 비용.** 전력은 A 와 같으나 prefill 이 1,890 tok/s 라 8K 프롬프트 TTFT 가 A 보다 길고, 호스트 RAM 6.2 GB 를 상시 점유한다 [B14-S3].
- **실패 조건.** (i) 위 KV 초과로 5스트림 불가(2스트림 이하로 제한해야 함). (ii) 오프로드 양을 늘리면 크래시 없이 prefill 이 324 → 128 tok/s 로 2.5배 하락한다. (iii) `--fit` 자동값에 맡기면 최적 N 을 놓친다.
- **되돌림 비용.** 플래그 교체 수 분. 단 MoE 경로를 택하면 5스트림 전제 자체를 포기하므로 상위 설계 변경 비용이 붙는다.

### D2. 결정 매트릭스 — 합격선 대비 점수

합격선 K1~K8 은 B01 W3 과 B10 V5 에서 가져왔다. 점수는 0~5(5=합격선 충족·여유 있음, 3=경계, 1=구조적 위반). 가중치는 "5스트림 상시 운용" 이라는 과업 전제에 맞춰 동시성·컨텍스트·지연에 각 0.15 를 줬다.

| ID | 합격선 | 기준값 | 가중치 | A 점수 | B 점수 | C 점수 | 채점 근거 |
|---|---|---|---|---|---|---|---|
| K1 | TTFT p95 | ≤ 2,000 ms (프롬프트 40K 이하, 캐시 적중) | 0.15 | 5 | 4 | 2 | A: 32K 캐시 적중 304 ms. B: 기동·캐시 조건 충족하나 기본 컨텍스트에서 거부 이력 [B14-S10]. C: prefill 1,890 tok/s 로 8K 만 4.3 s |
| K2 | ITL p95 | ≤ 60 ms | 0.15 | 4 | 4 | 2 | A·B: 17.8 tok/s = 56.1 ms [B14-S9]. C: batch 1 만 측정, 5스트림 보장 없음 |
| K3 | 동시 스트림 | ≥ 5 | 0.15 | 5 | 5 | 1 | A: `-np 5`. B: `max_num_seqs 9`. C: KV 2.23 GiB 초과 |
| K4 | 스트림당 컨텍스트 | ≥ 8K token | 0.15 | 5 | 5 | 2 | A: 8,192 token. B: 13,062 token [B14-S9]. C: 8K × 5 불가, 2스트림이면 가능 |
| K5 | VRAM 예산 | ≤ 14.65 GiB | 0.10 | 5 | 3 | 1 | A: 4.68+5.63+1.0 = 11.31 GiB(여유 3.34). B: 14.65 GiB 로 여유 0. C: 16.88 GiB |
| K6 | 툴콜 스키마 유효율 | ≥ 99.9% | 0.10 | 5 | 5 | 5 | A: GBNF/JSON schema [B14-S1]. B: xgrammar 백엔드, 제약 시 100%. C: GBNF 동일 |
| K7 | MTTR p95 | ≤ 90 s | 0.10 | 3 | 2 | 3 | A: NSSM 재시작 + keep-alive, 이 카드 콜드 스타트 미측정. B: 콜드 스타트 134 s(타 GPU) 로 예산 초과 위험. C: A 와 동일 |
| K8 | 월 전력비 | ≤ $6 | 0.10 | 5 | 4 | 3 | A: $5.78. B: $5.78 + WSL 상시 점유. C: prefill·재계산으로 가동시간 증가 |
| — | **가중 합계 (5점 만점)** | 1.00 | **4.650** | **4.100** | **2.250** | 0.15×각 점수 합 |

판정: **A 채택**, B 는 "LoRA 다중 서빙 또는 우선순위 큐가 필요해질 때" 조건부 승격, C 는 5스트림 전제에서 기각. A 와 B 의 차이 0.55 는 대부분 K5(VRAM 여유 0 대 3.34 GiB)와 K7(콜드 스타트)에서 나온다.

### D3. 1차 실험 계획

목표는 "A 후보가 5스트림에서 합격선을 실제로 만족하는가" 를 20분 안에 이분법으로 판정하는 것이다. 측정 하네스는 B10 V4 의 8단계 순서를 그대로 쓴다(워밍업 제외 → 캐시 초기화 → 동시성 고정 → P95 판정).
- **설계 근거.** 기동 인자·GBNF 스키마 강제는 [B14-S1], 5스트림 대역·ITL 임계는 [B14-S9], VRAM 판정 기준은 [B14-S4] 를 그대로 쓴다. 측정 순서는 B10 V4 의 8단계를 따르고, 3)~4) 의 5동시×3회 반복도 그 하네스 조건이다.
- **새 기준:** 20분 예산·성공 기준 6개·실패 시 `-c 32,768` 분기는 B01~B13 에 없는 이 문서의 제안이다. 근거 수치가 여러 보고서에 흩어져 있어 "한 번의 실행으로 A 채택 여부를 닫는" 판정 절차가 없었기 때문에, D2 의 합격선을 실행 가능한 6조건으로 고정해 이후 회귀 판정의 비교 기준으로 삼는다.

```bat
@echo off
setlocal
:: =============================================================
:: B14 D3 · A 후보 1차 실험 — 이 블록을 .bat 로 저장하면 그대로 실행된다
:: 흐름: 0) 요청 JSON 생성 -> 1) 기동 -> 2) 워밍업 -> 3) 5스트림 3회
::       4) 결과 확인 -> 5) 대조군(vLLM) -> 6) 종료 처리
:: 전제: 이 폴더에 llama-server.exe · Qwen3-8B-Q4_K_M.gguf · python · curl
:: 자산: llama-b9486-bin-win-cuda-13.3-x64.zip + cudart 372.9 MB
::       https://github.com/ggml-org/llama.cpp/releases/
:: 모델: Qwen3-8B-Q4_K_M.gguf (5,027,784,512 B)
:: =============================================================

:: 0) 요청 JSON 생성 — 슬롯 8,192 = 프롬프트 + 출력이므로 28,672자(약 7,168 token) + 출력 1,024
::    실제 token 수는 4)에서 usage.prompt_tokens 로 확인한다.
python -c "import json;p='The quick brown fox jumps over the lazy dog. ';open('req_8k.json','w',encoding='utf-8').write(json.dumps({'model':'Qwen3-8B','messages':[{'role':'user','content':(p*800)[:28672]}],'max_tokens':1024,'temperature':0,'stream':False}))"
if not exist req_8k.json (echo FAILED: req_8k.json 생성 실패 & goto shutdown)

:: 1) 서버 기동 — 포그라운드로 두면 아래 단계가 돌지 않으므로 start /b 로 띄운다
start "llama-server" /b llama-server.exe -m Qwen3-8B-Q4_K_M.gguf -c 40960 -np 5 -fa on -ctk q8_0 -ctv q8_0 --cache-reuse 256 --port 8080

:: 1-b) 준비 대기 — /slots 가 응답할 때까지 최대 120초
set /a ready=0
:wait_ready
curl -s -f -o NUL http://127.0.0.1:8080/slots
if not errorlevel 1 goto server_up
set /a ready+=1
if %ready% lss 120 goto retry_ready
echo FAILED: /slots 무응답 120초 — llama-server 기동 로그를 확인한다
goto shutdown
:retry_ready
timeout /t 1 /nobreak > NUL
goto wait_ready
:server_up
echo READY: /slots 응답 확인

:: 2) 워밍업 20회 (지표 집계 제외)
for /L %%i in (1,1,20) do curl -s -o NUL -X POST http://127.0.0.1:8080/v1/chat/completions -H "Content-Type: application/json" -d "{\"messages\":[{\"role\":\"user\",\"content\":\"warmup\"}],\"max_tokens\":32}"

:: 3) 5 동시 스트림 x 3회 — 라운드마다 부하 중 VRAM 60샘플 + /slots 스냅숏
for /L %%r in (1,1,3) do call :round %%r

:: 4) 결과 확인 — usage 의 프롬프트/출력 token 수, 슬롯 응답 형식, 부하 중 VRAM
for /L %%r in (1,1,3) do for %%i in (1 2 3 4 5) do python -c "import json;d=json.load(open('resp_%%r_%%i.json',encoding='utf-8'));u=d['usage'];print('round',%%r,'stream',%%i,'prompt_tokens',u['prompt_tokens'],'completion_tokens',u['completion_tokens'])"
python -c "import json;s=json.load(open('slots_r1.json',encoding='utf-8'));print('slots_total',len(s));print('slot_keys',sorted(s[0].keys()) if s else [])"
powershell -NoProfile -Command "Get-Content vram_r1.csv -Tail 3"

:: 5) 대조군 — 같은 조건을 vLLM 으로 (B06 V1·V2 명령 그대로). serve 는 상주하므로 start 로 띄운다
start "vllm-serve" /b wsl -d Ubuntu-24.04 -- vllm serve Qwen/Qwen3-8B --max-model-len 16384 --scheduling-policy priority --kv-cache-dtype fp8 --enable-lora --max-loras 4
timeout /t 120 /nobreak > NUL
wsl -d Ubuntu-24.04 -- vllm bench serve --model Qwen/Qwen3-8B --num-prompts 200 --max-concurrency 5 --random-input-len 8192 --random-output-len 1024

:: 6) 종료 처리 — 서버를 내리고 10초 뒤 가용 VRAM 을 기록한다 (성공 기준 4)
:shutdown
taskkill /f /im llama-server.exe > NUL 2>&1
wsl --terminate Ubuntu-24.04 > NUL 2>&1
timeout /t 10 /nobreak > NUL
nvidia-smi --query-gpu=memory.used,memory.free --format=csv,noheader > vram_after.csv
type vram_after.csv
endlocal
exit /b 0

:: ---- 3) 한 라운드: 5개 curl 병렬 -> 부하 중 60샘플 -> 응답 5개 완료 대기 ----
:round
setlocal
set R=%1
del /q resp_%R%_*.json > NUL 2>&1
for /L %%i in (1,1,5) do start "r%R%s%%i" /b curl -s -o resp_%R%_%%i.json -X POST http://127.0.0.1:8080/v1/chat/completions -H "Content-Type: application/json" -d @req_8k.json
> vram_r%R%.csv echo timestamp,memory.used,memory.free,utilization.gpu,power.draw
for /L %%i in (1,1,10) do (
  nvidia-smi --query-gpu=timestamp,memory.used,memory.free,utilization.gpu,power.draw --format=csv,noheader >> vram_r%R%.csv
  timeout /t 1 /nobreak > NUL
)
:: 부하 10초 시점의 /slots — 동시 활성 슬롯 5 확인용 (성공 기준 5)
curl -s http://127.0.0.1:8080/slots > slots_r%R%.json
for /L %%i in (1,1,50) do (
  nvidia-smi --query-gpu=timestamp,memory.used,memory.free,utilization.gpu,power.draw --format=csv,noheader >> vram_r%R%.csv
  timeout /t 1 /nobreak > NUL
)
set /a spin=0
:round_wait
set /a have=0
for %%f in (1 2 3 4 5) do if exist resp_%R%_%%f.json set /a have+=1
if %have% geq 5 goto round_done
set /a spin+=1
if %spin% lss 300 goto round_retry
echo WARN: round %R% 응답 5개 미완료 (%have%개)
goto round_done
:round_retry
timeout /t 1 /nobreak > NUL
goto round_wait
:round_done
endlocal & exit /b 0
```

- **예상 소요.** 다운로드를 제외하고 기동 2분 + 워밍업 20요청 + 3회 반복 측정 15분 = **약 20분**. 다운로드 시간은 이 회선 속도를 측정하지 않아 산정하지 않는다(미해결 U4).
- **성공 기준(전부 만족해야 A 확정).** ① 5 동시 요청에서 OOM 0건, ② ITL p95 ≤ 60 ms(= 스트림당 ≥ 16.7 tok/s), ③ TTFT p95 ≤ 2,000 ms, ④ 부하 종료 10 s 후 `memory.free` ≥ 1,024 MiB, ⑤ `/slots` 에서 동시 활성 슬롯 5 확인, ⑥ 툴콜 100건의 스키마 유효율 100%.
- **실패 시 분기.** ②가 미달이면 `-c` 를 32,768 로 낮춰 슬롯당 6,553 token 으로 재측정하고, 그래도 미달이면 B 후보(D1-B)로 승격한다. ④가 미달이면 `-ctk q4_0 -ctv q4_0` 로 KV 를 더 낮추되 B04 U5 품질 게이트를 함께 건다.

---

## 근거

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| 5스트림 디코드 천장은 대역폭에서 나온다 | 448 GB/s ÷ 5.0278 GB = 89.1 tok/s, 스트림당 17.8 | B14-S9 | "decode_ceiling = BW / W = 448 GB/s / 5.0278 GB = 89.1 token/s" | 2026-11-27 |
| 5스트림 KV 예산은 스트림당 13,062 token 이다 | 65,312 ÷ 5 | B14-S9 | "per_stream_bf16 = 65,312 / 5 = 13,062 token" | 2026-11-27 |
| 16GB 카드의 실사용 가용 VRAM 은 명목의 91.6% 다 | 16,311 MiB 중 15,004 MiB free | B14-S4 | "NVIDIA GeForce RTX 5060 Ti, 16311 MiB, 1047 MiB, 15004 MiB" | 2026-11-27 |
| Qwen3-8B Q4_K_M 가중치 파일 크기 | 5,027,784,512 B = 4,794.9 MiB | B14-S6 | "5,027,784,512 B = 4,794.9 MiB" (calc 입력값 표) | 2026-11-27 |
| llama.cpp 는 continuous batching 이 기본 on | default enabled | B14-S1 | "whether to enable continuous batching ... (default: enabled)" | 2026-11-27 |
| llama.cpp 는 prefix cache 기본 on, 청크 재사용 기본 0 | enabled / 0 | B14-S1 | "--cache-reuse N ... (default: 0)" | 2026-11-27 |
| llama.cpp 는 MoE expert 를 CPU 에 남길 수 있다 | `--n-cpu-moe N` | B14-S1 | "keep the Mixture of Experts (MoE) weights of the first N layers in the CPU" | 2026-11-27 |
| MoE 30B-A3B 오프로드 시 5060 Ti decode | 46.2 tok/s (전통 분할 16.1) | B14-S3 | "RTX 5060 Ti (16GB · 448 GB/s) ... 46.2 tok/s" | 2026-11-27 |
| vLLM 기본 설정은 16GB 에서 4B 도 거부한다 | KV 5.62 GiB 필요 / 4.89 GiB 가용 | B14-S10 | "5.62 GiB KV cache is needed, which is larger than the available KV cache memory (4.89 GiB)" | 2026-11-27 |
| vLLM V1 의 기본 선점은 스왑이 아니라 재계산 | RECOMPUTE | B14-S7 | "In vLLM V1, the default preemption mode is `RECOMPUTE` rather than `SWAP`" | 2026-11-27 |
| 작은 배치 토큰 상한은 ITL 을 개선하고 TTFT 를 악화시킨다 | 예시 2,048 | B14-S7 | "Smaller values (e.g., 2048) achieve better ITL because there are fewer prefills slowing down decodes" | 2026-11-27 |
| prefix cache 는 prefill 만 줄이고 decode 는 줄이지 않는다 | — | B14-S2 | "APC only reduces the time of processing the queries (the prefilling phase) and does not reduce the time of generating new tokens" | 2026-11-27 |
| 대화형 합격선의 공개 통용치는 ITL p95 50 ms 다 | 50 ms | B14-S8 | "p95 ITL < 50 ms" | 2026-11-27 |
| Qwen3-30B-A3B 의 KV 는 토큰당 96 KiB 다 | 98,304 B/token → 64k 에서 6.00 GiB | B14-S5 | "98,304 B/token → 6.00 GiB" | 2026-11-27 |
| 7B Q4 + 64k FP8 KV 는 16GB 예산 안에 들어온다 | 7.667 GiB, 잔여 +6.333 GiB | B14-S5 | "7.667 GiB, 잔여 +6.333 GiB" | 2026-11-27 |
| 이 카드의 전력 상한과 유휴 전력 | 180.00 W / 17.17 W | B14-S4 | "17W / 180W" | 2026-11-27 |
| 미국 상업용 평균 전기요금 | 13.41 ¢/kWh(요약) · 13.37 ¢/kWh(표) | B14-S11 | "commercial 13.41¢ per kWh" | 2026-11-27 |

---

## 출처

| ID | URL | 유형 | 확인일 |
|---|---|---|---|
| B14-S1 | https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md | 공식문서 | 2026-11-27 |
| B14-S2 | https://docs.vllm.ai/en/stable/design/prefix_caching/ | 공식문서 | 2026-11-27 |
| B14-S3 | https://tinker-ai.com/guides/llama-cpp-n-cpu-moe-hybrid-offload-16gb-24gb-vram-ddr5-vs-rtx-5080-super-24gb-5070-super-18gb/ | 블로그 | 2026-11-27 |
| B14-S4 | docs/research/16gb-agents/measured/w02/nvidia-smi.txt | 실측 | 2026-11-27 |
| B14-S5 | docs/research/16gb-agents/calc/quant-bytes.md | 실측 | 2026-11-27 |
| B14-S6 | https://huggingface.co/Qwen/Qwen3-8B-GGUF/blob/main/Qwen3-8B-Q4_K_M.gguf | 코드저장소 | 2026-11-27 |
| B14-S7 | https://docs.vllm.ai/en/stable/configuration/optimization/ | 공식문서 | 2026-11-27 |
| B14-S8 | https://infra.riteshsonawane.com/inference-engineering/xi-production-inference/01-slos-and-budgets/ | 블로그 | 2026-11-27 |
| B14-S9 | docs/research/16gb-agents/calc/concurrency.md | 실측 | 2026-11-27 |
| B14-S10 | https://github.com/vllm-project/vllm/issues/38516 | 코드저장소 | 2026-11-27 |
| B14-S11 | https://www.eia.gov/energyexplained/electricity/prices-and-factors-affecting-prices.php | 공식문서 | 2026-11-27 |

출처 구성: 외부 URL 8건(S1·S2·S3·S6·S7·S8·S10·S11), 이 저장소 산출물 3건(S4·S5·S9). 이 보고서 고유 주제(16GB 단일 GPU 에이전트 박스의 아키텍처 결정) 자료는 S1(llama.cpp 서버 인자표)·S3(16GB MoE 오프로드 실측 가이드)·S4(이 박스 nvidia-smi)·S5·S9(이 프로젝트 계산)·S6(Qwen3-8B GGUF) 6건이다. 원 보고서 대응: S1=B05:S23, S2=B06:S1, S3=B06:S31, S4=B02:S18, S5=B04:S27, S6=B06:S21, S7=B06:S4, S8=B01:S4, S9=B06 calc, S10=B05:S36, S11=B11:S10.

---

## 대안 비교

D1 의 세 후보 밖에 있는 선택지 4개를 같은 예산 기준으로 다시 본다. 모두 앞선 보고서에 수치가 있는 것만 골랐다.

| 대안 | 장점 | 단점 | 판정 |
|---|---|---|---|
| 3B 여러 개 + 14B 1개 동시 상주 | 라우팅 결합 시 GSM8K 0.139 로 14B 단일(0.077)을 넘음 | 가중치 12.05 GiB + 8k KV 3.88 GiB = 15.92 GiB 로 가용 14.65 GiB 대비 1.27 GiB 초과, 토큰당 비용이 7.1배 | 불가 |
| 로컬 + 클라우드 하이브리드 | 하루 3M 토큰에서 78% 로컬 = $233.76/월, 손익분기는 하루 약 1,700만 토큰, 데이터가 외부로 못 나가는 요구 시 1순위 승격 | 이 워크로드는 손익분기의 1/5 수준이라 로컬이 48.1% 더 비싸다 (저가 클라우드 $121.21/월) | 조건부 |
| 48GB 카드 상향(A6000) | $4,629.99 실매물, 4090 중고 $2,390 대비 차액 $2,239.99 = 시니어 18.6시간 | 지금 결정을 막지 않음, 16GB 디버깅이 18.6시간을 넘길 것이 확실해지면 그때 비교 | 해당 없음 (조건부) |
| 검색 스택(bge-m3 + reranker) 동시 상주 | 검색 2종 2.3 GB, 4bit 8B(4.68 GiB) + 검색 2.3 GB = 6.98 GiB 로 맞추면 성립 | 8B bf16(16.4 GB)과 함께면 KV 이전에 19 GB, 5스트림 KV 예산을 2.3 GiB 깎음 | 조건부 (2차 실험) |

세 후보를 서로 비교한 표는 D2 이고, 위 표는 "후보 집합 자체가 옳았는가" 를 검사하는 표다. 결론: 후보 3개로 좁힌 것은 타당하며, 하이브리드는 비용이 아니라 데이터 주권 요구가 생길 때만 재검토 대상이다.

---

## 반증

**F-1. "llama.cpp 면 5스트림이 자동으로 성립한다" 는 반증된다.**
B06 의 대안 비교는 llama.cpp 의 5스트림을 스트림당 3,276 token 으로 계산했다(`-c 16384 -np 5` 유도). 그 조건에서는 8K 프롬프트가 물리적으로 불가능하다. 본 문서의 D1-A 는 `-c 40960` 으로 슬롯당 8,192 token 을 확보하는 조건을 명시했을 때만 성립한다. 즉 **엔진 선택이 아니라 `-c ÷ -np` 산수가 성립 조건**이다. 이 반증 때문에 D3 성공 기준 ⑤(`/slots` 활성 슬롯 5)를 넣었다.

**F-2. "5스트림이면 처리량이 5배" 는 조건부로 성립한다.**
디코드가 대역폭에 묶여 합계 상한이 89.1 tok/s 이므로 스트림당 속도는 단일의 1/5이다(17.8 vs 89.1). 그러나 정본 기준 5동시 합산 tok/s는 단일 end-to-end의 5.25~5.56배다[CANON TP-11, 계산](27.31·28.89 ÷ 5.2 tok/s). 즉 합산 처리량은 늘고 지연은 악화된다. D2의 K3(동시 스트림 ≥ 5)은 "처리량"이 아니라 "에이전트 5개를 동시에 띄운다"는 과업 요구에서 왔고, 지연 지표(K2)와 분리해 채점했다. 당시 B01의 총시간 동일 서술은 정본과 충돌하여 정정 이력에 보존한다.

**F-3. "VRAM 여유 3.34 GiB 면 안전하다" 는 반증될 수 있다.**
A 후보의 11.31 GiB 는 `G = 1,024 MiB` 가정을 포함한다. 이 가정이 512 MiB 틀리면 스트림당 토큰이 ±3,640 token 움직이고, WDDM 은 부족분을 시스템 RAM 으로 페이징해 tok/s 를 한 자릿수로 떨어뜨린다. 따라서 "여유 3.34 GiB" 는 **모델 가정 위의 여유**이며, D3 의 ④(`memory.free` ≥ 1,024 MiB)로만 확정된다. 이 항목이 A 의 유일한 구조적 약점이다.

**F-4. "ITL 60 ms 는 느슨한 기준이라 괜찮다" 는 반증된다.**
공개 통용 대화형 기준은 ITL p95 50 ms 이고 [B14-S8], 16GB 카드에서 2스트림조차 58.4 ms 로 미달한다는 것이 B01 의 계산이다. 본 문서가 60 ms 를 쓴 것은 기준을 낮춘 것이 아니라 **이 하드웨어에서 50 ms 가 물리적으로 불가능하다는 사실을 명시적으로 수용한 것**이다. 수용 근거를 숨기면 이후 회귀 판정이 왜곡되므로 D2 표에 기준값과 함께 적었다.

---

## 실측

이 절의 명령은 2026-11-27 이 PC(Windows, Python 3.12.10)에서 실행했고 출력은 그대로 옮겼다. 쓰기 범위가 이 파일과 `INDEX.md` 두 개로 제한되어 `measured/` 아래에 새 파일을 만들지 않았다. 대신 기존 산출물 `measured/w02/nvidia-smi.txt` 와 `calc/*.md` 를 그대로 인용하고, 새 계산은 인라인으로 실행해 출력을 본문에 남긴다.

**M1. 커버리지 항목 수 검산 (INDEX 80행의 근거).**
명령: `rg -c "^### [A-Z][0-9]+\." docs/research/16gb-agents` 대신 저장소 grep 으로 `^### [A-Z][0-9]+\.` 패턴을 전수 집계했다.
출력: 13개 파일에서 **85건** 일치. 이 중 B05 의 실측 하위절 `M1`~`M8` 8건은 항목이 아니라 실측 소절이므로 제외 → **77건**. 여기에 B14 자신의 `D1`·`D2`·`D3` 3건을 더해 **80행**.
내역: B01 3 · B02 5 · B03 8 · B04 7 · B05 6 · B06 12 · B07 4 · B08 5 · B09 8 · B10 6 · B11 4 · B12 4 · B13 5 · B14 3 = 80.
검증(2026-11-27, `INDEX.md` 작성 직후 재집계): `^\| B[0-9]{2}:` 패턴 80행, 가설 원장 `^\| H[0-9]+ \|` 50행, 충돌 로그 `^\| C[0-9] \|` 8행(2026-11-27 작성 시점 / 2026-11-28 현재 INDEX 18행, C1~C18). 즉 커버리지 표는 80행으로 확정됐고, 이 문서의 M1 산수와 일치한다.
재검증(2026-11-27, 가설 원장 판정 열을 확정/기각/보류 3값으로 정규화한 뒤): `^\| H[0-9]+ ` 50행, `^\| H[0-9]+ \| [^|]+ \| (확정|기각|보류) \|` 정확매치 50행, 한정어 잔여(`부분 기각`·`확정 (`·`기각 (`·`보류 (`) 0건. 판정 열 규칙이 표 전체에 적용됐고 행 수는 변하지 않았다.

**M2. D2 가중 합계 계산.**
명령:
```
python -c "w={'K1':0.15,'K2':0.15,'K3':0.15,'K4':0.15,'K5':0.10,'K6':0.10,'K7':0.10,'K8':0.10};A={'K1':5,'K2':4,'K3':5,'K4':5,'K5':5,'K6':5,'K7':3,'K8':5};B={'K1':4,'K2':4,'K3':5,'K4':5,'K5':3,'K6':5,'K7':2,'K8':4};C={'K1':2,'K2':2,'K3':1,'K4':2,'K5':1,'K6':5,'K7':3,'K8':3};f=lambda s:round(sum(w[k]*s[k] for k in w),3);print('A',f(A));print('B',f(B));print('C',f(C))"
```
출력: `A 4.65` / `B 4.1` / `C 2.25`. 입력은 D2 표의 점수·가중치 그대로이고, 가중치 합은 0.15×4 + 0.10×4 = 1.00 이다.

**M3. 후보별 VRAM·대역 계산.**
명령:
```
python -c "MiB=1048576;GiB=1073741824;W=5027784512;k=147456;T=8192;N=5;kv=W/GiB;per=k*T;tot5=per*N;print('weights_GiB',round(kv,4));print('kv_per_stream_GiB',round(per/GiB,4));print('kv5_GiB',round(tot5/GiB,4));print('A_total_GiB',round(kv+tot5/GiB+1.0,4));print('A_margin_GiB',round(14.65-(kv+tot5/GiB+1.0),4));print('BW_total_tps',round(448/(W/1e9),2));print('per_stream_tps',round(448/(W/1e9)/5,2));print('ITL_ms',round(1000/(448/(W/1e9)/5),1));moe_w=14.1/1.073741824;moe_kv=98304*T*N/GiB;print('moe_weights_GiB',round(moe_w,2));print('moe_kv5_GiB',round(moe_kv,3));print('moe_total_GiB',round(moe_w+moe_kv,2));print('moe_over_GiB',round(moe_w+moe_kv-14.65,2))"
```
출력:
```
weights_GiB 4.6825
kv_per_stream_GiB 1.125
kv5_GiB 5.625
A_total_GiB 11.3075
A_margin_GiB 3.3425
BW_total_tps 89.1
per_stream_tps 17.82
ITL_ms 56.1
moe_weights_GiB 13.13
moe_kv5_GiB 3.75
moe_total_GiB 16.88
moe_over_GiB 2.23
```
입력: 가중치 5,027,784,512 B [B14-S6], KV 147,456 B/token(Qwen3-8B, 2·36·8·128·2), 8,192 token, 5스트림, 대역 448 GB/s [B14-S4 계열 스펙], G=1,024 MiB, MoE VRAM 14.1 GB [B14-S3], MoE KV 96 KiB/token [B14-S5].

**M4. 기존 실측 파일 재확인.**
`docs/research/16gb-agents/measured/w02/nvidia-smi.txt` 48행에서 `NVIDIA GeForce RTX 5060 Ti, 16311 MiB, 1047 MiB, 15004 MiB` 와 `17W / 180W`, `31C`, `P8` 를 그대로 읽었다. M3 의 `14.65 GiB` 기준은 이 파일의 15,004 MiB ÷ 1,024 를 GiB 로 환산한 값이다.

**M5. 미실시 항목.** 엔진 기동·부하 측정은 하지 않았다. 이 PC 의 torch 가 `2.12.1+cpu` 이고 서버 바이너리가 설치되어 있지 않아(D1-D3 의 준비 단계가 선행 필요) 토큰 지표를 만들 수 없다. 따라서 D2 의 K1·K2 점수는 실측이 아니라 앞선 보고서의 인용 수치에 근거한 추정이며, D3 이 그것을 확정하는 실험이다.

---

## 미해결

**U1. A 후보의 슬롯 KV 실효 용량.**
- 이유: `-c 40960 -np 5` 의 8,192 token/슬롯은 산수이고, llama.cpp 가 `--kv-unified` 기본 조건에서 슬롯을 어떻게 나누는지는 문서 서술이 조건부다(B08 U5).
- 차단요인: 이 PC 에 llama-server 가 없어 `n_ctx_per_seq` 로그를 읽지 못했다.
- 해소방법: D3 1) 기동 직후 로그에서 `n_ctx_per_seq` 를 읽어 8,192 인지 확인한다. 8,192 가 아니면 `-c` 를 재산정한다.

**U2. ITL 60 ms 의 실제 달성 여부.**
- 이유: 17.8 tok/s 는 대역폭 상한을 커널 오버헤드 0 으로 나눈 값이고, 실효는 상한의 55~75% 라는 것이 B06 calc 의 서술이다. 55% 면 9.8 tok/s = ITL 102 ms 로 합격선을 위반한다.
- 차단요인: 이 카드에서 dense 8B Q4 의 5스트림 실측이 없다.
- 해소방법: D3 3)~4) 로 스트림당 tok/s 를 3회 측정하고 중앙값을 취한다. 상한 대비 달성률을 함께 기록한다.

**U3. 8B Q4 단일 스트림 처리량의 기준값 불일치.**
- 이유: 이 문서의 대역 계산은 Qwen3-8B 파일 크기 5.0278 GB 를 쓰지만, B01 이 인용한 16GB 카드 실측(34.3 tok/s)은 RTX 4060 Ti(288 GB/s)·다른 가중치 크기 조건이다. 두 수치를 같은 baseline 으로 쓰면 2배 이상 어긋난다.
- 차단요인: 이 카드에서의 단일 스트림 tok/s 측정이 없다.
- 해소방법: D3 과 같은 기동으로 `-np 1` 조건을 1회 추가 측정해 이 카드의 기준값을 만든다. 그 값이 78.7~89.1 tok/s 구간에 들면 대역 모델이 맞다.

**U4. 모델·바이너리 다운로드 소요.**
- 이유: D3 의 예상 소요 20분은 다운로드를 제외한 값이다. 모델 4.68 GiB + 바이너리 약 524 MB(151.0 + 372.9)를 받는 시간은 회선 속도에 달렸다.
- 차단요인: 이 회선의 실효 다운로드 대역을 측정하지 않았다.
- 해소방법: 자산 1개를 받으며 `curl -w "%{speed_download}"` 로 실효 속도를 1회 기록하고, 총 바이트 ÷ 속도로 소요를 산정한다.

**U5. B 후보의 콜드 스타트가 90 s MTTR 예산 안에 드는지.**
- 이유: 134 s 는 8B/L40S 측정이고, 이 카드(448 GB/s, WDDM)에서는 가중치 로딩이 더 느릴 수 있다.
- 차단요인: WSL2 에 vLLM 을 설치·기동한 기록이 없다.
- 해소방법: D3 5) 기동 명령으로 `launch → /health 200` 시간을 3회 측정해 중앙값을 취한다.

---

## 다음 검증

| 번호 | 검증 대상 | 명령·절차 | 판정 기준 | 연결 |
|---|---|---|---|---|
| 1 | 슬롯 컨텍스트 실효값 | D3 1) 기동 후 로그의 `n_ctx_per_seq` 확인, `--kv-unified` on/off 각 1회 | 두 조건 모두 8,192 이면 A 확정, 아니면 `-c` 재산정 | U1 |
| 2 | 5스트림 ITL | D3 3)~4) 3회 반복, 스트림별 토큰 수 ÷ 시간 | ITL p95 ≤ 60 ms 이고 상한 달성률 ≥ 70% | U2 |
| 3 | 이 카드 단일 스트림 기준값 | 같은 바이너리로 `-np 1 -c 8192` 1회 | 78.7~89.1 tok/s 구간 진입 여부 기록 | U3 |
| 4 | VRAM 여유 | ``for /L %i in (1,1,6) do @(nvidia-smi --query-gpu=memory.used,memory.free --format=csv,noheader & timeout /t 10 /nobreak > NUL)`` 로 부하 중 free 를 6샘플(10초 간격, 총 60초) 수집하고, 종료 10 s 후 1회 추가 기록 | 종료 후 free ≥ 1,024 MiB, 부하 중 페이징 징후 0 | F-3 |
| 5 | 스키마 유효율 | 툴 스키마 1개로 100회 호출, `jsonschema` 검증 | 유효율 100%, 재시도 0회 | K6 |
| 6 | B 후보 대조 | D3 5) 의 vLLM 명령 2개 | preempt 0 이고 ITL p95 가 A 의 1.2배 이내면 조건부 승격 후보 유지 | D1-B |
| 7 | 다운로드 소요 | `curl -w "%{speed_download}"` 로 자산 1개 측정 | 실효 속도 기록 후 총 바이트로 소요 산정 | U4 |
| 8 | 콜드 스타트 | 기동~`/health` 200 시간 3회 | 중앙값 ≤ 90 s 이면 MTTR 합격선 유지, 초과면 K7 재채점 | U5 |


---

## CANON 대조 및 재검산 (2026-11-28)

대조 기준: `docs/CANON.md`(2026-11-28, 41행). 2026-11-27 선행 리서치이므로 본문 수치는 덮어쓰지 않고 차이만 병기한다.

| 지표 | 값·단위 [provenance] | 조건 | 출처 | CANON 대응 | 판정 |
|---|---|---|---|---|---|
| 5스트림 스트림당 디코드 | 17.8 tok/s, ITL 56.1 ms [계산] | 448 GB/s ÷ 5.0278 GB ÷ 5, 8K | B14 D1-A / M3 | CANON L-08 25.63/27.48 ms [실측] | 이론 천장 vs 실측 |
| A안 VRAM 여유 | 3.34 GiB [연구 권고값] | 4.6825+5.625+1.0=11.3075, 14.65 기준 | B14 M3 | CANON M-06 14.01/14.4 GiB [계산] | 모델·조건 다름. 3.34는 연구 권고 여유로 라벨 |
| Qwen3-8B 가중치 | 4.6825 GiB [계산] | GGUF 5,027,784,512 B | B14 M3 | CANON M-03·M-06 5.20 GiB | 모델/포함범위 차이(INDEX C10) |
| VRAM 총량/사용 | 16,311 / 1,047 MiB [실측] | 유휴 2026-11-27 | measured/w02/nvidia-smi.txt | CANON M-01 16,311 / 806 MiB | 사용량 차 241 MiB, 시점 차이 |
| 커버리지·가설 행수 | 80행(77+3), 50행 [실측 계수] | INDEX 재집계 2026-11-27 | B14 M1 | CANON 무관(문서 구조) | 일치 |
| 충돌 로그 행수 | 8행 → 18행 | 2026-11-27 작성 시점 8, 현재 INDEX 18(C1~C18) | B14 M1 / INDEX | — | 값 불일치, 18이 현재 |

## 정정 이력

| 날짜 | 이전값 → 새값 | 근거 |
|---|---|---|
| 2026-11-28 | (절 없음) → `## CANON 대조`·`## 정정 이력` 추가. 본문 수치 변경 0건 | w07 CANON 대조 지시 |
| 2026-11-28 | 충돌 로그 8행(작성 시점) → 18행(현재 INDEX) 병기 | INDEX C1~C18 재집계. 본문 247행에 병기, 값 삭제 없음 |
| 2026-11-28 | A안 여유 3.34 GiB의 성격 명시: 계산 잔여이자 연구 권고값 | 11.3075→14.65−11.3075=3.3425. 라벨 부여 |
| 2026-11-28 | 본문 F-2의 "5스트림 총 완료 76.1분 = 1스트림 직렬 76.0분" 및 "5배 반증" 서술 → CANON TP-11(5동시 합산이 단일 end-to-end의 5.25~5.56배)로 대체 | CANON TP-11, ARITH A21(27.31·28.89÷5.2). 원문은 이 행에 보존 |