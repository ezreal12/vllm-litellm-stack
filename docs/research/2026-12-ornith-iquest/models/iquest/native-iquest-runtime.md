# IQuest-Coder-V1-14B-Instruct — 네이티브 런타임 이해 (로딩·파서·서빙·16GB 판정)

- 작성: 2026-12-04 (KST)
- 범위: custom code 로딩, tokenizer/chat template, tool/reasoning parser, vLLM·SGLang 지원, 16GB 적재 판정, 대안 조건표, 실험 절차(A안 직렬화).
- 구조·KV·가중치 계산의 상세는 `native-iquest-arch.md`.
- 원칙: 각 수치·주장에 공식 URL 또는 파일 경로를 붙인다. 확인 불가 값은 **미확인** + 확인 방법.

## 0. 정본 출처 (S 번호)

`native-iquest-arch.md` §0과 동일하게 S1–S14를 쓴다. 핵심만 다시 적으면:

| S | 자료 | URL / 경로 |
|---|---|---|
| S1 | HF 모델카드 | https://huggingface.co/IQuestLab/IQuest-Coder-V1-14B-Instruct |
| S2 | `config.json` | https://huggingface.co/IQuestLab/IQuest-Coder-V1-14B-Instruct/raw/main/config.json |
| S3 | `modeling_iquestcoder.py` | https://huggingface.co/IQuestLab/IQuest-Coder-V1-14B-Instruct/raw/main/modeling_iquestcoder.py |
| S4 | `tokenizer_config.json` | https://huggingface.co/IQuestLab/IQuest-Coder-V1-14B-Instruct/raw/main/tokenizer_config.json |
| S6 | 기술보고서 | https://arxiv.org/html/2603.16733 |
| S7 | vLLM PR #31575 | https://github.com/vllm-project/vllm/pull/31575 |
| S8 | vLLM supported models (latest) | https://docs.vllm.ai/en/latest/models/supported_models.html |
| S9 | repo 기준 vLLM v0.11.0 (`b8b302c`, 2025-10-10) | `docs/research/2026-12-bottleneck/INDEX.md:5` |
| S10 | vLLM releases (latest v0.34.0) | https://github.com/vllm-project/vllm/releases |
| S11 | SGLang PR #16574 | https://github.com/sgl-project/sglang/pull/16574 |
| S12 | SGLang tracking #18458 | https://github.com/sgl-project/sglang/issues/18458 |
| S13 | 로컬 GPU 실측 | `H-stage2-restore.md:105,112`, `H-stage2-util070.md:80,150` |

## 1. 로딩 경로: custom code + auto_map + trust_remote_code

- `config.json`의 `architectures=["IQuestCoderForCausalLM"]`, `model_type="iquestcoder"`, `auto_map` 6개 엔트리(S2). HF `transformers`에 이 arch가 없으므로 **remote code**로 로드한다.
- 필요한 원격 파일: `configuration_iquestcoder.py`(S14), `modeling_iquestcoder.py`(S3), `tokenization_iquestcoder.py`(tokenizer `auto_map`, S4).
- 따라서 `trust_remote_code=True`가 필수다(S1 Transformers 예시, S7 vLLM 테스트 `--trust-remote-code`).
- transformers 최소: 카드 권장 `transformers>=4.52.4`(S1), config 작성 버전 `4.55.4`(S2).
- `model_type`이 커스텀이므로, 서빙 엔진이 이 arch를 등록했는지가 핵심 게이트다(§3, §4).

## 2. tokenizer / chat template / 특수 토큰

`tokenizer_config.json`(S4)에서 확인한 값:

| 항목 | 값 | 출처 |
|---|---|---|
| tokenizer_class | `IQuestCoderTokenizer` (`use_fast=false`, `auto_map` 포함) | S4 |
| model_max_length | 131072 | S4 |
| bos_token | `<s>` (id 1), `add_bos_token=false` | S4 |
| eos_token | `<|im_end|>` (id 75864). `config.eos_token_id=[2,75864,75869]` | S4, S2 |
| pad_token | `<|endoftext|>` (id 75869) | S4 |
| padding_side | right | S4 |
| 추가 특수 토큰 | `<|im_start|>`, `<|im_end|>`, `<|fim_prefix|>`/`middle`/`suffix`/`pad`, `<|repo_name|>`, `<|file_sep|>`, `<think>`, `</think>`, `<tools>`, `</tools>`, `<tool_call>`, `</tool_call>`, `<tool_response>`, `</tool_response>` | S4 |

chat template(S4)의 구조:

- system/user/assistant를 `<|im_start|>{role}\n...<|im_end|>\n`로 감싼다. system이 없으면 `You are IQuest-Coder, a helpful assistant developed by IQuest.`를 넣는다.
- 도구 정의는 `<tools> ... <function><name>..</name><description>..</description><parameters><parameter>..</parameter></parameters></function> ... </tools>` 형태로 렌더한다.
- 모델의 도구 호출 형식은 다음 XML이다(S4):
  ```
  <tool_call>
  <function=example_function_name>
  <parameter=example_parameter_1>
  value_1
  </parameter>
  </function>
  </tool_call>
  ```
- 도구 응답은 `<tool_response> ... </tool_response>`로 감싼다(S4).
- `<think>`/`</think>` 토큰은 토크나이저에 존재하지만(id 75872/75873, special=false), **Instruct 모델의 추론 파서 사용을 뜻하지 않는다**(§5).

## 3. vLLM 지원 여부와 PR/commit

### 3.1 PR/commit

- PR: **#31575 "[Model] Support IQuestCoder model"** (작성자 yxing-bj), **2026-01-08 main 머지**, 머지 commit `fe86be66c555af2110f65318d006dc94f2bba2d2`(S7).
- 변경: `vllm/model_executor/models/iquest_coder.py`, `iquest_loopcoder.py` 추가 및 registry 등록(S7 Files changed).
- 테스트 명령은 `--trust-remote-code`를 포함한다(S7 Test Plan).

### 3.2 지원 분류 (중요)

vLLM 최신 `supported_models`(S8)에서:

- `IQuestCoderForCausalLM`(14B-Instruct가 쓰는 arch)은 **"Transformers modeling backend" 표**에 있다. 즉 vLLM이 자체 네이티브 커널 대신 HF 원격 구현을 vLLM attention 레이어에 연결해 로드한다. (LoRA ✅, PP ✅ 표기)
- `IQuestLoopCoderForCausalLM`(40B-Loop 계열)만 **네이티브 구현**(`iquest_loopcoder.py`)이다.

따라서 14B-Instruct는 `--trust-remote-code` + Transformers backend 경로로 뜬다. 양자화·도구 파서 호환은 이 경로에 종속된다(§7, §8).

### 3.3 버전 판정

- repo 기준 이미지 **vLLM v0.11.0**(`b8b302c`, 2025-10-10)(S9)은 PR 머지(2026-01-08)보다 **이전**이므로 이 arch를 **지원하지 않는다**. v0.11.0으로는 registry에 `iquest_coder`가 없다.
- 최신 문서(latest, S8)에 위 arch가 등재되어 있다 → 최신 vLLM에 지원 경로가 있다. 안정 릴리스 v0.34.0(S10)의 포함 여부는 latest docs가 developer preview일 수 있으므로 태그 기준으로 재확인 권장.
- PR commit `fe86be6`을 포함하는 **최초 태그**는 **미확인**. 확인 방법: 각 태그의 `vllm/model_executor/models/registry.py`(또는 raw `iquest_coder.py`) 존재 여부를 이분 탐색. 실무적으로는 "fe86be6 이후 릴리스"를 쓰고, 기동 시 arch 인식 로그를 확인한다.

### 3.4 실행 예 (14B-Instruct)

```bash
# tool 없이
vllm serve IQuestLab/IQuest-Coder-V1-14B-Instruct --trust-remote-code

# tool 사용 (14B-Instruct 공식 권장 파서: qwen3_coder)
vllm serve IQuestLab/IQuest-Coder-V1-14B-Instruct \
  --trust-remote-code --enable-auto-tool-choice --tool-parser qwen3_coder
```

- **Instruct에는 `--reasoning-parser`를 붙이지 않는다**. 카드가 "Instruct LLM에 reasoning parser를 설정하면 예기치 않은 오류가 난다"고 명시한다(S1). Thinking 변형만 `--reasoning-parser qwen3`를 쓴다(S1).
- v0.11.0에서는 `--tool-parser qwen3_coder`가 있어도 arch 자체가 없어 기동 실패한다(§3.3).

## 4. SGLang 지원 여부

- SGLang PR: **#16574 "[Model] Support IQuestCoder Model"**(작성자 yxing-bj), 2026-01-06 생성, **2026-01-08 closed/merge**, merge commit `ca7dba69703bf33ec9794a213a0ff80ee972493e`(S11).
- SGLang tracking issue **#18458**에서 `IQuestCoderForCausalLM`은 **Native=Y**, 파일 `llama.py`(llama 계열 구현으로 매핑), `IQuestLoopCoderForCausalLM`은 Native=Y, 파일 `iquest_loopcoder.py`로 적혀 있다(S12).
- PR 테스트 명령은 `python3 -m sglang.launch_server --model-path IQuestLab/IQuest-Coder-V1-40B-Instruct --tp 4 --trust-remote-code` 형태로, **`--trust-remote-code`를 요구**한다(S11). 14B는 동일 arch이므로 같은 로딩 경로를 따른다(버전은 SGLang 릴리스에서 확인 필요).
- 주의: 구버전 SGLang(예: 0.5.4.post2)과 이 모델 코드의 `transformers` 버전 충돌 보고가 있다(issue #19: SGLang이 `transformers==4.57.1` 고정, 모델 코드는 구버전 `LossKwargs` import). 해결책으로 모델 코드에서 `LossKwargs` 사용 제거가 제안됐다. 14B도 같은 `modeling_iquestcoder.py`를 쓰므로 **transformers 버전 정합**을 확인해야 한다.

## 5. tool parser / reasoning parser 정리

| 항목 | 14B-Instruct | 근거 |
|---|---|---|
| tool parser | **`qwen3_coder`** | S1: "7B/14B Instruct·Thinking, 40B-Thinking/Loop-Thinking은 `--tool-parser qwen3_coder`" |
| reasoning parser | **설정 금지** (Instruct) | S1: "Do not set reasoning parser for Instruct LLMs" |
| Thinking 변형 | `--reasoning-parser qwen3` | S1 |
| chat template 도구 형식 | `<tool_call><function=..><parameter=..>..</parameter></function></tool_call>` | S4 |
| `enable-auto-tool-choice` | 필요(자동 tool 선택 시) | S1 예시, S7 논의 |

- PR 논의에서 40B-Instruct 테스트에 `--tool-call-parser hermes` 예시가 나오지만(S7), **14B-Instruct 공식 카드 권장은 `qwen3_coder`**다(S1). 카드가 40B-Instruct만 `qwen3`로 구분하므로, 14B에 hermes를 쓰는 것은 공식 권장이 아니다.
- PR에서 도구 호출 정확도가 낮다는 사용자 보고가 있었고, 작성자는 "현재 모델의 도구 출력이 만족스럽지 않고 향후 개선 예정"이라고 답했다(S7). 도구 호출 품질은 별도 실측 게이트로 둔다(§10).

## 6. 128K context와 KV 전제

- `max_position_embeddings=131072`, `rope_scaling=null` → native 128K(S2). tokenizer `model_max_length=131072`(S4).
- `use_sliding_window=false`(S2) → full attention. KV는 길이에 선형이며 **112 KiB/token**(BF16), 5×15,360=**8.20 GiB**(계산 상세는 arch §4).

## 7. 16GB 적재 판정 (상세)

근거: GPU `NVIDIA GeForce RTX 5060 Ti, 16311 MiB`(S13: `H-stage2-restore.md:105`), 7B 운용 시 `memory.used=15,499 MiB`(S13: `H-stage2-restore.md:112`), `15,459 MiB`(S13: `H-stage2-util070.md:150`). 가용 상한 ≈ **16,311 MiB**, 데스크톱이 VRAM 공유.

계산(명목):

| 구성 | KV | weights(4-bit 명목) | 합 | 16,311 − 합 | 판정 |
|---|---:|---:|---:|---:|---|
| 5×15K, BF16 KV | 8,400 MiB | 6,676 MiB | 15,076 MiB | **1,235 MiB** | **경계 초과 위험** |
| 5×15K, FP8 KV | 4,200 MiB | 6,676 MiB | 10,876 MiB | 5,435 MiB | 여유 있음 |
| 4×15K, BF16 KV | 6,720 MiB | 6,676 MiB | 13,396 MiB | 2,915 MiB | 조건부(런타임 몫 주의) |
| 3×15K, BF16 KV | 5,040 MiB | 6,676 MiB | 11,716 MiB | 4,595 MiB | 가능성 높음 |
| 5×8K, BF16 KV | 4,480 MiB | 6,676 MiB | 11,156 MiB | 5,155 MiB | 가능성 높음 |
| 5×15K, BF16 weights | 8,400 MiB | 26,695 MiB | 35,095 MiB | −18,784 MiB | **불가**(오프로드/양자화 필수) |

- 여기서 "16,311 − 합"은 런타임(활성화, CUDA graph, sampler, 데스크톱)이 쓸 몫이다. 5×15K BF16 KV는 이 몫이 1,235 MiB뿐이라, embed/lm_head를 16-bit로 남기는 4-bit 빌드(+~1,500 MiB)나 vLLM CUDA graph(0.5–1.5 GiB)에서 초과한다.
- 결론: **"14B + 4-bit weights"만으로는 5×15K(BF16 KV)가 16GB에서 성립하기 어렵다.** 성립 조건은 (a) FP8 KV, (b) 동시 3–4, (c) 8K 컨텍스트 중 하나 이상이다(§9).
- 단, 위는 명목 계산이다. 실제 성립은 (1) 4-bit 체크포인트의 실제 크기, (2) 이 custom arch가 vLLM Transformers backend에서 양자화를 받는지, (3) 기동 로그 `GPU KV cache size`, (4) `nvidia-smi` free로 확정한다(§10). 이 세 가지가 **미확인**이면 판정은 "계산상 경계 초과 위험"으로 둔다.

## 8. 대안 조건표 (5동시 실패 시)

5동시 15K가 실패하면 아래 순서로 내린다. KV/token은 BF16 112 KiB, FP8 56 KiB(arch §4).

| 대안 | 산식 | KV | + 4-bit weights(6,676) | 16,311 − 합 | 비고 |
|---|---|---:|---:|---:|---|
| 4동시 × 15K, BF16 | 61,440 × 112 KiB | 6,720 MiB | 13,396 MiB | 2,915 MiB | 런타임 몫 확보 시 가능 |
| 3동시 × 15K, BF16 | 46,080 × 112 KiB | 5,040 MiB | 11,716 MiB | 4,595 MiB | 안전 여유 큼 |
| 5동시 × 8K, BF16 | 40,960 × 112 KiB | 4,480 MiB | 11,156 MiB | 5,155 MiB | 컨텍스트 축소 |
| 5동시 × 15K, FP8 KV | 76,800 × 56 KiB | 4,200 MiB | 10,876 MiB | 5,435 MiB | 품질/커널 지원 실측 필요 |
| 4동시 × 15K, FP8 KV | 61,440 × 56 KiB | 3,360 MiB | 10,036 MiB | 6,275 MiB | 가장 여유 |
| 3동시 × 15K, FP8 KV | 46,080 × 56 KiB | 2,520 MiB | 9,196 MiB | 7,115 MiB | 최소 부하 |

- 적용 순서 제안: ① 4동시 BF16 → ② 3동시 BF16 → ③ 5×8K BF16 → ④ 5×15K FP8. 각 단계는 free ≥ 1 GiB(기존 게이트)와 preempt 0을 함께 확인한다.
- FP8 KV는 기존 repo 실측에서 품질 붕괴 이력이 있으므로(별도 문서 `docs/research/2026-12-bottleneck/A-rejected.md` R4), 이 모델에서도 동일 프롬프트셋 품질 비교를 먼저 한다.

## 9. 실험 절차 (A안: GPU 직렬화, 단일 컨테이너)

제약(부모 지시): 한 번에 한 모델만 GPU에 올린다. 프로덕션 `infra/docker-compose.yml`·`infra/.env`는 수정하지 않고, 임시 project/override/compose로만 실험한다. 비밀값은 읽거나 출력하지 않는다.

1. **사전 확인**: `docker ps`로 기존 vLLM 컨테이너 확인. 메인 vLLM이 떠 있으면 `docker compose -f infra/docker-compose.yml stop vllm`로 GPU를 비운다(파일 수정 아님).
2. **VRAM free 확인**: `nvidia-smi --query-gpu=memory.total,memory.free,memory.used --format=csv`로 실험 전 free를 기록한다.
3. **임시 compose 기동**: 실험 전용 디렉토리에 override/compose(예: `-p iquest-exp -f <temp>.yml`)를 두고 vLLM 컨테이너 **1개만** 띄운다. base compose에 `-f`로 얹더라도 `infra/.env` 보간은 그대로 쓰고 값은 출력하지 않는다.
4. **모델/버전**: vLLM은 PR `fe86be6` 이후 릴리스(v0.11.0 아님, §3.3)를 쓴다. 이미지 태그를 고정한다.
5. **기동 로그 확인**: `GPU KV cache size`, `quantization`, arch 인식(`IQuestCoderForCausalLM`)을 확인한다. 4-bit 실제 크기와 양자화 경로가 여기서 드러난다.
6. **부하 측정**: 5동시 15,360 프롬프트로 TTFT/ITL/tok/s와 free를 측정한다. 실패 시 §8 순서로 조건을 내린다.
7. **정리/복구**: 실험 컨테이너를 stop/rm, `docker ps`와 `nvidia-smi` free로 GPU 반환 확인 후 메인 `vllm`을 재기동한다.
8. **기록**: 모든 수치에 명령 출력 또는 로그 경로를 붙인다. 비밀값은 마스킹한다.

이번 Task의 쓰기 범위는 `docs/research/2026-12-ornith-iquest/models/iquest/**`와 `.opencode/state/ornith-iquest/w2/**`이므로, 위 compose/override 파일은 이 Task에서 만들지 않는다. 실험 실행자는 별도 실험 디렉토리에서 만든다.

## 10. 미확인 항목과 확인 방법

| 항목 | 상태 | 확인 방법 |
|---|---|---|
| PR `fe86be6` 최초 포함 태그 | 미확인 | 태그별 registry/`iquest_coder.py` 존재 이분 탐색 |
| 4-bit 체크포인트 실제 크기·양자화 경로 | 미확인 | 기동 로그 `quantization`, `GPU KV cache size`, 체크포인트 config |
| Transformers backend에서 AWQ/GPTQ/FP8 지원 | 미확인 | vLLM 문서/기동 실패 로그, 동일 arch 이슈 |
| 이 카드에서 5×15K 실제 성립 | 미확인(계산상 위험) | §9 절차의 free/KV 로그 |
| SGLang 14B 실제 기동 버전 | 미확인 | SGLang 릴리스 노트 + `--trust-remote-code` 기동 |
| qwen3_coder 파서의 14B tool_calls 품질 | 미확인 | 동일 프롬프트셋 tool_choice auto 실측 |

## 11. 변경 이력

| 날짜 | 변경 | 근거 |
|---|---|---|
| 2026-12-04 | 최초 작성. 로딩·tokenizer·parser·vLLM/SGLang 지원·16GB 판정·대안표·실험 절차 | S1–S14 |
