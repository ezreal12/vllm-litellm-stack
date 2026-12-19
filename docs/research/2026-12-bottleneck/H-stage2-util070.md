# H — Stage 2 ID6: 5×15k at `GPU_MEM_UTIL=0.70`

- run: `run_inst_af82cb368efc40538611_64`
- task: `w4 · wave 4 · profile write`
- 작성일: 2026-12-03 (측정 타임스탬프는 아래 §2)
- 성격: **설정 변경 실험 + 원복**. vLLM만 `GPU_MEM_UTIL` 0.70으로 재생성해 5×15k를 측정하고, 끝에 0.90(운영 기본)으로 되돌렸다.
- 판정 권한: 이 문서는 **사실 기록**이다. PASS/FAIL/BLOCKED는 `Verifier-Team-Member`가 아래 원자료 JSON을 직접 읽어 판정한다. 이 문서의 §8 "판정 후보"는 판정이 아니라 검증자에게 넘기는 체크리스트다.
- 원자료(모두 `docs/research/2026-12-bottleneck/data/stage2/util070/`):
  - `util070_15k_apcoff.json` — util 0.70, 5×15360×3, APC off (주 측정)
  - `util070_apcoff_free10s.json` — util 0.70 부하 후 free 샘플
  - `util090_baseline_15k_apcoff.json` — util 0.90, 동일 조건 baseline
  - `util090_apcoff_free10s.json` — util 0.90 부하 후 free 샘플
  - `experiment_summary.json` — 위 4종을 합친 요약(파생값·delta 포함)
  - `phase2_check_after_restore.log`, `compose_ps_after_restore.log` — 원복 검증 로그

## 0. 핵심 요약

| 항목 | util 0.70 | util 0.90 (baseline) |
|---|---|---|
| 5×15360×3 성공 | **15/15** | **15/15** |
| 실제 프롬프트 토큰/스트림 | 15,305–15,307 | 15,304–15,305 |
| TTFT p50 (3런) | 17,900 / 18,051 / 18,048 ms | 17,904 / 18,008 / 18,050 ms |
| TTFT p95 (3런) | 28,511 / 28,698 / 28,685 ms (worst **28,698**) | 28,555 / 28,636 / 28,666 ms (worst **28,666**) |
| ITL p95 (3런) | 767.3 / 782.3 / 770.2 ms (worst **782.3**) | 766.2 / 767.3 / 766.6 ms (worst **767.3**) |
| tok/s 합계 (3런) | 27.27 / 23.96 / 25.73 | 26.47 / 26.02 / 25.60 |
| tok/s 스트림 최소 (3런) | 4.67 / 3.93 / 4.52 | 5.19 / 4.83 / 4.70 |
| queue p95 (3런) | 30.0 s (버킷 상한) | 30.0 s (버킷 상한) |
| KV 풀(부팅 로그) | **105,232 tokens** (5.62 GiB) | **164,880 tokens** (8.81 GiB) |
| KV peak (3런) | **73.6%** (≈77,436 tokens) | **47.0%** (≈77,544 tokens) |
| free idle(부하 전) | 3,898 MiB | 594 MiB |
| **free 부하 10초 후** | **3,480 MiB** | **176 MiB** |
| prefix cache hits/queries | 0 / 0 (APC off) | 0 / 0 (APC off) |

결론(사실 기준):
1. **util 0.70은 5×15k를 KV에 담는다.** KV peak ≈77.4k tokens / 105,232 = 73.6%, 여유 27,796 tokens. 부하 10초 후 free **3,480 MiB**(≥1,024 게이트 통과).
2. **util 0.70은 TTFT p95를 개선하지 않는다.** p95 ≈28.6 s로 util 0.90(≈28.7 s)과 사실상 동일(차이 +32 ms, 노이즈). 표준 오차 범위 안. TTFT는 util이 아니라 prefill 연산·`max-num-batched-tokens=2048` 직렬화가 지배한다.
3. **util 0.90은 free 게이트(≥1,024 MiB)를 실패한다.** 부하 10초 후 **176 MiB**. util 0.70(3,480)과의 차이 +3,304 MiB가 util 실험의 핵심 이득이다.
4. **TTFT p95 ≈28.6 s는 D01 25,000 ms를 초과**한다(+3,698 ms, +14.8%). util과 무관한 prefill/스케줄링 문제다.
5. **free 3,697 MiB 주장은 근사 재현된다.** util 0.70에서 3,480 MiB(주장 −217 MiB, −5.9%). 자세한 것은 §5.

## 1. 방법과 실험 통제

### 1.1 하네스
- `infra/scripts/measure_5stream_v3.py` (표준 라이브러리만, 수정 없음). 5개 스트리밍 `/chat/completions`를 동시에 쏘고 TTFT·ITL·tok/s·queue p95·KV peak·success를 남기고, `--out`에 원자료 JSON을 쓴다.
- `run_direct_vllm.py`(이 Task에서 작성, `util070/`): vLLM **:18000에 직접** 붙인다. LiteLLM 경유 시 `max_parallel_requests=5` 슬롯 캡이 콜드 1건에 429를 주입해(vLLM 한도 아님) 5동시 성공률을 오염시키기 때문이다. vLLM 키는 프로세스 내부에서 하네스 자신의 `.env` 로더로 읽어 argv에만 넣고, 셸/파일/출력에는 절대 쓰지 않는다(에러 문자열은 하네스가 마스킹).

### 1.2 APC off 제어 — 왜 필요한가
- v3 하네스는 고정 공유 prefix + 짧은 nonce 꼬리를 쓴다. APC가 켜져 있으면 5개 스트림이 같은 prefix 블록을 공유해 **KV가 1회분(~15%)만** 잡힌다(선행 APC 런 `util070_15k_direct.json`이 이 경우: KV peak 15.4%).
- ID6의 질문은 "util 0.70이 5×15k를 담는가"다. 계획 산술은 `5 × 15,360 = 76,800` 토큰이다. 공유 prefix dedup은 이 질문을 회피한다.
- 그래서 **양팔(0.70·0.90) 모두 `--no-enable-prefix-caching`**으로 돌렸다. 그러면 공유 prefix가 dedup되지 않아 **5개의 disjoint 15k 프롬프트와 KV·prefill이 등가**가 된다(=worst case). 이는 운영 기본(APC on)을 바꾸는 것이 아니라 **측정용 제어**이며, 최종 원복에서 APC on으로 되돌렸다.
- `--no-enable-prefix-caching`은 이 이미지에서 유효 플래그임을 `--help`로 확인했다(vLLM v0.11.0: `[--enable-prefix-caching | --no-enable-prefix-caching]`; `--kv-cache-dtype {auto,bfloat16,fp8,...}`).

### 1.3 compose override 방식 (infra/.env 미수정)
- `infra/.env`는 읽지도 고치지도 않았다. 임시 override 파일을 **base compose 위에 `-f`로 얹어** 프로젝트 디렉터리를 `infra/`로 유지했다. 그래서 `${MODEL_NAME}`·`${VLLM_API_KEY}` 보간과 기존 `vllm-models` named volume이 그대로 상속된다.
- override는 **`vllm.command`만** 교체하고 나머지 서비스·볼륨·포트·healthcheck·env는 base에서 상속.
- `docker compose ... config --no-interpolate`로 병합 결과에 `--gpu-memory-utilization 0.70`이 들어갔고 키가 출력되지 않음을 확인.

### 1.4 측정 조건
- 프롬프트: 명목 15,360, **실제 토큰 15,304–15,308**(vLLM `/tokenize`로 스트림별 확인).
- 출력: `max_tokens=256`(하네스 기본, 저장소 APC 기준선과 동일). **출력 길이 민감 지표(ITL p95·tok/s)는 256 기준**이다. D01 출력 p95 1,024 조건은 §9 미측정.
- 반복: 3. 각 arm은 **직전에 vLLM을 force-recreate**해 prefix/KV 캐시가 빈 상태에서 run1을 쟀다(`cold_reset=false`, 재생성이 콜드 역할). APC off라 run2·3도 캐시 이득이 없다(hits 0 확인).
- 서버 주소는 전부 `127.0.0.1`(localhost 미사용).

## 2. 적용 플래그 · 명령 · 식별자

### 2.1 실제 적용 플래그 (양팔 공통, util만 다름)

| 플래그 | 값 | 비고 |
|---|---|---|
| `--model` | `Qwen/Qwen2.5-7B-Instruct-AWQ` | 고정 |
| `--served-model-name` | `local-7b` (`${MODEL_NAME}`) | 고정 |
| `--max-model-len` | `32768` | 고정 |
| `--max-num-seqs` | `5` | 고정 |
| `--max-num-batched-tokens` | `2048` | 고정 |
| `--gpu-memory-utilization` | **0.70**(실험) / **0.90**(baseline·최종) | 유일한 arm 변수 |
| `--kv-cache-dtype` | **미설정 → auto = 16-bit**(dtype=torch.float16, `kv_cache_dtype=auto`) | 고정 |
| `--no-enable-prefix-caching` | 실험 제어(양팔) / 최종 원복 시 제거 | §1.2 |
| `--structured-outputs-config` | `{"backend":"xgrammar"}` | 고정 |
| image | `vllm/vllm-openai:v0.11.0` | 고정 |
| GPU | RTX 5060 Ti 16,311 MiB, driver 610.88, cc 12.0 | 1장 |

> 주의: 측정 JSON의 `applied_flags` 블록은 하네스가 compose override를 모르므로 "변경 없음"으로 적힌다. **실제 적용값은 위 표**다. 이 문서와 `experiment_summary.json`이 정본이다.

### 2.2 실행 명령 (그대로)

```bat
rem util 0.70 재생성
docker compose -f infra/docker-compose.yml -f docs/research/2026-12-bottleneck/data/stage2/util070/override-util070.yml up -d --force-recreate vllm

rem util 0.70 측정 (direct vLLM:18000)
python docs/research/2026-12-bottleneck/data/stage2/util070/run_direct_vllm.py --streams 5 --prompt-tokens 15360 --max-tokens 256 --repeats 3 --no-cold-reset --base-url http://127.0.0.1:18000/v1 --vllm-base-url http://127.0.0.1:18000 --model=local-7b --out docs/research/2026-12-bottleneck/data/stage2/util070/util070_15k_apcoff.json

rem util 0.90 + APC-off baseline 재생성/측정
docker compose -f infra/docker-compose.yml -f docs/research/2026-12-bottleneck/data/stage2/util070/override-util090-apcoff.yml up -d --force-recreate vllm
python docs/research/2026-12-bottleneck/data/stage2/util070/run_direct_vllm.py --streams 5 --prompt-tokens 15360 --max-tokens 256 --repeats 3 --no-cold-reset --base-url http://127.0.0.1:18000/v1 --vllm-base-url http://127.0.0.1:18000 --model=local-7b --out docs/research/2026-12-bottleneck/data/stage2/util070/util090_baseline_15k_apcoff.json

rem 운영 기본(0.90, APC on) 원복
docker compose -f infra/docker-compose.yml up -d --force-recreate vllm
```

### 2.3 식별자

| 항목 | 값 |
|---|---|
| git_sha (양팔) | `f04d2acd3fa3bf2e989a9663f6c40e72d4266ec4` |
| measure_5stream_v3.py sha256 | `c7a5f4421b2a820d72a243e515b54d43df6081db1aad8812c339e4849e67fdbb` |
| util070 측정 timestamp | `2026-12-03T03:53:42.687348+09:00` |
| util070 free 샘플 | `2026-12-03T03:54:18+09:00` / `03:54:28+09:00` |
| util090 측정 timestamp | `2026-12-03T03:59:43.012053+09:00` |
| util090 free 샘플 | `2026-12-03T03:59:57+09:00` / `04:00:07+09:00` |
| override 파일 | `util070/override-util070.yml`, `util070/override-util090-apcoff.yml` |
| wrapper | `util070/run_direct_vllm.py` |

## 3. TTFT 분포가 말하는 것

유틸 무관하게 5개 스트림의 TTFT가 **계단식**으로 늘어난다(util 0.70 run1, 정렬):
`6,099 → 11,625 → 17,900 → 23,608 → 29,736 ms` (약 5.5–6.0 s 간격).

- 이것은 admission 거절이 아니라 **chunked prefill 직렬화**다. `max-num-batched-tokens=2048`에서 15.3k 프롬프트 1개가 ~6 s(≈7.5 스텝) 걸리고, 5개를 순차 처리하면 마지막 스트림의 첫 토큰이 ~30 s에 나온다.
- 따라서 5×15k의 TTFT p95는 "5번째 스트림이 prefill을 마치는 시각"에 수렴한다(≈28.6–29.7 s). 이 값은 util(0.70/0.90)로 바뀌지 않는다.
- `queue_time p95=30.0 s`는 **히스토그램 버킷 상한(le=30)**이지 점 추정이 아니다. 위 계단과 정합하지만, 정확한 대기 분포는 버킷 해상도 이하로는 **미측정**이다.

## 4. util 0.70 vs util 0.90 (동일 조건)

원자료: `util070_15k_apcoff.json` vs `util090_baseline_15k_apcoff.json`, `experiment_summary.json`.

- TTFT/ITL/tok/s는 두 arm이 사실상 같다:
  - TTFT p95 worst: **28,698 vs 28,666 ms** (Δ +32 ms)
  - ITL p95 worst: **782.3 vs 767.3 ms** (Δ +14.9 ms)
  - tok/s 합계: 23.96–27.27 vs 25.60–26.47
- 갈리는 것은 **KV 비율과 free**뿐이다(절대 KV 토큰은 ~77.4k로 동일):
  - KV peak: **73.6% vs 47.0%** (같은 부하, 풀만 105,232 vs 164,880)
  - free 부하 10초 후: **3,480 vs 176 MiB**
  - KV 여유: 27,796 vs 87,336 tokens
- 해석: util을 낮추면 **용량(headroom)을 KV에서 데스크톱/여유로 넘긴다.** 성능(TTFT/ITL)은 그대로다. 즉 5×15k에서 "free ≥1,024 MiB" 게이트는 util 0.70에서만 통과한다.

## 5. `free 3,697 MiB` 주장 검증

- 주장 출처: util 0.70, **C01 3동시 24k**, 부하 후 free **3,697 MiB**, KV 105,232 tokens (`A-baseline.md:25-26`, `A-requirements.md:45-46`).
- 이번 측정: util 0.70, **5동시 15.3k, APC-off**(≈76.8k KV), 부하 10초 후 free **3,480 MiB**.
- 차이: **−217 MiB (−5.9%)**. 게이트(≥1,024 MiB) 대비 +2,456 MiB 여유.
- 판정: **주장은 근사 재현된다.** 조건이 다르다(3×24k → 5×15k, 부하가 더 무거움)는 점을 감안하면 3,480은 3,697과 정합적이다. idle free는 3,898 MiB로, 부하가 free를 ~418 MiB 끌어내린다.
- 대조(util 0.90): 같은 5×15k에서 free **176 MiB**로, 1,024 게이트를 **실패**한다. 즉 "util 0.90은 free가 부족하다"는 기존 서술(306 MiB 계열)과 같은 방향·같은 크기다.

## 6. 원복과 최종 검증

- 최종 상태: base compose로 vLLM 재생성 → `GPU_MEM_UTIL=0.90`, **APC on**(`enable_prefix_caching=True`), KV **164,880 tokens**, idle free 594 MiB.
- `docker compose ps`(`compose_ps_after_restore.log`): vllm `Up (healthy)`, litellm `Up`, prometheus `Up`.
- `phase2_check.py`(`phase2_check_after_restore.log`): **RESULT: OK (10 pass, 0 fail, 0 skip)**, exit 0.
  - P01 config, P02 3서비스/vllm healthy, P03 GPU, P04–P07 LiteLLM 200/stream/401/동일 content, P08 metrics+Prometheus, P09 5/5 동시+6번째 200, P10 memory.used 15,459 ≤16,000.
- 금지 준수: `infra/.env` 미열람·미수정, 키 출력 없음, 커밋·푸시·강제리셋·볼륨삭제 없음. 운영 기본값 영구 변경 없음(임시 override만 사용, 종료 시 base로 복귀). 5×32k·fp8 KV·TP=2·모델 교체는 이번 작업에서 결정하지 않았다.

## 7. 원자료 파일 맵

| 파일 | 내용 |
|---|---|
| `data/stage2/util070/util070_15k_apcoff.json` | **주 측정** util 0.70, 5×15360×3, APC off, runs+aggregate 원본 |
| `data/stage2/util070/util070_apcoff_free10s.json` | util 0.70 부하 직후/10초 후 nvidia-smi free |
| `data/stage2/util070/util090_baseline_15k_apcoff.json` | **baseline** util 0.90, 동일 조건 |
| `data/stage2/util070/util090_apcoff_free10s.json` | util 0.90 부하 직후/10초 후 free |
| `data/stage2/util070/experiment_summary.json` | 4종 병합 요약(파생·delta·claim check) |
| `data/stage2/util070/phase2_check_after_restore.log` | 원복 후 phase2 10/10 |
| `data/stage2/util070/compose_ps_after_restore.log` | 원복 후 compose ps |
| `data/stage2/util070/override-util070.yml` / `override-util090-apcoff.yml` | 사용한 임시 compose override |
| `data/stage2/util070/run_direct_vllm.py` / `summarize.py` / `sample_free.py` / `wait_healthy.py` | 실행·요약 도구 |
| `data/stage2/util070/util070_15k.json` | (보조) LiteLLM 경유 APC-on, 5×15360×3, **14/15**(콜드 1건 LiteLLM 429 게이트웨이 아티팩트) |
| `data/stage2/util070/util070_15k_direct.json` | (보조) direct APC-on, 15/15이지만 prefix 캐시가 이미 데워져 **전 구간 warm**(용량 대표성 없음) |

## 8. 판정 후보 (Verifier-Team-Member가 원자료로 판정)

계획 ID6 합격선(`H-stage2-plan-evidence.md:39`) 대비:

| 조건 | 임계 | util 0.70 측정 | 후보 |
|---|---|---|---|
| 5스트림 HTTP 200 | 5/5 (×3 = 15/15) | 15/15 | **PASS** |
| kv usage peak | ≤ 0.85 | 0.736 | **PASS** |
| free 부하 후 | ≥ 1,024 MiB | 3,480 MiB | **PASS** |
| TTFT p95 | ≤ 25,000 ms (D01) | 28,698 ms (worst) | **FAIL** |

즉 후보 판정은 **3 PASS / 1 FAIL**이며, 실패 항목은 util이 아니라 prefill/스케줄링(배치 직렬화)에서 온다. 이 문서는 후보만 제시하고 최종 판정은 검증자에게 넘긴다.

## 9. 한계 · 미측정 (명시)

- `max_tokens=256`으로 측정. **출력 p95 1,024(D01) 조건은 미측정** — ITL p95·tok/s는 256 기준이며 1,024에서 달라질 수 있다.
- APC-off는 **측정 제어**다. 운영 기본(APC on)에서 **disjoint 15k 프롬프트**로 잰 값은 **미측정**(APC-on 하네스는 공유 prefix라 용량 대표성이 없음).
- free는 호스트 `nvidia-smi`로 측정. 데스크톱이 VRAM을 공유하므로 idle free는 세션마다 흔들린다(util 0.90 부팅 KV가 정본 165,456 대신 164,880으로 잡힌 것도 같은 이유). 절대 KV 토큰(~77.4k)은 안정적이다.
- `queue_time p95=30 s`는 히스토그램 **버킷 상한**이다. 실제 대기 분포의 점 추정은 미측정.
- 5×32k, fp8 KV, TP=2, 모델 교체는 이번 Task 범위 밖이며 측정·결정하지 않았다.
- 초기 LiteLLM 경유 런에서 콜드 1건 429가 났다(`util070_15k.json`, 14/15). 원인은 LiteLLM `max_parallel_requests=5` 슬롯 캡이며 vLLM 한도가 아니다. 주 측정은 direct :18000으로 이 아티팩트를 제거했다.
- 보안 메모(범위 밖이지만 발견): vLLM v0.11.0 기동 로그의 `non-default args` 줄이 `--api-key` 값을 **평문**으로 출력한다. 값은 이 문서·보고·원자료에 기재하지 않았다. 로그 접근 제한 또는 마스킹을 권고한다.
