# G15 bring-up gate — vLLM v0.20.2 + Ornith bnb NF4 (A안, S1-S3)

- task `w1` (wave 1, profile write), run `run_inst_af82cb368efc40538611_96`, 2026-12-09 KST
- 목적: G07 bring-up gate. vLLM **v0.20.2** 이미지로 G14와 동일 config(Ornith bnb NF4, b4096, util 0.85, 16384/5, fp8 KV, prefix caching)를 기동해 health/모델 로딩/KV 캐시 생성까지 확인한다. **측정(S4-S7)은 이 run의 범위가 아니다.**
- A안 승인: 사용자의 계속 지시를 A1-A7 승인으로 해석. A2 `ignore_eos`는 사용하지 않는다.

## 0. preflight (S1 전)

| 항목 | 값 | 근거 |
|---|---|---|
| 이미지 | `vllm/vllm-openai:v0.20.2` 로컬 존재(31.8GB) | `docker images` |
| 볼륨 | `orn15-models` external 존재 | `docker volume inspect` |
| 프로덕션 | `local-llm-vllm` Up 6 hours (healthy), `/health` 200 (127.0.0.1:8000, publish 18000) | `docker ps`, `docker port` |
| GPU | used 15,412 / free 639 / total 16,311 MiB | `nvidia-smi` |
| 실행 중 vLLM | 1개(프로덕션) | `docker ps --filter ancestor` |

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
| GPU | used **605** MiB / free 15,446 MiB (15,412 → 605, **14.8 GiB 감소**) |

**gate G-stop: PASS** (vLLM 0개, used 12 GiB 이상 감소).
원자료: `raw/nvidia-smi-pre-stop.csv` (`15412 MiB, 639 MiB`).

## 2. S2 up

- compose: `compose-exp.yml` (g14 compose 복사, `name`/`container_name`=`orn15-g15`, image `vllm/vllm-openai:v0.20.2`, 포트 `127.0.0.1:18011`, 동일 command).
- snapshot: `docker compose -f ...\compose-exp.yml -p orn15-g15 config` → `raw/20-config-snapshot.yml`.

```bat
docker compose -f ...\g15-ornith-vllm0202\compose-exp.yml -p orn15-g15 up -d
```

| 결과 | 값 |
|---|---|
| 컨테이너 | **orn15-g15 1개** Up, `127.0.0.1:18011->8000/tcp` |
| API key | 없음(localhost 전용) |

**gate S2: PASS** (실험 컨테이너 1개, 18011 publish, localhost 전용).

## 3. S3 health / models / KV

```bat
curl.exe -s -o NUL -w "%%{http_code}" http://127.0.0.1:18011/health   (10 s 간격 60회)
curl.exe -s http://127.0.0.1:18011/v1/models
docker logs orn15-g15
```

| 항목 | 결과 | gate |
|---|---|---|
| `/health` | **200**, 폴링 **13회째**(attempt 1-12 = 000, 약 120 s 후) | 200 ≤600 s **PASS** |
| `/v1/models` | 200, `id=ornith15`, root `ornith-ai/Ornith-1.5-9B`, `max_model_len=16384` | id 일치 **PASS** |
| KV 캐시 로그 | `Available KV cache memory: 3.18 GiB` / `GPU KV cache size: 146,711 tokens` / `Maximum concurrency for 16,384 tokens per request: 8.95x` | 존재 **PASS** |

**gate G-health: PASS.**

로그 핵심 줄 (verbatim, `raw/12-vllm-startup.log`):

```
Using fp8 data type to store kv cache. ...
Initializing a V1 LLM engine (v0.20.2) with config: ... quantization=bitsandbytes, kv_cache_dtype=fp8, max_seq_len=16384, served_model_name=ornith15, enable_prefix_caching=True, max_num_batched_tokens=4096, max_num_seqs=5 ...
Available KV cache memory: 3.18 GiB
GPU KV cache size: 146,711 tokens
Maximum concurrency for 16,384 tokens per request: 8.95x
init engine (profile, create kv cache, warmup model) took 114.11 s (compilation: 42.16 s)
```

기동 후 GPU: used **12,924** / free **3,127** / total 16,311 MiB (`raw/nvidia-smi-post-up.csv`).

## 4. 관찰 사항 (v0.20.2)

1. **CUDA graph memory profiling 경고**: `--gpu-memory-utilization=0.8500`이 profiling 없이 쓰던 이전 버전과 달리 v0.20.2에서는 `0.8213`과 동등하다는 경고가 있다. 동일 유효 KV 크기를 원하면 `0.8787`로 올리라는 안내. 이번 run은 G14와 동일한 0.85를 유지했다(변수는 이미지 버전 하나).
2. **Mamba cache 'align' 모드 경고**: prefix caching 시 Qwen3_5 계열은 Mamba cache `align` 모드가 기본이며 Mamba layer 지원은 experimental이라는 경고. 기동은 정상 완료.
3. 로딩은 bitsandbytes NF4로 정상 완료. `qwen3_xml`/`qwen3` parser 인자도 그대로 수용됨(non-default args 로그 확인).

## 5. 산출물 (raw/)

- `12-vllm-startup.log` — `docker logs orn15-g15` 전체
- `20-config-snapshot.yml` — `docker compose config` 스냅샷
- `container-inspect.json` — `docker inspect orn15-g15`
- `nvidia-smi-pre-stop.csv` / `nvidia-smi-post-up.csv` — stop 전 / 기동 후 GPU

## 6. 상태

- S1-S3 완료, G-stop·S2·G-health **전부 PASS**. 실험 컨테이너 `orn15-g15`는 **기동 유지 중**(측정 또는 down 지시 대기).
- 프로덕션 `local-llm-vllm`은 **stop 상태**다. down→start→`/health=200` 복구는 후속 단계 지시(또는 실패 시 즉시 복구) 규칙을 따른다.
