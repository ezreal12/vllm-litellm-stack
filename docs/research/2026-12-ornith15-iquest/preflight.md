# preflight — 16GB 단일 GPU Ornith-1.5 / IQuest 실험 사전확인

- 작성: 2026-12-07 (KST), task **w1b (wave 1, profile write)**, run `run_inst_af82cb368efc40538611_68`
- 대상: RTX 5060 Ti 16GB 1장, 프로덕션 스택 `local-llm-vllm`(Qwen2.5-Coder-7B-Instruct-AWQ, vLLM 0.11.0)을 A안(직렬 1컨테이너)으로 잠시 내리고 실험한다.
- 표기: `[확인]`=이 턴에 직접 실행한 명령/조회 결과, `계산`=산술, `전제`=검증되지 않은 가정, `미확인`=근거 없음.
- **이 문서는 GPU 실험을 하지 않는다. 자산·환경 확인과 기록만 한다.**

## 0. 한 줄 판정

**조건부 실행 가능.** GPU·Docker·프로덕션 상태는 정상이고 모델 6종과 엔진 이미지 3종은 레지스트리에 존재한다. 다만 (a) 대상 모델은 로컬 HF 캐시에 하나도 없어 **약 70.6 GiB 다운로드**가 필요하고, (b) `Ornith-1.5-9B-NVFP4`(modelopt), `DFlash` draft, `SGLang v0.5.9`, `GGUF`는 **이 GPU/엔진 조합에서 지원이 미검증**이므로 각각 bring-up gate를 통과해야 본 측정으로 간다.

## 1. 작업 경계 (이 task가 지키는 것)

| 항목 | 내용 |
|---|---|
| write_scope | `docs/research/2026-12-ornith15-iquest/{preflight,runbook,matrix}.md` 3개만 |
| 하드웨어 | 구매·GPU 추가·클라우드·유료 API 금지. **현재 16GB GPU 1장만** |
| 불변 파일 | `infra/docker-compose.yml`, `infra/.env`, `infra/litellm/config.yaml` 수정 금지 |
| git | commit/push/reset/checkout/clean 금지 |
| 조직 | child task/vs_plan/vs_start 금지, subagent 총 12개 이하(이 task는 **0개**) |
| 실험 | 이 task는 GPU 실험 금지. 실험은 후속 wave에서 runbook으로 수행 |

## 2. 하드웨어·런타임 [확인]

`nvidia-smi` (2026-12-07 21:22 KST, Docker 기동 전):

| 항목 | 값 |
|---|---|
| GPU | NVIDIA GeForce RTX 5060 Ti |
| 메모리 총량 | 16,311 MiB (15.93 GiB) |
| 드라이버 / KMD | 610.88 / 610.88, CUDA UMD 13.3 |
| 사용량(기동 전) | 1,157 MiB, util 12%, 33C, 18W/180W |
| 사용량(Docker 기동 후) | **15,529 MiB** (프로덕션 vLLM 적재) |

- 컨테이너 런타임은 Docker Desktop + WSL2 백엔드다. `Docker Desktop.exe` 기동 전에는 `docker ps`가 `npipe:////./pipe/dockerDesktopLinuxEngine` 연결 실패로 죽었다 `[확인]`.
- 기동 후 `docker ps` 성공, compose 스택이 자동으로 올라왔다 `[확인]`.

## 3. Docker / 프로덕션 상태 [확인]

기동 직후 `docker ps -a` (요약):

| 컨테이너 | 이미지 | 상태 |
|---|---|---|
| **local-llm-vllm** | `vllm/vllm-openai:v0.11.0` | **Up (healthy)** — 유일한 실행 vLLM |
| local-llm-litellm | `ghcr.io/berriai/litellm:main-latest` | Up |
| local-llm-prometheus | `prom/prometheus:v3.0.0` | Up |
| caddy / omb | `caddy:2` / openmausbot | Up |
| iquest-dl-int4, iquest-dl-base | `vllm/vllm-openai:v0.19.1` | Exited (0) 3일 전 |
| local-llm-vllm-phi4mini / -qwen3-4b / -coder3b, h4-dl7, h4-dl3, c04dl | vLLM 0.11.0 | Exited (0) |
| tmp-phi4-parser | vLLM 0.11.0 | Created |
| omb-egress-test | openmausbot:mvp-bwrap | Exited (255) |

- `docker inspect local-llm-vllm` → `running|healthy|vllm/vllm-openai:v0.11.0|2026-12-02T19:31:19Z` `[확인]`.
- 실행 중 vLLM 컨테이너는 **정확히 1개**(`local-llm-vllm`)다. A안 전제(동시 vLLM ≤1) 충족 `[확인]`.
- `vllm/vllm-openai:v0.19.1` 기반 실행 컨테이너는 **0개** `[확인]`.
- 프로덕션 compose의 `restart: unless-stopped`(`infra/docker-compose.yml:16`)는 **명시적 `docker stop`에는 재기동하지 않는다.** 다만 Docker Desktop 재시작 시 되살아날 수 있으므로 runbook은 실험 전 stop을 재확인한다.
- 프로덕션 공개 포트는 `infra/.env`의 `VLLM_PORT`(문서상 18000), LiteLLM 14000, Prometheus 19090이다 `[파일:infra/README.md §1]`. 실험 포트는 이를 피해서 잡는다.

## 4. 모델 자산 [확인 — HF API `tree/main?recursive=true`, 2026-12-07]

| 자산 | repo | sha (main) | lastModified | 파일 | 합계 | 구성 |
|---|---|---|---:|---:|---:|---|
| Ornith-1.5-9B (BF16) | `ornith-ai/Ornith-1.5-9B` | `489cb979…7b53` | 2026-08-23 | 18 | 18.00 GiB | safetensors 4 shard, 최대 4,988,356,912 B |
| Ornith-1.5-9B-GGUF | `ornith-ai/Ornith-1.5-9B-GGUF` | `abdd624b…28c3` | 2026-08-24 | 10 | 45.73 GiB | BF16 17.14 / Q8_0 9.11 / Q6_K 7.04 / Q5_K_M 6.19 / **Q4_K_M 5.38** / mmproj 0.86 GiB |
| Ornith-1.5-9B-NVFP4 | `ornith-ai/Ornith-1.5-9B-NVFP4` | `155f200d…9d7b` | 2026-08-26 | 17 | **8.24 GiB** | `model.safetensors` 8,818,103,892 B 단일 |
| Ornith-1.5-9B-DFlash | `ornith-ai/Ornith-1.5-9B-DFlash` | `21be3446…248f` | 2026-09-28 | 6 | **2.41 GiB** | `model.safetensors` 2,583,816,472 B |
| IQuest-Coder-V1-14B-Instruct | `IQuestLab/IQuest-Coder-V1-14B-Instruct` | `0bc1aa1e…6bfd` | 2026-03-04 | 21 | **26.91 GiB** | safetensors 6 shard, 최대 4,875,986,072 B |
| …-int4 | `xhxlb/IQuest-Coder-V1-14B-Instruct-int4` | `99c3b288…8bd` | 2026-03-08 | 18 | **9.69 GiB** | shard 3개, 최대 4,974,260,384 B |

config.json 확인 `[확인]`:

| 자산 | architectures | hidden / layers / heads / kv | dtype | 양자화 |
|---|---|---|---|---|
| Ornith-1.5-9B (및 NVFP4) | `Qwen3_5ForConditionalGeneration`, model_type `qwen3_5` | 4096 / 32(타깃 0..31) / 미기재 / 미기재 | 미기재 | NVFP4만: `modelopt` MIXED_PRECISION |
| Ornith-1.5-9B-NVFP4 | — | — | — | `quant_method=modelopt`, `kv_cache_scheme` FP8, MLP `W4A16_NVFP4`(group 16), linear_attn/self_attn `FP8`, producer modelopt 0.45.0 |
| Ornith-1.5-9B-DFlash | `DFlashDraftModel`, model_type `qwen3` | 4096 / **6** / 32 / 8 | 미기재 | 없음(드래프트) |
| IQuest-14B base | `IQuestCoderForCausalLM`, model_type `iquestcoder` | 5120 / 28 / 40 / **8** | bfloat16 | 없음 |
| IQuest-14B int4 | 동일 | 동일 | float32(메타) | `compressed-tensors` W4A16, group 128, symmetric, lm_head 제외, version 0.13.0 |

- NVFP4 config의 targets에 `layers.0..31`이 모두 나오고 full attention은 `3,7,11,15,19,23,27,31`(8개), 나머지 24개는 `linear_attn`이다 `[확인]`. 즉 1.0-9B와 같은 하이브리드 구조다.
- DFlash는 **6층 드래프트 모델**이며 `vocab=248320`, `kv=8`이다 `[확인]`. speculative decoding용 자산으로 보이나 vLLM 0.20.2에서의 사용법은 **미확인**.
- GGUF repo에 `mmproj-Ornith-1.5-9B-BF16.gguf`(0.86 GiB)가 있다 `[확인]` — 멀티모달 투영이 포함된 배포본이다. 텍스트 전용 실험에서는 쓰지 않는다.

**로컬 캐시 상태** `[확인]`: `%USERPROFILE%\.cache\huggingface\hub`에는 `ModernBERT`, `kompress`, `laya`, `mdeberta`, `roberta-large`, `paraphrase-multilingual-MiniLM`만 있고 **위 6개 모델은 없다.** 따라서 최초 실행 시 다운로드가 필요하다. 실제 다운로드는 실험 wave에서 수행하고, 이 문서에는 기록만 남긴다.

## 5. 엔진 자산 [확인]

| 엔진 | 태그 | 로컬 | 크기 | 푸시/생성 | 판정 |
|---|---|---|---:|---|---|
| vLLM (프로덕션) | `vllm/vllm-openai:v0.11.0` | 있음 | 38,547,203,183 B (35.9 GiB) | 2025-10-03 | 현행 유지 |
| vLLM | `vllm/vllm-openai:v0.19.1` | 있음 | 32,412,340,982 B (30.2 GiB) | 2026-04-18 | r3 실험 검증본 |
| vLLM | `vllm/vllm-openai:v0.20.2` | **없음** | amd64 8,231,328,403 B / full_size 9,326,529,304 B | 2026-05-09 | 레지스트리 존재 |
| SGLang | `lmsysorg/sglang:v0.5.9` | **없음** | amd64 17,639,689,518 B / full_size 17,639,689,518 B | 2026-02-23 | 레지스트리 존재(최소 요구 버전) |

- `docker manifest inspect vllm/vllm-openai:v0.20.2` exit 0, `lmsysorg/sglang:v0.5.9` exit 0 `[확인]`.
- SGLang은 `nightly-cu134-amd64`(2026-12-07), `dev-cu13` 등 최신 태그도 존재하지만 **버전 고정 원칙상 v0.5.9를 쓴다** `[확인]`.
- vLLM 0.20.2는 0.19.1보다 태그 푸시가 늦다(2026-05 vs 2026-04). 마이너 상향이므로 플래그 이름은 실행 전 `--help`로 확인한다.

## 6. 디스크·다운로드 예산 [확인/계산]

| 항목 | 값 |
|---|---:|
| C: 여유 | **487.4 GiB** / 1,862 GiB |
| 모델 다운로드(실험에 필요한 것만) | **70.63 GiB** |
| └ Ornith BF16 18.00 + NVFP4 8.24 + DFlash 2.41 + GGUF Q4_K_M 5.38 | 34.03 GiB |
| └ IQuest base 26.91 + int4 9.69 | 36.60 GiB |
| 엔진 이미지(압축) | 0.20.2 8.69 GiB + sglang 16.43 GiB = **25.12 GiB** |
| 합계(압축 기준) | **≈95.8 GiB** (여유 487.4 GiB 대비 19.7%) |

- GGUF는 Q4_K_M 1개만 받는다. BF16/Q5/Q6/Q8과 mmproj는 받지 않는다.
- 압축 해제 후 이미지 레이어가 커지므로 실사용은 130~160 GiB로 잡는다. 여유는 충분하다 `계산`.

## 7. A안 불변 조건 (runbook이 강제)

1. GPU에는 한 번에 모델 1개만 올린다.
2. 실행 중 vLLM 컨테이너는 **0개 또는 1개**. 2개면 즉시 측정 중단.
3. 실험은 임시 compose/project로만 한다. `infra/*` 3파일은 읽기만 한다.
4. 모델 교체는 컨테이너 교체다. 같은 컨테이너에서 모델만 바꾸지 않는다.
5. 실험 포트는 `127.0.0.1`에만 publish한다(18011 Ornith, 18012 IQuest, 18013 SGLang).
6. 비밀값을 읽거나 출력하지 않는다. 실험 서버는 API key 없이 localhost 전용으로 띄운다.
7. 종료 후 반드시 `docker start local-llm-vllm` → healthy + `/health=200` + vLLM ≤1을 확인한다.

## 8. 리스크와 bring-up gate

| # | 리스크 | 확인 방법 | 실패 시 |
|---|---|---|---|
| R1 | `Ornith-1.5-9B-NVFP4`는 `modelopt` 포맷 — vLLM 0.20.2 지원 **미확인** | 기동 로그의 quantization 감지 줄, `/v1/models` 200 | G01을 BLOCKED로 기록, 0.19.1 대체(G04)로 이동 |
| R2 | `DFlashDraftModel`은 vLLM speculative API와 결합 방식 **미확인** | `--speculative-config` 파싱 성공 여부 | G12 BLOCKED(1회 시도 기록) |
| R3 | SGLang v0.5.9의 sm_120 + `qwen3_5`/`iquestcoder` 지원 **미확인** | 기동 로그 arch 인식, health 200 | G10/G11 BLOCKED, vLLM 결과만 채택 |
| R4 | GGUF를 `vllm-openai` 이미지에서 직접 로드하는 경로 **미확인**(별도 plugin 필요 가능) | 기동 로그 gguf loader | G13 BLOCKED 또는 llama.cpp로 대체(별도 이미지 확인 필요) |
| R5 | Docker Desktop 재시작 시 프로덕션 컨테이너 자동 복귀 | 매 cycle 전 `docker ps` | 다시 stop 후 진행 |
| R6 | WDDM 공유로 free VRAM 부족(기존 r3에서 169–188 MiB) | 부하 중 `nvidia-smi` CSV | free 기준 미달은 FAIL로 기록(중단 아님) |
| R7 | chat template 오버헤드로 counted 15,306에서도 16,384 초과 → HTTP 400 | 첫 요청 400 여부 | 15,200으로 낮춰 1회 재시도, 재발 시 중단 |

## 9. scope_violation 기록

| # | 시도 | 결과 |
|---|---|---|
| 1 | `C:\Users\<user>\AppData\Local\Temp\opencode\hfsum.py` write 시도(파싱 보조 스크립트) | Verifier-Engine guard가 `outside write_scope`로 **차단**. 파일 미생성(`os.path.exists=False` 확인) `[확인]`. 이후 Temp 쓰기 중단, 삭제 명령(`del`/`Remove-Item`)은 금지 패턴이라 실행하지 않았다. |

## 10. 사전확인 결론

| 항목 | 판정 | 근거 |
|---|---|---|
| 16GB GPU 1장 사용 | **PASS** | 16,311 MiB, RTX 5060 Ti `[확인]` |
| Docker 실행 가능 | **PASS** | Desktop 기동 후 `docker ps` 성공 `[확인]` |
| 프로덕션 기준선 | **PASS** | `local-llm-vllm` healthy, vLLM 1개 `[확인]` |
| 모델 6종 존재 | **PASS** | 6/6 HTTP 200, sha·크기 기록 `[확인]` |
| 엔진 3종 확보 경로 | **PASS(다운로드 필요)** | 0.19.1 로컬, 0.20.2·sglang 레지스트리 `[확인]` |
| 즉시 측정 가능 | **조건부** | 모델 70.63 GiB 다운로드 + R1~R4 bring-up gate |
| A안 준수 가능 | **PASS(설계)** | runbook §1~§3 |

다음 단계: `runbook.md`의 상태기계대로 wave 2에서 G01부터 순차 실행하고, 각 run의 raw log·config snapshot·metrics JSON·nvidia-smi·D01 표를 남긴다.
