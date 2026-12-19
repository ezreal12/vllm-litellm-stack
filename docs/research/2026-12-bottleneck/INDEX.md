# INDEX — 2026-12 병목 리서치 전 항목 색인

- 작성: w6(종합) · 2026-12-02
- 범위: A1~G4. 각 행은 산출물 문서 1개에 대응한다.
- 기준 버전: vLLM `v0.11.0` tag, commit `b8b302cde434df8c9289a2b465406b47ebab1c2d` (2025-10-10). main 은 delta 로만 표기한다.
- 상태 정의: `done` = 문서 존재 + 1차 출처 2개 이상. 예외가 있으면 비고에 사유를 적는다.
- `1차출처수` = 해당 문서가 직접 인용한 1차 출처·원자료 수(중복 제거, 문서 기준 대략값). F/G 는 종합 문서가 인용한 상위 출처 수다.
- 빈칸은 없다. 값이 없는 항목은 `없음`으로 적었다.

## 1. 질문

A1~G4 의 각 항목이 어떤 문서로 답해졌고, 1차 출처가 2개 이상인지 한 표로 확인할 수 있는가?

## 2. 방법

- w1~w5 의 23개 문서와 5개 로그를 읽고, 영역별 항목 ID 를 문서 단위로 부여했다.
- 각 문서의 질문·1차 출처 인용·한계를 확인해 `1차출처수`와 `상태`를 채웠다.
- F/G 는 이번 w6 산출물이며, 인용한 상위 출처 수를 적었다.

## 3. 근거 — 전 항목 색인

| id | 질문 | 문서경로 | 1차출처수 | 상태 | 비고 |
|---|---|---|---:|---|---|
| A1 | 동시성 요구 3/5/5×32k 의 불일치와 TTFT SLO 후보(5s/10s/20s)는 무엇인가? | `docs/research/2026-12-bottleneck/A-requirements.md` | 10 | done | 요구 미확정. 5×15k·20s 는 21.3~21.4s 로 미달 [L02][L10] |
| A2 | 기존 원자료를 워크로드별로 재정리한 기준선은 무엇인가? | `docs/research/2026-12-bottleneck/A-baseline.md` | 8 | done | 5동시 24k 21.4s 와 29.9s 를 조건 차이로 병기 [L02][L03] |
| A3 | `5L−4S` shared prefix 로 5×32k KV 가 가능한가? | `docs/research/2026-12-bottleneck/A-shared-prefix.md` | 6 | done | util0.70 + S≥14,652 + 출력≤1k 조건부. util0.90 은 free 306 MiB 로 G5 실패 [L03][L04] |
| A4 | 해결책으로 재제안하지 않을 기법 목록은 무엇인가? | `docs/research/2026-12-bottleneck/A-rejected.md` | 6 | done | draft·ngram·backend·fp8 KV·batch 65536/32768·priority·batch 미세조정 [L06][L07][L11] |
| B1 | V1 스케줄러의 토큰 예산·chunked prefill·정책은 어떻게 동작하는가? | `docs/research/2026-12-bottleneck/B-scheduler.md` | 6 | done | 기본 2048·128·fcfs. preemption 시 computed 0 리셋 [V01][V02] |
| B2 | KV 블록 할당·단편화·util 예약·max_model_len 은 어떻게 작동하는가? | `docs/research/2026-12-bottleneck/B-kv-manager.md` | 9 | done | `num_blocks = available_memory // page_size // num_layers` [V06] |
| B3 | prefill 비용 중 prompt 토큰에 비례/초선형인 구간과 축소 레버는 무엇인가? | `docs/research/2026-12-bottleneck/B-prefill-cost.md` | 9 | done | attention O(L²) 는 알고리즘 추정. 실측 없음 [V10] |
| B4 | APC 는 무엇을 키로 적중하며 `queries`/`hits` 는 무엇을 세는가? | `docs/research/2026-12-bottleneck/B-apc.md` | 14 | done | full block·부모 해시. prefill 만 줄임 [Q01][Q02] |
| B5 | AWQ Marlin/FP8 W8A8/NVFP4/KV fp8 은 sm_120 에서 가능한가? | `docs/research/2026-12-bottleneck/B-quant-kernels.md` | 19 | done | 커널 존재와 공식 보증을 분리. 일부 PTX JIT 추정 [V20][Q04] |
| B6 | sm_120 에서 vLLM 이 기본 선택하는 attention 백엔드는 무엇인가? | `docs/research/2026-12-bottleneck/B-backends.md` | 8 | done | 코드의 Blackwell 분기는 SM10.0 만. sm_120 은 일반 경로 [V17][V18] |
| B7 | queue/prefill/TTFT/ITL/KV/prefix 지표의 정의와 Prometheus 이름은? | `docs/research/2026-12-bottleneck/B-metrics.md` | 7 | done | TTFT 와 prefill_time 을 분리. TPOT deprecated [Q09] |
| B8 | sm_120·long prefill·APC·FP8·NVFP4 관련 알려진 이슈는 무엇인가? | `docs/research/2026-12-bottleneck/B-issues.md` | 11 | done | 이슈 12건. 버전·환경이 제각각 [Q10] |
| C1 | `max_parallel_requests: 5` 는 5세션에서 무엇을 보장하며 6번째는 어디로 가는가? | `docs/research/2026-12-bottleneck/C-gateway.md` | 8 | done | cap5 는 5건 수용≠5건 동시실행. 초과는 429, 큐 없음 [L14][L15] |
| C2 | `history_compaction.py` 는 무엇을 자르고 품질에 어떤 영향인가? | `docs/research/2026-12-bottleneck/C-compaction.md` | 7 | done | 기본 16메시지·240자. tool_calls 손실 위험은 코드 분석 [L16] |
| C3 | vLLM+LiteLLM 이 opencode 의 OpenAI 호환 표면을 제공하는가? | `docs/research/2026-12-bottleneck/C-compat.md` | 12 | done | tool_choice 기본 none·parallel_tool_calls 무시·error.code:int. 라이브 미검증 [Q06][Q08][L18] |
| D1 | 16GB 단일 GPU 에서 5×32k 를 유지할 3~8B 모델과 KV 비용은? | `docs/research/2026-12-bottleneck/D-models.md` | 10 | done | Qwen3-4B 22.5GiB·Phi 20GiB·Coder-3B 5.625GiB. Llama/Gemma config 401 [M01][M02][M03] |
| D2 | sm_120+vLLM 0.11.0 에서 5×32k 를 유지할 가중치 양자화는? | `docs/research/2026-12-bottleneck/D-quant.md` | 8 | done | 8-bit 은 17.52GB > 14.4GB. 5×32k 에서 AWQ 유지 [L20][M08] |
| D3 | KV 압축·폐기·오프로드 6방식의 품질·성숙도·0.11.0 지원은? | `docs/research/2026-12-bottleneck/D-kv-compression.md` | 6 | done | 네이티브는 FP8 per-tensor 뿐. 지연 이득 0 [Q03][M08] |
| D4 | 7B→3B 증류+QLoRA 를 16GB 에서 계획할 수 있는가? | `docs/research/2026-12-bottleneck/D-distill-qlora.md` | 12 | done | 교사 생성 4,630h·전체 219일. 실행 금지 [L21][L23] |
| D5 | 후보 모델·데이터·교사를 상업 서비스에 쓸 수 있는가? | `docs/research/2026-12-bottleneck/D-licenses.md` | 9 | done | Coder-3B 비상업. Qwen3/Phi 상업 가능. Gemma 증류 주의 [M10][M11] |
| E1 | 외부 저장소 8개의 commit·license·sm_120 관련성은? | `docs/research/2026-12-bottleneck/E-repos.md` | 11 | done | vLLM 0.11.0 vs main 약 13개월 차이 [R01] |
| E2 | 논문 16편이 우리 병목 결정을 실제로 바꾸는가? | `docs/research/2026-12-bottleneck/E-papers.md` | 19 | done | 수치는 타 GPU 보고값. AWQ/PagedAttention 외 즉시 결정 없음 [P01][P08] |
| E3 | sm_120 FP4/FP8·WSL2·TP=2·GPU 업그레이드의 가능성과 한계는? | `docs/research/2026-12-bottleneck/E-hardware.md` | 10 | done | 하드웨어 FP4/FP8 존재, vLLM 0.11.0 sm_120 경로 미확인 [H02][M08] |
| F1 | 전 항목의 문서 경로·출처 수·상태를 한 표로 색인할 수 있는가? | `docs/research/2026-12-bottleneck/INDEX.md` | 30 | done | 이 문서. 30행, 빈칸 0 |
| F2 | w1~w5 의 출처 후보를 하나의 대장으로 병합할 수 있는가? | `docs/research/2026-12-bottleneck/SOURCES.md` | 108 | done | L/V/Q/M/R/P/H 전역 ID. 각 항목 인용·스냅샷 포함 |
| F3 | 출처 간 불일치와 채택 근거는 무엇인가? | `docs/research/2026-12-bottleneck/CONTRADICTIONS.md` | 12 | done | 12건. 요구·KV·TTFT·Blackwell·FP8·compaction 등 |
| G1 | 전체 리서치를 한 페이지로 요약할 수 있는가? | `docs/research/2026-12-bottleneck/SUMMARY.md` | 25 | done | 문제·기준선·옵션·권고·미해결 |
| G2 | 실행 가능한 옵션 7개 이상의 효과·비용·위험·신뢰도·반증은? | `docs/research/2026-12-bottleneck/G-options.md` | 20 | done | 옵션 10개. 추정 라벨 포함 |
| G3 | 결정 목록·미해결·다음 단계는 무엇인가? | `docs/research/2026-12-bottleneck/G-decisions.md` | 15 | done | 결정 10건·미해결 12건. 실행 없음 |
| G4 | w1~w5 의 과정·타임라인·막힌 점·재시도를 병합할 수 있는가? | `docs/research/2026-12-bottleneck/PROCESS.md` | 28 | done | 로그 5개+문서 23개 병합. 실행·측정 0건 |

## 4. 우리 환경 적용

- 이 색인은 5동시·16GB·sm_120 환경의 결정 입력 목록이다. `done` 은 문서 작성 완료를 뜻하며, 미확인 비고는 별도 확인 대상이다.
- 결정 문서(G3)는 이 표의 `미확인` 비고를 “필요 입력”으로 가져간다.

## 5. 한계

- `1차출처수`는 문서별 인용을 중복 제거한 대략값이다. 정확한 개별 인용 수와 다를 수 있다.
- F/G 문서는 1차 출처를 새로 fetch하지 않고 w1~w5 스냅샷과 로그를 재인용했다. 새 측정·실행은 0건이다.
- D1 의 Llama/Gemma config, C3 의 라이브 opencode, B5 의 sm_120 커널은 미확인 상태다. `done`은 “문서 작성 완료”이지 “사실 확정”이 아니다.

## 6. 반증

- 이 색인의 행 수나 상태가 틀렸다면, 해당 문서의 1차 출처 수가 2개 미만이거나 문서가 존재하지 않을 때다. 그 경우 상태를 `failed`로 내려야 한다.
- `done`을 “검증 완료”로 읽으면 반증된다. 미확인 항목은 비고에 명시했다.

## 7. 결정 영향

- 이 색인은 결정 문서(G3)의 입력 목록이다. 상태가 `done`이어도 미확인 비고가 있으면 결정 전에 해당 항목을 먼저 확인한다.
- 새 실험은 INDEX 의 `미확인` 비고를 입력으로 설계하되, 실행 금지 해제 후에만 수행한다.
