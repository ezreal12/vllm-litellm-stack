# next Ornith cell — b4096/u0.85 재현 후보 분석

- task `w3` (wave 1, profile write), run `run_inst_af82cb368efc40538611_74`, 작성 2026-12-08 KST
- 성격: **문서 분석만**. 새 측정·재기동·모델 다운로드·Docker 조작 없음. G12 16 cell·best 3 reps 재집계도 하지 않았다.
- 수치 출처 한정: `experiments/g12-batch-util/summary.md`(이하 G12S), `analysis/metrics.md`(이하 A01) §6.1·§6.2, `docs/JOURNAL.md`(이하 J) §13.3·§13.5. 원자료 JSON(`metrics/*.json`)은 열지 않았다.
- D01 임계(A01:7): 5동시, prompt ≥14,592, output p95 ≥972, success ≥0.999, TTFT p95 ≤25,000 ms, free ≥1,024 MiB.
- 공통 config(G12S:6-8): Ornith-1.5-9B bnb NF4, vLLM 0.19.1, port 18011, recorded prompt 15,340, `max-model-len 16384`, `max-num-seqs 5`, kv fp8, prefix caching, `max_tokens 1024`, cold=rep0 / warm=rep1.., 5동시.

## 1. 비교표

표의 `state`는 원문 라벨 그대로다. `b4096/u0.90`은 16 cell(1회성)과 best 3-rep(재실행)이 **서로 다른 run**이므로 행을 분리했다.

| # | config | rep | state | TTFT p95 (ms) | output p95 | free min (MiB) | D01 | 근거 |
|---:|---|---:|---|---:|---:|---:|---|---|
| 1 | b4096/u0.85 | 0 | cold | 8,907.4 | **681.8** | 2,112 | **FAIL(output)** | G12S:15, A01:109 |
| 2 | b4096/u0.85 | 1 | warm | **1,383.2** | **1,023.0** | **2,130** | **PASS** | G12S:16, A01:110, J:987 |
| 3 | b4096/u0.90 (16 cell) | 0 | cold | 8,551.2 | 874.8 | 1,314 | FAIL(output) | G12S:17, A01:111 |
| 4 | b4096/u0.90 (16 cell) | 1 | warm | 1,328.4 | 890.4 | 1,314 | FAIL(output) | G12S:18, A01:112 |
| 5 | b4096/u0.90 (3-rep) | 0 | cold | 8,541.5 | **552.4** | 1,296 | FAIL(output) | G12S:40, A01:133 |
| 6 | b4096/u0.90 (3-rep) | 1 | warm | 1,472.5 | **767.8** | 1,314 | FAIL(output) | G12S:41, A01:134 |
| 7 | b4096/u0.90 (3-rep) | 2 | warm | 1,339.6 | **1,023.8** | 1,314 | **PASS** | G12S:42, A01:135 |

보조 지표(원자료 열 기준, 동일 행): ITL p95는 전 행 86.30~86.63 ms로 config 간 차이가 없다(G12S:15-18, 40-42). success는 7행 모두 5/5(G12S:15-18, 40-42). preempt는 전부 0이고 wait는 cold에서 4, warm에서 0이다(G12S:15-18, 40-42).

## 2. cold/warm 분리 — PASS와 FAIL은 같은 config다

- **warm PASS(행 2)**: b4096/u0.85 rep1에서 TTFT p95 1,383.2 ms, output p95 1,023.0(= `max_tokens 1024`를 채움 → 조기 stop 아님), free 2,130 MiB. 16 cell 80회 중 유일한 D01 PASS다(G12S:32, A01:127, J:987).
- **cold FAIL(행 1)**: 같은 b4096/u0.85의 rep0은 output p95 **681.8**로 972 임계 미달이다. free는 2,112 MiB로 PASS, TTFT 8,907.4 ms도 25,000 ms 이내다. 즉 실패 축은 **output 단일**이며 cold라서 생긴 TTFT 상승이 아니다(G12S:15, A01:109).
- 같은 config 안에서 cold/warm의 TTFT 차이는 8,907.4 → 1,383.2 ms(약 6.4배)이고, free 차이는 2,112 → 2,130 MiB(18 MiB)로 사실상 동일하다(G12S:15-16). free는 cold/warm에 민감하지 않고, TTFT만 cold에서 커진다.
- 16 cell 판정 요약도 동일하다: PASS 1/16, 실패 축은 `free`(전부)·`output_tokens`(조기 stop), TTFT는 16 cell 전부 임계 이내(최대 24,492.8 ms)(G12S:32, A01:127).

## 3. 같은 모델 b4096/u0.90 3-rep와 비교

- 3-rep 원자료는 **u0.85가 아니라 u0.90**으로 수행됐다. A01은 이를 명시적으로 경고한다 — "16-cell 유일 PASS는 ornith b4096/**u0.85** warm 1회였으나, best 3 reps는 ornith b4096/**u0.90**으로 수행되어 3-rep D01 PASS는 확보되지 않았다"(A01:142, J:989).
- u0.90 3-rep의 output p95는 **552.4 / 767.8 / 1,023.8**로, 앞의 두 rep이 972 미달이다. rep2만 PASS다(G12S:40-42, A01:133-135, J:989). aggregate는 `d01_all_reps_pass=false`, free_min 1,296 MiB(G12S:44).
- u0.90 3-rep의 free는 1,296~1,314 MiB로 D01 free 축을 **모두 통과**한다(G12S:40-42). 따라서 u0.90에서 병목은 free가 아니라 output 조기 stop이다(G12S:45).
- free만 보면 u0.85(2,112~2,130)가 u0.90(1,296~1,314)보다 800 MiB 이상 높다. 반면 output p95는 u0.85 681.8~1,023.0, u0.90 552.4~1,023.8로 두 config 모두 rep별 편차가 크고, 조기 stop이 **util과 무관하게** 나타난다(G12S:15-16, 40-42).
- 16 cell의 u0.90 두 rep(874.8 / 890.4)과 3-rep의 u0.90 세 rep(552.4 / 767.8 / 1,023.8)은 서로 다른 run이라 값이 겹치지 않는다. 두 run을 합쳐도 u0.90에서 output p95가 972를 넘은 것은 **5회 중 1회**뿐이다(G12S:17-18, 40-42).
- 참고로 Ornith의 `output_tokens` 조기 stop은 G12 해석에서 "D01 실패의 주 원인"으로 명시됐고, TTFT/ITL/free는 b4096/u0.85에서 D01을 만족한다(G12S:62). J도 부족 항목을 "free 재현성과 output 조기 stop"으로 정리한다(J:1015).

## 4. 결론 — 3-rep 재현 시 확인할 단일 변수와 리스크 3줄

1. **단일 변수는 `gpu_memory_utilization`(0.85 고정)**이다. 모델(NF4)·엔진(v0.19.1)·`b4096`·`max-num-seqs 5`·prompt 15,340·`max_tokens 1024`·rep 프로토콜(cold 1 + warm 2)을 G12와 동일하게 두고 util만 0.85로 고정해야, 아직 3-rep로 측정된 적 없는 PASS 셀(행 2)의 재현 여부가 판정된다(A01:142, J:989).
2. **리스크 1 — output 조기 stop은 util로 통제되지 않는다.** u0.85 cold 681.8, u0.90 552.4/767.8에서 재발했고 u0.90 free는 1,296~1,314로 이미 통과이므로, util 0.85의 3-rep도 output 축에서 FAIL할 수 있다. D01 all-reps 판정은 output p95 ≥972를 3회 모두 요구한다(A01:7, G12S:40-45).
3. **리스크 2 — 표본 1회 PASS를 일반화할 수 없고, cold rep는 구조적으로 불리하다.** 관측된 PASS 2건(행 2, 행 7)은 모두 warm이고, Ornith cold rep는 5회 관측 전부 output 미달(681.8 / 874.8 / 552.4)이다. 3-rep 중 cold 1회가 포함되므로 "3-rep 전부 PASS"는 warm 2회가 모두 972를 넘어야 성립한다(G12S:15-18, 40-42).
