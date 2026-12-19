# measured — 채택 후보 3개의 실측 적재·측정 (wave 3)

- 작성: 2026-11-30 (task a4, wave 3, run `run_inst_af82cb368efc40538611_37`)
- 입력(읽음): `ranking.md`(채택 C01·C04, 보류 C02), `gates.md`·`README.md`(게이트 5개 정의), `capacity.md`(VRAM 산술)
- 이 파일이 답하는 것: ranking 상위 후보를 **실제로 적재**하고 단일/5동시를 측정한 값, 게이트 5개 대조, 적재·측정 실패/이상 기록.
- 이 파일이 답하지 않는 것: 4bit 후 **품질**(별도 하네스), G1 phase2(게이트웨이 스택 대상, 아래 §5), 장시간 안정성.

## 0. 표기 규칙

| 표기 | 의미 |
|---|---|
| **실측** | 이 PC 에서 직접 실행한 값. 근거 = `.opencode/state/research/_m_*.txt`, `load-*.json` |
| **1차** | 모델 저장소 API(HuggingFace)가 반환한 값(크기·존재) |
| **미측정** | 이번 라운드에서 측정하지 않음 |
| **보조** | 판정 근거가 아닌 참고 열 |

> **G5 판정 규칙(고정)**: `README.md` 게이트 G5 는 정의상 **nvidia-smi `memory.free` ≥ 1024 MiB** 다. 이 기준을 바꾸지 않는다. `torch.cuda.mem_get_info` free 는 **보조 열**로만 병기하며 판정을 뒤집는 근거로 쓰지 않는다. 기준 변경은 사용자 결정 사항이다.

## 1. 실험 환경 (실측)

| 항목 | 값 | 표기 | 근거 |
|---|---|---|---|
| GPU | NVIDIA GeForce RTX 5060 Ti 16GB (16311 MiB) | 실측 | `nvidia-smi` |
| 디스크 C: 여유 | **680.02 GiB** | 실측 | `Get-PSDrive C` (2026-11-30) |
| OS/런타임 | Windows 11 + WSL2(Docker Desktop), WDDM | 실측 | 컨테이너 `nvidia-smi` |
| 서빙 이미지 | `vllm/vllm-openai:v0.11.0` | 실측 | `docker inspect` |
| 임시 포트 | 18010 → 컨테이너 8000 | 실측 | `docker run -p 18010:8000` |
| 캐시 볼륨 | `agentic-temp-models`(별도, 기존 `infra_vllm-models` 미사용) | 실측 | `docker run -v` |
| 기존 컨테이너 | `local-llm-vllm`(18000)·`local-llm-litellm`(14000)·`local-llm-prometheus`(19090) **미중지·미수정** | 실측 | `docker ps` |

### 1-1. GPU 메모리 계측기 불일치 (각주·판정 불변)

이 PC 는 `nvidia-smi memory.free` 와 실제 CUDA 할당가능 여유가 크게 다르다(WDDM 회계).

- idle 상태에서 `nvidia-smi` free=**350 MiB** 로 표시되었으나, 별도 컨테이너에서 **8 GiB·12 GiB 실데이터 fill 이 성공**했다(free 14862→6942→0 MiB). 즉 nvidia-smi free 는 실제 할당가능량을 **과소표기**한다.
- 따라서 G5 는 **정의대로 nvidia-smi free** 로 판정하되, `torch.cuda.mem_get_info` free 를 보조 열로 병기한다. 두 값이 갈리는 후보(C04)는 정의대로 **FAIL** 이다.

## 2. 후보 선택 (채택 상위 + 세 번째)

`ranking.md:74-75` 의 채택은 **C01·C04 2개**뿐이다. 부모 지시(#130)에 따라 세 번째는 **보류 상위 1개**를 택했다.

| 슬롯 | 후보 | ranking 판정 | 선택 이유 |
|---|---|---|---|
| 1 | C01 `Qwen/Qwen2.5-Coder-7B-Instruct-AWQ` | 채택(순위 1) | ranking 1위 채택 |
| 2 | C04 `TechxGenus/DeepSeek-Coder-V2-Lite-Instruct-AWQ` (base `deepseek-ai/DeepSeek-Coder-V2-Lite-Instruct`) | 채택(순위 2) | ranking 2위 채택. 공식은 bf16 전용(31GiB 초과)이라 4bit 커뮤니티 AWQ 사용 |
| 3 | C02 `Qwen/Qwen2.5-Coder-3B-Instruct-AWQ` | 보류(순위 3) | 채택이 2개뿐이라 **보류 최상위(순위 3)** 선택. 3B AWQ 로 16GB 예산에 여유가 커 단일·5동시 상한 측정에 적합 |

HF 저장소 존재·크기(1차, HuggingFace API `?blobs=true`, 2026-11-30, HTTP 200):

| 후보 | HF repo | 크기(GiB) | 비고 |
|---|---|---|---|
| C01 | Qwen/Qwen2.5-Coder-7B-Instruct-AWQ | 5.20 | 공식 AWQ |
| C04 | TechxGenus/DeepSeek-Coder-V2-Lite-Instruct-AWQ | 8.47 | 커뮤니티 AWQ(비공식) |
| C02 | Qwen/Qwen2.5-Coder-3B-Instruct-AWQ | 2.51 | 공식 AWQ |

## 3. 게이트 5개 대조표 (후보 × 5)

게이트 정의(`README.md:22-30`): G1 phase2 10/10 · G2 5동시 100% · G3 ITL p95 ≤50ms · G4 단일 TTFT p95 ≤800ms · G5 nvidia-smi free ≥1024MiB.

| 후보 | G1 phase2 | G2 5동시 | G3 ITL p95 | G4 단일 TTFT p95 | G5 VRAM free |
|---|---|---|---|---|---|
| **C01** 7B-AWQ | 미측정¹ | **PASS** (5/5) | **PASS** 18.13ms | **PASS** 220.21ms(5동시) / 326.65ms(단일) | **PASS** 3241MiB (메인 스택 util 0.90 **동시 실행** 조건²⁾) |
| **C04** V2-Lite-AWQ | 미측정¹ | **PASS** (5/5) | **PASS** 24.83ms | **PASS** 75.24ms(웜 단일) | **FAIL** 791MiB (<1024) |
| **C02** 3B-AWQ | 미측정¹ | **PASS** (5/5) | **PASS** 11.36ms | **PASS** 70.14ms(웜 단일) | **PASS** 6343MiB |

¹ **G1 미측정 사유**: `infra/scripts/phase2_check.py` 는 URL 을 `LITELLM_PORT(14000)`·`VLLM_PORT(18000)`·`PROM_PORT(19090)` 로 **하드코딩**한 게이트웨이-스택 종합 점검이며(소스 `:138-141`), 임시 적재 컨테이너(18010)를 대상으로 할 수 없다. 따라서 후보별 G1 은 미측정이며 추정으로 채우지 않는다.

**G4 측정 주의**: 게이트는 "웜 TTFT" 이므로 **warm 반복 측정값**을 쓴다. 적재 직후 첫 요청은 cudagraph capture·warmup 으로 수 초가 걸렸다(§4, cold 열). 판정에 쓰지 않는다.

**G5 주의(C04)**: util 0.68 로 서빙한 구성의 nvidia-smi free=791MiB. 보조 열 torch free=7297MiB. 정의(§0)상 **FAIL**. util 을 낮추면 free 는 올라가나, 이 라운드에서 재튜닝하지 않는다(5동시가 통과한 구성 그대로 측정).

²⁾ **C01 free 3241 MiB 의 조건**: 이 값은 메인 스택 `local-llm-vllm`(util 0.90)이 **실행 중인 상태에서 동시에 적재·측정**한 것이다(`load-c01.json:17` "기존 local-llm-vllm 공유 GPU"; §1 표의 기존 컨테이너 미중지·미수정). 메인 스택을 stop 한 단독 실행 조건에서 같은 모델·util 0.55 는 free **6017 MiB** 였다(`e1/verdict.md:38`·`:47`, 16-bit(auto→float16)·fp8 동일). 두 값의 차이는 동시 실행 여부·시점이며, 게이트 G5 임계(≥1024 MiB)와 판정(PASS)은 정의대로 유지한다.

## 4. 후보별 실측 수치

표기=실측. 모든 측정은 `infra/scripts/measure_5stream.py`(미수정) 로 `--base-url http://127.0.0.1:18010/v1` 연결.

### C01 — Qwen2.5-Coder-7B-Instruct-AWQ (util 0.55, max-model-len 32768)

| 항목 | 값 |
|---|---|
| 적재 성공/시간 | 성공 / **292 s** (다운로드 포함) |
| VRAM used / free (nvidia-smi) | 12810 / **3241 MiB** — 메인 스택(util 0.90)과 **동시 실행**한 값. 단독 실행 시 free **6017 MiB**²⁾ |
| 단일(웜, 512토큰/256출력) | TTFT **326.65ms**, ITL p50 15.65 / p95 16.74ms, tok/s(e2e) **53.55** |
| 단일(콜드 첫, 4096토큰) | TTFT 26767.14ms (warmup, 판정 미사용) |
| 5동시(1024토큰/128출력) | 성공 **5/5**, TTFT p95 220.21ms, ITL p95 18.13ms, 총 **259.69 tok/s** |

### C04 — TechxGenus/DeepSeek-Coder-V2-Lite-Instruct-AWQ (util 0.68, 32768)

| 항목 | 값 |
|---|---|
| 적재 성공/시간 | 성공 / **349 s** |
| VRAM used / free (nvidia-smi) | 15260 / **791 MiB** (G5 FAIL) |
| VRAM free/used (torch, 보조) | 7297 / 9014 MiB |
| 단일(웜 반복, 512/64) | TTFT 73.88 / 62.40 / **75.24ms**, ITL p95 23.58~26.53ms, tok/s(e2e) 56.72~58.33 |
| 단일(콜드 첫, 512/256) | TTFT 4638.45 / 4003.48ms (warmup, 판정 미사용) |
| 5동시(512/128) | 성공 **5/5**, TTFT p95 222.97ms, ITL p95 24.83ms, 총 **215.84 tok/s** |

### C02 — Qwen2.5-Coder-3B-Instruct-AWQ (util 0.40, 32768)

| 항목 | 값 |
|---|---|
| 적재 성공/시간 | 성공 / **177 s** |
| VRAM used / free (nvidia-smi) | 9708 / **6343 MiB** |
| VRAM free (torch, 보조) | 15158 MiB (기존 idle 값과 동일 — 계측기 불일치, 보조 열) |
| 단일(웜 반복, 512/64) | TTFT 55.15 / **70.14ms**, ITL p95 10.72~10.80ms, tok/s(e2e) 91.59~94.31 |
| 단일(콜드 첫, 512/64) | TTFT 24755.41ms (warmup, 판정 미사용) |
| 5동시(512/128) | 성공 **5/5**, TTFT p95 191.91ms, ITL p95 11.36ms, 총 **332.95 tok/s** |

## 5. 실패·이상 표

적재 실패는 **0건**(3/3 성공). 아래는 실패가 아니라 기록해 둘 이상·주의 항목이다.

| # | 후보 | 항목 | 내용 | 처리 |
|---|---|---|---|---|
| F1 | C04 | G5 게이트 | nvidia-smi free 791MiB < 1024 (util 0.68) | 정의상 **FAIL** 유지. torch 보조 7297MiB 병기 |
| F2 | C01 | 콜드 TTFT | 적재 직후 첫 요청(4096토큰) TTFT 26.8s | warmup 아티팩트. 웜 측정(326.65ms)으로 판정 |
| F3 | C04 | 콜드 TTFT | 적재 직후 첫 요청 4.6s/4.0s | warmup 아티팩트. 웜 반복 62~75ms 로 안정 |
| F4 | C02 | 콜드 TTFT | 적재 직후 첫 요청 24.8s | warmup 아티팩트. 웜 반복 55~70ms |
| F5 | 전체 | 계측기 불일치 | nvidia-smi free 와 torch free 가 수 GB 차이(WDDM) | G5 는 정의(nvidia-smi)로 판정, torch 보조 열 |

**다운로드 대기 45분 초과: 0건** (최장 349s). **디스크 5GiB 미만 중단: 미발생**(680 GiB 확보).

## 6. 미측정·미확인 (추정으로 채우지 않음)

| 항목 | 상태 |
|---|---|
| G1 phase2 (후보별) | 미측정 — 게이트웨이 스택(14000/18000/19090) 하드코딩, 18010 대상 불가 |
| 4bit 적재 후 품질(벤치) | 미확인 — 이 라운드는 적재·속도만 |
| 장시간(수 시간) 안정성·메모리 증가 | 미확인 |
| 32k(32768) 풀 문맥에서의 5동시 | 미측정 — 본 측정은 512~1024 토큰 프롬프트 |
| C04 커뮤니티 AWQ 의 원본 대비 품질 손실 | 미확인 — 비공식 체크포인트 |
| torch mem_get_info 의 후보별 신뢰도 | 미확인 — C02 에서 기존 idle 과 동일값(CUDA 가중치 미반영 의심) |

## 7. 재현 명령 (요지)

```
# 적재(예: C01). 캐시는 별도 볼륨, 포트 18010, 기존 스택 미접촉
docker run -d --name agentic-tmp-c01 --gpus all -p 18010:8000 \
  -v agentic-temp-models:/root/.cache/huggingface \
  --entrypoint vllm vllm/vllm-openai:v0.11.0 serve \
  Qwen/Qwen2.5-Coder-7B-Instruct-AWQ --served-model-name c01 \
  --max-model-len 32768 --gpu-memory-utilization 0.55 --host 0.0.0.0 --port 8000

# 단일/5동시 측정(스크립트 미수정, --base-url 로 임시 서버 지정)
python infra/scripts/measure_5stream.py --base-url http://127.0.0.1:18010/v1 \
  --model c01 --streams 1 --prompt-tokens 512 --max-tokens 256
python infra/scripts/measure_5stream.py --base-url http://127.0.0.1:18010/v1 \
  --model c01 --streams 5 --prompt-tokens 1024 --max-tokens 128
```

## 8. 산출물·근거 파일

- `.opencode/state/research/load-c01.json`, `load-c04.json`, `load-c02.json` — 후보별 기록
- `.opencode/state/research/_m_c01_warm.txt`, `_m_c01_5.txt`
- `.opencode/state/research/_m_c04_warm.txt`, `_m_c04_warm2.txt`, `_m_c04_5.txt`, `_m_c04_repeat.txt`
- `.opencode/state/research/_m_c02_repeat.txt`, `_m_c02_5.txt`

## 9. wave 7 — 설정 실험 E1·E2·E3·Q4·Q9 실측 (2026-12-01)

- 입력(읽음): `.opencode/state/agentic-r4/{e1,e2,e3,q4,q9}/` 원자료. 이 절은 그 값을 **옮긴 것**이며 새 측정·새 숫자는 없다.
- **게이트 임계는 낮추지 않았다.** G1~G5 정의는 `gates.md` 그대로다. 아래 표의 PASS/FAIL 은 그 임계로 판정한 결과다.
- 조건: 이미지 `vllm/vllm-openai:v0.11.0`, 모델 `Qwen/Qwen2.5-Coder-7B-Instruct-AWQ`(HF 볼륨 캐시), temp 컨테이너 `--gpus all`, API 키 없이 기동. temp 측정 동안 메인 스택은 stop, 종료 후 start.

**OOM 여부(1줄): E1·E2·E3·Q4·Q9 측정 세션에서 CUDA OOM 0건.** 단 C04 공식 bf16 체크포인트(29.261 GiB)는 단일 16 GiB GPU에서 OOM/stall(2회, `boot/c04.md`·`quality/compare.md` §4)이라 서빙 측정 불가였고, C04 커뮤니티 AWQ(8.47 GiB)만 wave 3에서 적재 성공했다(§4 C04).

### 9-1. E1 — KV 캐시 dtype **16-bit KV(auto→float16)** ↔ fp8 (`e1/verdict.md`; 라벨 정정 `e1/label-correction.md`)
- 조건 A 라벨: `--kv-cache-dtype` 미설정(`auto`)이고 엔진 `dtype=torch.float16` 이므로 KV 는 **16-bit** 다. "bf16" 은 조건 디렉터리 이름일 뿐이며, **실험변수는 KV dtype 16-bit vs fp8** 이다(`e1/label-correction.md`; 근거 `e1/bf16/vllm.log:11` `dtype=torch.float16`·`kv_cache_dtype=auto`). 측정 조건·수치·판정·게이트 임계는 불변.

| 항목 | 16-bit KV(auto→float16) | fp8 | 판정 |
|---|---|---|---|
| GPU KV cache size | 60,480 tokens | **120,976 tokens (2.00x)** | fp8 기동·서빙 성공 |
| G2 5동시 | 5/5 | 5/5 | **PASS** |
| G3 ITL p95 | 26.09/26.28/26.26 ms | 21.78/21.32/21.67 ms | **PASS** |
| G4 단일 TTFT p95 | 261.20/75.64/57.70 ms | 251.97/70.05/59.45 ms | **PASS** |
| G5 부하 후 free | 6017 MiB | 6017 MiB | PASS (단일변수 아님: 양쪽 util 0.55) |
| G1 phase2 | 측정 불가(메인 스택 stop) | 측정 불가(동일) | PASS 로 적지 않음 |

- 판정: **실험무효** — ① G1 이 temp 단일 컨테이너 조건에서 구조적으로 측정 불가, ② fp8 의 G5 회복 효과가 관측되지 않음(16-bit(auto→float16)·fp8 둘 다 free 6017). 긍정 데이터: KV 토큰 용량이 정확히 **2.00배**(60,480→120,976), G2·G3·G4 유지, ITL p95 약 4.5~5 ms 개선.
- 원자료: `e1/bf16/run-{1,2,3}.json`, `e1/fp8/run-{1,2,3}.json`, `e1/{bf16,fp8}/single-{1,2,3}.json`, `e1/{bf16,fp8}/vllm.log`, `e1/help.txt`(플래그 원문 `--kv-cache-dtype {auto,bfloat16,fp8,fp8_e4m3,fp8_e5m2,fp8_inc}`), `e1/restore-phase2.txt`(복구 후 10/10). `e1/bf16/*` 는 조건 디렉터리 이름이며 실제 KV dtype 은 16-bit(float16, `auto`)이다(`e1/label-correction.md`).

### 9-2. E2 — n-gram 추측 디코딩 off ↔ ngram (`e2/verdict.md`)

| 항목 | off | ngram | 판정 |
|---|---|---|---|
| 출력 동일성 (temp 0, sha256) | 136 tok / `b5266813…0c70` | 136 tok / `b5266813…0c70` | **PASS**(동일) |
| 300토큰 턴 tok/s 중앙값 | **56.00** | 51.85 | ngram 약 7.4% 느림 |
| 300토큰 환산 ms 중앙값 | **5357 ms** | 5786 ms | 둘 다 ≤8000 ms 이나 개선 없음 |
| ITL p95 (24k×5) | 26.27/26.27/26.35 ms | 26.64/26.77/26.63 ms | **PASS**(≤50) |
| G2 / G5 | 5/5 / 6021 MiB | 5/5 / 6075 MiB | **PASS** |

- 판정: **기각** — 출력 동일성·게이트는 유지했으나 300토큰 턴을 줄이지 못했다(tok/s 56.00→51.85, 환산 5357→5786 ms, 약 8% 악화). 단일 워크로드·조기종료 결과이며 코딩/에이전틱 반복 출력에서의 이득은 미측정.
- 원자료: `e2/off/*`, `e2/ngram/*`(run·turn·identity·flags), `e2/verdict.md`. ngram 설정 `{"method":"ngram","num_speculative_tokens":5}` 는 `vllm/config/speculative.py` 원문으로 확인.

### 9-3. E3 — chunked prefill default ↔ off (`e3/verdict.md`)

| 항목 | default | off | 판정 |
|---|---|---|---|
| 엔진 기동 config | `chunked_prefill_enabled=True` | **`chunked_prefill_enabled=True`** | off 변수 미적용 |
| 24k×5 TTFT p95 중앙값 | 5916.15 ms | 5883.50 ms | −0.55%(잡음) |
| G2 / G3 / G5 | 5/5 / 26.21 / 6017 | 5/5 / 26.18 / 6017 | **PASS** |

- 판정: **실험무효** — v0.11.0 V1 엔진은 `--no-enable-chunked-prefill` 를 받아도 `chunked_prefill_enabled=True` 로 기동한다(`e3/off/vllm-run{1,2,3}.log`). 단일변수가 실제로 성립하지 않아 −0.55% 차이는 변수 효과가 아니다.
- 원자료: `e3/default/*`, `e3/off/*`(run·warmup·vllm 로그, `*-nocache.*` 보존), `e3/verdict.md`.

### 9-4. Q4 — G5 원인 분리: 예약분 vs 누수 (`q4/g5-cause.md`)

| 시점 | used MiB | free MiB | 비고 |
|---|---|---|---|
| 부하 전 유휴(10초 간격 3회) | 15327 | 724 | 스택 healthy |
| 5×24k 부하 후 유휴(실측 Δ56.2s) | 15745 | **306** | `kv_cache_usage_perc=0.0` |
| 엔진 stop 후 10초 | 520 | **15531** | 엔진 정지 시 반환 |

- 판정: **원인 = 예약분(reservation), 누수 아님.** 부하 후 KV 게이지 0.0 인데도 free 306 MiB 인 것은 `GPU_MEM_UTIL 0.90`(≈14.7 GiB 예약)의 구조적 결과다. **G5 는 306 MiB < 1024 MiB 로 FAIL 유지.** 해석으로 PASS 로 바꾸지 않는다.
- 원자료: `q4/idle-3samples.json`, `q4/load-1.json`, `q4/after-load-snapshot.json`, `q4/stopped-free-10s.json`, `q4/restored-snapshot.json`, `q4/g5-cause.md`.

### 9-5. Q9 — 32k×5 실제 KV 사용률·preempt·큐 대기 (`q9/verdict.md`)

| 지표 | 실측(3회) | 임계 | 판정 |
|---|---|---|---|
| `kv_cache_usage_perc` 최대 | **0.9721** (round-3) | ≤0.85 | **FAIL** |
| preempt 건수 | **0** | (0 기대) | 0 |
| `request_queue_time` p95 | **105,000 ms** | ≤200 ms | **FAIL** |
| 5동시 성공 | 5/5 (3회 모두) | 100% | PASS(참고) |

- 판정: **FAIL** — 두 진단 지표가 임계를 크게 초과. 5개가 동시에 돌지 않고 직렬 admit(대기 최대 4, 큐 중앙값 ~25 s)되어 큐 p95 가 105 s 였다. preempt 는 0(직렬화로 동시 점유가 유지되지 않음). 스케줄러 내부 원인은 **미확인**.
- 모델 라벨 주의: 메인 스택 실제 가중치는 `Qwen/Qwen2.5-7B-Instruct-AWQ`(Instruct)다. C01(Coder)과 KV 기하(28 layer·4 KV head·head_dim 128)는 동일하나 가중치는 다르다 — "C01 실측"으로 표기하지 않는다.
- 원자료: `q9/round-{1,2,3}.json`, `q9/kv-usage.json`, `q9/round-N-vllm.log`, `q9/final-stack-health.txt`, `q9/verdict.md`.


## 정정 이력

| 날짜 | 내용 | 근거 |
|---|---|---|
| 2026-11-30 | 최초 작성 — 3후보 적재·측정, 게이트 5개 대조, 실패·이상 표 | task a4 (run_inst_af82cb368efc40538611_37) |
| 2026-11-30 | G5 기준을 정의(nvidia-smi free)로 통일, C04 FAIL 확정(torch 보조 열) | 부모 지시 #131 |
| 2026-12-01 | wave 7 설정 실험 E1·E2·E3·Q4·Q9 실측 요약과 원자료 경로, OOM 0건 기록 추가. 게이트 임계 변경 없음 | task w26 (run_inst_af82cb368efc40538611_40), `.opencode/state/agentic-r4/{e1,e2,e3,q4,q9}` |
| 2026-12-01 | C01 free 3241 MiB 에 **동시 실행 조건 주석** 추가 — 메인 스택(util 0.90)과 동시 실행한 값이며 단독 실행 시 6017 MiB. §3 표·각주·§4 C01 행에 병기. 기존 수치·게이트 임계 변경 없음 | task w31 (run_inst_af82cb368efc40538611_42), `.opencode/state/research/load-c01.json:17`, `.opencode/state/agentic-r4/e1/verdict.md:38`·`:47` |
| 2026-12-01 | E1 KV dtype 라벨 정정 — "bf16" → **16-bit KV(auto→float16)**. 실험변수는 KV dtype 16-bit vs fp8 임을 §9-1 각주에 명시. §3 각주 ²⁾ 의 라벨 동일 정정. 테이블 수치·판정·게이트 임계 변경 0건 | task w40 (run_inst_af82cb368efc40538611_46), `.opencode/state/agentic-r4/e1/{bf16,fp8}/vllm.log`, `e1/label-correction.md` |

## 10. wave 8 — 게이트·지연·KV 실측 (2026-12-01)

게이트 임계는 바꾸지 않았다. wave 8 태스크가 낸 실측만 옮긴다. 원자료는 `.opencode/state/agentic-r5/`.

| 항목 | 조건 | 실측 | 판정 | 원자료 |
|---|---|---|---|---|
| H1 게이트 | **7B-Instruct-AWQ(compose 기본)**, util 0.55, fp8 KV, priority, 5동시 24k(nominal 14,939 real) | G1 **10/10 exit 0**, G2 **5/5×3**, G4 p95 **81.46 ms**, G3 p95 **769.02/790.22/830.06 ms**, G5 **6232 MiB**, KV **120,976 tokens(2.00x)**, backend **Triton** | G1·G2·G4·G5 PASS, **G3 FAIL** | `h1/verdict.md:4,31-52`, `h1/raw/*` |
| M1 C04 util 사다리 | C04 AWQ, 32k, max-num-seqs 5 | KV **78,736/106,240/133,728 tokens**, 동시성 **2.40x/3.24x/4.08x**, `running` 최대 **3.0**, G4 p95 **214.4 ms**, G5 u77 **958 MiB** | 3동시 용량 성립, **G5 FAIL** | `m1/verdict.md:27-29,104-113` |
| M1 fp8 MLA | C04, `--kv-cache-dtype fp8` | `NotImplementedError: TritonMLA V1 with FP8 KV cache not yet supported`, PR #35833 `merged=False` | **기동 불가** | `m1/verdict.md:41-49` |
| M3 C14 KV 축소 | C14 AWQ, util 0.72 fp8 / 0.84 16bit | fp8 필요 **1.47 GiB** > 가용 **1.34 GiB**(실패), util 0.84 16bit 가용 **3.25 GiB** 로 31,970토큰 200 | 1×32k 성공, **3×32k 불가** | `m3/verdict.md:18-33,99-102` |
| M4 prefix/preempt | **7B-Instruct-AWQ(compose 기본)**, 30분+ 창 | 적중률 **99.48%**(32.82분), preempt **0**, spec on/off **0.826x** | 적중·preempt 성립, **spec 기각** | `m4/verdict.md:13-16` |
| M5 직렬 admit | base batch 2048(Q9 스택) vs 32768/65536 | 2048: 32k prefill **16 step** 직렬, 32768: KV **88,624(−46%)**·**2.70x**, 65536: 기동 불가 **2회** | batch 상향 **기각**, 2048 유지 | `m5/verdict.md:28-40` |
| M6 재양자화 | AWQ 재양자화·명확도 | **불가(환경)** — host torch CPU, 컨테이너 llmcompressor 부재, 7B bf16 KV −0.40, RAM 9.8 GiB, GPU free 883 MiB | 산출 0 | `m6/verdict.md` |

- **G5 vs 32k×3**: util 0.55 16bit 는 **1.85x**(60,480 tokens)로 G5 **PASS**(16bit 6017~6646 대역, fp8 6232). 3x 를 얻는 util 0.77(C04)은 G5 **958 FAIL**. 두 조건을 함께 만족하는 구성은 측정 범위에 없다.
- **G3**: H1 769~830 ms 는 임계 50 ms 의 15~17배다. **FAIL 로 남긴다.** 완화 없음.
- **주의**: H1 은 fp8 KV 조건이다. fp8 은 H2 에서 품질 붕괴로 기각됐으므로, H1 의 G1/G2/G4/G5 수치는 "fp8 채택 시의 게이트"가 아니라 "그 기동 조건의 게이트"다.

### 가치 5필드 (measured §10)
- **V1**: 32k×3 과 G5 는 util 0.55 16bit 에서 양립 불가로 확정. 운영은 util 0.55·16bit 유지.
- **V2**: G1 10/10, G2 5/5×3, G4 81.46 PASS, G5 6232 PASS, G3 769~830 FAIL, KV 120,976(2.00x). M1 G5 958 FAIL.
- **V3**: util 0.55·16bit 를 운영에 적용하고, 3x 가 필요하면 G5 예외를 승인한다.
- **V4**: H1 약 70분, M1 약 55~70분, M3 약 60~75분, M4 약 45분, M5 약 95분, M6 약 45분(각 태스크 V4). 얻은 것 — 게이트 5종·KV 사다리·직렬 admit 원인.
- **V5**: `h1/verdict.md:31-52` G1~G5, `m1/verdict.md:27-29` KV/동시성, `m3/verdict.md:18-33` 필요/가용, `m5/verdict.md:38-40` 2.70x.

### 정정 이력 (wave 8, 계속)

| 날짜 | 내용 | 근거 |
|---|---|---|
| 2026-12-01 | wave 8 반영 — H1 게이트 5종·M1 KV 사다리·M3 C14·M4 prefix·M5 직렬 admit·M6 불가 실측 요약 추가. G1~G5 임계 변경 0건, G3/G5 FAIL 유지 | task w09 (run_inst_af82cb368efc40538611_49), `.opencode/state/agentic-r5/{h1,m1,m3,m4,m5,m6}` |

## 11. wave 7 — P0-3 util 사다리 실측 (2026-12-01)

- 이 절은 `.opencode/state/agentic-r6/p03/` 원자료를 **옮긴 것**이며 새 측정·새 숫자는 없다.
- **게이트 임계는 바꾸지 않았다.** 32k×3 KV 요구치 98,304(=32,768×3)와 G5 free 1,024 MiB 그대로 판정하며, 미달은 FAIL 로 남긴다.
- 조건: `Qwen/Qwen2.5-Coder-7B-Instruct-AWQ`(C01), `vllm/vllm-openai:v0.11.0`, 16-bit KV(`--kv-cache-dtype` 미설정 → 엔진 `dtype=torch.float16`, `kv_cache_dtype=auto`), `--max-num-seqs 3`, `--max-model-len 32768`, `--max-num-batched-tokens 2048`, temp 컨테이너, 단일 GPU 직렬. 측정 전 메인 스택 stop, 후 start.
- 모델 전제: C01(Coder)이며 운영 베이스(Instruct)와 다르다. KV 기하(28 layer·4 KV head·head_dim 128)는 동일해 KV 토큰 비교는 유효하고 free MiB 는 가중치 차이만큼 편차가 있다(지시 #167).

### 11-1. 3지점 표 (실측)

| 지점 | util boot | seqs | KV dtype | GPU KV tokens | 32k 동시배수 | 3x 환산(98,304 대비) | free r1/r2/r3 (MiB) | 3동시 성공 |
|---|---|---|---|---|---|---|---|---|
| 0.60 | 0.60 | 3 | auto(fp16) | 75,392 | 2.30x | 76.7% (−22,912) | 5,321 / 5,321 / 5,321 | 3/3 ×3 |
| 0.65 | 0.65 | 3 | auto(fp16) | 90,304 | 2.76x | 91.9% (−8,000) | 4,481 / 4,481 / 4,481 | 3/3 ×3 |
| 0.70 | 0.70 | 3 | auto(fp16) | **105,232** | **3.21x** | **107.1% (+6,928)** | **3,697 / 3,697 / 3,697** | 3/3 ×3 |

- 세 지점 모두 `boot_valid=true`. 부하 프롬프트 실측 14,917 토큰(nominal 24,000), warmup 23,798.8 / 23,198.3 / 23,239.6 ms, boot 117.3 / 117.2 / 117.0 s. util 0.05당 KV 증가는 +14,912 / +14,928 토큰으로 거의 선형.

### 11-2. 판정 (임계 불변)

| 지점 | KV ≥ 98,304 | free ≥ 1,024 MiB | 동시충족 |
|---|---|---|---|
| 0.60 | FAIL (75,392) | PASS (5,321) | **FAIL** |
| 0.65 | FAIL (90,304) | PASS (4,481) | **FAIL** |
| 0.70 | PASS (105,232) | PASS (3,697) | **PASS** |

- **판정: 동시 충족 = 0.70 지점.** 0.70 은 KV 105,232 토큰(요구치의 107.1%)과 free 3,697 MiB(임계의 3.6배)를 함께 만족하고 3동시 부하 3회 전부 성공했다.
- **0.60·0.65 는 KV 미달로 FAIL 유지**(free 는 통과). 임계·판정식을 바꾸지 않았다.
- 범위 한정: 이번 측정은 **3동시**이며 G1(phase2)·G2(5동시)·G3(ITL)·G4(TTFT)는 이 조건에서 측정하지 않았다. 따라서 '게이트 5개 전체 통과'가 아니고, 대상은 P0-3 의 KV 용량·G5 두 축이다.

### 11-3. 원자료 경로

| 지점 | 디렉터리 | 파일 |
|---|---|---|
| 0.60 | `.opencode/state/agentic-r6/p03/0.60/` | boot.log, boot-check.json, kv-size.txt, g5-free-r1..r3.json, summary.json |
| 0.65 | `.opencode/state/agentic-r6/p03/0.65/` | 동일 |
| 0.70 | `.opencode/state/agentic-r6/p03/0.70/` | 동일 + provenance.json |

- 실행: `p03/logs/run.log`(w5), `p03/logs/run-070/run.log`(w6) · 원복: `p03/logs/restore.json`(w5), `p03/logs/run-070/final-verify.json`(w6, `all_ok: true`) · 비밀 스캔: `p03/logs/run-070/secret-scan.json`(`clean: true`).
- 독립검증: `python p03/tools/verify_verdict.py` → `PASS=true`(이번 라운드 재실행 확인).
- 한계: `g5-free-r*.json` 의 `kv_cache_usage_peak=0.0` 은 부하 종료 직후 스크레이프 값이므로 KV 사용률 게이트 판정에 쓰지 않는다. 0.70 `summary.json` 의 `task` 필드는 w5 라벨 상속(`provenance.json` 명시).

### 정정 이력 (wave 7, 계속)

| 날짜 | 내용 | 근거 |
|---|---|---|
| 2026-12-01 | wave 7 P0-3 util 사다리(0.60/0.65/0.70) 실측 요약 추가 — 0.60·0.65 KV 미달 FAIL, 0.70 KV·G5 동시 충족. G1~G5 임계 변경 0건, 모델 전제·원자료·한계 명시 | task w7 (run_inst_af82cb368efc40538611_50), `.opencode/state/agentic-r6/p03/{0.60,0.65,0.70,logs,verdict.md}`, `p03/tools/verify_verdict.py` |

## 12. wave 5 + k7 wave6 — P1 3건·E2E 가치 4항목 실측 (2026-12-02)

- 이 절은 `.opencode/state/agentic-r7/{p11,p12,p13,e2e/candidate}` + k7 추가분 `p13/rerun5`(5동시), `e2e/candidate2`(v2), `p11/off-rerun*`, `p12/measure-triton-rerun*` 원자료를 **통합 기록**한 것이며, 새 측정값은 해당 원자료에 있다.
- **게이트 임계는 바꾸지 않았다.** G1 10/10, G2 **5동시 100%**(3동시는 운영 목표 별도 행), G3 ≤50 ms, G4 ≤800 ms, G5 ≥1024 MiB 그대로 판정하며, 미달·불가는 FAIL 로 남긴다.

### 12-1. P1-1 — draft speculative A/B = FAIL (구조적 불가)

| arm | tokens | TTFT median | ITL p95 median | tok/s median | 판정 |
|---|---:|---:|---:|---:|---|
| OFF (no speculation) | 300×3 | 131.85 ms | 15.80 ms | 66.75 | 유효 측정 |
| ON (ngram, 보조·요청 arm 아님) | 300×3 | 145.95 ms | 16.25 ms | 64.67 | −3.1% |
| ON (draft model) | — | — | — | — | 부트 불가 |

- ON(draft) verbatim: `NotImplementedError: Speculative decoding with draft model is not supported yet` @ `vllm/config/speculative.py:349` (`vllm/vllm-openai:v0.11.0` V1-only).
- draft 모델 `Qwen/Qwen2.5-0.5B-Instruct-AWQ` 는 다운로드 성공 → 병목은 엔진 능력. 재개는 draft-model 지원 V1 이미지 + P0 pin 교체 승인 + G1~G5 전면 재측정 + 동일 조건일 때만. 그전까지 **FAIL 유지**.
- **교란 보강(k1)**: OFF 재측정 67.54 tok/s·15.47 ms·131.76 ms → 기존 66.75/15.80/131.85 대비 +1.18%/−2.09%/−0.07%(노이즈 내). stop EXIT0·GPU 유휴 437/15614·digest 동일·OOM 0(`p11/confound.json`).
- 원자료: `p11/{verdict.md,off.json,on-ngram.json,on-draft-attempt.json,boot-*.log}`.

### 12-2. P1-2 — attention backend (교체 권고 없음)

| backend | TTFT median | ITL p95 median | tok/s median | 판정 |
|---|---:|---:|---:|---|
| TRITON_ATTN (비교 기준선) | 131.67 ms | 15.07 ms | 69.41 | 기준 |
| FLASH_ATTN (현 스택 기본) | 133.11 ms | 15.03 ms | 68.58 | 동급(Δtok −1.19%) |
| FLEX_ATTENTION | 238.77 ms | 19.21 ms | 55.80 | 열세(−19.6%) |
| FLASHINFER | — | — | — | 부트 실패 |
| XFORMERS | — | — | — | 런타임 실패 |

- 진입점은 `--attention-backend` 플래그가 아니라 env `VLLM_ATTENTION_BACKEND`(`envs.py:612`, `arg_utils.py:1491`, `cuda.py:240`); `--help`/`--help=all` 에 플래그 0건.
- 현 운영 기본은 Triton 이 아니라 FLASH_ATTN(`cuda.py:366`)이며 기준선과 동급 → 교체 이득 없음. FLASHINFER `ValueError ... shape (9,) into (5,)`@`gpu_model_runner.py:3035`, XFORMERS `NotImplementedError ... memory_efficient_attention_forward`(paged bias) 불가.
- **교란 보강(k3)**: TRITON 재측정 69.26 tok/s·14.97 ms·144.71 ms vs 69.41/15.07/131.67 → Δ−0.21%/−0.67%/+9.90%. TTFT 상승은 라운드 범위(130.55–146.11 / 128.26–151.26 ms) 겹침=라운드 노이즈, backend 효과 아님. 다른 backend 재시도 없음, stop EXIT0·OOM 0(`p12/confound.json`).
- 원자료: `p12/{verdict.md,help.txt,help_all.txt,후보목록.md,비교표.md,summary.json,health_after.json,boot-*.log,measure-*.json|log,runtime-*.log}`.

### 12-3. P1-3 — C01 게이트 5종 = 전부 PASS (미달 0)

**5동시 게이트(k4 `p13/rerun5`, PRIMARY; engine seqs5)**. 조건: `Qwen2.5-Coder-7B-Instruct-AWQ` · util 0.70 · batch 2048 · len 32768 · KV auto=16bit · prefix on. C01 identity 불변, 측정용 `max_num_seqs`만 3→5. `boot valid=True`, KV 105,232(3.21x).

| 게이트 | 통과 기준 | 측정값 | 판정 |
|---|---|---|---|
| G1 phase2 | 10/10 exit0 | 10 pass / 0 fail / 0 skip, exit 0 | **PASS** |
| G2 5동시 성공률 | 5동시 100%×3 | rep1~3 각 5/5 → **15/15 = 100%** | **PASS** |
| G3 ITL p95 | ≤ 50 ms | 25.548 / 25.461 / 25.677 → 중앙 25.548 ms | **PASS** |
| G4 단일 TTFT p95 | ≤ 800 ms | 145.480 / 145.017 / 164.161 → 중앙 145.480 ms | **PASS** |
| G5 부하 후 free | ≥ 1024 MiB | 3693 / 3693 / 3693 MiB | **PASS** |

- 실제 5동시: `/metrics` `running_max=5.0`·`preempt=0`·`swapped=0`(3회). 실토큰 G2 2449/G4 345.
- **3동시(운영 목표) 별도 행(게이트 판정 아님)**: G2 9/9·G3 21.231 ms·G4 154.779 ms·G5 3697 MiB(기존 `p13/g2-g3-r*.json` 보존). 중간 5client/seqs3: 15/15·G3 21.361 ms. 5동시 25.55 ms 는 3동시 대비 +20.3%지만 임계 이내이며 `running_max=5.0`·`preempt=0` 로 정상 동시성 지연에 귀속.
- C01 은 p13 로컬 override 로만 배포, 운영 compose 미수정 → 운영 반영은 별도 승인·P0 pin 검토 필요. 원복 후 phase2 10/10 exit 0, vllm healthy restarts0, litellm restarts0, prom UP. 교란: stop EXIT0, GPU 유휴 452/15599, digest 동일, OOM 0. 무효·중간 원자료(`logs/attempt1-invalid/`, `attempt-seqs3/`, `attempt-seqs5-run1-bug/`) 보존.

### 12-4. E2E 가치 4항목 (baseline vs candidate)

동일 하네스 sha `981c83c2…`, 3세션×20턴, temp0 seed1234. 차이는 backend(C01 util0.70 seqs3 vs base util0.90 seqs5).

| 축 | baseline | candidate | 판정 |
|---|---:|---:|---|
| 완주 | 60/60, 3/3, crash0 preempt0 | 60/60, 3/3, crash0 preempt0 | 동일 완주 |
| 소요시간 델타 | wall 77.7 s, turn mean 3864.1 ms | wall **39.2 s**, turn mean **1944.2 ms** | **0.50x (−49.5%)** |
| 통과율 | 0.0% (0/60), 세션 0/3 | 0.0% (0/60), 세션 0/3 | **FAIL (개선 없음)** |
| 프라이버시 | external 0, `127.0.0.1:14000` | external 0, `127.0.0.1:14000` | 유지 |

- 부가 수치: model_ms 202801.4→87834.6(0.43x), tests_ms 24665.6→24611.7(1.00x), turn p95 4551.3→3342.9 ms, VRAM최저 free 359→3441 MiB(+3082), samples 135→69, parsable 3→33(전부 read_file), edit_file 0/0, run_tests 0/0.
- 양 arm 모두 `edit_file`·`run_tests` 0회 → fixture pristine `7 failed / 8 total` 유지. **측정 COMPLETE, 기능 결과 FAIL(0%) 유지** — latency/VRAM 개선은 task success 개선이 아니다.

### 12-5. E2E v2 — 툴콜 실행 확인, 통과율 0/60 유지 (k6)

v2 하네스 sha `2a248ca9…`(`parse_tool_calls` all JSON objects)로 툴콜이 실제 실행됐다. v1 sha `981c83c2…` 결과는 §12-4 에 보존. candidate2(C01 Coder util0.70 seqs3) vs baseline2(Instruct util0.90 seqs5), 3세션×20턴 temp0 seed1234.

| metric | baseline2 | candidate2 | Δ |
|---|---:|---:|---:|
| Rows / crash | 60/60, 0 | 60/60, 0 | 0 |
| Wall (s) | 98.5 | 143.3 | +44.8 |
| 통과율 | **0.0% (0/60)** | **0.0% (0/60)** | 0 |
| VRAM최저 free (MiB) | 465 | 3717 | +3252 |
| tool calls edit/run_tests/read | 63/57/3 | 9/56/3 | −54/−1/0 |
| preempt / OOM | 0 / 0 | 0 / 0 | 0 |

- candidate2 는 68/68 valid tool object 실행(edit 9·run_tests 56·read 3 모두 ok), `decode_failures_total=62` 는 malformed edit JSON. Turn2 edit 3건으로 실패 7→6, 이후 `mode()` 미수정으로 6 failed 가 57/60 턴. `edit_targets={app/stats.py:9}` — 테스트 파일 미편집.
- **판정: 기능 FAIL(0%) 유지.** 툴콜 실행은 확인됐으나 task success 0. 임계·측정 조건 불변. 프로토콜: stop rc0·GPU 유휴 15614/16311·digest 동일 → probe200 → 측정 → OOM/preempt 0 → restore rc0·healthy → phase2 10/10 → health true. verify 30/30, secret 0, infra diff 0.
- 원자료: `e2e/candidate2/{RESULT.md,summary.json,comparison.json,diagnosis.json,measurement-protocol.json,verify.out,turns.jsonl,live-*/**,failed-attempt-1/**}`, `e2e/baseline2/summary.json`.
- 원자료: `e2e/{candidate,baseline}/{verdict.md,summary.json,comparison.md,live-*/**,run_final.json,verify_candidate.out}`.

### 정정 이력 (wave 5, 계속)

| 날짜 | 내용 | 근거 |
|---|---|---|
| 2026-12-02 | wave 5 — P1-1 draft spec FAIL(불가)·P1-2 backend 교체 없음·P1-3 C01 5게이트 PASS(3동시 한정)·E2E 가치 4항목(완주/0.50x/0% FAIL/프라이버시) 통합 추가. G1~G5 임계·P0 수치 변경 0건, 미달·불가 FAIL 유지 | task h6 (run_inst_af82cb368efc40538611_54), `.opencode/state/agentic-r7/{verdict.md,p11,p12,p13,e2e}` |
| 2026-12-02 | k7 wave6 — P1-3 5동시 게이트(15/15·25.55ms·3693MiB)를 PRIMARY 로 추가하고 3동시(21.23ms)는 별도 행 보존. P1-1 OFF·P1-2 TRITON 재측정 교란 보강. E2E v2(툴콜 실행 edit9/run_tests56, 통과율 0/60 FAIL) 추가. G1~G5 임계·P0 수치 변경 0건 | task k7 (run_inst_af82cb368efc40538611_55), `.opencode/state/agentic-r7/{p13/rerun5,e2e/candidate2,p11/off-rerun*,p12/measure-triton-rerun*}` |

## 13. wave 4 — r8 네이티브 tool calling 2-arm 실측 (2026-12-02)

- 목적: r7 자체 JSON 프로토콜 대비 native `message.tool_calls` 프로토콜의 효과를 Coder-7B·Instruct-7B 두 arm 에서 실측.
- 하네스: `.opencode/state/agentic-r8/client/run_native.py`(sha `16e8cc13…`, 불변) — native `message.tool_calls` 만 사용, 텍스트 JSON 파싱 없음. 3세션×20턴, temp 0, seed 1234, tools read/edit/run_tests, fixture 동일.
- **G1~G5 임계·P0 수치 변경 0건. 이 arm 은 G1~G5 미측정(게이트 판정 아님). 미달은 미달로 남긴다.**

### 13-1 파서 적용 증거

- 두 arm 모두 boot `non-default args:`: `tool_call_parser=hermes`·`enable_auto_tool_choice=True`·invalid 0. boot facts dtype `torch.float16`, kv `auto`, prefix `True`. probe native tool_calls Instruct 1/1, Coder 0/0(모델 미방출). 원자료 `c01/logs/attempt-1-coder-hermes/`, `instruct/logs/attempt-1-instruct-hermes/{boot.log,boot-parser-check.json}`.

### 13-2 두 arm 결과 (tool_calls · 통과율 · VRAM)

| metric | arm A Coder-7B(util0.70/seqs3) | arm B Instruct-7B(util0.90/seqs5) |
|---|---:|---:|
| rows / crash | 60 / 0 | 60 / 0 |
| **tool_calls 실행** | **0** | **54**(run_tests 34·edit 20) |
| tool error turns | 60(툴콜 없음) | 9 |
| **통과율** | **0/60(0.0%)** | **13/60(0.2167)** |
| 최종 턴 tests passed | 0/3 | 1/3(s2) |
| **VRAM min free**(런 중 0.5s) | 3,983 MiB | **259 MiB** |
| preempt / OOM | 0 / 0 | 0 / 0 |
| wall | 26.9 s | 125.8 s |

- arm A: 모델이 `<tools>{...}</tools>` 를 content 에 넣어 native 툴콜 0개 → 통과율 0. **파서 부재가 아니라 모델 형식 불일치**.
- arm B 동일 모델 n2-a2(util0.70/seqs3): 52콜·0.2167·3,565 MiB·111.4 s. util/seqs 상향은 통과율을 안 바꾸고 VRAM 여유만 줄였다(G5 아님).

### 13-3 r7 자체 JSON 대비 변화

| 축 | r7 baseline2(Instruct·자체 JSON) | r7 candidate2(Coder·자체 JSON) | r8 arm B(Instruct·native) | r8 arm A(Coder·native) |
|---|---:|---:|---:|---:|
| 통과율 | **0/60(0.0%)** | **0/60(0.0%)** | **13/60(21.67%)** | **0/60(0.0%)** |
| 툴콜 실행 | edit 63·run_tests 57·read 3(**123콜**, v2) | edit 9·run_tests 56·read 3(68 valid) | **edit 20·run_tests 34** | 0(native 미방출) |
| 파싱 실패 | **decode 0**(v2 파서 정상) | malformed edit JSON 62 | 텍스트 JSON 파싱 없음 | content `<tools>` 무시 |

> **정정: 원자료 기준 123콜** — r7 **baseline2**(v2 자체 JSON) 툴콜은 원자료 `e2e/baseline2/turns.jsonl`(60턴) 기준 **123콜**(edit 63·run_tests 57·read 3), `decode_failures_total=0` 이다(본 문서 392행의 `63/57/3` 과 일치). 종전 `edit/run_tests 0/0`·`텍스트 JSON 미파싱`은 **v1 프로토콜(파서 이전)** 값이며 v2 baseline2 값이 아니다. 새 측정이 아니라 원자료 재확인의 정정이다.

- **Instruct 0/60 → 21.67%**: 동일 모델·동일 프로토콜, 파서만 자체 JSON → native 교체가 유일한 큰 변수.
- **파싱 실패 클래스 소멸**: r7 v2 `decode_failures_total=62` 는 native 에 없다. 남은 tool error 9턴은 모델 경로·인자 내용 문제.
- **Coder**: r7(0/60)는 파싱 실패, r8(0/60)는 native 툴콜 미방출 → 모델 형식 한계.

### 13-4 판정

- **프로토콜(네이티브 tool calling)은 작동·개선(0→21.67%). 잔여 미달은 모델 한계.** 파서는 적용됐고(boot args·probe), 잔여 실패는 유효 툴콜 실행 후 모델이 `mode()` 를 못 고치는 행동 문제. Coder 0/60 은 파서가 아니라 모델 형식 한계.
- **미달은 미달로**: 21.67% 는 PASS 로 승격하지 않는다. native 경로에서 Coder 가 Instruct 보다 열세(0 vs 21.67%)이므로 Coder native 1순위 근거가 되지 못한다(최종 채택은 상위 판정).
- 후속: 모델 출력 형식 준수·편집 정확도가 필요. 파서·프로토콜 교체로는 한계. G1~G5·측정 조건 불변, `.env` 미열람, cmdline/env 마스킹, 파인튜닝 없음, 실패 원자료 보존, stop/restore/health/phase2 완료.
- 원자료: `.opencode/state/agentic-r8/{recon,client,c01,instruct}`, 종합 `verdict.md`.

### 정정 이력 (wave 4)

| 날짜 | 내용 | 근거 |
|---|---|---|
| 2026-12-02 | r8 — 네이티브 tool calling 2-arm 추가. Instruct 0→21.67%, Coder 0(형식 한계), r7 자체 JSON 대비 파싱 실패 클래스 소멸. G1~G5·P0 변경 0건, 미달 FAIL 유지 | task n4 (run_inst_af82cb368efc40538611_56), `.opencode/state/agentic-r8/{verdict.md,c01,instruct}` |
| 2026-12-02 | §13-3 r7 baseline2 수치 정정 — 툴콜 `0/0`/`텍스트 JSON 미파싱`(v1 값) → **123콜(edit 63·run_tests 57·read 3)·decode 0**(v2). 기존 값 보존, v1/v2 분리 주석. G1~G5·P0·측정 조건 변경 0건, 새 측정 없음 | task p1 (run_inst_af82cb368efc40538611_57), `.opencode/state/agentic-r7/e2e/baseline2/turns.jsonl` |
