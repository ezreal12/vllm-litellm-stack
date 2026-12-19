# SUMMARY — 2026-12 병목 리서치 한 페이지 요약

- 작성: w6(종합) · 2026-12-02
- 범위: w1~w5 산출물의 종합. 새 측정·실행은 0건이다.
- 기준: vLLM `v0.11.0` `b8b302c` (2025-10-10), RTX 5060 Ti 16GB(sm_120), “opencode 세션 5개 동시” [L28].

## 질문

이 요약은 “RTX 5060 Ti 16GB(sm_120) 한 장에서 opencode 세션 5개를 동시에 돌릴 때, 현재 구성에서 무엇이 병목이고 어떤 옵션이 성립하며 무엇을 먼저 결정해야 하는가”에 답한다. 요구가 3동시인지 5동시인지, 5동시라면 2k·15k·32k 중 어느 분포인지가 고정되지 않았다는 점을 전제로 둔다.

## 방법

w1~w5 산출물(A 요구·기준선, B vLLM 소스·기능, C 게이트웨이·압축·호환, D 모델·양자화·KV·증류, E 저장소·논문·하드웨어)을 재인용만 했다. 새 측정·서버 기동·docker·벤치마크·프로파일링·양자화·학습·증류 실행은 0건이며, 수치는 기존 원자료의 `파일:줄`과 `SOURCES.md` 전역 ID 로 고정했다.

## 근거

핵심 근거는 로컬 실측 [L01][L02][L03][L04][L08]과 vLLM `v0.11.0` `b8b302c` 소스 [V01][V04][V06][V07]·문서 [Q01][Q02][Q03][Q04]다. 5×32k TTFT 49.4s·큐 105s 는 [L01], 5×15k 급 21.3~21.4s 는 [L02], util 별 KV 풀 105,232/165,456 과 free 306 MiB 는 [L03][L04], fp8 KV 품질 붕괴 24/30→8/30 은 [L11] 및 `A-rejected.md` R4 다. 출처 ID 의 로컬 S# 대응은 `SOURCES.md` “로컬 S# 크로스워크”에 있다.

## 우리 환경 적용

우리 환경은 단일 16GB GPU·sm_120·AWQ baseline 이고 요구는 “opencode 세션 5개 동시” [L28]다. 따라서 5×32k 를 기본 약속으로 두지 않고, 요구 수치를 먼저 고정한 뒤 APC/shared prefix·prompt compaction·KV 오프로드를 순서대로 검토한다. fp8 KV 는 품질 손실(24/30→8/30) 때문에 1순위 실험에서 제외한다.

## 1. 문제

이 저장소의 동시성 요구가 세 곳에서 다르다. agentic-ide 목표는 “3 이상” (`docs/research/2026-11-agentic-ide/README.md:14`), infra 합격선은 “5 동시·32,768” [L13], JOURNAL 은 “opencode 세션 5개 동시” [L28]다. 5세션을 2k·15k·32k 중 어느 토큰 분포로 정의하느냐에 따라 KV·TTFT·큐 판정이 달라진다. 이 불일치를 고정하지 않으면 이후 실험은 모두 헛된다.

## 2. 기준선

| 워크로드 | TTFT | 큐 p95 | ITL p95 | KV/free | 출처 |
|---|---:|---|---:|---|---|
| 단일 웜 512/256 (C01, util0.70) | 154.779 ms | — | — | free 3,697 MiB | [L08] |
| 3동시 24k 명목 (C01, util0.70) | 약 5.8 s | — | 21.231 ms | KV 105,232 | [L08] |
| 5동시 24k→실토큰 14,924 (Instruct, util0.90, batch 2048) | 21.3~21.4 s | 5 s | 26.758 ms | KV peak 0.0911 | [L02][L10] |
| 5동시 24k (Q4, Instruct, util0.90) | 29.9 s p50 | — | 27.14 ms | KV 165,456·free 306 MiB | [L03] |
| 5동시 32k 실토큰 32,103 (Instruct, util0.90) | 49.39~49.40 s p50 | 57.5/105/105 s | 1,187.8~1,189.4 ms | KV usage 0.8666~0.9721 | [L01] |

- 5×15k·20s 는 21.3~21.4s 로 **1.3~1.4s 미달**한다. 20s 를 유지하려면 prefill/큐를 약 7% 줄여야 한다 [L02].
- 5×32k 는 TTFT 49.4s·큐 105s 다. shared prefix 로 KV 를 줄여도 이 지연은 별도 문제다 [L01].
- KV 풀은 util0.70 에서 105,232토큰, util0.90 에서 165,456토큰이다. util0.90 부하 후 free 는 306 MiB 로 G5(≥1,024 MiB)에 실패한다 [L04][L03].
- 5×32k KV 는 util0.70 + 공유 prefix S≥14,652 + 출력≤1k 라는 **산술 조건**에서만 들어간다. 현재 운영 설정(util0.90)에서는 불가다 [L04][L03].

## 3. 구성 요소 판정

| 요소 | 판정 | 근거 |
|---|---|---|
| vLLM 스케줄러 | 기본 `max_num_batched_tokens=2048`, `max_num_seqs=128`, policy `fcfs` | [V02][V16] |
| KV 관리 | `num_blocks = available_memory // page_size // num_layers`. util 기본 0.9 | [V06][V07] |
| APC | full block·부모 해시. prefill 만 줄이고 decode 는 안 줄임. V1 기본 on | [Q01][Q02] |
| attention 백엔드 | sm_120 bf16=FA2, fp8 KV=Triton. FlashInfer 는 강제 시만 | [V17][V18][V19] |
| KV fp8 | per-tensor 만. 용량 약 2배, **지연 이득 0** | [Q03] |
| AWQ | 현 baseline. AWQ 5.45GB + KV 8.81GiB ≈14.26GB 로 14.4GB 예산에 간신히 들어감 | [L20][L05] |
| 8-bit 가중치 | 8.71GB + KV 8.81GiB = 17.52GB > 14.4GB → 5×32k 와 공존 불가 | [L20] |
| 게이트웨이 cap5 | 5건 **수용**이지 5건 **동시 실행**이 아니다. 초과는 429, 큐 없음 | [L14][L15][L09] |
| compaction | 기본 16메시지·240자. 입력 토큰 −11.3%, 지연 개선 아님. tool_calls 손실 위험 | [L16]; `C-compaction.md:51-55` |
| tool 호환 | tool_calls 구조는 일치. `tool_choice` 기본 none·`parallel_tool_calls` 무시·`error.code:int` | [Q08]; `C-compat.md:44-46` |
| 모델 KV | Qwen3-4B 22.5GiB·Phi-4-mini 20GiB·Coder-3B 5.625GiB (5×32k, bf16) | [M02][M03][M01] |
| 라이선스 | Coder-3B 비상업. Qwen3/Phi 상업 가능. Gemma 증류 파생 주의 | [M10][M11] |
| 하드웨어 | sm_120 FP4/FP8 Tensor Core 존재. vLLM 0.11.0 sm_120 FP8/NVFP4 경로 미확인 | [H02][Q04][V20] |
| TP=2 | NVLink 없음 → PCIe. vLLM stable 은 PP 권장 | [H01][H07] |

## 4. 옵션 (상세: G-options)

| 옵션 | 효과 | 비용·위험 | 신뢰도 |
|---|---|---|---|
| O1 요구 완화(5×15k·25s 또는 5×2k·20s) | 현재 측정으로 성립 | 제품 약속 축소 | 높음 |
| O2 APC+shared prefix 계약 | prefill TTFT 감소(기존 콜드/웜 12배) [L19] | 공유 prefix 고정·eviction·prefill 만 | 중~높음 |
| O3 프롬프트 압축 | 입력 토큰 −11.3% [L16] | tool_calls 손실·품질 미측정 | 중간 |
| O4 KV 오프로드(CPU/disk) | KV 를 CPU/disk 로 이동해 GPU KV 회수 [L27][P05] | 0.11.0 네이티브 경로 없음·PCIe 지연 | 낮음. fp8 KV 는 24/30→8/30 로 기각(A-rejected R4) |
| O5 가중치 양자화 교체(INT8/FP8/NVFP4) | 8-bit 은 17.52GB 로 탈락 [L20] | 체크포인트 교체·커널 미확인 | 낮음 |
| O6 소형 모델 교체 | Coder-3B KV 5.625GiB [M01] | 라이선스·툴콜·KV가 4B에서 더 큼 [M02] | 낮음~중간 |
| O7 KV 압축·오프로드 | KIVI 2bit 등 용량 이득 [P05] | 0.11.0 네이티브 없음·오프로드 지연 | 낮음 |
| O8 TP=2/GPU 업그레이드 | 5090 32GB·6000 Ada 48GB [H08] | PCIe·전력·처리량 근거 없음 | 용량 중간, 속도 낮음 |
| O9 스케줄링·batch 튜닝 | TTFT↔ITL 트레이드오프 [V01] | batch 는 이미 개선 없음 [L02] | 낮음 |
| O10 엔진 교체 | SGLang/TensorRT-LLM 등 [R02][R03] | sm_120 검증 없음·실행 금지 | 낮음 |

## 5. 권고

1. **요구를 먼저 고정한다.** “5동시·프롬프트 p95 15k·TTFT p95 25s” 또는 “5동시·2k·20s”를 제품 문장으로 택한다. 20s 를 유지하려면 5×15k에서 1.3~1.4s 를 줄이는 별도 실험이 선행되어야 한다 [L02].
2. **5×32k 를 기본 약속으로 두지 않는다.** KV 산술 조건(util0.70·S≥14,652·출력≤1k)을 만족해도 TTFT 49s·큐 105s 가 남는다 [L01][L04].
3. **단기 구성은 AWQ 유지 + APC/shared prefix + prompt compaction + KV 오프로드 검토**이다. fp8 KV 는 품질 24/30→8/30 붕괴로 기각한다 [L11]; `A-rejected.md` R4. KV 오프로드는 0.11.0 네이티브 경로가 없어 보류다 [L27].
4. **NVFP4·KIVI/KVQuant·TP=2·GPU 구매는 보류**한다. 커널/경로/측정 근거가 없다 [Q10][P05][H07].
5. **품질 게이트를 붙인다.** FP8 KV 는 128k에서 91%→13% 붕괴 사례가 있다 [L26]. compaction 은 on/off 품질 비교 전 기본값을 낮추지 않는다 [L16].

## 6. 미해결

- 5세션의 실제 프롬프트 분포(2k/15k/32k)가 없다.
- 5×15k에서 20s 를 넘기기 위한 7% 개선 경로가 미확정이다.
- opencode 5세션의 shared prefix 길이·APC 적중률이 미측정이다.
- sm_120 에서 FP8 W8A8·NVFP4 커널의 실제 동작이 미확인이다(fp8 KV 는 품질로 기각).
- Llama-3.2-3B config(401), Gemma-3-4B 원본 config(401)가 미확보다.
- opencode 라이브 tool_calls(`tool_choice:auto`, `finish_reason`)가 미검증이다.
- LiteLLM 설치본과 main 의 전체 diff 가 미확인이다.
- 5×32k 부하의 실제 free·APC 적중률이 미측정이다.

## 7. 한계·반증·결정 영향

- **한계**: 이 요약의 모든 수치는 기존 측정·문서 재인용이다. 새 실험은 0건이다. 5×15k TTFT 는 실토큰 14,924 조건에서 유추한 추정이다.
- **반증**: 실제 요구가 3동시이면 5×15k/5×32k 판정은 요구 밖이다. 공유 prefix 가 12k 이하이면 5×32k KV 조건부 가능은 무너진다. 29.9s 가 콜드 영향이면 21.4s 쪽이 웜 값에 가까울 수 있다.
- **결정 영향**: 첫 결정은 요구 고정이다. 그 다음이 APC/shared prefix 계약과 KV 오프로드 검토다. fp8 KV 는 기각됐다(A-rejected R4). 5×32k·NVFP4·TP=2·GPU 구매는 요구 고정 뒤에 재평가한다.
