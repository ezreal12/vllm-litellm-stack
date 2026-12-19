# next — Ornith output 조기 stop 증거 정리 (next-ornith-output)

- task **w1** (wave 1, profile write), run `run_inst_af82cb368efc40538611_73`, 작성 2026-12-08 KST
- 범위: 문서 분석만. 새 추론·다운로드·Docker·유료 API 없음. 이 턴에서 **재측정하지 않았다.**
- 입력(이 턴에 읽은 것만):
  - `docs/research/2026-12-ornith15-iquest/analysis/metrics.md` (A01)
  - `docs/JOURNAL.md` §13.3(핵심 결과)·§13.5(D01 판정)
  - `docs/research/2026-12-ornith15-iquest/experiments/g12-batch-util/summary.md`
- 표기: `output p95` = D01 output 축(임계 ≥972, max_tokens 1,024의 95%). `조기 stop` = output p95 < 972 로 max_tokens(1,024)를 채우지 못한 경우.

## 1. Ornith output / completion 증거 표

전 arm 공통: `max_tokens=1024`, `temperature=0`, shared prefix, 5동시, Ornith-1.5-9B bnb NF4 / vLLM 0.19.1 (`g12-batch-util/summary.md` §1 공통옵션, `metrics.md` §2·§6).

| arm | rep | output p95 | max_tokens | 조기 stop 증거 | 근거 경로 |
|---|---|---:|---:|---|---|
| G01 Ornith shared 15,340 | 0 (cold) | 1,024 | 1,024 | 없음 — cap 도달 | `metrics.md` §2 / `experiments/g01-ornith15-baseline/metrics/ornith15-shared-c5-15340.json` |
| G01 Ornith shared 15,340 | 1 (warm) | 1,024 | 1,024 | 없음 — cap 도달 | 동일 ( `metrics.md` §2 ) |
| G01 Ornith shared 15,340 | 2 (warm) | 1,024 | 1,024 | 없음 — cap 도달 | 동일 ( `metrics.md` §2 ) |
| G12 best Ornith b4096/u0.90 | 0 (cold) | 552.4 | 1,024 | 있음 — FAIL(output) | `g12-batch-util/summary.md` §2.1 / `experiments/g12-batch-util/metrics/cycle-g12-ornith-best-b4096-u090-r3.json` |
| G12 best Ornith b4096/u0.90 | 1 (warm) | 767.8 | 1,024 | 있음 — FAIL(output) | `g12-batch-util/summary.md` §2.1 |
| G12 best Ornith b4096/u0.90 | 2 (warm) | 1,023.8 | 1,024 | 없음 — ~cap 도달(PASS) | `g12-batch-util/summary.md` §2.1 |
| G12 16cell Ornith b4096/u0.85 | 0 (cold) | 681.8 | 1,024 | 있음 — FAIL(output) | `g12-batch-util/summary.md` §1(#1) / `metrics.md` §6.1 |
| G12 16cell Ornith b4096/u0.85 | 1 (warm) | 1,023.0 | 1,024 | 없음 — 유일 PASS cell | `g12-batch-util/summary.md` §1(#2) / `metrics.md` §6.1 |
| G12 16cell Ornith b4096/u0.90 | 0 (cold) | 874.8 | 1,024 | 있음 — FAIL(output) | `g12-batch-util/summary.md` §1(#3) / `metrics.md` §6.1 |
| G12 16cell Ornith b4096/u0.90 | 1 (warm) | 890.4 | 1,024 | 있음 — FAIL(output) | `g12-batch-util/summary.md` §1(#4) / `metrics.md` §6.1 |

**관찰(수치 요약)**
- G01은 3 rep 전부 output p95 = 1,024로 **조기 stop이 없다**(`metrics.md` §2). 즉 동일 모델·동일 max_tokens에서 cap까지 생성된 사례가 존재한다.
- G12 best/16cell Ornith는 조기 stop이 **cold rep와 일부 warm rep**에서 나타났다(552.4·681.8·767.8·874.8·890.4). rep2(warm)·b4096u0.85 warm은 1,023근접으로 cap 도달.
- 같은 config(b4096/u0.90)에서도 rep에 따라 552.4↔1,023.8로 갈린다(`g12-batch-util/summary.md` §2.1). → 조기 stop은 config 고정값이 아니라 **rep/상태 의존**.
- D01 FAIL의 1차 축은 `free`(전부)이고, Ornith에서 추가로 문제되는 축이 이 **output 조기 stop**이다(`JOURNAL.md` §13.5, `g12-batch-util/summary.md` §3.3).

## 2. 가설별 지지 / 반박 (측정 없이 기존 원자료만으로)

### H1. EOS / 정지 토큰 (모델이 max_tokens 전에 EOS 방출)
- 지지: 조기 stop rep들의 output p95가 552.4~890.4로 cap(1,024)에 못 미침 — EOS로 생성이 끝난 형태(`g12-batch-util/summary.md` §2.1, §3.3 "output_tokens 조기 stop이 주 원인").
- 반박: 동일 모델 G01 3rep·G12 rep2는 1,023~1,024로 cap 도달 — EOS가 항상 오는 것은 아니므로 EOS 단독으로 전부 설명되지 않음(`metrics.md` §2).

### H2. 프롬프트 템플릿 / 입력 내용
- 지지: shared prefix 15,340이 고정인데도 rep별 out p95가 552.4→1,023.8로 변동 — 입력/템플릿이 stop 시점에 영향 가능(`g12-batch-util/summary.md` §2.1).
- 반박: 템플릿은 모든 rep에서 동일하므로, 변동 자체는 템플릿만으로 설명되지 않음(단일 원인 아님).

### H3. `ignore_eos` (EOS 무시하고 cap까지 강제)
- 지지: 조기 stop이 EOS라면 `ignore_eos`로 max_tokens까지 생성시켜 output p95를 1,024로 고정할 수 있다는 가설(직접 근거 아님).
- 반박: 측정된 G01/G12 공통옵션에 `ignore_eos` 사용 흔적이 없음 — 이 조사에서 **미측정·미검증**(`g12-batch-util/summary.md` §1). [unverified — 이 턴 측정 없음]

### H4. `max_tokens` (cap 값 자체)
- 지지: G01 3rep 전부 out p95=1,024로 cap에서 정확히 멈춤 — cap=1,024면 EOS 미도달 시 D01(≥972) 충분(`metrics.md` §2).
- 반박: 조기 stop은 cap 미달(552.4~890.4)이므로 cap 상향으로는 해결되지 않음 — 원인은 EOS/stop이지 max_tokens 부족이 아님(`g12-batch-util/summary.md` §2.1).

## 3. 다음 wave 후보(제안, 이 턴 미실행)
- 가장 가까운 후보는 Ornith `b4096/util 0.85` + 필요 시 `ignore_eos`로 3-rep 재현(`README.md` §0·§5, `JOURNAL.md` §13.5). H3는 아직 unverified이므로 새 run에서만 판정 가능하다. 이 문서는 새 추론을 하지 않는다.
 
