# H — Stage 2 conditional probes (ID8–ID10)

- run: `run_inst_af82cb368efc40538611_64`
- task: w6 · wave 8 · profile write
- 작성일: 2026-12-03
- 성격: 조건부 스모크 3건. **운영 기본값 영구 변경 0건**, fp8 KV 채택 0건, TP=2 구매/결정 0건, 모델 교체 0건.
- 판정 권한: 아래 PASS/FAIL/BLOCKED는 작업자 기록이다. 최종 판정은 Verifier-Team-Member가 원자료를 직접 읽어 내린다.
- 비밀값: `infra/.env`를 **직접 열람하거나 출력하지 않았다**(compose `--env-file`로 경로만 전달했고 값은 읽지 않음). 키는 환경변수 이름으로만 등장하며 값은 어디에도 없다. ID8 probe 컨테이너는 `--api-key` 없이 기동했다.

## 판정 요약

| ID | 실험 | 판정 | 명령(요약) | 원자료 | 사유 |
|---|---|---|---|---|---|
| ID8 | FP8 KV 스모크 (`--kv-cache-dtype fp8`) | **PASS** | `docker compose -p condstage2 --env-file infra/.env -f .../compose-fp8kv.yml up -d` → 3 prompts → 원복 | `data/stage2/conditional/id8_outputs.json`, `id8_applied_args.json`, `id8_boot_log_excerpt.txt` | fp8 KV로 부팅·health 200·3/3 유효 출력. attention backend = Triton(V1). 채택 안 함 |
| ID9 | KV 오프로드 네이티브 플래그 | **BLOCKED** | `docker run --rm=true --gpus all vllm/vllm-openai:v0.11.0 --help` + rg | `data/stage2/conditional/id9_help_kv_offload.txt`, `id9_vllm_help.txt` | `--kv-offloading-size`·`OffloadingConnector` 없음. `--cpu-offload-gb`(가중치), `--kv-transfer-config`(커넥터)만 존재 |
| ID10 | TP=2 / GPU 2장 | **BLOCKED** | `nvidia-smi -L`, `nvidia-smi topo -m` | `data/stage2/conditional/id10_nvidia_smi_L.txt`, `id10_nvidia_smi_topo_m.txt` | GPU 1장(RTX 5060 Ti). 2번째 GPU 부재로 TP=2 기동 불가 |

요약: PASS 1 · BLOCKED 2 · FAIL 0.

## ID8 — FP8 KV 스모크

### 절차
1. main vllm 컨테이너만 중지(`docker stop local-llm-vllm`). litellm/prometheus는 유지.
2. 임시 compose 파일 `data/stage2/conditional/compose-fp8kv.yml`로 **별도** 컨테이너 `cond-fp8-compose` 기동. 기존 named volume `infra_vllm-models`를 `external: true`로 재사용, 호스트 포트 `127.0.0.1:18001`.
3. `id8_applied_args.json`의 인자로 부팅. `--kv-cache-dtype fp8` 명시.
4. health 200 대기 후 짧은 프롬프트 3개(`/v1/chat/completions`, `temperature=0`, `max_tokens=32`).
5. 컨테이너 제거(`compose down`) 후 `docker compose -f infra/docker-compose.yml up -d vllm`으로 main 원복.

### 적용 인자 (docker inspect `.Config.Cmd`, 원문)
```
--model Qwen/Qwen2.5-7B-Instruct-AWQ
--served-model-name local-7b
--max-model-len 32768
--max-num-seqs 5
--max-num-batched-tokens 2048
--gpu-memory-utilization 0.90
--kv-cache-dtype fp8
--host 0.0.0.0 --port 8000
```
- API key 미설정(probe 전용). 원자료: `data/stage2/conditional/id8_applied_args.json`.

### 관측값 (원자료: `id8_boot_log_excerpt.txt`, `id8_outputs.json`)

| 항목 | 값 | 출처 |
|---|---|---|
| vLLM 버전 | 0.11.0 | boot log |
| KV cache dtype | `fp8` ("Using fp8 data type to store kv cache") | boot log `cache.py:180` |
| attention backend | **Triton backend on V1 engine** | boot log `cuda.py:361` |
| sampling backend | FlashInfer (top-p/top-k) | boot log |
| quantization | awq_marlin | boot log |
| tensor_parallel_size | 1 | boot log engine config |
| prefix caching | True(기본) | boot log engine config |
| model loading | 5.2036 GiB | boot log |
| KV cache memory | 8.81 GiB | boot log |
| GPU KV cache size | 329,760 tokens | boot log |
| 32,768-token 동시성 | 10.06x | boot log |
| engine init | 49.66 s | boot log |
| health 200까지 | 66.28 s | `id8_outputs.json` |

### 3개 프롬프트 (원자료: `id8_outputs.json`)

| id | prompt | HTTP | content | completion_tokens | latency_s | 유효 |
|---|---|---|---|---|---|---|
| p1 | Reply with exactly one word: OK | 200 | `OK` | 2 | 2.558 | ✅ |
| p2 | What is 2+2? Answer with only the number. | 200 | `4` | 2 | 0.064 | ✅ |
| p3 | Name one primary color. One word only. | 200 | `Red` | 2 | 0.072 | ✅ |

- 출력 유효성: 3/3 비어 있지 않고 UTF-8 정상, 프롬프트 의도와 일치.
- `latency_s`는 클라이언트 왕복 측정이며 TTFT/ITL 분해는 **미측정**이다.

### 판정
**PASS** — sm_120(RTX 5060 Ti) + vLLM 0.11.0에서 fp8 KV 경로가 실제로 부팅되고 추론이 동작함을 관측했다. 단, 이는 **스모크**이며 정확도·TTFT 이득은 측정하지 않았다. **fp8 KV는 채택하지 않는다**(운영 compose 변경 없음).

## ID9 — KV 오프로드

### 절차
- `--help`는 GPU 없이 실행하면 device 추론 단계에서 실패한다(원문: `id9_vllm_help.txt`).
  - `docker run --rm vllm/vllm-openai:v0.11.0 --help`
  - `RuntimeError: Failed to infer device type, ...`
- `--gpus all`을 붙여 재실행하고 `rg -i "offload|kv-cache-dtype|kv-transfer"`로 확인.
  - `docker run --rm=true --gpus all vllm/vllm-openai:v0.11.0 --help`

### help 원문(일치 3줄, `data/stage2/conditional/id9_help_kv_offload.txt`)
```
[--kv-cache-dtype {auto,bfloat16,fp8,fp8_e4m3,fp8_e5m2,fp8_inc}]
[--cpu-offload-gb CPU_OFFLOAD_GB]
[--kv-transfer-config KV_TRANSFER_CONFIG]
```

### 부재 확인
- `--kv-offloading-size`: **없음**.
- `OffloadingConnector`: **없음**.
- `kv-offloading`: **없음**. `offload` 히트는 `--cpu-offload-gb`(가중치 오프로드)뿐.
- KV 커넥터는 `--kv-transfer-config`(범용 JSON)로만 노출된다. "플래그만 켜는" 네이티브 KV 오프로드 경로는 없다.

### 판정
**BLOCKED** — 태스크 지시대로 플래그 부재 시 BLOCKED. 기동·TTFT 측정은 수행하지 않았다(원자료에 해당 값 없음 = 미측정).

## ID10 — TP=2 / GPU 2장

### 절차·원자료
- `nvidia-smi -L` → `data/stage2/conditional/id10_nvidia_smi_L.txt`
  ```
  GPU 0: NVIDIA GeForce RTX 5060 Ti (UUID: GPU-1118a397-b741-b89b-fcd5-4870452c8433)
  ```
- `nvidia-smi topo -m` → `data/stage2/conditional/id10_nvidia_smi_topo_m.txt` (GPU0 단일 노드, `GPU0 X`, 그 외 GPU 없음)

### 판정
**BLOCKED** — 물리 GPU가 1장뿐이라 `--tensor-parallel-size 2`를 기동할 수 없다. 하드웨어 구매는 하지 않았고, TP=2 결정도 내리지 않는다. TP=2 성능은 **미측정**.

## 원복·회귀 확인

| 확인 | 결과 | 원자료 |
|---|---|---|
| main vllm 원복 | `docker compose -f infra/docker-compose.yml up -d vllm` → running/healthy | `compose_ps_final.txt` |
| `docker compose ps` | vllm healthy, litellm up, prometheus up | `compose_ps_final.txt` |
| `phase2_check.py` | **10/10 PASS** (P01–P10), exit 0 | `id8_phase2_check_restore.log` |

phase2_check 핵심: P02 `vllm=running/healthy`, P04/P05 200, P06 keyless=401/keyed=200, P09 5/5 동시 성공, P10 mem 15,499 MiB.

- 중간에 main vllm이 probe 동안 내려가 있었고, probe 종료 직후 원복·healthy·10/10을 확인했다. 최종 상태는 정상이다.

## 미측정 (명시)

- ID9 KV 오프로드 TTFT/토큰 처리량: 경로 부재로 **미측정**.
- ID10 TP=2 처리량·TTFT: GPU 1장으로 **미측정**.
- fp8 KV vs bf16 KV의 정확도/속도 비교: **미측정**(스모크만).
- ID8 TTFT/ITL 분해: **미측정**(클라이언트 왕복 latency만 기록).
- 운영 `.env` 실값: **미열람**(정책).

## 범위 준수

- 운영 `infra/docker-compose.yml`·`infra/.env` 수정 없음. 임시 compose는 `data/stage2/conditional/` 안에만 존재.
- 커밋·푸시·강제 리셋·볼륨 삭제 없음.
- 5×32k 기본 약속, fp8 KV 채택, TP=2 구매, 모델 교체는 결정하지 않음.
