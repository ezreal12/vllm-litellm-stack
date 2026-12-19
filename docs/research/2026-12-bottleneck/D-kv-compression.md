# D-kv-compression — KV 캐시 압축 6방식: 품질·성숙도·vLLM 0.11.0

- 작성: 2026-12-02 (task w4, wave 1)
- 기준: vLLM **v0.11.0**, RTX 5060 Ti 16GB(sm_120), 5동시·32k.
- 실행 금지: 커널 실행·KV 압축 실험·프로파일링을 하지 않았다.
- 표기: `[S#]`=1차 출처, `[파일:줄]`=기존 리서치, `계산`=산술, `미확인`=근거 없음.

## 1. 질문

5×32k KV(8.81 GiB, 164,880 토큰 [JOURNAL:153])를 더 줄여 슬롯·컨텍스트 여유를 만들 수 있는가? 압축(quantization)과 폐기(eviction)·오프로드(offload)를 구분하고, 품질·구현 성숙도·vLLM 0.11.0 지원을 판정한다.

## 2. 방법

1. vLLM 0.11.0의 Quantized KV Cache 문서를 fetch했다 [S07 7-4].
2. KIVI/KVQuant/H2O/StreamingLLM 원 논문 초록을 fetch했다 [S09 P5~P8].
3. 품질 수치는 기존 `B04-quantization.md`의 Q3(§KV cache) 표를 file:line으로 재인용했다. 새 수치를 만들지 않았다.
4. CPU/disk offload는 기존 `B07-offload.md`의 1차 인용을 file:line으로 재인용했다. LMCache 문서 URL은 404였다(logs/w4.md §3-5).
5. **압축(저장 비트 축소) / 폐기(토큰 버림) / 오프로드(다른 메모리로 이동)** 를 같은 표에 두되 성격을 구분한다.

## 3. 근거

### 3-1. 방식 비교 표

| 방식 | 성격 | 품질 근거 | 구현 성숙도 | vLLM 0.11.0 | 출처 |
|---|---|---|---|---|---|
| FP8 KV (per-tensor) | 압축(8bit) | "FP8 E4M3 quantization typically only minimally degrades inference accuracy" [S07 7-4] | **높음**: 네이티브 플래그(`kv_cache_dtype="fp8"`) | ✅ 공식 | [S07 7-4] |
| KIVI (2bit, per-channel key/per-token value) | 압축(2bit) | "maintain almost the same quality" [S09 P5] | **중간**: 연구 코드, 튜닝 불필요 | ❌ 네이티브 없음 | [S09 P5] |
| KVQuant (3bit, per-channel/pre-RoPE/non-uniform) | 압축(3bit) | "< 0.1 perplexity degradation with 3-bit quantization" [S09 P6] | **중간**: 연구 코드 + custom CUDA | ❌ 네이티브 없음 | [S09 P6] |
| H2O (heavy hitter eviction) | **폐기** | "20% heavy hitters"로 처리량 향상, 폐기 토큰 복원 불가 [S09 P7] | **중간**: 연구 코드 | ❌ 네이티브 없음 | [S09 P7] |
| StreamingLLM (attention sink + 최근 창) | **폐기/윈도** | "up to 4 million tokens", 단 창 밖 토큰 미참조 [S09 P8] | **중간**: 연구 코드, 모델별 sink | ❌ (모델 자체 SWA와 다름) | [S09 P8] |
| CPU/disk offload (OffloadingConnector/LMCache) | **이동** | 손실 없음(원본 KV 보존) | **중간**: vLLM 커넥터·LMCache, 설정 필요 | ✅ 커넥터 경로 | [B07:7,18-25,42-45,57] |
| QServe KV4 (SmoothAttention) | 압축(4bit) | "SmoothAttention ... 4-bit KV quantization" [S09 P4] | **낮음**: QServe 전용 | ❌ | [S09 P4] |

- vLLM 0.11.0의 KV 양자화는 **FP8 per-tensor만** 지원한다. "only per-tensor (scalar) scaling factors are supported" [S07 7-4]. per-channel/per-head는 아직 없다.
- FP8 KV는 **지연 개선이 없다**. "there are currently no latency improvements as the implementation does not yet include fused dequantization and attention operations" [S07 7-4]. 이득은 용량뿐이다.
- KIVI/KVQuant/H2O/StreamingLLM은 vLLM 0.11.0 문서에 없다. "논문이 좋다"와 "우리 스택에서 쓸 수 있다"는 별개다.

### 3-2. 품질 근거 (기존 리서치 재인용)

- 30k 하드 검색(4개 코드 동시 정확): BF16 88%, fp8 82%, fp8_per_token_head 88%, int8_per_token_head 90%, int4_per_token_head 80% [B04:62].
- 3bit KV만 노이즈를 넘는 손실을 냈다(70% vs 88%, p=0.012). 4bit 이하는 50 trial로 BF16과 구분되지 않았다 [B04:63, B04:64].
- FP8 KV + FP8 attention은 128k needle에서 보정 없이 91%→13%까지 붕괴했고, 2단 누산 수정 후 89%로 회복했다 [B04:58]. 수정 후 MRCR AUC@128k의 97~98%를 회복한다 [B04:59].
- KV 용량: FP8은 토큰 1.96배, INT4 per-token-head는 3.7배를 담는다(BF16 대비) [B04:65].
- **perplexity는 KV 손실을 못 본다.** 3bit 프리셋도 WikiText-2 PPL이 9.722 vs 9.7218로 동일했다(캐시를 읽지 않는 경로) [B04:67].

### 3-3. 용량 산수

- FP8 KV는 KV 바이트를 절반으로 줄인다. 8.81 GiB → 17.62 GiB 상당 용량 [CANON M-03, 계산].
- D-models의 후보에 적용하면(계산):
  - Qwen3-4B 5×32k: 22.5 GiB → **11.25 GiB**
  - Phi-4-mini: 20.0 GiB → **10.0 GiB**
  - Gemma-3-4B(full 가정): 21.25 GiB → **10.625 GiB**
  - Qwen2.5-7B: 8.75 GiB → **4.375 GiB**
- 오프로드는 용량을 GPU 밖으로 옮길 뿐, 대역폭 비용을 만든다. PCIe 5.0은 64 GB/s로 HBM의 2% 수준이고, 50GB KV 회수는 HBM 15ms vs CPU DRAM 800ms다 [B07:24, B07:25].
- vLLM의 `--cpu-offload-gb`는 **가중치**를 매 forward마다 CPU에서 끌어오는 UVA 경로다. KV 전용 경로(`--kv-offloading-size`/OffloadingConnector)와 섞으면 "tokens per second의 큰 손실"이 발생한다 [B07:7, B07:18-19].

## 4. 우리 환경 적용

| 목표 | 선택 | 판정 |
|---|---|---|
| 5×32k 유지 + 용량 2배 | **FP8 KV** | 유일한 네이티브 경로. 단 per-tensor, 지연 이득 0 [S07 7-4] |
| 4bit KV로 3.7배 용량 | INT4 per-token-head (KIVI/KVQuant류) | vLLM 0.11.0 네이티브 없음. custom kernel 필요 [S09 P5,P6] |
| 장문 스트리밍 | StreamingLLM/H2O | **폐기**라 장문 전체 검색에 부적합 [S09 P7,P8] |
| GPU 밖으로 용량 확장 | OffloadingConnector/LMCache | 지연 허용 백그라운드 세션만. PCIe 병목 [B07:24-25,57] |

- **1순위는 FP8 KV다.** 이미 `E21 fp8 KV`가 실험 목록에 있었으나 "OOM 0건으로 조건 미발동"으로 적용되지 않았다 [JOURNAL:640]. 5×32k를 유지하면서 KV를 2배로 늘릴 수 있는 유일한 공식 수단이다.
- **단, FP8 KV는 지연을 줄이지 않는다** [S07 7-4]. TTFT 21.3초 문제를 해결하는 수단이 아니다. 용량·동시성 확장 수단이다.
- **KIVI/KVQuant는 vLLM 0.11.0에서 "설정만 켜면 되는" 옵션이 아니다.** 논문 코드를 별도로 붙이거나 엔진을 바꿔야 한다. 5×32k를 위해 엔진 교체까지 할지는 별도 결정이다.
- **H2O/StreamingLLM은 "압축"이 아니라 "버리기"다.** 코딩 에이전트가 긴 문서의 앞부분을 참조해야 하는 워크로드에는 구조적으로 맞지 않는다. 처리량 이득 [S09 P7,P8]과 검색 품질을 혼동하지 않는다.
- **오프로드는 속도가 아니라 용량 수단**이다. "6번째 세션"을 위해 TTFT를 수백 ms~수 초 늘리는 선택이다 [B07:24-25,57].
- **sm_120에서 FP8 KV 커널이 도는지는 미확인**이다. vLLM 0.11.0 KV 문서는 CUDA 11.8+만 말하고 sm_120을 열거하지 않는다 [S07 7-4]. D-quant의 FP8 W8A8과 별개 문제다.

## 5. 한계

1. **64k 단독 KV 품질 측정이 없다.** 확보한 자료는 30k 하드검색과 128k/256k AUC뿐이다 [B04:220 U1].
2. **FP8 KV의 per-tensor 한계**가 우리 모델·태스크에서 얼마나 손실을 만드는지 수치가 없다. per-channel이 없어서 생기는 손실은 미확인이다.
3. **KIVI/KVQuant의 우리 GPU 실측 0건.** 논문은 다른 GPU·다른 하네스다.
4. **오프로드 수치는 H100/대용량 CPU 기준**이 많다. 이 카드·이 PCIe 링크에서의 실제 TTFT는 미확인이다 [B07:196 U4].
5. **Gemma-3-4B SWA와 StreamingLLM을 혼동하지 않았다.** 전자는 모델 구조, 후자는 추론 기법이다.

## 6. 반증

**반증 대상: "KV 양자화는 공짜다."**

- FP8 KV는 지연 이득이 없고 [S07 7-4], per-tensor 스케일만 지원한다. 품질은 "minimally degrades"라는 정성 표현이지 무손실 보장이 아니다.
- 3bit KV는 30k 하드검색에서 BF16이 맞힌 10개를 잃고 1개를 얻었다(p=0.012) [B04:63]. "4bit 이하는 노이즈"라는 결과도 50 trial 해상도의 한계다 [B04:64].
- **perplexity가 손실을 감춘다.** 3bit KV의 WikiText-2 PPL이 BF16과 동일하게 나왔다 [B04:67]. PPL만 보고 "무손실"이라고 결론내면 틀린다.
- **FP8 KV+attention은 보정 없이 128k에서 91%→13%로 붕괴할 수 있다** [B04:58]. 커널·누산 구현이 품질을 좌우한다.

**두 번째 반증: "오프로드하면 6번째 세션이 빨라진다."**

- 오프로드는 KV를 CPU/disk에서 다시 가져오는 비용을 만든다. 50GB KV 회수는 HBM 15ms vs CPU DRAM 800ms다 [B07:25]. 재계산보다 빠른지는 워크로드·히트율에 달렸고, 이 카드에서 미확인이다 [B07:196 U4].

**세 번째 반증: "StreamingLLM은 무한 컨텍스트를 보장한다."**

- "infinite sequence lengths"는 **생성이 안정적**이라는 뜻이지, 창 밖 토큰을 검색할 수 있다는 뜻이 아니다. attention sink + 최근 창만 유지한다 [S09 P8]. 장문 전체 검색 품질은 구조적으로 제한된다.

## 7. 결정 영향

1. **FP8 KV를 1순위로 검증**한다. 5×32k를 유지하면서 용량을 2배로 늘릴 수 있는 유일한 vLLM 0.11.0 네이티브 수단이다. 단 TTFT 개선은 기대하지 않는다 [S07 7-4].
2. **KIVI/KVQuant는 "엔진 교체 또는 custom kernel" 프로젝트로 분리**한다. 0.11.0 설정 변경으로 취급하지 않는다.
3. **H2O/StreamingLLM은 장문 검색 요구가 없는 스트리밍 워크로드에만** 검토한다. 코딩 에이전트의 기본 KV 정책으로 쓰지 않는다.
4. **오프로드는 백그라운드 세션·지연 허용 작업에만** 둔다. 대화형 5동시의 기본 경로로 쓰지 않는다 [B07:57].
5. **다음 검증:** (a) sm_120에서 `kv_cache_dtype="fp8"` 기동 및 30k 하드검색, (b) FP8 KV 5×32k에서 VRAM free, (c) 오프로드 히트율별 TTFT. 모두 **실행 승인 후** 수행한다.
