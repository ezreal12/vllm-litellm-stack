# IQuest-Coder-V1-14B-Instruct — 네이티브 아키텍처 이해

- 작성: 2026-12-04 (KST)
- 범위: 모델 구조, KV 캐시, 가중치 footprint, custom modeling code, 라이선스. 런타임/서빙/파서는 `native-iquest-runtime.md`.
- 대상 리비전: HF `IQuestLab/IQuest-Coder-V1-14B-Instruct` (main), vLLM PR #31575 기준.
- 원칙: 각 수치·주장에 공식 URL 또는 파일 경로를 붙인다. 확인하지 못한 값은 **미확인**으로 적고 확인 방법을 함께 적는다.

## 0. 정본 출처 (S 번호)

| S | 자료 | URL / 경로 |
|---|---|---|
| S1 | 공식 HF 모델카드 (14B-Instruct) | https://huggingface.co/IQuestLab/IQuest-Coder-V1-14B-Instruct |
| S2 | `config.json` | https://huggingface.co/IQuestLab/IQuest-Coder-V1-14B-Instruct/raw/main/config.json |
| S3 | `modeling_iquestcoder.py` (custom code) | https://huggingface.co/IQuestLab/IQuest-Coder-V1-14B-Instruct/raw/main/modeling_iquestcoder.py |
| S4 | `tokenizer_config.json` (chat template) | https://huggingface.co/IQuestLab/IQuest-Coder-V1-14B-Instruct/raw/main/tokenizer_config.json |
| S5 | `LICENSE` | https://huggingface.co/IQuestLab/IQuest-Coder-V1-14B-Instruct/raw/main/LICENSE |
| S6 | 기술보고서 (Architecture Table 1) | https://arxiv.org/html/2603.16733 |
| S7 | vLLM PR #31575 | https://github.com/vllm-project/vllm/pull/31575 |
| S8 | vLLM supported models (latest) | https://docs.vllm.ai/en/latest/models/supported_models.html |
| S9 | repo 기준 vLLM v0.11.0 (`b8b302c`, 2025-10-10) | `docs/research/2026-12-bottleneck/INDEX.md:5` |
| S10 | vLLM releases (latest = v0.34.0) | https://github.com/vllm-project/vllm/releases |
| S11 | SGLang PR #16574 | https://github.com/sgl-project/sglang/pull/16574 |
| S12 | SGLang supported arch tracking #18458 | https://github.com/sgl-project/sglang/issues/18458 |
| S13 | 로컬 GPU 실측 | `docs/research/2026-12-bottleneck/H-stage2-restore.md:105,112`, `H-stage2-util070.md:80,150` |
| S14 | `configuration_iquestcoder.py` | https://huggingface.co/IQuestLab/IQuest-Coder-V1-14B-Instruct/raw/main/configuration_iquestcoder.py |

## 1. 한 줄 요약

14B dense decoder-only(28층, hidden 5120, GQA 40Q/8KV, head_dim 128, 128K native)이며, 표준 GQA + SwiGLU + RMSNorm + RoPE 구성이다(S2, S6 Table 1). 슬라이딩 윈도우·MoE가 없어 KV가 시퀀스 길이에 선형으로 증가하고, 그 값은 **112 KiB/token**이다. 5×15,360 동시(76,800 token)에서 **8.20 GiB**다(§4). 가중치는 BF16 26.1 GiB이고, 4-bit로 줄여도 16,311 MiB 카드에서 5×15K BF16 KV와 함께는 경계 초과 위험이 크다(§6, 상세는 runtime §8–9).

## 2. 구조 검증표

| 항목 | 값 | 출처 |
|---|---:|---|
| architectures | `IQuestCoderForCausalLM` | S2 |
| model_type | `iquestcoder` | S2 |
| num_hidden_layers | **28** | S2, S6 |
| hidden_size | **5120** | S2, S6 |
| intermediate_size | 27648 | S2, S6 |
| num_attention_heads (Q) | **40** | S2, S6 |
| num_key_value_heads (KV) | **8** | S2, S6 |
| head_dim | **128** | S2 |
| GQA group (Q/KV) | 5 (= 40/8) | 계산: S2 |
| max_position_embeddings | **131072** (128K) | S2, S4 (`model_max_length=131072`) |
| rope_scaling | null (native 128K) | S2 |
| rope_theta | 500000.0 | S2 |
| vocab_size | **76800** | S2, S6 |
| hidden_act | silu (SwiGLU) | S2 |
| rms_norm_eps | 1e-05 | S2 |
| attention_bias / mlp_bias | false / false | S2 |
| tie_word_embeddings | false (untied lm_head) | S2 |
| use_sliding_window | false (`sliding_window=null`, `max_window_layers=0`) | S2 |
| torch_dtype | bfloat16 | S2 |
| transformers_version (config 작성) | 4.55.4 | S2 |

- 모델카드 Model Overview 표도 14B/28층/5120/40·8/128K로 동일하다(S1).
- 기술보고서 Table 1도 14B-Instruct를 28 / 5120 / 27648 / GQA / 131072 / 40 / 8 / 76800으로 적는다(S6).

## 3. 레이어 구성 (custom code 기준)

`modeling_iquestcoder.py`(S3)의 실제 구현:

- decoder-only, pre-norm: `RMSNorm → IQuestCoderAttention(GQA) → residual → RMSNorm → IQuestCoderMLP(SwiGLU) → residual` (`IQuestCoderDecoderLayer`).
- attention: `q_proj`(hidden→40·128), `k_proj`/`v_proj`(hidden→8·128), `o_proj`(40·128→hidden), bias 없음. `repeat_kv`로 GQA 확장(S3).
- MLP: `down_proj(act(gate_proj(x)) * up_proj(x))`, `act=silu` = SwiGLU(S3).
- 위치: RoPE(`IQuestCoderRotaryEmbedding`), `rope_scaling=null`이므로 native 128K(S2, S3).
- 구성 요소에 MoE·linear attention·sliding window 없음. 따라서 **full causal attention**이고 KV는 길이에 선형(S2의 `use_sliding_window=false`).
- `lm_head`는 `tie_word_embeddings=false`로 embed와 분리(S2, S3의 `_tied_weights_keys`).

이 구성은 Qwen2/OLMo 계열에서 가져온 요소(예: `clip_qkv`, sliding window 옵션)를 코드에 두지만, 이 체크포인트는 해당 옵션을 끈 상태다(S2: `clip_qkv=null`, `use_sliding_window=false`).

## 4. KV 캐시 재계산 (112 KiB/token, 5×15K = 8.20 GiB)

계산식(표준 GQA, K와 V 각각 저장, 원소당 바이트 `b`):

```
KV bytes/token = 2 (K,V) × layers × KV_heads × head_dim × b
```

BF16/FP16(`b=2`):

```
2 × 28 × 8 × 128 × 2 = 114,688 bytes = 112 KiB/token
```

- 5동시 × 15,360 = **76,800 token**
- 76,800 × 114,688 = **8,808,038,400 bytes**
- = **8,400 MiB** = **8.203125 GiB** → 문서 표기 **8.20 GiB** ✅

스트림 1개(15,360 token): 15,360 × 114,688 = 1,761,607,680 bytes = **1,680 MiB = 1.6406 GiB**.

FP8 KV(`b=1`, 56 KiB/token):

- 2 × 28 × 8 × 128 × 1 = 57,344 bytes = 56 KiB/token
- 76,800 × 57,344 = 4,404,019,200 bytes = **4,200 MiB = 4.1016 GiB**

주의: 이 계산은 full attention 전제다. `use_sliding_window=false`이므로 128K까지 KV가 그대로 선형 증가한다(S2). 하이브리드/윈도우 완화가 없어 5×15K 계산이 실제 예약량과 잘 맞아야 한다. 실제 예약량은 기동 로그의 `GPU KV cache size`로 확인한다(runtime §10).

## 5. 가중치 footprint

| 정밀도 | 계산 | 크기 |
|---|---|---:|
| BF16 | 14e9 param × 2 B = 28.0 GB | **26.07 GiB** (28e9 / 2^30) |
| 4-bit (명목) | 14e9 × 0.5 B = 7.0 GB | **6.52 GiB** (7e9 / 2^30) |

- 모델카드 하단 표기는 `14B params`, `Tensor type BF16`(S1). 정확한 safetensors 파라미터 합계는 **미확인**(확인 방법: `model.safetensors.index.json`의 `total_size` 또는 safetensors 헤더 합).
- `tie_word_embeddings=false`이므로 embed(`76800×5120`)와 lm_head(`5120×76800`)가 별도다. 각 393,216,000 param, 합 786.4M param. 4-bit 양자화 빌드에서 이 두 층을 16-bit로 남기면 **+1.47 GiB**(786.4M×2 B)가 붙는다.
- 공식 4-bit 체크포인트/정확도 보증은 **미확인**. HF 모델 트리에 커뮤니티 양자화 5개가 연결되어 있으나(S1), 공식 AWQ/GPTQ 제공 여부와 이 custom arch에서의 vLLM 양자화 경로는 runtime §10에서 확인해야 한다.

## 6. 16GB 적재 판정 (요약)

근거: 이 PC의 GPU는 `NVIDIA GeForce RTX 5060 Ti, 16311 MiB`로 감지됐고(S13: `H-stage2-restore.md:105`), 기존 7B 운용 시 `memory.used=15,499 MiB`(S13: `H-stage2-restore.md:112`), `15,459 MiB`(S13: `H-stage2-util070.md:150`)가 측정됐다. 즉 가용 상한은 대략 **16,311 MiB**이고 데스크톱이 VRAM을 공유한다.

5×15K + BF16 KV + 4-bit weights(명목):

```
KV 8,400 MiB + weights 6,676 MiB = 15,076 MiB
16,311 − 15,076 = 1,235 MiB  (런타임/활성화/CUDA graph/데스크톱 몫)
```

vLLM 런타임(활성화, CUDA graph, sampler 등)은 보통 0.5–1.5 GiB를 쓴다. 1,235 MiB에 embed/lm_head 16-bit(+1,500 MiB)까지 겹치면 합계가 16,311 MiB를 넘는다. 따라서 **5×15K + BF16 KV + 4-bit weights는 16GB에서 불성립(경계 초과) 가능성이 높다**. FP8 KV(4,200 MiB)로 낮추면 KV+weights = 10,876 MiB, 잔여 5,435 MiB로 여유가 생긴다.

정밀 판정과 대안(4/3동시, 8K, FP8 KV) 조건표는 `native-iquest-runtime.md` §8–9에 있다. 이 문서의 판정은 **계산 기반**이며, 실제 성립 여부는 기동 로그와 `nvidia-smi` free로 확정한다(runtime §10).

## 7. custom modeling code / auto_map / transformers 요구

- HF `transformers`에 `iquestcoder` arch가 없으므로 **remote code** 경로를 쓴다. `config.json`의 `auto_map`이 6개 엔트리를 매핑한다(S2):
  - `AutoConfig → configuration_iquestcoder.IQuestCoderConfig`
  - `AutoModel → modeling_iquestcoder.IQuestCoderModel`
  - `AutoModelForCausalLM → modeling_iquestcoder.IQuestCoderForCausalLM`
  - (SequenceClassification / TokenClassification / QuestionAnswering 포함)
- 필요한 원격 파일: `configuration_iquestcoder.py`, `modeling_iquestcoder.py`, `tokenization_iquestcoder.py`(tokenizer `auto_map`, S4). 따라서 `trust_remote_code=True`가 필수다(S1의 Transformers 예시, S7의 vLLM 테스트 `--trust-remote-code`).
- 최소 transformers: 모델카드는 `transformers>=4.52.4`를 권장하고(S1), `config.json`은 `transformers_version: 4.55.4`로 작성됐다(S2).
- vLLM에서는 이 arch가 **Transformers modeling backend**(원격 구현을 vLLM attention 레이어에 연결)로 분류된다(S8). Loop 변형(`IQuestLoopCoderForCausalLM`)만 vLLM 네이티브다(S8, S7). 이 구분은 양자화·도구 파서 지원에 영향을 준다(runtime §3, §10).

## 8. 라이선스

- **Modified MIT License**, Copyright © 2025 IQuest Research(S5).
- 유일한 추가 조건: 소프트웨어 또는 파생물을 **상업 제품/서비스**에 쓰면 사용자 UI에 **"IQuest Coder"를 눈에 띄게 표시**해야 한다(S5).
- Apache-2.0이 아니다. 로컬 추론 서버가 최종 사용자 UI를 노출하지 않더라도, 상업 서비스로 재배포·제공 시 표시 의무 검토가 필요하다.
- 모델카드 태그도 `License: iquestcoder`다(S1).

## 9. 미확인 항목과 확인 방법

| 항목 | 상태 | 확인 방법 |
|---|---|---|
| 정확한 파라미터 수(14B 표기 외) | 미확인 | `model.safetensors.index.json`의 `metadata.total_size` 또는 safetensors 헤더 합 |
| 공식 4-bit 체크포인트 유무/정확도 | 미확인 | HF 파일 목록에서 `*awq*`/`*gptq*`/`*fp8*` 확인, vLLM 기동 로그의 quantization 값 |
| 4-bit 빌드에서 embed/lm_head 양자화 여부 | 미확인 | 해당 체크포인트 config/quant config, `lm_head` dtype 확인 |
| 이 카드에서 활성화·CUDA graph 오버헤드 | 미확인 | 기동 후 `nvidia-smi --query-gpu=memory.free,memory.used --format=csv` 반복 샘플 |
| vLLM 최초 지원 태그(정확한 버전) | 미확인 | 각 태그의 `vllm/model_executor/models/registry.py`에 `iquest_coder` 존재 여부 이분 탐색(runtime §3) |

## 10. 변경 이력

| 날짜 | 변경 | 근거 |
|---|---|---|
| 2026-12-04 | 최초 작성. 구조·KV·가중치·custom code·라이선스·16GB 요약 검증 | S1–S14 |
