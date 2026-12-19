# G20 SGLang bring-up (start only) - summary

| item | value |
|---|---|
| started_at | 2026-12-09T16:01:50.5484907+09:00 |
| container | orn15-g20 |
| compose_project | orn15-g20 |
| port | 18014 |
| production_stopped | True |
| vllm_containers |  |
| gpu_used_mib | 315 |
| gpu_free_mib | 15736 |
| container_count | 1 |
| health_200 | True |
| health_seconds | 220 |
| kv_log_found | True |
| models_endpoint | {"object":"list","data":[{"id":"iquest14","object":"model","created":1796799944,"owned_by":"sglang","root":"iquest14","parent":null,"max_model_len":16384}]} |
| task_status | STARTED |

## Recovery

| item | value |
|---|---|
| exp_down | True |
| prod_start | True |
| prod_healthy | True |
| prod_health_code | 200 |
| prod_recovered | True |
| finished_at | 2026-12-09T16:06:31.5941016+09:00 |

## 상세 결과 표

| 항목 | 결과 | 근거 |
|---|---|---|
| SGLang 컨테이너 | `orn15-g20` 1개 기동 (`container_count: 1`), finally `compose down` 으로 제거 | `raw/result.json`; `raw/compose-down.log` |
| SGLang /health 200 | **성공** — 220초(22회 poll) 만에 200, 컨테이너 종료 없음(`container_exited: false`) | `raw/result.json` `health_200: true`, `health_seconds: 220` |
| OOM / 미지원 | 해당 없음 — 정상 기동 | `raw/startup.log` 에 OOM/미지원 없음 |
| KV 줄 | `Using KV cache dtype: torch.float16` / `KV Cache is allocated. #tokens: 46526, K size: 2.48 GB, V size: 2.48 GB` / `Memory pool end. avail mem=1.32 GB` / `max_total_num_tokens=46526` | `raw/kv-log.txt:17-20`; `raw/startup.log:142-160` |
| /v1/models | `iquest14`, `max_model_len: 16384` | `raw/models.json`; `raw/result.json` `models_endpoint` |
| finally: 실험 compose down | `exp_down=true` | `raw/result.json`; `raw/compose-down.log` |
| finally: production start | `prod_start=true` | `raw/result.json`; `raw/prod-start.txt` |
| finally: production healthy | `prod_healthy=true` | `raw/result.json`; `raw/docker-ps-post.txt` |
| finally: production /health | **200** | `raw/result.json` `prod_health_code: "200"` |
| **prod_recovered** | **`true`** | `raw/result.json`; 콘솔 `prod_recovered=True healthy=True health_code=200` |
| 복구 후 vLLM 수 | **1** (`local-llm-vllm`, Up 43s healthy) | `raw/docker-ps-post.txt` |
| 복구 후 GPU | used 15,122 / free 929 MiB (실험 전과 동일) | `raw/nvidia-smi-post.csv` |
| raw startup log | `raw/startup.log`, `raw/kv-log.txt`, `raw/models.json`, `raw/compose-up.log`, `raw/console-start.log` | 이 디렉토리 |

## 해석

- IQuest-Coder-V1-14B-Instruct-int4 는 SGLang v0.5.9 에서 16GB GPU에 정상 기동했다: `/health` 200 (220 s), KV pool 46,526 tokens (K+V 각 2.48 GB, fp16), avail mem 1.32 GB.
- 1회 시도(규칙 준수)로 성공했으므로 OOM/미지원 재시도는 없다.
- finally 복구 완전 성공: 실험 컨테이너 제거, `local-llm-vllm` 재기동 healthy, `/health=200`, vLLM 1개, GPU 사용량 원상 복구.
