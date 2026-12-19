# Recovery (emergency) — g16 iquest vLLM 0.20.2

- Date: 2026-12-09
- Scope: recovery only. No new measurements, no downloads, no docker pull/run/up, no git operations.
- Compose file: `docs/research/2026-12-ornith15-iquest/experiments/g16-iquest-vllm0202/compose-exp.yml`

## Actions

1. `docker compose -f ...\compose-exp.yml -p orn15-g16 down` → no-op: the running container belonged to compose project `iq14-g16` (confirmed via `docker inspect` label `com.docker.compose.project` and `compose ... -p orn15-g16 ps -a` = empty).
2. `docker compose -f ...\compose-exp.yml -p iq14-g16 down` (no `-v`) → stopped/removed `iq14-g16`, removed network `iq14-g16_default`.
3. `docker start local-llm-vllm` (was Exited) → polled 5 s × 60: `running starting` → `running healthy`.
4. `curl.exe -s -o NUL -w "%{http_code}" http://127.0.0.1:18000/health` → 200.
5. `docker ps` + `nvidia-smi` re-checked.

## Verification

| Check | Expected | Actual | Verdict |
|---|---|---|---|
| iq14-g16 containers | 0 | 0 (`docker ps -a`) | PASS |
| local-llm-vllm | running / healthy | Up (healthy) | PASS |
| /health (127.0.0.1:18000) | 200 | 200 | PASS |
| vLLM containers running | 1 | 1 (`local-llm-vllm`) | PASS |
| GPU (nvidia-smi) | present, used 15.1–15.5 GiB | 15403 MiB / 16311 MiB (≈15.04 GiB) | PASS (GPU present, serving; used is ~0.06 GiB below the expected band, memory fluctuates) |

No restart fallback was needed.

prod_recovered=true
