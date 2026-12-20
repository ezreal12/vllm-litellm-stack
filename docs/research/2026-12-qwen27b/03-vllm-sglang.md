# vLLM / SGLang으로 Qwen3.8-27B를 16GB GPU 1장에서 서빙할 수 있는가

- 조사일: 2026-12-11
- 범위: 서빙만 다룬다. docker 실행, 가중치 다운로드는 하지 않았다. **아래 명령은 모두 미검증이다.**
- 표기: `계산` = 공개 수치로 내가 계산한 값. `추정` = 확인하지 못한 판단. `[n]` = 문서 끝 출처 번호.
- 웹 페이지는 요약형 fetch 도구로 읽었다. 인용 문구는 원문과 다를 수 있다.

## 핵심 결론

1. **판정: 아니오.** vLLM/SGLang의 검증된 포맷(BF16, FP8, NVFP4, INT4)으로는 16GB 1장에서 5×16k 동시 서빙이 불가능하다. 가장 작은 INT4 체크포인트는 비전 타워를 빼도 가중치가 약 16.47 GiB(계산)다. 카드 전체 15.93 GiB보다 크다 [6][7][20].
2. **엔진 버전:** vLLM 최소 0.17.0, 최신 v0.35.0이다 [3][4][14][16]. SGLang은 v0.5.19에서 Qwen3.8-27B를 추가했고 최신은 v1.0.0이다 [5][15][17][18]. 로컬 vLLM v0.11.0은 불가하다. vLLM 0.19.1/0.20.2와 SGLang 0.5.9는 아키텍처는 알지만(추정 포함) 가중치가 GPU에 들어가지 않는다.
3. **단일 추론 성공(목표 1)의 유일한 vLLM/SGLang 경로는 CPU 가중치 오프로드다.** 두 엔진 모두 `--cpu-offload-gb`가 있다 [28][29]. 다만 GDN(Gated DeltaNet) 레이어와 WSL2 조합에 버그 이력이 있다. SGLang의 GDN 오프로드 수정은 병합됐고 [31], vLLM의 WSL2용 수정은 아직 열려 있다 [33][34].
4. **오프로드로는 목표 2(5동시, 빠르게)를 달성할 수 없다.** 약 6 GiB를 오프로드하면 forward마다 PCIe 전송만 약 0.5초다(추정). 스트림당 2 tok/s 미만, 출력 1,024토큰에 9분 이상이다(계산).
5. **전부 GPU에 올리는 이론상 경로는 3비트 GGUF(UD-IQ3_XXS 10.18 GiB) + vLLM GGUF 플러그인 하나다** [11][41]. 여유가 약 1 GiB이고, 이 모델·GPU·양자화 조합의 검증 보고를 찾지 못했다. 품질도 미확인이다. SGLang에서는 이 경로를 확인하지 못했다.
6. **MTP는 끄는 것이 맞다.** MTP 가중치(0.48~0.85 GB)에 더해, vLLM은 로드 중에 어휘 크기 테이블 2개(약 4.7 GiB)를 추가로 만드는 문제가 보고됐다 [20][21][22].
7. **D01 요구와 하드웨어가 충돌한다.** 임계를 낮추지 말고 사용자 결정이 필요하다. 선택지는 더 작은 모델, 24~32GB 이상 GPU, 또는 vLLM/SGLang 밖의 런타임(다른 조사 범위)이다.

## 1. 필요한 버전

| 항목 | vLLM | SGLang |
|---|---|---|
| 공식 최소 | 0.17.0+ (recipe) [3][4] | cookbook 측정 기준 v0.5.19 [5]. v0.5.19 릴리스 노트가 Qwen3.8-27B 추가를 명시 [15] |
| 권장 | 최신. recipe의 Docker 태그는 `vllm/vllm-openai:qwen38` [3][4] | 최신. cookbook은 `lmsysorg/sglang:latest` [5] |
| 최신 릴리스 | v0.35.0 (GitHub 12-08, Docker Hub 12-09) [14][16][19] | v1.0.0 (12월 초) [15][17][18] |
| 특정 기능 하한 | DFlash2 추측 디코딩은 0.28.0+ [4] | `/v1/decisions`는 nightly 필요 [5] |
| 기타 | transformers 5.8.0+ [3] | 모델 카드는 버전 하한 없이 "최신 권장" [1] |

### 로컬 이미지 판정

| 로컬 이미지 | 아키텍처 로드 | 비고 |
|---|---|---|
| vLLM v0.11.0 | 불가 | 0.17.0 하한 미달 [3] |
| vLLM v0.19.1 | 가능(추정) | 같은 `qwen3_5` 9B를 이 PC에서 서빙한 로컬 기록이 있다(JOURNAL §12.2, §15). 단 recipe의 transformers 5.8.0+ 충족 여부는 미확인. `--cpu-offload-gb` 기동 assertion 버그가 v0.19.0까지 보고됐고 v0.19.1 포함 여부는 미확인 [36] |
| vLLM v0.20.2 | 가능(추정) | 같은 9B 서빙 기록(JOURNAL §16). 27B 양자화 체크포인트 로드는 미확인 |
| SGLang v0.5.9 | 가능(추정) | v0.5.9에서 Qwen 3.5 지원 추가 [23]. Qwen3.8 검증은 0.5.19부터 [5]. GDN 오프로드 수정(2026-11-09)이 없다 [31] |

"로드 가능"은 코드 지원을 뜻한다. 16GB에 올라간다는 뜻이 아니다. 오프로드를 시험하려면 새 이미지(v0.35.0 또는 SGLang v1.0.0)를 받는 것이 낫다(추정).

## 2. 양자화 포맷

### 2.1 크기와 16GB 적합성

가중치 예산은 **약 11.50 GiB**다(계산, §5). GiB 값은 HF 파일 목록의 바이트 합을 환산했다.

| 체크포인트 | 파일 크기 | vLLM | SGLang | 11.50 GiB 이내 |
|---|---|---|---|---|
| BF16 원본 | 55.56 GB (51.7 GiB) | 지원, 최소 67GB [3] | 지원 [5] | 아니오 |
| 공식 FP8 [6] | 30.87 GB (28.75 GiB) | 지원, 최소 38GB [3] | 지원. RTX 5090 32GB에서도 배치 2 이하 [5] | 아니오 |
| NVFP4 `nvidia/` [9] | 21.92 GB (20.42 GiB) | 지원, 최소 32GB [3] | 지원 [5] | 아니오 |
| NVFP4 `unsloth/` [10] | 23.42 GB (21.81 GiB) | 지원(2×5090 예시) [4] | 미확인 | 아니오 |
| NVFP4 `Inferact/` [12] | 26.38 GB (24.57 GiB) | 5090 1장은 `--enforce-eager` 필수 [3][4] | 미확인 | 아니오 |
| AWQ-INT4 `cyankiwi/` [8] | 21.02 GB (19.58 GiB) | 미확인 | 커뮤니티가 AWQ-INT4를 패치한 v0.5.22로 구동, GPU 상주 약 19.1 GiB (같은 파일인지는 미확인) [25] | 아니오 |
| INT4 W4A16 `RedHatAI/` (compressed-tensors) [7][13] | 본체 18.60 GB (17.33 GiB) + MTP 0.85 GB | 지원, 최소 24GB [3] | 미확인 | 아니오 |
| W4A16 `Merlin` [26] | 약 16 GiB | 전용 엔진, 24GB 카드 대상 | 해당 없음 | 아니오 |
| bitsandbytes NF4 (in-flight) | 약 16 GiB 이상(계산·추정) | 9B는 로컬 성공(JOURNAL §12.2) | 미확인 | 아니오 |
| GGUF Q4_0 / UD-Q4_K_S / UD-IQ4_XS [11] | 14.95 / 14.30 / 13.37 GiB | 플러그인 필요 | `--load-format gguf` 옵션은 있으나 qwen3_5 미확인 [29] | 아니오 |
| GGUF UD-Q3_K_XL [11] | 12.24 GiB | 플러그인 필요 | 미확인 | 아니오 |
| GGUF UD-IQ3_S [11] | 11.21 GiB | 플러그인 필요 | 미확인 | 경계 (여유 0.29 GiB) |
| GGUF UD-IQ3_XXS [11] | 10.18 GiB | 플러그인 필요 | 미확인 | 예 (여유 1.32 GiB) |

INT4가 커지는 이유: `embed_tokens`, `lm_head`, 비전 타워, GDN의 `in_proj_a/b`가 양자화에서 제외된다 [13]. `embed_tokens`와 `lm_head`는 tie되어 있지 않고(vocab 248,320 × hidden 5,120) [2] BF16으로 각 2.54 GB, 합 5.09 GB다(계산). 비전 타워는 약 0.92 GB다(계산: FP8 repo의 `outside.safetensors` 6.01 GB − 두 테이블) [6]. FP8 공식 repo도 같은 모듈을 제외한다 [24].

교차 확인: vLLM 이슈 #53887은 RedHatAI INT4의 타깃 가중치를 17.33 GiB로 보고했고 24 GiB 카드에서 MTP를 켜면 OOM이 났다 [20]. SGLang cookbook은 NVFP4 가중치를 약 16.5GB로 적는다 [5].

### 2.2 알려진 실패 (hybrid + 양자화, RTX 50, WSL2)

| 이슈 | 내용 | 상태 |
|---|---|---|
| auto-round #1496 [43] | Qwen3.5-9B AWQ: `in_proj_ba`의 출력 채널이 group size 128로 나눠지지 않아 첫 요청에서 크래시 (RTX 3090, WSL2/Docker) | 해당 레이어를 ignore에 넣어 우회 |
| vLLM #63630 [44] | Qwen3.5 계열 GPTQ의 `dynamic` 제외 패턴이 모듈 이름 불일치로 무시되어 로드 실패 (v0.30.0) | open |
| SGLang #20774 [37] | Qwen3.5-35B GPTQ-int4 + RTX 5070 Ti 16GB: Mamba conv_states dtype 불일치 (v0.5.9) | 비활동 자동 종료. 수정 미확인. 오프로드 없이도 난다는 댓글 |
| vLLM #53887 [20] | MTP 드래프트가 vocab 테이블을 중복 할당해 24GB에서 OOM | closed 표시. 단 Qwen3.5 쪽 수정 PR #54201은 open [21] |
| vLLM #35432 [38] | RTX 50(sm_120)에서 prebuilt wheel/이미지 "no kernel image" | 2026-05-15 closed. 이 PC에서는 0.19.1/0.20.2가 동작했다(JOURNAL) |
| vLLM #41619 [39] | WSL2 + RTX PRO 6000에서 Qwen3.6 hybrid가 Mamba state 할당 OOM | not planned로 자동 종료. 원인 미확정. 이 PC의 9B는 동작했다 |
| SGLang #47896 [30] | `--cpu-offload-gb`에서 GDN fused projection이 CPU에 남아 크래시 | PR #47899로 2026-11-09 병합 [31] |

sm_120 참고: SGLang은 SM120에서 `--attention-backend flashinfer`를 쓴다 [5][25].

## 3. CPU RAM 오프로드: 가중치와 KV를 구분

| 기능 | 무엇을 내리나 | 추론 중 사용 | 이 모델에 적용 |
|---|---|---|---|
| vLLM `--cpu-offload-gb` (UVA) [28][45] | **가중치** | 예. forward마다 CPU 메모리 접근 | 가능성 있음. 버그 주의 |
| vLLM `--offload-group-size` (prefetch) [28][45] | **가중치**(레이어 그룹) | 예 | qwen3_5 동작 미확인 |
| vLLM sleep mode [46] | 가중치(level 1) | **아니오**. 깨운 뒤에만 추론 | 쓸 수 없음 |
| vLLM KV offloading connector [47] | **KV만** | 예 | 가중치 문제 해결 안 됨 |
| SGLang `--cpu-offload-gb` [29][32] | **가중치** | 예 | 가능성 있음. dense 모델에서 동작 보고 [32] |
| SGLang `--offload-group-size` [29][32] | 가중치 | 예 | dense 모델에서 `TypeError` (v0.5.18 확인, v1.0.0도 같을 가능성) [32]. 쓰지 말 것 |
| SGLang Paged Experts [15][29] | MoE expert 가중치 | 예 | **불가**. Qwen3.8-27B는 dense |
| KTransformers + SGLang (`--kt-*`) [29][48] | MoE expert 가중치 | 예 | **불가**. 같은 이유 |
| SGLang `--ple-offload-embedding` [29] | Qwen4-Exp 전용 임베딩 테이블 | 예 | 불가 |
| SGLang HiCache [15] | prefix/KV 캐시 | 예 | 가중치 아님 |

vLLM 오프로드의 함정:
- V2 model runner에서 `cpu_offload_gb`가 조용히 무시되던 버그 [49]. V2 지원 PR #51413은 2026-08-07 병합 [50].
- WSL2는 pinned memory가 기본으로 꺼져 있고, 이때 Qwen GDN warmup이 크래시한다. PR #64670 open. `VLLM_WSL2_ENABLE_PIN_MEMORY=1`이면 non-UVA 경로를 피한다 [33].
- 같은 non-UVA 경로에서 CUDA graph capture가 실패한다. PR #60299 open. 작성자는 최신 main이 Dynamo 단계에서도 실패한다고 보고했다 [34].

## 4. 동시성 기능

### 4.1 Prefix caching (GDN state)
- **vLLM:** hybrid 모델은 `align` 모드만 지원한다. Mamba checkpoint 위치에 따라 hit rate가 0%까지 떨어지는 문제가 open이다. 최신 main에서 완화됐으나 잔여 손실이 있다 [40]. 로컬에서는 9B + 0.19.1에서 공유 prefix TTFT p95 약 1.3~1.7초, 고유 prefix 약 28.3초로 효과가 확인됐다(JOURNAL G01/G03).
- **SGLang:** radix cache + Mamba checkpoint를 지원한다. 요청당 state slot 수는 `extra_buffer` 5, `extra_buffer_lazy` 4, `no_buffer` 3, radix 비활성 1이다 [5].
- state 1 slot: bf16 78.4 MB, fp32 153.9 MB [5]. 5요청 × 4 slot × 78.4 MB = 1.46 GiB(계산, bf16). radix를 끄면 0.37 GiB.
- SGLang은 `--max-mamba-cache-size`, `--mamba-full-memory-ratio`(기본 0.9, KV를 압박함), `--mamba-ssm-dtype bfloat16`으로 조절한다 [5][29].

### 4.2 MTP 추측 디코딩
- vLLM: `--speculative-config '{"method":"mtp","num_speculative_tokens":3}'` [3][4].
- SGLang: `--speculative-algorithm EAGLE`(=NEXTN) `--speculative-num-steps 3 --speculative-eagle-topk 1 --speculative-num-draft-tokens 4` [5].
- 메모리: MTP 가중치 FP8 repo 0.48 GB [6], INT4 repo 0.85 GB(BF16) [7]. SGLang은 draft용 state slot이 추가된다 [5].
- vLLM v0.35.0 소스는 MTP용 `embed_tokens`와 `lm_head`를 따로 생성한다 [22]. PR #54201(open)은 27B에서 로드 peak 약 4,850 MiB를 줄인다고 보고한다 [21].
- 16GB에서는 끈다.

### 4.3 FP8 KV cache
- vLLM `--kv-cache-dtype fp8`, SGLang `--kv-cache-dtype fp8_e4m3` [3][5][29].
- 토큰당 32.8 KB(fp8) 대 65.5 KB(bf16) [5]. 계산 검증: full-attention 16층 × KV heads 4 × head_dim 256 × 2(K,V) × 1 byte = 32,768 byte [2].

### 4.4 비전 타워 제거
- vLLM `--language-model-only` [3][45]. 5090 1장 32K에서 KV 풀이 91,022 → 135,926 토큰으로 늘었다 [4].
- SGLang `--disable-multimodal` [29].

### 4.5 기타 메모리 플래그
- vLLM: `--gpu-memory-utilization`, `--kv-cache-memory-bytes`, `--max-model-len`, `--max-num-seqs`, `--max-num-batched-tokens`, `--enforce-eager`, `--skip-mm-profiling` [4][45].
- SGLang: `--mem-fraction-static`, `--max-running-requests`, `--max-total-tokens`, `--chunked-prefill-size`(2048 권장, 8192는 decode가 약 600ms씩 멈춤) [5].

## 5. 판정과 산술

### 5.1 전부 GPU: 5×16k (아니오)

모두 `계산`. overhead만 `추정`.

```
GPU 전체                 16,311 MiB = 15.93 GiB
Windows 데스크톱           ~570 MiB
가용                     15,741 MiB = 15.37 GiB

KV (fp8)    32,768 B × 5 × (15,360 + 1,024) = 2.50 GiB   (bf16이면 5.00 GiB)
GDN state   78.4 MB × 5 (bf16, prefix cache 끔)          = 0.37 GiB
CUDA context + activation (추정)                         ≈ 1.0  GiB
비가중치 합                                               ≈ 3.87 GiB
가중치 예산  15.37 − 3.87                                 ≈ 11.50 GiB

INT4 (RedHatAI, 비전·MTP 제외)  18.60 GB − 0.92 GB = 17.68 GB = 16.47 GiB
부족                           16.47 − 11.50      ≈ 4.97 GiB
```

KV와 state를 0으로 해도 가중치(16.47 GiB)가 카드(15.93 GiB)를 넘는다. 동시성이나 컨텍스트를 줄여도 해결되지 않는다.

### 5.2 TTFT에 대한 별도 위험 (추정)
고유 프롬프트 5개는 76,800 토큰이다. TTFT 25초에는 합산 prefill 약 3,100 tok/s 이상이 필요하다(계산). 로컬 9B도 고유 prefix에서 TTFT p95 약 28.3초였다(JOURNAL G03). 27B는 전부 GPU에 올려도 prefix cache hit 없이는 25초를 넘을 가능성이 높다.

### 5.3 오프로드 시 속도
- 메모리: 6 GiB를 내리면 GPU 가중치 10.47 + 3.87 = 14.34 GiB로 5×16k가 계산상 들어간다(계산, 오프로드 단위가 정확히 동작한다는 가정).
- 속도: 6 GiB(6.4 GB) ÷ PCIe 실효 약 12 GB/s(추정) ≈ 0.54초/forward. decode 5스트림 합 약 9 tok/s 이하, 스트림당 약 1.8 tok/s 이하, 1,024토큰에 9분 이상.
- 참고: RTX 5090에서 58GB를 오프로드한 SGLang 사례는 약 0.95~0.98 tok/s였다 [30].

## 6. 후보 실행 명령 (모두 미검증)

HF 캐시 볼륨 이름은 예시다. 포트는 기존 스택과 겹치지 않게 바꾼다. WSL 메모리 16GB에서 약 19.5 GB 체크포인트 로드 + pinned 6~7 GiB가 가능한지 확인이 필요하다.

### A. SGLang v1.0.0 + INT4 + 오프로드 (목표 1용, 1순위로 시도)
1순위 이유: GDN 오프로드 수정이 병합됐다 [31](v1.0.0 포함은 날짜 기준 추정). RedHatAI INT4의 SGLang 로드는 확인하지 못했다. v1.0.0은 일부 플래그를 거부·삭제했으므로 [15] 기동 오류를 먼저 본다.

```bash
# 미검증
docker run --rm --gpus all --shm-size 8g -p 127.0.0.1:30000:30000 \
  -v hf-cache:/root/.cache/huggingface \
  lmsysorg/sglang:v1.0.0 \
  sglang serve --model-path RedHatAI/Qwen3.8-27B-INT4 \
    --host 0.0.0.0 --port 30000 \
    --cpu-offload-gb 7 \
    --attention-backend flashinfer \
    --kv-cache-dtype fp8_e4m3 \
    --mamba-ssm-dtype bfloat16 \
    --disable-multimodal \
    --disable-radix-cache \
    --max-mamba-cache-size 4 \
    --context-length 8192 \
    --max-running-requests 1 \
    --chunked-prefill-size 2048 \
    --mem-fraction-static 0.85 \
    --reasoning-parser qwen3 --tool-call-parser qwen3_coder
# CUDA graph 관련 오류 시 추가: --disable-decode-cuda-graph --disable-prefill-cuda-graph
```

### B. vLLM v0.35.0 + INT4 + 오프로드 (A 실패 시)

```bash
# 미검증
docker run --rm --gpus all --ipc=host -p 127.0.0.1:8000:8000 \
  -v hf-cache:/root/.cache/huggingface \
  -e VLLM_WSL2_ENABLE_PIN_MEMORY=1 \
  vllm/vllm-openai:v0.35.0 \
  RedHatAI/Qwen3.8-27B-INT4 \
    --language-model-only \
    --cpu-offload-gb 7 \
    --enforce-eager \
    --kv-cache-dtype fp8 \
    --max-model-len 8192 \
    --max-num-seqs 1 \
    --max-num-batched-tokens 2048 \
    --gpu-memory-utilization 0.90 \
    --reasoning-parser qwen3 \
    --enable-auto-tool-choice --tool-call-parser qwen3_coder
# MTP(--speculative-config)는 넣지 않는다.
```

### C. vLLM + GGUF 플러그인 + 3비트 (전부 GPU 실험, 위험 높음)

예상 메모리: 10.18 + 3.87 + 임시 dequant 버퍼 0.25~0.5 ≈ 14.3~14.55 GiB, 여유 약 0.8~1.05 GiB(계산). 버퍼 상한 수치는 미병합 PR 기준이다 [51].

확인된 것:
- 플러그인은 소스 설치이며 CUDA toolkit이 필요하다. Qwen 3.5/3.6은 테스트 목록에 있다 [41].
- Q3_K, IQ3 dequant/GEMM 코드 파일이 있다 [52]. 임베딩은 양자화 상태로 유지한다 [53].
- multimodal config에 mmproj 파일이 없으면 `RuntimeError`다 [54]. text-only 수정 PR #143은 병합 없이 닫혔다 [55].
- 커뮤니티 fork는 27B IQ4_XS를 24GB 카드에서만 검증했다(단일 스트림 44 tok/s, upstream 약 29) [56].

```bash
# 미검증. 먼저 CUDA toolkit이 있는 파생 이미지에서 플러그인을 빌드해야 한다:
#   git clone https://github.com/vllm-project/vllm-gguf-plugin && cd vllm-gguf-plugin
#   uv pip install -e . --no-build-isolation
vllm serve unsloth/Qwen3.8-27B-GGUF:UD-IQ3_XXS \
  --tokenizer Qwen/Qwen3.8-27B \
  --language-model-only \
  --kv-cache-dtype fp8 \
  --max-model-len 16384 \
  --max-num-seqs 5 \
  --max-num-batched-tokens 2048 \
  --gpu-memory-utilization 0.93 \
  --enforce-eager
# quant 태그 표기와 mmproj 처리 방식은 확인하지 못했다.
```

### 권고 순서
1. 목표 1: A → B. 성공해도 "기동 확인"이며 D01 후보가 아니다.
2. 목표 2: vLLM/SGLang + 16GB로는 달성 경로가 확인되지 않았다. C는 실험으로만 취급한다.
3. 사용자에게 요구 충돌(27B × 5×16k × 16GB)을 올려 결정을 받는다.

## 확인하지 못한 것

- vLLM 0.19.1/0.20.2, SGLang 0.5.9에서 Qwen3.8-27B 체크포인트가 실제로 로드되는지. 각 이미지의 transformers 버전.
- SGLang에서 RedHatAI INT4(compressed-tensors) 로드 여부. SGLang의 qwen3_5 GGUF, bitsandbytes 지원.
- qwen3_5 + 4비트 양자화 + `--cpu-offload-gb` + WSL2 + sm_120 조합의 성공 보고. 두 엔진 모두 찾지 못했다.
- SGLang 오프로드의 WSL2 pinned memory 동작.
- PR #47899가 v1.0.0 태그에 포함됐는지(날짜로만 판단).
- GGUF 플러그인의 UD-IQ3_XXS + Qwen3.8 hybrid 동작, 출력 품질, 속도. 3비트 품질 손실.
- upstream vLLM의 bitsandbytes + GDN split projection 문제. fork(1Cat-vLLM) 이슈만 확인했다 [57]. NF4는 크기 때문에 어차피 들어가지 않는다.
- vLLM #53887의 Qwen3.5 계열 수정이 실제로 병합됐는지. 이슈는 closed로 보이나 연결된 병합 PR은 Qwen4Exp용이고 [58], PR #54201은 open이다.
- 이 PC의 실제 PCIe 링크 속도(§5.3은 가정값), CUDA overhead 실측값(1.0 GiB는 가정).
- RTX 5060 Ti에서 27B prefill/decode 처리량 실측값.
- `Qwen3.8-27B` 계열에 stock vLLM/SGLang용 3비트 safetensors 체크포인트가 있는지. 제한된 검색에서는 찾지 못했다.

## 출처 (실제로 연 URL)

1. https://huggingface.co/Qwen/Qwen3.8-27B
2. https://huggingface.co/Qwen/Qwen3.8-27B/raw/main/config.json
3. https://raw.githubusercontent.com/vllm-project/recipes/main/models/Qwen/Qwen3.8-27B.yaml
4. https://recipes.vllm.ai/Qwen/Qwen3.8-27B
5. https://docs.sglang.io/cookbook/autoregressive/Qwen/Qwen3.8-27B
6. https://huggingface.co/api/models/Qwen/Qwen3.8-27B-FP8/tree/main
7. https://huggingface.co/api/models/RedHatAI/Qwen3.8-27B-INT4/tree/main
8. https://huggingface.co/api/models/cyankiwi/Qwen3.8-27B-AWQ-INT4/tree/main
9. https://huggingface.co/api/models/nvidia/Qwen3.8-27B-NVFP4/tree/main
10. https://huggingface.co/api/models/unsloth/Qwen3.8-27B-NVFP4/tree/main
11. https://huggingface.co/api/models/unsloth/Qwen3.8-27B-GGUF/tree/main
12. https://huggingface.co/api/models/Inferact/Qwen3.8-27B-NVFP4/tree/main
13. https://huggingface.co/RedHatAI/Qwen3.8-27B-INT4
14. https://github.com/vllm-project/vllm/releases
15. https://github.com/sgl-project/sglang/releases
16. https://pypi.org/pypi/vllm/json
17. https://pypi.org/pypi/sglang/json
18. https://hub.docker.com/v2/repositories/lmsysorg/sglang/tags?page_size=25&name=v1.0.0
19. https://hub.docker.com/v2/repositories/vllm/vllm-openai/tags?page_size=25&name=v0.35
20. https://github.com/vllm-project/vllm/issues/53887
21. https://github.com/vllm-project/vllm/pull/54201
22. https://raw.githubusercontent.com/vllm-project/vllm/v0.35.0/vllm/model_executor/models/qwen3_5_mtp.py
23. https://github.com/sgl-project/sglang/releases/tag/v0.5.9
24. https://huggingface.co/Qwen/Qwen3.8-27B-FP8/raw/main/config.json
25. https://github.com/hanxiao/Qwen3.8-27B-abliterated-AWQ-SGLang-DFlash2-RTX-PRO-6000
26. https://huggingface.co/halt95/Qwen3.8-27B-W4A16-Merlin
27. https://huggingface.co/Qwen/Qwen3.8-27B-FP8
28. https://docs.vllm.ai/en/latest/api/vllm/config/offload/
29. https://docs.sglang.io/advanced_features/server_arguments.html
30. https://github.com/sgl-project/sglang/issues/47896
31. https://github.com/sgl-project/sglang/pull/47899
32. https://github.com/sgl-project/sglang/issues/56048
33. https://github.com/vllm-project/vllm/pull/64670
34. https://github.com/vllm-project/vllm/pull/60299
35. https://github.com/vllm-project/vllm/issues/58849
36. https://github.com/vllm-project/vllm/issues/36279
37. https://github.com/sgl-project/sglang/issues/20774
38. https://github.com/vllm-project/vllm/issues/35432
39. https://github.com/vllm-project/vllm/issues/41619
40. https://github.com/vllm-project/vllm/issues/45238
41. https://github.com/vllm-project/vllm-gguf-plugin
42. https://raw.githubusercontent.com/vllm-project/vllm-gguf-plugin/main/README.md
43. https://github.com/intel/auto-round/issues/1496
44. https://github.com/vllm-project/vllm/issues/63630
45. https://docs.vllm.ai/en/latest/configuration/engine_args/
46. https://docs.vllm.ai/en/latest/features/sleep_mode/
47. https://vllm.ai/blog/2026-01-08-kv-offloading-connector
48. https://github.com/sgl-project/sglang/issues/11425
49. https://github.com/vllm-project/vllm/issues/51396
50. https://github.com/vllm-project/vllm/pull/51413
51. https://github.com/vllm-project/vllm-gguf-plugin/pull/162
52. https://api.github.com/repos/vllm-project/vllm-gguf-plugin/git/trees/main?recursive=1
53. https://raw.githubusercontent.com/vllm-project/vllm-gguf-plugin/main/vllm_gguf_plugin/quantization/vocal_embeds.py
54. https://raw.githubusercontent.com/vllm-project/vllm-gguf-plugin/main/vllm_gguf_plugin/weights_adapter/qwen3_5.py
55. https://github.com/vllm-project/vllm-gguf-plugin/pull/143
56. https://github.com/localweights/vllm-gguf-plugin
57. https://github.com/1CatAI/1Cat-vLLM/issues/428
58. https://github.com/vllm-project/vllm/pull/72846

로컬 근거: 저장소의 `docs/JOURNAL.md` (§12.2, G01/G03 표, §15~§17).
