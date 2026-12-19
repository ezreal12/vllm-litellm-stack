# Ornith-1.0-9B 4-bit bring-up — w1 / ornith-r3 (2026-12-04, A안 직렬)

- Task: `w1` (wave 1, profile write), run `run_inst_af82cb368efc40538611_67`
- 범위: `vllm/vllm-openai:v0.19.1` + `exp-ornith_exp-models` 볼륨의 Ornith-1.0-9B를 4-bit(bitsandbytes in-flight)로 1회 상주시키고, 프로덕션 `local-llm-vllm`을 내렸다가 복구한다.
- 표기: `[CMD]`=이 작업에서 실행한 명령/출력, `[raw/...]`=이 디렉터리의 원자료 파일, `계산`=산술, `미확인`=근거 없음.
- **결론 먼저:** 4-bit in-flight 양자화는 성공했다. `--quantization bitsandbytes`로 bf16 18.8GB 체크포인트를 로드 시 NF4로 줄여 **모델 로드 7.8 GiB**, **KV 3.74 GiB(60,192 tokens, 10.50x)** 를 확보했고, 5×15,360+max_tokens 1,024 5동시를 **3회 모두 5/5 성공**시켰다(→ `concurrency-ornith-r3.md`). 다만 TTFT p95는 28.2초로 D01 25초를 넘었다. 부모 지시 #276의 추가 1회(`batched 16384`/`util 0.87`)는 TTFT p95 ~100초로 더 나빠져 **최종 구성은 `batched 8192`/`util 0.90`** 이다. 프로덕션은 복구되어 `healthy`, `/health=200`이다.

---

## 1. 환경과 자산

| 항목 | 값 | 근거 |
|---|---|---|
| GPU | NVIDIA GeForce RTX 5060 Ti, driver 610.88, 16,311 MiB, cc 12.0 | `[raw/model-image-evidence.txt]` (`nvidia-smi --query-gpu=...`) |
| 이미지 | `vllm/vllm-openai:v0.19.1`, digest `sha256:2622f38a0aa646c15ccc27bd5033911a58fd94ac69fd8f86aba0692d77cfe5b9` | `[raw/model-image-evidence.txt]` (`docker image inspect`) |
| 런타임 | vLLM 0.19.1, bitsandbytes 0.49.2, torch 2.10.0+cu129 | `[raw/model-image-evidence.txt]` (`docker run --entrypoint python3 ...`) |
| 모델 볼륨 | `exp-ornith_exp-models` (external) | `[CMD] docker compose ...` |
| 모델 경로 | `/root/.cache/huggingface/Ornith-1.0-9B` (repo `ornith-ai/Ornith-1.0-9B`) | `[raw/vllm-ornith-r3-healthy.log:20]` |
| 모델 크기 | safetensors 4-shard 합 **18,819,721,120 bytes** (4,942,706,120 + 4,987,757,928 + 4,954,810,240 + 3,934,446,832), `du -sh /m` = `18G` | `[CMD] docker run --rm -v exp-ornith_exp-models:/m --entrypoint sh vllm/vllm-openai:v0.19.1 -c "find /m ... -printf '%s %p\n'"` |
| 모델 config | `dtype=bfloat16`, `Qwen3_5ForConditionalGeneration`, 32 layers(8 full + 24 linear), `max_position_embeddings=262144` | 이전 run 원자료 `experiments/ornith/raw/model-config.json` |

> 모델은 볼륨에 이미 받아둔 로컬 디렉터리를 `--model`로 지정해 재다운로드 없이 재사용했다. repo id 동일성은 유지된다.

---

## 2. A안 전이 (한 번에 한 모델) — 최종 구성 `batched 8192`/`util 0.90`

| 시각(호스트) | 사건 | vLLM running | VRAM used/free (MiB) | 근거 |
|---|---|---|---:|---|
| 08:59:42 | BEFORE: 프로덕션 `local-llm-vllm` healthy | 1(prod) | 15,105 / 946 | `[raw/before.txt]` |
| 09:00:03 | `docker stop local-llm-vllm` | 0 | 298 / 15,753 | `[raw/before.txt]` |
| 09:00:32 | 임시 compose `-p ornith-r3 up -d` | 1(exp) | – | `[raw/compose-up-ornith-r3.log]` |
| 09:03:24경 | **healthy t=172s**, `/health` http 200 | 1(exp) | 13,928 / 2,123 | `[raw/health-poll-ornith-r3.log]` |
| 09:05:55 | `/v1/models` = `ornith-9b`, `max_model_len=16384` | 1(exp) | – | `[raw/models.json]`, `[raw/models-and-smi.txt]` |
| 09:07:30 | 1스트림 smoke 성공(TTFT 347.7ms, 32 tok) | 1(exp) | – | `[raw/smoke-1stream.json]` |
| 09:07:32 | tool_calls 성공(`tool_calls=1`, `finish=tool_calls`, args JSON valid) | 1(exp) | – | `[raw/tool-probe.json]` |
| 09:13:06–09:19:10 | perf 1스트림×3 + 5동시×3 | 1(exp) | free min 169 | `[raw/perf-summary.json]`, `[raw/perf-run.out]` |
| 09:21:44 | 실험 teardown | 0 | 15,864 / 187 → 329 / 15,722 | `[raw/restore-vllm-r3.log]` |
| 09:21:47 | `docker start local-llm-vllm` | 1(prod) | – | `[raw/restore-vllm-r3.log]` |
| 09:22:17경 | 프로덕션 **healthy t=30s**, `/health=200` | 1(prod) | 15,136 / 915 | `[raw/health-poll-prod-r3.log]`, `[raw/restore-vllm-r3.log]` |
| 09:22:47 | 최종 확인 `Up (healthy)`, `/health=200` | 1(prod) | 15,136 / 915 | `[raw/restore-vllm-r3.log]` |

---

## 3. 기동 구성 (실제 적용값)

`[raw/vllm-ornith-r3-healthy.log:20]`의 `non-default args` 원문 그대로:

```
'max_model_len': 16384, 'quantization': 'bitsandbytes',
'max_num_batched_tokens': 8192, 'max_num_seqs': 5,
'kv_cache_dtype': 'fp8', 'enable_prefix_caching': True,
'enable_auto_tool_choice': True, 'tool_call_parser': 'qwen3_xml',
'reasoning_parser': 'qwen3', 'served_model_name': ['ornith-9b']
```

| 플래그 | 값 | 역할/근거 |
|---|---|---|
| `--model` | `/root/.cache/huggingface/Ornith-1.0-9B` | 볼륨 재사용, `[raw/vllm-ornith-r3-healthy.log:20]` |
| `--quantization` | `bitsandbytes` | in-flight 4-bit. vLLM 0.19.1은 이 값이면 `load_format=bitsandbytes`로 강제하고, 체크포인트에 `quantization_config`가 없으면 로드 중 NF4로 양자화한다(아래 §4) |
| `--max-model-len` | `16384` | 15,360 프롬프트 + 1,024 출력 수용 |
| `--max-num-seqs` | `5` | 5동시 |
| `--max-num-batched-tokens` | `8192` | 최종값(지시 #276의 16384는 실패, §6) |
| `--gpu-memory-utilization` | `0.90` | 최종값(지시 #276의 0.87은 실패, §6) |
| `--kv-cache-dtype` | `fp8` | KV를 fp8로. config 로그에 `kv_cache_dtype=fp8` 확인 |
| `--enable-prefix-caching` | on | hybrid mamba align 모드(experimental) |
| `--enable-auto-tool-choice` / `--tool-call-parser qwen3_xml` / `--reasoning-parser qwen3` | on | tool_calls/추론 파서. `[raw/tool-probe.json]` |
| port | `127.0.0.1:18003:8000` | 프로덕션(18000)과 분리 |

compose 원문: `.opencode/state/ornith-iquest-r3/w1/compose-exp-ornith-r3.yml` (프로덕션 compose/.env는 수정하지 않음).

---

## 4. 4-bit가 실제로 어떻게 적용됐나 (근거)

1. 공식 문서: vLLM BitsAndBytes — "Inflight quantization: load as 4bit quantization … `quantization=\"bitsandbytes\"`", OpenAI 서버에서는 `--quantization bitsandbytes`. <https://docs.vllm.ai/en/stable/features/quantization/bnb/>
2. 이미지 소스: `.../vllm/model_executor/model_loader/bitsandbytes_loader.py`
   - `create_load_config()`는 `quantization == "bitsandbytes"`이면 `load_format = "bitsandbytes"`로 설정.
   - 체크포인트 `config.json`에 `quantization_config`가 없으면 `pre_quant=False` → `_unquantized_generator()`가 각 Linear 가중치를 `quantize_4bit(..., quant_type="nf4", compress_statistics=True)`로 변환.
3. 실제 로그: `Loading weights with BitsAndBytes quantization. May take a while ...` `[raw/vllm-ornith-r3-healthy.log:43]`.

> v0.19.1 이미지에는 bitsandbytes 0.49.2가 포함되어 별도 플러그인 설치 없이 동작했다(`[raw/model-image-evidence.txt]`).

---

## 5. 메모리 회계 (4-bit vs 이전 FP8 run)

| 항목 | 4-bit (이번, bnb) | FP8 (이전 run) | 배수 | 근거 |
|---|---:|---:|---:|---|
| 모델 로드 | **7.8 GiB** | 10.8 GiB | 0.72x | `[raw/vllm-ornith-r3-healthy.log:44]`; 이전 `experiments/ornith/raw/vllm-20064-healthy.log` |
| 가용 KV | **3.74 GiB** | 0.71 GiB | 5.27x | `[raw/vllm-ornith-r3-healthy.log:68]`; 이전 동로그:57 |
| KV 토큰 | **60,192** | 5,808 | 10.36x | `[raw/vllm-ornith-r3-healthy.log:70]`; 이전 동로그:59 |
| 16,384토큰 요청 최대 동시성 | **10.50x** | 1.00x (@20,064) | 10.5x | `[raw/vllm-ornith-r3-healthy.log:88]`; 이전 동로그:60 |
| CUDA graph 추정 | 0.46 GiB | 0.05 GiB | 9.2x | `[raw/vllm-ornith-r3-healthy.log:67]`; 이전 동로그:? |
| init engine | 133.55 s | 180.40 s | 0.74x | `[raw/vllm-ornith-r3-healthy.log:91]`; 이전 동로그 |
| healthy 시 used/free | 13,928 / 2,123 | 13,463 / 2,588 | – | `[raw/models-and-smi.txt]`; 이전 `experiments/ornith/raw/vllm-20064-healthy.log:112-113` |

- 4-bit 모델 로드가 7.8 GiB인 이유: NF4 가중치(이론 하한 ~4.4 GiB)에 per-block quant state, bf16 임베딩/비양자화 레이어, 로드 버퍼가 더해진다. 정확한 구성별 분해는 **미확인**이다.
- KV가 3.74 GiB로 늘어 5×15,360(76,800 토큰)을 완전 동시 상주시키지는 못하지만(60,192 토큰), chunked prefill + queue로 **5/5 완료**했다(다음 문서).

---

## 6. 지시 #276 추가 1회 — `batched 16384`/`util 0.87` (실패, 최종 구성 아님)

지시: "문서 마감 전 추가 1회만 … 목표 TTFT p95<25s & free≥1GiB. 통과하면 이 구성을 최종, 실패하면 기존 8192/0.90 결과 유지."

| 항목 | 값 | 근거 |
|---|---|---|
| 기동 | healthy t=193s, idle 12,929 used / 3,122 free | `[raw/health-poll-d276.log]` |
| KV | 2.63 GiB, 42,240 tokens, 7.41x | `[raw/vllm-ornith-r3b-d276-healthy.log]` |
| 5동시 rep1 | 5/5, TTFT p95 99,525.98ms, free min 58 MiB, 17.15 tok/s | `[raw/d276/perf-c5-r1.json]` |
| 5동시 rep2 | 5/5, TTFT p95 103,366.82ms, free min 75 MiB, 16.47 tok/s | `[raw/d276/perf-c5-r2.json]` |
| 5동시 rep3 | 5/5, TTFT p95 100,023.26ms, free min 57 MiB, 17.17 tok/s | `[raw/d276/perf-c5-r3.json]` |
| 판정 | **두 목표 모두 실패** → 기존 8192/0.90 유지 | 위 3개 run |

원인(관찰): `util 0.87`이 KV를 3.74→2.63 GiB로 줄여 동시 상주 여력이 줄었고, `batched 16384`에도 TTFT p95가 ~100초로 악화됐다. 부하 중 free도 57–75 MiB로 1 GiB에 못 미쳤다. 상세 메커니즘 분해는 **미확인**.

지시 #276 종료 후 프로덕션 복구: `09:41:30` `Up (healthy)`, `/health=200`, 15,136 used / 915 free `[raw/restore-vllm-d276.log]`.

---

## 7. 프로덕션 복구 (완료)

```
[raw/restore-vllm-r3.log]
=== TEARDOWN + PROD RESTART 2026-12-04 09:21:44 ===
15864 MiB, 187 MiB
... Container ornith-r3-vllm Removed ...
329 MiB, 15722 MiB
local-llm-vllm
=== FINAL 2026-12-04 09:22:47 ===
local-llm-vllm | vllm/vllm-openai:v0.11.0 | Up 56 seconds (healthy) | 0.0.0.0:18000->8000/tcp
health: 200
2026/12/04 09:22:47.566, 16311 MiB, 15136 MiB, 915 MiB
```

- 실험 컨테이너 `ornith-r3-vllm`/`ornith-r3b-vllm`는 제거됐고, 현재 running vLLM은 프로덕션 1개뿐이다.
- 프로덕션 compose/.env는 수정하지 않았다. 임시 compose만 `-p ornith-r3`, `-p ornith-r3b`로 사용했다.
- 프로덕션 `/v1/models`는 `--api-key` 보호로 401을 반환한다(비밀값은 읽지 않음). healthy 판정은 docker health + `/health=200`으로 확인했다.

---

## 8. 재현 명령

```bat
:: 실험 compose (state 디렉토리, 프로덕션과 분리)
docker compose -p ornith-r3 -f .opencode\state\ornith-iquest-r3\w1\compose-exp-ornith-r3.yml up -d
python .opencode\state\ornith-iquest-r3\w1\poll_health.py ornith-r3-vllm 1200 docs\research\2026-12-ornith-iquest\experiments\ornith-r3\raw\health-poll-ornith-r3.log http://127.0.0.1:18003/health
docker logs ornith-r3-vllm > docs\research\2026-12-ornith-iquest\experiments\ornith-r3\raw\vllm-ornith-r3-healthy.log 2>&1
python .opencode\state\ornith-iquest-r3\w1\bench_ornith.py --outdir docs\research\2026-12-ornith-iquest\experiments\ornith-r3\raw --mode smoke
python .opencode\state\ornith-iquest-r3\w1\bench_ornith.py --outdir docs\research\2026-12-ornith-iquest\experiments\ornith-r3\raw --mode tool
python .opencode\state\ornith-iquest-r3\w1\bench_ornith.py --outdir docs\research\2026-12-ornith-iquest\experiments\ornith-r3\raw --mode perf --concurrency 1,5 --reps 3 --target-tokens 15360 --max-tokens 1024
docker compose -p ornith-r3 -f .opencode\state\ornith-iquest-r3\w1\compose-exp-ornith-r3.yml down
docker start local-llm-vllm
python .opencode\state\ornith-iquest-r3\w1\poll_health.py local-llm-vllm 300 docs\research\2026-12-ornith-iquest\experiments\ornith-r3\raw\health-poll-prod-r3.log http://127.0.0.1:18000/health
```

---

## 9. 한계·미확인

1. 4-bit in-flight 양자화의 정확도 손실(품질)은 이번 범위에서 정량 평가하지 않았다(코드/JSON 프로브만). **미확인**.
2. `Model loading took 7.8 GiB`의 구성별(가중치/quant state/임베딩) 분해는 **미확인**.
3. `--kv-cache-dtype fp8`이 hybrid mamba KV 회계에 미치는 정확한 영향은 **미확인**. `kv_cache_usage_perc`가 5×15K에서 0.40에 그친 이유도 **미확인**이나, `waiting max 4`, `running max 5`로 실제 5요청이 모두 수행됐다.
4. prefix cache hit/query 총계는 계측기 집계가 `_created` 게이지를 섞어 신뢰할 수 없다 → **미확인**.
5. TTFT p95 28.2초는 D01(25초) 미달이다. 이는 4-bit bring-up 성공과 별개의 성능 판정이다(→ `concurrency-ornith-r3.md`).

---

## 10. 원자료 인덱스 (모두 `experiments/ornith-r3/raw/`)

| 파일 | 내용 |
|---|---|
| `before.txt` | BEFORE/stop prod 시점 docker ps + nvidia-smi |
| `compose-up-ornith-r3.log` | 최종 구성 compose up |
| `health-poll-ornith-r3.log` | 10초 간격 health poll, healthy t=172s |
| `vllm-ornith-r3-healthy.log` | 기동 전체 로그 + 핵심 라인(20,43,44,67,68,70,88,91) |
| `models.json`, `models-and-smi.txt`, `tokenize-smoke.json` | `/v1/models`, healthy nvidia-smi |
| `smoke-1stream.json`, `tool-probe.json` | 1스트림·tool_calls 프로브 |
| `perf-c1-r*.json`, `perf-c5-r*.json`, `perf-summary.json`, `perf-run.out` | 1스트림×3, 5동시×3 원자료/요약 |
| `nvidia-smi-c*-r*.csv`, `metrics-c*-r*.json` | 1Hz VRAM, 2s `/metrics` 스크랩 |
| `restore-vllm-r3.log`, `health-poll-prod-r3.log` | teardown + 프로덕션 복구 healthy |
| `directive276-before.txt`, `compose-up-d276.log`, `health-poll-d276.log`, `vllm-ornith-r3b-d276-healthy.log`, `d276/*`, `restore-vllm-d276.log` | 지시 #276 추가 1회 전 과정 |
| `model-image-evidence.txt` | GPU/이미지 digest/런타임 버전 |
