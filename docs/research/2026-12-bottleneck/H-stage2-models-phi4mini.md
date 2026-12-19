# H — Stage 2 ID7: Phi-4-mini-instruct (M3)

- run: `run_inst_af82cb368efc40538611_64`
- task: `w5c · wave 7 · profile write`
- 작성일: 2026-12-03 (측정 타임스탬프는 원자료 JSON)
- 성격: **별도 컨테이너 기동 + 측정 + 원복**. 메인 vLLM만 멈춰 GPU를 비우고 `local-llm-vllm-phi4mini`를 띄워 8k/15k 단일 스트림 TTFT(cold/warm)와 native tool_calls를 쟀다. 끝에 메인 스택을 원복하고 `docker compose ps` + `phase2_check.py`로 확인했다.
- 판정 권한: 이 문서는 **사실 기록**이다. PASS/FAIL/BLOCKED는 `Verifier-Team-Member`가 아래 원자료 JSON을 직접 읽고 판정한다. §10의 "판정 후보"는 판정이 아니라 검증자에게 넘기는 체크리스트다.
- 원자료(모두 `docs/research/2026-12-bottleneck/data/stage2/models/phi4mini/`):
  - `phi4mini_8k.json` — Phi-4-mini, 1스트림×8k×5회 (run0 cold, run1–4 warm)
  - `phi4mini_15k.json` — Phi-4-mini, 1스트림×15k×5회 (컨테이너 재시작으로 캐시 클리어 후 측정, run0 cold)
  - `phi4mini_5x15k.json` — Phi-4-mini, 5스트림×15k×1회 (`max-num-seqs=1`)
  - `tool_calls_probe.json` — native tool_calls 프로브 (tool_choice auto/required 2변형)
  - `boot_facts.json`, `boot_log_redacted.txt`, `container_log_full_redacted.txt` — 부팅 사실/로그(키 마스킹)
  - `free_after_5x15k.json` — 5×15k 부하 후 free
  - `experiment_summary.json` — 위 자료 병합 요약(파생값·비교·해시)
  - `phase2_check_final.log`, `compose_ps_final.log` — 원복 후 검증
  - 스크립트: `override-phi4mini.yml`, `tool_chat_template_phi4_mini.jinja`, `probe_native_phi4mini.py`, `capture_boot.py`, `dump_logs.py`, `summarize.py`
  - 재사용: `../coder3b/run_direct_vllm.py`, `../coder3b/wait_healthy.py`, `../coder3b/sample_free.py`, `../coder3b/baseline7b_15k.json`

## 0. 핵심 요약

| 항목 | 값 | 원자료 |
|---|---|---|
| 부팅 | 성공, `healthy` 220.3 s (가중치 다운로드 128.46 s 포함) | `boot_facts.json` |
| dtype / KV dtype | `torch.bfloat16` / `auto` (= 16-bit) | `boot_facts.json` |
| KV 풀 | **57,024 tokens / 6.96 GiB** (~128 KiB/token) | `boot_facts.json` |
| 32k 동시 수용(엔진 보고) | **1.74x** | `boot_facts.json` |
| 8k 단일 TTFT cold / warm p50 / warm p95 | **1,605.76 / 83.09 / 88.08 ms** (5회) | `phi4mini_8k.json` |
| 15k 단일 TTFT cold / warm p50 / warm p95 | **3,541.76 / 102.64 / 107.04 ms** (5회) | `phi4mini_15k.json` |
| 15k ITL p95 (최대) | 36.74 ms | `phi4mini_15k.json` |
| 15k tok/s (스트림) | 20.12–27.60 | `phi4mini_15k.json` |
| native tool_calls | **1건** (`get_weather`, auto·required 두 변형 모두) | `tool_calls_probe.json` |
| 5×15k 실행 | **5/5 성공**, seqs=1 직렬화, TTFT p95 35,229.14 ms | `phi4mini_5x15k.json` |
| 5×15k KV 산술 | 9.343 GiB + 가중치 7.1694 GiB = **16.512 GiB** > 예산 14.336 GiB → **동시 적재 불가** | `experiment_summary.json` |
| 부하 후 free | 368 MiB (util 0.90) | `free_after_5x15k.json` |
| 라이선스 | **MIT (상업 사용 가능)** | HF README frontmatter (2026-12-03 fetch) |
| 원복 | vLLM `healthy`, Litellm/Prometheus `Up`, phase2 **10/10 PASS** | `phase2_check_final.log` |

사실 기준 요약:
1. **Phi-4-mini는 15k 콜드 prefill에서 7B보다 빠르다.** 같은 조건(1스트림, APC on, 콜드 캐시)에서 Phi-4-mini 15k 콜드 **3,541.76 ms**, 7B 콜드 **5,796.01 ms** → **1.64배 빠름**. CANON L-04(16,039 토큰, 6,354 ms)와 비교하면 **1.79배**다. 단 L-04는 웜 측정이라 방향 비교다(§4).
2. **8k/15k 모두 5/5 성공**, warm TTFT는 APC 이득으로 8k ~88 ms, 15k ~107 ms. cold는 각각 1,605.76 / 3,541.76 ms.
3. **native tool_calls가 1건 나온다.** vLLM 0.11.0 전용 파서 `phi4_mini_json`(정규식 `functools[...]`)과 vLLM 예제 템플릿 `tool_chat_template_phi4_mini.jinja`를 같이 써서 `message.tool_calls`로 승격됐다. Coder-3B(0건)와 달리 opencode native 도구 인터페이스에서 동작한다.
4. **5×15k는 동시 적재 불가.** KV가 ~128 KiB/token이라 5×15.3k KV 9.343 GiB + 가중치 7.1694 GiB = 16.512 GiB > util 0.90 예산 14.336 GiB. 엔진 보고도 32k 1.74x(= 15k 약 3.7x)로 5 동시에 못 미친다. 실제 실행은 seqs=1 직렬화로 5/5 완료.
5. **라이선스는 MIT**로 상업 사용이 가능하다. M1(Coder-3B, 비상업)과 달리 라이선스 관문은 통과한다.

## 1. 방법과 통제

### 1.1 왜 별도 컨테이너인가
- 메인 vLLM(7B, util 0.90)이 GPU를 거의 다 쓰므로 두 엔진을 동시에 띄울 수 없다. 지시대로 **메인 `vllm`만 stop**해 GPU를 비우고 별도 컨테이너를 띄웠다.
- `docker compose -f infra/docker-compose.yml -f <override> up -d vllm-phi4mini`로 **새 서비스만** 추가했다. base 서비스·포트·환경은 건드리지 않았다.
- named volume은 메인 스택이 쓰는 `vllm-models`(실제 이름 `infra_vllm-models`)를 그대로 상속했다. 모델 가중치는 이 볼륨에 내려받았다.

### 1.2 측정 통제
- `--max-num-seqs 1`: 지시대로 가장 작은 값. 5×15k 실행은 이 값 때문에 직렬화된다(§7).
- `--max-num-batched-tokens 2048`, `--max-model-len 32768`, `--gpu-memory-utilization 0.90`, KV dtype 미설정(`auto` = bf16 16-bit).
- **prefix caching은 엔진 기본값(on)을 유지**했다. 지시가 cold/warm TTFT를 요구하므로, run 0은 prefix-cold, run 1–4는 warm이 된다.
- **툴 파서는 `phi4_mini_json`** (가정 아님, 이미지에서 확인). 근거:
  - vLLM 0.11.0 이미지의 `vllm/entrypoints/openai/tool_parsers/phi4mini_tool_parser.py:23`가 `@ToolParserManager.register_module("phi4_mini_json")`로 등록한다.
  - 같은 파일 line 53의 비스트리밍 추출 정규식은 `r'functools\[(.*?)\]'`이다.
  - vLLM `main`의 `tests/tool_parsers/test_phi4mini_tool_parser.py`가 기대 출력으로 `functools[{"name": "get_weather", "arguments": {"city": "Tokyo"}}]`를 쓴다 (2026-12-03 fetch).
  - vLLM `examples/tool_chat_template_phi4_mini.jinja`(v0.11.0)가 모델에 `functools[{"name":..., "arguments":...}, ...]` 형식을 지시한다.
  - **hermes가 아닌 이유**: HF `tokenizer_config.json`의 기본 chat_template은 도구를 `<|tool|>...</|tool|>`로 감쌀 뿐 출력 토큰 형식을 `functools[...]`로 강제하지 않는다. `hermes`는 `<tool_call>...</tool_call>`을 기대하므로 기본 템플릿과도, `functools[...]`와도 맞지 않는다. 그래서 vLLM 예제 템플릿을 `--chat-template`으로 주입하고 전용 파서를 썼다.
- 이미지의 파서 목록 실측(컨테이너 내 `tool_parsers/` 디렉터리): `deepseekv3`, `deepseekv31`, `glm4_moe`, `granite`, `granite_20b_fc`, `hermes`, `hunyuan_a13b`, `internlm2`, `jamba`, `kimi_k2`, `llama4_pythonic`, `llama`, `longcat`, `minimax`, `mistral`, `openai`, `phi4mini`, `pythonic`, `qwen3coder`, `qwen3xml`, `seed_oss`, `step3`, `xlam` (`phi4mini_tool_parser.py` 파일 존재 확인).
- 출력은 전부 `max_tokens=256`이다. D01의 출력 p95 1,024 조건은 **미측정**이다(§11).

### 1.3 실행 명령 (그대로)
```bat
rem 메인 vllm만 정지 (GPU 확보)
docker compose -f infra/docker-compose.yml stop vllm

rem 별도 Phi-4-mini 컨테이너 기동
docker compose -f infra/docker-compose.yml -f docs/research/2026-12-bottleneck/data/stage2/models/phi4mini/override-phi4mini.yml up -d vllm-phi4mini

rem 8k / 15k (키는 래퍼가 infra/.env에서 메모리로만 읽는다)
python docs/research/2026-12-bottleneck/data/stage2/models/coder3b/run_direct_vllm.py --streams 1 --prompt-tokens 8192 --max-tokens 256 --repeats 5 --no-cold-reset --vllm-container=local-llm-vllm-phi4mini --base-url=http://127.0.0.1:18002/v1 --vllm-base-url=http://127.0.0.1:18002 --model=local-phi4-mini --out=.../phi4mini_8k.json

rem 15k 전 컨테이너 재시작으로 prefix 캐시 클리어
docker restart local-llm-vllm-phi4mini
python .../wait_healthy.py local-llm-vllm-phi4mini 600
python .../run_direct_vllm.py --streams 1 --prompt-tokens 15360 --max-tokens 256 --repeats 5 --no-cold-reset --vllm-container=local-llm-vllm-phi4mini --base-url=http://127.0.0.1:18002/v1 --vllm-base-url=http://127.0.0.1:18002 --model=local-phi4-mini --out=.../phi4mini_15k.json

rem native tool_calls
python docs/research/2026-12-bottleneck/data/stage2/models/phi4mini/probe_native_phi4mini.py .../tool_calls_probe.json 18002

rem 5x15k + free
python .../run_direct_vllm.py --streams 5 --prompt-tokens 15360 --max-tokens 256 --repeats 1 --no-cold-reset --vllm-container=local-llm-vllm-phi4mini --base-url=http://127.0.0.1:18002/v1 --vllm-base-url=http://127.0.0.1:18002 --model=local-phi4-mini --out=.../phi4mini_5x15k.json
python .../sample_free.py phi4mini_after_5x15k .../free_after_5x15k.json

rem 원복
docker compose -f infra/docker-compose.yml -f <override> stop vllm-phi4mini
docker compose -f infra/docker-compose.yml up -d vllm
```

> 8k는 부팅 직후(캐시 비어 있음) 측정라 진짜 cold(prefix hit 0.0)다. 15k는 직전 8k run의 prefix 잔재를 피하려고 컨테이너를 재시작한 뒤 측정했고, 기록된 `phi4mini_15k.json`의 run0는 prefix hit 0.0이다.

## 2. 부팅 사실

원자료: `boot_facts.json`, `boot_log_redacted.txt`.

| 플래그 | 값 | 비고 |
|---|---|---|
| `--model` | `microsoft/Phi-4-mini-instruct` | 비양자화 bf16 체크포인트 |
| `--served-model-name` | `local-phi4-mini` | 18002 포트 |
| `--max-model-len` | `32768` | |
| `--max-num-seqs` | `1` | 지시대로 최소 |
| `--max-num-batched-tokens` | `2048` | |
| `--gpu-memory-utilization` | `0.90` | vLLM 기본값과 같아 non-default 목록에는 안 나옴 |
| `--kv-cache-dtype` | 미설정 → `auto` | 부팅 로그 `kv_cache_dtype=auto`, `dtype=torch.bfloat16` = 16-bit |
| prefix caching | `True` | 엔진 기본값 유지 (cold/warm 측정용) |
| tool parser | `phi4_mini_json`, auto tool choice `True` | §1.2 근거 |
| chat template | `/templates/tool_chat_template_phi4_mini.jinja` | vLLM 예제 템플릿 마운트 |
| structured outputs | `{"backend":"xgrammar"}` | |
| image | `vllm/vllm-openai:v0.11.0` | id `sha256:014a95f21c9e…` |

부팅 수치:
- 가중치 다운로드 **128.46 s**, 로딩 **7.1694 GiB** (133.64 s), 엔진 초기화 **57.56 s**, 컨테이너 healthy까지 **220.3 s**.
- KV 캐시 **57,024 tokens (6.96 GiB)**, `Maximum concurrency for 32,768 tokens per request: 1.74x`.
- 6.96 GiB / 57,024 tokens = **127.98 KiB/token** (2·32 layers·8 kv heads·128 head_dim·2 bytes = 131,072 B = 128 KiB와 일치).

## 3. TTFT (단일 스트림, APC on → run0 cold / run1–4 warm)

### 3.1 8k
원자료: `phi4mini_8k.json`. 실제 프롬프트 토큰 8,171–8,174(명목 8,192). 5회 전부 성공.

| 회차 | TTFT ms | prefix hit | ITL p95 ms | tok/s |
|---|---:|---:|---:|---:|
| 1 (cold) | 1,605.76 | 0.0000 | 29.38 | 28.59 |
| 2 | 88.86 | 0.9973 | 29.45 | 34.36 |
| 3 | 83.64 | 0.9972 | 29.37 | 34.38 |
| 4 | 82.54 | 0.9969 | 29.45 | 34.31 |
| 5 | 80.10 | 0.9969 | 29.43 | 34.47 |
| **cold / warm p50 / warm p95** | **1,605.76 / 83.09 / 88.08** | warm 0.9971 | 최대 29.45 | 28.59–34.47 |

### 3.2 15k
원자료: `phi4mini_15k.json`. 실제 프롬프트 토큰 15,301–15,304(명목 15,360). 컨테이너 재시작 직후 측정해 run0 prefix hit 0.0. 5회 전부 성공.

| 회차 | TTFT ms | prefix hit | ITL p95 ms | tok/s |
|---|---:|---:|---:|---:|
| 1 (cold) | 3,541.76 | 0.0000 | 36.61 | 20.12 |
| 2 | 100.92 | 0.9977 | 36.68 | 27.55 |
| 3 | 107.52 | 0.9978 | 36.64 | 27.53 |
| 4 | 104.36 | 0.9978 | 36.74 | 27.53 |
| 5 | 83.39 | 0.9979 | 36.70 | 27.60 |
| **cold / warm p50 / warm p95** | **3,541.76 / 102.64 / 107.04** | warm 0.9978 | 최대 36.74 | 20.12–27.60 |

8k→15k 콜드 TTFT는 1,605.76→3,541.76 ms(2.21배)로, 토큰 증가(1.87배)보다 조금 크다. warm은 APC 이득으로 110 ms 안팎이다.

## 4. 비교 (콜드 15k)

- 같은 하네스·같은 조건(1스트림, APC on, 콜드 run0)의 7B 직접 측정: 15,306 토큰, **5,796.01 ms** (`../coder3b/baseline7b_15k.json`, run0 prefix hit 0.0010).
- Phi-4-mini 15k 콜드: **3,541.76 ms** (`phi4mini_15k.json`).
  - 7B 콜드 / Phi-4-mini 콜드 = **1.636배** (Phi-4-mini가 7B보다 빠름).
- CANON L-04: 16,039 토큰 단일 요청 **6,354 ms** (`docs/CANON.md:39`). L-04는 **웜** TTFT이고 nonce로 cache를 회피한 측정이다. 우리 값은 **콜드**이므로 방향 비교다.
  - CANON 6,354 / Phi-4-mini 3,541.76 = **1.794배**.
- 참고(별도 실행): Qwen3-4B 15k 콜드 4,436.12 ms(`../qwen3-4b/qwen3_4b_15k.json`). Phi-4-mini가 그보다 빠르다.

## 5. Native tool_calls

원자료: `tool_calls_probe.json`. 프로브는 `../qwen3-4b/probe_native_qwen3_4b.py`를 이 Task용으로 최소 수정한 것이다(모델명 `local-phi4-mini`, thinking 변형 제거, tool_choice auto/required 2변형, 키는 `infra/.env`에서 메모리로만 읽음).

| 항목 | 값 |
|---|---|
| `GET /v1/models` | 200, `local-phi4-mini` |
| 일반 chat | 200, content 비어 있지 않음 |
| tools, `tool_choice=auto` | 200, `message.tool_calls` **1**, `finish_reason=tool_calls` |
| tools, `tool_choice=required` | 200, `message.tool_calls` **1**, `finish_reason=stop` |
| 이름 | `get_weather` (두 변형 모두) |
| `native_tool_calls_max` | **1** |

- 모델은 `functools[{"name": "get_weather", "arguments": {...}}]` 형식으로 방출했고, `phi4_mini_json` 파서가 이를 native `message.tool_calls`로 승격했다.
- `tool_choice=required`는 Python 프론트엔드에서 `functools[...]` 문법을 강제하므로, auto에서 한 번 더 보강하는 변형이다. 둘 다 1건.
- Coder-3B(0건, 텍스트 JSON만)와 달리 **native 도구 인터페이스에서 동작**한다.

## 6. 라이선스

- 모델 카드 frontmatter: `license: mit`, `license_link: https://huggingface.co/microsoft/Phi-4-mini-instruct/resolve/main/LICENSE`
  (https://huggingface.co/microsoft/Phi-4-mini-instruct/raw/main/README.md, 2026-12-03 fetch). Evidence: `license: mit`.
- 카드 본문: "The model is licensed under the MIT license."
- 저장소 근거: `sources/models/S03-phi-4-mini-instruct.md:16-17` ("The model is licensed under the MIT license."), `D-models.md` (M3 = MIT), `H-stage2-plan-evidence.md:156` (M3 Phi-4-mini = MIT).
- 결론: **상업 사용 가능**. M1(Coder-3B, Qwen Research 비상업)과 달리 라이선스 관문은 통과한다.

## 7. 5×15k 적재 가능성

원자료: `phi4mini_5x15k.json`, `free_after_5x15k.json`, `boot_facts.json`, `experiment_summary.json`.

- **산술**: KV/token **128 KiB** × 15,307 × 5 = **9.343 GiB**. 가중치 7.1694 GiB를 더하면 **16.512 GiB**. util 0.90 예산 **14.336 GiB**를 넘는다(초과 2.176 GiB). → **5×15k 동시 적재 불가**.
- **엔진 보고**: 32,768 토큰 요청 기준 최대 동시 **1.74x** → 15,307 토큰 기준 약 **3.72x**라 5 동시에 못 미친다.
- **실행**: `max-num-seqs=1`이라 5개가 **순차** 처리됐다. 5/5 성공, TTFT 18,614.52 / 9,371.48 / 37,077.26 / 109.39 / 27,836.65 ms, p95 **35,229.14 ms**. queue p95 40.00 s. KV peak 27.21%(한 번에 1개만 적재). 첫 요청 cold(prefix hit 0), 이후 동일 prefix 재사용으로 전체 hit ratio 0.9979.
- **부하 후 free 368 MiB** (util 0.90). ID7 합격선에는 free 조건이 없지만, 1,024 MiB 게이트를 쓰는 다른 실험과는 충돌한다.
- 즉 **"5×15k가 KV에 동시에 들어가는가"는 실패**, **"seqs=5로 동시에 돌렸을 때의 TTFT"는 미측정**이다.

## 8. 원복과 최종 검증

- Phi-4-mini 컨테이너는 **stop**했고 삭제하지 않았다(로그 보존). 최종 상태는 `exited`.
- 메인 스택은 infra workdir에서 `docker compose up -d vllm`로 복구했다. `local-llm-vllm` healthy **40.8 s**.
- `compose_ps_final.log`: `local-llm-vllm` **Up (healthy)**, `local-llm-litellm` Up, `local-llm-prometheus` Up.
- `phase2_check_final.log`: **RESULT: OK (10 pass, 0 fail, 0 skip)**, exit 0.
  - P01 config, P02 3서비스/vllm healthy, P03 GPU, P04–P07 LiteLLM 200/stream/401/동일 content, P08 metrics+Prometheus, P09 5/5 동시+6번째 200, P10 `memory.used=15,499 ≤16,000`.
- 금지 준수: 커밋·푸시·강제 리셋·볼륨 삭제 없음. 모델 학습·양자화 없음. 운영 기본값 영구 변경 없음(임시 컨테이너만 사용). 5×32k·fp8 KV·TP=2·모델 교체는 결정하지 않았다.

## 9. 메타

| 항목 | 값 |
|---|---|
| git_sha | `f04d2acd3fa3bf2e989a9663f6c40e72d4266ec4` (`boot_facts.json` / `experiment_summary.json`) |
| measure_5stream_v3.py sha256 | `c7a5f4421b2a820d72a243e515b54d43df6081db1aad8812c339e4849e67fdbb` |
| override sha256 | `f8d115da762bfb1f43209888b6485b20ebec83be5e3a4209d8d8abc79035cfe8` |
| probe sha256 | `cb5c4b4211cb6d82f0bab25b330450c560d846648c9de9ac41ae17204bd6652c` |
| chat template sha256 | `525d85a4beb6f5252d22cb06677c54d1a90b44340bd361863c4be87bc07bb4a7` |
| image | `vllm/vllm-openai:v0.11.0`, id `sha256:014a95f21c9e…` |
| GPU | RTX 5060 Ti 16,311 MiB, driver 610.88, cc 12.0 |
| 포트 | 호스트 18002 → 컨테이너 8000 |
| 측정 시각 | 각 JSON의 `timestamp` / `captured_at` |
| 파일 해시 | `experiment_summary.json`의 `file_sha256` |

## 10. 판정 후보 (Verifier-Team-Member가 원자료로 판정)

계획 ID7 합격선(`H-stage2-plan-evidence.md:114`, 원문 `JOURNAL.md:195`) = "baseline 대비 prefill TTFT 개선 + tool_calls JSON 유효 + 라이선스 적합".

| 조건 | 임계 | 측정 | 후보 |
|---|---|---|---|
| 기동 | 성공 + healthy | healthy 220.3 s | **PASS** |
| 8k/15k 단일 TTFT | baseline 대비 prefill 개선 | 15k 콜드 3,541.76 ms vs 7B 콜드 5,796.01 ms (1.64x), vs CANON L-04 6,354 ms (1.79x) | **PASS** |
| native tool_calls JSON 유효 | `message.tool_calls` ≥ 1 | **1** (`get_weather`, auto·required) | **PASS** |
| 라이선스 적합 | 상업 사용 가능 | **MIT** | **PASS** |
| 5×15k 적재 | KV에 5개 동시 적재 | 산술 16.512/14.336 GiB, 엔진 1.74x(32k) → **불가** | **FAIL(동시 적재)** / 직렬 5/5는 통과 |

이 문서는 후보만 제시한다. 최종 PASS/FAIL/BLOCKED는 검증자가 `tool_calls_probe.json`, `phi4mini_15k.json`, `boot_facts.json`, README/LICENSE 원문을 직접 읽어 정한다.

## 11. 한계 · 미측정 (명시)

- **5×15k 동시 실행 미측정**: `max-num-seqs=1`이라 직렬화됐다. seqs=5에서의 TTFT·KV peak는 미측정이다. 산술·엔진 보고상 동시 적재는 불가.
- **출력 1,024 토큰 미측정**: 전부 `max_tokens=256`. ITL p95·tok/s는 256 기준이다.
- **APC on**: cold/warm을 위해 APC를 켰다(엔진 기본). 콜드끼리 비교했다.
- **warm 비교는 참고값**: 7B warm p50 85.59 ms vs Phi-4-mini 102.64 ms는 같은 APC on이지만 모델·프롬프트가 다르다.
- **CANON L-04는 웜**: 6,354 ms는 웜 측정이라 우리 콜드 값과 조건이 다르다. 방향 비교로만 쓴다.
- **free 368 MiB**: util 0.90의 부하 후 값. 데스크톱 VRAM 공유로 세션마다 흔들린다.
- **tool_calls는 1회 프로브**: auto/required 각 1회. 반복 성공률은 미측정.
- 5×32k, fp8 KV, TP=2, 모델 교체는 이번 Task 범위 밖이며 측정·결정하지 않았다.

## 12. 보안 메모

- `infra/.env` 값과 API 키를 문서·JSON·보고에 쓰지 않았다. 키는 `run_direct_vllm.py`/`probe_native_phi4mini.py`가 `infra/.env`에서 **메모리로만** 읽고, 하네스가 에러 문자열에서 마스킹한다.
- vLLM v0.11.0 기동 로그의 `non-default args` 줄이 `--api-key`를 평문으로 출력한다. 저장한 로그는 `api_key` 필드를 `***`로 치환했다(`boot_log_redacted.txt`, `container_log_full_redacted.txt`). 원본 컨테이너 로그에는 키가 남아 있으므로 접근 제한을 권고한다.
