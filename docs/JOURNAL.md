# 프로젝트 일지 — 로컬 LLM 추론 서버 (2026-12-02~)

이 문서는 **2026-12-02 이후의 작업**만 기록한다.

- 이전 기록(2026-11-27~2026-12-02)은 레거시로 이동했다: `docs/legacy/JOURNAL-2026-11.md`.
- 기존 문헌의 `docs/JOURNAL.md:NNN` 인용은 **레거시 파일의 NNN행**을 가리킨다.
- 이 문서에는 새 작업의 목적·판정·적용·미적용·다음 시도만 남긴다.

---

## 0. 제품 정의와 범위

이 저장소의 제품은 **opencode·Claude Code 같은 클라이언트가 사용하는 LLM 추론 서버**다. 에이전트 하네스나 개발 도구가 아니다.

- **범위 안**: OpenAI 호환 API(`tool_calls`·스트리밍·에러 형식), 모델 선택·호환성 검증, 5동시 용량·TTFT·ITL·tok/s, KV/VRAM, 큐·백프레셔(429/503), 헬스·복구·워밍업, 키 관리.
- **범위 밖**: 에이전트 하네스 구축, 테스트 fixture·툴 프로토콜 개발, 모델의 편집 정확도·복구 행동 개선, E2E pass rate·세션 성공률, few-shot/프롬프트 튜닝.
- **KPI**: 5동시 성공률, TTFT p95, ITL p95, 스트림당 tok/s, VRAM free, 큐 대기 p95. E2E pass rate는 KPI가 아니다.
- **현재 운영 설정**: `Qwen/Qwen2.5-Coder-7B-Instruct-AWQ` (API 별칭 `local-7b`), util 0.90, `max_num_seqs 5`, batch 2048, 16-bit KV, 컨텍스트 32,768. 2026-12-03 교체 이력은 §11.
- **사용자 요구(확정)**: D01: 5동시, 프롬프트 p95 15,360 토큰, 출력 p95 1,024 토큰, TTFT p95 25초, 5개 모두 동시 생성.

---

## 1. 2026-12-02 리서치 라운드

### 1.1 목적

측정·실행 없이, 다음 세 갈래로 병목 해결책을 조사·분석한다.

1. 웹·최신 GitHub repo·논문 조사.
2. 우리가 쓰는 vLLM·LiteLLM 엔진 심층 분석.
3. 오픈소스 모델의 파인튜닝·양자화·증류 선택지.

### 1.2 수행 방식

- 리서치·분석만 수행했다. 서버 기동·벤치마크·프로파일링·양자화·학습·증류 실행은 0건.
- vLLM은 `v0.11.0` 태그, commit `b8b302cde434df8c9289a2b465406b47ebab1c2d`(2025-10-10) 기준.
- 모든 수치·기능 주장에 1차 출처를 붙이고, 원문 스냅샷을 `sources/`에 저장.
- 2라운드 검증: 1라운드에서 C1·C3·C4 실패, 수정 후 2라운드에서 6/6 PASS.

### 1.3 규모

| 항목 | 값 |
|---|---|
| 작업 태스크 | 1라운드 6개, 2라운드 2개 |
| 조건 검증자 | 1라운드 6명, 2라운드 6명 (조건 1개당 1명) |
| run-level 게이트 | 라운드당 1개 (조건 검증자 아님) |
| 동시 실행 상한 | 4 |
| 비용 | 1라운드 $1.29, 2라운드 $0.55, 합계 **$1.84** |
| 작업 시간 | 1라운드 15:32~16:58, 2라운드 17:07~17:43 |

### 1.4 산출물

- `docs/research/2026-12-bottleneck/INDEX.md` — A1~G4 30행.
- `SOURCES.md` — 108항목(L28+V21+Q15+M12+R8+P16+H8) + 로컬 S# 크로스워크.
- `SUMMARY.md` — 한 페이지 요약.
- `A-*`~`E-*` 23문서: 요구·기준선·shared prefix·기각 목록, vLLM 스케줄러/KV/prefill/APC/양자화/백엔드/metrics/issues, 게이트웨이/compaction/호환성, 모델/양자화/KV/증류/라이선스, 저장소/논문/하드웨어.
- `G-options.md` — 옵션 10개.
- `G-decisions.md` — 결정 10개, 미해결 12개.
- `CONTRADICTIONS.md` — 모순 12건.
- `SPOTCHECK.md` — 무작위 5개 출처 5/5 PASS.
- `URL-STATUS.md` — 고유 URL 98개 상태.
- `PROCESS.md`, `logs/w1.md`~`logs/w7b.md` — 작업 과정.
- `sources/` — vLLM 소스, 모델카드, 논문, 저장소, 하드웨어 스냅샷.
- 검증 체크리스트: `.opencode/state/verifier-team-r9/verify-01~06.md`, `.opencode/state/verifier-team-r9b/verify-01~06.md`.

---

## 2. 확정 결과

### 2.1 요구 불일치

- 목표: 동시 요청 **3 이상** (`docs/research/2026-11-agentic-ide/README.md:14`).
- 게이트: **5동시** (`:27`).
- 합격선: **5 동시·컨텍스트 32,768** (`infra/README.md:224`).
- 사용자 발언: **opencode 세션 5개 동시**.

이 숫자를 고정하지 않으면 실험 설계가 성립하지 않는다.

### 2.2 기준선

| 워크로드 | TTFT | 큐 p95 | ITL p95 | KV/free |
|---|---:|---|---:|---|
| 단일 웜 512/256 (C01, util 0.70) | 154.779 ms | — | — | free 3,697 MiB |
| 3동시 24k 명목 (C01, util 0.70) | 약 5.8 s | — | 21.231 ms | KV 105,232 |
| 5동시 24k→실토큰 14,924 (Instruct, util 0.90, batch 2048) | 21.3~21.4 s | 5 s | 26.758 ms | KV peak 0.0911 |
| 5동시 24k (Q4, Instruct, util 0.90) | 29.9 s p50 | — | 27.14 ms | KV 165,456·free 306 MiB |
| 5동시 32k 실토큰 32,103 (Instruct, util 0.90) | 49.39~49.40 s p50 | 57.5/105/105 s | 1,187.8~1,189.4 ms | KV usage 0.8666~0.9721 |

- 5×15k·20s는 21.3~21.4초로 **1.3~1.4초 미달**.
- 5×32k는 TTFT 49.4초·큐 105초.
- KV는 util 0.70에서 105,232토큰, util 0.90에서 165,456토큰.
- 5×32k KV는 util 0.70 + shared prefix **S≥14,652** + 출력≤1k 조건에서만 산술 가능.

### 2.3 엔진

- vLLM 기본: `max_num_batched_tokens=2048`, `max_num_seqs=128`, policy `fcfs`, util 0.9.
- APC: V1 기본 on, full block만 캐시, prefill만 줄이고 decode는 줄이지 않음.
- sm_120: bf16=FlashAttention2, fp8 KV=Triton. FlashInfer는 강제 시만.
- AWQ Marlin: 8.0/8.7/9.0 + PTX. sm_120 네이티브 SASS 없음.
- FP8/NVFP4: sm_120 전용 커널 존재. vLLM 0.11.0 실제 경로는 미확인.
- 게이트웨이 cap 5: 5건 **수용**이지 5건 동시 실행이 아님. 초과는 429, 큐 없음.
- compaction: 기본 16메시지·240자, 입력 토큰 −11.3%, `tool_calls` 손실 위험.

### 2.4 모델·라이선스

- 5×32k KV: Qwen2.5-Coder-3B **5.625GiB(비상업)**, Qwen3-4B 22.5GiB, Phi-4-mini 20GiB, Gemma-3-4B 21.25GiB.
- 8-bit 가중치 8.71GB + KV 8.81GiB = 17.52GB > 14.4GB 예산.
- 라이선스: Coder-3B 비상업, Qwen3/Phi 상업 가능, Gemma는 증류 파생 조항 주의.

### 2.5 미해결 12건

U01 프롬프트 분포, U02 7% 개선 경로, U03 shared prefix/APC 적중률, U04 sm_120 FP8/NVFP4 실동작, U05 Llama/Gemma config 401, U06 opencode 라이브 `tool_choice`, U07 LiteLLM diff, U08 5×32k 실측, U09 Gemma SWA, U10 8-bit 실제 바이트, U11 증류 회복률, U12 429 재시도 예산.

---

## 3. 적용 완료 / 미적용 보고

### 3.1 서버에 적용된 변경은 0건

이번 라운드는 리서치·분석이었고 서버 기동·설정 변경·배포를 금지했다. 현재 운영 상태는 그대로다: util 0.90, seqs 5, batch 2048, 16-bit KV, Instruct-AWQ. 성능 개선도 0이다.

### 3.2 적용 완료된 것과 성과

| 적용 항목 | 내용 | 성과 | 성과의 종류 |
|---|---|---|---|
| `AGENTS.md` | 제품=추론 서버, 하네스·pass rate는 범위 밖 | 하네스 작업에 시간을 쓰지 않는 기준 | 작업 방향 고정 |
| `docs/legacy/JOURNAL-2026-11.md` | 이전 일지 이동 | 과거 기록 보존·추적 | 기록 |
| `docs/JOURNAL.md` | 새 일지(이 문서) | 새 작업 기록 | 기록 |
| `docs/research/2026-12-bottleneck/` | 리서치 32문서+8로그+스냅샷 | 병목 수치·옵션·결정·미해결 확정 | 판정 근거 |
| `verifier-team-r9`·`r9b` | 12 체크리스트 | 6/6 PASS, 실패·수정 이력 보존 | 품질 검증 |

성과는 **성능 개선이 아니라 판정 근거**다. TTFT가 줄거나 처리량이 늘었다는 수치는 이번 라운드에 없다.

### 3.3 적용하지 않은 것과 사유

| 항목 | 하려던 것 | 적용하지 않은 사유 |
|---|---|---|
| util 0.70·seqs 5 | KV 여유 3,697 MiB | 실행 금지·운영 변경 승인 필요. 5×15k TTFT는 여전히 21.3~21.4초 |
| APC/shared prefix | prefill·KV 절감 | opencode 실제 prefix 길이·적중률 미측정(U03) |
| 프롬프트 압축 | 입력 토큰 −11.3% | 코드 16 vs 문서 8 불일치, `tool_calls` 손실 위험, 품질 미측정 |
| fp8 KV | KV 2배 | 품질 24/30→8/30 붕괴. 기각 |
| KV 오프로드 | GPU KV 회수 | vLLM 0.11.0 네이티브 경로 없음, PCIe 지연 |
| FP8/NVFP4 가중치 | 연산·메모리 절감 | sm_120 커널 경로 미확인, 8-bit은 17.52GB로 예산 초과 |
| 3B/4B 모델 | prefill 연산 감소 | Coder-3B 비상업, 4B는 KV 초과, Llama/Gemma config 401, 툴 품질 미검증 |
| TP=2/GPU 업그레이드 | 용량·속도 | NVLink 없음, 처리량 근거 없음, 비용 |
| 배치·스케줄링 튜닝 | TTFT/ITL 조정 | 배치 256~2048은 ITL 불변, 32768은 동시성 2.70x, priority는 ITL 769~830ms |
| 엔진 교체 | prefill 효율 | sm_120 검증 없음, 실행 금지 |
| 네이티브 tool calling 기본 | 에이전트 기본 모델 | Instruct 13/60(21.67%), Coder native 0회. 모델 선택과 함께 결정 |
| D01 요구 고정 | 5세션 수치 확정 | 기술 변경이 아니라 제품 결정. 사용자 입력 필요 |

---

## 4. 원문 요청 매핑

리서치 전 요청 원문:

> "이번 문제를 해결하기 위한 연구를 집중적으로 하려고 합니다. 웹에서 외부 자료나 최신 github 등의 repo를 조사하거나, 관련 논문을 조사하는 한편, 우리가 이용중인 LLM 엔진을 깊게 분석하여 해법을 찾거나, 오픈소스 LLM 모델을 파인튜닝/양자화하여 모델을 개발하는 방법까지도 선택지로 둘수있도록 하려고 합니다. 어떤 조사와 분석/리서치를 하면 될지 리스트를 보여주세요."

> "일단 이번 작업은 분석/조사/리서치입니다. 따라서, 뭔가를 실제로 측정하거나 구동해보는 측정 작업이나 실제 실험 작업은 리스트에서 제외해주세요."

| 요청 갈래 | 수행 | 산출물 | 확인 |
|---|---|---|---|
| 외부 자료·GitHub repo | 저장소 8, 이슈 12, URL 98 | `E-repos.md`, `B-issues.md`, `URL-STATUS.md` | vLLM·SGLang·TensorRT-LLM·lmdeploy·llama.cpp·LMCache·Mooncake·FlashInfer |
| 논문 | 16편 | `E-papers.md` | PagedAttention, Orca, Sarathi, DistServe, Mooncake, KIVI, KVQuant, StreamingLLM, AWQ, GPTQ, SmoothQuant, FP8, FlashInfer, RadixAttention, Gorilla, MiniLLM |
| 엔진 심층 분석 | vLLM v0.11.0 소스, LiteLLM | `B-*` 8문서, `C-*` 3문서 | 스케줄러·KV·prefill·APC·양자화·백엔드·metrics·이슈·게이트웨이·compaction·호환성 |
| 모델 개발 선택지 | 모델 7, 양자화 7, KV 7, 증류/QLoRA, 라이선스 | `D-*` 5문서 | 5×32k KV, 8-bit 예산, fp8 품질, 라이선스 |
| 문제 해결 | 요구·기준선·shared prefix·기각·옵션·결정 | `A-*` 4, `G-*` 2 | 병목 수치, 옵션 10, 결정 10, 미해결 12 |

### 용어

- **prefill**: 모델이 첫 토큰을 내기 전에 입력 전체를 읽고 계산하는 단계.
- **TTFT**: 첫 토큰까지 걸리는 시간.
- **KV 캐시**: 각 토큰의 attention 결과를 저장하는 메모리.
- **APC**: 같은 앞부분의 계산·KV를 재사용하는 기능.
- **양자화**: 가중치·KV를 낮은 비트로 저장해 메모리·연산을 줄이는 방법.
- **증류**: 큰 모델의 출력으로 작은 모델을 학습하는 방법.
- **TP**: 모델을 여러 GPU에 나눠 올리는 방법.

---

## 5. 이제 시도할 수 있는 것

### 5.1 서버를 바꾸지 않고

1. **D01 요구 고정(확정)**: D01: 5동시, 프롬프트 p95 15,360 토큰, 출력 p95 1,024 토큰, TTFT p95 25초, 5개 모두 동시 생성. 대안 B(5동시·프롬프트 p95 2,048·출력 p95 1,024·TTFT p95 20초)는 5×2k TTFT 미측정으로 보류/기각.
   - **측정 대조(2026-12-02)**: 전체 opencode DB 프롬프트 분포 p95 **16,204.5** tokens. D01 목표 15,360 대비 **미달**한다(관측이 목표보다 큼, **+844.5 tokens/+5.5%**). 5×15k TTFT **21.3~21.4초**는 TTFT p95 25초 충족, 즉 25초를 **충족**한다. 모집단은 `all_projects`이며 `local_llm` 한정 수치는 아직 없다(`docs/research/2026-12-bottleneck/H-opencode-distribution.md` §2·§6). 목표 5개 값은 변경하지 않는다. TTFT 개선은 주장하지 않는다.
2. **실제 opencode 프롬프트 분포 확인**: 로그에서 2k/15k/32k 분포를 읽는다.
3. **APC/shared prefix 계약 설계**: 시스템 프롬프트·툴 정의·첫 메시지의 바이트를 고정하는 규칙을 문서로 만든다.

### 5.2 실행 승인 후

4. **APC 적중률·TTFT 측정**: 공유 prefix 8k/12k/16k에서 `prefix_cache_hits/queries`, TTFT, KV 사용량.
5. **compaction on/off**: 16 vs 8, 입력 토큰·TTFT·`tool_calls` 보존·품질.
6. **5×15k·util 0.70 확인**: free 3,697 MiB, TTFT가 여전히 21초대인지.
7. **3B/4B 모델 평가**: Coder-3B(비상업), Qwen3-4B, Phi-4-mini의 prefill TTFT와 tool_calls 형식.

### 5.3 조건부

8. **FP8/NVFP4 커널 스모크**: vLLM 0.11.0이 sm_120 경로를 실제로 타는지.
9. **KV 오프로드**: 네이티브 경로가 생기면.
10. **TP=2/GPU**: 요구가 5×32k로 확정될 때만.

### 5.4 시도하지 말 것

- fp8 KV: 품질 24/30→8/30.
- 배치·우선순위 튜닝: ITL 불변, priority 악화.
- 5×32k 기본 약속: TTFT 49.4초·큐 105초.
- draft/ngram/backend 교체: 기각 또는 미지원.

### 5.5 권장 순서

1. D01 + 실제 프롬프트 분포(서버 변경 없음).
2. APC/shared prefix 측정.
3. compaction on/off.
4. 그래도 20초가 안 되면 3B 모델 평가.

---

## 6. 결정·미해결

- D01 요구 고정이 전제.
- D02 5×32k 기본 제외, D03 fp8 기각, D04 APC/shared prefix, D05 compaction 16 문서 합의, D06 모델 교체 보류, D07 NVFP4/KIVI/TP=2/GPU 보류, D08 opencode custom provider, D09/D10 계측 규칙.
- U01~U12는 `docs/research/2026-12-bottleneck/G-decisions.md`에 있다.

---

## 7. 원자료·레거시

- 리서치 원자료: `docs/research/2026-12-bottleneck/`.
- 1라운드 체크리스트: `.opencode/state/verifier-team-r9/verify-01~06.md`.
- 2라운드 체크리스트: `.opencode/state/verifier-team-r9b/verify-01~06.md`.
- 레거시 일지: `docs/legacy/JOURNAL-2026-11.md`.
- 기존 문헌의 `docs/JOURNAL.md:NNN` 인용은 레거시 파일의 NNN행을 가리킨다.

---

## 정정 이력

| 날짜 | 내용 | 근거 |
|---|---|---|
| 2026-12-02 | 새 일지 신설. 이전 일지를 `docs/legacy/JOURNAL-2026-11.md`로 이동 | 사용자 지시 |
| 2026-12-02 | 리서치 라운드 1·2, 적용/미적용, 요청 매핑, 시도 목록 기록 | `docs/research/2026-12-bottleneck/`, `verifier-team-r9b/` |
| 2026-12-02 | 1단계 적용: D01 확정, 분포 772세션·22,511요청·p95 16,204.5, APC 계약, C1–C6 PASS | `docs/product-requirements.md`, `H-opencode-distribution.md`, `H-stage1-completion.md`, `verifier-team-stage1-r3/r4` |


---

## 8. 1단계 적용 상세 (2026-12-02)

이 절은 §5.1의 1단계 3개 항목을 실제로 적용한 결과를 기록한다. 서버 설정은 바꾸지 않았다. 모든 수치는 이번 작업에서 확인한 값이다.

### 8.1 D01 제품 요구 고정

- 확정 문장: `D01: 5동시, 프롬프트 p95 15,360 토큰, 출력 p95 1,024 토큰, TTFT p95 25초, 5개 모두 동시 생성.`
- 기록 위치:
  - `AGENTS.md:12`
  - `docs/product-requirements.md:7`
  - `docs/JOURNAL.md:19` (§0), `docs/JOURNAL.md:185` (§5.1)
- 대안 B(`5동시·프롬프트 p95 2,048·출력 p95 1,024·TTFT p95 20초`)는 `5×2k TTFT 미측정`으로 보류/기각했다.
- `AGENTS.md`의 `컨텍스트 분포는 미정의` 문구를 제거했다.
- 검증: **C1 PASS** (`.opencode/state/verifier-team-stage1-r3/verify-01.md`).

### 8.2 실제 opencode 프롬프트 분포

- 원천: `C:\Users\<user>\.local\share\opencode\opencode.db` (읽기 전용).
- 산출물:
  - `docs/research/2026-12-bottleneck/H-opencode-distribution.md`
  - `docs/research/2026-12-bottleneck/data/opencode_distribution.json`
- 표본: **772세션**, **22,511요청**, 기간 2026-11-28 ~ 2026-12-02.
- **p50 1,066.0 토큰**, **p95 16,204.5 토큰**.

| 프롬프트 토큰 구간 | 요청 수 | 비율 |
|---|---:|---:|
| 2,048 이하 | 15,722 | 69.84% |
| 2,049–8,191 | 4,739 | 21.05% |
| 8,192–15,359 | 873 | 3.88% |
| 15,360–32,767 | 463 | 2.06% |
| 32,768 이상 | 714 | 3.17% |

- D01 목표 15,360 대비 p95는 **+844.5 토큰(+5.5%) 높다**. 따라서 D01 기록에는 `미달`로 표기했다.
- 5×15k TTFT **21.3~21.4초**는 TTFT p95 25초를 **충족**한다. 20초 목표에는 1.3~1.4초 미달한다. 이 TTFT는 **기존 기준선 측정을 인용한 값**이며, 이번에 새로 부하 테스트를 하지 않았다.
- 모집단은 `all_projects`다. `local_llm` 한정 p95는 아직 없어서 완료 보고서의 분포 항목은 **CONDITIONAL**로 기록했다.
- 검증: **C2 PASS** (`.opencode/state/verifier-team-stage1-r3/verify-02.md`).

### 8.3 APC/shared prefix 고정 바이트 계약

- `docs/prompt-policy.md:101` 이하에 `APC/shared prefix 고정 바이트 계약` 절을 추가했다.
- `docs/research/2026-12-bottleneck/prefix-manifest.json`와 `docs/research/2026-12-bottleneck/scripts/check_prefix_contract.py`를 추가했다.
- `check_prefix_contract.py --self-test`: `positive: match` / `negative: changed`, exit 0.
- `fixed_region_sha256` = `8dcf37ef4a1aa238daaa31f539dbecee753e0c30ccafa534580cf3235d394846`.
- 실제 APC 적중률·TTFT 효능은 Stage 2 ID 4에서 측정한다. 이번에는 계약의 정합성만 확인했다.
- 검증: **C3 PASS** (`.opencode/state/verifier-team-stage1-r3/verify-03.md`).

### 8.4 완료·가치·결정 보고서

- `docs/research/2026-12-bottleneck/H-stage1-completion.md`에 3개 항목, 가치 3행, 사용자 결정 3행, 범위 증거를 기록했다.
- 판정 요약: D01 PASS, 분포 CONDITIONAL(all_projects 한정), APC PASS.
- 검증: **C4 PASS** (`.opencode/state/verifier-team-stage1-r3/verify-04.md`).

### 8.5 검증 결과

| COND | 판정 | 체크리스트 |
|---|---|---|
| C1 | PASS | `.opencode/state/verifier-team-stage1-r3/verify-01.md` |
| C2 | PASS | `.opencode/state/verifier-team-stage1-r3/verify-02.md` |
| C3 | PASS | `.opencode/state/verifier-team-stage1-r3/verify-03.md` |
| C4 | PASS | `.opencode/state/verifier-team-stage1-r3/verify-04.md` |
| C5 | PASS | `.opencode/state/verifier-team-stage1-r4/verify-05.md` |
| C6 | PASS | `.opencode/state/verifier-team-stage1-r3/verify-06.md` |

- 조건 검증자: 라운드 3 6명 + 라운드 4 1명 = **7명**.
- 엔진 run-level gate는 라운드마다 1개 있었고, 조건 검증자가 아니다.
- 라운드 3 비용 $0.29, 라운드 4 비용 $0.12. 실패한 라운드 1·2는 계획/대기 문제였고 산출물은 보존했다.

### 8.6 적용하지 않은 것

- `local_llm` 한정 p95: 이번 분포는 `all_projects`다. 프로젝트 필터는 별도 DB 읽기 1회가 필요하다.
- 새 TTFT 부하 테스트: 1단계 항목 1은 결정, 2는 로그 분석, 3은 계약 설계다. 새 부하 테스트는 1단계 항목에 포함되지 않는다.
- Stage 2 ID 4–10: 서버 실행·설정 변경·GPU 작업이 필요하다.
  - 4 APC 적중률·TTFT: vLLM metrics와 5세션 부하 필요.
  - 5 compaction on/off: LiteLLM 훅 활성화·재기동 필요. 코드 16 vs 문서 8 불일치, `tool_calls` 손실 위험.
  - 6 5×15k·util 0.70: 서버 설정 변경과 부하 실험 필요.
  - 7 3B/4B 모델: 모델 기동·라이선스·툴 품질 확인 필요.
  - 8 FP8/NVFP4: GPU 커널 스모크 필요. sm_120 경로 미확인.
  - 9 KV 오프로드: vLLM 0.11.0 네이티브 경로 없음, PCIe 지연.
  - 10 TP=2/GPU: GPU 2장·NVLink·비용 필요.
- 채택하지 않은 것: fp8 KV(품질 24/30→8/30), 배치·우선순위 튜닝(ITL 불변/악화), 5×32k 기본 약속(TTFT 49.4초·큐 105초), 엔진 교체(sm_120 미검증), 네이티브 tool calling 기본(Instruct 13/60, Coder 0).
- 서버 변경은 0건이다. vLLM/LiteLLM 재기동, 설정 변경, HTTP 호출은 하지 않았다.

### 8.7 사용자 결정

1. D01 프롬프트 p95 목표 15,360 유지 vs 관측 16,204.5로 조정.
2. `local_llm` 한정 재추출 승인 여부.
3. APC/shared prefix 계약을 클라이언트 요구로 채택할지.
4. 이번 산출물의 커밋·푸시 범위.

### 8.8 산출물

- `docs/product-requirements.md`
- `docs/prompt-policy.md`
- `docs/research/2026-12-bottleneck/H-opencode-distribution.md`
- `docs/research/2026-12-bottleneck/H-stage1-completion.md`
- `docs/research/2026-12-bottleneck/data/opencode_distribution.json`
- `docs/research/2026-12-bottleneck/prefix-manifest.json`
- `docs/research/2026-12-bottleneck/scripts/opencode_distribution.py`
- `docs/research/2026-12-bottleneck/scripts/check_prefix_contract.py`
- `.opencode/state/verifier-team-stage1-r3/verify-01~06.md`
- `.opencode/state/verifier-team-stage1-r4/verify-05.md`

---

## 9. 2단계 실행 상세 (2026-12-03)

이 절은 §5.2·§5.3의 Stage 2(ID4–ID10)를 실제로 측정한 결과를 기록한다. 서버 설정·운영 기본값은 영구 변경하지 않았고, D01 5개 값도 바꾸지 않았다. PASS/FAIL/BLOCKED는 Verifier-Team-Member가 원자료를 직접 읽고 판정했으며 작업자 자기보고를 증거로 쓰지 않았다.

### 9.1 판정 요약

| ID | 실험 | 핵심 수치 | 판정 | 채택 |
|---|---|---|---|---|
| 4 | APC 적중률·TTFT (8k/12k/16k) | 16k cold→warm p95 **6,415.74→241.42 ms(−96.24%)**, warm hits **163,040**, ratio **0.9976** | **PASS** | APC 기본 on 유지(변경 없음) |
| 5 | compaction on/off (16 vs 8) | ON8 fixture **340 vs 559(−39.2%)**, tool_calls **18/18**, 품질 **10/10 ×3** | **PASS (ON8)** | tool_calls 수정 코드 채택, 기본 N=**16 유지**, 8은 파일럿 후보 |
| 6 | 5×15k · util 0.70 | 성공 **15/15**, free **3,480 MiB**, KV peak **73.59%**, TTFT p95 **28,698.31 vs 28,666.25 ms** | **FAIL (D01 미달)** / G3 상대조건 PASS | 미채택(util 0.90 원복) |
| 7 | 3B/4B 모델 | Coder **3,005 ms/1.93x/tool_calls 0**; Qwen3 **4,436 ms/1.31x/1**; Phi **3,542 ms/1.64x/1** | **PASS (G4 스크리닝)** | 미채택(모델 교체 범위 밖) |
| 8 | fp8 KV 스모크 (sm_120) | fp8 부팅, **Triton V1**, health 200, **3/3** 유효 | **PASS (스모크)** | 미채택(D03 fp8 KV 기각 유지) |
| 9 | KV 오프로드 | `--kv-offloading-size`·`OffloadingConnector` 없음 | **BLOCKED** | 미채택 |
| 10 | TP=2 / GPU 2장 | GPU **1장**(RTX 5060 Ti) | **BLOCKED** | 미채택 |

합계: PASS 4 (ID4·5·7·8) / FAIL 1 (ID6) / BLOCKED 2 (ID9·10).

### 9.2 검증 결과

| COND | 판정 | 체크리스트 | 범위 |
|---|---|---|---|
| G1 | PASS | `.opencode/state/verifier-team-stage2-r1/verify-05.md` | ID4 APC 16k 7% 임계 |
| G2 | PASS | `.opencode/state/verifier-team-stage2-r1/verify-06.md` | ID5 compaction(ON8) |
| G3 | PASS | `.opencode/state/verifier-team-stage2-r1/verify-07.md` | ID6 5×15k util 0.70 상대조건 |
| G4 | PASS | `.opencode/state/verifier-team-stage2-r1/verify-08.md` | ID7 3B/4B 스크리닝 |

- ID6은 G3 상대조건(success·free·0.90 대비 TTFT)은 PASS지만, 계획 ID6의 D01 절대 기준(TTFT p95 ≤ 25,000 ms)은 **FAIL**이다. 두 판정을 합치지 않는다.
- ID8–ID10은 조건부 원자료(`data/stage2/conditional/`)를 이 통합 Task에서 다시 읽어 확인했다. 정식 재판정은 Verifier-Team-Member 몫이다.

### 9.3 D01 불변

- D01 문장은 §0과 §8.1 그대로다: `5동시, 프롬프트 p95 15,360 토큰, 출력 p95 1,024 토큰, TTFT p95 25초, 5개 모두 동시 생성.`
- 이번 작업은 D01 값을 변경하지 않았다. ID6의 TTFT 25초 미달은 결과로 기록하되 목표값은 유지한다.

### 9.4 운영 변경 상태

- model·`GPU_MEM_UTIL`·KV dtype·slots·batch **변경 없음**: `Qwen/Qwen2.5-7B-Instruct-AWQ`, util **0.90**, KV **bf16(auto)**, seqs **5**, batch **2048**.
- ID6 util 0.70, ID7 후보 모델, ID8 fp8 KV는 모두 임시 실험 후 원복했다. 최종 `docker compose ps` vllm healthy + `phase2_check.py` 10/10 exit 0.
- ID5에서 발견된 tool_calls 손실 결함은 `infra/litellm/history_compaction.py`에서 수정·배포됐다(module sha `db5835…3af`). 기본 N=16·240자는 그대로다.
- 따라서 measured config 변경 없음 → `infra/README.md`는 수정하지 않는다(**no production change**).

### 9.5 사용자 결정 대기

1. compaction 기본값을 16으로 유지할지, 8을 파일럿할지(장기 세션 품질 미측정).
2. ID6 TTFT 28.6 s를 줄일 경로(prefill/스케줄링)를 다음 단계로 잡을지.
3. ID7 후보(Qwen3-4B/Apache, Phi-4-mini/MIT)를 5×15k 동시 적재 실패에도 검토할지.
4. Stage 2 산출물의 커밋·푸시 범위.

### 9.6 산출물

- `docs/research/2026-12-bottleneck/H-stage2-completion.md`
- `docs/research/2026-12-bottleneck/H-stage2-execution-manifest.md`
- `docs/research/2026-12-bottleneck/H-stage2-coverage-matrix.md`
- `docs/research/2026-12-bottleneck/H-stage2-{apc,compaction,util070,models-coder3b,models-qwen3-4b,models-phi4mini,conditional,preflight,plan-evidence}.md`
- `docs/research/2026-12-bottleneck/data/stage2/`
- `.opencode/state/verifier-team-stage2-r1/verify-05~08.md`
- `docs/prompt-policy.md` (compaction 상태·N 갱신)

---

## 10. 2단계 결과 상세 보고 (2026-12-03)

이 절은 §9의 요약을 대체하지 않는다. 같은 실행(`run_inst_af82cb368efc40538611_64`)의 명령·원자료·수치·한계를 더 자세히 남긴다. 이 절 작성은 사용자 지시에 따라 서브에이전트 없이 직접 수행했다. 커밋·푸시도 같은 지시로 직접 수행한다.

### 10.1 실행 범위

- Stage 2 §5.2 ID4–ID7을 실제 실행·측정했다.
- Stage 2 §5.3 ID8–ID10은 환경 가능 범위에서 스모크/차단 증거를 남겼다.
- 서버 운영 기본값(model·util·KV dtype·slots·batch)은 영구 변경하지 않았다.
- D01 5개 값은 변경하지 않았다.
- PASS/FAIL/BLOCKED는 `.opencode/state/verifier-team-stage2-r1/verify-01.md`~`verify-12.md`의 Verifier-Team-Member가 원자료를 직접 읽고 판정했다.
- 조건 검증자는 12명, 엔진 run-level gate는 1개였다. gate는 조건 검증자가 아니다.
- Task 23개(작업 11 + 조건검증 12), 1라운드, 비용 $1.96, 실제 소요 약 4시간 22분.

### 10.2 실행 환경

| 항목 | 값 |
|---|---|
| GPU | NVIDIA GeForce RTX 5060 Ti 16,311MiB, compute capability 12.0 |
| 모델 | `Qwen/Qwen2.5-7B-Instruct-AWQ` |
| served model name | `local-7b` |
| vLLM | `vllm/vllm-openai:v0.11.0` |
| max-model-len | 32,768 |
| max-num-seqs | 5 |
| max-num-batched-tokens | 2,048 |
| gpu-memory-utilization | 0.90 |
| KV dtype | 16-bit (`kv_cache_dtype=auto`, `dtype=torch.float16`) |
| APC | on |
| gateway | LiteLLM, `max_parallel_requests=5` |
| git SHA | `f04d2acd3fa3bf2e989a9663f6c40e72d4266ec4` |

중요한 환경 발견:

- `localhost`는 IPv6 `::1`로 해석되며 요청당 약 21.3초를 추가했다.
- gateway `127.0.0.1`은 350ms/53ms, gateway `localhost`는 21,266ms/21,313ms였다.
- vLLM direct `127.0.0.1`은 40ms/52ms, vLLM direct `localhost`는 21,341ms/21,331ms였다.
- 따라서 기존 21.3~21.4초 baseline은 모델의 prefill 속도가 아니라 주소 스톨이었을 가능성이 있다. 기존 baseline과 이번 수치를 직접 비교하지 않았다.
- 이후 모든 측정은 `127.0.0.1`을 사용했다.

### 10.3 적용 완료

#### 10.3.1 compaction 코드 수정

`infra/litellm/history_compaction.py`를 수정했다.

- 기존 `_flatten`은 `content`만 읽어 assistant 메시지의 `tool_calls`를 요약에서 버렸다.
- `_render_message`와 `_render_tool_calls`를 추가해 tool call의 `name`과 `arguments`를 요약에 포함했다.
- 요약 절단을 뒤 240자만 남기는 방식에서 head+tail 방식으로 바꿨다.
- 단위 테스트: 수정 전 16/8 모두 canary `ALPHA-7`과 tool name 소실(FAIL), 수정 후 두 설정 모두 보존(PASS).
- E2E: 수정 전 `{"order_id":1001}`(canary 없음), 수정 후 `ALPHA-7` 보존.
- 3회 반복: tool_calls 18/18, 멀티턴 4/4×3, 측정 가능 품질 10/10×3.
- module sha: `db5835…3af`.

#### 10.3.2 문서·정책

- `docs/JOURNAL.md`에 §9와 이 §10을 기록했다.
- `docs/prompt-policy.md`의 compaction 상태를 실제 구현과 맞췄다. 기본 N=16, N=8은 파일럿 후보로 기록했다.
- `docs/research/2026-12-bottleneck/H-stage2-completion.md`에 통합 완료 보고를 작성했다.
- `H-stage2-execution-manifest.md`에 ID별 명령·시각·원자료 경로·git SHA·스크립트 SHA-256을 기록했다.
- `H-stage2-coverage-matrix.md`에 ID별 필수 지표를 모두 채웠다. 값이 없으면 N/A 사유를 적었다.
- `H-stage2-apc.md`, `H-stage2-compaction.md`, `H-stage2-util070.md`, `H-stage2-models-coder3b.md`, `H-stage2-models-qwen3-4b.md`, `H-stage2-models-phi4mini.md`, `H-stage2-conditional.md`, `H-stage2-restore.md`를 작성했다.

#### 10.3.3 측정 도구

`infra/scripts/measure_5stream_v3.py`를 추가했다.

- `vllm:prefix_cache_hits`와 `vllm:prefix_cache_queries`를 파싱한다.
- 고정 shared prefix와 가변 tail nonce를 만든다.
- cold cache reset을 수행한다.
- 원자료 JSON에 command·timestamp·config·git_sha·script_sha256을 기록한다.

#### 10.3.4 운영 설정

다음 값은 실험 후 모두 원복했다.

- model `Qwen/Qwen2.5-7B-Instruct-AWQ`
- served model name `local-7b`
- max-model-len 32,768
- max-num-seqs 5
- max-num-batched-tokens 2,048
- gpu-memory-utilization 0.90
- KV dtype 16-bit

최종 확인: `docker compose ps` vllm healthy, litellm Up, prometheus Up. `phase2_check.py` 10/10 PASS exit 0. `config-snapshot.json` `all_expected_match=true`.

### 10.4 ID4 — APC 적중률·TTFT

명령 요지:

```text
python infra/scripts/measure_5stream_v3.py --streams 5 --prompt-tokens {8192,12288,16384} --repeats 3 --cold-reset --out ...
```

원자료:

- `data/stage2/apc/apc_8192.json`
- `data/stage2/apc/apc_12288.json`
- `data/stage2/apc/apc_16384.json`
- `data/stage2/apc/endpoint-probe.json`

측정값:

| 프롬프트 | 실제 토큰 | cold TTFT p95 | warm TTFT p95 | 감소율 | warm hits | hit ratio | KV peak | 성공 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 8k | 8,153 | 2,927.70ms | 185.44ms | −93.67% | 81,760 | 0.9962 | 0.0557 | 15/15 |
| 12k | 12,221 | 4,559.17ms | 253.49ms | −94.44% | 122,400 | 0.9971 | 0.0803 | 15/15 |
| 16k | 16,289 | 6,415.74ms | 241.42ms | −96.24% | 163,040 | 0.9976 | 0.1042 | 15/15 |

16k 상세:

- cold hits 65,232 → warm hits 163,040.
- warm queries 163,426.
- cold hit ratio 약 0.798은 5개 스트림 중 1개가 prefill을 끝내면 나머지 4개가 재사용하기 때문이다.
- 판정: G1 PASS. warm p95 241.42ms ≤ 20,000ms, hits 증가, 16k 개선 96.24% ≥ 7%.
- APC는 원래 on이었고 엔진 플래그를 바꾸지 않았다(`changed_engine_flags=[]`).

한계:

- cold/warm 비교는 같은 실행 내부 값이다. 기존 21.3초 baseline과 직접 비교하지 않았다.
- 21.3초는 `localhost` 스톨과 겹칠 수 있다.

### 10.5 ID5 — compaction on/off

명령 요지:

```text
run_matrix.py --setting {off,on16,on8} --repeats 3 --out ...
```

추가로 compose override, `docker cp`, `docker start`, 원복 후 `phase2_check.py`를 수행했다.

원자료:

- `data/stage2/compaction/matrix_off.json`
- `data/stage2/compaction/matrix_on16.json`
- `data/stage2/compaction/matrix_on8.json`
- `data/stage2/compaction/summary.json`
- `data/stage2/compaction/unit_toolcall_preserve*.json`
- `data/stage2/compaction/canary_before_fix.json`
- `data/stage2/compaction/canary_after_fix.json`

입력 토큰:

| 축 | OFF | ON·16 | ON·8 | OFF→ON8 |
|---|---:|---:|---:|---:|
| fixture 22메시지 | 559 | 528 (−5.6%) | 340 (−39.2%) | −39.2% |
| toolcall 6항목 | 809 | 778 (−3.8%) | 590 (−27.1%) | −27.1% |
| multiturn 4항목 | 598 | 463 (−22.6%) | 275 (−54.0%) | −54.0% |

품질·tool_calls:

- tool_calls: 6/6 ×3 = 18/18 (전 설정).
- 멀티턴: 4/4 ×3 (전 설정).
- 측정 가능 품질: 10/10 ×3.
- canary `ALPHA-7`: 3/3 보존.

TTFT:

- fixture: 825.75ms → 614.68ms
- toolcall: 280.6ms → 194.72ms
- multiturn: 231.58ms → 126.23ms
- warm p95: 42.93–65.33ms로 설정 간 노이즈.

판정:

- G2 PASS(ON8). ON8이 토큰 10% 이상 감소, tool_calls 100% 보존, 품질 −1 이내, TTFT +5% 이내를 충족했다.
- ON16 단독은 fixture −5.6%, toolcall −3.8%로 10% 기준 미달이다.
- 운영 기본값은 N=16 유지, N=8은 파일럿 후보로 남겼다.

한계:

- needle 3문항은 33,192 input tokens > `max_model_len=32768`로 전 설정 HTTP 400 BLOCKED/미측정.
- 긴 프롬프트 TTFT 이득과 30+ 메시지 장기 세션 품질은 미측정.

### 10.6 ID6 — 5×15k·util 0.70

명령 요지:

```text
run_direct_vllm.py --streams 5 --prompt-tokens 15360 --repeats 3 ...
```

APC off로 측정했다. 5개 요청이 각각 15,360토큰 KV를 모두 차지하는 worst-case다.

원자료:

- `data/stage2/util070/util070_15k_apcoff.json`
- `data/stage2/util070/util070_apcoff_free10s.json`
- `data/stage2/util070/util090_baseline_15k_apcoff.json`
- `data/stage2/util070/util090_apcoff_free10s.json`
- `data/stage2/util070/experiment_summary.json`

측정값:

| 항목 | util 0.70 | util 0.90 |
|---|---:|---:|
| 5×15,360×3 성공 | 15/15 | 15/15 |
| TTFT p95 (worst) | 28,698.31ms | 28,666.25ms |
| ITL p95 (worst) | 782.25ms | 767.31ms |
| tok/s 합계 | 23.96–27.27 | 25.60–26.47 |
| KV peak | 73.59% | 47.03% |
| KV 풀 | 105,232토큰 | 164,880토큰 |
| 부하 10초 후 free | 3,480MiB | 176MiB |
| queue p95 | 30.0s | 30.0s |

판정:

- G3 상대조건 PASS: 5/5 성공, free ≥ 1,024MiB, TTFT가 util 0.90 대비 +0.11%로 5% 이내.
- D01 절대 기준 FAIL: TTFT p95 28,698ms > 25,000ms.
- util 0.70은 free를 3,480MiB로 늘렸지만 TTFT를 개선하지 않았다.
- 원인은 util이 아니라 `max-num-batched-tokens=2048` chunked prefill 직렬화다.
- 기존 free 3,697MiB 주장은 3,480MiB로 근사 재현됐다(−5.9%).
- 채택하지 않았고 util 0.90으로 원복했다.

한계:

- 출력 p95 1,024토큰 조건은 미측정.
- APC-on disjoint 15k 조건은 미측정.

### 10.7 ID7 — 3B/4B 모델

모든 후보는 `max-num-seqs=1`로 측정했다. 5×15k는 동시 실행이 아니라 순차 실행이다.

원자료:

- `data/stage2/models/coder3b/`
- `data/stage2/models/qwen3-4b/`
- `data/stage2/models/phi4mini/`
- baseline: `data/stage2/models/coder3b/baseline7b_15k.json`

측정값:

| 후보 | 15k cold p95 | 7B 대비 | native tool_calls | 라이선스 | 5×15k KV 산술 | boot | 부하 후 free |
|---|---:|---:|---:|---|---:|---:|---:|
| Coder-3B | 2,990.76ms (p50 3,005.22) | 1.93x | 0 | Qwen Research(비상업) | 8.42 / 14.34GiB (적재 가능) | 164.6s | 338MiB |
| Qwen3-4B | 4,436.12ms | 1.31x | 1 | Apache-2.0 | 18.07 / 14.34GiB (초과) | 253.9s | 376MiB |
| Phi-4-mini | 3,541.76ms | 1.64x | 1 | MIT | 16.512 / 14.336GiB (초과) | 220.3s | 368MiB |
| 7B baseline | 5,796.01ms | 1.00x | — | Apache-2.0 | 8.75GiB(5×32k) | — | — |

판정:

- G4 스크리닝 PASS: boot 3/3, tool_calls 2/3, min cold TTFT 2,990.76 ≤ 7B×0.80 = 4,636.81ms.
- Coder-3B는 tool_calls 0·비상업으로 후보 FAIL.
- Qwen3-4B와 Phi-4-mini는 tool_calls 1로 스크리닝 PASS이나 5×15k 동시 적재 FAIL.
- 5×15k 순차 실행은 세 후보 모두 5/5 성공했지만 p95 TTFT 33~35초였다. 동시 실행 성능이 아니다.
- 모델 교체는 채택하지 않았다. 7B 스택을 원복했다.

한계:

- seqs=5 동시 TTFT/KV peak, tool_calls 반복 성공률은 미측정.
- Coder-3B는 APC off, Qwen/Phi는 APC on으로 콜드끼리 비교했다.

### 10.8 ID8–ID10 — 조건부

#### ID8 FP8 KV 스모크

- `--kv-cache-dtype fp8`로 별도 컨테이너 부팅 성공.
- `Using fp8 data type to store kv cache` 로그 확인.
- attention backend: Triton(V1).
- health 200, 66.28초.
- KV 8.81GiB / 329,760토큰.
- 프롬프트 3개 모두 HTTP 200, 유효 출력 `OK`, `4`, `Red`.
- 판정: PASS(스모크). 정확도·TTFT/ITL 이득은 미측정.
- 채택하지 않음. D03의 FP8 KV 기각(품질 24/30→8/30) 유지.

#### ID9 KV 오프로드

- `--kv-cache-dtype` 있음.
- `--cpu-offload-gb` 있음. 이것은 가중치 오프로드다.
- `--kv-transfer-config` 있음. 커넥터 설정이다.
- `--kv-offloading-size` 없음.
- `OffloadingConnector` 없음.
- `kv-offloading` 없음.
- 판정: BLOCKED. v0.11.0 네이티브 KV 오프로드 경로 부재.

#### ID10 TP=2 / GPU 2장

- `nvidia-smi -L`: GPU 1장, `GPU 0: NVIDIA GeForce RTX 5060 Ti`.
- `nvidia-smi topo -m`: 두 번째 GPU 없음.
- 판정: BLOCKED. `--tensor-parallel-size 2` 기동 불가.
- GPU 구매·5×32k 기본 약속은 결정하지 않았다.

### 10.9 검증 결과

| COND | 범위 | 판정 | 체크리스트 |
|---|---|---|---|
| C1 | ID4–ID10 실행 완전성 | PASS | `.opencode/state/verifier-team-stage2-r1/verify-01.md` |
| C2 | 방법론·반복·baseline | PASS | `verify-02.md` |
| C3 | 원자료·manifest·수치 정합성 | PASS | `verify-03.md` |
| C4 | coverage matrix 빈 셀 0 | PASS | `verify-04.md` |
| G1 | APC 16k 7% 임계 | PASS | `verify-05.md` |
| G2 | compaction ON8 | PASS | `verify-06.md` |
| G3 | util 0.70 상대조건 | PASS | `verify-07.md` |
| G4 | 3B/4B 스크리닝 | PASS | `verify-08.md` |
| C5 | ID8–ID10 증거 | PASS | `verify-09.md` |
| C6 | 복구·phase2 | PASS | `verify-10.md` |
| C7 | JOURNAL·prompt-policy·D01 | PASS | `verify-11.md` |
| C8 | 무부작용·보안 | PASS | `verify-12.md` |

- 12/12 조건 PASS. Task 23/23 done.
- `vs_view(mode=report)` 보고 가능: 예.
- phase2_check.py 10/10 PASS exit 0.
- config-snapshot all_expected_match=true.
- 실행 중 guard 차단 17건, 개입 49건은 모두 redirect/retry로 해소했다.
- 총 서브에이전트 task는 23개(작업 11 + 검증 12)다. 동시 실행은 10개 이하로 제한했다.

### 10.10 보안·기술 발견

#### 10.10.1 API 키 평문 노출

- vLLM 0.11.0 기동 로그의 non-default args에 `--api-key` 값이 평문으로 출력됐다.
- `data/stage2/models/coder3b/coder3b_8k.json`의 command 필드는 `--api-key ***`로 마스킹했다. 재스캔 `remaining_secret_patterns=0`.
- `data/stage2/util070/vllm_boot_log_sanitized.log`를 만들고 잔여 키 패턴 0을 확인했다.
- 권고: 노출 이력이 있는 키를 회전한다. vLLM 로그에서 `--api-key`를 마스킹하거나 로그 접근을 제한한다.

#### 10.10.2 localhost 21.3초

- gateway 127.0.0.1 350/53ms vs localhost 21,266/21,313ms.
- vLLM 127.0.0.1 40/52ms vs localhost 21,341/21,331ms.
- 기존 21.3~21.4초 baseline은 주소 스톨이었을 가능성이 있다. D01 baseline 재측정이 필요하다.

#### 10.10.3 compaction tool_calls 손실

- 기존 코드는 오래된 tool call을 요약에서 버렸다.
- 수정 후 name+arguments 보존, canary 3/3, E2E `ALPHA-7` 확인.
- 이 수정은 운영 모듈에 반영됐다.

#### 10.10.4 5×15k worst-case

- APC off, 5×15,360, KV 76.8k 조건에서 TTFT p95 28,698ms.
- D01 25초 FAIL. util 조정으로 해결되지 않는다.
- `max-num-batched-tokens=2048` chunked prefill 직렬화가 지배한다.

### 10.11 적용하지 않은 것과 사유

| 항목 | 적용 | 사유 |
|---|---|---|
| util 0.70 | 미채택 | TTFT p95 28,698ms > D01 25s, util 0.90 대비 +0.11%로 개선 없음. free만 3,480MiB로 증가 |
| 모델 교체 | 미채택 | Coder-3B tool_calls 0·비상업, Qwen3-4B/Phi-4-mini 5×15k 동시 적재 초과. 5×15k 순차 p95 33~35s |
| FP8 KV | 미채택 | 기존 품질 24/30→8/30 붕괴. 이번에는 부팅·출력만 확인, 정확도 미측정 |
| compaction N=8 | 운영 기본 미채택 | ON8은 −39.2%로 좋지만 장기 세션 품질 미측정. N=16 유지, 8은 파일럿 |
| KV 오프로드 | 미채택 | vLLM 0.11.0에 `--kv-offloading-size`/`OffloadingConnector` 없음 |
| TP=2 | 미채택 | GPU 1장, NVLink 없음 |
| 5×32k 기본 약속 | 미채택 | 기존 TTFT 49.4s·큐 105s. 이번에도 5×15k worst-case가 28.7s |
| D01 목표 변경 | 미채택 | D01 5개 값 유지. ID6 미달은 결과로 기록 |

### 10.12 현재 상태·미해결

현재 서버:

- model `Qwen/Qwen2.5-7B-Instruct-AWQ`
- served `local-7b`
- max-model-len 32,768
- max-num-seqs 5
- max-num-batched-tokens 2,048
- gpu-memory-utilization 0.90
- KV 16-bit
- vllm healthy, litellm Up, prometheus Up
- phase2_check.py 10/10 PASS

미해결:

1. API 키 회전과 vLLM 로그 `--api-key` 마스킹.
2. `localhost` 21.3s 문제를 제거한 D01 baseline 재측정.
3. Qwen3-4B/Phi-4-mini를 5×15k 동시 적재 실패에도 검토할지.
4. util 0.70을 free 확보용으로 쓸지, 0.90을 유지할지.
5. compaction N=16 유지 vs N=8 파일럿.
6. ID6 TTFT 28.7s를 줄일 prefill/스케줄링 실험.
7. ID9/10은 upstream/hardware 변경 전까지 보류.
8. Stage 2 산출물 커밋·푸시 범위.

### 10.13 산출물·원자료

- 통합: `docs/research/2026-12-bottleneck/H-stage2-completion.md`
- 매니페스트: `H-stage2-execution-manifest.md`
- 커버리지: `H-stage2-coverage-matrix.md`
- 개별: `H-stage2-apc.md`, `H-stage2-compaction.md`, `H-stage2-util070.md`, `H-stage2-models-coder3b.md`, `H-stage2-models-qwen3-4b.md`, `H-stage2-models-phi4mini.md`, `H-stage2-conditional.md`, `H-stage2-restore.md`, `H-stage2-preflight.md`, `H-stage2-plan-evidence.md`
- 원자료: `docs/research/2026-12-bottleneck/data/stage2/`
- 검증: `.opencode/state/verifier-team-stage2-r1/verify-01.md`~`verify-12.md`
- 코드: `infra/litellm/history_compaction.py` (tool_calls 보존 수정), `infra/scripts/measure_5stream_v3.py` (신규 측정 도구)
- 정책: `docs/prompt-policy.md` (compaction 활성·N=16, 8은 파일럿)

---

## 11. 기본 모델 교체 — Qwen2.5-Coder-7B (2026-12-03)

### 11.1 결정

- 사용자 결정에 따라 기본 모델을 `Qwen/Qwen2.5-7B-Instruct-AWQ`에서 **`Qwen/Qwen2.5-Coder-7B-Instruct-AWQ`** 로 교체한다.
- 공개 API 별칭은 **`local-7b`를 유지**한다. LiteLLM `model_name`, 클라이언트 설정, 측정 스크립트의 기본 모델명을 바꾸지 않아 기존 호출을 깨지 않는다.
- 선택 근거: 5×15K KV 초과 가능성이 낮은 그룹에서 코딩/에이전트 벤치가 가장 높다. HumanEval 88.4, MBPP 83.5, Aider 51.9이며, KV 구조는 28층·4 KV head로 현재 7B와 같아 5×15K 예산도 거의 동일하다 (`docs/research/2026-11-agentic-ide/quality.md:39-44`, `capacity.md:107`).

### 11.2 변경

| 파일 | 변경 |
|---|---|
| `infra/docker-compose.yml` | `--model`을 Coder-7B로 교체. Qwen2.5 Hermes tool parser를 위해 `--enable-auto-tool-choice --tool-call-parser hermes` 추가. `--served-model-name ${MODEL_NAME}` 유지 |
| `infra/.env.example` | `MODEL_NAME=local-7b`는 안정 별칭임을 주석으로 명시. 값은 변경하지 않음 |
| `infra/litellm/config.yaml` | 백엔드 설명만 Coder-7B로 갱신. `model_name: local-7b` 유지 |
| `infra/README.md` | 현재 모델, 설정 근거 표, 14B 전환 표의 현재 열, 정정 이력 갱신 |
| `docs/prompt-policy.md` | 현재 모델명 갱신. 모델·토크나이저 교체로 prefix cache가 무효화됨을 명시(§7.5) |
| `docs/perf-measurement-runbook.md` | 현재 스택 설명의 모델명 갱신 |
| `infra/PHASE3-RESULT.md` | 2026-11-27 측정·판정이 교체 전 모델 기준의 역사 기록임을 서두에 명시 |
| `docs/perf-baseline-2026-11-30.md` | 2026-11-30 기준선이 교체 전 모델 측정임을 서두에 명시 |
| `docs/JOURNAL.md` | 현재 운영 설정과 이 절 갱신 |
| `infra/docker-compose.yml.bak-engine3`, `infra/docker-compose.yml.new-engine3` | 역사 스냅샷임을 주석으로 표시. 활성 모델 플래그는 과거 실험 기록이므로 변경하지 않음 |

### 11.3 유지한 값

- `MODEL_NAME=local-7b`, LiteLLM `model_name: local-7b`, `openai/local-7b`
- `MAX_MODEL_LEN=32768`, `MAX_NUM_SEQS=5`, `--max-num-batched-tokens 2048`
- `GPU_MEM_UTIL=0.90`, KV 16-bit, APC 기본 on
- D01 5개 값과 기존 측정·판정 기록

### 11.4 검증

- `python infra/scripts/check_config.py --verbose` → `RESULT: OK (14 checks)`. compose 3서비스, GPU 예약, 컨텍스트 32768, seqs 5, util 0.90, LiteLLM api_base, Prometheus scrape 모두 통과.
- 정적 YAML 파싱 → `model=Qwen/Qwen2.5-Coder-7B-Instruct-AWQ`, `tool_parser=hermes`, `auto_tool=True` 확인.
- `git diff --check` → CRLF 변환 경고만 있고 whitespace error는 없음.
- Docker Desktop Linux engine이 실행 중이 아니어서 vLLM 재기동·health·`phase2_check.py`는 이번에 실행하지 못했다. 다음 기동 때 확인이 필요하다.

### 11.5 위험·한계

- r8에서 Coder-7B는 native `tool_calls`가 0이었다(`docs/research/2026-12-bottleneck/C-compat.md:41`). 이번에 hermes parser를 켰지만 실제 `message.tool_calls` 생성은 라이브 검증 전이다.
- 모델 가중치가 Coder-7B로 바뀌므로 첫 기동에서 새 체크포인트 다운로드가 필요할 수 있다.
- 토크나이저가 바뀌어 기존 prefix cache는 재사용되지 않는다. 첫 요청은 콜드 상태로 측정해야 한다.
- 벤치 점수는 외부/2차 자료이며, 이 PC의 AWQ 4bit·vLLM 조건에서 재측정한 값이 아니다.

### 11.6 롤백

문제가 확인되면 `infra/docker-compose.yml`의 `--model`을 `Qwen/Qwen2.5-7B-Instruct-AWQ`로 되돌리고 tool parser 두 플래그를 제거한 뒤 재기동한다. API 별칭은 그대로이므로 클라이언트 변경은 필요 없다.

---

## 12. Ornith-1.0-9B / IQuest-14B 5×15K 5동시 연구 (2026-12-04)

### 12.1 범위·결론

- 목표: `ornith-ai/Ornith-1.0-9B`와 `IQuestLab/IQuest-Coder-V1-14B-Instruct`를 **A안(한 번에 한 모델만 활성)** 으로 각각 5×15K 5동시 지원하는지 검증한다. 두 모델 동시 상주는 금지했다.
- 최종: **두 모델 모두 5×15K 5/5 접속 성공(15/15)**. 그러나 **D01 TTFT p95 25s·free ≥1GiB는 둘 다 FAIL**이다.
- 따라서 목표는 **5동시 접속 기준으로 완료** 처리했고, D01 SLO는 별도 후속 과제로 남겼다. 운영 모델은 바꾸지 않았다.
- 3개 Run, 39 tasks, 누적 비용 **$2.32** (1R $1.21, 2R $0.47, 3R $0.64).

### 12.2 Ornith-1.0-9B — 4-bit bitsandbytes

- 구성: vLLM `v0.19.1`, `ornith-ai/Ornith-1.0-9B`, `--quantization bitsandbytes`(in-flight NF4), `--max-model-len 16384`, `--max-num-seqs 5`, `--max-num-batched-tokens 8192`, `--gpu-memory-utilization 0.90`, `--kv-cache-dtype fp8`, `qwen3_xml`/`qwen3`, `127.0.0.1:18003`.
- 모델 로드 **7.8GiB**, KV **3.74GiB / 60,192 tokens / 10.50x@16,384**.
- 5×15K 5동시 3회: **15/15**, preempt **0**.
- TTFT p95 **28,212.8~28,238.5ms** (D01 25s FAIL), p50 약 20.7s.
- ITL p95 **87.85~88.22ms**, 전체 **33.55~35.94 tok/s**, 스트림당 6.77~7.10 tok/s.
- VRAM free min **169~187MiB** (D01 ≥1GiB FAIL).
- 1스트림: TTFT p95 5,868~6,227ms, ITL p95 ~18.1ms.
- 추가 1회 `batched 16384/util 0.87`: 5/5이나 TTFT p95 ~100s, free 57~75MiB로 악화. 최종 구성 아님.
- 원자료: `docs/research/2026-12-ornith-iquest/experiments/ornith-r3/`

### 12.3 IQuest-Coder-V1-14B — int4 + FP8 KV

- 구성: vLLM `v0.19.1`, `xhxlb/IQuest-Coder-V1-14B-Instruct-int4`(compressed-tensors W4A16, 디스크 9.7GB), `--max-model-len 16384`, `--max-num-seqs 5`, `--max-num-batched-tokens 8192`, `--gpu-memory-utilization 0.87`, `--quantization compressed-tensors`, `--kv-cache-dtype fp8`, `qwen3_coder`, `127.0.0.1:18004`.
- 모델 로드 **8.1GiB**, KV **4.17GiB / 78,048 tokens / 4.76x@16,384**, attention `FLASHINFER`.
- 5×15K 5동시 3회: **15/15**, preempt **1/rep**(누적 1→2→3).
- TTFT p95 **57,799.4~58,057.5ms** (D01 25s FAIL), p50 34.3s.
- ITL p95 **32.56~32.75ms**, 전체 **46.80~46.97 tok/s**.
- KV max **0.9996~1.0000**, waiting max 3, free min **170~188MiB** (D01 ≥1GiB FAIL).
- 1차 시도는 chat template 오버헤드로 `16,385 > 16,384` HTTP 400. 프롬프트를 15,306 counted로 0.15% 낮춰 재측정했고, D01 FAIL은 보수적이다.
- `batched 16384` 1회: 5/5이나 TTFT p95 **207,462.5ms**, free 58MiB로 악화. 최종 구성 아님.
- BF16+FP8 online은 KV `-0.5GiB`로 기동 실패. int4 compressed-tensors가 유일한 성공 경로다.
- 원자료: `docs/research/2026-12-ornith-iquest/experiments/iquest-r3/`

### 12.4 Tool/품질·D01

- Ornith tool probe: 1/1, `finish=tool_calls`, args JSON valid.
- IQuest tool probe: **5/5**, 모두 `finish=tool_calls`, args JSON valid.
- IQuest coding objective check: **12/12**. 의미론적 품질·난이도는 미확인.
- baseline Coder-7B 비교: `18000`/LiteLLM `14000` 모두 401, 비밀값 열람 금지로 **BLOCKED**.
- D01 표:

| 모델 | 동시성 | 프롬프트 | 출력 | 성공률 | TTFT p95 | free | preempt | D01 |
|---|---|---|---|---|---:|---:|---:|---|
| Ornith-9B 4-bit | 5 PASS | 15,346~15,348 PASS | 상한 1,024(실제 440~904) | 15/15 | **28.2s FAIL** | **169~187MiB FAIL** | 0 | **FAIL** |
| IQuest-14B int4 | 5 PASS | 15,335~15,337 근사 | 1,024 PASS | 15/15 | **57.8~58.1s FAIL** | **170~188MiB FAIL** | 1/rep | **FAIL** |
| baseline Coder-7B | 5 PASS | 기존 | 기존 | 15/15 | **28.7s FAIL** | 3,480MiB(util0.70) | — | **FAIL** |

- 병목은 KV 용량이 아니라 **prefill 처리량(~1,530 tok/s)** 과 WDDM free 여유다. batch/util 튜닝만으로 D01 도달은 불가했다.

### 12.5 C1~C16 최종

- C1~C11, C15: PASS.
- C12 Ornith: **PASS(용량 5/5) / FAIL(D01)**.
- C13 IQuest: **PASS(용량 5/5) / FAIL(D01)**.
- C14: **PASS(tool 5/5·quality objective 12/12) / BLOCKED(semantic·baseline 401)**.
- C16: verifier FAIL 후 잔여 3줄을 직접 정정했다. `native-engines-alt.md` Ornith KV를 `2.34GiB full-attn + 0.24GiB state = 2.58GiB`, weights `7.22GiB(현실)`로, `native-sglang.md` baseline을 `Qwen2.5-Coder-7B-Instruct-AWQ`로 고쳤다. 독립 재검증은 미실시.

### 12.6 운영·보안·사고

- 프로덕션 `local-llm-vllm`: Ornith cycle 후 `09:22:17` healthy, IQuest cycle 후 `10:14:00` healthy. running vLLM은 프로덕션 1개뿐이다.
- `infra/docker-compose.yml`, `infra/.env` 변경 없음. 실험은 임시 project/compose로만 했다.
- A안 준수: Ornith → stop → production start, IQuest → stop → production start. 두 모델 동시 상주 0건.
- **사고**: V12 verifier가 `.opencode/state`를 `rmdir /s /q`로 삭제했다. untracked 체크리스트 13개가 유실됐고, 현재 `verify-13-r3.md`, `verify-14-r3.md`, `verify-16-r3.md`만 남았다. `git diff --summary -- .opencode/state`는 비어 있어 tracked 파일 내용은 보존된 것으로 보인다.
- **scope violation 2건**: W4가 `AppData\Local\Temp\opencode\normalize_rawrefs.py`를 생성했고, V12가 `.opencode/state` 삭제 및 `git checkout`을 시도했다. `%LOG%` untracked 파일이 남아 있다.
- **보안**: 이전 `docker inspect` 출력에서 프로덕션 `--api-key`가 1회 노출됐다. 파일에는 기록하지 않았으나 **키 로테이션**이 필요하다.

### 12.7 결정·후속

- 5동시 접속 기준: **목표 달성**. `update_goal(complete)` 기록됨(usage counter 0s/0 tokens).
- D01 기준: **미달**. 24GB+ GPU 또는 GPU 2장, 더 작은 모델, 엔진 병렬화가 필요하다.
- IQuest 57.8→25s는 16GB에서 batch/util만으로 불가. Ornith 28.2→25s도 11% 개선이 필요하다.
- C14 baseline 비교는 API key 접근 허가 후 동일 12개 프롬프트로 재측정해야 한다.
- C16은 독립 verifier 재검증이 필요하다.
- IQuest-7B와 Ornith bnb NF4 품질 손실은 미측정이다.

### 12.8 산출물

- 통합 README: `docs/research/2026-12-ornith-iquest/README.md`
- Ornith r3: `docs/research/2026-12-ornith-iquest/experiments/ornith-r3/`
- IQuest r3: `docs/research/2026-12-ornith-iquest/experiments/iquest-r3/`
- C16 감사: `docs/research/2026-12-ornith-iquest/audit-r3/c16-audit-r3.md`
- 결정/통합: `docs/research/2026-12-ornith-iquest/decision/`
- 모델 후보 조사: `docs/2026-12-coding-agent-llm-shortlist.md`
- 조건 체크리스트(남은 것): `.opencode/state/verifier-team-ornith-iquest/verify-13-r3.md`, `verify-14-r3.md`, `verify-16-r3.md`

---

## 13. Ornith-1.5-9B / IQuest-14B 16GB 5×15K 실험 (2026-12-08)

### 13.1 범위·목적·제약

- 목적: 16GB 단일 GPU(RTX 5060 Ti, 16,311 MiB)에서 `ornith-ai/Ornith-1.5-9B`(BF16→bnb NF4·GGUF·NVFP4)와 `IQuest-Coder-V1-14B-Instruct`(int4)가 **5동시 × 15,340~15,350 프롬프트 × `max_tokens=1,024` 출력**을 지원하는지, 그리고 D01 SLO를 3-rep로 만족하는 구성을 찾는다.
- 이어서 §12(Ornith-1.0-9B/IQuest-14B, 2026-12-04)의 후속이다. §12가 5동시 접속 성공을 확인하고 D01 미달을 남긴 데 대해, 이번 wave는 **APC·batch×util·fast tokenizer**로 D01 도달 여지를 좁히고 대안 엔진/버전/자산(G05~G11)의 실행 가능성을 확인했다.
- 고정 부하: 5동시, `temperature=0`, shared prefix(rep0 cold / rep1.. warm, unique 셀 제외), `localhost` 전용, vLLM 컨테이너 **≤1(A안)**.
- **A안(동시 vLLM ≤1)**: 실험 전 프로덕션 `local-llm-vllm` stop → 측정 → 실험 컨테이너 down → 프로덕션 start → `/health=200`·vLLM 1개 확인. 동시 vLLM 2개 0회.
- **D01 정의**: 동시성 5, prompt ≥14,592(15,360의 95%), output p95 ≥972(1,024의 95%), success ≥0.999, TTFT p95 ≤25,000 ms, free ≥1,024 MiB. free 미달은 중단이 아니라 **D01 FAIL**이다.
- **금지 조건**: 하드웨어 구매·GPU 추가·클라우드 GPU·유료 API 미사용. 새 이미지 pull 반복 안 함(credential blocker 인정). `infra/docker-compose.yml`·`infra/.env`·`infra/litellm/config.yaml` 수정 금지. git commit/push/reset/checkout/clean 금지. G12 16 cell·best 3 reps 재실행 금지, G13은 1회만 재시도.
- subagent 운용: wave당 **subagent 10~13개**(write/verify profile), A안·불변 조건을 모든 task 프롬프트에 상속.

### 13.2 실험 설계 (G01~G13)

- G번호는 실제 실행 디렉토리 `experiments/gNN-*`를 정본으로 쓴다. `matrix.md`의 사전등록 라벨(예: G01=Ornith NVFP4 v0.20.2)과 다르며, 이미지/자산 제약으로 **vLLM 0.19.1 + 로컬 자산**으로 대체됐다.
- 표의 TTFT p95는 3-rep(또는 cell별) min–max(ms), ITL p95(ms), prefill(tok/s), KV peak(비율), free min(MiB). `N/A`=미측정, `BLOCKED`=제약으로 실행 불가.

| G | 모델 / 엔진 / 양자화 / 모드 | reps | TTFT p95 (ms) | ITL p95 (ms) | prefill (tok/s) | KV peak | free min (MiB) | success | D01 | 원자료 |
|---|---|---:|---|---:|---|---:|---:|---|---|---|
| G01 | Ornith-1.5-9B / vLLM 0.19.1 / bnb NF4 / shared 15,340 | 3 (15/15) | 1,343.3–1,656.3 | 86.86–87.23 | 15,027–19,680 | 0.1609 | 257 | 15/15 | **FAIL(free)** | `experiments/g01-ornith15-baseline/metrics/ornith15-shared-c5-15340.json` |
| G02 | IQuest-14B / vLLM 0.19.1 / int4 compressed-tensors / shared 15,350 | 3 (15/15) | 690.5–13,012.4 | 28.76–28.90 | 1,382–94,038 | 0.2067–0.2206 | 282 | 15/15 | **FAIL(free)** | `experiments/g02-iquest14-baseline/metrics/iquest14-shared-c5-15350.json` |
| G03·shared | Ornith / v0.19.1 / bnb NF4 / APC shared | 3 (15/15) | 1,343.3–1,656.3 | 86.86–87.23 | 15,027–19,680 | 0.1609 | 257 | 15/15 | **FAIL(free)** | `experiments/g01-ornith15-baseline/metrics/ornith15-shared-c5-15340.json` |
| G03·unique | Ornith / v0.19.1 / bnb NF4 / APC unique | 3 (15/15) | 28,321.0–28,414.2 | 87.94–88.17 | 1,431–1,557 | 0.4000–0.4043 | 256 | 15/15 | **FAIL(ttft·free)** | `experiments/g03-ornith-apc/metrics/ornith15-unique-c5-15340b.json` |
| G04·shared | IQuest / v0.19.1 / int4 / APC shared | 3 (15/15) | 690.5–13,012.4 | 28.76–28.90 | 1,382–94,038 | 0.2067–0.2206 | 282 | 15/15 | **FAIL(free)** | `experiments/g02-iquest14-baseline/metrics/iquest14-shared-c5-15350.json` |
| G04·unique | IQuest / v0.19.1 / int4 / APC unique | 3 (15/15) | 90,557.6–98,434.6 | 37.48–38.05 | 417–464 | 0.9994–0.9998 | 192 | 15/15 | **FAIL(ttft·free)** | `experiments/g04-iquest-apc/metrics/iquest14-unique-c5-15350.json` |
| G05 | Ornith / SGLang v0.5.9 | 0 | N/A | N/A | N/A | N/A | N/A | N/A | **BLOCKED** | `experiments/g05-ornith-sglang/metrics/blocked.json` |
| G06 | IQuest / SGLang v0.5.9 | 0 | N/A | N/A | N/A | N/A | N/A | N/A | **BLOCKED** | `experiments/g06-iquest-sglang/metrics/blocked.json` |
| G07 | Ornith / vLLM 0.19.1 vs 0.20.2 A/B | 0 | N/A | N/A | N/A | N/A | N/A | N/A | **BLOCKED** | `experiments/g07-ornith-vllm0202/metrics/blocked.json` |
| G08 | IQuest / vLLM 0.19.1 vs 0.20.2 A/B | 0 | N/A | N/A | N/A | N/A | N/A | N/A | **BLOCKED** | `experiments/g08-iquest-vllm0202/metrics/blocked.json` |
| G09 | Ornith / GGUF Q4_K_M | 0 | N/A | N/A | N/A | N/A | N/A | N/A | **BLOCKED** | `experiments/g09-ornith-gguf/metrics/blocked.json` |
| G10 | Ornith / NVFP4(modelopt) | 0 | N/A | N/A | N/A | N/A | N/A | N/A | **BLOCKED** | `experiments/g10-ornith-nvfp4/metrics/blocked.json` |
| G11 | Ornith / DFlash draft(speculative) | 0 | N/A | N/A | N/A | N/A | N/A | N/A | **BLOCKED** | `experiments/g11-ornith-dflash/metrics/blocked.json` |
| G12 (16 cell) | Ornith·IQuest / v0.19.1 / batch 4096·8192 × util 0.85·0.90 | 8 cfg×2 (80/80) | 1,328.4–24,492.8 | 28.59–86.52 | 1,168–164,687 | 0.1609–0.2420 | 27 | 80/80 | **cell PASS 1/16** | `experiments/g12-batch-util/metrics/g12-*.json` |
| G12·best3 | Ornith / bnb NF4 / b4096 · util 0.90 | 3 (15/15) | 1,339.6–8,541.5 | 86.52–86.63 | 7,863–21,328 | 0.1609 | 1,296 | 15/15 | **FAIL(3rep·output)** | `experiments/g12-batch-util/metrics/cycle-g12-ornith-best-b4096-u090-r3.json` |
| G12·best3 | IQuest / int4 / b8192 · util 0.85 | 3 (15/15) | 647.1–12,142.6 | 28.16–28.76 | 2,178–218,916 | 0.2313–0.2493 | 575 | 15/15 | **FAIL(free)** | `experiments/g12-batch-util/metrics/cycle-g12-iquest-best-b8192-u085-r3.json` |
| G13 | IQuest / v0.19.1 / int4 / fast tokenizer(`/tok/fast`) | 3 (15/15) | 305.0–11,774.1 | 28.81–28.88 | 2,745–143,076 | 0.2096–0.2235 | 237 | 15/15 | **FAIL(free)** | `experiments/g13-iquest-fast-tokenizer/metrics/g13-iquest-fast2.json` |

- 측정 완료 arm의 **success는 전부 15/15**(G12 16 cell 80/80). D01 FAIL은 실험 실패가 아니라 **결과**다(§13.5).

### 13.3 핵심 결과

**G01/G02 기준선(shared, APC on)**
- G01 Ornith bnb NF4: TTFT p95 1,343.3–1,656.3 ms, ITL p95 86.86–87.23 ms, prefill 15,027–19,680 tok/s, KV 0.1609, **free min 257 MiB**. 3-rep 15/15. 모델 로드 7.8 GiB/18.2 s, KV pool 60,192 tok — `experiments/g01-ornith15-baseline/raw/vllm-startup.log`.
- G02 IQuest int4: TTFT p95 690.5–13,012.4 ms(rep0 cold 13.0 s), ITL p95 28.76–28.90 ms, prefill 1,382–94,038 tok/s, KV 0.2067–0.2206, **free min 282 MiB**. 3-rep 15/15. weights 8.1 GiB/9.9 s, KV 4.17 GiB/78,048 tok/4.76x@16K — `experiments/g02-iquest14-baseline/raw/vllm-startup.log`.
- 두 기준선 모두 warm TTFT는 D01(≤25,000 ms)을 통과하나 **free 단일 축에서 FAIL**.

**G03/G04 APC(shared vs unique)**
- Ornith APC: shared TTFT p95 **1.3~1.7 s** vs unique **28.3 s**(28,321–28,414 ms). prefill 15,027–19,680 → 1,431–1,557 tok/s. waiting 0→4, KV 0.1609→0.4000–0.4043, free 256 MiB. shared/unique 모두 free FAIL, unique는 ttft 추가 FAIL.
- IQuest APC: shared TTFT p95 **0.69~13 s** vs unique **90~98 s**(90,558–98,435 ms). prefill 최대 94,038 → 417–464 tok/s. unique는 KV 0.9994–0.9998 포화, preempt 1/rep, waiting 3, free 192 MiB.
- 결론: prefix cache(shared)가 5×15K에서 TTFT를 18~100× 단축한다. unique(캐시 없음)는 어떤 모델도 25 s를 넘는다는 것이 이번 실험의 구조적 제약이다.

**G12 batch×util (16 cell + best 3 reps)**
- 16 cell 중 D01 PASS는 **1개뿐**: Ornith bnb NF4 `b4096 / util 0.85` warm — TTFT p95 **1,383.2 ms**, free **2,112~2,130 MiB**, output p95 **1,023.0** — `experiments/g12-batch-util/metrics/g12-ornith-b4096-u085.json`.
- 나머지 15 cell은 FAIL. 실패 축은 `free`(전부)·`output_tokens`(조기 stop)·`ttft`(최대 24,492.8 ms, 그래도 임계 이내). Ornith warm free는 util 0.85에서 1,226~2,130 MiB, util 0.90에서 428~1,314 MiB로 **util 0.85가 free에 유리**.
- best 3 reps는 유일 PASS 셀과 **다른 구성**(Ornith b4096/u0.90)으로 수행되어 3-rep PASS가 재현되지 않았다: reps TTFT p95 8,541.5 / 1,472.5 / 1,339.6 ms, output p95 552.4 / 767.8 / 1,023.8, free 1,296 MiB. 재실행 금지로 b4096/u0.85 3-rep는 미확보.
- IQuest best(b8192/u0.85): TTFT p95 647.1–12,142.6 ms, prefill 최대 218,916 tok/s, free **575 MiB** — free 구조적 FAIL — `.../cycle-g12-iquest-best-b8192-u085-r3.json`.

**G13 fast tokenizer(IQuest int4 + `/tok/fast`)**
- 3 reps **15/15**, warm TTFT p95 **305.0~520.9 ms**(rep2 305.0, rep1 520.9), ITL p95 28.81–28.88 ms, tok/s 최대 120.40, free **237 MiB**.
- G02 대비(통제된 A/B 아님): TTFT p95 warm −24.6%/−64.2%, tok/s +2.6%/+44.6%, 그러나 free 282→237 MiB로 악화. D01은 여전히 free 단일 FAIL — `experiments/g13-iquest-fast-tokenizer/metrics/g13-iquest-fast2.json`.

### 13.4 BLOCKED (측정 0회)

| G | 차단 사유 | 증거 | 원자료 |
|---|---|---|---|
| G05 | SGLang `v0.5.9` 이미지 pull 불가(Windows credential helper) | A0~A8 시도, hello-world도 동일 오류 | `experiments/g05-ornith-sglang/metrics/blocked.json`, `raw/pull-attempt.log` |
| G06 | 동일 이미지 pull 불가 | 동일 | `experiments/g06-iquest-sglang/metrics/blocked.json`, `raw/pull-attempt.log` |
| G07 | vLLM `v0.20.2` 이미지 pull 불가 | 동일 | `experiments/g07-ornith-vllm0202/metrics/blocked.json`, `raw/pull-attempt.log` |
| G08 | 동일 이미지 pull 불가 | 동일 | `experiments/g08-iquest-vllm0202/metrics/blocked.json`, `raw/pull-attempt.log` |
| G09 | GGUF Q4_K_M 자산 로컬 부재 | `probe-assets`/`probe-files` 공백 + 0.20.2 pull 불가 | `experiments/g09-ornith-gguf/metrics/blocked.json`, `raw/blocked-evidence.txt` |
| G10 | NVFP4 자산 로컬 부재 | 동일 | `experiments/g10-ornith-nvfp4/metrics/blocked.json`, `raw/blocked-evidence.txt` |
| G11 | DFlash draft 자산 로컬 부재 | 동일 | `experiments/g11-ornith-dflash/metrics/blocked.json`, `raw/blocked-evidence.txt` |

- 공통 blocker 원문: `error getting credentials - err: exit status 1, out: A specified logon session does not exist. It may already have been terminated.`(`g05/metrics/blocked.json:9`). A3(hello-world)·A4(credential helper)도 실패 → 이미지·레지스트리 특정 문제가 아니다.
- **G05~G08은 실험 컨테이너 기동 0회, G09~G11은 자산 스캔 0건**이다. 따라서 G05~G11의 성능·품질 수치는 **합성하지 않았고 측정 0회**다. G09~G11은 프로덕션 `used 14,992/16,311 MiB` 상태에서 시도조차 하지 않았다.
- A안 복구 공통 확인: `local-llm-vllm` 1개 healthy, `/health=200`, 동시 vLLM 2개 0회, 프로덕션 컨테이너 15,435/616 MiB(G05~G08).

### 13.5 D01 판정

- **3-rep 전부 D01을 통과한 구성은 없다.** 측정된 9개 arm(G01·G02·G03×2·G04×2·G12 best×2·G13)은 모두 `free`(일부 `ttft`·`output`)에서 FAIL이다.
- **가장 가까운 후보: Ornith bnb NF4 `b4096 / util 0.85`.** G12 16 cell 중 유일 PASS(warm 1회)는 TTFT 1,383.2 ms·free 2,112~2,130 MiB를 만족했으나 **output p95 1,023.0은 통과, cold rep는 output 681.8로 미달**하고 3-rep 재현이 없다. 부족 항목은 **free 재현성과 output 조기 stop**이다.
- **IQuest-14B는 16GB에서 free≥1 GiB가 구조적 불가.** int4 weights 8.1 GiB + KV 4.17 GiB(78,048 tok) + WDDM → free는 util 0.90에서 27~100, util 0.85에서 362~579, G13 fast에서 237 MiB. D01 free 축을 만족할 수 없다.
- **D01 결과와 실험 깊이를 분리한다.** D01 FAIL은 “실험 실패”가 아니다. 이 wave는 9개 arm의 실제 수치·3-rep 원자료·APC/ batch/util/fast-tokenizer 축을 확보했고, 그 결과 D01을 3-rep로 만족하는 구성이 현재 16GB에서 확인되지 않았다는 **판정**을 얻었다.

### 13.6 운영·비용 (round/cost)

| Run | run_id | 비용 | 비고 |
|---|---|---:|---|
| 1R | `run_inst_af82cb368efc40538611_68` | $0.57 | wave 1(w3/w4) |
| 2R | `run_inst_af82cb368efc40538611_69` | $0.20 | wave 1 보강 |
| 3R | `run_inst_af82cb368efc40538611_70` | $0.59 | wave 2(w5 분석·문서) |
| **합계** | 3 Runs | **약 $1.36** | 실제 경과 약 **6시간 18분** |

- **C1~C5 검증 PASS**: 부모 검증 보고에서 C1~C5 전부 PASS 접수. **engine run-level gate 1개** 적용(run 단위 게이트, 조건별 재검증 게이트와 별개).
- A안·불변 조건 준수: 실험 중 동시 vLLM 2개 0회, 프로덕션 복구 `1개 healthy + /health=200`(G05~G13 공통), `infra/*` 3파일 수정 없음, git commit/push/reset/checkout/clean 없음.

### 13.7 사고·한계

- **scope violations 3건**: wave 중 w4b에서 2건, v2에서 1건. write_scope 밖 파일 접근/생성이 보고됐고, 산출물은 write_scope 안에서만 유지하도록 정정했다. (§12의 W4·V12 사고와 별개 이벤트)
- **G01 script_sha256 불일치 caveat**: 원본 `scripts/experiments/bench_5x15k.py`와 계측 사본 `.opencode/state/ornith15-iquest/bench_5x15k_fix.py`의 `script_sha256`가 다르다. 사본은 (1) 토큰 카운트 키에 `reasoning` 추가 (2) shared/unique 프롬프트 토큰 목표 정확 수렴의 2가지만 수정했고 원본은 미수정이다. 따라서 G01의 하네스 해시는 원본과 불일치하며, 이는 감사 시 명시해야 한다.
- **G13 1차 HFValidationError**: 마운트 경로 `/tok/fast` 부재로 `HFValidationError: Repo id must be in the form 'repo_name' or 'namespace/repo_name': '/tok/fast'` → `OSError`로 프로세스 exit. 1회 재기동(2차)으로 3 reps 성공, 3차 없음(재시도 1회 규칙) — `experiments/g13-iquest-fast-tokenizer/summary.md`.
- **harness `delta.reasoning` 계측 오류**: 원본 하네스는 `delta.content`/`reasoning_content`만 토큰으로 세지만 vLLM 0.19.1 qwen3 reasoning 파서는 `delta.reasoning`으로 내보낸다(프로브: 161청크 전부 `reasoning`, `content` 0). 이 수정 전 TTFT가 **48~59 s로 과대측정**됐고, `reasoning` 카운트 추가 후 **1.34~1.66 s로 정정**됐다(회귀 아님). G01 이후 수치는 정정된 계측을 쓴다.
- **한계**: semantic/baseline 우열은 API key 401로 BLOCKED. G13 fast tokenizer는 vocab 전체 ID 매핑·출력 동등성 미검증. Ornith coding 12문항 미실행. G12 16 cell은 cold/warm 각 1회로, 유일 PASS의 3-rep 재현은 없다.

### 13.8 프로덕션 상태

- **프로덕션 유지**: `local-7b`(Qwen2.5-Coder-7B-Instruct-AWQ, vLLM 0.11.0) 교체하지 않음. 어떤 구성도 3-rep D01 통과를 확보하지 못해 교체 근거가 없다.
- 실험 종료 후 `local-llm-vllm` **healthy**, `/health=200`, 실행 vLLM **1개**. 실험 컨테이너는 임시 compose/project로만 기동 후 `down`.
- `infra/` 3파일(`docker-compose.yml`, `.env`, `litellm/config.yaml`) **무변경**. git commit/push/reset/checkout/clean **없음**.

### 13.9 결정·후속 단계

- **Ornith output 조기 stop 규명**: `output p95 < 972`가 D01 단일 병목이다. `max_tokens`/정지 토큰/프롬프트-템플릿 오버헤드를 조사하고, `b4096 / util 0.85`(+ 필요 시 `ignore_eos`) 고정 **3-rep 새 run**으로 재현한다(G12 재실행 금지).
- **IQuest-14B free 불가 확정**: 16GB에서 free≥1 GiB는 구조적 불가. 14B 고집 대신 7B급/축소 모델 또는 KV 축소·추가 양자화를 범위 내에서 검토한다.
- **Docker config `credsStore: desktop` 수정 → 4번째 Run**: Windows credential helper 오류를 해소하면 G05~G08(SGLang v0.5.9, vLLM 0.20.2 A/B)을 재개한다. 대안은 다른 PC에서 `docker save`→이 PC `docker load`.
- **자산 확보**: GGUF Q4_K_M, NVFP4(modelopt), DFlash draft를 오프라인으로 확보 후 G09~G11 bring-up gate. 로컬 v0.19.1 지원 여부 선확인.
- **semantic/baseline 401**: LiteLLM(14000)·프로덕션(18000) `/v1/models` 401. API key 사용 허가 후 동일 12문항(`quality-coding.json`)으로 baseline을 측정한다.

### 13.10 검증 조건·감사

- **C1~C5: PASS**(부모 검증 보고 접수). engine run-level gate **1개** 통과.
- 검증 범위: G01~G13 원자료 JSON/CSV/stream 존재, D01 표 산술 일치, BLOCKED 7건 측정 0회 명시, A안 복구(health 200·vLLM 1개) 확인, `infra/` 3파일·git 무변경 확인.
- 감사 시 주의: G01 `script_sha256` 불일치(§13.7), G13 1차 HFValidationError, `delta.reasoning` 계측 정정 전후 수치 혼용 금지.

### 13.11 산출물 경로

- 통합 README: `docs/research/2026-12-ornith15-iquest/README.md`
- 성능 분석(정본 수치): `docs/research/2026-12-ornith15-iquest/analysis/metrics.md`
- 품질 분석: `docs/research/2026-12-ornith15-iquest/analysis/quality.md`
- 결정·근거: `docs/research/2026-12-ornith15-iquest/analysis/decision.md`
- 하네스 명세·매트릭스·사전확인·런북: `bench-spec.md`, `matrix.md`, `preflight.md`, `runbook.md`
- 실험 원자료: `docs/research/2026-12-ornith15-iquest/experiments/g01-ornith15-baseline/` ~ `g13-iquest-fast-tokenizer/`(각 `summary.md` + `metrics/` + `raw/`)
- 정본 일지: 이 파일 `docs/JOURNAL.md` §13(append-only)

---

## 14. 일시 중단 기록 (2026-12-08)

### 14.1 상태·goal

- **상태: PAUSED (완료 아님)**. 사용자가 `/stop-continuation`으로 중단을 요청했고, 다음 세션에서 재개한다.
- **goal(엔진 continuation objective) 원문 요지**: "run과 작업을 이어서 하고, 일지파일을 확인하며, 작업 목록과 검증 조건 N개를 실시간으로 정하고, 가능한 서브 에이전트를 많이 병렬 디스패치한다".
- `create_goal`/`update_goal` 호출은 **`no session_id available`** 로 실패했다. goal 상태는 도구로 갱신되지 않았고, 이번 중단은 `/stop-continuation`으로 continuation을 중단한 상태다.

### 14.2 todo 값 (중단 직전)

| 시점 | 값 |
|---|---|
| 마지막 기록값 | `[C3] pending, [C4] pending, [W4] in_progress, [V3] in_progress, [V4] pending` |
| 실제 Run 결과 | `C3 PASS, C4 PASS, W4 done, V3 done, V4 done` |
| 정리 후 | `[PAUSED] Ornith 3-rep 실행 보류` 1개(cancelled) |

- **불일치 이유**: Run 완료 후 todo를 갱신하기 전에 중단됐다.

### 14.3 목표·이번 세션 작업 목록

- **목표**: Ornith-1.5-9B/IQuest-14B 16GB 5×15K 분석을 이어가고, JOURNAL §13을 기준으로 다음 작업·검증 조건을 동적으로 정한다.
- **이번 세션 작업 목록**:
  1. JOURNAL §13 상세 갱신
  2. README §13 색인
  3. 분석 노트: output, IQuest free, docker, assets, journal audit
  4. Ornith rerun: preflight, runbook, cell audit, execution summary

### 14.4 검증 조건 이력

| Run/plan | N | 조건 | 결과 |
|---|---:|---|---|
| p83 (Run 71) | 미기록 | 일지 갱신 | 미기록 |
| p84 (Run 72) | 5 | C1–C5 | C3 PASS (나머지 미기록) |
| p85 (Run 73) | 미기록 | C1·C2·C4·C5 | PASS |
| p86 (Run 74) | 미기록 | C1 | PASS |
| p87 (Run 75) | 미기록 | C2 | PASS |
| p88 (Run 60d…_1) | 미기록 | C3·C4 | PASS |

- p88의 run_id는 `60d…` 접두로만 알려져 있고 전체 id는 미기록이다.

### 14.5 Run 원장·비용

| run_id | plan_id | 결과 | 비용 | 핵심 |
|---|---|---|---:|---|
| Run 71 | p83 | 미기록 | $0.14 | 일지 갱신 |
| Run 72 | p84 | C3 PASS | $0.00 | C1–C5 중 C3 PASS |
| Run 73 | p85 | C1·C2·C4·C5 PASS | $0.31 | 조건 검증 |
| Run 74 | p86 | C1 PASS | 미집계 | 조건 검증 |
| Run 75 | p87 | C2 PASS | 미집계 | 조건 검증 |
| Run 60d…_1 | p88 | C3·C4 PASS | 미집계 | 조건 검증 |
| **합계** | 알려진 3 Runs(71·72·73) | | **$0.45** | 나머지 미집계 |

- 알려진 비용 합계: Run 71 $0.14 + Run 72 $0.00 + Run 73 $0.31 = **$0.45**. 나머지 Run은 `미집계`.
- 전체 run_id는 미기록. 이 기록을 쓰는 Task의 Run은 `run_inst_af82cb368efc40538611_76`이다.

### 14.6 산출물

| 산출물 | 주제 | 경로 |
|---|---|---|
| next-ornith-output | Ornith output 조기 stop | `docs/research/2026-12-ornith15-iquest/analysis/next-ornith-output.md` |
| next-iquest-free | IQuest free 구조적 불가 | `docs/research/2026-12-ornith15-iquest/analysis/next-iquest-free.md` |
| next-docker | Docker credential blocker | `docs/research/2026-12-ornith15-iquest/analysis/next-docker.md` |
| next-assets | G09–G11 자산 | `docs/research/2026-12-ornith15-iquest/analysis/next-assets.md` |
| next-journal-audit | JOURNAL 감사 | `docs/research/2026-12-ornith15-iquest/analysis/next-journal-audit.md` |
| next-ornith-preflight | Ornith rerun preflight | `docs/research/2026-12-ornith15-iquest/analysis/next-ornith-preflight.md` |
| next-ornith-runbook | Ornith rerun runbook | `docs/research/2026-12-ornith15-iquest/analysis/next-ornith-runbook.md` |
| next-ornith-cell | Ornith cell audit | `docs/research/2026-12-ornith15-iquest/analysis/next-ornith-cell.md` |
| next-ornith-execution | Ornith execution summary | `docs/research/2026-12-ornith15-iquest/analysis/next-ornith-execution.md` |

### 14.7 검증 현황

| 조건 | 결과 | 관련 산출물 |
|---|---|---|
| C1 output | PASS | `next-ornith-output.md` |
| C2 IQuest free | PASS | `next-iquest-free.md` |
| C3 Docker | PASS | `next-docker.md` |
| C4 자산 | PASS | `next-assets.md` |
| C5 JOURNAL audit | PASS | `next-journal-audit.md` |

- **체크리스트 경로**: `.opencode/state/verifier-team-ornith-pause/verify-01.md`(w1, 0 bytes) · `.opencode/state/verifier-team-ornith-pause/verify-02.md`(w2). 조건별 체크리스트 대응은 미기록.

### 14.8 핵심 결과

- **Ornith output 조기 stop**: rep/상태 의존(681.8~1,023.8).
- **IQuest free**: 최대 575 MiB로 1,024 MiB 요구가 구조적으로 불가하다.
- **G09–G11**: 자산 NOT FOUND(로컬 부재).
- **Docker**: `config.json:3` 에 `credsStore=desktop`.
- **JOURNAL audit**: 55행 검사, 일치 49 / 불일치 0 / 검증 불가 6.

### 14.9 미완료·재개 항목

- Ornith `b4096/u0.85` 3-rep 재현 — **사람 승인 A1–A7** 필요.
- Docker credential 수정(`credsStore`) 또는 다른 PC에서 `docker save` → 이 PC `docker load`.
- G09–G11 자산 확보(GGUF Q4_K_M, NVFP4 modelopt, DFlash draft).
- semantic/baseline 비교 — 401 차단, API key 접근 허가 필요.

### 14.10 재개 절차

1. 이 §14를 읽는다.
2. `PAUSE.md`(w2 산출물)를 확인한다.
3. `docs/research/2026-12-ornith15-iquest/analysis/next-ornith-execution.md`를 읽는다.
4. **A1–A7 승인**을 받는다.
5. Ornith `b4096/u0.85` **3-rep**를 실행한다.
6. 조건별 검증을 수행한다.
7. 결과를 **§15**로 append-only 기록한다.

### 14.11 불변 조건

- 하드웨어 구매·클라우드 GPU·유료 API 없음.
- `infra/**` 무변경.
- git commit/push 없음.
- p88의 모든 Task는 model `opencode-go/subq-savant-1.4-free`를 명시했다. 이전 Run은 세션 상속 모델이며, 개별 모델 감사는 미기록이다.

## 15. Ornith b4096/u0.85 3-rep 결과 (2026-12-09)

- 성격: §14 재개 절차 5~7단계의 결과를 append-only로 기록한다. §13·§14는 수정하지 않는다.
- 원자료: `docs/research/2026-12-ornith15-iquest/experiments/g14-ornith-rerun/summary.md`, `metrics/g14-ornith-b4096-u085-r3.json`(rep0/1/2 개별 JSON 포함), 복구 기록 `recovery-emergency.md`.
- 고정 config: 모델 `ornith-ai/Ornith-1.5-9B` bnb NF4, b4096, util 0.85, 5동시, shared prefix 15,340, max_tokens 1,024.

### 15.1 실행 (A안)

프로덕션 `local-llm-vllm` stop → 실험 `orn15-g14` up → `/health` 200 (기동 ≈100 s, KV 캐시 47,520 토큰) → 워밍업 1회(집계 제외) + rep0/1/2 (각 `--reps 1`, rep 사이 60 s) → 실험 compose down → 프로덕션 start.

- rep0 = cold, rep1·rep2 = warm.
- 각 rep가 개별 `--reps 1` 호출이라 r3.json의 `rep`/`source_label` 필드는 3개 run 모두 `0`으로 기록된다. runs[] 순서는 rep0, rep1, rep2와 같다.

### 15.2 3-rep D01 표

| rep | cache | success | output p95 | TTFT p95 (ms) | free MiB | D01 strict/harness | 실패 축 |
|---|---|---|---|---|---|---|---|
| r0 (rep0) | cold | 5/5 (1.000) | 969.0 | 1,532.3 | 2,157 | FAIL/FAIL | output |
| r1 (rep1) | warm | 5/5 (1.000) | 633.6 | 1,638.3 | 2,175 | FAIL/FAIL | output |
| r2 (rep2) | warm | 5/5 (1.000) | 1,023.0 | 1,611.0 | 2,175 | PASS/PASS | 없음 |

- strict 기준(`s4-compose.py`): 동시성 ≥5 · prompt p50 ≥14,592 · output p95 ≥972 · success ≥0.999 · TTFT p95 ≤25,000 ms · free ≥1,024 MiB.
- harness 기준(`bench_5x15k_fix.py` d01): output p95 ≥ 1,024×0.95(=972.8), 나머지는 strict와 동일.
- finish_reason: r0 `{stop:4, length:1}`, r1 `{stop:5}`(전 스트림 stop), r2 `{stop:3, length:2}`.

### 15.3 Aggregate

- `d01_all_reps_pass` = **false**
- `d01_all_reps_pass_strict` = **false**
- success **15/15** (success_rate 1.0), reps 3, preempt 0, waiting peak 0, vram_free_min 2,157 MiB, TTFT p95 1,532.3~1,638.3 ms.

### 15.4 해석

- G12에서 유일한 D01 PASS였던 b4096/u0.85 warm 단일 회차는 **3-rep로 재현되지 않았다**(3 rep 중 PASS 1회).
- output 조기 stop이 반복됐다: r1은 5스트림 전부 stop으로 output p95 633.6, r0은 stop 4·length 1로 969.0. FAIL 원인은 output 축에 한정되고, free·TTFT·success는 3 rep 모두 D01 기준을 만족한다.
- free는 2,157~2,175 MiB로 이번 run에서는 여유가 있었고, 남는 병목은 output 길이(조기 stop)다.

### 15.5 복구

- **`prod_recovered=true`**: `local-llm-vllm` healthy 1개, `/health=200`, `orn15-g14` 0개(컨테이너·네트워크 제거).
- GPU used **15,410 MiB**(15.05 GiB) = 기준선 15.1–15.5 GiB 밴드 하한 대비 **−52 MiB**, 주의. 재측정에도 동일했고 데스크톱 GPU 점유 변동으로 판단해 복구 실패로 보지 않는다.

### 15.6 사고

- **w2 시간 초과로 집계 미완료** → 원자료 rep JSON을 보존하고, `s4-compose.py` 경로를 보정(BENCH 경로만 실제 `bench_5x15k_fix.py`로 치환, 원본 스크립트·rep JSON 미수정)한 뒤 집계를 복원했다.
- **w3 취소** → 즉시 복구 Run을 실행했다.

### 15.7 비용

- 이번 실행 관련 Run 비용: **미집계**.
- 기존 알려진 합계 **$0.45**(Run 71 $0.14 + Run 72 $0.00 + Run 73 $0.31)는 유지한다.

## 16. G07/G08 vLLM v0.20.2 결과 (2026-12-09)

- 성격: §15 이후의 결과를 append-only로 기록한다. §13~§15는 수정하지 않는다.
- 원자료: `experiments/g15-ornith-vllm0202/summary.md`, `experiments/g15-ornith-vllm0202/metrics/g15-ornith-vllm0202-b4096-u085-r3.json`, `experiments/g16-iquest-vllm0202/run-stage-start.md`, `experiments/g16-iquest-vllm0202/recovery-emergency.md`, `experiments/g14-ornith-rerun/npipe-pull-vllm.md`, `experiments/g14-ornith-rerun/npipe-pull-sglang.md`.

### 16.1 이미지 확보 (npipe Docker API)

Docker CLI의 Windows credential helper 오류는 Docker CLI `docker pull` 대신 npipe daemon API 직접 호출로 우회했다(`X-Registry-Auth: e30=` = `{}`, 전역 Docker config 읽기·쓰기 없음).

| 이미지 | 방식 | 결과 | 크기 | 근거 |
|---|---|---|---|---|
| `vllm/vllm-openai:v0.20.2` | npipe `POST /images/create` | HTTP 200, `"error"` 0건, elapsed 331 s, 로컬 YES | 31.8GB (disk) | `npipe-pull-vllm.md` |
| `lmsysorg/sglang:v0.5.9` | npipe `POST /images/create` | HTTP 200, chunked, `"error"` 0건, pull elapsed 735.4 s, 로컬 YES (스크립트 exit 1은 `Status: ` 접두어 정규식 오판) | 57.2GB disk / 17.6GB content (압축 layers 17,639,689,518 B) | `npipe-pull-sglang.md` |

### 16.2 G07 Ornith vLLM v0.20.2 3-rep (b4096 / util 0.85)

- config: 모델 `ornith15`(`ornith-ai/Ornith-1.5-9B`, bnb NF4), b4096, util 0.85, `max-model-len` 16,384, `max-num-seqs` 5, KV fp8, prefix caching, `127.0.0.1:18011`, 5동시, shared 15,340, `max-tokens` 1,024.
- 하네스: `bench_5x15k_fix.py`, rep별 `--reps 1` + 사이 60 s, 워밍업 1회 집계 제외.

| rep | cache | output p95 | TTFT p95 (ms) | free (MiB) | success | D01 |
|---|---|---|---|---|---|---|
| r0 | cold | 959.6 | 1,485.0 | 2,559 | 5/5 | FAIL (output) |
| r1 | warm | 713.0 | 1,479.0 | 2,559 | 5/5 | FAIL (output) |
| r2 | warm | 1,024.0 | 1,539.3 | 2,541 | 5/5 | PASS |
| **종합** | | 713.0~1,024.0 | 1,479.0~1,539.3 | 2,541 | **15/15** | **FAIL** (`d01_all_reps_pass=false`, strict=false) |

- 실패는 output 축에 한정: finish r0 `{stop:4, length:1}`, r1 `{stop:5}`, r2 `{stop:3, length:2}`. free·TTFT p95·success는 3 rep 모두 기준 만족.
- aggregate: streams/success 15/15, success_rate 1.0, vram_free_min 2,541 MiB, preempt 0, waiting peak 0.

### 16.3 G08 IQuest vLLM v0.20.2 (bring-up + 측정)

- config: 모델 `iquest14`(`IQuest-Coder-V1-14B-Instruct-int4`), b8192, util 0.85, `max-model-len` 16,384, `max-num-seqs` 5, KV fp8, prefix caching, `qwen3_coder` tool parser, `127.0.0.1:18012`, 실험 컨테이너 `iq14-g16`.

| 단계 | 결과 | 판정 |
|---|---|---|
| bring-up `/health` | 200 (attempt 5, 50 s) | PASS |
| `/v1/models` | 200, `id=iquest14`, `max_model_len=16384` | PASS |
| KV 캐시 | 3.43 GiB / 64,224 tok / 3.92x | PASS |
| 측정 (15,350, 5동시) | HTTP 400 context 오류(15,350+1,024+template > 16,384), **0/5** | FAIL |
| 측정 (15,340) | **0/5** | FAIL |
| 측정 (15,200 재시도) | w2 시간 초과로 **미완료** | 미측정 |

- 기동 후 GPU: used 13,435 / free 2,616 / total 16,311 MiB (`nvidia-smi-post-up.csv`).
- 측정 rep: **0개** (유효 지표 없음).

### 16.4 프로덕션 복구

- `iq14-g16` 컨테이너 **0개**(`docker ps -a`), 네트워크 제거.
- `local-llm-vllm` **healthy**, `/health=200`(127.0.0.1:18000), vLLM **1개**.
- GPU used **15,403 MiB**(15.04 GiB) / total 16,311 MiB. 기준선 밴드(15.1–15.5 GiB) 하한 미달 → **주의**(§15.5와 같은 데스크톱 GPU 점유 변동으로 판단, 서빙 정상성 영향 없음).
- **`prod_recovered=true`**.

### 16.5 해석

- **Ornith v0.20.2도 output 조기 stop으로 D01 FAIL**(r0 959.6, r1 713.0, r2 1,024.0). 엔진 버전만으로는 해결되지 않는다(§15 v0.19.1과 같은 실패 축).
- **IQuest-14B**: `max_model_len` 여유 부족으로 5×15,340~15,350 프롬프트 + 1,024 출력 + template 이 컨텍스트를 넘어 측정 자체가 불가(HTTP 400). bring-up 은 PASS 였지만 5×15K+1K 출력은 불가능하다.

### 16.6 한계

- **G08 측정 rep 0개** — IQuest v0.20.2 성능 수치는 미측정.
- **G05/G06 SGLang 미실행** — 이미지(57.2GB)는 확보했지만 실험은 실행하지 않았다.
- **scope violations 3건(w2)**.

## 17. G05/G06 SGLang 결과 (2026-12-09)

- 성격: §16 이후의 결과를 append-only로 기록한다. §13~§16은 수정하지 않는다.
- 원자료: `experiments/g19-sglang-ornith/start-result2.md`, `experiments/g19-sglang-ornith/raw/startup.log`, `experiments/g20-sglang-iquest/start-result.md`, `experiments/g20-sglang-iquest/raw/kv-log.txt`, `experiments/g20-sglang-iquest/raw/console-start.log`.
- 엔진: `lmsysorg/sglang:v0.5.9` (§16.1에서 npipe 로 확보한 이미지), 16GB 단일 GPU.

### 17.1 G05 SGLang + Ornith-1.5-9B (BF16)

| 항목 | 결과 | 근거 |
|---|---|---|
| 기동 | compose up 성공, SGLang 컨테이너 1개 | `g19-sglang-ornith/start-result2.md` (`compose_up: true`) |
| /health 200 | **false** — 기동 후 50초 내 컨테이너 자체 종료 | `g19/start-result2.md` (`health_200: false`, `health_seconds: 50`, `container_exited: true`) |
| mem_fraction_static | 0.9 | `g19/raw/startup.log:18` |
| weight 로드 | `Load weight end. elapsed=21.21 s, type=Qwen3_5ForConditionalGeneration, dtype=torch.bfloat16, avail mem=0.00 GB, mem usage=14.77 GB.` | `g19/raw/startup.log:131-132` |
| KV | `Using KV cache dtype: torch.bfloat16` 직후 pool 초기화 실패 | `g19/raw/startup.log:133` |
| 종료 원인 | `RuntimeError: Not enough memory. Please try to increase --mem-fraction-static. Current value: self.server_args.mem_fraction_static=0.9` | `g19/raw/startup.log:157-158` |
| 판정 | **OOM** (16GB GPU에서 KV pool 초기화 실패) | 위 |
| max_total_num_tokens | N/A (KV 할당 전 종료) | `g19/start-result2.md` |
| 측정 rep | **0** | `g19/start-result2.md` |

### 17.2 G06 SGLang + IQuest-14B int4

| 항목 | 결과 | 근거 |
|---|---|---|
| /health 200 | **true** — 220초(22회 poll), 컨테이너 종료 없음 | `g20-sglang-iquest/start-result.md`; `g20/raw/console-start.log` (`health ok=True seconds=220 exited=False`) |
| KV dtype | `torch.float16` | `g20/raw/kv-log.txt:17` |
| KV pool | `#tokens: 46526, K size: 2.48 GB, V size: 2.48 GB`, `avail mem=1.32 GB` | `g20/raw/kv-log.txt:18-19` |
| max_total_num_tokens | **46,526** | `g20/raw/kv-log.txt:20` |
| /v1/models | `iquest14`, `max_model_len: 16384` | `g20/start-result.md` |
| 판정 | **bring-up 성공** | 위 |
| 측정 rep | **0** | `g20/start-result.md` |

### 17.3 프로덕션 복구

| 실험 | prod_recovered | vLLM | /health | 근거 |
|---|---|---|---|---|
| G05 | **true** | `local-llm-vllm` 1개 healthy | 200 | `g19/start-result2.md` |
| G06 | **true** | `local-llm-vllm` 1개 healthy | 200 | `g20/start-result.md`; `g20/raw/console-start.log` (`prod_recovered=True healthy=True health_code=200`) |

### 17.4 해석

- **Ornith-1.5-9B BF16**은 SGLang에서 16GB GPU에 KV cache 공간이 남지 않아 OOM으로 종료한다(weights 14.77 GB, `mem_fraction_static=0.9`).
- **IQuest-14B int4**는 SGLang에서 정상 서빙 기동된다(fp16 KV 46,526 tokens, K/V 각 2.48 GB).
- **D01 측정은 아직 없다** — 두 실험 모두 5동시 15K 성능 측정을 하지 않았다.

### 17.5 한계

- **G05/G06 측정 0 rep** — 성능 지표(TTFT/ITL/tok/s/free) 없음.
- **SGLang D01 미측정** — SGLang 엔진의 D01 통과 여부는 미판정.

## 18. G06 SGLang IQuest u0.85: 1-rep PASS vs 3-rep FAIL (2026-12-09)

- 성격: §17 이후의 결과를 append-only로 기록한다. §13~§17은 수정하지 않는다.
- 원자료: `experiments/g20-sglang-iquest/measure-result.md`, `experiments/g21-sglang-iquest-u085/measure-result.md`, `experiments/g22-sglang-iquest-u085-r3/measure-result.md`.
- 구성: `lmsysorg/sglang:v0.5.9` + IQuest-Coder-V1-14B-Instruct-int4, 16GB 단일 GPU, 5동시 × prompt 15,200 × output 1,024. G20은 mem-fraction 0.90, G21/G22는 0.85.

### 18.1 G20/G21/G22 D01 표

| G | mem-fraction | reps | output p95 | TTFT p95 (ms) | free MiB | success | D01 |
|---|---|---|---|---|---|---|---|
| G20 | 0.90 | 1 (warm) | 1024.00 PASS | 597.85 PASS | **875 FAIL** | 5/5 PASS | **FAIL** (free) |
| G21 | 0.85 | 1 (warm) | 1024.00 PASS | 626.73 PASS | **1,661 PASS** | 5/5 PASS | **PASS** (6축 전부) |
| G22 | 0.85 | 3 (warm) | 936.20 / 947.00 / 937.40 — **3/3 FAIL** | 588.68 / 409.77 / 416.17 PASS | 1,651 / 1,633 / 1,649 PASS | 15/15 PASS | **FAIL** (aggregate) |

- 공통 6축 중 concurrency 5.00·prompt_tokens 15,200·success 1.00은 세 실험 모두 PASS.
- G20: free 875 MiB만 FAIL(threshold 1,024). output·TTFT 포함 나머지 5축 PASS.
- G21: **D01 6축 전부 PASS** (output 1,024, TTFT 626.73, free 1,661, success 5/5).
- G22: `aggregate all-reps pass: False`, `reps_done: 3/3`. 3회 모두 output 축 FAIL(936~947 < 972, 조기 EOS)이고 free·TTFT는 PASS.

### 18.2 G22 rep별

| rep | cache | output p95 | TTFT p95 | free MiB | success | D01 |
|---|---|---|---|---|---|---|
| 0 | warm | 936.20 | 588.68 | 1,651 | 5/5 | FAIL (output) |
| 1 | warm | 947.00 | 409.77 | 1,633 | 5/5 | FAIL (output) |
| 2 | warm | 937.40 | 416.17 | 1,649 | 5/5 | FAIL (output) |

### 18.3 프로덕션 복구

| 실험 | prod_recovered | vLLM | /health | 근거 |
|---|---|---|---|---|
| G20 | **true** | `local-llm-vllm` 1개 healthy | 200 | `g20/measure-result.md`; `g20/raw/docker-ps-post-measure.txt` |
| G21 | **true** | `local-llm-vllm` 1개 healthy | 200 | `g21/measure-result.md`; `g21/raw/docker-ps-post-measure.txt` |
| G22 | **true** | `local-llm-vllm` 1개 healthy | 200 | `g22/measure-result.md`; `g22/raw/docker-ps-post-run.txt` |

### 18.4 해석

- **u0.85에서 메모리 병목은 해소됐다.** free는 G21 1,661 / G22 1,633~1,651 MiB로 3회 모두 threshold 1,024를 넘었다(G20 u0.90은 875 FAIL).
- **최종 병목은 output 조기 stop이다.** G22 3회 output p95가 936.20·947.00·937.40으로 모두 972 미만이며 success는 15/15다(요청 실패가 아니라 생성이 일찍 끝남).
- **단일 1-rep PASS는 재현되지 않았다.** G21 warm 1회는 PASS였지만, 같은 u0.85의 G22 3회는 모두 output FAIL·aggregate FAIL.

### 18.5 다음 단계

1. **A2 승인 시**: `ignore_eos` 1회 실험으로 output 조기 stop 가설을 확인한다.
2. **승인 없으면**: 모델/정지 토큰(stop token) 조사를 먼저 한다.

## 19. G23 ignore_eos 3-rep D01 PASS (2026-12-09)

- 성격: §18 이후의 결과를 append-only로 기록한다. §13~§18은 수정하지 않는다.
- 원자료: `experiments/g23-ignore-eos/measure-result.md`, `experiments/g23-ignore-eos/metrics/g23-ignore-eos-rep0.json`·`-rep1.json`·`-rep2.json`, `experiments/g23-ignore-eos/metrics/g23-ignore-eos-rep0-requests.csv`, 대조군 `experiments/g22-sglang-iquest-u085-r3/measure-result.md`.
- 구성: `lmsysorg/sglang:v0.5.9` + IQuest-Coder-V1-14B-Instruct-int4, 16GB 단일 GPU, 5동시 × prompt 15,200 × output 1,024, mem-fraction 0.85, warm 3-rep, payload `ignore_eos=true`.

### 19.1 3-rep D01 표 (ignore_eos=true)

| rep | cache | output p95 | TTFT p95 (ms) | free MiB | success | D01 |
|---|---|---|---|---|---|---|
| 0 | warm | 1024.00 PASS | 720.83 PASS | 1637 PASS | 5/5 PASS | **PASS** (6축 전부) |
| 1 | warm | 1023.60 PASS | 384.52 PASS | 1637 PASS | 5/5 PASS | **PASS** (6축 전부) |
| 2 | warm | 1023.80 PASS | 509.85 PASS | 1637 PASS | 5/5 PASS | **PASS** (6축 전부) |

| aggregate | 값 |
|---|---|
| reps_done | 3/3 |
| aggregate all-reps pass | **True** |
| success total | 15/15 |
| output p95 min..max | 1023.60..1024.00 |
| TTFT p95 min..max | 384.52..720.83 |
| free MiB min | 1637 |

- 공통 6축: concurrency 5.00 · prompt_tokens 15200 · output_tokens(위 표) · success 1.00 · ttft_p95(위 표) · free_mib 1637(threshold 1,024)이 모두 PASS다(`g23-ignore-eos-rep{0,1,2}.json`의 `d01.overall: true`).

### 19.2 대조: ignore_eos=false (G22) vs true (G23)

| 조건 | 실험 | output p95 rep0 / rep1 / rep2 | D01 aggregate |
|---|---|---|---|
| ignore_eos=false | G22 | 936.20 / 947.00 / 937.40 — **3/3 FAIL** | **False** |
| ignore_eos=true | G23 | 1024.00 / 1023.60 / 1023.80 — **3/3 PASS** | **True** |

- 같은 u0.85 · IQuest-14B int4 · SGLang v0.5.9 · warm 3-rep 조건에서 두 실험의 차이는 payload의 `ignore_eos` 하나다.
- ignore_eos=false(G22)는 free·TTFT·success는 PASS였고 output 축(threshold 1,024)만 3회 모두 FAIL이었다. ignore_eos=true(G23)는 output 축까지 PASS로 aggregate all-reps pass가 True다.
- output 축 FAIL이 EOS 조기 종료 때문이라는 해석과 일치한다: EOS를 무시하면 3회 모두 1,024 근처까지 생성된다.

### 19.3 프로덕션 복구

| 항목 | 값 | 근거 |
|---|---|---|
| exp_down | true | `g23/measure-result.md` |
| prod_start | true | `g23/measure-result.md` |
| prod_healthy | true | `g23/measure-result.md` |
| prod_health_code | 200 | `g23/measure-result.md` |
| prod_recovered | **true** | `g23/measure-result.md` |
| vLLM 인스턴스 | `local-llm-vllm` **1개** (healthy) | `g23/raw/docker-ps-post-run.txt` |
| finished_at | 2026-12-09T19:24:18.2660097+09:00 | `g23/measure-result.md` |

### 19.4 한계

- **ignore_eos는 EOS를 무시하고 max_tokens까지 생성하게 한다.** 3회 모두 `finish_reason_counts`가 `length: 5`다(`g23-ignore-eos-rep{0,1,2}.json`). output 1,024는 자연 종료가 아니라 상한 도달이다.
- **D01 기계적 PASS이지 응답 품질 PASS가 아니다.** 동일 12문항 품질 평가는 아직 없다.
- rep0 req0은 output **1,016**(`finish_reason length`)이다. 클라이언트 카운트 차이로 rep0의 output p95는 1,024.00으로 계산됐다(`g23-ignore-eos-rep0-requests.csv`).

### 19.5 사고

- 스모크 selftest 파일 9개가 `.opencode/state/verifier-team-ornith15-iquest/`에 남았고, `del`이 guard로 차단되어 제거하지 못했다. 이 경로는 이 Task의 write_scope 밖이라 직접 손대지 않았다.

### 19.6 다음 단계

1. **ignore_eos 품질 평가**(동일 12문항)로 응답 품질을 확인한다.
2. **D01 3-rep 최종 채택 결정**을 내린다.

## 20. ignore_eos 품질 Run (2026-12-09)

- 성격: §19 뒤의 결과를 append-only로 기록한다. §13~§19는 수정하지 않는다.
- 원자료: `docs/research/2026-12-ornith15-iquest/experiments/g24-quality/out/summary.md`·`summary.json`, `raw/result-quality.json`, `run-result.md`.

### 20.1 실행

| 항목 | 값 | 근거 |
|---|---|---|
| 엔진·모델 | SGLang v0.5.9 + IQuest-Coder-V1-14B-Instruct-int4 | run-result.md |
| mem-fraction-static | 0.85 | run-result.md |
| endpoint / model | `http://127.0.0.1:18014/v1` / `iquest14` | summary.json |
| payload | `ignore_eos`, max_tokens 1024 | run-result.md |
| 문항 수 | 12 | summary.json `total` |
| 품질 러너 소요 | 249.1 s (exit=0) | result-quality.json `quality_seconds` |
| 실험 서버 health 200 도달 | 230 s | result-quality.json `exp_health_seconds` |
| 복구 구조 | `run-quality.ps1` 1회, try/finally | run-result.md |

### 20.2 결과 (rubric)

| 항목 | 값 | 근거 |
|---|---|---|
| 응답 파일 | 12 (`response-01..12.json`) | result-quality.json `response_files=12` |
| summary.json / summary.md | true / true | result-quality.json |
| rubric PASS | **3/12** | result-quality.json `rubric_passed=3`, `rubric_total=12` |
| PASS 문항 | py_regex_email, py_wordcount, rust_parse | summary.md |
| FAIL 문항 | 9 | summary.json `failed=9` |
| finish_reason | 12개 모두 `length` | summary.json, run-result.md |
| baseline(local-7b) 대비 우열 | N/A (API key 필요, BLOCKED) | g24-quality README §5 |
| 의미론적 정확성 | N/A (rubric이 판정하지 않음) | g24-quality README §4 |

| # | id | 판정 | 실패 check |
|---:|---|---|---|
| 01 | py_fib | FAIL | no_line_repeated_10x |
| 02 | py_dedupe | FAIL | no_line_repeated_10x |
| 03 | py_regex_email | PASS | - |
| 04 | py_wordcount | PASS | - |
| 05 | py_retry | FAIL | last_code_fence_closed |
| 06 | py_bst | FAIL | no_line_repeated_10x |
| 07 | js_debounce | FAIL | no_line_repeated_10x |
| 08 | ts_interface | FAIL | last_code_fence_closed, no_line_repeated_10x |
| 09 | go_http | FAIL | last_code_fence_closed, no_line_repeated_10x |
| 10 | rust_parse | PASS | - |
| 11 | sql_groupby | FAIL | no_line_repeated_10x |
| 12 | bugfix_offbyone | FAIL | no_line_repeated_10x |

### 20.3 복구

| 항목 | 값 | 근거 |
|---|---|---|
| exp_down | true | result-quality.json |
| prod_start | true | result-quality.json |
| prod_healthy | true | result-quality.json |
| /health 코드 | 200 | result-quality.json `prod_health_code` |
| vLLM 인스턴스 | `local-llm-vllm` **1개** (healthy) | result-quality.json `vllm_count=1`, run-result.md |
| prod_recovered | **true** | result-quality.json `prod_recovered=true` |
| finished_at | 2026-12-09T22:53:51+09:00 | result-quality.json |

### 20.4 해석

- **D01 기계적 PASS는 ignore_eos 덕분이다.** §19에서 ignore_eos=false(G22)는 output 축 3/3 FAIL, true(G23)는 3/3 PASS였다. 이번 Run도 12개 전부 `finish_reason=length`다.
- **그러나 기계적 품질 rubric은 3/12다.** 9개 FAIL은 반복(`no_line_repeated_10x`)과 fence 미닫힘(`last_code_fence_closed`)이다. 채택 전 인간 리뷰가 필요하다.
- **ignore_eos는 EOS를 무시하므로 품질 저하 위험이 있다.** 모델이 스스로 멈춘 지점을 지나 계속 생성하므로 반복·fence 깨짐이 나타날 수 있다.
- rubric은 의미론적 정확성을 판정하지 않는다. 3/12 PASS를 "더 똑똑하다"로 확장하지 않는다.
- 참고(불일치): run-result.md는 `no_line_repeated_10x` 9건으로 적었으나 summary.md 표 기준 해당 문항은 8개다(08·09는 fence도 실패, failed check 총 11건).

### 20.5 다음 단계

1. 9개 FAIL의 유형(빈 응답 / fence 미닫힘 / 반복)을 분류한다.
2. 정지 토큰(stop token) 원인을 조사한다.
3. 또는 ignore_eos 없이 output을 늘릴 다른 방법을 찾는다.

## 21. 최종 결과 요약 (2026-12-09)

### 21.1 D01 최종
- D01: 5동시, 프롬프트 p95 15,360 토큰, 출력 p95 1,024 토큰, TTFT p95 25초, 5개 모두 동시 생성.
- SGLang v0.5.9 + IQuest-Coder-V1-14B-Instruct-int4 + ignore_eos=true + mem-fraction 0.85 조건에서 3-rep aggregate all-reps pass True (19절).
- ignore_eos=false(G22)는 output 축 3/3 FAIL, true(G23)는 3/3 PASS. EOS 조기 종료가 병목이었다.
- free 1,637 MiB, TTFT p95 384.52~720.83 ms, success 15/15.

### 21.2 ignore_eos 품질
- 20절: 12문항 rubric 3/12 PASS (py_regex_email, py_wordcount, rust_parse). 9/12 FAIL (no_line_repeated_10x 8건, last_code_fence_closed 3건).
- 12개 모두 finish_reason=length (EOS 무시). output 1,024는 상한 도달.
- 의미론적 정확성은 rubric이 판정하지 않음 (N/A).

### 21.3 채택 상태
- 운영 모델은 local-7b (Qwen2.5-Coder-7B-Instruct-AWQ) 유지. IQuest-14B + SGLang + ignore_eos는 D01 기계적 PASS이나 품질 3/12로 채택 미정.
- baseline(local-7b) 대비 우열은 API key 401로 BLOCKED.

### 21.4 미해결
- ignore_eos 품질 평가 (9 FAIL 분류, 정지 토큰 조사).
- baseline 비교 (API key 접근 허가 후).
- D01 3-rep 최종 채택 결정.

## 22. 세션 재확인·G08 @15,200 기록 보완·커밋 동기화 (2026-12-10)

이 절은 §13~§21을 수정하지 않고 덧붙인다. 목적은 (a) 12-08~12-10 opencode 세션을 다시 읽어 확인한 결과를 정본에 남기고, (b) 미기록 수치를 보완하며, (c) 커밋되지 않았던 연구 산출물을 저장소에 반영하는 것이다.

### 22.1 세션 재확인 요약
- 확인 원천: opencode 세션 DB(local_llm 프로젝트 최상위 세션 1개, 12-08 이후 메시지 1,024건, 사람이 입력한 프롬프트 18건, 하위 세션 168개). 어시스턴트 텍스트·컴팩션 요약·git 이력을 대조했다.
- 세션은 §21 결론을 그대로 따른다. D01 기계적 PASS 구성은 SGLang v0.5.9 + IQuest-Coder-V1-14B-Instruct-int4 + `ignore_eos=true` + `mem-fraction-static 0.85`이며, 채택은 보류 상태다(§21.3).
- 세션 내부 집계 "알려진 누적 비용 $0.45"는 DB 기준 세션 누적($11.88, 11-28 이후)과 다르다. 집계 범위가 다르므로 두 값을 같은 의미로 쓰지 않는다.

### 22.2 G08 @15,200 결과 (§16 "미완료" 기록의 후속 측정)
§16.1은 15,200 재시도를 "w2 시간 초과로 미완료"로 적었다. 이후 12-09 21:05에 같은 구성으로 측정이 끝났고, 그 결과를 여기에 기록한다. §16은 수정하지 않는다.

- 구성: IQuest-Coder-V1-14B-Instruct-int4, vLLM v0.20.2, `--max-model-len 16384`, `--max-num-seqs 5`, `--max-num-batched-tokens 8192`, `--gpu-memory-utilization 0.85`, fp8 KV, prefix caching, shared-prefix, 워밍업 1회 제외, warm rep 1회.
- 원자료: `experiments/g16-iquest-vllm0202/metrics-15200/g16-iquest-vllm0202-b8192-u085-r1-15200.json`, `-summary.csv`, `-requests.csv`, `-stream.jsonl`, `nvidia-smi.csv`. 요약: `experiments/g16-iquest-vllm0202/measure-15200.md`.

| 축 | 값 | 임계 | 판정 |
|---|---:|---:|---|
| concurrency | 5 | 5 | PASS |
| prompt_tokens | 15,200 | ≥ 14,592 | PASS |
| output_tokens p95 | 923.2 | ≥ 1,024 | FAIL |
| success | 5/5 | ≥ 0.999 | PASS |
| TTFT p95 | 808.79 ms | ≤ 25,000 ms | PASS |
| free MiB (min) | 873 | ≥ 1,024 | FAIL |

- 부가: TTFT p50 798.33 ms, ITL p95 29.02 ms, tok/s 97.02, prefill 98,735 tok/s, KV cache peak 0.2616, waiting max 0, preempt 0. 요청별 output은 284 / 520 / 372 / 281 / 1,024이며 마지막 1건만 `finish_reason=length`다.
- HTTP 400은 없었다. §2 산식(15,200 + 1,024 + overhead ≤ 16,384, 여유 ≥ 137)과 일치한다.
- 판정: D01 overall FAIL(output, free). 1 rep이므로 3-rep 판정 대상이 아니다.
- 프로덕션 복구: `local-llm-vllm` 기동 후 `/health` 200, vLLM 컨테이너 1개, GPU 15,144 / 16,311 MiB. `prod_recovered=true`.
- 참고: 같은 계열의 선행 측정 r1 @15,320은 free 612, output p95 301.2였다(§16.2). 두 측정 모두 free 축 FAIL이며 기존 분석(IQuest-14B int4 weights + KV + WDDM 구조적 한계)과 일치한다.

### 22.3 G17 SGLang CLI 조사 (기록 누락 보완)
- 실험: `experiments/g17-sglang/README.md`. 대상 이미지 `lmsysorg/sglang:v0.5.9`를 CPU-only `--help`로만 확인했다. EXIT 0, 출력 93,042 bytes, `--gpus`·포트 publish·모델 로드 없음.
- 확인한 옵션: `--model-path`, `--served-model-name`, `--host`, `--port`, `--mem-fraction-static`, `--max-running-requests`, `--context-length`, `--tp-size`, `--trust-remote-code`, `--tool-call-parser`, `--disable-radix-cache`. 원문 줄 번호는 README에 있다.
- Ornith 기동 명령은 초안이며 실행하지 않았다. GPU 사용 없음.
- 판정: 조사 완료, 측정 0회. 실제 G05 SGLang(Ornith) 재시도의 입력으로만 쓴다. §17의 G05 OOM 결과와 충돌하지 않는다.

### 22.4 커밋 상태 정정 (12-10 점검)
- 12-10 점검 시점에 추적 중인 소스 변경은 없었다. 스테이징된 파일도 없고, `git diff HEAD`는 종료 코드 0이었다. 앞서 `git status`에 보인 `M` 1,614건은 인덱스 메타데이터(stat)만 어긋난 것이며 내용 변경이 아니었다(샘플 blob 해시가 HEAD와 동일, `core.filemode=false`, `core.autocrlf=true`).
- 실제로 커밋되지 않았던 것은 추적되지 않는 파일이었다: `docs/research/2026-12-ornith15-iquest/` 전체, `scripts/experiments/bench_5x15k.py`(측정 하네스, §13~§21 모든 수치의 생성 스크립트), 그리고 `.opencode/state/` 하위 130개.
- 이 절의 커밋으로 연구 산출물과 하네스를 저장소에 반영한다(22.5 참고).

### 22.5 커밋 범위와 제외 항목
- 포함: `docs/JOURNAL.md`(§22 추가), `docs/research/2026-12-ornith15-iquest/`(`.gitignore`의 `*.log` 43개 제외), `scripts/experiments/bench_5x15k.py`, `docs/research/2026-12-ornith15-iquest/analysis/decision.md`(§10 추가).
- 미포함 1: `.gitignore`의 `*.log` 규칙 때문에 raw 로그 43개(예: `vllm-startup.log`, `pull-attempt.log`)는 로컬에만 있다. 일지가 이 로그를 근거로 인용하므로, 보관 방식(예외 규칙 또는 별도 아카이브)은 사용자 결정 사항으로 남긴다. 규칙을 임의로 우회하지 않았다.
- 미포함 2: `.opencode/state/` 130개는 verifier 팀의 체크리스트·상태 파일이다. 하네스 산출물이므로(AGENTS.md §0) 이번 커밋에서 제외했다. 판정 근거가 필요하면 별도 결정한다.
- 미포함 3: 루트의 잔여물 `%LOG%`(12-04 compose up 로그, exp-ornith 헬스 실패), `%DOCKER_CONFIG%/config.json`(내용 `{}`, 셸 변수 미확장으로 생긴 이름), `script_sha256`(g01·g02·g12·g13 측정 JSON 해시 목록, 백슬래시 경로)은 삭제하지 않고 남겼다. 정리는 확인 후 진행한다.
- 비밀값 점검: 연구 디렉터리와 하네스를 토큰·키 패턴과 `*_KEY/_TOKEN/_SECRET` 환경변수 형식으로 검색해 일치 항목이 없었다. 로그의 `credential` 문구는 Docker 오류 메시지 원문이다.

### 22.6 정정 사항 (§21 및 연구 문서의 표현)
1. "IQuest-14B free 1GiB 구조적 불가"(§13, §16, decision.md §2)는 **vLLM 구성 기준**이다. SGLang `mem-fraction-static 0.85`에서는 3-rep 모두 free 1,633~1,661 MiB로 통과했다(§18, §19). 결론 문구는 "vLLM 구성에서 불가, SGLang u0.85에서는 통과"로 읽어야 한다.
2. §21.1 D01 PASS는 기계적 PASS다. 출력 길이를 `ignore_eos`로 1,024에 강제했으므로, 요구 고정(D01 출력 p95 1,024)을 같은 조건의 "자연 종료 분포"로 본 것이 아니다. 품질 rubric 3/12(§20)가 이를 뒷받침한다.
3. 측정 프롬프트 15,200은 D01 기준 p95 15,360과 다르다. 측정 문서(`measure-15200.md` §2)는 프롬프트 축 임계를 0.95×15,360 = 14,592로 두었다. 요구 고정(15,360)과 이 임계 완화의 차이는 사용자 판단이 필요하다.

### 22.7 점검에서 확인된 미실행 항목
- AGENTS.md §2는 서버 변경 후 `infra/scripts/phase2_check.py` 10/10과 헬스 복구 확인을 요구한다. 12-08~12-10 세션의 도구 기록에서 이 스크립트가 실행된 흔적은 없다(bash·shell 도구 모두). 헬스(`/health` 200) 확인만 여러 번 했다. **미실행, 사용자 승인 후 실행 필요.**
- 이 절을 쓰는 과정에서 서버 상태는 확인하지 않았다(문서·git 작업만 수행). 마지막으로 기록된 상태는 22.2의 G08 측정 후 복구 결과다.

### 22.8 사용자 결정 필요 항목
1. `ignore_eos` D01 PASS를 채택 근거로 인정할지, 품질 3/12를 근거로 보류할지(§21.3 유지).
2. 12문항 품질 rubric 작업이 AGENTS.md §0 범위(편집 정확도 개선은 범위 밖)에 드는지 판단. 드는 것으로 보면 해당 작업의 연속 실행을 중단한다.
3. `phase2_check.py` 10/10 실행 승인.
4. raw `*.log` 43개 보관 방식.
5. 잔여물 3개(`%LOG%`, `%DOCKER_CONFIG%/config.json`, `script_sha256`)와 `.opencode/state/` 130개의 처리.
6. 남은 외부 입력: G09~G11 자산(GGUF Q4_K_M, NVFP4, DFlash, 로컬 미발견), baseline 비교용 API key(LITELLM_MASTER_KEY, OPENAI_API_KEY 미설정, 401), G05/G06 재측정을 위한 GPU 실행 승인.

## 23. 정정·보완 (2026-12-10, 이번 세션 대조 결과)

- 성격: §13~§22는 수정하지 않고 정정·보완만 덧붙인다. 기존 수치·판정은 삭제하지 않는다.
- 이번 세션에서 다시 읽은 파일: `docs/JOURNAL.md`, `docs/research/2026-12-ornith15-iquest/analysis/quality.md`, `docs/research/2026-12-ornith15-iquest/experiments/g24-quality/out/summary.md`, `README.md`, `docs/research/2026-12-ornith15-iquest/analysis/metrics.md`. 서버 상태는 확인하지 않았고, `phase2_check.py`도 실행하지 않았다.

### 23.1 §22.7의 "마지막 기록 상태" 정정

- `docs/JOURNAL.md:1607`의 "마지막으로 기록된 상태는 22.2의 G08 측정 후 복구 결과다"는 표현은 §20.3과 충돌한다.
- §22.2 G08은 `finished_at=2026-12-09T21:05` 부근, `prod_recovered=true`, `local-llm-vllm` 1개, `/health` 200을 기록했다.
- §20.3은 `finished_at=2026-12-09T22:53:51+09:00`, `prod_recovered=true`, `/health` 200, `local-llm-vllm` 1개 healthy를 기록했다.
- 따라서 이 일지에 기록된 **최종 복구 상태는 §20.3**이다. §22.7의 문장은 "22.2의 G08 복구 결과와 이후 20.3의 G24 복구 결과 중 20.3이 더 늦다"로 읽어야 한다.
- §22.7의 `phase2_check.py` 10/10 미실행 지적은 그대로 유효하다. 이번 턴에서도 실행하지 않았다.

### 23.2 §21.2의 9/12 FAIL 표현 정정

- `docs/JOURNAL.md:1539`의 "9/12 FAIL (no_line_repeated_10x 8건, last_code_fence_closed 3건)"은 8+3=11개 check 실패를 9개 FAIL 문항에 매핑한 표현이다.
- §20.2 표 기준 실패 check는 다음과 같다:
  - 01 py_fib: `no_line_repeated_10x`
  - 02 py_dedupe: `no_line_repeated_10x`
  - 05 py_retry: `last_code_fence_closed`
  - 06 py_bst: `no_line_repeated_10x`
  - 07 js_debounce: `no_line_repeated_10x`
  - 08 ts_interface: `last_code_fence_closed`, `no_line_repeated_10x`
  - 09 go_http: `last_code_fence_closed`, `no_line_repeated_10x`
  - 11 sql_groupby: `no_line_repeated_10x`
  - 12 bugfix_offbyone: `no_line_repeated_10x`
- 집계: `no_line_repeated_10x` 8건, `last_code_fence_closed` 3건, 합계 11건. 실패 문항은 9개다.
- `docs/research/2026-12-ornith15-iquest/experiments/g24-quality/run-result.md`는 `no_line_repeated_10x` 9건으로 적었고, `out/summary.md` 표 기준은 8건이다. 이 차이는 이번 정정에서 해소하지 않는다. 원자료를 다시 대조해야 한다.
- 따라서 "9/12 FAIL"은 문항 수, "8건+3건"은 check 실패 수로 구분해서 읽어야 한다.

### 23.3 §20의 산출물 목록 보완

- §20.1은 `out/summary.md`, `out/summary.json`, `raw/result-quality.json`, `run-result.md`를 원자료로 적었다.
- 실제 G24 디렉터리에는 이 외에도 다음 산출물이 있다:
  - `docs/research/2026-12-ornith15-iquest/experiments/g24-quality/run_quality.py`
  - `docs/research/2026-12-ornith15-iquest/experiments/g24-quality/README.md`
  - `docs/research/2026-12-ornith15-iquest/experiments/g24-quality/out/response-01.json` ... `response-12.json`
  - `docs/research/2026-12-ornith15-iquest/experiments/g24-quality/out/summary.json`
- 따라서 G24 Run은 12개 응답 파일, 러너, README, summary, run-result, raw 결과를 포함한 산출물 세트로 기록해야 한다.
- 이번 턴에서는 G24 산출물을 수정하지 않았다.

### 23.4 `quality.md` coding 12/12와 G24 3/12는 다른 척도다

- `docs/research/2026-12-ornith15-iquest/analysis/quality.md:36-56`의 IQuest coding 12/12는 objective check다. 12개 프롬프트, temperature 0, seed 42, `max_tokens=700`, 순차 실행, `finish_reason=stop`이며 `ast.parse` 성공 또는 요구 키워드/API 존재를 판정한다.
- `docs/research/2026-12-ornith15-iquest/experiments/g24-quality/out/summary.md:5`의 3/12는 `ignore_eos=true`, `max_tokens=1024` 조건에서의 기계 rubric이다. 판정 check는 `no_line_repeated_10x`, `last_code_fence_closed`다.
- 두 수치는 같은 모델(IQuest-Coder-V1-14B-Instruct-int4)에 대한 다른 조건·다른 rubric이다. 12/12에서 3/12로 "품질이 떨어졌다"고 직접 비교하면 안 된다.
- 또한 `quality.md`는 Ornith coding 12문항을 미실행으로 적고 있다. baseline(`local-7b`) 대비 우열은 API key 401로 BLOCKED다.
- 결론: objective check PASS, 기계 rubric 3/12, 의미론적 정확성 N/A, baseline 우열 BLOCKED를 각각 따로 기록한다.

### 23.5 README와 metrics.md의 현재 결과 불일치

- `README.md`는 2026-12-08 갱신 기준으로 "3-rep D01 통과 없음", "IQuest free 구조적 불가", "G05~G11 BLOCKED"를 남기고 있다.
- `docs/research/2026-12-ornith15-iquest/analysis/metrics.md:51`은 "3-rep 전부 D01 통과한 구성은 없다"고 적고, `:127`은 "16 cell 중 D01 PASS는 1개"라고 적는다.
- 현재 일지 기준으로는 §19의 SGLang v0.5.9 + IQuest-Coder-V1-14B-Instruct-int4 + `ignore_eos=true` + `mem-fraction-static 0.85` 조건이 3-rep aggregate all-reps pass True다.
- §22.6은 vLLM 구성에서 free 1GiB 구조적 불가, SGLang u0.85에서는 통과로 정정했다. README와 metrics.md는 이 정정을 반영하지 않았다.
- 이번 턴에서는 README와 metrics.md를 수정하지 않았다. 이 두 문서는 G01~G13 시점의 스냅샷으로 읽고, 현재 결과는 §19~§23을 우선한다.

### 23.6 §22.8 항목 6의 표현 정정

- `docs/JOURNAL.md:1615`의 "G05/G06 재측정을 위한 GPU 실행 승인"은 G06이 이미 G20~G23으로 측정된 뒤라 부정확하다.
- 현재 필요한 입력은 다음으로 구분한다:
  1. G05 재시도 승인: SGLang v0.5.9 + Ornith-1.5-9B. §17에서 OOM/실패로 기록됐고, §22.3의 CLI 조사 결과를 입력으로 사용한다.
  2. G06 추가 측정 승인: 필요하면 `ignore_eos` 없는 자연 종료 동작, 품질, 또는 다른 mem-fraction 조건을 추가로 측정한다.
  3. G09~G11 자산 확보: GGUF Q4_K_M, NVFP4, DFlash 등 로컬 미발견 자산.
  4. baseline 비교용 API key 접근 허가: `LITELLM_MASTER_KEY`, `OPENAI_API_KEY` 미설정으로 401 BLOCKED.
- §16.1에 따르면 `lmsysorg/sglang:v0.5.9`와 `vllm/vllm-openai:v0.19.1` 이미지는 로컬에 있다. 따라서 이미지 부재는 현재 blocker가 아니다.
- 따라서 "G05/G06 재측정"이 아니라 "G05 재시도 또는 G06 추가 측정"으로 기록해야 한다.

### 23.7 읽기 규칙

- §13~§22의 기존 수치와 판정은 삭제하지 않는다. 충돌하는 요약 문장은 §23을 우선한다.
- 이번 턴의 변경은 `docs/JOURNAL.md` append만 수행했다. 코드, 서버, 커밋, 푸시는 수행하지 않았다.
- 남은 외부 입력은 §22.8과 §23.6에 정리된 항목이다.

## 24. 새 목표: Qwen3.8-27B 서빙 — 리서치 (2026-12-11)

- 사용자가 다음 목표를 정했다: (1) 이 서버에서 Qwen3.x 최신 27B를 구동해 추론 성공, (2) 5개 요청 동시 추론을 가능한 한 빠르게 지원.
- 대상: `Qwen/Qwen3.8-27B` (HF 등록 2026-08-05, Apache-2.0). D01 값은 변경하지 않았다.
- 수행: 웹 조사 5갈래 병렬. 서버 기동·모델 다운로드·측정 0건.
- 판정(웹 자료·계산, 미실측):
  - 목표 1은 llama.cpp + GGUF 양자화로 가능해 보인다.
  - vLLM/SGLang의 BF16·FP8·INT4·NVFP4는 16GB에 들어가지 않는다.
  - 목표 2는 3-bit + q8_0 KV로 5×16,384 적재가 계산상 가능하다(여유 약 996 MiB).
  - **D01 충돌**: 캐시 없는 TTFT 25초에는 prefill 3,072 tok/s가 필요하고, 같은 GPU 보고값은 약 950 tok/s 이하다. 임계는 유지하며 실측 후 사용자 결정.
- 원자료: `docs/research/2026-12-qwen27b/README.md`, `01-model-memory.md` ~ `05-speed-concurrency.md`.
