# vLLM 0.11 → 0.19/0.20 업그레이드와 롤백 (Coder-7B 기준)

- 작성: 2026-12-04, task `w3` (wave 1)
- 전제(A안 고정): **한 번에 한 모델만 GPU에 올린다.** Ornith/IQuest를 동시에 상주시키지 않는다. GPU 실험은 직렬화하고, 컨테이너 종료 후 `docker ps`와 `nvidia-smi`로 VRAM free를 확인한다.
- 금지: `infra/docker-compose.yml`과 `infra/.env`를 수정하지 않는다. 실험은 별도 **override compose**로만 한다.
- 아래 명령은 **절차 문서**이며 이 task에서 실행하지 않았다. 실행 로그·측정값은 별도 실험 task에서 남긴다.

## 0. 결론

1. 현재 고정은 `vllm/vllm-openai:v0.11.0` + `Qwen/Qwen2.5-Coder-7B-Instruct-AWQ` + batch 2048 + seqs 5 + util 0.90 + 16-bit KV다. (`infra/docker-compose.yml:14`, `:24`, `:29-33`; `docs/JOURNAL.md:18`)
2. v0.11.0에는 Ornith(`Qwen3_5`)도 IQuest(`IQuestCoder*`)도 registry에 없다. 둘 중 하나를 올리려면 최소 **v0.14.1**(IQuest) 또는 **v0.19.1**(Ornith 카드 요구)이 필요하다. (`native-vllm-support.md` §2-3)
3. 0.20 계열의 가장 큰 환경 변경은 **CUDA 13.0 기본 + PyTorch 2.11**이다. 호스트 드라이버가 CUDA 13을 지원하지 않으면 부팅 자체가 실패한다. (`v0.20.0` 릴리스 노트)
4. Coder-7B의 AWQ Marlin은 sm_120에서 **native SASS가 아니라 PTX JIT**다. 업그레이드가 이 경로를 네이티브로 바꾸지 않는다. 첫 요청 지연·커널 선택 변화는 재측정 대상이다. (`v0.20.2 CMakeLists.txt:362-366`; `docs/JOURNAL.md:99`)
5. 15K×5 TTFT p95 28,698 ms는 `max_num_batched_tokens=2048` 직렬화에서 나온다. 업그레이드만으로 25초 목표가 해결되지 않는다. (`docs/JOURNAL.md:742-744`)

## 1. 현재 고정 상태

| 항목 | 값 | 근거 |
|---|---|---|
| 이미지 | `vllm/vllm-openai:v0.11.0` | `infra/docker-compose.yml:14` |
| 모델 | `Qwen/Qwen2.5-Coder-7B-Instruct-AWQ` | `infra/docker-compose.yml:24` |
| max-num-seqs | `${MAX_NUM_SEQS}` (운영 5) | `infra/docker-compose.yml:29-30`; `docs/JOURNAL.md:18` |
| max-num-batched-tokens | 2048 | `infra/docker-compose.yml:31-32` |
| gpu-memory-utilization | `${GPU_MEM_UTIL}` (운영 0.90) | `infra/docker-compose.yml:33-34`; `docs/JOURNAL.md:18` |
| KV dtype | 16-bit | `docs/JOURNAL.md:18` |
| tool parser | `hermes`, auto tool choice on | `infra/docker-compose.yml:46-47` |
| structured outputs | `{"backend":"xgrammar"}` | `infra/docker-compose.yml` (`--structured-outputs-config`) |
| max-model-len | `${MAX_MODEL_LEN}` (운영 32,768) | `infra/docker-compose.yml:26-27`; `docs/JOURNAL.md:18` |

기준선 실측:

- 5동시 14,924 토큰, util 0.90, batch 2048: TTFT **21.3~21.4 s**, ITL p95 **26.758 ms**, KV peak 0.0911. (`docs/JOURNAL.md:85`)
- 5×15,360, APC off, util 0.70: TTFT p95 **28,698 ms**. D01 25초 미달. (`docs/JOURNAL.md:742-744`)
- util 0.90 5×24k에서 KV 165,456·free **306 MiB**. (`docs/JOURNAL.md:86`)

## 2. 목표 버전

| 목표 | 버전 | 이유 |
|---|---|---|
| 최소(Ornith) | **v0.19.1** | Ornith 카드가 `vLLM ≥ 0.19.1` 요구. 0.19.1이 Transformers v5 계열을 허용 |
| 최소(IQuest) | **v0.14.1** | PR #31575 merge(2026-01-08) 후 첫 릴리스 |
| 0.20 계열 | **v0.20.2** | 0.20의 최신 패치. CUDA 13.0·PyTorch 2.11·SM120 커널 수정 포함 |

- `v0.19.0`은 `transformers >= 4.56.0, < 5`로 pin되어 있다. `v0.19.1`은 `>= 4.56.0, != 5.0.* ... != 5.5.0`로 v5를 허용한다. (각 태그 `requirements/common.txt`)
- `v0.19.1` 릴리스 노트: "patch release on top of `v0.19.0` with **Transformers v5.5.3 upgrade**". (https://github.com/vllm-project/vllm/releases/tag/v0.19.1)
- Ornith config의 `transformers_version`은 5.8.1이다. 0.19.1의 하한/제외 조건이 5.8.1을 허용하는지는 resolver 결과에 달렸다(**미확인**). 안전하게 0.20.2를 우선 검토한다.

## 3. 0.11 → 0.19/0.20 변경점

### 3.1 CUDA 13.0 기본 + PyTorch 2.11

- v0.20.0 릴리스 노트: "**CUDA 13.0 default**: Default CUDA wheel on PyPI and `vllm/vllm-openai:v0.20.0` image switched to CUDA 13.0". (https://github.com/vllm-project/vllm/releases/tag/v0.20.0)
- 같은 노트: "**PyTorch 2.11 upgrade** (#34644) ... This is a breaking change for environment dependency."
- CUDA 12.9는 `cu129` variant로 남는다. (PR #39878, merge `3ed5231c6a7a9042a6ac4000e569ad2d85a21b9a`)

**영향:** 호스트 NVIDIA 드라이버가 CUDA 13을 지원해야 한다. WSL2는 WDDM 모드 GeForce/RTX만 GPU 가속이 된다. (`docs/research/2026-12-bottleneck/E-hardware.md:3-2`) 드라이버 최소 버전은 이 문서에서 확인하지 않았다(**미확인**).

### 3.2 Transformers v5

- 0.19.0: `< 5`.
- 0.19.1: v5 계열 허용(5.0~5.5.0 제외).
- 0.20.2: v5 계열.

Ornith(Qwen3.5)는 v5 config를 쓴다. Coder-7B(Qwen2.5)는 v4/v5 모두에서 읽히지만, tokenizer/chat template 동작이 바뀔 수 있으므로 tool_calls 재검증이 필요하다.

### 3.3 `reasoning_content` 메시지 필드 제거

- PR #37480 `Remove deprecated reasoning_content message field(part-2)`, merged **2026-03-19**, commit `104605cbf2046d09436a41a2367a975f73116138`.
- v0.19.0 릴리스 노트: "`reasoning_content` message field removed (#37480)".
- v0.20.2 chat protocol에는 `reasoning: str | None`만 있다. (`vllm/entrypoints/openai/chat_completion/protocol.py:64`)

**영향:** 추론 모델을 붙일 때 클라이언트가 `reasoning_content`를 읽으면 빈 값이 된다. Coder-7B는 reasoning parser를 쓰지 않으므로 현재 영향은 낮다. Ornith를 붙이면 `reasoning` 필드를 읽도록 클라이언트를 맞춰야 한다.

### 3.4 tool parser / reasoning parser

- `--tool-call-parser`는 그대로다. `--tool-parser`는 v0.20.2 CLI에 없다. (`vllm/entrypoints/openai/cli_args.py:109-122`, `:374`)
- `hermes` parser는 v0.20.2에도 등록되어 있다. (`vllm/tool_parsers/__init__.py:66`)
- `qwen3_xml`, `qwen3_coder`가 추가되어 있다. (`vllm/tool_parsers/__init__.py:137-143`)
- `--structured-outputs-config`와 xgrammar 경로는 v0.20.2에도 있다. (`vllm/engine/arg_utils.py:1402`)

### 3.5 CUDA graph 기본 모드

- v0.20.2 문서의 기본은 `FULL_AND_PIECEWISE`다. (https://docs.vllm.ai/en/v0.20.2/design/cuda_graphs.html)
- graph capture 메모리는 `non_kv_cache_memory`에 포함되어 KV 예산을 줄인다. (`vllm/v1/worker/gpu_worker.py:624-628`)
- free 306MiB 상태(`docs/JOURNAL.md:86`)에서는 graph capture가 OOM을 유발할 수 있다.
- OOM 시 `--enforce-eager`로 graph를 끌 수 있다. (`vllm/engine/arg_utils.py:773`)

### 3.6 스케줄러 기본값은 그대로

- v0.20.2: `max_num_batched_tokens=2048`, `max_num_seqs=128`, `enable_chunked_prefill=True`. (`vllm/config/scheduler.py:42-44`, `:84`)
- v0.11.0: 정적 기본값은 `None`이지만 chunked prefill 사용 시 2048로 채운다. (`docs/research/2026-12-bottleneck/sources/vllm-core/vllm/config/scheduler.py:168-199`)
- 따라서 업그레이드해도 15K×5의 2048 직렬화는 그대로다.

## 4. Coder-7B 회귀 위험

| 위험 | 내용 | 근거 | 완화/판정 |
|---|---|---|---|
| AWQ Marlin sm_120 | native SASS 없이 `8.0+PTX` JIT. CUDA/torch 변경으로 JIT 결과·첫 요청 지연이 달라질 수 있다 | `v0.20.2 CMakeLists.txt:362-366`; `docs/JOURNAL.md:99` | 5×15K TTFT/ITL 재측정. 악화 시 롤백 |
| CUDA 13 드라이버 | 드라이버가 CUDA 13 미지원이면 컨테이너 부팅 실패 | v0.20.0 릴리스 노트 | 부팅 즉시 확인. 실패 시 롤백 |
| CUDA graph VRAM | FULL_AND_PIECEWISE가 KV 예산을 줄임 | `gpu_worker.py:624-628`; `docs/JOURNAL.md:86` | free < 1GiB면 `--enforce-eager` 또는 util 하향 |
| tool_calls | `hermes` parser는 남아 있으나 template/토크나이저 변화 가능 | `tool_parsers/__init__.py:66` | `finish_reason:"tool_calls"`와 `message.tool_calls` 확인 |
| reasoning 필드 | 0.19+는 `reasoning`만 노출 | `protocol.py:64` | Coder-7B는 영향 낮음. Ornith는 클라이언트 수정 |
| FP8 KV | 기존 실측에서 품질 24/30→8/30 | `docs/JOURNAL.md:752` | 업그레이드와 함께 켜지 말 것 |
| 모델 캐시 | 동일 Coder-7B 체크포인트라 재다운로드 불필요 | `infra/docker-compose.yml:24` | 볼륨 유지 |

**회귀 판정 기준(제안):**

- TTFT p95 ≤ 기준선 × 1.05. 기준선 28,698 ms → 상한 **30,133 ms**. (D01 25초는 별도 제품 목표)
- ITL p95 ≤ 기준선 × 1.05. 기준선 26.758 ms → 상한 **28.1 ms**.
- 5동시 15/15 성공, preempt 0에 가까움, free ≥ 1,024 MiB.
- `message.tool_calls`가 1건 이상, `finish_reason:"tool_calls"` 확인.

위 수치는 기준선에 5%를 곱한 **산술 상한**이며, 새 측정값이 아니다.

## 5. 업그레이드 절차 (직렬화, 프로덕션 compose 무수정)

### 5.1 override 예시 (문서 내 예시, 실제 파일 아님)

```yaml
# upgrade-override.yml
services:
  vllm:
    image: vllm/vllm-openai:v0.20.2
```

- `infra/docker-compose.yml`은 그대로 두고 `-f`로 override만 추가한다.
- `.env` 값은 읽거나 출력하지 않는다. compose가 환경변수로 주입하는 구조를 유지한다.

### 5.2 순서

1. **사전 확인(쓰기 없음)**
   - `docker ps --format "table {{.Names}}\t{{.Image}}\t{{.Status}}"`
   - `nvidia-smi --query-gpu=memory.used,memory.free --format=csv`
   - free가 1GiB 이상인지 확인. 다른 vLLM 컨테이너가 있으면 먼저 중지한다(A안).
2. **vLLM만 중지**
   - `docker compose -f infra/docker-compose.yml stop vllm`
   - `docker ps`로 `local-llm-vllm`이 내려갔는지 확인.
3. **override로 기동**
   - `docker compose -f infra/docker-compose.yml -f upgrade-override.yml up -d vllm`
   - `docker ps`와 `docker logs --tail 200 local-llm-vllm`로 부팅 로그 확인.
4. **health/VRAM 확인**
   - `/health` 200.
   - `nvidia-smi --query-gpu=memory.used,memory.free --format=csv`.
   - 기동 로그의 `GPU KV cache size`와 `non_kv_cache_memory` 구성(weights/activation/CUDAGraph) 확인.
5. **기능/성능 게이트**
   - 5×15,360 요청 5개를 동시에 보내 TTFT p95, ITL p95, 성공 수, preempt 수를 기록.
   - tool_calls 1건 이상 확인.
6. **복구 검증**
   - `python infra/scripts/phase2_check.py` 10/10.
7. **다음 모델**
   - Coder-7B 검증이 끝나고 컨테이너를 내린 뒤에만 Ornith/IQuest 실험으로 넘어간다.

## 6. 롤백 절차

롤백은 **이미지 태그만 v0.11.0으로 되돌리는 것**이다. 모델 볼륨과 데이터는 그대로 둔다.

```yaml
# rollback-override.yml
services:
  vllm:
    image: vllm/vllm-openai:v0.11.0
```

1. `docker compose -f infra/docker-compose.yml -f upgrade-override.yml stop vllm`
2. `docker compose -f infra/docker-compose.yml -f rollback-override.yml up -d vllm`
3. `docker ps`로 이미지 태그가 `v0.11.0`인지 확인.
4. `nvidia-smi --query-gpu=memory.used,memory.free --format=csv`로 free 확인.
5. `/health` 200과 `python infra/scripts/phase2_check.py` 10/10 확인.
6. 5×15K 기준선(TTFT 28,698 ms, ITL 26.758 ms)과 비교해 롤백 후 상태를 기록.

**롤백 트리거(하나라도 해당):**

- 컨테이너가 5분 안에 healthy가 되지 않음.
- 5동시 15/15 실패 또는 preempt가 반복됨.
- TTFT p95가 30,133 ms를 넘음.
- ITL p95가 28.1 ms를 넘음.
- `message.tool_calls`가 0건.
- free < 1,024 MiB.

## 7. 하지 말아야 할 것

- `infra/docker-compose.yml`의 이미지 태그를 직접 수정하지 않는다. override로만 바꾼다.
- `.env` 값을 읽거나 문서에 출력하지 않는다.
- Ornith와 IQuest를 동시에 올리지 않는다. 한 컨테이너를 내리고 free를 확인한 뒤 다음을 올린다.
- 업그레이드와 FP8 KV를 동시에 켜지 않는다. 기존 실측에서 품질이 24/30→8/30으로 떨어졌다. (`docs/JOURNAL.md:752`)
- 0.19.0으로 Ornith를 올리지 않는다. 카드 요구는 0.19.1이다. (https://huggingface.co/ornith-ai/Ornith-1.0-9B)

## 8. 미확인

1. 호스트 드라이버의 CUDA 13 최소 버전과 WSL2 통과 여부. 이 문서는 릴리스 노트의 "CUDA 13.0 default"만 확인했다.
2. `vllm/vllm-openai:v0.20.2` 이미지가 실제로 pull되는지. 릴리스 태그는 확인했지만 pull은 하지 않았다.
3. v0.20.2에서 Coder-7B AWQ의 실제 TTFT/ITL. 측정하지 않았다.
4. Ornith 4-bit/IQuest 4-bit 체크포인트의 vLLM 로더 호환성.
5. 0.19.1 resolver가 Ornith config의 transformers 5.8.1을 실제로 선택하는지.

## 9. 공식 URL

- vLLM v0.20.0 릴리스(노트): https://github.com/vllm-project/vllm/releases/tag/v0.20.0
- vLLM v0.20.2 릴리스: https://github.com/vllm-project/vllm/releases/tag/v0.20.2
- vLLM v0.19.0 릴리스: https://github.com/vllm-project/vllm/releases/tag/v0.19.0
- vLLM v0.19.1 릴리스: https://github.com/vllm-project/vllm/releases/tag/v0.19.1
- CUDA 13 기본 전환 PR: https://github.com/vllm-project/vllm/pull/39878
- reasoning_content 제거 PR: https://github.com/vllm-project/vllm/pull/37480
- CUDA Graphs 문서: https://docs.vllm.ai/en/v0.20.2/design/cuda_graphs.html
- FP8 W8A8 문서: https://docs.vllm.ai/en/v0.20.2/features/quantization/fp8.html
- Ornith 카드: https://huggingface.co/ornith-ai/Ornith-1.0-9B
