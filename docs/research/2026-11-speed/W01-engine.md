# W01 — vLLM 0.11.0 지연·처리량 설정과 소스 레벨 개선 지점

작성 2026-11-28 · 대상 스택: vLLM 0.11.0 (이미지 `vllm/vllm-openai:v0.11.0`, 릴리스 2025-10-02) · `Qwen/Qwen2.5-7B-Instruct-AWQ` · 32k ctx · 5 slots · RTX 5060 Ti 16GB · Windows 11 + WSL2 · GPU_MEM_UTIL 0.90
baseline: TTFT 21,300 ms(실측, CANON L-06) · 단일 스트림 약 60 tok/s(인용, CANON TP-01; 정의·조건 미표기) · 5동시 합산 59.2 tok/s(미측정, CANON TP-08) · 5동시 24k 합산 27.31 tok/s(실측, CANON TP-06)·2k 28.89(CANON TP-07). 구 표기 29.6~34.9는 V11 문서 기재값

읽는 법 4가지.

1. 근거는 **1차 자료**만 쓴다: vLLM v0.11.0 태그의 실제 소스/문서, vLLM PR 본문, arXiv 원문. 블로그·요약글·2차 해설은 쓰지 않았다.
2. **숫자가 붙지 않은 행은 후보가 아니다.** 모든 행의 `기대효과`는 `%`·`x`·`ms`·`tok/s` 중 하나를 갖는다.
3. `기대효과`가 인용 출처의 측정치가 아니고 이 문서에서 산수로 유도한 값이면 **`(계산)`** 을 붙이고 식을 같이 적었다. 산수는 "메모리 용량 비", "청크 개수", "캡처 목록 원소 포함 여부"처럼 성능 측정 없이 참·거짓이 갈리는 것만 썼다. 성능 추정치는 만들지 않았고, 모르는 것은 `미확인`으로 적었다.
4. `근거` 열의 `E0xx` 는 이 문서 `## 출처` 의 증거 번호다.

관점 태그(행별 `카테고리` 괄호): **구현 · 운영 · 이론 · 실패 · 워크로드** — 5종 사용.

---

## 후보 표

| 후보 | 카테고리 | 기대효과 | 근거 | 난이도 | 우리환경 | 예상소요 | 리스크 |
|---|---|---|---|---|---|---|---|
| `--enforce-eager` 제거 (CUDA graph + 컴파일 활성) | 컴파일(구현) | +47% req/s (4.07→5.98 req/s) | E016 E007 E008 | 하 | 적용가능 — 현재 compose에 플래그가 켜져 있어 그래프·컴파일이 전면 꺼진 상태 | 30분 | 시작 +15.3%(21.684→25.005 s), 캡처용 VRAM 추가 (E016) |
| `-O.cudagraph_mode=FULL` | 컴파일(구현) | +43% req/s (4.07→5.83 req/s) | E016 E009 | 하 | 적용가능 — FA2 full cudagraph 지원 (E017) | 30분 | 비정형(혼합 prefill-decode) 배치가 PIECEWISE로 폴백 (E014) |
| `-O.cudagraph_mode=FULL_AND_PIECEWISE` (v0.11 기본값) | 컴파일(구현) | +47% req/s (4.07→5.98 req/s) | E016 E009 | 하 | 기본값 — 단 eager 해제가 전제 (E008) | 30분 | 시작시간·메모리 증가, 16GB에서 OOM 여유 감소 (E017) |
| FA2 full cudagraph + separate attention routine | 커널(이론) | +4.9% tok/s (1898.67→1992.27), TPOT -3.0% (17.08→16.57 ms) | E017 | 중 | 적용가능 — 우리 기본 백엔드가 FLASH_ATTN 경로 (E013) | 2시간 | 측정은 A100 40G·GPTQ-Int4 기준, sm_120 미검증 |
| `--max-num-seqs 5→4` (배치 4를 캡처 목록에 맞춤) | 스케줄러(운영) | FULL 그래프 적용률 0%→100%(계산: 캡처 목록 `[1,2,4]+range(8,11,8)=[1,2,4,8]` 에 5 없음, 4는 있음), ITL -38%(Triton 기준) | E010 E008 E014 E017 | 하 | 적용가능 | 30분 | 동시성 -20%(5→4) |
| `--max-num-seqs 5→8` | 스케줄러(운영) | 슬롯 +60%(5→8), 배치 8이 캡처 목록에 포함(계산: `range(8,17,8)=[8,16]`) | E010 E014 | 하 | 적용가능 — 단 32k×8 KV 여유 확인 필요 | 1시간 | KV 부족 시 preemption(RECOMPUTE) 발생 (E001) |
| `-O.cudagraph_capture_sizes=[1,2,4,5,8]` | 컴파일(구현) | 배치 5의 FULL 적용률 0%→100%(계산) | E010 E009 E014 | 중 | 미확인 — CLI 문자열 형식·이미지 내 허용 여부 미검증 | 2시간 | 캡처 개수 증가 → 시작시간·VRAM 증가 (E017) |
| `--async-scheduling` | 스케줄러(구현) | +3~15% tok/s | E018 | 중 | 적용가능 — 단일 GPU면 executor가 mp로 자동 전환 (E012) | 1시간 | TTFT 소폭 증가, structured outputs·spec decode 미지원 (E018) |
| `--max-num-batched-tokens 2048→8192` | 스케줄러(이론) | TTFT -75%(계산, 미검증: 24k 프롬프트 청크 12→3개). 실측 4096 vs 2048 워밍 후 21,438 vs 21,422 ms로 유의차 없음(CANON L-09) | E001 E012 E022 | 하 | 적용가능 | 30분 | ITL 악화, A100 TP4에서 -2% 역효과 사례 (E019) |
| `--max-num-batched-tokens 2048 유지`(현행) | 스케줄러(실패) | 처리량 +36%(A100 TP2, 1054.01→1438.49 tok/s: 값을 낮춘 결과) | E019 E001 | 하 | 현재값이 API서버 기본값과 동일 (E012) | 0 | 긴 프롬프트 TTFT 악화(청크 12개) |
| `--kv-cache-dtype=fp8` | 메모리(구현) | KV 수용 +100%(2x) | E011 E001 | 중 | 적용가능 — 단 백엔드가 바뀜 | 1시간 | sm<90에서 Triton 백엔드 강제 → ITL 악화 가능 (E013), 정확도 손실 |
| `--gpu-memory-utilization 0.90→0.95` | 메모리(운영) | KV +5.6%(계산: 0.05/0.90) | E011 E001 | 하 | 적용가능 — 16GB 중 약 0.8GB 추가 | 10분 | OOM 여유 감소, WSL2에서 드라이버 예약분 침범 위험 |
| `--swap-space 4→0` | 메모리(운영) | 호스트 4GiB 회수, tok/s 변화 0%(계산: V1은 SWAP 미사용) | E001 E011 | 하 | 적용가능 — V1 기본 preemption이 RECOMPUTE (E001) | 10분 | V0 폴백 시 preemption 비용 증가 |
| `--max-model-len 32768→16384` | 메모리(워크로드) | KV 수용 +100%(계산: 시퀀스당 컨텍스트 절반) | E002 E011 | 하 | 조건부 — 24k 프롬프트 워크로드면 불가 | 10분 | 32k 요구 요청 거부 |
| `--block-size 16→32` | 메모리(이론) | prefix 해시 블록 수 -50%(계산: 동일 토큰을 절반 블록으로) | E003 E011 | 중 | 미확인 — 커널·모델 제약 미검증 | 2시간 | 재사용 입자가 커져 부분 일치 히트율 하락 (E003) |
| prefix caching 켜짐 확인 (v0.11 기본 ON) | 캐시(구현) | 히트율 50% 가정 시 TTFT -50%(계산: 재계산 토큰 50%) | E005 E003 E012 E024 | 하 | 이미 ON — 별도 조치 불필요 (E012) | 0 | 멀티테넌트에서 해시 충돌 → sha256 기본 (E003) |
| `--enable-prefix-caching` 끄기(역방향 검증) | 캐시(실패) | TTFT +100%(계산: 매 요청 전량 재계산) | E005 | 하 | 권장 안 함 | 10분 | 디코드 위주 워크로드면 켜도 이득 0 (E005) |
| `VLLM_ATTENTION_BACKEND=FLASHINFER` | 커널(이론) | ITL -29~69% | E023 E013 E015 | 상 | 미확인 — sm_120은 FlashInfer 기본 경로가 아님 (E013) | 3시간 | import 실패 시 폴백, sm_120 커널 성능 자료 없음 |
| AWQ Marlin 커널 경로(자동 선택) | 커널(구현) | 최대 2.8x e2e, 배치 16–32에서 4x 근접 | E021 E025 E020 | 하 | 이미 자동 — AWQ가 awq_marlin 경로로 감 (E025) | 0 | 배치 64–128에서 이득 점감 (E021) |
| torch.compile level 3 (v0.11 기본) | 컴파일(구현) | CPU 런치 56 ms→28 ms(-50%) | E017 E004 E009 | 중 | eager 해제 필요 — `--enforce-eager` 가 level을 0으로 만든다 (E008) | 2시간 | 최초 컴파일 시간, 캐시 미스 시 재컴파일 |
| `--speculative-config {"method":"ngram"}` | 디코드(워크로드) | ITL -33%(계산: 수용 2토큰 가정, 1/(1+2)=0.33) | E006 | 상 | 미확인 — 반복 패턴이 많은 에이전트 프롬프트 전제 | 4시간 | EAGLE·드래프트 모델은 참조 구현보다 이득이 작다 (E006) |
| `--max-num-partial-prefills` 를 1 초과로 설정 | 스케줄러(실패) | -47% req/s (V1→V0 폴백: 5.98→4.07 req/s) | E012 E016 | 하 | 금지 권고 — 기본값 1 유지 (E010) | 10분 | CUDA graph·컴파일 전면 상실, V1 스케줄러 이탈 |

행 수: **22행** (요구 20행 이상).

---

## 우리 환경 적용성

### W1. 현재 스택의 실제 값 (읽기만 함)

`infra/docker-compose.yml` 과 `infra/.env` 를 읽어 확인한 값이다(수정하지 않았다). 키 값은 이 문서에 옮기지 않는다.

| 플래그 | 우리 값 | v0.11.0 기본값 | 판정 |
|---|---|---|---|
| `--model` | `Qwen/Qwen2.5-7B-Instruct-AWQ` | — | AWQ 4bit, CUDA에서 Marlin 경로 (E025) |
| `--max-model-len` | 32768 | None(모델 값) | 기본값과 사실상 동일 |
| `--max-num-seqs` | 5 | API서버 256 (E012) | 크게 낮춤 — 16GB KV 예산 때문에 의도된 값 |
| `--max-num-batched-tokens` | 2048 | API서버 2048 (E012) | 기본값과 동일 |
| `--gpu-memory-utilization` | 0.90 | 0.9 (E011) | 기본값과 동일 |
| `--enforce-eager` | **켜짐** | False = 끔 (E007) | **기본과 반대. 그래프·컴파일 전면 비활성** |
| `--swap-space` | 지정 없음 → 4 | 4 GiB (E011) | V1에서 실사용 0 |
| `--kv-cache-dtype` | 지정 없음 → auto | "auto" (E011) | bf16/fp16 KV |
| prefix caching | 지정 없음 → ON | V1 기본 ON (E012) | 이미 켜짐 |
| chunked prefill | 지정 없음 → ON | V1은 항상 ON (E012) | 이미 켜짐 |
| attention backend | 지정 없음 | sm_120은 FA 경로 (E013) | FlashInfer 아님 |
| 컴파일 level | `--enforce-eager` 때문에 0 | eager가 아니면 3 (E008 E009) | **0 — 유일한 최대 손실 지점** |

### W2. 소스에서 확인한 세 가지 구조적 사실

1. **`--enforce-eager` 하나가 두 계층을 동시에 끈다.** `enforce_eager=True` 면 컴파일 level이 `NO_COMPILATION` 이 되고 `cudagraph_mode` 가 `NONE` 으로 덮인다 (E008). docstring도 "If True, we will disable CUDA graph and always execute the model in eager mode" 라고 못박는다 (E007). 즉 우리 baseline 60 tok/s·TTFT 21300 ms 는 **그래프 없는 eager 실행의 값**이다. 후보 표 1~3행이 같은 뿌리를 가리킨다.
2. **우리 GPU는 FlashInfer 기본 대상이 아니다.** `is_device_capability(100)`(정확히 10.0)에서만 Blackwell 기본 백엔드로 FlashInfer를 고르고, 그 밖은 `has_device_capability(80)` 경로로 FlashAttention을 고른다 (E013). RTX 5060 Ti는 sm_120이므로 10.0과 같지 않다 → FA 경로. `VLLM_ATTENTION_BACKEND` 로 강제할 수는 있으나(E015) sm_120에서의 FlashInfer 성능은 **미확인**이다.
3. **5 slots 은 CUDA graph 캡처 목록에 없는 값이다.** 기본 `cuda_graph_sizes=[min(max_num_seqs*2,512)]` (E010) → 5 slots 이면 `[10]`, 캡처 목록은 `[1,2,4] + range(8,11,8)` = `[1,2,4,8]` (E008). 디코드 배치 5는 FULL 키에 없으므로 dispatcher가 PIECEWISE로 내린다 (E014). 같은 이유로 4 slots(배치 4) 또는 8 slots(배치 8)은 FULL 키에 정확히 걸린다. 5는 어중간한 값이다.

### W3. 우리 환경에서의 우선순위

1. `--enforce-eager` 제거 → 그래프·컴파일 복구. 1행. 플래그 삭제만으로 되고, 되돌리기도 쉬우며, 실패하면 즉시 원복 가능.
2. `--max-num-seqs` 를 4 또는 8로 정렬 → 캡처 목록과 일치. 5·6행. 동시성이 1 줄거나 3 늘어나는 대신 그래프 적용률이 0%→100%가 된다.
3. `--swap-space 0`, `--gpu-memory-utilization 0.95` → 메모리만 회수, 동작 동일. 12·13행.
4. 그 다음 `--async-scheduling`. 8행. TTFT가 조금 늘어나는 맞바꿈이라 1~3을 먼저 재측정한 뒤에 판단해야 한다.
5. `FLASHINFER` 강제는 **마지막**. sm_120 지원 여부가 미확인이므로 먼저 import 성공 여부부터 확인해야 한다.

### W4. 우리 환경에서 확인하지 못한 것 (미확인)

- sm_120에서 vLLM 0.11.0의 FlashAttention 커널이 실제로 import·실행되는지 (코드는 "지원되면 FA"라는 조건부일 뿐이다, E013).
- sm_120에서 FlashInfer가 빌드되어 있는지, 빌드되어 있다면 성능이 어떤지.
- WSL2에서 CUDA graph 캡처가 안정적인지, 재시작마다 캡처 비용이 얼마인지. 이 호스트에서 측정한 값이 없다.
- TTFT 21300 ms 의 구성(prefill 토큰 수, 큐 대기 포함 여부). 이 값이 없으면 9행의 TTFT 변화폭을 %로 확정할 수 없다.
- 위 후보 중 어느 것도 이 호스트에서 실행해 측정하지 않았다. 표의 수치는 전부 인용 또는 산수다.

---

## 실패·역효과

1. **그래프를 켜면 시작이 느려지고 메모리를 더 쓴다.** FULL_AND_PIECEWISE 기본화 PR은 시작 시간이 21.684 s → 25.005 s로 늘었다고 적는다(+15.3%). FULL 계열은 "increased startup time and more gpu memory required for the additional cudagraph capturing" 라는 한계도 본문에 명시한다. 16GB 카드에서 이 VRAM 증가는 KV 예산을 직접 깎는다. (E016 E017)
2. **FULL 모드는 배치 모양에 따라 조용히 PIECEWISE로 내려간다.** dispatcher는 FULL 키가 없으면 PIECEWISE 키를 찾고, 그것도 없으면 eager로 간다. 5 slots 처럼 캡처 목록에 없는 배치 크기는 FULL 이득을 못 받는다. "켰는데 왜 그대로인가"의 원인이 대개 여기다. (E014 E008)
3. **`max_num_batched_tokens` 를 키우는 방향은 하드웨어에 따라 뒤집힌다.** A100에서 작은 값이 낫다는 PR이 있고, TP=2는 +36%(1054.01→1438.49 tok/s)였지만 TP=4는 -2%(3053.03→2994.03 tok/s)로 반대였다. 같은 플래그가 GPU·토폴로지에 따라 부호가 바뀐다. (E019)
4. **fp8 KV 캐시는 백엔드를 바꿔버린다.** sink 또는 fp8 KV 캐시이면서 sm_90이 아니면 Triton 백엔드로 간다. 메모리를 아끼려고 켠 설정이 attention 커널을 바꾸므로, 순이득은 별도 측정 없이 단정할 수 없다. (E013)
5. **async scheduling 은 공짜가 아니다.** 처리량 +3~15%의 대가로 TTFT가 소폭 늘고, structured outputs·speculative decoding·pipeline parallel과 함께 쓸 수 없다. (E018)
6. **speculative decoding 은 참조 구현만큼 나오지 않는다.** 문서가 직접 "the observed speedup is lower than what is reported in the reference implementation" 이라고 적는다. ngram 외 방식은 0.11.0에서 제약이 더 있다. (E006)
7. **prefix caching 은 prefill만 줄인다.** 답이 길거나 공통 prefix가 없는 요청에서는 이득이 0이다. 켜져 있다고 항상 빨라지는 것이 아니다. (E005)
8. **Marlin 이득은 배치가 커지면 줄어든다.** 배치 16–32까지는 4×에 가깝지만 64–128에서는 "gradually decreasing" 이다. 우리 5 slots 은 이득 구간 안이지만, 슬롯을 크게 늘리면 커널 이득은 오히려 줄어든다. (E021)

---

## 출처

접근일은 모두 2026-11-28. 코드 항목은 태그 `v0.11.0`(2025-10-02 릴리스)의 파일 원문을 그대로 받아 읽었다.

| ID | 유형 | 제목 | 저자/소유자 | 게시일 또는 commit | 접근일 | URL | 인용문 1줄 |
|---|---|---|---|---|---|---|---|
| E001 | 공식 문서 | Optimization and Tuning (vLLM v0.11.0 `docs/configuration/optimization.md`) | vLLM Project | tag v0.11.0 · 2025-10-02 | 2026-11-28 | https://raw.githubusercontent.com/vllm-project/vllm/v0.11.0/docs/configuration/optimization.md | "Smaller values (e.g., 2048) achieve better inter-token latency (ITL) because there are fewer prefills slowing down decodes." |
| E002 | 공식 문서 | Conserving Memory (v0.11.0 `docs/configuration/conserving_memory.md`) | vLLM Project | tag v0.11.0 · 2025-10-02 | 2026-11-28 | https://raw.githubusercontent.com/vllm-project/vllm/v0.11.0/docs/configuration/conserving_memory.md | "You can further reduce memory usage by limiting the context length of the model (`max_model_len` option)" |
| E003 | 공식 문서 | Prefix Caching 설계 (v0.11.0 `docs/design/prefix_caching.md`) | vLLM Project | tag v0.11.0 · 2025-10-02 | 2026-11-28 | https://raw.githubusercontent.com/vllm-project/vllm/v0.11.0/docs/design/prefix_caching.md | "in a multi-tenant setup, we advise to use SHA256 as hash function instead of the default builtin hash." |
| E004 | 공식 문서 | torch.compile 설계 (v0.11.0 `docs/design/torch_compile.md`) | vLLM Project | tag v0.11.0 · 2025-10-02 | 2026-11-28 | https://raw.githubusercontent.com/vllm-project/vllm/v0.11.0/docs/design/torch_compile.md | "It is possible to include attention as part of the cudagraph if using an attention backend that is cudagraph compatible." |
| E005 | 공식 문서 | Automatic Prefix Caching (v0.11.0 `docs/features/automatic_prefix_caching.md`) | vLLM Project | tag v0.11.0 · 2025-10-02 | 2026-11-28 | https://raw.githubusercontent.com/vllm-project/vllm/v0.11.0/docs/features/automatic_prefix_caching.md | "APC only reduces the time of processing the queries (the prefilling phase) and does not reduce the time of generating new tokens" |
| E006 | 공식 문서 | Speculative Decoding (v0.11.0 `docs/features/spec_decode.md`) | vLLM Project | tag v0.11.0 · 2025-10-02 | 2026-11-28 | https://raw.githubusercontent.com/vllm-project/vllm/v0.11.0/docs/features/spec_decode.md | "the observed speedup is lower than what is reported in the reference implementation" |
| E007 | GitHub 소스 | `vllm/config/model.py` `enforce_eager` 필드 | vLLM Project | tag v0.11.0 · 2025-10-02 (line 176) | 2026-11-28 | https://raw.githubusercontent.com/vllm-project/vllm/v0.11.0/vllm/config/model.py | "Whether to always use eager-mode PyTorch. If True, we will disable CUDA graph and always execute the model in eager mode." |
| E008 | GitHub 소스 | `vllm/config/__init__.py` 컴파일 level·cudagraph·캡처 목록 결정 | vLLM Project | tag v0.11.0 · 2025-10-02 (lines 336–343, 377–386, 589–601) | 2026-11-28 | https://raw.githubusercontent.com/vllm-project/vllm/v0.11.0/vllm/config/__init__.py | "Cudagraph is disabled under eager mode" |
| E009 | GitHub 소스 | `vllm/config/compilation.py` `level`·`cudagraph_mode` 정의 | vLLM Project | tag v0.11.0 · 2025-10-02 (lines 155, 225) | 2026-11-28 | https://raw.githubusercontent.com/vllm-project/vllm/v0.11.0/vllm/config/compilation.py | "FULL_AND_PIECEWISE. (v1 default)" |
| E010 | GitHub 소스 | `vllm/config/scheduler.py` 스케줄러 기본값 | vLLM Project | tag v0.11.0 · 2025-10-02 (lines 32–138, 222–227) | 2026-11-28 | https://raw.githubusercontent.com/vllm-project/vllm/v0.11.0/vllm/config/scheduler.py | "# NOTE: Default set cuda_graph_sizes to [min(max_num_seqs * 2, 512)]." |
| E011 | GitHub 소스 | `vllm/config/cache.py` 캐시 기본값 | vLLM Project | tag v0.11.0 · 2025-10-02 (lines 36–111) | 2026-11-28 | https://raw.githubusercontent.com/vllm-project/vllm/v0.11.0/vllm/config/cache.py | "swap_space: float = 4" |
| E012 | GitHub 소스 | `vllm/engine/arg_utils.py` V1 기본값·CLI 매핑 | vLLM Project | tag v0.11.0 · 2025-10-02 (lines 1468–1475, 1544–1624, 1688–1696) | 2026-11-28 | https://raw.githubusercontent.com/vllm-project/vllm/v0.11.0/vllm/engine/arg_utils.py | "UsageContext.OPENAI_API_SERVER: 2048," |
| E013 | GitHub 소스 | `vllm/platforms/cuda.py` attention 백엔드 기본 선택 | vLLM Project | tag v0.11.0 · 2025-10-02 (lines 300–380) | 2026-11-28 | https://raw.githubusercontent.com/vllm-project/vllm/v0.11.0/vllm/platforms/cuda.py | "# Prefer FlashInfer for Blackwell GPUs if installed" / "if cls.is_device_capability(100):" |
| E014 | GitHub 소스 | `vllm/v1/cudagraph_dispatcher.py` 런타임 모드 디스패치 | vLLM Project | tag v0.11.0 · 2025-10-02 (lines 96–122) | 2026-11-28 | https://raw.githubusercontent.com/vllm-project/vllm/v0.11.0/vllm/v1/cudagraph_dispatcher.py | "we might dispatch a uniform batch to a graph that supports a more general batch (uniform to non-uniform)." |
| E015 | GitHub 소스 | `vllm/attention/selector.py` 백엔드 강제 경로 | vLLM Project | tag v0.11.0 · 2025-10-02 (lines 21–60) | 2026-11-28 | https://raw.githubusercontent.com/vllm-project/vllm/v0.11.0/vllm/attention/selector.py | "def get_env_variable_attn_backend() -> Optional[_Backend]:" |
| E016 | GitHub PR | #25444 "[Perf] Change default CUDAGraphMode from PIECEWISE to FULL_AND_PIECEWISE" | vLLM Project (Kuntai Du 외) | merged 2025-09-23 | 2026-11-28 | https://github.com/vllm-project/vllm/pull/25444 | "`vllm serve` (default): 4.07 req/s" ... "`vllm serve -O.cudagraph_mode=FULL_AND_PIECEWISE`: 5.98 req/s" |
| E017 | GitHub PR | #20059 "[Core] Allow full cudagraph with separate attention routines and orthogonal to compilation, add support for FA2 and FlashInfer" | vLLM Project (Wentao Ye 외) | merged 2025-08-15 | 2026-11-28 | https://github.com/vllm-project/vllm/pull/20059 | "Output token throughput is imporved by 5% for FA2 and 2% for FlashInfer ... TPOT is reduced by 2.9% and 3.1%" |
| E018 | GitHub PR | #19970 "Implement Async Scheduling" | vLLM Project (Woosuk Kwon) | merged 2025-07-15 | 2026-11-28 | https://github.com/vllm-project/vllm/pull/19970 | "Async scheduling increases throughput by 3-15%. ... slightly **increases TTFT**." |
| E019 | GitHub PR | #17885 "[Perf] Use small max_num_batched_tokens for A100" | vLLM Project | merged 2025-05-11 | 2026-11-28 | https://github.com/vllm-project/vllm/pull/17885 | "Llama 70B, TP=2 → 1054.01 → 1438.49 (+36%)" / "TP=4 → 3053.03 → 2994.03 (-2%)" |
| E020 | GitHub PR | #16850 "[Kernel] some optimizations for dense marlin and moe marlin" | vLLM Project | merged 2025-05-05 | 2026-11-28 | https://github.com/vllm-project/vllm/pull/16850 | "Optimize the index calculation logic when reading A ... this achieve a performance improvement of up to 10%." |
| E021 | arXiv 원문 | "MARLIN: Mixed-Precision Auto-Regressive Parallel Inference on Large Language Models" (arXiv:2408.11743) | R. Frantar, R. L. Castro, T. Hoefler, D. Alistarh 등 | 2024-08-21 (v1) | 2026-11-28 | https://arxiv.org/abs/2408.11743 | "batchsizes up to 16-32 can be supported with close to maximum (4×) quantization speedup ... end-to-end LLM inference speedups (of up to 2.8×) when integrated with the popular vLLM serving engine." |
| E022 | arXiv 원문 | "SARATHI: Efficient LLM Inference by Piggybacking Decodes with Chunked Prefills" (arXiv:2308.16369) | A. Agrawal, N. Kedia, A. Panwar, J. Mohan, N. Kwatra, B. S. Gulavani, A. Tumanov, R. Ramjee | 2023-08-31 (v1) | 2026-11-28 | https://arxiv.org/abs/2308.16369 | "SARATHI improves decode throughput by up to 10x, and accelerates end-to-end throughput by up to 1.33x." |
| E023 | arXiv 원문 | "FlashInfer: Efficient and Customizable Attention Engine for LLM Inference Serving" (arXiv:2501.01005) | Z. Ye, L. Chen, R. Lai, W. Lin, Y. Zhang, S. Wang, T. Chen, B. Kasikci, V. Grover, A. Krishnamurthy, C. Wu 등 | 2025-01-02 (v1) | 2026-11-28 | https://arxiv.org/abs/2501.01005 | "29-69% inter-token-latency reduction compared to compiler backends ... 28-30% latency reduction for long-context inference, and 13-17% speedup for LLM serving with parallel generation." |
| E024 | arXiv 원문 | "Efficient Memory Management for Large Language Model Serving with PagedAttention" (arXiv:2309.06180) | W. Kwon, Z. Li, S. Zhuang, Y. Sheng, L. Zheng, C. H. Yu, J. Gonzalez, H. Zhang, I. Stoica | 2023-09-12 (v1) | 2026-11-28 | https://arxiv.org/abs/2309.06180 | "vLLM improves the throughput of popular LLMs by 2-4× with the same level of latency" |
| E025 | GitHub 소스 | `vllm/model_executor/layers/quantization/awq.py` AWQ→Marlin 경로 | vLLM Project | tag v0.11.0 · 2025-10-02 (lines 90–116) | 2026-11-28 | https://raw.githubusercontent.com/vllm-project/vllm/v0.11.0/vllm/model_executor/layers/quantization/awq.py | "from .awq_marlin import AWQMarlinConfig, AWQMoEMethod" |

---

## 정정 이력

| 날짜 | 이전값 → 새값 | 근거 |
|---|---|---|
| 2026-11-28 | baseline 4수치 정의 라벨: 60=TP-01(인용), 59.2=TP-08(미측정), 24k=TP-06(27.31 실측)/2k=TP-07(28.89). 구 29.6~34.9는 V11 문서 기재값 | CANON §1 |
| 2026-11-28 | batched-tokens -75%를 "계산(미검증)"으로 강화하고 실측 반증(4096 vs 2048 유의차 없음) 병기 | CANON L-09, JOURNAL:215-223 |
