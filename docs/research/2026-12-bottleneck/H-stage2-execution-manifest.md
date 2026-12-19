# H — Stage 2 실행 매니페스트 (ID4–ID10)

- run: `run_inst_af82cb368efc40538611_64`
- task: w7 · wave 9 · profile write
- 작성일: 2026-12-03
- 목적: ID별 **정확한 명령, 타임스탬프, 원자료 경로, git_sha, script_sha256**을 재현 가능한 형태로 고정한다.
- 공통 `git_sha`: `f04d2acd3fa3bf2e989a9663f6c40e72d4266ec4` (모든 원자료 JSON의 `git_sha` 값과 일치. ID9·ID10은 코드 실행이 아니라 셸/드라이버 조회).
- 비밀값: 키 값은 기재하지 않는다. `coder3b_8k.json`의 `command`는 w5a에서 마스킹됐고(재스캔 `remaining_secret_patterns=0`), 이 매니페스트도 값을 인용하지 않는다.

## 요약

| ID | 실험 | timestamp | 원자료 | script_sha256 |
|---|---|---|---|---|
| 4 | APC 8k/12k/16k | 2026-12-03T02:56:07 / 02:57:23 / 02:58:40 +09:00 | `data/stage2/apc/apc_{8192,12288,16384}.json` | `c7a5f442…67fdbb` |
| 5 | compaction off/on16/on8 | 2026-12-02T18:21:15 / 18:22:20 / 18:23:24 Z | `data/stage2/compaction/matrix_{off,on16,on8}.json` | `94e7adec…f5444e` (runner), `db583574…1d83af` (module) |
| 6 | 5×15k util 0.70/0.90 | 2026-12-03T03:53:42 / 03:59:43 +09:00 | `data/stage2/util070/util070_15k_apcoff.json`, `util090_baseline_15k_apcoff.json` | `c7a5f442…67fdbb` (harness), `ed14df7a…08be148` (wrapper) |
| 7 | 3B/4B 후보 | 2026-12-03T04:25:48 / 05:05:27 / 05:29:56 +09:00 | `data/stage2/models/{coder3b,qwen3-4b,phi4mini}/*_15k.json` | `c7a5f442…67fdbb` (harness), `ad5d3840…4c3e2` (wrapper) |
| 8 | fp8 KV 스모크 | 2026-12-03T05:45:54 +09:00 | `data/stage2/conditional/id8_outputs.json` | `370ee6ce…c10001` (`probe_fp8.py`) |
| 9 | KV 오프로드 help | 2026-12-03 (host clock) | `data/stage2/conditional/id9_help_kv_offload.txt` | N/A — 셸 `docker run --help` (스크립트 없음) |
| 10 | TP=2 / GPU | 2026-12-03 (host clock) | `data/stage2/conditional/id10_nvidia_smi_{L,topo_m}.txt` | N/A — 셸 `nvidia-smi` (스크립트 없음) |

전체 sha256(축약 없이):

- `c7a5f4421b2a820d72a243e515b54d43df6081db1aad8812c339e4849e67fdbb` — `infra/scripts/measure_5stream_v3.py`
- `94e7adeca55c9ade1f60007999905c55b762598670d21178e86d3de670f5444e` — `data/stage2/compaction/run_matrix.py`
- `db5835744115892f52f468bd83f3bdf0fae044fc4433bb02c916b893921d83af` — `infra/litellm/history_compaction.py` (수정 후; BEFORE_FIX `f210c4d9…26d363`)
- `ed14df7ae8fbd52eda2d33f34786c0b2cfdc99764c8a7cf9e0530ae4708be148` — `data/stage2/util070/run_direct_vllm.py`
- `ad5d38403002a0ab0ba67398e09d392c730261a58a36af379a60be304dedc3e2` — `data/stage2/models/coder3b/run_direct_vllm.py`
- `370ee6ce2ffcc3a20ace4b1264c833a09b4f1026208373c6be3620ea01c10001` — `data/stage2/conditional/probe_fp8.py`

---

## ID4 — APC 적중률·TTFT

- timestamp: `2026-12-03T02:56:07.563645+09:00` / `2026-12-03T02:57:23.906072+09:00` / `2026-12-03T02:58:40.835772+09:00`
- git_sha: `f04d2acd3fa3bf2e989a9663f6c40e72d4266ec4`
- script_sha256: `c7a5f4421b2a820d72a243e515b54d43df6081db1aad8812c339e4849e67fdbb`
- 원자료:
  - `docs/research/2026-12-bottleneck/data/stage2/apc/apc_8192.json`
  - `docs/research/2026-12-bottleneck/data/stage2/apc/apc_12288.json`
  - `docs/research/2026-12-bottleneck/data/stage2/apc/apc_16384.json`
  - 진단: `.../apc/endpoint-probe.json` (ID4 수치 아님)

```bat
python infra\scripts\measure_5stream_v3.py --streams 5 --prompt-tokens 8192  --repeats 3 --cold-reset --out docs\research\2026-12-bottleneck\data\stage2\apc\apc_8192.json
python infra\scripts\measure_5stream_v3.py --streams 5 --prompt-tokens 12288 --repeats 3 --cold-reset --out docs\research\2026-12-bottleneck\data\stage2\apc\apc_12288.json
python infra\scripts\measure_5stream_v3.py --streams 5 --prompt-tokens 16384 --repeats 3 --cold-reset --out docs\research\2026-12-bottleneck\data\stage2\apc\apc_16384.json
```

- 원복/검증: `docker compose ps`(vllm healthy) + `python infra/scripts/phase2_check.py` → 10/10 exit 0.

## ID5 — compaction on/off (16 vs 8)

- timestamp: `2026-12-02T18:21:15Z` (off) / `2026-12-02T18:22:20Z` (on16) / `2026-12-02T18:23:24Z` (on8)
- git_sha: `f04d2acd3fa3bf2e989a9663f6c40e72d4266ec4`
- script_sha256:
  - `94e7adeca55c9ade1f60007999905c55b762598670d21178e86d3de670f5444e` — `run_matrix.py`
  - `db5835744115892f52f468bd83f3bdf0fae044fc4433bb02c916b893921d83af` — `history_compaction.py` (수정 후)
  - `b9cecd0caedffcaa96b20f91ddcc5497d9fa5d308daf11fcf434936ebc46988b` — `unit_toolcall_preserve.py`
  - `2bef00ddd72262b2b1ed64a13deedb75e22e6ea1c0f66b42c284b1be7b5b29f7` — `canary_once.py`
- 원자료: `data/stage2/compaction/{matrix_off,matrix_on16,matrix_on8,summary,unit_toolcall_preserve,unit_toolcall_preserve_BEFORE_FIX,canary_before_fix,canary_after_fix}.json`
- 적용/원복: `override_{off,on16,on8}.yml` + `docker cp` + `docker start`; 원복 후 `compose_ps_restore.json`, `phase2_check_restore.log`(10/10).

```bat
C:\Users\<user>\AppData\Local\Programs\Python\Python312\python.exe docs\research\2026-12-bottleneck\data\stage2\compaction\run_matrix.py --setting off  --repeats 3 --out docs\research\2026-12-bottleneck\data\stage2\compaction\matrix_off.json
C:\Users\<user>\AppData\Local\Programs\Python\Python312\python.exe docs\research\2026-12-bottleneck\data\stage2\compaction\run_matrix.py --setting on16 --repeats 3 --out docs\research\2026-12-bottleneck\data\stage2\compaction\matrix_on16.json
C:\Users\<user>\AppData\Local\Programs\Python\Python312\python.exe docs\research\2026-12-bottleneck\data\stage2\compaction\run_matrix.py --setting on8  --repeats 3 --out docs\research\2026-12-bottleneck\data\stage2\compaction\matrix_on8.json
```

## ID6 — 5×15k · util 0.70

- timestamp: `2026-12-03T03:53:42.687348+09:00` (util070) / `2026-12-03T03:59:43.012053+09:00` (util090); free 샘플 `03:54:18`·`03:54:28` / `03:59:57`·`04:00:07`
- git_sha: `f04d2acd3fa3bf2e989a9663f6c40e72d4266ec4`
- script_sha256: `c7a5f4421b2a820d72a243e515b54d43df6081db1aad8812c339e4849e67fdbb` (harness; wrapper `ed14df7a…08be148`)
- 원자료: `data/stage2/util070/{util070_15k_apcoff.json,util070_apcoff_free10s.json,util090_baseline_15k_apcoff.json,util090_apcoff_free10s.json,experiment_summary.json}`

```bat
docker compose -f infra/docker-compose.yml -f docs/research/2026-12-bottleneck/data/stage2/util070/override-util070.yml up -d --force-recreate vllm
python docs/research/2026-12-bottleneck/data/stage2/util070/run_direct_vllm.py --streams 5 --prompt-tokens 15360 --max-tokens 256 --repeats 3 --no-cold-reset --base-url http://127.0.0.1:18000/v1 --vllm-base-url http://127.0.0.1:18000 --model=local-7b --out docs/research/2026-12-bottleneck/data/stage2/util070/util070_15k_apcoff.json

docker compose -f infra/docker-compose.yml -f docs/research/2026-12-bottleneck/data/stage2/util070/override-util090-apcoff.yml up -d --force-recreate vllm
python docs/research/2026-12-bottleneck/data/stage2/util070/run_direct_vllm.py --streams 5 --prompt-tokens 15360 --max-tokens 256 --repeats 3 --no-cold-reset --base-url http://127.0.0.1:18000/v1 --vllm-base-url http://127.0.0.1:18000 --model=local-7b --out docs/research/2026-12-bottleneck/data/stage2/util070/util090_baseline_15k_apcoff.json

rem 운영 기본(0.90, APC on) 원복
docker compose -f infra/docker-compose.yml up -d --force-recreate vllm
python infra/scripts/phase2_check.py
```

## ID7 — 3B/4B 모델 평가

- timestamp: coder `2026-12-03T04:25:48.501601+09:00`, qwen `2026-12-03T05:05:27.788097+09:00`, phi `2026-12-03T05:29:56.035567+09:00`; 7B baseline `2026-12-03T04:35:19.666018+09:00`
- git_sha: `f04d2acd3fa3bf2e989a9663f6c40e72d4266ec4`
- script_sha256: `c7a5f442…67fdbb` (harness), `ad5d3840…4c3e2` (wrapper). tool probe: coder `c2e7061c…3e9ce`, qwen `398d0c52…ee3a6`, phi `cb5c4b42…6652c`.
- 원자료: `data/stage2/models/{coder3b,qwen3-4b,phi4mini}/{*_15k.json,boot_facts.json,tool_calls_probe.json,experiment_summary.json,free_after_5x15k.json}`; baseline `data/stage2/models/coder3b/baseline7b_15k.json`

```bat
rem Coder-3B
python docs/research/2026-12-bottleneck/data/stage2/models/coder3b/run_direct_vllm.py --streams 1 --prompt-tokens 15360 --max-tokens 256 --repeats 5 --no-cold-reset --vllm-container=local-llm-vllm-coder3b --base-url=http://127.0.0.1:18001/v1 --vllm-base-url=http://127.0.0.1:18001 --model=local-coder3b --out=docs/research/2026-12-bottleneck/data/stage2/models/coder3b/coder3b_15k.json

rem Qwen3-4B
python docs/research/2026-12-bottleneck/data/stage2/models/coder3b/run_direct_vllm.py --streams 1 --prompt-tokens 15360 --max-tokens 256 --repeats 5 --no-cold-reset --vllm-container=local-llm-vllm-qwen3-4b --base-url=http://127.0.0.1:18001/v1 --vllm-base-url=http://127.0.0.1:18001 --model=local-qwen3-4b --out=docs/research/2026-12-bottleneck/data/stage2/models/qwen3-4b/qwen3_4b_15k.json

rem Phi-4-mini
python docs\research\2026-12-bottleneck\data\stage2\models\coder3b\run_direct_vllm.py --streams 1 --prompt-tokens 15360 --max-tokens 256 --repeats 5 --no-cold-reset --vllm-container=local-llm-vllm-phi4mini --base-url=http://127.0.0.1:18002/v1 --vllm-base-url=http://127.0.0.1:18002 --model=local-phi4-mini --out=docs\research\2026-12-bottleneck\data\stage2\models\phi4mini\phi4mini_15k.json

rem 7B baseline (원복 후)
python docs/research/2026-12-bottleneck/data/stage2/models/coder3b/run_direct_vllm.py --streams 1 --prompt-tokens 15360 --max-tokens 256 --repeats 5 --no-cold-reset --vllm-container=local-llm-vllm --base-url=http://127.0.0.1:18000/v1 --vllm-base-url=http://127.0.0.1:18000 --model=local-7b --out=docs/research/2026-12-bottleneck/data/stage2/models/coder3b/baseline7b_15k.json
```

- native tool_calls 프로브(각 후보 1회): `python .../probe_native_{coder3b,qwen3_4b,phi4mini}.py .../tool_calls_probe.json <port>`
- 원복: 임시 컨테이너 제거 후 `docker compose -f infra/docker-compose.yml up -d vllm`, `phase2_check.py` 10/10.

## ID8 — FP8 KV 스모크

- timestamp: `2026-12-03T05:45:54.163+09:00` (`started_at_unix=1796244354.163`)
- git_sha: `f04d2acd3fa3bf2e989a9663f6c40e72d4266ec4`
- script_sha256: `370ee6ce2ffcc3a20ace4b1264c833a09b4f1026208373c6be3620ea01c10001` — `probe_fp8.py`
- 원자료: `data/stage2/conditional/{id8_applied_args.json,id8_boot_log_excerpt.txt,id8_outputs.json,id8_phase2_check_restore.log}`

```bat
docker stop local-llm-vllm
docker compose -p condstage2 --env-file infra/.env -f docs/research/2026-12-bottleneck/data/stage2/conditional/compose-fp8kv.yml up -d
rem probe: health 200 대기 후 /v1/chat/completions 3회 (temperature=0, max_tokens=32)
rem 원복
docker compose -p condstage2 -f docs/research/2026-12-bottleneck/data/stage2/conditional/compose-fp8kv.yml down
docker compose -f infra/docker-compose.yml up -d vllm
python infra/scripts/phase2_check.py
```

- 한계: probe 스크립트의 정확한 argv는 원자료에 저장돼 있지 않다. 스크립트 본문(`probe_fp8.py`)과 `id8_outputs.json`(base_url, prompts, status)이 실행 근거다.

## ID9 — KV 오프로드

- timestamp: `2026-12-03` (host clock; 파일 mtime 05:41)
- git_sha: `f04d2acd3fa3bf2e989a9663f6c40e72d4266ec4`
- script_sha256: **N/A** — 셸 명령만 사용(스크립트 없음).
- 원자료: `data/stage2/conditional/id9_help_kv_offload.txt`, `id9_vllm_help.txt`

```bat
docker run --rm vllm/vllm-openai:v0.11.0 --help
docker run --rm=true --gpus all vllm/vllm-openai:v0.11.0 --help
rem filter: rg -i "offload|kv-cache-dtype|kv-transfer"
```

## ID10 — TP=2 / GPU 2장

- timestamp: `2026-12-03` (host clock; 파일 mtime 05:40)
- git_sha: `f04d2acd3fa3bf2e989a9663f6c40e72d4266ec4`
- script_sha256: **N/A** — 셸 명령만 사용(스크립트 없음).
- 원자료: `data/stage2/conditional/id10_nvidia_smi_L.txt`, `id10_nvidia_smi_topo_m.txt`

```bat
nvidia-smi -L
nvidia-smi topo -m
```
