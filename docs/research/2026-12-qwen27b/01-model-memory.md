# Qwen3.8-27B: 모델 사양과 GPU 메모리 예산 (조사일 2026-12-11)

대상 장비: RTX 5060 Ti 16GB (16,311 MiB, 데스크톱이 약 570 MiB 사용), RAM 32GB 싱글 채널, WSL2 16GB.
요구(D01): 5동시, 프롬프트 p95 15,360, 출력 p95 1,024, TTFT p95 25초 이하, 5개 동시 생성.

표기: **계산** = 이 조사에서 산술로 구한 값. **추정** = 확인하지 못한 가정. 아무것도 실행하지 않았다(서버 기동 없음, 가중치 다운로드 없음).

---

## 핵심 결론

1. **vLLM/SGLang으로 16GB에 전부 올리는 길은 지금 공개된 체크포인트로는 없다.** 확인한 4-bit safetensors는 18.1~24.6 GiB로, 가중치만으로 카드 용량을 넘는다. 공식 FP8은 28.75 GiB, BF16은 51.75 GiB다. [S13]
2. **전부 GPU에 올릴 수 있는 현실적인 조합은 llama.cpp + 약 3~3.5-bit GGUF다.** 5×16,384 토큰 독립 요청은 IQ3급(GPU 가중치 약 9.0~10.6 GiB) + q8_0 KV에서 약 12.4~14.0 GiB(계산)다. f16 KV로는 5개가 들어가지 않는다.
3. **4-bit(IQ4_XS 이상)는 1개 요청이면 들어가지만 5개 독립 16k는 들어가지 않는다**(q4_0 KV로도 약 15.0 GiB, 계산).
4. **KV는 토큰당 64 KiB(f16) / 32 KiB(fp8) / 34 KiB(q8_0)로 작은 편이지만, 선형 어텐션 상태가 시퀀스마다 고정으로 붙는다.** llama.cpp는 시퀀스당 149.6 MiB(5개 731 MiB), vLLM 기본(bf16)은 74.8 MiB다. 이 상태는 프롬프트 앞부분을 공유해도 요청마다 따로 필요하다. 소스 코드 3종과 SGLang 문서 수치가 일치한다. [S7][S8][S9][S10][S6]
5. **속도 요구가 메모리보다 더 위험하다(계산, 다른 조사 영역에서 확인 필요).** 프롬프트가 공유되지 않으면 25초 안에 76,800 토큰을 읽어야 해서 합산 prefill 약 3,072 tok/s가 필요하다. 같은 카드의 커뮤니티 보고는 437~888 tok/s다 [S21][S22]. 이 값이면 약 86~176초다. 요구 충돌 가능성으로 사용자에게 올려야 한다.
6. **코딩 클라이언트에 영향이 큰 공식 chat template 제약이 있다.** 대화 중간의 system 메시지, `reasoning_effort="high"`, `developer` role에서 예외를 던진다. 템플릿 수정 또는 요청 정규화가 필요하다. [S3][S17][S18]
7. **Thinking은 기본 on, effort 기본 xhigh다.** 출력 p95 1,024 토큰이면 사고 과정이 예산을 다 쓸 수 있다. 반대로 thinking을 끄면 긴 프롬프트에서 tool call이 평문으로 나온다는 버그 보고가 있다(SGLang). [S1][S3][S16]

---

## 1. 공식 서빙 안내

### 1.1 권장 엔진과 버전

| 엔진 | 버전 정보 | 출처 |
|---|---|---|
| SGLang | 모델 카드는 "최신 버전"만 권장. 쿡북 측정은 v0.5.19(최소 버전은 명시 없음) | [S1][S6] |
| vLLM | recipe 최소 0.17.0. 단, recipe의 실측은 모두 `vllm/vllm-openai:qwen38` 이미지(0.27대 포크 빌드)였고 이전 버전은 미검증이라고 적혀 있음. `transformers>=5.8.0` | [S4][S5] |
| TokenSpeed | 모델 카드에 나열 | [S1] |
| transformers | `transformers serve Qwen/Qwen3.8-27B --port 8000 --continuous-batching` | [S11] |
| llama.cpp | GitHub README는 Qwen3.5 계열 지원이라고만 안내. 커뮤니티 보고: **b10450 이상 필요**(이전 빌드는 로드되지만 CUDA에서 출력이 깨짐, 단일 출처). 조사 시점 최신 b13146 | [S11][S22] |

vLLM의 MTP 관련 GDN 수정 PR #51812(2026-08-11 merge), #51674(2026-08-14 merge)는 recipe 작성 시점에 릴리스에 없었다. 현재 최신 릴리스는 v0.35.0(2026-12-08)이다. 날짜상 포함됐을 것으로 보이나 태그 내용은 확인하지 않았다(추정). [S5][S25]

### 1.2 공식 실행 명령

Qwen GitHub README (4-GPU 예시) [S11]:

```shell
vllm serve Qwen/Qwen3.8-27B --port 8000 --tensor-parallel-size 4 --max-model-len 262144 \
  --reasoning-parser qwen3 --enable-auto-tool-choice --tool-call-parser qwen3_coder

sglang serve --model-path Qwen/Qwen3.8-27B --port 8000 --tp-size 4 --context-length 262144 \
  --reasoning-parser qwen3 --tool-call-parser qwen3_coder
```

- **Tool-call parser:** `qwen3_coder` (vLLM은 `--enable-auto-tool-choice` 함께). SGLang 쿡북은 Hermes parser가 이 모델의 tool call을 읽지 못한다고 명시한다. [S4][S6][S11]
- **Reasoning parser:** `qwen3`. 없으면 `<think>` 블록이 `message.content`에 섞인다. [S5]
- **llama.cpp:** tool 사용에는 `--jinja`(현재 기본 on). reasoning 분리는 `--reasoning-format`, 사고 on/off는 `--reasoning on|off`. [S15]

### 1.3 Thinking 모드 제어 [S1][S3]

| 목적 | 요청 파라미터 |
|---|---|
| 끄기 | `"chat_template_kwargs": {"enable_thinking": false}` |
| 깊이 조절 | `reasoning_effort`: `xhigh`(기본) / `medium` / `low`. 그 밖의 값은 템플릿이 예외 |
| 과거 사고 보존 끄기 | `"chat_template_kwargs": {"preserve_thinking": false}` (기본 true) |

`preserve_thinking`이 기본 true라서 멀티턴에서 과거 사고 토큰이 컨텍스트에 계속 쌓인다.
Unsloth 문서는 `none` 단계도 적어 두었는데 [S23], 공식 템플릿은 thinking이 켜진 상태에서 `none`을 받으면 예외를 던진다 [S3].

### 1.4 권장 샘플링 [S1]

| 모드 | temperature | top_p | top_k | min_p | presence_penalty | repetition_penalty |
|---|---|---|---|---|---|---|
| Thinking | 1.0 | 0.95 | 20 | 0.0 | 0.0 | 1.0 |
| Non-thinking | 0.7 | 0.80 | 20 | 0.0 | 1.5 | 1.0 |

`generation_config.json`의 기본값도 temperature 1.0, top_k 20, top_p 0.95다. [S3]

### 1.5 MTP speculative decoding

| 엔진 | 설정 | 출처 |
|---|---|---|
| vLLM | `--speculative-config '{"method":"mtp","num_speculative_tokens":3}'` | [S4][S5] |
| SGLang | `--speculative-algorithm EAGLE --speculative-num-steps 3 --speculative-eagle-topk 1 --speculative-num-draft-tokens 4` (FlashInfer가 0.6.15.post1 이하면 `--attention-backend triton`) | [S6] |
| llama.cpp | `--spec-type draft-mtp` | [S14] |

MTP는 메모리를 더 쓴다. MTP 레이어 가중치(BF16 0.79 GiB, 3-bit GGUF에서 약 0.33 GiB), 자체 KV 1층, draft용 추가 버퍼가 붙는다. Unsloth는 1~2GB 여유를 권장한다 [S23]. 5동시 16GB에서는 MTP 없이 먼저 맞추는 것이 안전하다(추정).

### 1.6 비전 제외(language-model-only)

- vLLM: `--language-model-only` (비전 인코더를 로드하지 않음). recipe의 RTX 5090 실측에서 KV 풀이 91,022 → 135,926 토큰으로 늘었다. [S5]
- llama.cpp: 비전은 별도 `mmproj` 파일이라 `--no-mmproj`로 제외. [S15]
- SGLang: 쿡북에서 language-only 옵션을 찾지 못했다. [S6]
- 모델 카드 자체에는 이 옵션 설명이 없다. [S1]

---

## 2. 파라미터 분해

safetensors 18개 shard의 **헤더만** 읽어 텐서 shape를 합산했다(계산). 총합은 HF API의 `safetensors.total` 27,781,427,952와 정확히 같다. [S2][S12]

| 구성 | 파라미터 | BF16 크기 |
|---|---|---|
| 텍스트 디코더 64층 | 24,353,196,544 | 45.36 GiB |
| 입력 임베딩 | 1,271,398,400 | 2.37 GiB |
| lm_head (임베딩과 묶이지 않음) | 1,271,398,400 | 2.37 GiB |
| 최종 norm | 5,120 | ~0 |
| **텍스트 모델 합계** | **26,895,998,464** | **50.10 GiB (53.79 GB)** |
| 비전 타워 | 460,730,096 | 0.86 GiB |
| MTP 레이어 | 424,699,392 | 0.79 GiB |
| **전체** | **27,781,427,952** | **51.75 GiB (55.56 GB)** |

FP8 공식 repo는 디코더의 큰 행렬만 FP8이고 임베딩, lm_head, 비전은 BF16으로 남아 전체 28.75 GiB다(비전·MTP 제외 시 27.45 GiB, 계산). [S12]

---

## 3. 메모리 계산

### 3(a) 가중치

이론값은 `26,895,998,464 × bit / 8` (텍스트만, 계산). 실제 파일은 중요한 텐서를 높은 정밀도로 남기므로 이름의 bit 수보다 크다.

| 정밀도 | 이론값(계산) | 실제 배포 파일 [S13] |
|---|---|---|
| BF16 | 50.10 GiB | HF 51.75 GiB, GGUF 50.11 GiB |
| FP8 / 8-bit | 25.05 GiB | 공식 FP8 28.75, GGUF Q8_0 26.6~27.1 GiB |
| 약 4-bit | 12.52 GiB | GGUF: Unsloth IQ4_XS 13.37, Q4_0 14.95, UD-Q4_K_M 15.43, bartowski Q4_K_M 16.24, ggml-org Q4_K_M 18.07 GiB. safetensors: RedHatAI INT4 18.12, GPTQ 19.54, AWQ 19.57, NVFP4 20.42~24.57 GiB |
| 약 3.5-bit | 10.96 GiB | byteshape IQ4_XS-3.84bpw 12.18, Unsloth UD-Q3_K_XL 12.24, bartowski Q3_K_M 12.48 GiB |
| 약 3-bit | 9.39 GiB | ISTA GSQ-RCO IQ3_XXS 9.40, byteshape IQ3_XS-3.01bpw 9.64, Unsloth UD-IQ3_XXS 10.18, ISTA IQ3_S 10.96 GiB |

llama.cpp는 입력 임베딩(`token_embd`)을 항상 CPU에 둔다 [S9]. 따라서 GPU 가중치 = 파일 − token_embd다. GGUF 헤더로 측정한 값(계산) [S13]:

| 파일 | 파일 크기 | token_embd(CPU) | GPU 가중치 |
|---|---|---|---|
| ISTA IQ3_XXS | 9.40 | 약 0.38 (추정, IQ3_S와 같다고 가정) | **약 9.0 GiB** |
| ISTA IQ3_S | 10.96 | 0.38 | **10.57 GiB** |
| Unsloth UD-Q3_K_XL | 12.24 | 0.51 | **11.73 GiB** (MTP 텐서 포함) |
| Unsloth UD-IQ4_XS | 13.37 | 0.51 | **12.85 GiB** (MTP 텐서 포함) |
| Unsloth UD-Q4_K_S | 14.30 | 약 0.51 (추정) | **약 13.8 GiB** |

### 3(b) Full attention 16층의 KV (토큰당)

원소 수 = 16층 × KV head 4 × head_dim 256 × (K,V) 2 = **32,768개**

| KV 형식 | 토큰당 | 계산 |
|---|---|---|
| f16 / bf16 | 65,536 B (64 KiB) | ×2 B |
| fp8 (e4m3) | 32,768 B (32 KiB) | ×1 B |
| q8_0 (llama.cpp) | 34,816 B (34 KiB) | 32개당 34 B |
| q4_0 (llama.cpp) | 18,432 B (18 KiB) | 32개당 18 B |

교차 확인: SGLang 쿡북 "bf16 65.5 KB, fp8 32.8 KB" [S6].

### 3(c) Linear attention(Gated DeltaNet) 48층의 시퀀스당 상태

상태는 두 가지이며 **프롬프트 길이와 무관하게 크기가 고정**이다.

| 상태 | shape (층당) | 원소 수 |
|---|---|---|
| 재귀 상태(SSM) | (V head 48, 128, 128) | 786,432 |
| conv 상태 | (kernel 4 − 1 = 3) × (K 16×128×2 + V 48×128 = 10,240) | 30,720 |

소스 확인:
- transformers: `recurrent_state_shape = (batch_size, num_v_heads, k_head_dim, v_head_dim)` [S7]
- vLLM `gated_delta_net_state_shape`: `conv_dim = head_k_dim*num_k_heads*2 + head_v_dim*num_v_heads`, temporal `(num_v_heads, head_v_dim, head_k_dim)` [S8]
- llama.cpp: `n_embd_r = (d_conv-1)*(d_inner + 2*n_group*d_state)`, `n_embd_s = d_state*d_inner`, **둘 다 F32로 할당** [S9][S10]. GGUF 메타데이터 값(state_size 128, group_count 16, inner_size 6144, conv_kernel 4)도 일치 [S13]

48층 합계(계산):

| 저장 형식 | 시퀀스당 | 5시퀀스 |
|---|---|---|
| llama.cpp (전부 F32) | 156,893,184 B = **149.6 MiB** | 0.73 GiB |
| SGLang fp32 (SSM F32, conv BF16) | 153.9 MB = 146.8 MiB | 0.72 GiB |
| vLLM 기본 / SGLang bf16 | 78.4 MB = **74.8 MiB** | 0.37 GiB |

SGLang 쿡북의 "슬롯당 fp32 153.9 MB, bf16 78.4 MB"와 정확히 같다 [S6]. vLLM 기본은 `mamba_cache_dtype="auto"`(모델 dtype), `mamba_ssm_cache_dtype="auto"`(앞의 값을 따름)다 [S8].

주의:
- speculative decoding을 켜면 되돌리기용 상태가 더 필요하다. vLLM 코드는 conv 길이에 draft 토큰 수를 더하고, 상태 블록을 여러 개 참조한다 [S8]. 실제 증가량은 미확인(추정: 요청당 상태의 몇 배).
- llama.cpp는 하이브리드 모델용 context checkpoint를 슬롯당 기본 32개까지 만들고, `--cache-ram` 기본은 8,192 MiB다 [S15]. checkpoint 하나가 상태 약 150 MiB를 담는다면 5슬롯 상한은 약 23 GiB(계산, 상한)로 WSL 16GB를 넘는다. `--ctx-checkpoints`와 `--cache-ram`을 줄여야 한다. 실제로 WSL2 OOM 때문에 `CACHE_RAM=0`을 쓴 보고가 있다 [S22].

### 3(d) 합계: KV + 상태

토큰 수: 1×16k = 16,384 / 5×16.4k = 81,920 / 5×16.4k 앞부분 완전 공유 = 15,360 + 5×1,024 = 20,480

llama.cpp (상태 F32), GiB, 계산:

| 시나리오 | KV f16 | KV q8_0 | KV q4_0 | (상태분) |
|---|---|---|---|---|
| 1×16k | 1.15 | 0.68 | 0.43 | 0.15 |
| **5×16.4k 독립** | **5.73** | **3.39** | **2.14** | 0.73 |
| 5×16.4k 공유 prefix | 1.98 | 1.40 | 1.08 | 0.73 |

vLLM/SGLang (상태 bf16), GiB, 계산:

| 시나리오 | KV bf16 | KV fp8 |
|---|---|---|
| 1×16k | 1.07 | 0.57 |
| 5×16.4k 독립 | 5.37 | 2.87 |
| 5×16.4k 공유 prefix | 1.62 | 0.99 |

"공유 prefix" 행은 KV가 실제로 한 벌만 저장된다는 가정이다. 상태는 5벌로 계산했다. 이 하이브리드 모델에서 각 엔진의 prefix 공유가 이대로 동작하는지는 실행 확인이 필요하다(추정).

### 16 GB에 들어가는가

예산(추정):
- 데스크톱 제외 가용 = 16,311 − 570 = 15,741 MiB = **15.37 GiB**
- llama.cpp의 CUDA context, compute buffer, 여유 약 1.0 GiB → **가중치+KV+상태 한도 약 14.4 GiB**
- 참고 실측: 같은 카드에서 IQ4_XS + 64K q4_0 KV 1슬롯이 15,769 MiB [S22]. 위 방식의 모델분 약 14,460 MiB를 빼면 나머지가 약 1.3 GiB(데스크톱 포함 여부 불명)라 가정과 크게 어긋나지 않는다.

llama.cpp, GPU 총량 GiB (계산). O = 13.7 이하, △ = 13.7~14.4(빠듯), X = 14.4 초과

| GPU 가중치 | 1×16k q8 | 공유 q8 | 공유 f16 | 5독립 q4 | **5독립 q8** | 5독립 f16 |
|---|---|---|---|---|---|---|
| IQ3_XXS 9.0 | 9.7 O | 10.4 O | 11.0 O | 11.2 O | **12.4 O** | 14.8 X |
| IQ3_S 10.6 | 11.3 O | 12.0 O | 12.6 O | 12.7 O | **14.0 △** | 16.3 X |
| UD-Q3_K_XL 11.7 | 12.4 O | 13.1 O | 13.7 △ | 13.9 △ | **15.1 X** | 17.5 X |
| UD-IQ4_XS 12.85 | 13.5 O | 14.2 △ | 14.8 X | 15.0 X | **16.2 X** | 18.6 X |
| UD-Q4_K_S 13.8 | 14.5 X | 15.2 X | 15.8 X | 15.9 X | **17.2 X** | 19.5 X |

vLLM/SGLang (overhead가 더 커서 한도는 약 13.9 GiB 이하로 추정):

| 가중치 | 판정 |
|---|---|
| BF16, FP8 | X (가중치만 27 GiB 이상) |
| 공개 4-bit safetensors (18.1 GiB 이상, 비전 0.86 GiB를 빼도 17 GiB 이상) | X |
| 3-bit safetensors | 이번 조사에서 찾지 못함 |

참고로 vLLM recipe는 32GB RTX 5090에서도 NVFP4가 `--enforce-eager` 없이는 기동 중 OOM이라고 보고한다 [S5].

**결론**
- 들어감: IQ3급 + q8_0 KV로 5×16.4k 독립. IQ3_XXS는 여유 약 2 GiB, IQ3_S는 약 0.4 GiB.
- 조건부: Q3_K_XL급은 q4_0 KV일 때만 5독립 가능(빠듯). 공유 prefix가 보장되면 3.5-bit + q8_0 가능.
- 안 들어감: 4-bit 이상 5독립, f16 KV 5독립, 모든 FP8/BF16, 공개 4-bit safetensors(vLLM/SGLang).
- 안 들어가는 조합을 CPU offload로 돌리면 싱글 채널 DDR5라 속도 손해가 클 것이다(추정).

시작점 제안(**실행하지 않은 추정 명령**):

```shell
llama-server -m Qwen3.8-27B-GSQ-RCO-IQ3_S.gguf -ngl 99 -c 81920 -np 5 --kv-unified \
  -ctk q8_0 -ctv q8_0 --no-mmproj --jinja --chat-template-file <수정한 템플릿> \
  --ctx-checkpoints 4 --cache-ram 1024
```

`-c 81920 -np 5`는 슬롯당 16,384로 D01 p95에 딱 맞아 여유가 없다. 실측 후 조정해야 한다.

---

## 4. 주의할 점

### 4.1 Chat template과 tool calling (공식 템플릿 원문 확인 [S3])

| 문제 | 근거 | 영향 |
|---|---|---|
| system 메시지가 첫 번째가 아니면 `System message must be at the beginning.` 예외 | 템플릿 [S3], HF 토론 #148 [S18], llama.cpp #27367 [S19] | Claude Code 등이 대화 중간에 system을 넣으면 요청 실패(llama-server HTTP 500). #27367은 비활성으로 자동 종료, 근본 해결 아님 |
| llama.cpp 자동 tool parser 생성이 템플릿 예외 때문에 실패 | llama.cpp #27107 (build 10435, 보고자가 템플릿 수정으로 우회 후 종료) [S20] | Claude Code 연결 불가 사례. 현재 빌드에서 재현되는지는 미확인 |
| `reasoning_effort`가 xhigh/medium/low 외의 값이면 예외 | 템플릿 [S3] | 클라이언트가 `high`를 보내면 실패할 수 있음(opencode가 실제로 보내는지는 미확인) |
| role은 system/user/assistant/tool만 허용 | 템플릿 [S3] | `developer` role은 서버가 변환해야 하며, system으로 바꾸면 첫 번째 문제에 걸릴 수 있음 |
| user 질의가 하나도 없으면 `No user query found in messages.` 예외 | 템플릿 [S3] | 비정형 요청 실패 |
| 과거 tool call의 `arguments`가 JSON 문자열이면 TypeError | 템플릿 [S3], QwenLM/Qwen3 #1894 (open, maintainer 응답 없음) [S17] | 서버가 dict로 파싱해 템플릿에 넘기는지 확인 필요 |
| thinking off + 긴 프롬프트에서 tool call 대신 평문 응답 | QwenLM/Qwen3.8 #236 (SGLang, FP8과 BF16 모두. maintainer 응답 없이 "not planned" 종료) [S16] | 지연을 줄이려고 thinking을 끄면 걸릴 수 있음. 원인 미확정 |

서버를 올린 뒤 위 항목을 API 수준에서 하나씩 확인해야 한다.

### 4.2 사고 길이

기본 effort가 xhigh이고, 과도하게 길게 생각해 컨텍스트를 소진한다는 사용자 보고가 있다. `reasoning_effort`는 강제 상한이 아니라 지시문 수준이라는 지적도 있다(템플릿에서 system 프롬프트에 문장을 넣는 방식임은 확인). maintainer 답변은 없다. [S3][S24]

### 4.3 긴 컨텍스트

- 기본 262,144, YaRN으로 1,000,000까지. 정적 YaRN은 짧은 입력 성능에 영향을 줄 수 있으므로 필요할 때만 켜라고 공식 카드가 안내한다. [S1]
- D01 범위(16k)에서는 YaRN이 필요 없다.
- 3-bit 양자화에서의 긴 컨텍스트 품질과 tool call 정확도는 신뢰할 만한 비교 자료를 확인하지 못했다.

### 4.4 같은 카드의 커뮤니티 실측 (단일 요청, 5동시 자료 아님)

| 구성 | 결과 | 출처 |
|---|---|---|
| UD-IQ4_XS, 64K, q4_0 KV, 1슬롯, llama.cpp | VRAM 15,769 MiB, 디코드 약 24.9 tok/s, 5,000토큰 prefill 888 tok/s | [S22] |
| IQ3_S/IQ4_XS + MTP, llama.cpp 포크(KV 일부를 RAM에) | VRAM 15.5~15.6 GB, 디코드 29~35 tok/s, 첫 prefill 437~466 tok/s | [S21] |

---

## 확인하지 못한 것

- 우리 장비에서의 실제 기동과 VRAM. compute buffer 크기(특히 5슬롯)는 가정값이다.
- 5동시 처리량, TTFT, 스트림당 tok/s. 핵심 결론 5번은 커뮤니티 단일 요청 수치로 한 계산이다.
- 3-bit 양자화(ISTA, byteshape, Unsloth)의 품질. 제3자 양자화이며 우리 llama.cpp 빌드와의 호환성도 미확인.
- vLLM/SGLang이 이 모델의 GGUF를 읽을 수 있는지, ExLlamaV3 같은 다른 엔진의 3-bit 지원.
- vLLM v0.35.0에 GDN speculative 수정이 포함됐는지.
- MTP를 켰을 때 5동시에서의 추가 메모리 실제값.
- llama.cpp에서 슬롯 간 prefix 공유가 이 하이브리드 모델에 어떻게 적용되는지.
- llama.cpp checkpoint의 실제 RAM 사용량.
- 4.1의 문제들이 현재 최신 빌드에서 그대로인지(템플릿 원문은 현재 버전을 확인).
- Qwen 공식 블로그는 열지 않았다(모델 카드와 GitHub README로 확인).

---

## 출처 (모두 2026-12-11에 열람)

- [S1] 모델 카드: https://huggingface.co/Qwen/Qwen3.8-27B/raw/main/README.md
- [S2] HF API: https://huggingface.co/api/models/Qwen/Qwen3.8-27B
- [S3] 설정과 템플릿: https://huggingface.co/Qwen/Qwen3.8-27B/raw/main/config.json , https://huggingface.co/Qwen/Qwen3.8-27B/raw/main/chat_template.jinja , https://huggingface.co/Qwen/Qwen3.8-27B/raw/main/generation_config.json
- [S4] vLLM recipe 페이지: https://recipes.vllm.ai/Qwen/Qwen3.8-27B
- [S5] vLLM recipe 원본: https://raw.githubusercontent.com/vllm-project/recipes/main/models/Qwen/Qwen3.8-27B.yaml
- [S6] SGLang 쿡북: https://docs.sglang.io/cookbook/autoregressive/Qwen/Qwen3.8-27B
- [S7] transformers: https://raw.githubusercontent.com/huggingface/transformers/main/src/transformers/models/qwen3_5/modeling_qwen3_5.py
- [S8] vLLM: https://raw.githubusercontent.com/vllm-project/vllm/main/vllm/model_executor/layers/mamba/mamba_utils.py , https://raw.githubusercontent.com/vllm-project/vllm/main/vllm/model_executor/models/qwen3_5.py , https://raw.githubusercontent.com/vllm-project/vllm/main/vllm/config/cache.py
- [S9] llama.cpp: https://raw.githubusercontent.com/ggml-org/llama.cpp/master/src/llama-model.cpp , https://raw.githubusercontent.com/ggml-org/llama.cpp/master/src/llama-memory-recurrent.cpp
- [S10] llama.cpp: https://raw.githubusercontent.com/ggml-org/llama.cpp/master/src/llama-hparams.cpp , https://raw.githubusercontent.com/ggml-org/llama.cpp/master/src/models/qwen35.cpp
- [S11] Qwen GitHub README: https://raw.githubusercontent.com/QwenLM/Qwen3.8/main/README.md
- [S12] safetensors index와 헤더(HTTP Range로 헤더만): https://huggingface.co/Qwen/Qwen3.8-27B/raw/main/model.safetensors.index.json , https://huggingface.co/Qwen/Qwen3.8-27B-FP8/raw/main/model.safetensors.index.json
- [S13] 파일 크기(HF tree API, `https://huggingface.co/api/models/<repo>/tree/main?recursive=true`)와 GGUF 헤더: https://huggingface.co/unsloth/Qwen3.8-27B-GGUF , https://huggingface.co/ggml-org/Qwen3.8-27B-GGUF , https://huggingface.co/bartowski/Qwen3.8-27B-GGUF , https://huggingface.co/ISTA-DASLab/Qwen3.8-27B-GSQ-RCO-GGUF , https://huggingface.co/byteshape/Qwen3.8-27B-GGUF , https://huggingface.co/Qwen/Qwen3.8-27B-FP8 , https://huggingface.co/RedHatAI/Qwen3.8-27B-INT4 , https://huggingface.co/cyankiwi/Qwen3.8-27B-AWQ-INT4 , https://huggingface.co/bernhardbrieger/Qwen3.8-27B-GPTQ-Int4 , https://huggingface.co/unsloth/Qwen3.8-27B-NVFP4 , https://huggingface.co/Inferact/Qwen3.8-27B-NVFP4 , https://huggingface.co/RadixArk/Qwen3.8-27B-NVFP4 , https://huggingface.co/nvidia/Qwen3.8-27B-NVFP4
- [S14] llama.cpp speculative 문서: https://raw.githubusercontent.com/ggml-org/llama.cpp/master/docs/speculative.md
- [S15] llama-server 문서: https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/server/README.md
- [S16] https://github.com/QwenLM/Qwen3.8/issues/236
- [S17] https://github.com/QwenLM/Qwen3/issues/1894
- [S18] https://huggingface.co/Qwen/Qwen3.8-27B/discussions/148
- [S19] https://github.com/ggml-org/llama.cpp/issues/27367
- [S20] https://github.com/ggml-org/llama.cpp/issues/27107
- [S21] https://github.com/ggml-org/llama.cpp/discussions/28894
- [S22] https://www.paulsprogrammingnotes.com/2026/08/running-qwen-3-8-27b-16gb.html
- [S23] Unsloth 문서: https://unsloth.ai/docs/models/qwen3.8
- [S24] https://huggingface.co/Qwen/Qwen3.8-27B/discussions/136
- [S25] GitHub API: https://api.github.com/repos/vllm-project/vllm/pulls/51812 , https://api.github.com/repos/vllm-project/vllm/pulls/51674 , https://api.github.com/repos/vllm-project/vllm/releases , https://api.github.com/repos/ggml-org/llama.cpp/releases

가중치 파일은 저장하지 않았다. safetensors와 GGUF는 텐서 목록이 담긴 헤더만 HTTP Range 요청으로 읽었다(GGUF는 512 KiB 단위로 읽어 헤더 직후 일부 바이트가 함께 전송됐을 수 있다).
