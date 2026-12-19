# H — Stage 2 ID7: Qwen2.5-Coder-3B-Instruct (M1)

- run: `run_inst_af82cb368efc40538611_64`
- task: `w5a · wave 5 · profile write`
- 작성일: 2026-12-03 (측정 타임스탬프는 원자료 JSON)
- 성격: **별도 컨테이너 기동 + 측정 + 원복**. 메인 vLLM만 멈춰 GPU를 비우고 `local-llm-vllm-coder3b`를 띄워 8k/15k 단일 스트림 TTFT와 native tool_calls를 쟀다. 끝에 메인 스택을 원복하고 `docker compose ps` + `phase2_check.py`로 확인했다.
- 판정 권한: 이 문서는 **사실 기록**이다. PASS/FAIL/BLOCKED는 `Verifier-Team-Member`가 아래 원자료 JSON을 직접 읽고 판정한다. §10의 "판정 후보"는 판정이 아니라 검증자에게 넘기는 체크리스트다.
- 원자료(모두 `docs/research/2026-12-bottleneck/data/stage2/models/coder3b/`):
  - `coder3b_8k.json` — Coder-3B, 1스트림×8k×5회
  - `coder3b_15k.json` — Coder-3B, 1스트림×15k×5회
  - `coder3b_5x15k.json` — Coder-3B, 5스트림×15k×1회 (`max-num-seqs=1`)
  - `baseline7b_15k.json` — 기존 7B, 1스트림×15k×5회 (APC on, 원복 후)
  - `tool_calls_probe.json` — native tool_calls 프로브
  - `boot_facts.json`, `boot_log_redacted.txt`, `container_log_full_redacted.txt` — 부팅 사실/로그(키 마스킹)
  - `free_after_5x15k.json` — 5×15k 부하 후 free
  - `experiment_summary.json` — 위 자료 병합 요약(파생값·비교·해시)
  - `phase2_check_final.log`, `compose_ps_final.log` — 원복 후 검증

## 0. 핵심 요약

| 항목 | 값 | 원자료 |
|---|---|---|
| 부팅 | 성공, `healthy` 164.6 s (가중치 다운로드 106.1 s 포함) | `boot_facts.json` |
| dtype / KV dtype | `torch.bfloat16` / `auto` (= 16-bit) | `boot_facts.json` |
| KV 풀 | **242,416 tokens / 8.32 GiB** | `boot_facts.json` |
| 32k 동시 수용(엔진 보고) | **7.40x** | `boot_facts.json` |
| 8k 단일 TTFT p50 / p95 | **1,406.39 / 1,411.26 ms** (5회) | `coder3b_8k.json` |
| 15k 단일 TTFT p50 / p95 | **3,005.22 / 3,010.97 ms** (5회) | `coder3b_15k.json` |
| 15k ITL p95 (최대) | 22.21 ms | `coder3b_15k.json` |
| 15k tok/s (스트림) | 30.57–30.99 | `coder3b_15k.json` |
| native tool_calls | **0건** (content에 JSON 텍스트로 방출) | `tool_calls_probe.json` |
| 5×15k 실행 | **5/5 성공**, seqs=1 직렬화, TTFT p95 34,350.21 ms | `coder3b_5x15k.json` |
| 5×15k KV 산술 | 2.63 GiB + 가중치 5.79 GiB = **8.42 GiB** ≤ 예산 14.34 GiB | `experiment_summary.json` |
| 부하 후 free | 338 MiB (util 0.90) | `free_after_5x15k.json` |
| 라이선스 | **Qwen Research, 비상업 전용** | HF LICENSE (2026-12-03 fetch) |
| 원복 | vLLM `healthy`, Litellm/Prometheus `Up`, phase2 **10/10 PASS** | `phase2_check_final.log` |

사실 기준 요약:
1. **Coder-3B는 15k prefill에서 7B보다 약 1.93배 빠르다.** 같은 조건(1스트림×15,306 토큰, APC off)에서 Coder-3B p50 3,005.22 ms, 기존 7B 콜드 5,796.01 ms. CANON L-04(16,039 토큰, 6,354 ms)와도 방향·크기가 맞는다.
2. **8k/15k 모두 5/5 성공**했고, TTFT 분산이 작다(8k 1,389–1,412 ms, 15k 2,970–3,012 ms). 3B라서 사전 채우기(prefill)가 7B의 절반 수준이다.
3. **native tool_calls는 0건이다.** 모델은 tool call을 `content`에 `{"name":"get_weather",...}` 텍스트로 냈다. hermes 파서가 이를 `message.tool_calls`로 승격하지 못했다. r8의 Coder-7B 0건과 같은 패턴이다.
4. **5×15k는 "동시에 담기는가"는 산술·엔진 보고로 통과**한다(5×15.3k KV 2.63 GiB, 32k 7.40x). 다만 이번 실행은 `max-num-seqs=1`이라 요청이 **직렬화**되어 5번째 TTFT가 36.0 s였다. seqs=5 동시 실행은 **미측정**이다.
5. **라이선스는 비상업 전용**이다. 상업 사용이 전제면 이 모델은 후보에서 탈락한다.

## 1. 방법과 통제

### 1.1 왜 별도 컨테이너인가
- 메인 vLLM(7B, util 0.90)이 GPU를 거의 다 쓰므로 두 엔진을 동시에 띄울 수 없다. 지시대로 **메인 `vllm`만 stop**해 GPU를 비우고(해제 후 free 15,401 MiB) 별도 컨테이너를 띄웠다.
- `docker compose -f infra/docker-compose.yml -f <override> up -d vllm-coder3b`로 **새 서비스만** 추가했다. base 서비스·포트·환경은 건드리지 않았다.
- named volume은 메인 스택이 쓰는 `vllm-models`(실제 이름 `infra_vllm-models`)를 그대로 상속했다. 모델 가중치는 이 볼륨에 내려받았다.

### 1.2 측정 통제
- `--no-enable-prefix-caching`: 8k/15k 반복이 prefix cache로 빨라지지 않도록 **측정용으로만** 껐다. 운영 기본값 변경이 아니며, 원복은 메인 스택 base compose다.
- `--max-num-seqs 1`: 지시대로 가장 작은 값. 5×15k 실행은 이 값 때문에 직렬화된다(§7).
- `--max-num-batched-tokens 2048`, `--max-model-len 32768`, `--gpu-memory-utilization 0.90`, KV dtype 미설정(`auto` = 16-bit).
- native tool calling을 위해 `--enable-auto-tool-choice --tool-call-parser hermes`를 켰다. vLLM 0.11.0의 파서 목록에 `qwen2_5_coder`는 없고 Qwen2.5 계열은 `hermes`가 맞다(컨테이너에서 파서 목록 확인: `['hermes', 'qwen3_coder', ...]`).
- 출력은 전부 `max_tokens=256`이다. D01의 출력 p95 1,024 조건은 **미측정**이다(§11).

### 1.3 실행 명령 (그대로)
```bat
rem 메인 vllm만 정지 (GPU 확보)
docker compose -f infra/docker-compose.yml stop vllm

rem 별도 Coder-3B 컨테이너 기동
docker compose -f infra/docker-compose.yml -f docs/research/2026-12-bottleneck/data/stage2/models/coder3b/override-coder3b.yml up -d vllm-coder3b

rem 8k / 15k (키는 래퍼가 infra/.env에서 메모리로만 읽는다)
python docs/research/2026-12-bottleneck/data/stage2/models/coder3b/run_direct_vllm.py --streams 1 --prompt-tokens 8192 --max-tokens 256 --repeats 5 --no-cold-reset --vllm-container=local-llm-vllm-coder3b --base-url=http://127.0.0.1:18001/v1 --vllm-base-url=http://127.0.0.1:18001 --model=local-coder3b --out=.../coder3b_8k.json
python docs/research/2026-12-bottleneck/data/stage2/models/coder3b/run_direct_vllm.py --streams 1 --prompt-tokens 15360 --max-tokens 256 --repeats 5 --no-cold-reset --vllm-container=local-llm-vllm-coder3b --base-url=http://127.0.0.1:18001/v1 --vllm-base-url=http://127.0.0.1:18001 --model=local-coder3b --out=.../coder3b_15k.json

rem native tool_calls
python docs/research/2026-12-bottleneck/data/stage2/models/coder3b/probe_native_coder3b.py .../tool_calls_probe.json 18001

rem 5x15k + free
python docs/research/2026-12-bottleneck/data/stage2/models/coder3b/run_direct_vllm.py --streams 5 --prompt-tokens 15360 --max-tokens 256 --repeats 1 --no-cold-reset --vllm-container=local-llm-vllm-coder3b --base-url=http://127.0.0.1:18001/v1 --vllm-base-url=http://127.0.0.1:18001 --model=local-coder3b --out=.../coder3b_5x15k.json
python docs/research/2026-12-bottleneck/data/stage2/models/coder3b/sample_free.py coder3b_after_5x15k .../free_after_5x15k.json

rem 원복 (infra workdir에서 단일 명령)
docker compose up -d vllm
```

## 2. 부팅 사실

원자료: `boot_facts.json`, `boot_log_redacted.txt`.

| 플래그 | 값 | 비고 |
|---|---|---|
| `--model` | `Qwen/Qwen2.5-Coder-3B-Instruct` | 비양자화 bf16 체크포인트 |
| `--served-model-name` | `local-coder3b` | 18001 포트 |
| `--max-model-len` | `32768` | |
| `--max-num-seqs` | `1` | 지시대로 최소 |
| `--max-num-batched-tokens` | `2048` | |
| `--gpu-memory-utilization` | `0.90` | vLLM 기본값과 같아 non-default 목록에는 안 나옴 |
| `--kv-cache-dtype` | 미설정 → `auto` | 부팅 로그 `kv_cache_dtype=auto`, `dtype=torch.bfloat16` = 16-bit |
| prefix caching | `False` | 측정 통제 |
| tool parser | `hermes`, auto tool choice `True` | |
| structured outputs | `{"backend":"xgrammar"}` | |
| image | `vllm/vllm-openai:v0.11.0` | id `sha256:014a95f21c9e…` |

부팅 수치:
- 가중치 다운로드 **106.12 s**, 로딩 **5.7916 GiB / 111.14 s**, 엔진 초기화 **68.25 s**, 컨테이너 healthy까지 **164.6 s**.
- KV 캐시 **242,416 tokens (8.32 GiB)**, `Maximum concurrency for 32,768 tokens per request: 7.40x`.
- `pin_memory=False` 경고(WSL 감지), `torch.compile` 19.78 s — 성능에 영향을 줄 수 있으나 이번 비교는 같은 호스트·같은 이미지다.

## 3. TTFT (단일 스트림)

### 3.1 8k
원자료: `coder3b_8k.json`. 실제 프롬프트 토큰 8,174–8,177(명목 8,192). 5회 전부 성공.

| 회차 | TTFT ms | ITL p95 ms | tok/s |
|---|---:|---:|---:|
| 1 | 1,406.39 | 20.73 | 28.22 |
| 2 | 1,391.26 | 20.71 | 39.35 |
| 3 | 1,389.37 | 20.65 | 39.39 |
| 4 | 1,412.04 | 20.84 | 26.46 |
| 5 | 1,408.17 | 20.70 | 31.63 |
| **p50 / p95** | **1,406.39 / 1,411.26** | 최대 20.84 | 26.46–39.39 |

### 3.2 15k
원자료: `coder3b_15k.json`. 실제 프롬프트 토큰 15,304–15,307(명목 15,360). 5회 전부 성공.

| 회차 | TTFT ms | ITL p95 ms | tok/s |
|---|---:|---:|---:|
| 1 | 2,990.76 | 21.44 | 30.87 |
| 2 | 2,970.02 | 21.29 | 30.99 |
| 3 | 3,005.24 | 22.21 | 30.57 |
| 4 | 3,012.40 | 21.38 | 30.83 |
| 5 | 3,005.22 | 21.47 | 30.80 |
| **p50 / p95** | **3,005.22 / 3,010.97** | 최대 22.21 | 30.57–30.99 |

APC off라 5회 모두 prefix hit 0(`prefix_cache_hits_delta=0`), 즉 **매회 콜드 prefill**이다. 8k→15k에서 TTFT가 약 2.14배(1,406→3,005 ms)로, 토큰 증가(1.87배)보다 조금 크다.

## 4. 7B 기준선과 비교

- CANON L-04: 16,039 토큰 단일 요청 TTFT **6,354 ms** (`docs/CANON.md:39`).
- 이번 원복 후 7B 직접 측정(`baseline7b_15k.json`): 15,301–15,307 토큰, APC on.
  - 콜드(1회차) **5,796.01 ms**
  - 웜(2–5회차) p50 **85.59 ms**, p95 **93.76 ms**, prefix hit ratio **0.9975**
- 비교(콜드 대 콜드): 7B 5,796.01 / Coder-3B 3,005.22 = **1.93배**. CANON 6,354 ms와도 15.3k 대 16.0k 비율을 감안하면 정합적이다.
- 웜 7B(85 ms)는 APC 이득이지 prefill 비용이 아니다. Coder-3B는 APC off라 웜 값이 없다.

## 5. Native tool_calls

원자료: `tool_calls_probe.json`. 프로브는 `.opencode/state/agentic-r8/c01/tools/probe_native.py`를 이 Task용으로 최소 수정한 것이다(모델명 `local-coder3b`, 키는 `infra/.env`에서 메모리로만 읽음).

| 항목 | 값 |
|---|---|
| `GET /v1/models` | 200, `local-coder3b` |
| 일반 chat | 200, `content="ok"` |
| tools + `tool_choice=auto` | 200 |
| `message.tool_calls` 개수 | **0** |
| 이름 | 없음 |
| content 선두 | `{"name": "get_weather", "arguments": {"city": "Seoul"}}` |

- 모델은 도구 호출 의도를 **텍스트 JSON**으로 냈다. hermes 파서는 이를 native `tool_calls`로 바꾸지 못했다.
- 이는 r8 Coder-7B의 `tool_calls=0`과 같은 결과다(`docs/research/2026-11-agentic-ide/measured.md:415`). Instruct-7B는 1/1이었다.
- 따라서 "tool_calls JSON 유효"는 **텍스트로는 유효**, **native `message.tool_calls`로는 0**이다. opencode가 native 인터페이스만 쓰면 이 모델은 도구 호출을 못 한다.

## 6. 라이선스

- 모델 카드 frontmatter: `license: other`, `license_name: qwen-research`
  (https://huggingface.co/Qwen/Qwen2.5-Coder-3B-Instruct/raw/main/README.md, 2026-12-03 fetch).
- 라이선스 본문: "FOR NON-COMMERCIAL PURPOSES ONLY", 상업 사용 시 별도 라이선스 요청
  (https://huggingface.co/Qwen/Qwen2.5-Coder-3B-Instruct/raw/main/LICENSE, 2026-12-03 fetch).
- 저장소 근거: `D-models.md:25,69` (M1 = Qwen Research, 비상업), `H-stage2-plan-evidence.md:115`.
- 결론: **연구·평가 용도로만 적합**하다. 상업 사용이 전제면 M1은 후보에서 탈락한다.

## 7. 5×15k 적재 가능성

원자료: `coder3b_5x15k.json`, `free_after_5x15k.json`, `boot_facts.json`.

- **산술**: KV/token 36 KiB × 15,307 × 5 = **2.63 GiB**. 가중치 5.7916 GiB를 더하면 **8.42 GiB**. util 0.90 예산 **14.34 GiB** 안에 들어간다(여유 5.92 GiB).
- **엔진 보고**: 32,768 토큰 요청 기준 최대 동시 **7.40x**. 32k 5개도 담긴다는 뜻이므로 15k 5개는 더 여유가 있다.
- **실행**: `max-num-seqs=1`이라 5개가 **순차** 처리됐다. 5/5 성공, TTFT 2,988.72 / 11,237.42 / 19,491.64 / 27,755.52 / 35,998.88 ms, p95 34,350.21 ms. KV peak 6.44%(한 번에 1개만 적재).
- **부하 후 free 338 MiB** (util 0.90). ID7 합격선에는 free 조건이 없지만, 1,024 MiB 게이트를 쓰는 다른 실험과는 충돌한다.
- 즉 **"5×15k가 KV에 동시에 들어가는가"는 통과**, **"seqs=5로 동시에 돌렸을 때의 TTFT"는 미측정**이다.

## 8. 원복과 최종 검증

- Coder-3B 컨테이너는 **stop**했고 삭제하지 않았다(로그 보존). 최종 상태는 `exited`.
- 메인 스택은 infra workdir에서 `docker compose up -d vllm` 단일 명령으로 복구했다(지시 #224). `local-llm-vllm` healthy 122.0 s.
- `compose_ps_final.log`: `local-llm-vllm` **Up (healthy)**, `local-llm-litellm` Up, `local-llm-prometheus` Up.
- `phase2_check_final.log`: **RESULT: OK (10 pass, 0 fail, 0 skip)**, exit 0.
  - P02 3서비스/vllm healthy, P03 GPU, P04–P07 LiteLLM 200/stream/401/동일 content, P08 metrics+Prometheus, P09 5/5 동시+6번째 200, P10 `memory.used=15,875 ≤16,000`.
- 7B 15k 측정은 원복 후에 했고, 그 뒤 phase2를 다시 돌려 10/10을 재확인했다.
- 금지 준수: 커밋·푸시·강제 리셋·볼륨 삭제 없음. 모델 학습·양자화 없음. 운영 기본값 영구 변경 없음(임시 컨테이너만 사용). 5×32k·fp8 KV·TP=2·모델 교체는 결정하지 않았다.

## 9. 메타

| 항목 | 값 |
|---|---|
| git_sha | `f04d2acd3fa3bf2e989a9663f6c40e72d4266ec4` (`boot_facts.json` / `experiment_summary.json`) |
| measure_5stream_v3.py sha256 | `boot_facts.json.harness.measure_5stream_v3_sha256` |
| override sha256 | `boot_facts.json.harness.override_sha256` |
| image | `vllm/vllm-openai:v0.11.0`, id `sha256:014a95f21c9e…` |
| GPU | RTX 5060 Ti 16,311 MiB, driver 610.88, cc 12.0 |
| 포트 | 호스트 18001 → 컨테이너 8000 |
| 측정 시각 | 각 JSON의 `timestamp` / `captured_at` |

## 10. 판정 후보 (Verifier-Team-Member가 원자료로 판정)

계획 ID7 합격선(`H-stage2-plan-evidence.md:40`, 원문 `JOURNAL.md:195`) 대비:

| 조건 | 임계 | 측정 | 후보 |
|---|---|---|---|
| 기동 | 성공 + healthy | healthy 164.6 s | **PASS** |
| 8k/15k 단일 TTFT | baseline 대비 prefill 개선 | 15k p50 3,005 ms vs 7B 콜드 5,796 ms (1.93x) | **PASS** |
| native tool_calls JSON 유효 | `message.tool_calls` ≥ 1 | **0** (content에 텍스트 JSON) | **FAIL** |
| 라이선스 적합 | 상업 사용 가능 | **비상업 전용** | **FAIL(상업 전제 시)** / 연구 용도면 해당 없음 |
| 5×15k 적재 | KV에 5개 동시 적재 | 산술 8.42/14.34 GiB, 엔진 7.40x, 실행 5/5(직렬) | **PASS(적재)** / 동시 TTFT 미측정 |

이 문서는 후보만 제시한다. 최종 PASS/FAIL/BLOCKED는 검증자가 `tool_calls_probe.json`, `coder3b_15k.json`, `boot_facts.json`, LICENSE 원문을 직접 읽어 정한다.

## 11. 한계 · 미측정 (명시)

- **native tool_calls 0**: hermes 파서 기준. 다른 파서·프롬프트·tool_choice=required 조합은 **미측정**이다. 텍스트 JSON은 나왔지만 native 계약은 아니다.
- **5×15k 동시 실행 미측정**: `max-num-seqs=1`이라 직렬화됐다. seqs=5에서의 TTFT·KV peak는 미측정이다.
- **출력 1,024 토큰 미측정**: 전부 `max_tokens=256`. ITL p95·tok/s는 256 기준이다.
- **APC off**: Coder-3B 측정은 측정 통제로 APC를 껐다. 운영 APC on에서의 8k/15k 값은 미측정이다.
- **웜 7B 85 ms는 APC 이득**이지 prefill 비교값이 아니다. 콜드끼리 비교했다.
- **free 338 MiB**: util 0.90의 부하 후 값. 데스크톱 VRAM 공유로 세션마다 흔들린다.
- 5×32k, fp8 KV, TP=2, 모델 교체는 이번 Task 범위 밖이며 측정·결정하지 않았다.

## 12. 보안 메모

- `infra/.env` 값과 API 키를 문서·JSON·보고에 쓰지 않았다. 키는 `run_direct_vllm.py`/`probe_native_coder3b.py`가 `infra/.env`에서 **메모리로만** 읽고, 하네스가 에러 문자열에서 마스킹한다.
- vLLM v0.11.0 기동 로그의 `non-default args` 줄이 `--api-key`를 평문으로 출력한다. 저장한 로그는 `api_key` 필드를 `***`로 치환했다(`boot_log_redacted.txt`, `container_log_full_redacted.txt`). 원본 컨테이너 로그에는 키가 남아 있으므로 접근 제한을 권고한다.
- 사후 점검에서 `coder3b_8k.json`의 `command` 필드가 `--api-key=… --vllm-api-key=…`를 그대로 담고 있음을 발견했다. 두 값을 `***`로 치환했고(수치·TTFT는 그대로), 같은 디렉터리 전체를 `redact_secrets.py`로 스캔해 남은 `--api-key` 장문 토큰·Bearer 토큰·64-hex 키 문맥이 0건임을 확인했다. `experiment_summary.json`의 파일 해시는 치환 후 다시 계산했다.
