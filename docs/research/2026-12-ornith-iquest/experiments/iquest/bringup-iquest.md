# IQuest-Coder-V1-14B-Instruct bring-up — w3 (2026-12-04, A안 직렬)

- Task `w3` (wave 2, profile write), run `run_inst_af82cb368efc40538611_66`; 선행 `w2`(Ornith) 종료 후 실행.
- 범위: `vllm/vllm-openai:v0.19.1`로 `IQuestLab/IQuest-Coder-V1-14B-Instruct`를 16GB 단일 GPU에 올린다. A안(한 번에 한 모델)에 따라 프로덕션 `local-llm-vllm`을 내렸다가 복구한다. 프로덕션 compose/.env는 수정하지 않고 임시 project `iquest-exp`만 쓴다.
- 표기: `[raw/...]`=이 디렉터리 `raw/`의 원자료 파일·줄, `[CMD]`=이 작업에서 실행한 명령 출력, `[URL]`=1차 문서, `계산`=산술, `미확인`=근거 없음.
- **결론 먼저: 14B BF16 + `--quantization fp8`(online)는 실패했고, 4-bit(W4A16 compressed-tensors) + `--kv-cache-dtype fp8`는 성공했다. 성공 구성으로 5×15K 5동시를 5/5로 완료했다(수치는 `concurrency-iquest.md`). 프로덕션 vLLM은 healthy로 복구됐다.**

---

## 1. 환경과 자산

| 항목 | 값 | 근거 |
|---|---|---|
| GPU | NVIDIA GeForce RTX 5060 Ti, 16,311 MiB | `[raw/00-preflight.txt:9]`, `[raw/42-prod-final-long.txt]` |
| 이미지 | `vllm/vllm-openai:v0.19.1` (digest `sha256:2622f38a0aa646c15ccc27bd5033911a58fd94ac69fd8f86aba0692d77cfe5b9`) | `[CMD] docker images`; w2와 동일 이미지 |
| vLLM / transformers | vLLM **0.19.1**, transformers **5.5.4** | `[CMD] docker run --entrypoint python3 ... import vllm,transformers` |
| 아키텍처 인식 | `Resolved architecture: IQuestCoderForCausalLM` — registry가 `("llama","LlamaForCausalLM")`로 매핑 | `[raw/vllm-startup-int4.log:9]`; `[CMD] registry.py` 소스 |
| attention backend | `FLASHINFER` | `[raw/vllm-startup-int4.log:21]` |
| BF16 base | `IQuestLab/IQuest-Coder-V1-14B-Instruct`, safetensors 6개 합 **26.90 GB** | `[URL] https://huggingface.co/IQuestLab/IQuest-Coder-V1-14B-Instruct`; `[CMD] HF API blobs=true` |
| 4-bit 체크포인트 | `xhxlb/IQuest-Coder-V1-14B-Instruct-int4`, compressed-tensors `pack-quantized` W4A16 group128, safetensors 3개 합 **9.69 GB** (로컬 9.7G) | `[URL] https://huggingface.co/xhxlb/IQuest-Coder-V1-14B-Instruct-int4`; `[raw/20-compose-up-int4.log]` |
| 모델 볼륨 | `exp-iquest_exp-models` (external) — base는 `/models/IQuest-Coder-V1-14B-Instruct`, int4는 `/models/IQuest-Coder-V1-14B-Instruct-int4` | `[CMD] docker volume create`, compose |

> 4-bit 체크포인트는 **커뮤니티 양자화**(`xhxlb`)이며 공식 IQuestLab 배포가 아니다. 공식 4-bit/AWQ/GPTQ 체크포인트 유무와 정확도 보증은 **미확인**이다. 이 실험은 "16GB에서 14B가 5×15K 5동시를 실제로 서빙하는가"를 보는 용량·동시성 실험이며, 양자화 품질 비교는 범위 밖이다.

---

## 2. A안 전이 (한 번에 한 모델)

| 시각(KST) | 사건 | vLLM running | VRAM used/free (MiB) | 근거 |
|---|---|---|---:|---|
| 07:54:45 | BEFORE: 프로덕션 `local-llm-vllm` healthy, `/health=200` | 1(prod) | 15,473 / 578 | `[raw/00-preflight.txt:9,11]` |
| 07:55:12 | `docker stop local-llm-vllm` | 0 | 666 / 15,385 | `[raw/01-stop-prod.txt:10]` |
| 08:06:50경 | attempt 1 compose `-p iquest-exp up -d` (fp8) | 1(exp) | – | `[raw/10-compose-up-fp8.log]` |
| 08:07:49경 | attempt 1 **기동 실패**(KV 음수) | 0 | 253 / 15,798 | `[raw/vllm-startup-fp8.log:44,55,81]`, `[raw/11-fp8-teardown.txt]` |
| 08:16:55경 | attempt 2 compose `-p iquest-exp up -d` (int4) | 1(exp) | – | `[raw/20-compose-up-int4.log]` |
| 08:17:52경 | int4 KV 초기화 완료(healthy t=70s) | 1(exp) | 14,898 / 1,153 | `[raw/vllm-startup-int4.log:47-50]`, `[raw/health-poll-int4.log]` |
| 08:22:55 | int4 teardown + `docker start local-llm-vllm` | 1(prod) | 254 / 15,797 | `[raw/30-teardown-restore.txt]` |
| 08:23:56 | 프로덕션 healthy(t=30s), `/health=200` | 1(prod) | 15,062 / 989 | `[raw/31-prod-final.txt]`, `[raw/prod-restore-health.log]` |
| 08:25:01 | (2차 run) 프로덕션 stop + int4 up | 1(exp) | – | `[raw/40-restart-int4-long.txt]` |
| 08:26:56~08:28:35 | 2차 5×15K 5동시(long-output) | 1(exp) | used max 15,382 / free min 669 | `concurrency-iquest.md` |
| 08:29:06 | int4 teardown + 프로덕션 `docker start` | 1(prod) | 285 / 15,766 | `[raw/41-teardown-restore-long.txt]` |
| 08:30:05 | 프로덕션 최종 healthy(t=30s), `/health=200` | 1(prod) | 15,092 / 959 | `[raw/42-prod-final-long.txt]`, `[raw/prod-restore-health-2.log]` |

- 실험 중 running vLLM은 항상 0 또는 1개였다. 2차 run 전후에도 프로덕션과 실험 컨테이너를 동시에 띄우지 않았다.
- 프로덕션 `infra/docker-compose.yml`·`infra/.env`는 읽지도 수정하지도 않았다. 실험은 `.opencode/state/ornith-iquest-r2/w3/compose-exp-iquest-{fp8,int4}.yml` + `-p iquest-exp`로만 했다.
- 포트는 `127.0.0.1:18002:8000`만 publish했다(외부 노출 없음). API key 없는 localhost 전용.

---

## 3. 기동 시도 표 (정확한 실패/성공 사유)

요청 플래그(부모 지시): `--max-model-len 32768 --max-num-seqs 5 --max-num-batched-tokens 2048 --gpu-memory-utilization 0.90 --enable-prefix-caching --enable-auto-tool-choice --tool-call-parser qwen3_coder`, 포트 `127.0.0.1:18002:8000`.

| # | 가중치/양자화 | KV dtype | 결과 | vLLM 원문 / 근거 |
|---:|---|---|---|---|
| 1 | BF16 + `--quantization fp8` (online, `is_checkpoint_fp8_serialized=False`) | fp8 | **FAILED** | `Model loading took 14.21 GiB memory` → `Available KV cache memory: -0.5 GiB` → `ValueError: No available memory for the cache blocks.` `[raw/vllm-startup-fp8.log:44,55,81]` |
| 2 | int4 (compressed-tensors W4A16) + `--dtype bfloat16` | fp8 | **HEALTHY t=70s** | `Model loading took 8.1 GiB memory` → `Available KV cache memory: 5.41 GiB`, `GPU KV cache size: 101,232 tokens`, `Maximum concurrency for 32,768 tokens per request: 3.09x` `[raw/vllm-startup-int4.log:36,47,49,50]` |

해석:

1. **attempt 1(fp8)는 모델 로드 자체는 성공**했다(14.21 GiB). 그러나 online FP8 가중치가 `0.90 × 15.93 GiB = 14.33 GiB` 예산을 거의 다 써, KV 풀이 `-0.5 GiB`가 되어 엔진이 기동을 거부했다. `max-model-len`을 낮춰도 KV 풀이 음수이므로 해결되지 않는다(가중치가 예산 초과). util을 더 올리는 방향은 W2에서 util 0.95가 WDDM free 부족으로 실패한 이력이 있어 배제했다.
2. **attempt 2(int4)는 8.1 GiB만 써서** KV에 5.41 GiB를 배정했고, 32K 요청 기준 3.09x(15K 기준 `101,232/15,360 = 6.59x`, `계산`)의 동시성을 확보했다. 이 구성으로 5×15K가 실제로 성립한다(`concurrency-iquest.md`).
3. vLLM v0.19.1에는 최신 문서의 `online` 양자화 모듈이 없다. 그러나 `Fp8Config(is_checkpoint_fp8_serialized=False, activation_scheme="dynamic")` 기본값이 존재해 `--quantization fp8`이 BF16 체크포인트를 로드 시 양자화하는 경로로 동작했다(로그의 14.21 GiB 로드가 그 증거). 즉 실패 원인은 "플래그 미지원"이 아니라 **가중치 footprint 초과**다.

---

## 4. 프로덕션 복구 (완료)

두 번의 실험 cycle 모두 종료 후 프로덕션을 재기동하고 healthy를 확인했다.

```
[raw/42-prod-final-long.txt]
local-llm-vllm | Up 56 seconds (healthy) | 0.0.0.0:18000->8000/tcp
http_18000_health=200
2026/12/04 08:30:05, 16311 MiB, 15092 MiB, 959 MiB, 0 %
--vllm containers--
local-llm-vllm Up 56 seconds (healthy)
```

- `/health`(18000) = **200** `[raw/42-prod-final-long.txt]`. `/v1/models`(18000)는 **401**인데, 프로덕션은 `--api-key`로 뜨므로 정상이다(비밀값은 읽거나 출력하지 않았다).
- 2차 복구 health poll: `t=30s state=running healthy` `[raw/prod-restore-health-2.log]`.
- 현재 running vLLM은 프로덕션 1개뿐이다 `[raw/42-prod-final-long.txt]`.
- 실험 컨테이너 `iquest-exp-vllm`는 `docker compose ... down`으로 제거됐다. 다운로더 컨테이너 2개(`iquest-dl-base`, `iquest-dl-int4`)는 Exited(0)로 남아 있다(VRAM 미사용).

---

## 5. 재현 명령

```bat
:: 모델 다운로드 (볼륨 exp-iquest_exp-models)
docker volume create exp-iquest_exp-models
docker run -d --name iquest-dl-base --entrypoint python3 -v exp-iquest_exp-models:/models ^
  vllm/vllm-openai:v0.19.1 -u -c "from huggingface_hub import snapshot_download; snapshot_download(repo_id='IQuestLab/IQuest-Coder-V1-14B-Instruct', local_dir='/models/IQuest-Coder-V1-14B-Instruct', max_workers=8)"

:: attempt 2 (성공 구성)
docker compose -p iquest-exp -f .opencode\state\ornith-iquest-r2\w3\compose-exp-iquest-int4.yml up -d
python .opencode\state\ornith-iquest-r2\w3\poll_health.py iquest-exp-vllm 1200 raw\health-poll-int4.log http://127.0.0.1:18002/health
python .opencode\state\ornith-iquest-r2\w3\bench_iquest.py --outdir raw\attempt2-int4 --mode smoke
python .opencode\state\ornith-iquest-r2\w3\bench_iquest.py --outdir raw\attempt2-int4 --mode perf --concurrency 1,5 --reps 1 --target-tokens 15360 --max-tokens 1024
set IQUEST_LONG=1
python .opencode\state\ornith-iquest-r2\w3\bench_iquest.py --outdir raw\attempt2-int4 --mode perf --concurrency 5 --reps 1 --target-tokens 15360 --max-tokens 1024

:: 정리 + 복구
docker compose -p iquest-exp -f .opencode\state\ornith-iquest-r2\w3\compose-exp-iquest-int4.yml down
docker start local-llm-vllm
python .opencode\state\ornith-iquest-r2\w3\poll_health.py local-llm-vllm 240 raw\prod-restore-health-2.log http://127.0.0.1:18000/health
```

- attempt 1 compose 원문: `.opencode/state/ornith-iquest-r2/w3/compose-exp-iquest-fp8.yml`.
- attempt 2 compose 원문: `.opencode/state/ornith-iquest-r2/w3/compose-exp-iquest-int4.yml`.

---

## 6. 한계와 다음 단계

1. **공식 4-bit 체크포인트 미확인.** 이번 성공은 커뮤니티 `xhxlb` int4(compressed-tensors) 기준이다. 공식/검증된 체크포인트로 같은 결과가 나오는지는 **미확인**.
2. **FP8 단독은 16GB에서 불가**(가중치 14.21 GiB + KV). FP8을 쓰려면 더 작은 모델(7B)이나 더 큰 GPU가 필요하다.
3. **토크나이저가 slow tokenizer**라 경고가 난다 `[raw/vllm-startup-int4.log:14,65]`. 이번 측정은 slow tokenizer 영향 포함이다. fast tokenizer로 바꾸면 TTFT가 달라질 수 있다(미확인).
4. **WDDM 데스크톱 VRAM 공유**: 부하 중 free min 669 MiB로, 1 GiB 게이트 미만이다. 다른 데스크톱 앱이 늘면 OOM 위험이 있다. 재현 시 데스크톱 부하를 고정해야 한다.
5. 다음 단계: 동일 구성으로 tool_calls conformance(`qwen3_coder`)와 2–3회 반복 측정. 이번 task에서는 동시성 성공/수치 확보에 집중했다.

## 7. 원자료 인덱스

| 파일 | 내용 |
|---|---|
| `raw/00-preflight.txt` | 실험 전 docker ps, nvidia-smi, `/health=200` |
| `raw/01-stop-prod.txt` | 프로덕션 stop 후 docker ps, nvidia-smi(666/15,385) |
| `raw/10-compose-up-fp8.log` | attempt 1 compose up |
| `raw/vllm-startup-fp8.log` | attempt 1 전체 로그: `Model loading took 14.21 GiB`, `Available KV cache memory: -0.5 GiB`, `No available memory for the cache blocks` |
| `raw/health-poll-fp8.log` | attempt 1 health poll (70s에서 exited) |
| `raw/11-fp8-teardown.txt` | attempt 1 컨테이너 제거, free 복귀 |
| `raw/20-compose-up-int4.log` | attempt 2 compose up |
| `raw/vllm-startup-int4.log` | attempt 2 전체 로그: 8.1 GiB 로드, KV 5.41 GiB, 101,232 tokens, 3.09x@32K |
| `raw/health-poll-int4.log` | attempt 2 health poll(t=70s healthy) |
| `raw/attempt2-int4/` | smoke + c1/c5 perf JSON/CSV/metrics (아래 `concurrency-iquest.md` §5) |
| `raw/30-teardown-restore.txt` | attempt 2 후 teardown + 프로덕션 재기동 |
| `raw/31-prod-final.txt`, `raw/prod-restore-health.log` | 1차 복구 healthy |
| `raw/40-restart-int4-long.txt` | 2차 run용 프로덕션 stop + int4 up |
| `raw/health-poll-int4-long.log` | 2차 run health poll(t=70s healthy) |
| `raw/41-teardown-restore-long.txt` | 2차 run 후 teardown + 프로덕션 재기동 |
| `raw/42-prod-final-long.txt`, `raw/prod-restore-health-2.log` | 최종 복구 healthy `/health=200` |
