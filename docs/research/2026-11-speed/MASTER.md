# MASTER — 2026-11-speed 최종 판단

W01~W09 를 통합한 결론 문서다. 새 자료는 없다. 수치의 출처는 `EVIDENCE.md`, 후보 전량은 `MATRIX.md` 에 있다.

이 문서의 목적은 하나다. **"무엇을 먼저 재고, 무엇을 지금 하지 않는가"** 를 실행 가능한 형태로 고정하는 것.

---

## 기준선

우리 환경의 기준선은 아래 네 수치이며, 이 문서 전체가 이 값을 기준으로 계산된다.

| 지표 | 값 |
|---|---|
| TTFT | **21,300 ms** (실측, CANON L-06) |
| 단일 스트림 처리량 | **약 60 tok/s** (인용, CANON TP-01; decode/end-to-end·조건 미표기) |
| 5동시 합산 처리량 | **59.2 tok/s** (미측정, CANON TP-08; 우리 측정 아님) |
| 5동시 24k 합산 처리량 | **27.31 tok/s** (실측, CANON TP-06). 2k는 28.89(CANON TP-07). 구 표기 29.6~34.9는 V11 문서 기재값 |

환경: vLLM 0.11.0 · `Qwen/Qwen2.5-7B-Instruct-AWQ` · 32k ctx · 5 slots · RTX 5060 Ti 16GB · Windows 11 + WSL2 · `GPU_MEM_UTIL 0.90`.

이 네 수치에서 바로 따라 나오는 사실 6개(모두 산수이며 측정 추가 없음):

1. **동시성 5배의 합산 이득은 확인되지 않는다.** 5동시 실측은 24k 27.31, 2k 28.89 tok/s(CANON TP-06·TP-07)이고, 단일 60 tok/s는 문서 표기(CANON TP-01, 인용·조건 미표기)라 직접 나눌 수 없다. `max-num-seqs` 증설 계열의 상한을 1.0x로 단정하지 않는다.
2. **TTFT 21.3초는 두 성분이 겹친 값이다.** (a) 유휴 90초 이상 뒤 첫 요청의 콜드 성분 약 21.3초(CANON L-07, 실측: 21,426/126/253/21,259 ms), (b) 길이 비례 prefill — 웜 단일 2,039/8,039/16,039토큰에서 739/3,048/6,354 ms, 기울기 0.4 ms/토큰(CANON L-04·TP-04). 512토큰의 21,590 ms는 콜드 포함이고 웜 512 TTFT는 미측정(CANON L-05).
3. **큐 대기 항은 확정되지 않았다.** 2k×5 TTFT 21,445 ms(CANON L-03), 24k×5 27,301 ms(CANON L-02)는 있으나, 단일 2k의 TTFT 직접 측정값이 없어(CANON TP-03은 end-to-end tok/s) 동시성 1과 5를 같은 조건에서 비교할 수 없다. '큐 대기 없음'은 미확인이다.
4. **웜 단일 prefill 유효 처리량 = 2,500~2,760 tok/s(계산, CANON TP-04).** 24,000÷21.3=1,127 tok/s(TP-05)는 콜드가 섞인 TTFT를 분모로 쓴 값이라 prefill 처리량으로 쓰지 않는다. TTFT 2초를 원하면 24k 기준 12,000 tok/s가 필요하며 이는 현재의 4.3~4.8배다. 어떤 후보도 16GB 카드에서 이 값을 1차 자료로 입증하지 못했다.
5. **KV 총량 = 164,880 토큰(8.81 GiB), 5×32,768 = 163,840 → 여유 1,040 토큰(0.63%).** prefix 캐시가 S2에서 성립하지 않는 이유가 이 숫자다(CANON M-05).
6. **예산 = 16 GiB × 0.90 = 14.4 GiB.** AWQ 가중치(5.20 GiB) + KV(8.81 GiB) = 14.01 GiB로 여유가 0.4 GiB 미만이고, 실측 VRAM은 15,739/16,000 MiB(여유 61 MiB)였다(CANON M-02·M-06). **모든 후보는 이 여유 안에서만 실행 가능하다.**

---

## 순위표

기대효과 ÷ (소요 + 리스크) 순으로 정렬했다. 선행 조건이 미확인인 후보는 순위를 낮췄다.

| 순위 | 실행 | 카테고리 | 기대효과 | 근거 | 예상소요 | 선행 조건 |
|---|---|---|---|---|---|---|
| 1 | **H01+H03 분류기** (컨테이너 내부 TTFT + 스트리밍 재측정) | 측정 | TTFT 21,300→≤1,000 ms(−95%) 또는 ≥20,000 ms(원인 위치 확정). 21.3초의 **성격 자체를 확정** | E038 E033 | 1.5시간 | 없음 |
| 2 | **`--enforce-eager` 제거** (별도 컨테이너) | 컴파일 | req/s +47%(4.07→5.98) → 5동시 59.2→87.02 tok/s(CANON TP-09, 계산; +29.0 = +49%, 문서 기재 88.2). TTFT는 계산 불가(측정치 없음) | E016 E007 E008 | 30분 | 8192 ctx·2 slots 로 먼저 |
| 3 | **`max-num-batched-tokens` 4096→8192** | 스케줄러 | TTFT 상한 −75%(21,300→5,325 ms), 24k 청크 12→3 — **계산(미검증)**. 실측 4096 vs 2048 워밍 후 21,438 vs 21,422 ms로 유의차 없음(CANON L-09) | E001 E045 | 30분 | VRAM 여유 61 MiB → 4096 선행 |
| 4 | **xgrammar 백엔드 명시** (S3) | 워크로드 | TTFT 38,533→4,552 ms(8.5x, CANON L-13, 계산; −88.19%), 처리량 0.22→0.94 req/s | E150 E153 | 30분 | 없음 |
| 5 | **JSON 스키마 `maxLength` 제거** (S3) | 워크로드 | fill 4.17→0.014 ms(−99.7%) | E149 | 30분 | 없음 |
| 6 | **유휴 워밍업 45초 + APC 확인** (S1) | 워크로드 | e2e 29.5→5.1 s(−83%), 콜드 21,259→126 ms(−99.4%; CANON L-07) | E036 E005 | 1시간 | S1 워크로드 한정 |
| 7 | `--max-num-seqs 5→4` (캡처목록 정렬) | 컴파일 | ITL −38%(16.7→10.4 ms), FULL 적용률 0→100% | E010 E008 E014 | 30분 | 2번 완료 후 |
| 8 | `--swap-space 0` + `--gpu-memory-utilization 0.95` | 메모리 | KV +5.6%(8.81→9.30 GiB) | E011 | 10분 | 3번 전에 하면 위험 |
| 9 | `--kv-cache-dtype=fp8` | 메모리 | KV 수용 ×2(8.81→17.62 GiB 등가), 캐시 여유 ×159.54(CANON M-04) | E073 E003 | 1시간 | 골든셋 회귀 측정 |
| 10 | n-gram spec decode | 디코드 | 2.4x(60→144 tok/s), 가중치 추가 0 | E064 | 1시간 | 복사형 출력일 때만 |
| 11 | EAGLE-3 드래프트 | 디코드 | 2.2~4.4x(60→132~264 tok/s) | E062 S-A | 2일 | 0.11.0 Qwen2.5 로드 미확인 |
| 12 | Qwen2.5-Coder-3B-AWQ 교체 | 모델 | 60→148 tok/s(2.46x), HE+ −4.3% | E098 E107 | 1일 | LCB −40.7% 수용 |
| 13 | llama.cpp GGUF 경로 | 엔진 | 5동시 59.2→127.8 tok/s(2.16x) | E052 | 1~2일 | GGUF 재양자화 수용 |
| 14 | LMDeploy AWQ 경로 | 엔진 | 1.8x(59.2→106.6 tok/s) | E059 | 1일 | sm_120 TurboMind 미확인 |
| 15 | 네이티브 리눅스 듀얼부팅 | 플랫폼 | 디코드 +20~26%, TTFT −0.1~−1.9% | E136 E135 | 1~2일 | 1번 결과가 "플랫폼 원인"일 때만 |
| — | 파일럿: `--async-scheduling` | 스케줄러 | +3~15% | E018 | 금지 | 0.11.0 출력 오염 경고(E075) |
| — | 파일럿: FP8/INT8 모델 양자화 | 양자화 | 불가(17.5 GiB > 14.4) | E088 E089 | 불가 | 슬롯 5→3 축소 필요 |
| — | 파일럿: 학습(LoRA·사전학습·증류) | 학습 | 0%(1.00x) | E116 E118 E124 | 불가 | 속도 레버 아님 |

**선택 기준**: 1~6은 되돌리는 비용이 거의 0이고, 7~11은 조건부, 12~15는 모델·엔진·플랫폼을 바꾸므로 **1번 결과를 본 뒤에만** 착수한다.

---

## 상위 3개 실험

각 실험은 `infra/docker-compose.yml` 과 `infra/.env` 를 **고치지 않고** `docker run` 오버라이드로만 수행한다. 베이스라인 컨테이너(`local-llm-vllm`, :18000)는 그대로 두고 그것을 비교 대상으로 삼는다.

상충 표: CONFLICTS.md

| # | 후보 | 실행 요약 | 기대효과 |
|---|---|---|---|
| 1 | **H01+H03 분류기** | 컨테이너 내부 TTFT + 스트리밍 재측정 | TTFT 21,300→≤1,000 ms 또는 ≥20,000 ms (성격 확정) |
| 2 | **`--enforce-eager` 제거** | 별도 컨테이너, CUDA graph·컴파일 복구 | req/s +47%(4.07→5.98) → 5동시 87.02 tok/s(계산; +29.0=+49%, 문서 기재 88.2) |
| 3 | **`max-num-batched-tokens` 4096→8192** | 2단계 청크 실험 | 24k TTFT 상한 −75%(21,300→5,325 ms) — **계산(미검증)**, 실측 무차이(CANON L-09) |
| 4 | **xgrammar 백엔드 명시** (S3) | 구조화 출력 백엔드 고정 | TTFT 38,533→4,552 ms(8.5x), 0.22→0.94 req/s |
| 5 | **JSON `maxLength` 제거** (S3) | 스키마 축소 | fill 4.17→0.014 ms(−99.7%) |
| 6 | **유휴 워밍업 45 s + APC** (S1) | 주기 워밍업 | e2e 29.5→5.1 s(−83%), 콜드 21,259→126 ms |
| 7 | **`--max-num-seqs` 5→4** | 캡처 목록 정렬 | ITL −38%(16.7→10.4 ms), FULL 적용률 0→100% |
| 8 | **`--swap-space 0` + util 0.95** | 메모리 회수 | KV +5.6%(8.81→9.30 GiB) |

아래 8개는 순위표 1~8위와 1:1 대응한다. 측정 컨테이너는 18002~18008 포트를 쓰고, `measure_5stream.py` 는 `--base-url` 로 그 컨테이너를 가리킨다. 기본 인자(`--streams 5 --prompt-tokens 24000 --max-tokens 256`)는 LiteLLM 게이트웨이를 본다.

### 실험 1 — H01+H03: 21.3초가 엔진 안인지 밖인지, 그리고 TTFT 정의가 맞는지

이 실험이 1순위인 이유: 21.3초가 엔진 밖이면 2~9위 후보는 전부 무의미해지고, 측정 정의가 틀렸으면 baseline 4수치를 다시 잡아야 한다. **다른 모든 %는 이 실험의 결과 위에서만 의미를 갖는다.**

**실행 명령**

```bat
:: 1-A. 컨테이너 내부에서 8동시 TTFT 측정 (Windows 클라이언트 경로 제거)
docker exec local-llm-vllm python -m vllm.benchmarks.benchmark_serving --model Qwen/Qwen2.5-7B-Instruct-AWQ --base-url http://127.0.0.1:8000 --num-prompts 8 --max-concurrency 8 --random-input-len 512 --random-output-len 128
:: 1-A 대체(위 하위명령이 없을 때)
docker exec local-llm-vllm python -c "import time,json,urllib.request as u,os;h={'Content-Type':'application/json','Authorization':'Bearer '+os.environ['VLLM_API_KEY']};b=json.dumps({'model':'Qwen/Qwen2.5-7B-Instruct-AWQ','messages':[{'role':'user','content':'hi'}],'max_tokens':16,'stream':True}).encode();t=time.time();r=u.urlopen(u.Request('http://127.0.0.1:8000/v1/chat/completions',b,h));print('first_chunk_ms',int((time.time()-t)*1000))"
```

```bat
:: 1-B. 스트리밍 첫 content 청크 시각 (측정 정의 검증)
python -c "import time,requests;t0=time.time();r=requests.post('http://127.0.0.1:18000/v1/chat/completions',json={'model':'qwen','messages':[{'role':'user','content':'hi'}],'max_tokens':16,'stream':True},headers={'Authorization':'Bearer KEY'},stream=True);[print(int((time.time()-t0)*1000),l[:60]) for l in r.iter_lines() if l]"
```

**예상 소요**: 1시간 (측정 15분 + 해석·기록 45분)

**롤백 명령**

```bat
:: 이 실험은 상태를 바꾸지 않는다. 컨테이너 재기동도 하지 않는다.
:: 벤치가 임시 컨테이너를 만들었다면 그것만 제거한다.
docker ps -a --filter "name=vllm-bench" -q | for /f %i in ('more') do docker rm -f %i
```

**성공 판정 기준** (셋 중 하나로 확정)

| 관측 | 판정 | 다음 행동 |
|---|---|---|
| 내부 mean TTFT ≤ 1,000 ms | 21.3초는 **엔진 밖**(클라이언트·전송) | 실험 4·5(워크로드)로 직행, 엔진 튜닝 보류 |
| 내부 TTFT ≥ 20,000 ms | **엔진 안** 고정 동작 | 실험 2·3 + `docker logs` 의 `GPU KV cache size` 확인 |
| 스트리밍 첫 청크 ≤ 1,000 ms, 마지막 ≈21,000 ms | **측정 정의 오류**(총 시간을 TTFT로 기록) | baseline 전체 재측정 후 모든 % 재계산 |

우리 저장소 스크립트로 같은 판정을 재현하고, 스택이 오염되지 않았는지 함께 확인한다:

```bat
python infra/scripts/measure_5stream.py --streams 5 --prompt-tokens 512 --max-tokens 32
python infra/scripts/phase2_check.py
```

판정값: `measure_5stream.py` 요약의 `ttft_ms_p50` **< 21300 ms** 이고 `failed=0` 이면 baseline 21.3초가 재현된 것이므로 위 표의 둘째 줄(엔진 안)로 간다. `failed>0` 이면 측정 경로가 깨진 것이므로 첫째 줄(엔진 밖)을 먼저 의심한다. `phase2_check.py` 는 **exit 0(FAIL 0건)** 이어야 하고, FAIL 이 나오면 그 항목을 교란 변수로 먼저 제거한다.

**실패 시 다음 조치**
1. `vllm.benchmarks` 모듈도 없으면 컨테이너 안에서 `urllib` 8동시 30줄 스크립트로 대체한다(1-A 대체 명령이 그 축소판).
2. 내부·외부 차이가 500 ms 미만이고 양쪽 모두 20,000 ms 이상이면 "엔진 밖" 결론은 반증된 것이므로, W02 의 H05(CPU 기아)·H09(preemption)·H12(통계 로거) 순으로 넘어간다.
3. 그래도 분리되지 않으면 `docker logs local-llm-vllm --tail 5000` 에서 `preempted` 건수와 `Maximum concurrency for 32768 tokens` 를 먼저 읽는다. 여기서 5.03x 미만이 나오면 원인은 KV 부족이고 후보는 `--max-model-len` 축소·fp8 KV로 좁혀진다.

---

### 실험 2 — `--enforce-eager` 제거 (CUDA graph + torch.compile 복구)

현재 compose 는 eager 를 켜고 있어 0.11.0 기본값(FULL_AND_PIECEWISE)을 통째로 끈다. 이 실험은 **TTFT와 처리량을 분리해서** 기록해야 한다(개선이 decode에만 붙을 수 있다).

**실행 명령** (별도 컨테이너, 포인트 18002. 16GB 제약 때문에 8192 ctx·2 slots 로 먼저)

```bat
docker run -d --name vllm-eager-off --gpus all -p 18002:8000 -e VLLM_API_KEY=KEY ^
  -v vllm-models:/root/.cache/huggingface vllm/vllm-openai:v0.11.0 ^
  --model Qwen/Qwen2.5-7B-Instruct-AWQ --max-model-len 8192 --max-num-seqs 2 ^
  --max-num-batched-tokens 2048 --gpu-memory-utilization 0.90
:: 기동 성공 확인 (healthcheck 300s 여유)
docker logs -f vllm-eager-off
:: 측정: 단일 1건 + 2동시
python -c "import time,requests;t0=time.time();r=requests.post('http://127.0.0.1:18002/v1/chat/completions',json={'model':'q','messages':[{'role':'user','content':'hi'}],'max_tokens':128,'stream':True},headers={'Authorization':'Bearer KEY'},stream=True);n=0;f=None;[ (globals().__setitem__('f',time.time()-t0) if f is None else None, globals().__setitem__('n',n+1)) for l in r.iter_lines() if l];print('ttft_ms',int(f*1000),'tok',n,'tok_s',round(n/(time.time()-t0),1))"
```

**예상 소요**: 30분 (기동 5~10분 포함)

**롤백 명령**

```bat
docker rm -f vllm-eager-off
:: 베이스라인은 건드리지 않았으므로 복구 작업이 없다. 확인만 한다.
docker ps --filter "name=local-llm-vllm"
```

**성공 판정 기준**

| 지표 | 성공 | 해석 |
|---|---|---|
| 단일 스트림 tok/s | 60 → **≥ 69 (+15% 이상)** | 그래프·컴파일 복구가 실제로 값을 바꿈 |
| TTFT | 21,300 → **≤ 15,000 ms(−30% 이상)** | TTFT까지 개선 |
| 기동 | OOM 없이 `Application startup complete` | 8192 ctx·2 slots 에서 성립 |

두 지표를 분리한다. tok/s만 오르고 TTFT가 그대로면 **"처리량 후보로 채택, TTFT 후보로는 기각"** 으로 기록한다.

```bat
python infra/scripts/measure_5stream.py --streams 5 --prompt-tokens 512 --max-tokens 32
python infra/scripts/phase2_check.py
```

판정값: 위 두 명령은 베이스라인(게이트웨이) 기준값이다. 실험 컨테이너를 재려면 같은 명령에 `--base-url http://127.0.0.1:18002/v1 --api-key KEY --model Qwen/Qwen2.5-7B-Instruct-AWQ` 를 덧붙인다. 합격선은 `tok_per_s_total` **≥ 68.1 tok/s**(기준선 59.2 × 1.15) 이고 `failed=0`, `ttft_ms_p50` **≤ 15,000 ms**, `phase2_check.py` exit 0. 표 기대값 88.2 tok/s 는 상한 참고치다.

**실패 시 다음 조치**
1. 시작 단계 OOM 이면 `--max-model-len 4096 --max-num-seqs 1` 로 더 낮춰 재시도한다(값이 바뀌는지 보는 것이 목적이므로 규모는 무관).
2. 기동은 되는데 tok/s 변화 < 10% 이고 TTFT 변화 < 10% 면 이 후보는 기각하고, `docker logs` 에서 `Compiling a graph` / `torch.compile takes` 를 확인해 컴파일이 실제로 돌았는지 먼저 본다.
3. 컴파일이 아예 안 돌면 0.11.0 에서 `--enforce-eager` 가 compile 까지 끄는지가 **미확인**이므로, `-O3` 를 명시해 재시도하고 그래도 안 되면 이 항목을 "0.11.0 에서 재현 불가"로 종결한다.

---

### 실험 3 — `--max-num-batched-tokens` 4096 → 8192 (2단계)

TTFT 지배 워크로드에서 현재 2048 은 **역방향 설정**이다(2048은 ITL 우선값). 다만 ITL p95 가 이미 27.75~28.36 ms이고 한계가 50 ms라 여유가 43%뿐이므로, **TTFT와 ITL을 같은 회차에 기록**해야 한다.

**실행 명령**

```bat
:: 1단계: 4096
docker run -d --name vllm-chunk4096 --gpus all -p 18003:8000 -e VLLM_API_KEY=KEY ^
  -v vllm-models:/root/.cache/huggingface vllm/vllm-openai:v0.11.0 ^
  --model Qwen/Qwen2.5-7B-Instruct-AWQ --max-model-len 32768 --max-num-seqs 5 ^
  --max-num-batched-tokens 4096 --gpu-memory-utilization 0.90 --enforce-eager
:: 2단계: 8192 (1단계 기동 성공 후)
docker rm -f vllm-chunk4096
docker run -d --name vllm-chunk8192 --gpus all -p 18003:8000 -e VLLM_API_KEY=KEY ^
  -v vllm-models:/root/.cache/huggingface vllm/vllm-openai:v0.11.0 ^
  --model Qwen/Qwen2.5-7B-Instruct-AWQ --max-model-len 32768 --max-num-seqs 5 ^
  --max-num-batched-tokens 8192 --gpu-memory-utilization 0.90 --enforce-eager
:: 측정: 24k 프롬프트 1건 TTFT + 5동시 ITL p95
python -c "import time,requests;t0=time.time();r=requests.post('http://127.0.0.1:18003/v1/chat/completions',json={'model':'q','messages':[{'role':'user','content':'A'*96000}],'max_tokens':32,'stream':True},headers={'Authorization':'Bearer KEY'},stream=True);ts=[];[ts.append(time.time()-t0) for l in r.iter_lines() if l];print('ttft_ms',int(ts[0]*1000),'n',len(ts))"
```

**예상 소요**: 30분 (2단계 각 10분 + 측정 10분)

**롤백 명령**

```bat
docker rm -f vllm-chunk4096 vllm-chunk8192
docker ps --filter "name=local-llm-vllm"
```

**성공 판정 기준**

| 지표 | 성공 | 실패 |
|---|---|---|
| 24k TTFT | 21,300 → **≤ 10,650 ms(−50% 이상)** 이고 512토큰은 변화 < 10%(길이 의존성 회복) | 512·24k 모두 변화 < 5% → 예산 가설 폐기 |
| ITL p95 | **≤ 50 ms** 유지 | 50 ms 초과 시 즉시 4096 으로 되돌린다 |
| 기동 | 8192 에서 OOM 없음 | OOM 이면 4096 을 상한으로 확정 |

이 실험의 진짜 목적은 성능이 아니라 **"TTFT가 청크 수에 비례하는가"를 확인하는 것**이다. 512와 24k가 여전히 같은 값이면 21.3초는 prefill 예산과 무관하다는 강한 증거가 되고, 후보 공간이 다시 줄어든다.

```bat
python infra/scripts/measure_5stream.py --streams 5 --prompt-tokens 512 --max-tokens 32
python infra/scripts/measure_5stream.py
python infra/scripts/phase2_check.py
```

판정값: 실험 컨테이너용은 각 명령에 `--base-url http://127.0.0.1:18003/v1 --api-key KEY --model Qwen/Qwen2.5-7B-Instruct-AWQ` 를 붙인다(두 번째 명령은 기본값 `--streams 5 --prompt-tokens 24000 --max-tokens 256`). 512 실행의 `ttft_ms_p50` 변화 < 10%, 24k 실행의 `ttft_ms_p50` **≤ 10,650 ms**, 두 실행 모두 `failed=0`, `itl_ms_p95` **≤ 50 ms**, `phase2_check.py` exit 0 이면 합격이다.

**실패 시 다음 조치**
1. 8192 에서 OOM 이면 4096 에서 멈추고, `--kv-cache-dtype=fp8` 로 KV를 절반으로 줄인 뒤 8192 를 다시 시도한다(순서를 바꾸면 OOM 원인이 섞인다).
2. ITL 이 50 ms 를 넘으면 4096 으로 고정하고, 대신 스트림 수를 5→4로 줄이는 쪽(실험 7번)으로 이동한다.
3. TTFT 가 4096 에서도 전혀 안 변하면 청크 가설은 기각이고, W02 의 H09(KV preemption)·H05(vCPU)로 넘어간다. 이때 `docker logs` 의 `GPU KV cache size` 와 `preempted` 카운트가 다음 판단 근거다.

---

### 실험 4 — xgrammar 백엔드 명시 (S3)

구조화 출력 백엔드 기본값은 `auto` 다. 같은 vLLM 에서 xgrammar 와 outlines 의 TTFT 가 4,552 vs 38,533 ms 로 8.5배 벌어진 실측이 있으므로, 백엔드를 xgrammar 로 고정하는 것만으로 그 8.5배를 확보한다(E150 E153).

**실행 명령**

```bat
:: 0) 이미지 도움말에서 백엔드 옵션 실명을 먼저 확인한다 (아래 1)의 플래그명은 미확인)
docker run --rm --gpus all vllm/vllm-openai:v0.11.0 --help
:: 1) 백엔드 고정 컨테이너
docker run -d --name vllm-xgrammar --gpus all -p 18004:8000 -e VLLM_API_KEY=KEY ^
  -v vllm-models:/root/.cache/huggingface vllm/vllm-openai:v0.11.0 ^
  --model Qwen/Qwen2.5-7B-Instruct-AWQ --max-model-len 32768 --max-num-seqs 5 ^
  --max-num-batched-tokens 4096 --gpu-memory-utilization 0.90 --enforce-eager ^
  --guided-decoding-backend xgrammar
:: 2) 기동 확인
docker logs -f vllm-xgrammar
:: 3) 5동시 측정
python infra/scripts/measure_5stream.py --streams 5 --prompt-tokens 512 --max-tokens 32 --base-url http://127.0.0.1:18004/v1 --api-key KEY --model Qwen/Qwen2.5-7B-Instruct-AWQ
python infra/scripts/phase2_check.py
```

**예상 소요**: 30분 (기동 10분 + S3 요청 30회 + 비교)

**롤백 명령**

```bat
docker rm -f vllm-xgrammar
docker ps --filter "name=local-llm-vllm"
```

**성공 판정 기준**

| 지표 | 성공 | 실패 |
|---|---|---|
| TTFT p50 (S3) | `auto` 대비 하락, **≤ 4,552 ms 급**(8.5x, E150) 이고 `failed=0` | 38,533 ms 급이 그대로면 백엔드가 안 바뀐 것 |
| 처리량 | `tok_per_s_total` **≥ 59.2 tok/s**(baseline 이상) | baseline 미달 |
| 스택 | `phase2_check.py` exit 0(FAIL 0건) | FAIL 발생 시 교란 변수 먼저 제거 |

`measure_5stream.py` 의 `ttft_ms_p50` 이 이 컨테이너 기준값이 되고, 같은 명령을 `--base-url` 없이 돌린 값이 게이트웨이 기준값이다. 두 값의 비가 8.5x 에 근접하는지 본다.

**실패 시 다음 조치**
1. `--help` 에 백엔드 플래그가 없으면 요청 본문의 guided/`response_format` 필드로 백엔드를 지정하는 경로로 바꾼다(서버 재기동 없이 가능).
2. 4,552 ms 급이 안 나오면 `docker logs` 에서 실제 선택된 백엔드 이름을 확인한다. `auto` 로 남아 있으면 설정이 안 먹은 것이므로 "0.11.0 에서 CLI 로 고정 불가"로 기록하고 요청 단위 지정만 남긴다.
3. VRAM 이 모자라 기동이 실패하면 `--max-model-len 16384` 로 낮춰 백엔드 실험만 성립시킨다(성능 수치는 비교 불가로 표기).

---

### 실험 5 — JSON 스키마 `maxLength` 제거 (S3)

`maxLength` 가 붙은 스키마는 fill 1회가 4.17 ms → 0.014 ms 로 300배 차이나고, spec decode 와 겹치면 draft 토큰마다 한 번씩 곱해진다(E149). 우리 파일 쓰기 도구의 `content` 필드가 정확히 이 모양이다. 변경은 스키마에서 `maxLength` 를 빼는 것뿐이고 서버·컨테이너는 건드리지 않는다.

**실행 명령**

```bat
:: 1) 도구 스키마에서 content 필드의 maxLength 제거 (변경 전 스키마를 백업)
:: 2) 같은 S3 요청을 maxLength 유/무로 각 30회 반복
python infra/scripts/measure_5stream.py --streams 5 --prompt-tokens 512 --max-tokens 32
python infra/scripts/phase2_check.py
```

**예상 소요**: 30분 (스키마 수정 5분 + 30회 × 2 측정 25분)

**롤백 명령**

```bat
:: 스키마 파일만 백업본으로 되돌린다. 서버·컨테이너는 그대로이므로 재기동이 없다.
```

**성공 판정 기준**

| 지표 | 성공 | 실패 |
|---|---|---|
| fill 비용 | **4.17 → 0.014 ms 급**(−99.7%) | 변화 없음 → 마스크 비용이 fill 이 아님 |
| TTFT p50 (S3) | 제거 전 대비 하락, `failed=0` | 동일 → 스키마가 실제로 안 바뀜 |
| ITL | `itl_ms_p95` **≤ 50 ms** 유지 | 50 ms 초과 |
| 스택 | `phase2_check.py` exit 0 | FAIL |

**실패 시 다음 조치**
1. 변화가 없으면 요청 본문에 실제로 바뀐 스키마가 실렸는지 `docker logs` 로 확인한다(캐시된 스키마가 재사용될 수 있다).
2. fill 자체를 잴 수 없으면 우리 CPU 에서 xgrammar fill 이 55 ms 인지(U9)를 먼저 재고, 이 후보의 기대치를 그 값으로 다시 계산한다.
3. 스키마를 못 고치는 도구라면 `maxLength` 를 큰 값으로 올리는 우회만 적용하고, 후보는 "적용 불가"로 종결한다.

---

### 실험 6 — 유휴 워밍업 45 s + APC 확인 (S1)

`infra/scripts/warmup.py` 가 이미 있다. 그 docstring 이 우리 호스트를 직접 적는다 — 약 1분 유휴 후 첫 요청이 약 21초, 5~35초 유휴 후 요청은 0.1~0.3초. 즉 21.3초의 상당 부분이 **유휴 복귀**다(E036 E005).

**실행 명령**

```bat
:: 1) 45 s 주기 워밍업 (유휴 복귀 방지)
python infra/scripts/warmup.py --interval 45
:: 2) 워밍업이 도는 상태에서 5동시 측정
python infra/scripts/measure_5stream.py --streams 5 --prompt-tokens 512 --max-tokens 32
python infra/scripts/phase2_check.py
```

**예상 소요**: 1시간 (워밍업 45 s 주기 관찰 + 비교 측정)

**롤백 명령**

```bat
:: 워밍업 프로세스만 중지한다 (Ctrl+C). 상태 변경이 없다.
docker ps --filter "name=local-llm-vllm"
```

**성공 판정 기준**

| 지표 | 성공 | 실패 |
|---|---|---|
| TTFT p50 | **< 21300 ms**, 워밍업 후 **≤ 126 ms 급**(콜드 21,259→126 ms, E036) | 워밍업 중에도 20,000 ms 이상 |
| 5동시 | `failed=0`, `tok_per_s_total` **≥ 59.2 tok/s** | 실패 스트림 발생 |
| 스택 | `phase2_check.py` exit 0 | FAIL |

**실패 시 다음 조치**
1. 워밍업 중에도 TTFT 가 20초면 유휴 복귀 가설은 기각이고, 실험 3(청크)로 넘어간다.
2. 45 s 로는 부족하면 `--interval 30` 으로 낮춰 재측정하고, 그 값을 운영 기본값으로 기록한다.
3. 워밍업이 VRAM·전력을 잡아 다른 실험을 오염시키면 워밍업은 측정 중에만 켜고, 상시 운영 여부는 별도 판단으로 분리한다.

---

### 실험 7 — `--max-num-seqs` 5→4 (캡처 목록 정렬)

5 slots 은 CUDA graph 캡처 목록 `[1,2,4] + range(8,11,8)` = `[1,2,4,8]` 에 없다. 배치 5는 FULL 키가 없어 PIECEWISE 로 내려가고, 4는 정확히 걸린다(E010 E008 E014). 동시성을 1 줄이는 대신 ITL −38%(16.7→10.4 ms)를 얻는 거래다.

**실행 명령** (실험 2 완료 후 = 그래프가 켜진 상태에서)

```bat
docker run -d --name vllm-seqs4 --gpus all -p 18007:8000 -e VLLM_API_KEY=KEY ^
  -v vllm-models:/root/.cache/huggingface vllm/vllm-openai:v0.11.0 ^
  --model Qwen/Qwen2.5-7B-Instruct-AWQ --max-model-len 32768 --max-num-seqs 4 ^
  --max-num-batched-tokens 4096 --gpu-memory-utilization 0.90
:: 슬롯이 4이므로 4동시로 측정
python infra/scripts/measure_5stream.py --streams 4 --prompt-tokens 512 --max-tokens 32 --base-url http://127.0.0.1:18007/v1 --api-key KEY --model Qwen/Qwen2.5-7B-Instruct-AWQ
:: 게이트웨이 기준값(비교용)
python infra/scripts/measure_5stream.py --streams 5 --prompt-tokens 512 --max-tokens 32
python infra/scripts/phase2_check.py
```

**예상 소요**: 30분 (기동 10분 + 4동시·5동시 측정 20분)

**롤백 명령**

```bat
docker rm -f vllm-seqs4
docker ps --filter "name=local-llm-vllm"
```

**성공 판정 기준**

| 지표 | 성공 | 실패 |
|---|---|---|
| ITL p50 | **≤ 10.4 ms 급**(−38%, 16.7→10.4 ms) | 변화 없음 → 그래프가 안 켜진 것 |
| FULL 적용률 | `docker logs` 에 배치 4 캡처가 보임(0→100%) | eager/PIECEWISE 로 남음 |
| 4동시 | `failed=0`, `itl_ms_p95` **≤ 50 ms** | 실패 스트림 발생 |
| 스택 | `phase2_check.py` exit 0 | FAIL |

**실패 시 다음 조치**
1. ITL 이 그대로면 실험 2(eager 제거)가 먼저 성공했는지 확인한다. eager 상태에서는 캡처 자체가 없으므로 이 후보는 성립하지 않는다.
2. 5동시 요청이 슬롯 4에서 오래 대기해 `failed` 가 나면 이 후보는 "5동시 요구 위반"이므로 기각하고, `-O.cudagraph_capture_sizes` 로 배치 5를 캡처하는 쪽(2시간, 미확인)만 남긴다.
3. 동시성 −20%가 5동시 요구와 충돌하면 채택하지 않고, 실험 3·4의 이득으로 대체한다.

---

### 실험 8 — `--swap-space 0` + `--gpu-memory-utilization 0.95`

V1 은 기본 preemption 이 RECOMPUTE 라 swap 을 쓰지 않는다. 4 GiB 를 회수하고 util 을 0.90→0.95 로 올리면 KV 가 8.81→9.30 GiB(+5.6%)가 된다(E011). **실험 3(청크 8192) 전에 하면 OOM 위험이 커진다** — 순서를 지킨다.

**실행 명령**

```bat
docker run -d --name vllm-mem095 --gpus all -p 18008:8000 -e VLLM_API_KEY=KEY ^
  -v vllm-models:/root/.cache/huggingface vllm/vllm-openai:v0.11.0 ^
  --model Qwen/Qwen2.5-7B-Instruct-AWQ --max-model-len 32768 --max-num-seqs 5 ^
  --max-num-batched-tokens 4096 --swap-space 0 --gpu-memory-utilization 0.95 --enforce-eager
:: KV 총량 확인
docker logs vllm-mem095 | findstr /i "KV cache"
:: 5동시 측정
python infra/scripts/measure_5stream.py --streams 5 --prompt-tokens 512 --max-tokens 32 --base-url http://127.0.0.1:18008/v1 --api-key KEY --model Qwen/Qwen2.5-7B-Instruct-AWQ
python infra/scripts/phase2_check.py
```

**예상 소요**: 10분 (기동 5분 + 측정 5분)

**롤백 명령**

```bat
docker rm -f vllm-mem095
docker ps --filter "name=local-llm-vllm"
```

**성공 판정 기준**

| 지표 | 성공 | 실패 |
|---|---|---|
| KV 총량 | 로그 `GPU KV cache size` 가 **8.81 → 9.30 GiB 급**(+5.6%) | 증가 없음 → util 이 안 먹음 |
| VRAM | `phase2_check.py` P10 `memory.used` **≤ 16000 MiB** | 16000 초과 또는 OOM |
| 5동시 | `failed=0`, `tok_per_s_total` **≥ 59.2 tok/s** | preemption 폭증 |
| 스택 | `phase2_check.py` exit 0 | FAIL |

**실패 시 다음 조치**
1. 기동 OOM 이면 util 을 0.92 로 낮춰 재시도하고, 0.90 대비 회수량이 남는지 확인한다.
2. util 0.95 에서 Windows 데스크톱이 메모리를 더 잡아 불안정하면 이 후보는 기각하고 0.90 을 유지한다(E035).
3. swap 0 에서 `preempted` 카운트가 늘면 swap 0 만 되돌리고 util 상향만 유지한다.

---

## 지금 하지 말아야 할 것

각 항목은 "근거가 없어서" 또는 "역효과가 확인돼서" 이며, 대부분은 위 실험 1의 결과가 나오기 전에 하면 **원인 추적 자체를 불가능하게** 만든다.

| 하지 말 것 | 이유 | 근거 |
|---|---|---|
| **`--async-scheduling` 켜기** | 0.11.0(과 0.10.2)에서 preemption 등 일부 경우 "gibberish output"을 낸다고 릴리스 노트가 직접 적는다. +3~15%를 위해 출력 신뢰성을 거는 거래다. | E075 E018 |
| **`max-num-seqs` 증설(5→8 이상)** | 5동시 합산이 단일의 0.987배다. 배칭 상한이 이미 1.0x이고, KV 여유는 1,040 토큰(0.63%)·VRAM 여유 61 MiB뿐이다. 늘리면 preemption만 는다. | E001 E011 |
| **FP8/INT8 모델 양자화(W8A8)** | 17.5 GiB > 14.4 GiB 한도. 슬롯을 5→3으로 줄여야 성립하므로 "5동시 32k" 요구가 깨진다. | E088 E089 E081 |
| **`--gpu-memory-utilization` 1.0** | Windows 데스크톱이 GPU 메모리를 선점한다. 0.95까지만, 그것도 실험 3 이후에. | E011 E035 |
| **speculative decoding 을 먼저 켜기** | CUDA graph 가 꺼진 상태(eager)에서는 spec decode 오버헤드가 이득을 상쇄한다. 2번 실험 뒤에만. | E075 E006 |
| **spec decode + 구조화 출력 동시 사용** | JSON 마스크 fill 55 ms가 draft 토큰마다 한 번씩 곱해져 토큰당 16.7→55 ms(3.3배)가 된다. | E149 E062 |
| **`maxLength` 있는 JSON 스키마 유지** | fill 비용이 300배(4.17→0.014 ms)다. 파일 쓰기 도구의 `content` 필드가 정확히 이 모양이다. | E149 |
| **`--max-num-partial-prefills` 1 초과** | V1→V0 폴백으로 req/s −47%(5.98→4.07). 그래프·컴파일을 통째로 잃는다. | E012 E016 |
| **`infra/docker-compose.yml`·`.env` 직접 수정** | 쓰기 범위 밖이고, 베이스라인 컨테이너를 오염시키면 비교 대상이 사라진다. 모든 실험은 `docker run` 오버라이드로. | 과제 규칙 |
| **플랫폼(듀얼부팅) 선행** | 플랫폼 기인 TTFT 상한이 0.02~0.4초(0.1~1.9%)다. 21.3초를 못 고친 채 환경만 바꾸면 비교 기준이 사라진다. | E136 E137 E126 |
| **엔진 교체 선행(llama.cpp/LMDeploy)** | 어떤 후보도 24k TTFT 2초를 입증하지 못했다. V3 관문(TTFT ≤ 10,650 ms)을 통과한 뒤에만. | E046~E060 |
| **학습(LoRA/사전학습/증류)으로 속도 개선 기대** | LoRA·DoRA 모두 "추론 지연 변화 없음"을 명시(1.00x). 사전학습은 최선 MFU에서도 9.8년. | E116 E118 E124 E111 |
| **모델 확대·컨텍스트 확대** | 5.03x 동시성이 이미 32k에 맞춰져 있고 VRAM 여유가 61 MiB다. | E011 |

한 줄로: **지금 필요한 것은 최적화가 아니라 분류다.** 실험 1이 끝나기 전에 2~15위를 실행하면, 개선폭을 측정할 기준선 자체가 흔들린다.

---

## 남은 불확실성

해소 방법까지 적었다. "미확인"을 사실로 승격시키지 않기 위한 목록이다.

| # | 불확실성 | 왜 중요한가 | 해소 방법 |
|---|---|---|---|
| U1 | **TTFT 21,300 ms의 정확한 구성**(prefill 토큰 수·큐 대기 포함 여부) | 이 값이 확정되어야 다른 후보의 %가 의미를 갖는다 | 실험 1 (H01·H03) |
| U2 | **0.11.0 에서 `vllm bench serve` 하위명령 존재 여부** | 실험 1의 측정 도구 | `docker exec local-llm-vllm python -m vllm.benchmarks.benchmark_serving --help` |
| U3 | **`--enforce-eager` 가 0.11.0 에서 torch.compile 까지 끄는지** | 실험 2의 전제. 문서는 최신 버전 기준 서술이다 | 기동 로그의 `Compiling a graph` 유무 |
| U4 | **sm_120 에서 vLLM 0.11.0 의 FA 커널이 실제로 도는지, FlashInfer 는 빌드됐는지** | 틀리면 모든 TTFT가 부풀어 15개 가설이 전부 오염된다 | `docker exec local-llm-vllm python -c "import torch;print(torch.cuda.get_device_capability(),torch.cuda.get_arch_list())"` |
| U5 | **`VLLM_WSL2_ENABLE_PIN_MEMORY` 가 0.11.0 에 있는지**(실측은 v0.30.0) | WSL2 decode −12% 후보의 실행 가능성 | `docker exec local-llm-vllm env \| findstr VLLM_WSL2` |
| U6 | **`max-num-batched-tokens 8192` 에서의 실제 TTFT·ITL·OOM** | 실험 3의 성패 | 실험 3 |
| U7 | **APC 의 우리 워크로드 실제 히트율·축출 빈도** | S1·S4 판정의 핵심. 상한 산술(0.63%)만 확보된 상태 | vLLM `/metrics` 의 prefix cache hit rate |
| U8 | **FP8 KV 의 골든셋 정확도 영향** | AWQ 4bit 위에 fp8 KV를 겹치면 오차 누적 | 20문항 골든셋 회귀 |
| U9 | **xgrammar `maxLength` 55 ms/fill 이 우리 CPU 에서도 유지되는지** | 마스크는 CPU 작업이라 코어 수에 좌우된다 | 동일 스키마로 fill 시간 직접 측정 |
| U10 | **LMDeploy TurboMind W4A16 이 sm_120 에서 도는지**(README 문구와 지원 GPU 목록이 충돌) | 조건부 2순위 엔진의 생사 | `lmdeploy serve api_server ... --model-format awq` 후 TurboMind 초기화 로그 |
| U11 | **vLLM 0.11.0 이 Qwen2.5 EAGLE-3 드래프트를 로드하는지** | EAGLE-3 2.2~4.4x 후보의 전제 | `--speculative-config '{"method":"eagle3",...}'` 로 30분 스파이크 |
| U12 | **llama.cpp `-c × -np` 를 163,840 이하로 고정했을 때의 실제 처리량** | `-c 262144 -np 5` 는 14.3~15.5 tok/s 로 붕괴한다. 우리 조합의 값은 미측정 | V1 합격 기준: 5동시 합산 ≥ 88.8 tok/s, VRAM ≤ 15,800 MiB |
| U13 | **현재 WSL 커널 버전·NVIDIA 드라이버 버전·HAGS 설정** | WDDM 제출 지연 논의의 전제 | `wsl --version`, `/usr/lib/wsl/lib/nvidia-smi`, Windows 그래픽 설정 |
| U14 | **5060 Ti 의 BF16 dense TFLOPS 공식 수치**(759 AI TOPS의 정밀도 기준 미표기) | 학습 비용 계산의 기준값. 두 경로(94.88/94.74)가 일치해 94.9로 잡았으나 둘 다 가정에 의존 | `torch.matmul` 마이크로벤치 |
| U15 | **P3 문서 내 불일치 2건**(24k TTFT 21.5 s vs 27,301 ms / VRAM 여유 570 vs 61 MiB) | 어느 값을 쓰느냐에 따라 표가 달라진다 | 원본 로그 재확인. 현재는 보수값(27,301 ms, 61 MiB) 사용 |
| U16 | **S3 의 실제 호출 수·이력 증가율**(30회·+500 tok 은 가정) | APC −97% 계산의 입력 | 실제 도구 호출 트레이스 수집 |

이 16개 중 U1~U5 는 **실험 1~2 안에서 함께 해소**된다. U6~U16 은 각 실험의 부산물로 순차 해소된다. 남은 불확실성의 공통 성격은 하나다 — **우리 카드에서 직접 측정한 값이 거의 없다.** W01~W09 의 수치는 대부분 다른 GPU·다른 버전의 인용이고, 그 사실을 지우지 않고 그대로 남긴다.

---

## 정정 이력

| 날짜 | 이전값 → 새값 | 근거 |
|---|---|---|
| 2026-11-28 | 기준선 4수치에 CANON ID 부여: TTFT=L-06(실측), 60=TP-01(인용), 59.2=TP-08(미측정), 5동시 24k=TP-06(27.31 실측)/2k=TP-07(28.89). 구 29.6~34.9는 V11 문서 기재값으로 격하 | CANON §1, W09:22 |
| 2026-11-28 | 사실 1 "5동시÷단일=0.987(−1.3%)" → "정의가 달라 직접 비교 불가, 상한 1.0x 단정 안 함" | CANON TP-01·TP-06·TP-07·TP-08 |
| 2026-11-28 | 사실 2 "길이 독립·고정비용" → "콜드(L-07)+prefill 0.4 ms/토큰(L-04) 두 성분" | CANON L-04·L-07·TP-04 |
| 2026-11-28 | 사실 3 "큐 대기 없음 주장" → "미확인(단일 2k TTFT 미측정)" | CANON L-02·L-03·TP-03 |
| 2026-11-28 | 사실 4 "유효 prefill 1,127 tok/s" → "웜 단일 2,500~2,760 tok/s(TP-04). 1,127은 콜드 섞인 TP-05라 prefill로 쓰지 않음" | CANON TP-04·TP-05 |
| 2026-11-28 | 순위 2·상위실험 2 "59.2→88.2, +47%" → "59.2→87.02(계산), +29.0=+49%" | CANON TP-09 · ARITH A14 |
| 2026-11-28 | 순위 3·상위실험 3 "−75%" → "계산(미검증), 실측 4096 vs 2048 유의차 없음" | CANON L-09 · JOURNAL:215-223 |
| 2026-11-28 | "캐시 여유 ×160" → "×159.54" | CANON M-04 · ARITH A13 |
