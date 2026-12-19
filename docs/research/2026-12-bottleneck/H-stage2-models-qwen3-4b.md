# H — Stage 2 ID7: Qwen3-4B (M2)

- run: `run_inst_af82cb368efc40538611_64`
- task: `w5b · wave 6 · profile write`
- 작성일: 2026-12-03 (측정 타임스탬프는 원자료 JSON)
- 성격: **별도 컨테이너 기동 + 측정 + 원복**. 메인 vLLM만 멈춰 GPU를 비우고 `local-llm-vllm-qwen3-4b`를 띄워 8k/15k 단일 스트림 TTFT(cold/warm)와 native tool_calls를 쟀다. 끝에 메인 스택을 원복하고 `docker compose ps` + `phase2_check.py`로 확인했다.
- 판정 권한: 이 문서는 **사실 기록**이다. PASS/FAIL/BLOCKED는 `Verifier-Team-Member`가 아래 원자료 JSON을 직접 읽고 판정한다. §10의 "판정 후보"는 판정이 아니라 검증자에게 넘기는 체크리스트다.
- 원자료(모두 `docs/research/2026-12-bottleneck/data/stage2/models/qwen3-4b/`):
  - `qwen3_4b_8k.json` — Qwen3-4B, 1스트림×8k×5회 (run0 cold, run1–4 warm)
  - `qwen3_4b_15k.json` — Qwen3-4B, 1스트림×15k×5회 (컨테이너 재시작으로 캐시 클리어 후 측정, run0 cold)
  - `qwen3_4b_5x15k.json` — Qwen3-4B, 5스트림×15k×1회 (`max-num-seqs=1`)
  - `tool_calls_probe.json` — native tool_calls 프로브 (thinking/nothink 2변형)
  - `boot_facts.json`, `boot_log_redacted.txt`, `container_log_full_redacted.txt` — 부팅 사실/로그(키 마스킹)
  - `free_after_5x15k.json` — 5×15k 부하 후 free
  - `experiment_summary.json` — 위 자료 병합 요약(파생값·비교·해시)
  - `phase2_check_final.log`, `compose_ps_final.log` — 원복 후 검증
  - 스크립트: `override-qwen3-4b.yml`, `probe_native_qwen3_4b.py`, `capture_boot.py`, `dump_logs.py`, `summarize.py`

## 0. 핵심 요약

| 항목 | 값 | 원자료 |
|---|---|---|
| 부팅 | 성공, `healthy` 253.9 s (가중치 다운로드 138.75 s 포함) | `boot_facts.json` |
| dtype / KV dtype | `torch.bfloat16` / `auto` (= 16-bit) | `boot_facts.json` |
| KV 풀 | **47,760 tokens / 6.56 GiB** (144 KiB/token) | `boot_facts.json` |
| 32k 동시 수용(엔진 보고) | **1.46x** | `boot_facts.json` |
| 8k 단일 TTFT cold / warm p50 / warm p95 | **1,953.91 / 93.61 / 98.84 ms** (5회) | `qwen3_4b_8k.json` |
| 15k 단일 TTFT cold / warm p50 / warm p95 | **4,436.12 / 117.47 / 118.77 ms** (5회) | `qwen3_4b_15k.json` |
| 15k ITL p95 (최대) | 30.20 ms | `qwen3_4b_15k.json` |
| 15k tok/s (스트림) | 21.39–33.56 | `qwen3_4b_15k.json` |
| native tool_calls | **1건** (`get_weather`, 두 변형 모두) | `tool_calls_probe.json` |
| 5×15k 실행 | **5/5 성공**, seqs=1 직렬화, TTFT p95 33,214.25 ms | `qwen3_4b_5x15k.json` |
| 5×15k KV 산술 | 10.51 GiB + 가중치 7.56 GiB = **18.07 GiB** > 예산 14.34 GiB → **동시 적재 불가** | `experiment_summary.json` |
| 부하 후 free | 376 MiB (util 0.90) | `free_after_5x15k.json` |
| 라이선스 | **Apache-2.0 (상업 사용 가능)** | HF README frontmatter (2026-12-03 fetch) |
| 원복 | vLLM `healthy`, Litellm/Prometheus `Up`, phase2 **10/10 PASS** | `phase2_check_final.log` |

사실 기준 요약:
1. **Qwen3-4B는 15k 콜드 prefill에서 기존 7B보다 빠르지만 Coder-3B보다 느리다.** 같은 조건(1스트림, APC on, 콜드 캐시)에서 Qwen3-4B 15k 콜드 4,436.12 ms, 7B 콜드 5,796.01 ms → **1.31배 빠름**. CANON L-04(16,039 토큰, 6,354 ms)와도 방향이 맞다. Coder-3B 15k 콜드 3,005.22 ms보다는 느리다(3B vs 4B).
2. **8k/15k 모두 5/5 성공**, warm TTFT는 APC 이득으로 8k ~94 ms, 15k ~117 ms. cold는 각각 1,953.91 / 4,436.12 ms.
3. **native tool_calls가 1건 나온다.** Qwen3-4B chat template의 `<tool_call>{"name":...,"arguments":...}</tool_call>` 형식을 `hermes` 파서가 `message.tool_calls`로 승격했다. Coder-3B(0건)와 달리 opencode native 도구 인터페이스에서 동작한다.
4. **5×15k는 동시 적재 불가.** KV가 144 KiB/token(7B의 56 KiB/token, Coder-3B의 36 KiB/token 대비 큼)이라 5×15.3k KV 10.51 GiB + 가중치 7.56 GiB = 18.07 GiB > util 0.90 예산 14.34 GiB. 엔진 보고도 32k 1.46x(= 15k 약 3.1x)로 5 동시에 못 미친다. 실제 실행은 seqs=1 직렬화로 5/5 완료.
5. **라이선스는 Apache-2.0**으로 상업 사용이 가능하다. M1(Coder-3B, 비상업)과 달리 라이선스 관문은 통과한다. 대신 KV 비용이 커서 5×15k 동시성은 실패한다.

## 1. 방법과 통제

### 1.1 왜 별도 컨테이너인가
- 메인 vLLM(7B, util 0.90)이 GPU를 거의 다 쓰므로 두 엔진을 동시에 띄울 수 없다. 지시대로 **메인 `vllm`만 stop**해 GPU를 비우고(해제 후 free 15,401 MiB) 별도 컨테이너를 띄웠다.
- `docker compose -f infra/docker-compose.yml -f <override> up -d vllm-qwen3-4b`로 **새 서비스만** 추가했다. base 서비스·포트·환경은 건드리지 않았다.
- named volume은 메인 스택이 쓰는 `vllm-models`(실제 이름 `infra_vllm-models`)를 그대로 상속했다. 모델 가중치는 이 볼륨에 내려받았다.

### 1.2 측정 통제
- `--max-num-seqs 1`: 지시대로 가장 작은 값. 5×15k 실행은 이 값 때문에 직렬화된다(§7).
- `--max-num-batched-tokens 2048`, `--max-model-len 32768`, `--gpu-memory-utilization 0.90`, KV dtype 미설정(`auto` = bf16 16-bit).
- **prefix caching은 엔진 기본값(on)을 유지**했다. 지시가 cold/warm TTFT를 요구하므로, run 0은 prefix-cold, run 1–4는 warm이 된다. (Coder-3B 실험은 측정 통제로 APC를 껐다. 이번은 지시에 맞춰 켰다.)
- **툴 파서는 `hermes`** (가정 아님, 확인함). 근거: Qwen3-4B HF `tokenizer_config.json`의 chat_template이 `<tool_call>\n{"name": <function-name>, "arguments": <args-json-object>}\n</tool_call>`을 방출하고, tokenizer에 `<tool_call>`/`</tool_call>` 특수토큰(151657/151658)이 있다. vLLM 0.11.0 파서 목록에는 `hermes`, `qwen3_coder`, `qwen3_xml`이 있는데 `qwen3_xml`은 `<tool_call><function=…><parameter=…>` XML 형식이고 `qwen3_coder`는 Qwen3-Coder 전용이라, Qwen3-4B에는 `hermes`가 맞는다. 컨테이너에서 파서 목록 실측: `['deepseek_v3','deepseek_v31','glm45','granite','granite-20b-fc','hermes','hunyuan_a13b','internlm','jamba','kimi_k2','llama3_json','llama4_json','llama4_pythonic','longcat','minimax','mistral','openai','phi4_mini_json','pythonic','qwen3_coder','qwen3_xml','seed_oss','step3','xlam']`.
- 출력은 전부 `max_tokens=256`이다. D01의 출력 p95 1,024 조건은 **미측정**이다(§11).

### 1.3 실행 명령 (그대로)
```bat
rem 메인 vllm만 정지 (GPU 확보)
docker compose -f infra/docker-compose.yml stop vllm

rem 별도 Qwen3-4B 컨테이너 기동
docker compose -f infra/docker-compose.yml -f docs/research/2026-12-bottleneck/data/stage2/models/qwen3-4b/override-qwen3-4b.yml up -d vllm-qwen3-4b

rem 8k / 15k (키는 래퍼가 infra/.env에서 메모리로만 읽는다)
python docs/research/2026-12-bottleneck/data/stage2/models/coder3b/run_direct_vllm.py --streams 1 --prompt-tokens 8192 --max-tokens 256 --repeats 5 --no-cold-reset --vllm-container=local-llm-vllm-qwen3-4b --base-url=http://127.0.0.1:18001/v1 --vllm-base-url=http://127.0.0.1:18001 --model=local-qwen3-4b --out=.../qwen3_4b_8k.json
python docs/research/2026-12-bottleneck/data/stage2/models/coder3b/run_direct_vllm.py --streams 1 --prompt-tokens 15360 --max-tokens 256 --repeats 5 --no-cold-reset --vllm-container=local-llm-vllm-qwen3-4b --base-url=http://127.0.0.1:18001/v1 --vllm-base-url=http://127.0.0.1:18001 --model=local-qwen3-4b --out=.../qwen3_4b_15k.json

rem native tool_calls
python docs/research/2026-12-bottleneck/data/stage2/models/qwen3-4b/probe_native_qwen3_4b.py .../tool_calls_probe.json 18001

rem 5x15k + free
python docs/research/2026-12-bottleneck/data/stage2/models/coder3b/run_direct_vllm.py --streams 5 --prompt-tokens 15360 --max-tokens 256 --repeats 1 --no-cold-reset --vllm-container=local-llm-vllm-qwen3-4b --base-url=http://127.0.0.1:18001/v1 --vllm-base-url=http://127.0.0.1:18001 --model=local-qwen3-4b --out=.../qwen3_4b_5x15k.json
python docs/research/2026-12-bottleneck/data/stage2/models/coder3b/sample_free.py qwen3_4b_after_5x15k .../free_after_5x15k.json

rem 원복 (infra workdir에서 단일 명령)
docker compose -f infra/docker-compose.yml -f <override> stop vllm-qwen3-4b
docker compose -f infra/docker-compose.yml up -d vllm
```

> 15k 첫 측정은 직전 8k run이 prefix 캐시에 남아 run0 prefix hit가 0.5318이었다(진짜 cold 아님). Qwen 컨테이너를 재시작해 캐시를 비운 뒤 15k를 다시 측정했고, 기록된 `qwen3_4b_15k.json`의 run0는 prefix hit 0.0이다. 8k cold는 부팅 직후(캐시 비어 있음) 측정이라 진짜 cold다.

## 2. 부팅 사실

원자료: `boot_facts.json`, `boot_log_redacted.txt`.

| 플래그 | 값 | 비고 |
|---|---|---|
| `--model` | `Qwen/Qwen3-4B` | 비양자화 bf16 체크포인트 |
| `--served-model-name` | `local-qwen3-4b` | 18001 포트 |
| `--max-model-len` | `32768` | |
| `--max-num-seqs` | `1` | 지시대로 최소 |
| `--max-num-batched-tokens` | `2048` | |
| `--gpu-memory-utilization` | `0.90` | vLLM 기본값과 같아 non-default 목록에는 안 나옴 |
| `--kv-cache-dtype` | 미설정 → `auto` | 부팅 로그 `kv_cache_dtype=auto`, `dtype=torch.bfloat16` = 16-bit |
| prefix caching | `True` | 엔진 기본값 유지 (cold/warm 측정용) |
| tool parser | `hermes`, auto tool choice `True` | §1.2 근거 참조 |
| structured outputs | `{"backend":"xgrammar"}` | |
| image | `vllm/vllm-openai:v0.11.0` | id `sha256:014a95f21c9e…` |

부팅 수치:
- 가중치 다운로드 **138.75 s**, 로딩 **7.5552 GiB**, 엔진 초기화 **84.32 s**, 컨테이너 healthy까지 **253.9 s**.
- KV 캐시 **47,760 tokens (6.56 GiB)**, `Maximum concurrency for 32,768 tokens per request: 1.46x`.
- 6.56 GiB / 47,760 tokens = **144 KiB/token** (2·36 layers·8 kv heads·128 head_dim·2 bytes와 일치).

## 3. TTFT (단일 스트림, APC on → run0 cold / run1–4 warm)

### 3.1 8k
원자료: `qwen3_4b_8k.json`. 실제 프롬프트 토큰 8,176–8,179(명목 8,192). 5회 전부 성공.

| 회차 | TTFT ms | prefix hit | ITL p95 ms | tok/s |
|---|---:|---:|---:|---:|
| 1 (cold) | 1,953.91 | 0.0000 | 27.62 | 29.06 |
| 2 | 92.55 | 0.9949 | 27.58 | 36.78 |
| 3 | 94.67 | 0.9950 | 27.60 | 36.75 |
| 4 | 90.12 | 0.9967 | 27.54 | 36.79 |
| 5 | 99.58 | 0.9951 | 27.49 | 36.79 |
| **cold / warm p50 / warm p95** | **1,953.91 / 93.61 / 98.84** | warm 0.9954 | 최대 27.62 | 29.06–36.79 |

### 3.2 15k
원자료: `qwen3_4b_15k.json`. 실제 프롬프트 토큰 15,305–15,307(명목 15,360). 컨테이너 재시작 직후 측정해 run0 prefix hit 0.0. 5회 전부 성공.

| 회차 | TTFT ms | prefix hit | ITL p95 ms | tok/s |
|---|---:|---:|---:|---:|
| 1 (cold) | 4,436.12 | 0.0000 | 30.20 | 21.39 |
| 2 | 100.99 | 0.9978 | 30.15 | 33.56 |
| 3 | 118.09 | 0.9978 | 30.07 | 33.49 |
| 4 | 118.89 | 0.9978 | 30.19 | 33.48 |
| 5 | 116.84 | 0.9978 | 30.13 | 33.48 |
| **cold / warm p50 / warm p95** | **4,436.12 / 117.47 / 118.77** | warm 0.9978 | 최대 30.20 | 21.39–33.56 |

8k→15k 콜드 TTFT는 1,953.91→4,436.12 ms(2.27배)로, 토큰 증가(1.87배)보다 조금 크다. warm은 APC 이득으로 100 ms 안팎이다.

## 4. 비교 (콜드 15k)

- CANON L-04: 16,039 토큰 단일 요청 TTFT **6,354 ms** (`docs/CANON.md:39`).
- Coder-3B run의 7B 직접 측정(`../coder3b/baseline7b_15k.json`): 15,306 토큰, APC on, 콜드(1회차) **5,796.01 ms**.
- Qwen3-4B 15k 콜드: **4,436.12 ms** (`qwen3_4b_15k.json`).
  - 7B 콜드 / Qwen3 콜드 = **1.307배** (Qwen3-4B가 7B보다 빠름).
  - CANON 6,354 / Qwen3 4,436 = 1.43배.
- Coder-3B 15k 콜드 3,005.22 ms 대비 Qwen3-4B는 1.48배 느리다(3B vs 4B + KV 144 vs 36 KiB/token).
- warm 비교는 APC 조건이 같지만(둘 다 APC on) 서로 다른 실행·프롬프트라 참고값이다: 7B warm p50 85.59 ms, Qwen3 warm p50 117.47 ms.

## 5. Native tool_calls

원자료: `tool_calls_probe.json`. 프로브는 `.opencode/state/agentic-r8/c01/tools/probe_native.py`를 이 Task용으로 최소 수정한 것이다(모델명 `local-qwen3-4b`, 키는 `infra/.env`에서 메모리로만 읽음).

| 항목 | 값 |
|---|---|
| `GET /v1/models` | 200, `local-qwen3-4b` |
| 일반 chat (`enable_thinking=false`) | 200, content 비어 있지 않음 |
| tools, `/no_think` (thinking_default 변형) | 200, `message.tool_calls` **1** |
| tools, `/no_think` + `chat_template_kwargs={"enable_thinking": false}` | 200, `message.tool_calls` **1** |
| 이름 | `get_weather` (두 변형 모두) |

- Qwen3-4B는 도구 호출을 `<tool_call>\n{"name": "get_weather", "arguments": {"city": "Seoul"}}\n</tool_call>`로 방출했고, `hermes` 파서가 이를 native `message.tool_calls`로 승격했다. 두 변형 모두 1건.
- Qwen3는 thinking 기본이므로 프롬프트에 `/no_think` 소프트 스위치를 넣었고, 두 번째 변형은 `chat_template_kwargs`로 하드 off 했다. thinking_default 변형의 content 선두에는 빈 `<think>\n\n</think>\n\n`가 남았다(소프트 스위치로 thinking 내용은 비었음).
- Coder-3B(0건, 텍스트 JSON만)와 달리 **native 도구 인터페이스에서 동작**한다.

## 6. 라이선스

- 모델 카드 frontmatter: `license: apache-2.0`, `license_link: https://huggingface.co/Qwen/Qwen3-4B/blob/main/LICENSE`
  (https://huggingface.co/Qwen/Qwen3-4B/raw/main/README.md, 2026-12-03 fetch). Evidence: `license: apache-2.0`.
- 저장소 근거: `D-models.md:26` (M2 Qwen3-4B = Apache-2.0).
- 결론: **상업 사용 가능**. M1(Coder-3B, Qwen Research 비상업)과 달리 라이선스 관문은 통과한다.

## 7. 5×15k 적재 가능성

원자료: `qwen3_4b_5x15k.json`, `free_after_5x15k.json`, `boot_facts.json`.

- **산술**: KV/token 144 KiB × 15,307 × 5 = **10.51 GiB**. 가중치 7.5552 GiB를 더하면 **18.07 GiB**. util 0.90 예산 **14.34 GiB**를 넘는다(초과 3.73 GiB). → **5×15k 동시 적재 불가**.
- **엔진 보고**: 32,768 토큰 요청 기준 최대 동시 **1.46x**. 15k 기준으로도 약 3.1x라 5 동시에 못 미친다.
- **실행**: `max-num-seqs=1`이라 5개가 **순차** 처리됐다. 5/5 성공, TTFT 27,141.99 / 4,434.18 / 19,602.45 / 12,014.52 / 34,732.32 ms, p95 33,214.25 ms. KV peak 32.44%(한 번에 1개만 적재). 첫 요청 cold(prefix hit 0), 이후 동일 prefix 재사용으로 전체 hit ratio 0.798.
- **부하 후 free 376 MiB** (util 0.90). ID7 합격선에는 free 조건이 없지만, 1,024 MiB 게이트를 쓰는 다른 실험과는 충돌한다.
- 즉 **"5×15k가 KV에 동시에 들어가는가"는 실패**, **"seqs=5로 동시에 돌렸을 때의 TTFT"는 미측정**이다.

## 8. 원복과 최종 검증

- Qwen3-4B 컨테이너는 **stop**했고 삭제하지 않았다(로그 보존). 최종 상태는 `exited`.
- 메인 스택은 infra workdir에서 `docker compose up -d vllm`로 복구했다. `local-llm-vllm` healthy 40.8 s.
- `compose_ps_final.log`: `local-llm-vllm` **Up (healthy)**, `local-llm-litellm` Up, `local-llm-prometheus` Up.
- `phase2_check_final.log`: **RESULT: OK (10 pass, 0 fail, 0 skip)**, exit 0.
  - P01 config, P02 3서비스/vllm healthy, P03 GPU, P04–P07 LiteLLM 200/stream/401/동일 content, P08 metrics+Prometheus, P09 5/5 동시+6번째 200, P10 `memory.used=15,479 ≤16,000`.
- 금지 준수: 커밋·푸시·강제 리셋·볼륨 삭제 없음. 모델 학습·양자화 없음. 운영 기본값 영구 변경 없음(임시 컨테이너만 사용). 5×32k·fp8 KV·TP=2·모델 교체는 결정하지 않았다.

## 9. 메타

| 항목 | 값 |
|---|---|
| git_sha | `f04d2acd3fa3bf2e989a9663f6c40e72d4266ec4` (`boot_facts.json` / `experiment_summary.json`) |
| measure_5stream_v3.py sha256 | `c7a5f4421b2a820d72a243e515b54d43df6081db1aad8812c339e4849e67fdbb` |
| override sha256 | `2a1b36ab56ae8cac4fbb93b32243f6e0652b3952395991074dc24032b885498d` |
| probe sha256 | `398d0c5289a199fc5e303962ed094be8cde56fab557136ddf67664d4b08ee3a6` |
| image | `vllm/vllm-openai:v0.11.0`, id `sha256:014a95f21c9e…` |
| GPU | RTX 5060 Ti 16,311 MiB, driver 610.88, cc 12.0 |
| 포트 | 호스트 18001 → 컨테이너 8000 |
| 측정 시각 | 각 JSON의 `timestamp` / `captured_at` |

## 10. 판정 후보 (Verifier-Team-Member가 원자료로 판정)

계획 ID7 합격선(`H-stage2-plan-evidence.md:40`, 원문 `JOURNAL.md:195`) 대비:

| 조건 | 임계 | 측정 | 후보 |
|---|---|---|---|
| 기동 | 성공 + healthy | healthy 253.9 s | **PASS** |
| 8k/15k 단일 TTFT | baseline 대비 prefill 개선 | 15k 콜드 4,436 ms vs 7B 콜드 5,796 ms (1.31x) | **PASS** |
| native tool_calls JSON 유효 | `message.tool_calls` ≥ 1 | **1** (`get_weather`) | **PASS** |
| 라이선스 적합 | 상업 사용 가능 | **Apache-2.0** | **PASS** |
| 5×15k 적재 | KV에 5개 동시 적재 | 산술 18.07/14.34 GiB, 엔진 1.46x(32k) → **불가** | **FAIL(동시 적재)** / 직렬 5/5는 통과 |

이 문서는 후보만 제시한다. 최종 PASS/FAIL/BLOCKED는 검증자가 `tool_calls_probe.json`, `qwen3_4b_15k.json`, `boot_facts.json`, README/LICENSE 원문을 직접 읽어 정한다.

## 11. 한계 · 미측정 (명시)

- **5×15k 동시 실행 미측정**: `max-num-seqs=1`이라 직렬화됐다. seqs=5에서의 TTFT·KV peak는 미측정이다. 산술·엔진 보고상 동시 적재는 불가.
- **출력 1,024 토큰 미측정**: 전부 `max_tokens=256`. ITL p95·tok/s는 256 기준이다.
- **APC on**: 이번 Qwen3 측정은 cold/warm을 위해 APC를 켰다(엔진 기본). Coder-3B(APC off)와는 조건이 다르므로 콜드끼리 비교했다.
- **warm 비교는 참고값**: 7B warm 85.59 ms vs Qwen3 117.47 ms는 같은 APC on이지만 다른 실행·프롬프트다.
- **free 376 MiB**: util 0.90의 부하 후 값. 데스크톱 VRAM 공유로 세션마다 흔들린다.
- **첫 15k 측정 폐기**: 8k prefix 잔재로 run0가 진짜 cold가 아니어서 컨테이너 재시작 후 재측정했다. 기록된 15k 파일은 prefix hit 0.0에서 시작한다.
- 5×32k, fp8 KV, TP=2, 모델 교체는 이번 Task 범위 밖이며 측정·결정하지 않았다.

## 12. 보안 메모

- `infra/.env` 값과 API 키를 문서·JSON·보고에 쓰지 않았다. 키는 `run_direct_vllm.py`/`probe_native_qwen3_4b.py`가 `infra/.env`에서 **메모리로만** 읽고, 하네스가 에러 문자열에서 마스킹한다.
- vLLM v0.11.0 기동 로그의 `non-default args` 줄이 `--api-key`를 평문으로 출력한다. 저장한 로그는 `api_key` 필드를 `***`로 치환했다(`boot_log_redacted.txt`, `container_log_full_redacted.txt`). 원본 컨테이너 로그에는 키가 남아 있으므로 접근 제한을 권고한다.
