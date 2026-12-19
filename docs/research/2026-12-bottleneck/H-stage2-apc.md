# H — Stage 2 / ID4 · APC 적중률·TTFT (공유 prefix 8k/12k/16k)

- run: `run_inst_af82cb368efc40538611_64`
- task: w2 · wave 2 · profile write
- 작성일: 2026-12-03
- git HEAD: `f04d2acd3fa3bf2e989a9663f6c40e72d4266ec4`
- 측정 스크립트: `infra/scripts/measure_5stream_v3.py`
  - `script_sha256` = `c7a5f4421b2a820d72a243e515b54d43df6081db1aad8812c339e4849e67fdbb` (3개 런 모두 동일, 각 원자료의 `script_sha256`)
- 원자료(이 문서의 모든 수치 출처):
  - `docs/research/2026-12-bottleneck/data/stage2/apc/apc_8192.json`
  - `docs/research/2026-12-bottleneck/data/stage2/apc/apc_12288.json`
  - `docs/research/2026-12-bottleneck/data/stage2/apc/apc_16384.json`
  - `docs/research/2026-12-bottleneck/data/stage2/apc/endpoint-probe.json` (주소 진단)
  - `docs/research/2026-12-bottleneck/data/stage2/apc/_smoke.json` — **smoke-only**, ID4 수치 아님
  - `docs/research/2026-12-bottleneck/data/stage2/apc/_probe_endpoints.py` — **smoke-only** 진단 스크립트
- 판정 권한: 이 문서의 PASS/FAIL은 **작업자 초안**이다. 최종 PASS/FAIL/BLOCKED는 Verifier-Team-Member가 위 원자료 JSON을 직접 읽어 판정한다.

## 0. 요약

- 5 스트림 × 3 반복 × 3 사이즈(8k/12k/16k, 실제 prefix 토큰 기준)를 측정했다. 사이즈별로 `docker compose restart vllm`으로 prefix/KV 캐시를 비웠고, **반복 1 = cold, 반복 2–3 = warm**이다.
- 모든 사이즈에서 warm 반복의 `prefix_cache_hits`가 증가했고(warm hit ratio 99.6–99.8%), warm TTFT p95가 cold 대비 **93.7% / 94.4% / 96.2%** 감소했다.
- **16k 7% 임계: PASS (초안).** 근거: (a) warm TTFT p95 `241.42 ms` ≤ 20,000 ms, (b) warm prefix hits Δ `163,040` > 0, (c) cold→warm 개선 `96.24%` ≥ 7%. 콜드 리셋 3회 모두 `health=healthy`.
- 서버 원복: 설정 변경 0건(아래 §6). `docker compose ps`에서 `vllm healthy / litellm Up / prometheus Up`, `phase2_check.py` **10/10 PASS (exit 0)**.
- 부수 발견(측정 유효성에 결정적): 이 스택에서 **`localhost`는 요청마다 약 21.3초를 더한다**. `127.0.0.1`은 정상(<0.4 s). 원자료 `endpoint-probe.json`. v2 계열 기본값이 `localhost`였고, 이것이 최초 스모크의 21.3 s TTFT의 원인이었다.

## 1. 방법

### 1-1. 프롬프트: 고정 공유 prefix + 가변 tail nonce

- `build_prefix_chars()`가 동일한 filler 문장을 반복해 **한 사이즈 안에서 모든 스트림·모든 반복이 공유하는 고정 prefix**를 만든다.
- 각 요청은 `prefix + "\n\nrequest_id: <nonce>\nContinuation:\n"` 형태다. tail nonce만 요청마다 달라, 공유 prefix 블록은 재사용되고 요청은 서로 구별된다.
- "8k/12k/16k"는 **실제 prefix 토큰 수**를 뜻한다. `/tokenize`로 반복 보정(`calibrate_prefix`)해 목표의 ±2% 이내로 맞췄다(예: 16384 → 16289). 보정 과정은 KV/prefill 캐시를 건드리지 않는다.
  - 실측 prefix 토큰: 8153 / 12221 / 16289 (`prompt_prefix_tokens_actual`).
  - 요청 전체 토큰(prefix+tail): 약 8178 / 12247 / 16316 (`prompt_tokens_actual`).

### 1-2. cold 리셋 + prewarm (clock 콜드스타트 분리)

- 사이즈를 시작할 때마다 `docker compose restart vllm`(`--cold-reset`, 기본 on)으로 prefix/KV 캐시를 비웠다. 실측 소요 36.4 / 36.5 / 36.8 s, `exit_code=0`, `health=healthy`.
- 리셋 후 **측정에 포함하지 않는 prewarm** 1회(`max_tokens=8`, prefix와 무관한 nonce)를 보내 GPU clock 콜드스타트를 흡수했다. 그래야 "반복 1 = prefix-cache cold"이지 "clock cold"가 아니다.
- 참고: 리셋 직후 vLLM은 `localhost`의 21초 스톨과 무관하게 127.0.0.1에서 빠르다(§2).

### 1-3. 측정·집계

- 5 동시 스트리밍 `/chat/completions`(LiteLLM 127.0.0.1 경유, `max_tokens=256`), 3 반복.
- TTFT p50/p95, ITL p50/p95, 스트림당 tok/s, `vllm:request_queue_time_seconds` p95(버킷 상한 추정), `vllm:kv_cache_usage_perc` peak(0.5 s 폴링), 성공 수.
- prefix 캐시: 반복 시작/종료 시 `vllm:prefix_cache_hits_total`·`vllm:prefix_cache_queries_total`를 읽어 **델타**를 기록(`prefix_cache_hits_delta`, `prefix_cache_queries_delta`, `prefix_cache_hit_ratio`).
- cold = 반복 0의 TTFT p95, warm = 반복 1..2의 TTFT를 풀링한 p95. 개선율 = (cold − warm) / cold × 100.
- 큐 p95(2.5/5.0/10.0 s)는 Prometheus 히스토그램의 **상한 버킷 추정**이라 정밀값이 아니다(진단용, 판정 미사용).

## 2. 엔드포인트 주소 진단 — `localhost` vs `127.0.0.1`

원자료: `data/stage2/apc/endpoint-probe.json` (streaming TTFT, 엔드포인트당 연속 2회).

| 대상 | req0 TTFT ms | req1 TTFT ms |
|---|---:|---:|
| LiteLLM gateway `127.0.0.1` | 349.73 | 53.24 |
| LiteLLM gateway `localhost` | 21,265.59 | 21,313.38 |
| direct vLLM `127.0.0.1` | 40.14 | 52.07 |
| direct vLLM `localhost` | 21,340.74 | 21,330.87 |

- 결론: 21.3 s는 서버·큐·prefill 비용이 아니라 **`localhost`→`::1` 스톨**이다. `127.0.0.1`은 게이트웨이·직결 모두 정상(<0.4 s). `infra/scripts/warmup.py`가 이미 `localhost`를 거부하는 이유와 일치한다.
- v3 기본 base URL을 `127.0.0.1`로 고정했다. v2 복사본의 `localhost` 기본값은 수정 대상이었다.
- 시사점(추론): 기존 ID4 기준선 **21.3–21.4 s**는 이 21.3 s 스톨과 수치가 정확히 겹친다. 따라서 기존 베이스라인은 `localhost` 경유였을 가능성이 있다. 이 문서는 그 베이스라인을 재측정하지 않았으므로 **추론**으로만 남긴다. 아래 PASS/FAIL은 베이스라인 대비가 아니라 **런 내부 cold→warm**과 절대 20,000 ms로 판정한다.

## 3. 사이즈별 결과

### 3-1. 8k — `apc_8192.json`

prefix 8153 tok (목표 8192), 요청 전체 약 8178 tok. 콜드 리셋 36.4 s, healthy.

| 반복 | 상태 | TTFT p50 ms | TTFT p95 ms | ITL p95 ms | hits Δ | queries Δ | hit ratio | KV peak | 성공 |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | cold | 2903.65 | 2927.70 | 22.96 | 32,720 | 41,036 | 0.7973 | 0.0552 | 5/5 |
| 2 | warm | 178.55 | 180.13 | 22.44 | 40,880 | 41,034 | 0.9962 | 0.0547 | 5/5 |
| 3 | warm | 152.32 | 182.54 | 22.20 | 40,880 | 41,037 | 0.9962 | 0.0557 | 5/5 |
| **집계** | cold→warm | — | **2927.70 → 185.44** | 22.20–22.96 | warm 81,760 | 82,071 | **0.9962** | 0.0557 | **15/15** |

- 개선율 **93.67%**, 큐 p95 2.5 s(버킷 상한).

### 3-2. 12k — `apc_12288.json`

prefix 12221 tok (목표 12288), 요청 전체 약 12247 tok. 콜드 리셋 36.5 s, healthy.

| 반복 | 상태 | TTFT p50 ms | TTFT p95 ms | ITL p95 ms | hits Δ | queries Δ | hit ratio | KV peak | 성공 |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | cold | 4557.94 | 4559.17 | 24.00 | 48,976 | 61,373 | 0.7980 | 0.0803 | 5/5 |
| 2 | warm | 182.63 | 217.30 | 23.96 | 61,200 | 61,372 | 0.9972 | 0.0798 | 5/5 |
| 3 | warm | 182.04 | 259.86 | 24.26 | 61,200 | 61,378 | 0.9971 | 0.0798 | 5/5 |
| **집계** | cold→warm | — | **4559.17 → 253.49** | 23.96–24.26 | warm 122,400 | 122,750 | **0.9971** | 0.0803 | **15/15** |

- 개선율 **94.44%**, 큐 p95 5.0 s(버킷 상한).

### 3-3. 16k — `apc_16384.json` (임계 사이즈)

prefix 16289 tok (목표 16384), 요청 전체 약 16314 tok. 콜드 리셋 36.8 s, healthy.

| 반복 | 상태 | TTFT p50 ms | TTFT p95 ms | ITL p95 ms | hits Δ | queries Δ | hit ratio | KV peak | 성공 |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | cold | 6387.27 | 6415.74 | 26.49 | 65,232 | 81,713 | 0.7983 | 0.1034 | 5/5 |
| 2 | warm | 232.02 | 236.46 | 26.22 | 81,520 | 81,718 | 0.9976 | 0.1042 | 5/5 |
| 3 | warm | 240.41 | 241.71 | 26.82 | 81,520 | 81,708 | 0.9977 | 0.1039 | 5/5 |
| **집계** | cold→warm | — | **6415.74 → 241.42** | 26.22–26.82 | warm 163,040 | 163,426 | **0.9976** | 0.1042 | **15/15** |

- 개선율 **96.24%**, 큐 p95 10.0 s(버킷 상한).

> "cold" 행의 hit ratio가 약 0.798인 이유: 5개 스트림이 동시에 출발해, 한 스트림이 prefix prefill을 끝내면 같은 배치의 나머지 4개가 곧바로 재사용한다(4/5 ≈ 0.8). 즉 cold도 완전 0-hit은 아니다. warm 반복은 배치 시작 전에 prefix가 이미 캐시에 있어 ~99.8%가 된다. 이 구분을 흐리지 않기 위해 cold/warm hit ratio를 모두 기록했다.

## 4. 16k 7% 임계 판정 (초안)

계획 임계: `prefix_cache_hits` 증가 **그리고** 5×15k급 TTFT p95 ≤ 20,000 ms(≈7% 감소). 원자료 `apc_16384.json`의 `aggregate.thresholds` / `pass_*`.

| 조건 | 측정 | 임계 | 판정 |
|---|---|---|---|
| prefix_cache_hits 증가 | warm hits Δ **163,040** (> 0) | > 0 | PASS |
| TTFT p95 절대 | warm **241.42 ms** | ≤ 20,000 ms | PASS |
| cold→warm 개선 | **96.24%** | ≥ 7% | PASS |

- **16k 7% 임계: PASS (작업자 초안).** 3개 조건 모두 충족.
- 반증 관점: 이 런에서 warm TTFT가 cold 대비 7% 미만으로 줄거나 hits가 늘지 않았다면 APC 7% 가설은 반증됐을 것이다. 그런 일은 일어나지 않았다.
- 주의(§2): 기존 21.3–21.4 s 베이스라인은 `localhost` 스톨과 겹쳐 cross-run 비교가 오염됐을 수 있다. 위 판정은 **런 내부 cold→warm**과 절대 20,000 ms만 사용했다.

## 5. 서버 원복·검증

- 설정 변경 0건. 실험 중 서버 조작은 **캐시를 비우기 위한 `docker compose restart vllm`**(사이즈당 1회)과 무관한 prewarm뿐이다.
- `docker compose ps` (`infra/`):

  | 서비스 | 상태 |
  |---|---|
  | local-llm-vllm | Up About a minute (**healthy**) |
  | local-llm-litellm | Up 30 minutes |
  | local-llm-prometheus | Up 30 minutes |

- `python infra/scripts/phase2_check.py` → **RESULT: OK (10 pass, 0 fail, 0 skip), exit 0**
  - P01 config exit0 · P02 3서비스 running/vllm healthy · P03 5060 Ti 16311 MiB · P04 non-stream 200 · P05 stream 49 chunks · P06 keyless401/keyed200 · P07 gateway==direct · P08 vllm metrics+target UP · P09 5/5 동시 ok · P10 memory.used 15916 MiB ≤ 16000.
- 원복 후 서버는 운영 기본 구성으로 정상 서비스 중이다.

## 6. 적용 플래그 / 운영 기본값

- **변경한 서빙 플래그: 없음**(`applied_flags.changed_engine_flags = []`).
- prefix caching: 엔진 기본 on(`--enable-prefix-caching`을 켜거나 끄지 않음).
- KV dtype: 엔진 기본(문서상 bf16) — 변경 없음. fp8 미적용.
- model / `gpu-memory-utilization` / `max-num-seqs` / `max-num-batched-tokens`: 변경 없음.
  - compose 선언값은 `infra/docker-compose.yml`(model `Qwen/Qwen2.5-7B-Instruct-AWQ`, batch `2048`)에서 확인했다. `${MAX_MODEL_LEN}`, `${GPU_MEM_UTIL}`, `${MAX_NUM_SEQS}`, `${MODEL_NAME}`의 **`.env` 실값은 이 Task에서 열람·기록하지 않았다(미열람)**. 요청에 쓴 served model 이름은 `local-7b`(200 응답).
- `infra/.env` 편집·열람·비밀 출력 없음. 키는 스크립트가 내부에서 읽고 오류 문자열에서 마스킹한다.
- 커밋·푸시·강제 리셋·볼륨 삭제 없음.

## 7. 미측정·한계

- 기존 21.3–21.4 s 베이스라인의 harness가 `localhost`였는지: **미확인**(추론만).
- fp8/NVFP4 KV, 모델 교체, TP=2: 이번 작업에서 **미측정·미결정**(범위 밖).
- 큐 p95는 히스토그램 상한 버킷 추정이라 정밀값 아님(2.5/5.0/10.0 s).
- `cold`는 clock 콜드스타트를 prewarm으로 분리한 뒤의 **prefix-cache cold**다. 리셋 직후 첫 요청의 clock 비용은 측정에서 제외했다.
- 스모크 파일(`_smoke.json`, `_probe_endpoints.py`)은 검증용이며 ID4 판정 수치가 아니다. (지시에 따라 삭제하지 않고 smoke-only로 표기한다.)

## 8. 재현

```
python infra\scripts\measure_5stream_v3.py --streams 5 --prompt-tokens 8192  --repeats 3 --cold-reset --out docs\research\2026-12-bottleneck\data\stage2\apc\apc_8192.json
python infra\scripts\measure_5stream_v3.py --streams 5 --prompt-tokens 12288 --repeats 3 --cold-reset --out docs\research\2026-12-bottleneck\data\stage2\apc\apc_12288.json
python infra\scripts\measure_5stream_v3.py --streams 5 --prompt-tokens 16384 --repeats 3 --cold-reset --out docs\research\2026-12-bottleneck\data\stage2\apc\apc_16384.json
```

- 원자료 JSON에는 `command`, `timestamp`, `config`, `git_sha`, `script_sha256`, `reset`, `prewarm`, `runs[]`(TTFT p50/p95, ITL p95, hits/queries 델타, KV peak, 성공 수), `aggregate`(cold/warm p95, 개선율, warm hit ratio, `thresholds`, `pass_*`), `applied_flags`가 들어 있다.

## 9. 판정 권한

- 위 PASS/FAIL은 작업자 초안이다. Verifier-Team-Member가 `apc_8192.json` / `apc_12288.json` / `apc_16384.json` / `endpoint-probe.json`을 직접 읽고 16k 7% 임계와 서버 원복을 독립 판정한다. 작업자 자기보고는 증거가 아니다.
