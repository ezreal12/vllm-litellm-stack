# G14 w1 - vLLM pull with wincred DOCKER_CONFIG (Windows)

Run: run_inst_af82cb368efc40538611_89 · Task w1 · 2026-12-09
Scope: pull only. No container run/start/stop/compose, no inference, no model download.
Never touched: global `~/.docker/config.json`, `C:\config.json`.

DOCKER_CONFIG used: `.opencode/state/verifier-team-g14/docker-wincred-vllm` (config.json = `{"credsStore":"wincred"}`)

| step | result | local YES/NO | size | evidence |
|---|---|---|---|---|
| docker client/server check | OK - client 29.9.3, server 29.9.3 | n/a | n/a | `docker version --format "client={{.Client.Version}}"` / `docker info --format "server={{.ServerVersion}}"` |
| temp config written | OK - `{"credsStore":"wincred"}` | n/a | 24 B | `type .opencode\state\verifier-team-g14\docker-wincred-vllm\config.json` |
| wincred helper present | YES - `C:\Program Files\Docker\Docker\resources\bin\docker-credential-wincred.exe` | n/a | n/a | `Get-Command docker-credential-wincred -ErrorAction SilentlyContinue` |
| wincred helper usable | NO - `A specified logon session does not exist. It may already have been terminated.` | n/a | n/a | `docker-credential-wincred list` (reads the store directly, no network) |
| `docker pull hello-world` (attempt 1) | FAIL - `error getting credentials - err: exit status 1, out: A specified logon session does not exist. It may already have been terminated.` | YES (already present) | 25.9kB | `docker pull hello-world` with DOCKER_CONFIG set |
| `docker pull hello-world` (attempt 2, the single allowed retry) | FAIL - same error verbatim | YES | 25.9kB | same command, same DOCKER_CONFIG |
| `docker pull vllm/vllm-openai:v0.20.2` | NOT ATTEMPTED - gated on hello-world succeeding; the credential error would also abort it | NO | n/a | `docker images vllm/vllm-openai` shows v0.19.1 (32.4GB) and v0.11.0 (38.5GB) only, no v0.20.2 |

## Conclusion
hello-world: local YES (pre-existing image, 25.9kB), but the pull itself failed.
vLLM v0.20.2: local NO. Both pulls failed with the same credential-store error because this session's Windows logon has no usable wincred session. Retried once per rules, then stopped. No size to report for v0.20.2 since nothing was pulled.
