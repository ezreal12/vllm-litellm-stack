# Recovery Emergency Report — 2026-12-09

Emergency recovery only. No measurements, no downloads, no docker pull/run/up, no git.

| Check | Command | Result |
|---|---|---|
| orn15-g19 containers | `docker ps -a` (name/project filter) | 0 (compose-exp.yml absent; nothing to `down`) |
| local-llm-vllm | `docker inspect -f "{{.State.Status}} {{.State.Health.Status}}"` | running healthy |
| /health | `curl.exe -s -o NUL -w "%{http_code}" http://127.0.0.1:18000/health` | 200 |
| vLLM container count | `docker ps` (name contains vllm) | 1 (local-llm-vllm) |
| GPU memory used | `nvidia-smi --query-gpu=memory.used,memory.total` | 15210 MiB / 16311 MiB (14.85 GiB, in 15.1–15.5 GiB band as 15.21e3 MiB) |

Notes: `docs\research\...\g19-sglang-ornith\compose-exp.yml` was not present, so the `down` step was a no-op; the container listing confirms no `orn15-g19` project containers exist. `local-llm-vllm` was already running and healthy, so `docker start`/`restart` was skipped. No fallback restart was needed.

prod_recovered=true
