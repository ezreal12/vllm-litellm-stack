# 02. Qwen3.8-27B 양자화본: 실존 저장소, 크기, 품질 손실

- 조사일: 2026-12-11. 크기와 다운로드 수는 이날 Hugging Face API 값이다.
- 표기: **계산** = 이 보고서의 산술. **추정** = 확인하지 않은 판단. **차트 판독** = 이미지 그래프에서 읽은 근사값(±0.5 내외).
- 단위: GB = 10^9 byte, MiB/GiB = 2진 단위.
- 가중치는 내려받지 않았고 docker도 실행하지 않았다. 아래 적합성 판정은 실측이 아니다.

## 핵심 결론

1. **16GB에 전부 올라가는 선택지는 사실상 GGUF 3-bit 대역(파일 약 9~13GB)이다.** AWQ, GPTQ, compressed-tensors INT4, NVFP4, bnb-4bit는 모두 17.4~26.4GB라 가중치만으로 GPU를 넘는다. 공식 FP8은 30.87GB다. ([HF API](https://huggingface.co/api/models/Qwen/Qwen3.8-27B-FP8/tree/main?recursive=true), 2.3절)
2. **D01(5 x 16,384 토큰)을 GPU에 모두 올리려면 KV를 q8로 두고 가중치 파일을 약 12GB 이하로 해야 한다(계산).** f16 KV면 상한이 약 9.8GB로 내려간다. 3.84bpw(13.1GB) 이상은 5동시에서 들어가지 않는다.
3. **목표 1(일단 실행) 권장**: `byteshape/Qwen3.8-27B-GGUF`의 IQ4_XS-3.84bpw(13.08GB), 대체는 `unsloth/Qwen3.8-27B-GGUF`의 UD-IQ3_S(12.04GB).
4. **목표 2(5동시) 권장**: ByteShape IQ3_S-3.23bpw(11.04GB) + q8 KV + vision 제외. 계산상 여유 약 1.0GiB. 대체는 Unsloth UD-IQ3_XXS(10.93GB).
5. **품질**: 3.2~3.8bpw는 BF16에 가깝다. 약 3bpw 이하에서는 에이전트 코딩 점수가 눈에 띄게 떨어지고(UD-Q2_K_XL의 DeepSWE 40.4 → 29.2, ISTA IQ3_XXS 25.7), 1-bit는 붕괴한다. 다만 3-bit 대역 수치는 대부분 **각 양자화 배포자의 자체 평가**다. 툴 콜만 따로 본 GGUF 3-bit 평가는 찾지 못했다.
6. **양자화와 별개인 위험 2건**: (a) 원본 chat template이 Claude Code 대화를 400으로 거부한 사례가 있다([llama.cpp #27107](https://github.com/ggml-org/llama.cpp/issues/27107)). (b) llama.cpp에서 DFlash/MTP 추측 디코딩 + 병렬 슬롯은 중단(abort) 보고가 있다([#31656](https://github.com/ggml-org/llama.cpp/issues/31656), 미종결).
7. **D01의 TTFT 25초는 이 조사로 보장할 수 없다.** 5개가 캐시 없이 동시에 오면 76,800 토큰 / 25초 = 약 3,070 tok/s의 prefill이 필요하다(계산). 5060 Ti 단일 카드에서 이를 뒷받침하는 수치는 찾지 못했다. 실측이 먼저 필요하다.

## 1. 전제: VRAM 예산

### 1.1 모델 구조에서 나오는 값

공식 [config.json](https://huggingface.co/Qwen/Qwen3.8-27B/raw/main/config.json): 64층 = full attention 16 + linear(Gated DeltaNet) 48, KV head 4, head_dim 256, linear value head 48 x 128, key head 16 x 128, state dtype float32.

| 항목 | 값 | 근거 |
|---|---|---|
| KV f16, 토큰당 | 64 KiB (계산: 16층 x 4 head x 256 x K,V x 2B) | 커뮤니티 실측 64.69 KiB ([토론 #87](https://huggingface.co/unsloth/Qwen3.8-27B-GGUF/discussions/87)) |
| KV q8_0, 토큰당 | 실측 38.26 KiB (이론 34 KiB) | [토론 #87](https://huggingface.co/unsloth/Qwen3.8-27B-GGUF/discussions/87) |
| DeltaNet 순환 상태, 시퀀스당 | 약 150 MiB (계산: 48층 x 48x128x128 float32 + conv 상태) | 문맥 길이와 무관, 슬롯 수에 비례 |
| 런타임 고정 오버헤드 | 약 560 MiB (계산: #87의 절편 - 파일 크기, 534~589 MiB) | 단일 출처, 1슬롯 llama.cpp |
| vision(mmproj) GPU 적재 시 | +1,136 MiB | [토론 #87](https://huggingface.co/unsloth/Qwen3.8-27B-GGUF/discussions/87) |
| 내장 MTP 사용 시 | +668 MiB, KV 기울기 38.26 → 42.47 KiB | 같은 글 |

### 1.2 가중치에 쓸 수 있는 크기 (계산)

가용 = 16,311 - 570(Windows 데스크톱) = **15,741 MiB**.

| 시나리오 | 가중치 외 사용량 | 가중치 파일 상한 |
|---|---:|---:|
| 1 x 16,384, q8 KV | 1,172 MiB | 14,569 MiB (15.3 GB) |
| **5 x 16,384, q8 KV** | 4,221 MiB | **11,520 MiB (12.1 GB)** |
| 5 x 16,384, f16 KV | 6,335 MiB | 9,406 MiB (9.9 GB) |

16,384 = D01의 프롬프트 p95 15,360 + 출력 p95 1,024. 추측 디코딩과 mmproj는 제외했다. 5슬롯의 compute buffer 증가분은 반영하지 못했으므로(추정) 여유가 300 MiB 미만인 조합은 "안 들어간다"고 보는 편이 안전하다.

## 2. 실존하는 양자화 저장소

HF에서 "Qwen3.8-27B" 검색 결과는 상위 100개만 봐도 파생본이 대부분이다([검색 API](https://huggingface.co/api/models?search=Qwen3.8-27B&limit=100&sort=downloads&direction=-1)). 아래는 원본 가중치 기반의 주요 저장소다(uncensored/merge 파생 제외). 크기는 `https://huggingface.co/api/models/<repo>/tree/main?recursive=true`의 파일 합계다.

**다운로드 수는 신뢰 신호로 약하다.** 좋아요가 0~3인데 다운로드가 20만 회 안팎인 복제 저장소가 검색 상위에 여럿 있다. 배포자(조직)와 좋아요를 같이 봐야 한다.

### 2.1 GGUF (엔진: llama.cpp 계열)

| 저장소 | 배포자 성격 | 다운로드 / 좋아요 | 주요 파일 (GB) |
|---|---|---|---|
| [unsloth/Qwen3.8-27B-GGUF](https://huggingface.co/unsloth/Qwen3.8-27B-GGUF) | Unsloth (회사) | 9,149,366 / 6,206 | UD-IQ1_S 6.19, UD-IQ2_XXS 7.21, UD-IQ2_XS 7.63, UD-IQ2_S 8.42, UD-Q2_K_XL 9.95, **UD-IQ3_XXS 10.93**, **UD-IQ3_S 12.04**, UD-Q3_K_XL 13.15, UD-IQ4_XS 14.35, UD-Q4_K_S 15.36, Q4_0 16.06, UD-Q4_K_M 16.56, UD-Q4_K_XL 17.66, UD-Q5_K_M 19.87, UD-Q6_K 21.98, Q8_0 29.05, mmproj 0.93 |
| [byteshape/Qwen3.8-27B-GGUF](https://huggingface.co/byteshape/Qwen3.8-27B-GGUF) | ByteShape (회사) | 2,553,086 / 218 | IQ2_XXS-2.56bpw 8.84, IQ3_XXS-2.88bpw 9.92, IQ3_XS-3.01bpw 10.35, **IQ3_S-3.23bpw 11.04**, **IQ4_XS-3.84bpw 13.08**, mmproj 0.93. MTP head 내장(250MB 미만, 미사용 시 GPU 미적재) |
| [ISTA-DASLab/Qwen3.8-27B-GSQ-RCO-GGUF](https://huggingface.co/ISTA-DASLab/Qwen3.8-27B-GSQ-RCO-GGUF) | ISTA 연구실 (학계) | 1,284,805 / 2,608 | IQ2_XS 8.42, IQ2_S 9.26, IQ3_XXS 10.09, IQ3_S 11.77, 각 `-mtp`판 +0.35 |
| [ggml-org/Qwen3.8-27B-GGUF](https://huggingface.co/ggml-org/Qwen3.8-27B-GGUF) | llama.cpp 공식 조직 | 1,214,334 / 162 | Q4_K_M 19.40, NVFP4 18.97, Q8_0 28.60, BF16 53.81 (3-bit 없음) |
| [lmstudio-community/Qwen3.8-27B-GGUF](https://huggingface.co/lmstudio-community/Qwen3.8-27B-GGUF) | LM Studio | 805,178 / 100 | Q4_K_M 16.81, Q6_K 22.43, Q8_0 29.05 |
| [bartowski/Qwen3.8-27B-GGUF](https://huggingface.co/bartowski/Qwen3.8-27B-GGUF) | bartowski (개인, 다수 모델 배포자) | 323,004 / 249 | IQ2_XXS 8.88, IQ2_M 10.52, Q2_K 10.82, IQ3_XXS 12.32, Q3_K_S 12.74, IQ3_XS 12.80, Q3_K_M 13.40, Q3_K_L 14.12, IQ3_M 14.86, IQ4_XS 15.48, Q4_0 16.35, Q4_K_M 17.44, Q6_K 23.86, Q8_0 29.12 |
| [nari-labs/Qwen3.8-27B-NariQ-GGUF](https://huggingface.co/nari-labs/Qwen3.8-27B-NariQ-GGUF) | Nari Labs | 71,328 / 260 | 2.0bpw 6.75, 2.5bpw 8.44, 3.0bpw 10.12. **전용 llama.cpp fork 필수** |

주의:
- 같은 "IQ3_XXS", "IQ4_XS" 이름이라도 배포자마다 실제 bpw와 크기가 다르다. 파일 크기로 비교해야 한다.
- Unsloth 파일은 같은 이름으로 여러 번 교체됐다(v2 → v3 → 11월 v3.1). 예전 글의 "UD-IQ4_XS 13.27GB"는 현재 14.35GB다. v3.1에서 UD-Q3/IQ3 계열은 갱신되지 않았다([토론 #143](https://huggingface.co/unsloth/Qwen3.8-27B-GGUF/discussions/143), [Unsloth 문서](https://unsloth.ai/docs/models/qwen3.8)). 내려받을 때 revision을 고정해야 한다.
- 추측 디코딩용 draft: [incoai/Qwen3.8-27B-DFlash2-GGUF](https://huggingface.co/incoai/Qwen3.8-27B-DFlash2-GGUF) Q4_K_M 1.14GB.

### 2.2 EXL3 (엔진: ExLlamaV3 + TabbyAPI)

[turboderp/Qwen3.8-27B-exl3](https://huggingface.co/turboderp/Qwen3.8-27B-exl3) (ExLlamaV3 작성자, 3,649 / 221). bpw별 branch다.

| branch | GB |
|---|---:|
| SCP_2.20bpw | 10.46 |
| SC_3.00bpw_H4_V4 | 12.99 |
| SCP_3.00bpw | 13.15 |
| 3.50bpw | 15.34 |
| SCP_4.00bpw | 16.35 |

기타: [GestaltLabs/...-EXL3-11.5GB](https://huggingface.co/GestaltLabs/Qwen3.8-27B-EXL3-11.5GB) 11.47GB, [Mia-AiLab/...-EXL3-3.5bpw](https://huggingface.co/Mia-AiLab/Qwen3.8-27B-EXL3-3.5bpw) 15.34GB. ExLlamaV3는 `Qwen3_5ForConditionalGeneration`, continuous batching, Windows를 지원한다고 적고 있다([repo](https://github.com/turboderp-org/exllamav3)). 보유 엔진이 아니고 순환 상태를 가진 이 모델의 5동시 동작은 확인하지 못했다.

### 2.3 safetensors (엔진: vLLM / SGLang / Transformers)

vLLM의 최소 버전은 0.17.0이다([vLLM recipe](https://recipes.vllm.ai/Qwen/Qwen3.8-27B)). 보유 이미지 중 0.19.1, 0.20.2가 이 조건을 넘는다. 단 아래 각 양자화 형식이 그 버전에서 로드되는지는 확인하지 않았다.

| 저장소 | 형식 | GB | 다운로드 / 좋아요 | 엔진 조건 |
|---|---|---:|---|---|
| [Qwen/Qwen3.8-27B-FP8](https://huggingface.co/Qwen/Qwen3.8-27B-FP8) | FP8 (공식) | 30.87 | 5,397,539 / 984 | vLLM, SGLang, Transformers |
| [cyankiwi/...-AWQ-INT4](https://huggingface.co/cyankiwi/Qwen3.8-27B-AWQ-INT4) | AWQ INT4 | 21.02 | 809,762 / 138 | vLLM |
| [nicosuter/...-AWQ](https://huggingface.co/nicosuter/Qwen3.8-27B-AWQ) | AWQ | 21.55 | 315,800 / 11 | vLLM, SGLang |
| [philbert440/...-W4A16-AWQ](https://huggingface.co/philbert440/Qwen3.8-27B-W4A16-AWQ) | AWQ | 19.55 | 57,263 / 35 | vLLM (추정) |
| [avyukth/...-AWQ-INT4](https://huggingface.co/avyukth/Qwen3.8-27B-AWQ-INT4) | AWQ | 18.57 | 46,446 / 4 | vLLM (추정) |
| [True2456/...-AWQ-5.0bpw](https://huggingface.co/True2456/Qwen3.8-27B-AWQ-5.0bpw) | AWQ 5bpw | 17.35 | 531 / 35 | 확인 안 함 |
| [amd/...-Quark-AWQ-INT4-W4A16](https://huggingface.co/amd/Qwen3.8-27B-Quark-AWQ-INT4-W4A16) | AWQ (Quark) | 19.51 | 1,138 / 25 | 확인 안 함 |
| [RedHatAI/...-INT4](https://huggingface.co/RedHatAI/Qwen3.8-27B-INT4) | llm-compressor W4A16 + FP8 KV | 19.45 | 200,418 / 78 | 검증 vLLM 0.28.0 |
| [dbirks/...-W4A16-AutoRound](https://huggingface.co/dbirks/Qwen3.8-27B-W4A16-AutoRound) | AutoRound INT4 | 19.45 | 8,027 / 47 | vLLM (추정) |
| [bernhardbrieger/...-GPTQ-Int4](https://huggingface.co/bernhardbrieger/Qwen3.8-27B-GPTQ-Int4) | GPTQ | 20.98 | 84,696 / 2 | vLLM (추정) |
| [SergiioB/...-GPTQ-Int4-sym-G128-MTP-BF16](https://huggingface.co/SergiioB/Qwen3.8-27B-GPTQ-Int4-sym-G128-MTP-BF16) | GPTQ | 19.56 | 51,367 / 28 | vLLM (추정) |
| [unsloth/...-NVFP4](https://huggingface.co/unsloth/Qwen3.8-27B-NVFP4) | NVFP4 혼합 | 23.42 | 1,726,164 / 518 | vLLM, Blackwell |
| [nvidia/...-NVFP4](https://huggingface.co/nvidia/Qwen3.8-27B-NVFP4) | NVFP4 | 21.92 | 294,314 / 258 | vLLM |
| [RadixArk/...-NVFP4](https://huggingface.co/RadixArk/Qwen3.8-27B-NVFP4) | NVFP4 | 21.92 | 679,337 / 119 | 확인 안 함 |
| [Inferact/...-NVFP4](https://huggingface.co/Inferact/Qwen3.8-27B-NVFP4) | NVFP4 | 26.38 | 778,060 / 21 | vLLM |
| [gittensor-model-hub/...-NVFP4-RTX5090](https://huggingface.co/gittensor-model-hub/Qwen3.8-27B-NVFP4-RTX5090) | NVFP4 | 17.92 | 365,633 / 175 | 확인 안 함 |
| [RedHatAI/...-MXFP4](https://huggingface.co/RedHatAI/Qwen3.8-27B-MXFP4) | MXFP4 | 19.83 | 2,888 / 9 | vLLM, Blackwell |
| [unsloth/...-unsloth-bnb-4bit](https://huggingface.co/unsloth/Qwen3.8-27B-unsloth-bnb-4bit) | bitsandbytes 4bit | 22.34 | 69,965 / 24 | Transformers 계열 (추정) |
| **16GB 미만** | | | | |
| [ISTA-DASLab/...-3Bit-GSQ](https://huggingface.co/ISTA-DASLab/Qwen3.8-27B-3Bit-GSQ) | 3-bit GSQ | 11.83 (text-only 10.90) | 3,905 / 31 | **vLLM 0.27.1 + 동봉 패치 필요**, MTP 제거됨 |
| [Intel/...-bpw2.8-AutoRound](https://huggingface.co/Intel/Qwen3.8-27B-bpw2.8-AutoRound) | 2/3-bit 혼합 | 14.84 | 865 / 9 | **vLLM 미병합 PR 빌드 필요**. 자체 수치상 MMLU-Pro 0.804 → 0.712 |
| [kaitchup/...-GSQ-INT3-10e](https://huggingface.co/kaitchup/Qwen3.8-27B-GSQ-INT3-10e) | 3-bit | 13.03 | 62 / 0 | 확인 안 함 |

SGLang v0.5.9: Unsloth 문서는 NVFP4의 SGLang 실행에 v0.5.19를 요구한다([문서](https://unsloth.ai/docs/models/qwen3.8)). 보유 버전은 그보다 낮다. v0.5.9가 이 아키텍처를 로드하는지는 확인하지 못했다.

## 3. 16GB 적합성 (전부 GPU 적재)

값은 가용 15,741 MiB에서 남는 MiB(계산, 1절 가정). 음수면 CPU 오프로드가 필요하다. mmproj 제외.

| 파일 | GB | 1x16K q8 | **5x16K q8** | 5x16K f16 | 5동시 판정 |
|---|---:|---:|---:|---:|---|
| ISTA IQ2_XS / UD-IQ2_S | 8.42 | +6,536 | +3,488 | +1,373 | 가능 |
| NariQ 2.5bpw (fork) | 8.44 | +6,517 | +3,468 | +1,354 | 가능 |
| ByteShape IQ2_XXS | 8.84 | +6,135 | +3,086 | +972 | 가능 |
| ISTA IQ2_S | 9.26 | +5,738 | +2,690 | +575 | 가능 |
| ByteShape IQ3_XXS | 9.92 | +5,109 | +2,060 | -54 | q8만 |
| UD-Q2_K_XL | 9.95 | +5,081 | +2,032 | -82 | q8만 |
| ISTA IQ3_XXS | 10.09 | +4,942 | +1,893 | -221 | q8만 |
| NariQ 3.0bpw (fork) | 10.12 | +4,914 | +1,866 | -249 | fork의 q8 KV 지원 미확인 (카드는 BF16 KV만 안내) |
| **ByteShape IQ3_XS** | 10.35 | +4,695 | **+1,647** | -468 | q8만 |
| **UD-IQ3_XXS** | 10.93 | +4,141 | **+1,092** | -1,022 | q8만 |
| **ByteShape IQ3_S** | 11.04 | +4,045 | **+996** | -1,118 | q8만 |
| ISTA IQ3_S | 11.77 | +3,343 | +294 | -1,820 | 빠듯 (실패 가능) |
| UD-IQ3_S | 12.04 | +3,086 | +37 | -2,077 | 사실상 불가 |
| bartowski IQ3_XXS | 12.32 | +2,819 | -229 | -2,344 | 불가 |
| ByteShape IQ4_XS | 13.08 | +2,092 | -957 | -3,071 | 1동시만 |
| UD-Q3_K_XL | 13.15 | +2,031 | -1,017 | -3,132 | 1동시만 |
| UD-IQ4_XS | 14.35 | +881 | -2,168 | -4,282 | 1동시만 |
| bartowski IQ3_M | 14.86 | +397 | -2,652 | -4,766 | 1동시 빠듯 |
| UD-Q4_K_S | 15.36 | -78 | -3,127 | -5,241 | CPU 오프로드 |
| Q4_K_M (UD 16.56 / LM Studio 16.81 / bartowski 17.44 / ggml-org 19.40) | 16.6~19.4 | 음수 | 음수 | 음수 | CPU 오프로드 |
| AWQ / GPTQ / INT4 / NVFP4 / bnb | 17.4~26.4 | 음수 | 음수 | 음수 | 불가 (vision 약 0.9GB를 빼도 KV 자리가 없음, 계산) |
| FP8 | 30.87 | 음수 | 음수 | 음수 | 불가 |

보강 근거:
- 5060 Ti 16GB에서 ISTA IQ3_S + Q8 KV(GPU 36K + 예약 16K)가 피크 15.5GB로 동작했다는 보고가 있다([llama.cpp 토론 #28894](https://github.com/ggml-org/llama.cpp/discussions/28894), 병렬 슬롯 수는 미기재).
- CPU 오프로드 사례: 5060 Ti에서 UD-IQ4_XS + `--n-cpu-ffn 4`가 decode 11~18 tok/s였다([토론 #121](https://huggingface.co/unsloth/Qwen3.8-27B-GGUF/discussions/121)). 전부 GPU에 올린 3-bit의 약 29~33 tok/s(4.2절)와 조건이 달라 직접 비교는 안 되지만, 이 PC(DDR5 단일 DIMM, WSL 16GB)에서 5동시 속도 목표에는 오프로드를 쓰지 않는 것이 맞다(추정).

**vLLM 경로의 ISTA 3Bit-GSQ(계산 + 추정)**: text-only 10.90GB(10,395 MiB) + f16 KV 5,120 + 순환 상태 750 = 16,265 MiB로 런타임 오버헤드 전에 이미 초과한다. FP8 KV면 13,705 MiB + 오버헤드(약 1GiB 추정)로 겨우 들어간다. vLLM이 이 hybrid 모델에서 FP8 KV와 순환 상태를 어떻게 잡는지는 확인하지 못했다.

## 4. 품질 근거

### 4.1 에이전트 코딩: Unsloth의 v3.1 평가 (배포자 자체 평가)

출처: [모델 카드의 차트](https://cdn-uploads.huggingface.co/production/uploads/62ecdc18b72a69615d6bd857/4dsqjPC5agfiUudfeW_df.png) 차트 판독. 128K~256K context. Terminal-Bench/DeepSWE 값은 [NariQ 보고서](https://arxiv.org/html/2611.26157v1)가 같은 차트를 옮긴 표와 일치한다(독립 측정은 아님).

| 양자화 | Terminal-Bench 2.1 | DeepSWE v1.1 | LiveCodeBench v6 |
|---|---:|---:|---:|
| **BF16** | **59.2** | **40.4** | **88.6** |
| UD-Q4_K_XL | 60.2 | 38.5 | 89.9 |
| UD-Q4_K_M | 57.8 | 33.6 | 90.8 |
| UD-IQ4_XS | 55.7 | 36.3 | 89.3 |
| UD-Q3_K_XL | 56.7 | 37.6 | 89.8 |
| UD-IQ3_S | 59.8 | 34.5 | 89.0 |
| UD-IQ3_XXS | 미표시 | 미표시 | 88.9 |
| UD-Q2_K_XL | 53.0 | 29.2 | 88.5 |
| UD-IQ2_S | 44.6 | 21.7 | 84.7 |
| UD-IQ2_XS | 41.0 | 12.8 | 84.5 |
| ISTA IQ3_S | 54.9 | 35.7 | 88.3 |
| ISTA IQ3_XXS | 51.2 | 25.7 | 87.1 |
| ISTA IQ2_S | 42.7 | 24.8 | 83.2 |
| EXL3 3.00bpw | 55.3 | 31.2 | 88.7 |

읽는 법: IQ3_S의 Terminal-Bench가 BF16보다 높고 Q4_K_M의 DeepSWE가 IQ4_XS보다 낮다. 즉 **몇 점 차이는 노이즈**다. 확실한 것은 약 3bpw 이하에서의 하락이다. LiveCodeBench는 2-bit까지 거의 안 떨어지므로 이것만 보고 판단하면 안 된다.

### 4.2 종합 점수(툴 콜 포함)와 5060 Ti 속도: ByteShape (배포자 자체 평가)

[ByteShape 블로그](https://byteshape.com/blogs/Qwen3.8-27B/) (2026-09-14, 09-18 갱신). 점수 = BF16 대비 정규화 평균. 구성: GSM8K, IFEval, MMLU, LiveCodeBench v6, Multi-IF, ACEBench, HumanEval, **BFCL v4(툴 콜)**. 항목별 점수는 공개하지 않았다. 속도는 단일 스트림 decode. 비교 대상 Unsloth 파일은 **v3.1 이전**이다.

| 파일 | bpw | BF16 대비 | 5060 Ti tok/s |
|---|---:|---:|---:|
| ByteShape IQ4_XS | 3.84 | 99.6% | 29.2 |
| ByteShape IQ3_S | 3.23 | 98.7% | 33.1 |
| ByteShape IQ3_XS | 3.01 | 97.3% | 34.5 |
| ByteShape IQ3_XXS | 2.88 | 96.6% | 35.4 |
| ByteShape IQ2_XXS | 2.56 | 93.0% | 38.1 |
| ISTA IQ3_S | 3.50 | 99.4% | 30.7 |
| ISTA IQ3_XXS | 3.00 | 94.4% | 34.0 |
| UD-IQ3_S | 3.47 | 95.6% | 31.0 |
| UD-IQ3_XXS | 3.14 | 93.6% | 32.8 |
| UD-Q2_K_XL | 2.82 | 95.7% | 35.4 |
| bartowski IQ3_XXS | 3.68 | 95.9% | 29.7 |
| bartowski IQ2_XXS | 2.72 | 79.9% | 36.3 |

5060 Ti에서 MTP는 1.33~1.57배, DFlash2는 1.48~1.61배였다(단일 스트림). 5동시에서의 이득은 측정되지 않았다.

### 4.3 제3자 평가

- **Quesma** ([글](https://quesma.com/blog/qwen38-27b-quantizations-benchmarked/), 2026-08-26, Unsloth의 교체 전 파일): Q4_K_M은 Terminal-Bench 2.1에서 BF16과 같은 수준. UD-Q2_K_XL은 눈에 띄는 하락이 있고, 같은 과제를 푸는 데 토큰을 약 25% 더 썼다. 1-bit는 GPQA가 찍기 수준 이하이며 예산을 다 쓰고 빈 답을 내는 경우가 많았다. 3-bit는 시험하지 않았다.
- **imec aistack** ([글](https://aistack.imec-int.com/blog/quantization), 2026-10, vLLM 0.29.0):

| 형식 | SWE-Bench-Pro (64) | DeepSWE (110) |
|---|---:|---:|
| BF16 | 33 ± 0.7 | 43 ± 0.7 |
| FP8 | 30 ± 0.7 | 43 ± 2.1 |
| AWQ INT4 (cyankiwi) | 32 ± 2.6 | 39 ± 0.7 |
| NVFP4 (nvidia, 1회, 다른 GPU) | 31 | 51 |

  INT4는 BF16과 큰 차이가 없다. FP8 KV를 함께 쓰면 DeepSWE가 43 → 41로 소폭 낮아졌다.

### 4.4 INT4 계열과 툴 콜

- [nicosuter AWQ 카드](https://huggingface.co/nicosuter/Qwen3.8-27B-AWQ) (자체 평가, 비교 기준은 FP8): BFCL 3,486문항에서 FP8 81.27 vs AWQ 81.33, 양쪽 모두 형식이 깨진 툴 콜 0건. LiveCodeBench v6 87.7 vs 89.1.
- [RedHatAI INT4 카드](https://huggingface.co/RedHatAI/Qwen3.8-27B-INT4) (자체 평가): BF16 대비 IFEval 99.7%, MMLU-Pro 98.8%, AIME 98.7%, GPQA 98.5%. 코딩·툴 콜 항목은 없다.
- 단, INT4는 16GB에 들어가지 않으므로 참고치다.

### 4.5 NariQ (유망하지만 지금은 실험용)

[모델 카드](https://huggingface.co/nari-labs/Qwen3.8-27B-NariQ-GGUF) 자체 평가(Claude Code CLI 구동): Terminal-Bench BF16 62.6 / 3bpw 63.8 / 2.5bpw 60.2, DeepSWE 39.8 / 41.0 / 41.9. 사실이면 크기 대비 가장 좋다. 그러나 전용 fork 필수, **GeForce 카드 미시험**, MTP 없음, KV는 BF16 그대로, 독립 재현을 찾지 못했다.

### 4.6 KV cache 양자화

[토론 #89](https://huggingface.co/unsloth/Qwen3.8-27B-GGUF/discussions/89) (개인 실험, context 4096): f16 대비 KL divergence가 q8_0 약 0.001~0.006, q4_0 약 0.0045~0.010. q8_0의 영향은 작아 보인다. 긴 context에서의 안전성은 이 실험으로 알 수 없다. q4_0은 권장하지 않는다(추정).

## 5. 알려진 문제

| 문제 | 상태 | 대응 |
|---|---|---|
| 원본 chat template의 `raise_exception` 때문에 Claude Code 요청이 400 | [#27107](https://github.com/ggml-org/llama.cpp/issues/27107): llama.cpp 수정 없이 우회로 종료 | 수정한 template을 `--chat-template-file`로 지정하거나 `/v1/messages` 사용. opencode·Claude Code 요청 형식으로 먼저 시험 |
| 긴 thinking 루프 | [Qwen 토론 #178](https://huggingface.co/Qwen/Qwen3.8-27B/discussions/178): **BF16에서도** 발생. 양자화만의 문제가 아님 | top_k=20 등 공식 sampling, thinking 예산 상한. 출력 p95 1,024에서는 thinking 설정을 반드시 정해야 함(추정) |
| "uniform GGUF가 deep thinking을 망가뜨린다" (Q4_K_XL, Q6_K_XL) | [토론 #135](https://huggingface.co/unsloth/Qwen3.8-27B-GGUF/discussions/135): Unsloth가 재현 실패(BF16 16/16, Q4_K_XL 8/8 완료). 미해결 논쟁 | 확정 버그로 취급하지 않음 |
| 구버전 llama.cpp CUDA에서 DeltaNet 출력 깨짐 | [토론 #27164](https://github.com/ggml-org/llama.cpp/discussions/27164): 약 b10450에서 해결 | 최신 빌드 사용. DFlash2는 b10658 이상 ([ByteShape 카드](https://huggingface.co/byteshape/Qwen3.8-27B-GGUF)) |
| DFlash2/MTP + 병렬 슬롯에서 abort | [#31656](https://github.com/ggml-org/llama.cpp/issues/31656): open. 관련 수정 [PR #31669](https://github.com/ggml-org/llama.cpp/pull/31669)는 2026-11-23 병합, 해결 확인은 없음. `--kv-unified` 없이 돌리면 괜찮았다는 보고 | 5동시는 추측 디코딩 없이 먼저 안정화 |
| 약 80K 위치 이후 decode 급락 | [#27623](https://github.com/ggml-org/llama.cpp/issues/27623): open이나 최초 보고자가 측정 오류(prefill 시간 포함)를 인정하고 재현 불가라고 정정 | 확정 버그로 취급하지 않음 |
| q8/q4 KV에서 decode가 f16의 절반 이하 | [#27623의 2026-09-16 댓글](https://github.com/ggml-org/llama.cpp/issues/27623): RTX 2000 Ada 16GB(sm_89)에서 q8 5.9 vs f16 13.3 tok/s. 단일 보고. 5060 Ti에서 Q8 KV로 약 30 tok/s라는 보고(#28894)도 있음 | 5동시 구성은 q8이 필수이므로 첫 실측에서 q8과 f16의 decode 속도를 비교 |
| abliterated 파생본의 툴 콜 반복 | [토론 #28430](https://github.com/ggml-org/llama.cpp/discussions/28430) | 파생본(uncensored/abliterated/merge) 쓰지 않음 |
| DFlash2는 이미지 입력 불가 | [ByteShape 카드](https://huggingface.co/byteshape/Qwen3.8-27B-GGUF) | 텍스트 전용이면 무관 |

**저비트에서 피할 것**: 1-bit 전부, IQ2_XXS/IQ2_XS급(특히 bartowski IQ2_XXS 79.9%). 에이전트 코딩 용도의 하한은 약 3bpw로 잡는 것이 합리적이다(추정).

## 6. 권장

### 목표 1: 일단 실행해서 추론 성공

| | 체크포인트 | 이유 |
|---|---|---|
| **1순위** | `byteshape/Qwen3.8-27B-GGUF` : `Qwen3.8-27B-IQ4_XS-3.84bpw.gguf` (13.08GB) | 1동시에 전부 GPU 적재 가능(16K에서 약 2.0GiB, 32K에서 약 1.4GiB 여유, 계산). BF16 대비 99.6%. 5060 Ti 29 tok/s 측정치 있음. stock llama.cpp |
| 대체 | `unsloth/Qwen3.8-27B-GGUF` : `Qwen3.8-27B-UD-IQ3_S.gguf` (12.04GB) | 가장 많이 쓰이는 배포처라 문제 사례를 찾기 쉬움. Terminal-Bench가 BF16 수준(Unsloth 평가) |

실행 조건: llama.cpp 최신 CUDA 빌드, `-ngl 99`, q8 KV, `--no-mmproj`, 추측 디코딩 끔.

### 목표 2: 5동시를 최대한 빠르게

| | 체크포인트 | 이유 |
|---|---|---|
| **1순위** | ByteShape `Qwen3.8-27B-IQ3_S-3.23bpw.gguf` (11.04GB) | 5x16K q8에서 약 1.0GiB 여유. BF16 대비 98.7%. 같은 품질대에서 UD-IQ3_S, ISTA IQ3_S보다 작고 빠름(33.1 vs 31.0 / 30.7 tok/s) |
| 대체 | Unsloth `Qwen3.8-27B-UD-IQ3_XXS.gguf` (10.93GB) | 다른 배포처. 여유 약 1.1GiB. LiveCodeBench는 BF16 수준이나 ByteShape 종합 점수는 93.6%로 더 낮고, 에이전트 벤치 수치는 없음 |
| 메모리가 모자랄 때 | ByteShape `IQ3_XS-3.01bpw` (10.35GB) | 여유 약 1.6GiB, 97.3% |

시작 설정(추정, 실측 필요): `-np 5 -c 81920`(슬롯당 16,384), q8 KV, `--kv-unified` 미사용, `--no-mmproj`, 추측 디코딩 끔. 1.1GiB급 DFlash2 draft나 vision은 이 여유(약 1.0GiB)에 함께 넣기 어렵다. MTP(+약 1.0GiB, 계산)도 IQ3_S에서는 한계선이다.

2차 실험 후보: (1) vLLM 0.27.1+ + ISTA 3Bit-GSQ(배칭 성능 기대, 이미지 갱신과 패치 필요, VRAM 빠듯), (2) NariQ 2.5bpw(fork), (3) EXL3 3bpw + TabbyAPI.

**채택 전 확인**: ByteShape의 품질 수치는 자체 평가뿐이다. opencode·Claude Code의 실제 툴 콜 요청 몇 건으로 `tool_calls` 형식과 400 오류 여부를 확인한 뒤 고정한다.

## 확인하지 못한 것

- 어떤 파일도 이 PC에서 실행하지 않았다. 3절의 적합성은 모두 계산이다. 특히 5슬롯 compute buffer 크기는 모른다.
- 단일 5060 Ti에서 5동시의 TTFT, ITL, 스트림당 tok/s, prefill 처리량. D01의 TTFT 25초 충족 여부는 미정이다.
- GGUF 3-bit 대역의 **툴 콜 단독** 평가(BFCL 항목별 점수, 형식 오류율). ByteShape 종합 점수에 섞인 값만 있다.
- ByteShape 파일에 대한 제3자 품질 재현. Unsloth v3.1 파일에 대한 제3자 평가(Quesma는 교체 전 파일).
- vLLM 0.19.1/0.20.2, SGLang 0.5.9가 각 safetensors 양자화 형식을 로드하는지. vLLM의 GGUF 로드 경로.
- ExLlamaV3/TabbyAPI에서 이 모델의 5동시 동작과 sm_120 지원.
- ByteShape/Unsloth GGUF에 들어 있는 chat template에 #27107 문제가 이미 고쳐졌는지.
- Qwen3.6-27B / 3.5-27B 자료는 3.8 근거가 있어 사용하지 않았다.
- HF `downloads` 값의 집계 기간(최근 30일로 알고 있으나 확인하지 않음).

## 출처 (이번 조사에서 직접 연 것)

HF API
- https://huggingface.co/api/models?search=Qwen3.8-27B&limit=100&sort=downloads&direction=-1
- `https://huggingface.co/api/models/<repo>` 및 `/tree/main?recursive=true` (2절 표의 각 저장소), EXL3는 `/refs`와 branch별 tree

모델 카드와 설정
- https://huggingface.co/Qwen/Qwen3.8-27B/raw/main/config.json
- https://huggingface.co/Qwen/Qwen3.8-27B-FP8
- https://huggingface.co/unsloth/Qwen3.8-27B-GGUF
- https://huggingface.co/ggml-org/Qwen3.8-27B-GGUF
- https://huggingface.co/byteshape/Qwen3.8-27B-GGUF
- https://huggingface.co/ISTA-DASLab/Qwen3.8-27B-GSQ-RCO-GGUF
- https://huggingface.co/ISTA-DASLab/Qwen3.8-27B-3Bit-GSQ
- https://huggingface.co/RedHatAI/Qwen3.8-27B-INT4
- https://huggingface.co/nicosuter/Qwen3.8-27B-AWQ
- https://huggingface.co/Intel/Qwen3.8-27B-bpw2.8-AutoRound
- https://huggingface.co/turboderp/Qwen3.8-27B-exl3
- https://huggingface.co/nari-labs/Qwen3.8-27B-NariQ-GGUF

벤치마크와 문서
- https://cdn-uploads.huggingface.co/production/uploads/62ecdc18b72a69615d6bd857/4dsqjPC5agfiUudfeW_df.png
- https://unsloth.ai/docs/models/qwen3.8
- https://byteshape.com/blogs/Qwen3.8-27B/
- https://quesma.com/blog/qwen38-27b-quantizations-benchmarked/
- https://aistack.imec-int.com/blog/quantization
- https://arxiv.org/html/2611.26157v1
- https://recipes.vllm.ai/Qwen/Qwen3.8-27B
- https://github.com/turboderp-org/exllamav3

커뮤니티 토론과 이슈
- https://huggingface.co/unsloth/Qwen3.8-27B-GGUF/discussions
- https://huggingface.co/unsloth/Qwen3.8-27B-GGUF/discussions/87
- https://huggingface.co/unsloth/Qwen3.8-27B-GGUF/discussions/89
- https://huggingface.co/unsloth/Qwen3.8-27B-GGUF/discussions/121
- https://huggingface.co/unsloth/Qwen3.8-27B-GGUF/discussions/135
- https://huggingface.co/unsloth/Qwen3.8-27B-GGUF/discussions/143
- https://huggingface.co/Qwen/Qwen3.8-27B/discussions/178
- https://github.com/ggml-org/llama.cpp/discussions/27164
- https://github.com/ggml-org/llama.cpp/discussions/28430
- https://github.com/ggml-org/llama.cpp/discussions/28894
- https://github.com/ggml-org/llama.cpp/issues/27107
- https://github.com/ggml-org/llama.cpp/issues/27623
- https://github.com/ggml-org/llama.cpp/issues/31656
- https://github.com/ggml-org/llama.cpp/pull/31669
