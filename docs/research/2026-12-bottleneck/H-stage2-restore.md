# H — Stage 2 Restore & Gate (wave 10)

- run: `run_inst_af82cb368efc40538611_64`
- task: w8 · wave 10 · profile write
- 작성 시각: 2026-12-03T06:18:23+09:00 (config 캡처 시점)
- git HEAD: `f04d2acd3fa3bf2e989a9663f6c40e72d4266ec4` (`f04d2ac`)
- 성격: **최종 원복 확인 + 게이트**. 이 Task에서 서버 설정을 바꾸지 않았다(변경 0건). 이미 원복된 실행 스택이 원본 설정과 일치하는지 확인하고, `phase2_check.py` 10/10과 `git status`를 원자료로 남긴다.
- 판정 권한: 이 문서는 **사실 기록**이다. PASS/FAIL/BLOCKED는 Verifier-Team-Member가 아래 원자료를 직접 읽고 판정한다. 작업자 자기보고는 증거가 아니다.

## 0. 요약

| 게이트 | 결과 | 근거 |
|---|---|---|
| 원본 설정 7항목 | **전부 일치** (`all_expected_match=true`) | `data/stage2/restore/config-snapshot.json` |
| 런타임 KV dtype | **16-bit** (`kv_cache_dtype=auto`, `dtype=torch.float16`) | `data/stage2/restore/vllm_boot_config_lines.txt` |
| `phase2_check.py` | **10/10 PASS, exit 0** | `data/stage2/restore/phase2_check.log` |
| `docker compose ps` | vllm **healthy**, litellm/prometheus **Up** | 같은 로그 P02 / snapshot |
| `git status` | 추적 변경 3건(전부 의도된 Stage 2) + Stage 2 산출물·검증 state만 | `data/stage2/restore/git-status-porcelain.txt` |
| 커밋/푸시/볼륨삭제 | **없음** | 이 Task는 read/확인만 수행 |

## 1. 보안·금지 준수

- `infra/.env`를 **읽거나 출력하지 않았다**. `phase2_check.py`는 실행할 때 내부적으로 `.env`를 로드하지만, 그 값은 출력·기록되지 않는다(스크립트는 키를 `VLLM_API_KEY`·`LITELLM_MASTER_KEY` 환경변수 참조로만 사용).
- API 키 값은 어디에도 기록하지 않았다. `docker inspect`의 `--api-key` 값은 `[REDACTED]`로 치환했고, 환경변수는 **이름만** 기록했다(`env_keys`). vLLM `/v1/models`는 컨테이너 내부에서 컨테이너 자신의 `VLLM_API_KEY`를 env로 참조해 호출했다(키 비출력).
- 커밋·푸시·강제 리셋·볼륨 삭제를 하지 않았다. 쓰기는 write_scope 두 곳(`H-stage2-restore.md`, `data/stage2/restore/**`)에만 했다.

## 2. 서버 상태 — `docker compose ps`

명령(정본 compose는 repo root가 아니라 `infra/`):

```bat
cd infra
docker compose ps
```

`config-snapshot.json`의 `compose_ps` (같은 캡처 시점):

| Service | State | Health | Status |
|---|---|---|---|
| litellm | running | — | Up 3 hours |
| prometheus | running | — | Up 4 hours |
| vllm | running | **healthy** | Up 28 minutes (healthy) |

컨테이너 식별(redacted inspect): vllm `vllm/vllm-openai:v0.11.0`, `created=2026-12-02T19:31:19Z`, `started_at=2026-12-02T20:46:26Z` (KST 12-03 05:46:26 — ID8 fp8 스모크 종료 직후 **원복 기동된 인스턴스**와 일치), `restart=unless-stopped`, 볼륨 `infra_vllm-models:/root/.cache/huggingface`.

## 3. 원본 설정 검증 (7항목)

명령:

```bat
python docs/research/2026-12-bottleneck/data/stage2/restore/capture_config.py --out docs/research/2026-12-bottleneck/data/stage2/restore/config-snapshot.json
```

출처: `docker inspect`의 vllm `Cmd`(민감 플래그 마스킹) + 컨테이너 내부 `/v1/models` + (KV dtype) vLLM 기동 로그.

| 항목 | 기대값 | 관측값 | 출처 | 일치 |
|---|---|---|---|---|
| model | `Qwen/Qwen2.5-7B-Instruct-AWQ` | `Qwen/Qwen2.5-7B-Instruct-AWQ` | inspect Cmd | ✅ |
| served model name | `local-7b` | `local-7b` | inspect Cmd + `/v1/models.id` | ✅ |
| max-model-len | `32768` | `32768` | inspect Cmd + `/v1/models.max_model_len` | ✅ |
| max-num-seqs | `5` | `5` | inspect Cmd | ✅ |
| max-num-batched-tokens | `2048` | `2048` | inspect Cmd | ✅ |
| gpu-memory-utilization | `0.90` | `0.90` | inspect Cmd | ✅ |
| KV dtype | 16-bit (fp8 아님) | `kv_cache_dtype=auto`, `dtype=torch.float16` | vLLM 기동 로그 | ✅ |

`config-snapshot.json` → `all_expected_match: true`.

추가 런타임 사실(같은 기동 로그): `tensor_parallel_size=1`, `quantization=awq_marlin`, `enable_prefix_caching=True`, `chunked_prefill_enabled=True`, `served_model_name=local-7b`, `max_seq_len=32768`. (`vllm_boot_config_lines.txt`, 컨테이너 재기동 이력 4회 모두 동일 config)

## 4. vLLM `/v1/models` (원자료 발췌)

`config-snapshot.json`의 `vllm_models`:

```json
{
  "object": "list",
  "data": [
    {
      "id": "local-7b",
      "object": "model",
      "root": "Qwen/Qwen2.5-7B-Instruct-AWQ",
      "parent": null,
      "max_model_len": 32768,
      "owned_by": "vllm"
    }
  ]
}
```

## 5. `phase2_check.py` — 10/10 PASS, exit 0

명령:

```bat
python infra/scripts/phase2_check.py
```

전체 출력(`data/stage2/restore/phase2_check.log`):

```text
docker: Docker version 29.9.3, build 5457199
checks: P01, P02, P03, P04, P05, P06, P07, P08, P09, P10
P01 PASS exit=0, 3535 bytes of resolved config
P02 PASS vllm=running/healthy litellm=running/- prometheus=running/-
P03 PASS NVIDIA GeForce RTX 5060 Ti, 16311 MiB
P04 PASS status=200, 437 bytes, content='ok'
P05 PASS status=200, 49 chunks, 49 chars
P06 PASS keyless=401, keyed=200
P07 PASS content='ok'
P08 PASS 338 vllm metric lines, prometheus vllm target up
P09 PASS 5/5 concurrent ok, sixth status=200
P10 PASS memory.used=15499 MiB (limit 16000)
RESULT: OK (10 pass, 0 fail, 0 skip)
{"items": [...], "summary": {"pass": 10, "fail": 0, "skip": 0}, "exit_code": 0}
EXIT_CODE=0
```

- **exit code 0**, **10/10 PASS**, SKIP 0. `if phase2_check is not 10/10 이면 fix 후 재실행` 조건은 **첫 실행에서 10/10이므로 재실행 불필요**.
- P10 `memory.used=15499 MiB`는 측정 순간값이며 한도 16000 이하.

## 6. `git status --porcelain` (원자료)

명령: `git status --porcelain` → `data/stage2/restore/git-status-porcelain.txt` (원자료 파일 끝에는 `STATUS_EXIT=0`/`DIFF_EXIT=0` 마커가 append 되어 있다)

```text
 M docs/JOURNAL.md
 M docs/prompt-policy.md
 M infra/litellm/history_compaction.py
?? .opencode/state/scratch-02/inspect.py
?? .opencode/state/scratch-02/inspect2.py
?? .opencode/state/scratch-05/
?? .opencode/state/scratch-06/
?? .opencode/state/scratch-07/recompute.py
?? .opencode/state/verifier-team-stage2-r1/
?? docs/research/2026-12-bottleneck/H-stage2-apc.md
?? docs/research/2026-12-bottleneck/H-stage2-compaction.md
?? docs/research/2026-12-bottleneck/H-stage2-completion.md
?? docs/research/2026-12-bottleneck/H-stage2-conditional.md
?? docs/research/2026-12-bottleneck/H-stage2-coverage-matrix.md
?? docs/research/2026-12-bottleneck/H-stage2-execution-manifest.md
?? docs/research/2026-12-bottleneck/H-stage2-models-coder3b.md
?? docs/research/2026-12-bottleneck/H-stage2-models-phi4mini.md
?? docs/research/2026-12-bottleneck/H-stage2-models-qwen3-4b.md
?? docs/research/2026-12-bottleneck/H-stage2-plan-evidence.md
?? docs/research/2026-12-bottleneck/H-stage2-preflight.md
?? docs/research/2026-12-bottleneck/H-stage2-restore.md
?? docs/research/2026-12-bottleneck/H-stage2-util070.md
?? docs/research/2026-12-bottleneck/data/stage2/
?? infra/scripts/measure_5stream_v3.py
```

분류:

| 분류 | 항목 | 의도성 |
|---|---|---|
| 추적 변경 | `docs/JOURNAL.md` (+62, §9) | **의도됨** — Stage 2 일지 기록 |
| 추적 변경 | `docs/prompt-policy.md` (2줄) | **의도됨** — ID5 compaction 활성/기본 16 반영 |
| 추적 변경 | `infra/litellm/history_compaction.py` (+59/−8) | **의도됨** — ID5 tool_calls 보존 결함 수정 |
| 신규 산출물 | `H-stage2-*.md` 11개, `data/stage2/` 전체 | **의도됨** — Stage 2 보고·원자료 |
| 신규 하네스 | `infra/scripts/measure_5stream_v3.py` | **의도됨** — ID4/ID6/ID7 측정 하네스(sha `c7a5f4…67fdbb`) |
| 검증 기록 | `.opencode/state/verifier-team-stage2-r1/` (`verify-05..09.md`) | **의도됨** — 독립 검증자 판정 |
| 임시 도구 state | `.opencode/state/scratch-02/`, `scratch-05/`, `scratch-06/`, `scratch-07/` | **비산출물(ephemeral)** — 이번 검증 실행 중 생성된 작업자 scratch. write_scope 밖이라 삭제/정리하지 않았다. 제품/설정 파일 아님 |

**운영 기본값 파일은 변경 없음**: `infra/docker-compose.yml`, `infra/.env`, `infra/litellm/config.yaml`, `infra/prometheus/prometheus.yml` 모두 status에 없다. model/util/KV dtype/slots/batch 영구 변경 0건.

## 7. `git diff --stat`

```text
 docs/JOURNAL.md                     | 63 +++++++++++++++++++++++++++++++++-
 docs/prompt-policy.md               |  4 +--
 infra/litellm/history_compaction.py | 67 ++++++++++++++++++++++++++++++++-----
 3 files changed, 123 insertions(+), 11 deletions(-)
```

## 8. 재원복 절차 (이번 Task에서 미실행 — 필요 없음)

현재 실행 스택이 이미 원본 설정이므로 **이 Task에서는 재기동/재원복을 하지 않았다**(변경 0건). 만약 이후 설정 drift가 발견되면 표준 원복은 다음과 같다(과거 wave에서 사용, 이 Task에서는 미실행):

```bat
cd infra
docker compose -f docker-compose.yml up -d --force-recreate vllm
python infra\scripts\phase2_check.py
```

- 원복은 `infra/docker-compose.yml` + `infra/.env`(운영 기본: util 0.90, N=16, bf16 KV)만 사용한다. 실험용 override(`data/stage2/**/override-*.yml`, `compose-fp8kv.yml`)는 base 스택에 합치지 않는다.
- 원복 후 `docker compose ps`(vllm healthy) + `phase2_check.py`(10/10)로 확인한다.

## 9. 원자료·재현

`docs/research/2026-12-bottleneck/data/stage2/restore/`:

| 파일 | 내용 | sha256 |
|---|---|---|
| `capture_config.py` | redacted config 캡처 스크립트 | `dac2bdb64b64f5c66253903d837992731c53bcfbbf6018735eba47a899d5769d` |
| `config-snapshot.json` | 설정 7항목 + `/v1/models` + compose ps | `e3873a20d8042966561cb7375cb8496449f57da3999a4dd8efa3060dc51d2d4b` |
| `phase2_check.log` | phase2 10/10 원문 + exit | `7f3823f74a09718198a2705f766602d23cc44a5d64f04116b0ee16fc372cda90` |
| `git-status-porcelain.txt` | `git status --porcelain` 원문 | `34e0a3cbf3e4eadc3f67f501c41c4fde1f0f17311df97d0252aa5e7cb5a7a72e` |
| `git-diff-stat.txt` | `git diff --stat` 원문 | `0a533957375433f705e791abeda733f702be4eb1b45ab06eeaed5524a21c80a6` |
| `vllm_boot_config_lines.txt` | vLLM 기동 config 라인 4건(ANSI 제거) | `d252b84ef6c3407d77b2c93b74c1498c828b9cdccd366d33575f552c1075c0ac` |
| `config-snapshot.stdout.txt` | 캡처 스크립트 stdout | — |

## 10. 미측정 (숫자를 만들지 않는다)

- **재기동 후 10/10**: 이번 Task는 재기동을 하지 않았다. 현재 실행 인스턴스에서 10/10을 측정했다.
- **장기 안정성, 연속 5×32k 적재**: 미측정(이 Task 범위 아님). 5×32k 기본 약속은 결정하지 않는다.
- **GPU free 장기 추이**: 미측정. P10은 순간 `memory.used=15499 MiB`만 기록.
- **`.opencode/state/scratch-*` 내용**: 읽지 않았다(도구 내부 state, 산출물 아님).

## 11. 판정 권한

이 문서와 `data/stage2/restore/**`는 사실 기록이다. 아래 게이트의 PASS/FAIL/BLOCKED 및 "git status가 의도된 Stage 2 산출물만 포함" 판정은 **Verifier-Team-Member가 원자료를 직접 읽어** 내린다:

1. `config-snapshot.json`의 `expected_flag_checks`·`all_expected_match`
2. `phase2_check.log`의 `RESULT`·`exit_code`
3. `git-status-porcelain.txt`·`git-diff-stat.txt`
