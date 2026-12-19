# G16 bring-up gate — vLLM v0.20.2 + IQuest-14B int4 (A안, S1-S3)

- task `w1` (wave 1, profile write), run `run_inst_af82cb368efc40538611_99`, 2026-12-09 KST
- 목적: G08 bring-up gate. vLLM **v0.20.2** 이미지로 G12와 동일 config(IQuest int4, b8192, util 0.85, 16384/5, fp8 KV, prefix caching, qwen3_coder)를 기동해 health/모델 로딩/KV 캐시 생성까지 확인한다. **측정(S4-S7)은 이 run의 범위가 아니다.**
- A안 승인: 사용자의 계속 지시를 A1-A7 승인으로 해석. A2 `ignore_eos`는 사용하지 않는다.

## 0. preflight (S1 전)

| 항목 | 값 | 근거 |
|---|---|---|
| 이미지 | `vllm/vllm-openai:v0.20.2` 로컬 존재(31.8GB) | `docker images` |
| 볼륨 | `exp-iquest_exp-models` external 존재 | `docker volume inspect` |
| 프로덕션 | `local-llm-vllm` Up 41 minutes (healthy), 1개 | `docker ps` |
| GPU | used 15,403 / free 648 / total 16,311 MiB | `nvidia-smi` |
| 실행 중 vLLM | 1개(프로덕션) | `docker ps` |

## 1. S1 stop

```bat
docker stop local-llm-vllm
docker ps --filter "ancestor=vllm/vllm-openai:v0.11.0" --format "{{.Names}} {{.Status}}"
nvidia-smi --query-gpu=memory.used,memory.free --format=csv,noheader
```

| 결과 | 값 |
|---|---|
| stop | `local-llm-vllm` (정상 반환, kill 불필요) |
| vLLM 실행 컨테이너 | **0개** (출력 없음) |
| GPU | used **596** MiB / free 15,455 MiB (15,403 → 596, **~14.5 GiB 감소**) |

**gate G-stop: PASS** (vLLM 0개, used 12 GiB 이상 감소).
원자료: `raw/nvidia-smi-pre-stop.csv`.

## 2. S2 up

- compose: `compose-exp.yml` (g12 compose 기반, `name`/`container_name`=`iq14-g16`, image `vllm/vllm-openai:v0.20.2`, 포트 `127.0.0.1:18012`, 동일 command).
- snapshot: `docker compose -f ...\compose-exp.yml -p iq14-g16 config` → `raw/20-config-snapshot.yml`.

```bat
docker compose -f ...\g16-iquest-vllm0202\compose-exp.yml -p iq14-g16 up -d
```

| 결과 | 값 |
|---|---|
| 컨테이너 | **iq14-g16 1개** Up, `127.0.0.1:18012->8000/tcp` |
| API key | 없음(localhost 전용) |

**gate S2: PASS** (실험 컨테이너 1개, 18012 publish, localhost 전용).

## 3. S3 health / models / KV

```bat
curl.exe -s -o NUL -w "%{http_code}" http://127.0.0.1:18012/health   (10 s 간격 60회)
curl.exe -s http://127.0.0.1:18012/v1/models
docker logs iq14-g16
```

| 항목 | 결과 | gate |
|---|---|---|
| `/health` | **200**, attempt 5 (50 s, attempt 1-4 = 000) | 200 ≤600 s **PASS** |
| `/v1/models` | 200, `id=iquest14`, root `/models/IQuest-Coder-V1-14B-Instruct-int4`, `max_model_len=16384` | id 일치 **PASS** |
| KV 캐시 로그 | `Available KV cache memory: 3.43 GiB` / `GPU KV cache size: 64,224 tokens` / `Maximum concurrency for 16,384 tokens per request: 3.92x` | 존재 **PASS** |

**gate G-health: PASS.**

로그 핵심 줄 (verbatim, `raw/12-vllm-startup.log`):

```
Using fp8 data type to store kv cache. ...
Initializing a V1 LLM engine (v0.20.2) with config: model='/models/IQuest-Coder-V1-14B-Instruct-int4', ... quantization=compressed-tensors, kv_cache_dtype=fp8, max_seq_len=16384, served_model_name=iquest14, enable_prefix_caching=True, max_num_batched_tokens=8192, max_num_seqs=5 ...
Available KV cache memory: 3.43 GiB
GPU KV cache size: 64,224 tokens
Maximum concurrency for 16,384 tokens per request: 3.92x
init engine (profile, create kv cache, warmup model) took 50.77 s (compilation: 17.42 s)
```

기동 후 GPU: used **13,435** / free **2,616** / total 16,311 MiB (`raw/nvidia-smi-post-up.csv`).

## 4. 관찰 사항 (v0.20.2)

1. **CUDA graph memory profiling 경고**: `--gpu-memory-utilization=0.8500`이 profiling 없이 쓰던 이전 버전과 달리 v0.20.2에서는 `0.8236`과 동등하다는 경고. 동일 유효 KV 크기를 원하면 `0.8764`로 올리라는 안내. 이번 run은 G12와 동일한 0.85를 유지했다(변수는 이미지 버전 하나).
2. `quantization=compressed-tensors`로 인식되어 int4 weights 로딩 정상 완료. `qwen3_coder` tool parser 인자도 그대로 수용됨(non-default args 로그 확인).
3. KV 64,224 tokens / 3.92x concurrency는 G12 v0.19.1(IQuest int4, b8192, u0.85) 대비 CUDA graph profiling 차이를 반영한 값이다.

## 5. 산출물 (raw/)

- `12-vllm-startup.log` — `docker logs iq14-g16` 전체
- `20-config-snapshot.yml` — `docker compose config` 스냅샷
- `container-inspect.json` — `docker inspect iq14-g16`
- `nvidia-smi-pre-stop.csv` / `nvidia-smi-post-up.csv` — stop 전 / 기동 후 GPU

## 6. 상태

- S1-S3 완료, G-stop·S2·G-health **전부 PASS**. 실험 컨테이너 `iq14-g16`는 **기동 유지 중**(측정 또는 down 지시 대기).
- 프로덕션 `local-llm-vllm`은 **stop 상태**다. down→start→`/health=200` 복구는 후속 단계 지시(또는 실패 시 즉시 복구) 규칙을 따른다. 프로덕션 중단 창은 w1~w3이다.
