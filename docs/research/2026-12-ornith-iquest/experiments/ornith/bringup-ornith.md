# Ornith-1.0-9B bring-up — w2 (2026-12-04, A안 직렬)

- Task: `w2` (wave 1, profile write), run `run_inst_af82cb368efc40538611_66`
- 범위: `vllm/vllm-openai:v0.19.1` + `exp-ornith_exp-models` 볼륨의 Ornith-1.0-9B를 임시 compose로 1회 상주시키고, 프로덕션 `local-llm-vllm`을 내렸다가 복구한다.
- 표기: `[CMD]`=이 작업에서 실행한 명령/출력, `[raw/...]`=이 디렉터리의 원자료 파일과 줄, `계산`=산술, `미확인`=근거 없음.
- **결론 먼저: 5×15K 5동시 측정은 BLOCKED다.** 요청 플래그(`--max-model-len 32768`, `--gpu-memory-utilization 0.90`)는 vLLM의 KV 메모리 검사에서 기동 거부됐고, 부모 지시 #275의 대체 시도(`16384`/`--kv-cache-dtype fp8`/`0.95`)도 VRAM admission에서 실패했다. 추가 시도는 지시에 의해 금지됐다. 프로덕션 복구는 완료됐다.

---

## 1. 환경과 자산

| 항목 | 값 | 근거 |
|---|---|---|
| GPU | NVIDIA GeForce RTX 5060 Ti, 16,311 MiB, driver 610.88, cc 12.0 | `[raw/model-image-evidence.txt]` (`nvidia-smi`) |
| 이미지 | `vllm/vllm-openai:v0.19.1` | `[CMD] docker ps` |
| 이미지 digest | `sha256:2622f38a0aa646c15ccc27bd5033911a58fd94ac69fd8f86aba0692d77cfe5b9` | `[raw/model-image-evidence.txt]` |
| 모델 볼륨 | `exp-ornith_exp-models` | `[raw/model-image-evidence.txt]` |
| 모델 크기 | `18G`, 18,848,135,419 bytes | `[raw/model-image-evidence.txt]` (`du -sh`, `du -sb`) |
| 모델 config | `Qwen3_5ForConditionalGeneration`, `dtype=bfloat16`, 32 layers(8 full + 24 linear), `max_position_embeddings=262144` | `[raw/model-config.json]` |
| vLLM 런타임 | 0.19.1, `max_num_seqs=5`, `max_num_batched_tokens=2048`, `enable_prefix_caching=true` | `[raw/vllm-20064-healthy.log:8]` |

> 모델 경로: 볼륨에는 `ornith-ai/Ornith-1.0-9B`를 `--local-dir`로 받은 사본이 `/root/.cache/huggingface/Ornith-1.0-9B`에 있다 `[CMD] docker exec ... ls`. repo id로 다시 지정하면 18G 재다운로드가 발생하므로, 실험 compose는 로컬 디렉터리를 `--model`로 지정했다. 이는 레시피의 모델 동일성(repo id)을 유지하면서 네트워크 재다운로드만 피한 것이다.

---

## 2. A안 전이 (한 번에 한 모델)

| 시각(호스트) | 사건 | vLLM running | VRAM used/free (MiB) | 근거 |
|---|---|---|---:|---|
| 07:09:44 | BEFORE: 기존 `exp-ornith`(20480 구성) + 프로덕션 `local-llm-vllm` **동시 running** | 2 (A안 위반 상태) | 14,342 / 1,709 | `[raw/before.txt]` |
| 07:10:00 | `docker stop local-llm-vllm` | 1 | 13,155 / 2,896 | `[raw/before.txt]` |
| 07:10:21 | 기존 `exp-ornith` stop + rm | 0 | 625 / 15,426 | `[raw/before.txt]` |
| 07:10:38 | 임시 compose `-p ornith-exp up -d` (32768 시도) | 1 | – | `[raw/compose-up-ornith.log]` |
| 07:13:51경 | 32768 기동 실패(`ValueError`, exit) | 0 | 625 / 15,426 | `[raw/vllm-startup-fail.log:83]`, `[raw/before.txt]` |
| 07:17:52 | 20480 재시도 up | 1 | – | `[raw/compose-up-ornith-fallback.log]` |
| 07:21:53경 | 20480 기동 실패(`ValueError`, exit) | 0 | – | `[raw/vllm-startup-20480.log:83]` |
| 07:25:23 | 20064 up | 1 | – | `[raw/compose-up-ornith-20064.log]` |
| 07:29:25 | 20064 **healthy** (t=242s) | 1 | 13,463 / 2,588 | `[raw/vllm-20064-healthy.log:112-114]`, `[raw/health-poll-ornith.log]` |
| 07:31:36 | 지시 #275 구성(16384/fp8 KV/0.95) up | 1 | 646 / 15,405 | `[raw/compose-up-ornith-16384-fp8kv.log]` |
| 07:32:16경 | 16384 구성 기동 실패(`ValueError`, exit) | 0 | – | `[raw/vllm-startup-16384-fp8kv.log:57]` |
| 07:41:31 | 실험 컨테이너 rm, free 복귀 | 0 | 646 / 15,405 | `[raw/restore-vllm.log]` |
| 07:41:43 | `docker start local-llm-vllm` | 1(prod) | – | `[raw/restore-vllm.log]` |
| 07:42:13 | 프로덕션 **healthy** (t=30s) | 1(prod) | – | `[raw/restore-vllm.log:11-12]` |
| 07:42:52 | 프로덕션 최종 확인 | 1(prod) | 15,453 / 598 | `[raw/restore-vllm.log:15-17]`, `/health=200` `[raw/model-image-evidence.txt]` |

> 07:09:44 BEFORE에서 `exp-ornith`(20480)와 프로덕션이 동시에 running이었다. A안 위반이므로 실험 시작 전 둘 다 내리고 free 15,426 MiB를 확인한 뒤 시작했다.

---

## 3. 기동 시도 표 (정확한 실패/성공 사유)

| # | max-model-len | gpu util | kv-cache-dtype | 결과 | vLLM 원문 / 근거 |
|---:|---:|---:|---|---|---|
| 1 | 32768 | 0.90 | auto | **FAILED** | `ValueError: To serve at least one request with the models's max seq len (32768), (1.11 GiB KV cache is needed, which is larger than the available KV cache memory (0.72 GiB). ... estimated maximum model length is 20064.` `[raw/vllm-startup-fail.log:83]` |
| 2 | 20480 | 0.90 | auto | **FAILED** | `... max seq len (20480), (0.73 GiB KV cache ... available ... (0.72 GiB) ... estimated maximum model length is 20064.` `[raw/vllm-startup-20480.log:83]` |
| 3 | 20064 | 0.90 | auto | **HEALTHY** t=242s | `Available KV cache memory: 0.71 GiB` `[raw/vllm-20064-healthy.log:57]`; `Maximum concurrency for 20,064 tokens per request: 1.00x` `[raw/vllm-20064-healthy.log:60]` |
| 4 | 16384 | 0.95 | fp8 | **FAILED** | `ValueError: Free memory on device cuda:0 (14.8/15.93 GiB) on startup is less than desired GPU memory utilization (0.95, 15.13 GiB).` `[raw/vllm-startup-16384-fp8kv.log:57]` |

해석:

- #1/#2는 **모델 로드 전 KV 용량 검사**에서 거부됐다. 16GB 카드에서 util 0.90이 허용하는 KV가 0.72 GiB뿐이라, 32768은 1.11 GiB, 20480은 0.73 GiB가 필요해 각각 부족했다. vLLM이 계산한 최대치는 **20,064 토큰 = 38 pages × 528 tokens**다 `[raw/vllm-20064-healthy.log:14]` (`Setting attention block size to 528 tokens`). 20064는 15,360+1,024를 수용하므로 측정용으로는 충분하다.
- #3은 실제로 healthy가 됐다. 다만 vLLM이 스스로 `Maximum concurrency for 20,064 tokens per request: 1.00x`라고 보고했다 `[raw/vllm-20064-healthy.log:60]`. 즉 20K 요청 1개가 KV 풀을 거의 전부 쓰는 크기다. 5×15K 동시 상주는 이 구성에서 불가능하다(→ `concurrency-ornith.md`).
- #4는 모델을 로드하기 전 `request_memory` 단계에서 거부됐다. `0.95 × 15.93 GiB = 15.13 GiB`를 요구했지만 기동 시 free가 `14.8 GiB`였다. 차이는 WDDM 데스크톱 점유다. 따라서 **util 0.95는 모델·max-model-len과 무관하게 이 PC에서 성립하지 않는다.**
- 지시 #275는 "추가 시도 최대 1회, health 실패 시 더 낮추지 말고 BLOCKED"였으므로 #4 이후 추가 기동을 하지 않았다. #3(20064)은 #4 이전에 이미 세워둔 구성이며, 지시 #275의 측정 대상이 아니었다.

---

## 4. 프로덕션 복구 (완료)

```
[raw/restore-vllm.log]
=== TEARDOWN + PROD RESTART 2026-12-04 7:41:31.50 ===
-- after exp rm --
646 MiB, 15405 MiB
-- start prod --
local-llm-vllm
local-llm-vllm | Up 1 second (health: starting)
=== PROD HEALTH POLL ...
t=30s state=running healthy
HEALTHY at t=30s
...
local-llm-vllm | vllm/vllm-openai:v0.11.0 | Up About a minute (healthy) | 0.0.0.0:18000->8000/tcp
running healthy
...
16311 MiB, 15453 MiB, 598 MiB, 0 %, 31
```

`curl http://127.0.0.1:18000/health` → **200** `[raw/model-image-evidence.txt]`.

- 실험 컨테이너 `ornith-exp-vllm`는 제거됐고, 현재 running vLLM은 프로덕션 1개뿐이다 `[raw/restore-vllm.log:15]`.
- 프로덕션 compose/.env는 수정하지 않았다. 임시 compose만 `-p ornith-exp`로 사용했다.
- 프로덕션 복구 후 used 15,453 / free 598 MiB는 vLLM이 util 0.90으로 KV 풀을 선점한 정상 상태다(이전 기준 15,847/204와 같은 계열) `[CMD]`.

---

## 5. 재현 명령

```bat
:: 실험 compose (state 디렉토리, 프로덕션과 분리)
docker compose -p ornith-exp -f .opencode\state\ornith-iquest-r2\w2\compose-exp-ornith.yml up -d
python .opencode\state\ornith-iquest-r2\w2\poll_health.py ornith-exp-vllm 1200 docs\research\2026-12-ornith-iquest\experiments\ornith\raw\health-poll-ornith.log
docker logs ornith-exp-vllm > raw\vllm-<tag>.log 2>&1
docker stop ornith-exp-vllm & docker rm ornith-exp-vllm
nvidia-smi --query-gpu=memory.used,memory.free --format=csv,noheader
docker start local-llm-vllm
```

- 실패 시도별 compose 원문: `raw/compose-exp-ornith-32768-BLOCKED.yml`, `raw/compose-exp-ornith-16384-fp8kv-BLOCKED.yml`.
- 현재 재현 가능한 최대 구성은 `max-model-len 20064`, util 0.90, KV dtype auto다.

---

## 6. 한계와 다음 단계

1. **util 0.95는 불가능**하다. WDDM 데스크톱이 상시 ~1.1 GiB를 점유해 free가 14.8 GiB다. util을 올리는 방향으로는 5×15K를 얻을 수 없다.
2. 32768/20480을 유지하려면 KV를 늘려야 한다: util 상향(불가), 더 작은 가중치(4-bit), `--enforce-eager`/CUDA graph 축소(이번 로그에서는 graph 추정치가 0.03–0.05 GiB로 작아 효과 미미), 또는 max-model-len 하향.
3. 20064/util 0.90에서도 `Maximum concurrency ... 1.00x`이므로 5×15K는 동시 상주가 아니라 **큐잉**된다. 실제 5요청 TTFT/ITL을 얻으려면 (a) 4-bit 가중치, (b) 더 낮은 util에서의 1~2 동시 측정, (c) 데스크톱 VRAM 회수 중 하나가 선행돼야 한다. 이번 지시 범위에서는 추가 시도가 금지되어 측정하지 않았다.
4. `--enable-prefix-caching`은 Qwen3.5 hybrid(mamba)에서 **experimental** 경고를 낸다 `[raw/vllm-20064-healthy.log:11-12]`. 5요청이 같은 prefix를 공유하면 KV 절감이 가능하지만, 이번 측정은 요청별 nonce로 cache 공유를 배제하는 계획이었다(측정 자체가 BLOCKED).

## 7. 원자료 인덱스

| 파일 | 내용 |
|---|---|
| `raw/before.txt` | BEFORE/stop prod/rm exp 시점의 docker ps + nvidia-smi |
| `raw/compose-up-ornith.log` | 32768 시도 up |
| `raw/vllm-startup-fail.log` | 32768 ValueError 전체 traceback |
| `raw/compose-up-ornith-fallback.log` | 20480 시도 up |
| `raw/vllm-startup-20480.log` | 20480 ValueError 전체 traceback |
| `raw/compose-up-ornith-20064.log` | 20064 시도 up |
| `raw/vllm-20064-healthy.log` | 20064 healthy 전체 로그 + healthy 시점 nvidia-smi + `/v1/models` |
| `raw/health-poll-ornith.log` | 모든 health poll (10s 간격) |
| `raw/compose-up-ornith-16384-fp8kv.log` | 지시 #275 구성 up |
| `raw/vllm-startup-16384-fp8kv.log` | util 0.95 admission 실패 traceback |
| `raw/restore-vllm.log` | teardown, 프로덕션 재기동, healthy, 최종 nvidia-smi |
| `raw/model-image-evidence.txt` | 이미지 digest, 볼륨, 모델 크기, GPU, `/health=200` |
| `raw/model-config.json` | Ornith config.json |
| `raw/compose-exp-ornith-32768-BLOCKED.yml` | 실패한 32768 compose |
| `raw/compose-exp-ornith-16384-fp8kv-BLOCKED.yml` | 실패한 16384/fp8 KV/0.95 compose |
