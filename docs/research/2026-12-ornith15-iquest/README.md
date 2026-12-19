# 2026-12 Ornith-1.5-9B / IQuest-14B 16GB 실험 (G01~G13) — 문서 지도

- 갱신: 2026-12-08 (KST), task **w5** (wave 2, profile write), run `run_inst_af82cb368efc40538611_70`
- 범위: 16GB 단일 GPU(RTX 5060 Ti, 16,311 MiB)에서 `ornith-ai/Ornith-1.5-9B`(BF16→bnb NF4, GGUF, NVFP4)와 `IQuest-Coder-V1-14B-Instruct`(int4)를 **5동시 × 15,340~15,350 프롬프트 × 1,024 출력**으로 측정한 G01~G13의 원자료·분석·결정.
- 표기: `[raw:경로]`=원자료, `[파일:경로]`=이 디렉토리 문서, `BLOCKED`=제약으로 실행 불가, `N/A`=미측정. **실행하지 않은 값은 성공으로 추측하지 않는다.**
- 정본 수치: 이 README는 요약이며, 판정·수치는 `analysis/metrics.md`(A01) 표와 `experiments/gNN/metrics/*` 원자료를 따른다.

## 0. 결론 요약

1. **3-rep 전부 D01을 통과한 구성은 없다.** 측정된 9개 arm(G01·G02·G03×2·G04×2·G12 best×2·G13)은 모두 `free`(일부 `ttft`·`output`)에서 D01 FAIL이다. D01 = 5동시·prompt≥14,592·output p95≥972·success≥0.999·TTFT p95≤25,000ms·free≥1,024MiB.
2. **가장 가까운 후보는 Ornith bnb NF4 `b4096 / util 0.85`.** G12 16 cell 중 유일한 D01 PASS는 이 구성의 warm 1회(TTFT p95 1,383.2ms, free 2,112~2,130MiB, output p95 1,023.0)다. 3-rep 재현은 아직 없다(재실행 금지).
3. **IQuest-14B는 16GB에서 free≥1GiB가 구조적 불가.** int4 weights 8.1GiB + KV 4.17GiB(78,048 tok) + WDDM → free는 util 0.90에서 27~100, util 0.85에서 362~579MiB.
4. **대안 엔진·버전·자산(G05~G11)은 BLOCKED.** `docker pull`이 Windows credential helper 오류로 실패(hello-world도 동일), GGUF/NVFP4/DFlash는 로컬 자산 0개.
5. **현재 PC 결정: 프로덕션 유지(`local-7b`, Qwen2.5-Coder-7B-Instruct-AWQ / vLLM 0.11.0).** 근거·다음 단계는 `analysis/decision.md`.

## 1. 문서 지도

| 영역 | 문서 | 내용 | 상태 |
|---|---|---|---|
| 하네스 명세 | `bench-spec.md` | 5×15K 하네스 계약·지표 정의·D01·파일 스키마·스모크 | 완료 |
| 실험 매트릭스 | `matrix.md` | 사전등록 G01~G13 config·rep·중단 조건 S1~S7 | 완료(사전등록) |
| 사전확인 | `preflight.md` | GPU·Docker·모델/엔진 자산·디스크·리스크 R1~R7 | 완료 |
| 실행 런북 | `runbook.md` | A안 stop→up→health→측정→down→start→복구 명령 | 완료 |
| 품질 근거 | `quality-tool.md` | tool/coding/reasoning/proxy 근거(기존 원자료 재인용) | 완료 |
| **성능 분석** | `analysis/metrics.md` (A01) | G01~G13 D01 마스터 표 + rep별 TTFT/ITL/prefill/KV/waiting/preempt/free + 원자료 경로 | **완료** |
| **품질 분석** | `analysis/quality.md` (A02) | tool 5/5·1/1, coding 12/12, reasoning, semantic 한계 | **완료** |
| **결정** | `analysis/decision.md` (A03) | 현재 PC 최선·불가능 이유·다음 단계 | **완료** |
| 실험 원자료 | `experiments/g01`~`g13/` | 각 `summary.md` + `metrics/` + `raw/` | 아래 §2 |
| **정본 일지** | `docs/JOURNAL.md` §13 | 이 README는 요약이다. 날짜·실험 목적·제약·G01~G13 결과·D01 판정·APC·blocker·round/cost·검증 조건·사고·후속 단계의 정본은 `docs/JOURNAL.md` §13과 `analysis/metrics.md` | §13 |

## 2. G01~G13 판정 표 (요약)

세부 수치·rep별 표·원자료 경로는 `analysis/metrics.md` §1을 정본으로 본다.

| G | 실험 | reps | D01 | 핵심 수치 (TTFT p95 / free min) | 원자료 |
|---|---|---:|---|---|---|
| G01 | Ornith bnb NF4 / v0.19.1 / shared 15,340 | 3 (15/15) | FAIL(free) | 1,343.3~1,656.3ms / 257MiB | `experiments/g01-ornith15-baseline/metrics/ornith15-shared-c5-15340.json` |
| G02 | IQuest int4 / v0.19.1 / shared 15,350 | 3 (15/15) | FAIL(free) | 690.5~13,012.4ms / 282MiB | `experiments/g02-iquest14-baseline/metrics/iquest14-shared-c5-15350.json` |
| G03 | Ornith APC (shared vs unique) | 3+3 | shared FAIL(free), unique FAIL(ttft·free) | unique 28,321~28,414ms / 256MiB | `experiments/g03-ornith-apc/metrics/ornith15-unique-c5-15340b.json` |
| G04 | IQuest APC (shared vs unique) | 3+3 | shared FAIL(free), unique FAIL(ttft·free) | unique 90,558~98,435ms / 192MiB | `experiments/g04-iquest-apc/metrics/iquest14-unique-c5-15350.json` |
| G05 | Ornith + SGLang v0.5.9 | 0 | **BLOCKED**(이미지 pull) | — | `experiments/g05-ornith-sglang/metrics/blocked.json` |
| G06 | IQuest + SGLang v0.5.9 | 0 | **BLOCKED**(이미지 pull) | — | `experiments/g06-iquest-sglang/metrics/blocked.json` |
| G07 | Ornith v0.19.1 vs v0.20.2 | 0 | **BLOCKED**(이미지 pull) | — | `experiments/g07-ornith-vllm0202/metrics/blocked.json` |
| G08 | IQuest v0.19.1 vs v0.20.2 | 0 | **BLOCKED**(이미지 pull) | — | `experiments/g08-iquest-vllm0202/metrics/blocked.json` |
| G09 | Ornith GGUF Q4_K_M | 0 | **BLOCKED**(자산 부재) | — | `experiments/g09-ornith-gguf/metrics/blocked.json` |
| G10 | Ornith NVFP4(modelopt) | 0 | **BLOCKED**(자산 부재) | — | `experiments/g10-ornith-nvfp4/metrics/blocked.json` |
| G11 | Ornith + DFlash draft | 0 | **BLOCKED**(자산 부재) | — | `experiments/g11-ornith-dflash/metrics/blocked.json` |
| G12 | batch×util 16 cell + best 3 reps | 8×2 + 3+3 | cell PASS 1/16; best3 FAIL | 유일 PASS: ornith b4096/u0.85 warm 1,383.2ms / 2,130MiB | `experiments/g12-batch-util/metrics/{cycle-*.json,g12-*.json}` |
| G13 | IQuest int4 + fast tokenizer | 3 (15/15) | FAIL(free) | warm 305.0~520.9ms / 237MiB | `experiments/g13-iquest-fast-tokenizer/metrics/g13-iquest-fast2.json` |

- 측정 완료 arm의 **success는 전부 15/15**(G12 16 cell 80/80). D01 FAIL은 실패가 아니라 결과다.
- G05~G11 blocker 원문: `error getting credentials - err: exit status 1, out: A specified logon session does not exist. It may already have been terminated.` (`experiments/g05-ornith-sglang/metrics/blocked.json:9`). G09~G11은 자산 스캔 0건 + 동일 pull 오류.

## 3. A안 불변 조건 (이 조사가 지킨 것)

1. 한 번에 GPU 컨테이너 **1개**. 실험 전 프로덕션 `local-llm-vllm` stop → 종료 후 start + `/health=200` + vLLM ≤1 확인. 동시 vLLM 2개 0회.
2. 하드웨어 구매·GPU 추가·클라우드 GPU·유료 API 미사용. **현재 16GB GPU만** 사용.
3. `infra/docker-compose.yml`·`infra/.env`·`infra/litellm/config.yaml` **수정 없음**. 실험은 임시 compose/project로만 기동.
4. 새 이미지 pull 반복 안 함(credential 환경 blocker 인정). 로컬 vLLM 0.19.1로 가능한 실험만 수행.
5. G12 16 cell·best 3 reps 재실행 안 함. G13은 1회만 재시도(2차 성공, 3차 없음), 실패 시 blocked 확정 규칙 준수.
6. git commit/push/reset/checkout/clean 없음. write_scope 밖 파일 수정 없음.
7. 각 실험은 raw log·config snapshot·metrics JSON·nvidia-smi·D01 표를 남겼다.

## 4. 프로덕션 복구 상태

- G05~G08: `local-llm-vllm` 1개 healthy, `/health=200`, 실험 컨테이너 기동 0회, GPU used/free 15,435/616 MiB (`g05/metrics/blocked.json` recovery).
- G09~G11: 실험 기동 0회, 프로덕션 healthy, used 14,992/16,311 MiB.
- G12·G13: 측정 후 실험 컨테이너 `down`, 프로덕션 `start`, vLLM 1개 healthy·`/health=200`, cycle JSON `prod_recovered=true`.

## 5. 다음 단계

1. **Ornith output 조기 stop 규명** → 다음 wave에서 `b4096/util 0.85`(+필요 시 `ignore_eos`) 3-rep 새 run. (G12 재실행 금지)
2. **IQuest-14B free 불가 확정** → 7B급/축소 모델 또는 KV·양자화 재검토.
3. **이미지 확보 후 G05~G08**(SGLang/0.20.2) 및 **자산 확보 후 G09~G11**(GGUF/NVFP4/DFlash) bring-up gate.
4. **semantic/baseline 품질**: API key 허가 후 동일 12문항 비교(현재 BLOCKED).
5. **G13 fast tokenizer 반복**: TTFT/처리량 개선 신호는 있으나 1회 3-rep 측정, free는 악화(282→237MiB).

상세 결정과 근거는 `analysis/decision.md`를 본다.
