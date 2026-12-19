# next-ornith-execution — Ornith `b4096/util 0.85` 3-rep 재실행 실행 판단

- 작성: 2026-12-08 (KST), task **w4** (wave 1, profile write), run `run_inst_60d61ee4a95845c885a4_1`
- 성격: **문서 분석 전용.** 추론·Docker·다운로드·하드웨어 변경·유료 API 없음. 입력 3문서만 읽었다: `analysis/next-ornith-preflight.md`(PF), `analysis/next-ornith-runbook.md`(RB), `analysis/next-ornith-cell.md`(CELL).
- 표기: `[PF:행]`·`[RB:행]`·`[CELL:행]` = 읽은 문서의 행 인용. 새 수치를 만들지 않는다.

## 1. preflight 판정

**조건부 GO** [PF:22].

- 착수 전 실행 wave가 라이브 확인할 3조건: (a) `local-llm-vllm` healthy·vLLM 1개, (b) `orn15-models` 볼륨(또는 동등 가중치) 존재, (c) 이미지 pull 불필요(0.19.1 로컬) [PF:23].
- **NO-GO 전환 조건**: (a) 불충족 또는 (b) 볼륨 부재(가중치 재다운로드 → credential blocker 재발 위험) [PF:24].
- 7항목 상태 [PF:22]: 2·3·5·6은 기록상 FOUND, 1은 부분 FOUND(가중치는 docker volume 경유 주입, 현재 볼륨 잔존 미확인 [PF:12]), 4·7은 기록은 있으나 현재 상태 미확인 [PF:15][PF:18].

## 2. runbook 승인 항목 A1~A7 요약

| # | 승인 항목 | 인용 |
|---|---|---|
| A1 | 프로덕션 `local-llm-vllm` 중단 창과 복구 책임자 지정 | [RB:111] |
| A2 | `ignore_eos` 사용 여부(기본 미사용, output 조기 stop 재현 시 1회만) | [RB:112] |
| A3 | 모델 가중치 로컬 존재 확인 / 필요 시 다운로드 승인 | [RB:113] |
| A4 | 디스크 여유 확인(S9 중단 기준 <10 GiB) | [RB:114] |
| A5 | 3-rep·rep 간 60 s·워밍업 1회 측정 예산 승인 | [RB:115] |
| A6 | 출력 경로 `experiments/g14-ornith-rerun/` 신설 승인 | [RB:116] |
| A7 | 실제 명령 실행 자체 승인(문서는 미실행) | [RB:117] |

## 3. 3-rep 실행 시 예상 시간·비용

- **시간: `미정`.** 입력 문서에 총 소요 시간 추정치가 없다. 기록된 상한만 있다: 기동 대기 상한 600 s [RB:45], rep 간 60 s [RB:115].
- **비용: `미정`.** 계획 범위에 유료 API는 없지만 [RB:4], 전력·GPU 시간 등 비용 수치 기록이 없다.

## 4. 핵심 리스크 3개

1. **output 조기 stop** — util로 통제되지 않는다. b4096/u0.85 cold는 output p95 681.8, u0.90 3-rep은 552.4/767.8로 972 임계 미달이었고, D01 all-reps 판정은 3회 모두 ≥972를 요구한다 [CELL:44].
2. **cold rep** — 관측된 PASS 2건은 모두 warm이고, Ornith cold rep는 5회 관측 전부 output 미달(681.8/874.8/552.4)이다. 3-rep에 cold 1회가 포함되므로 "전부 PASS"는 warm 2회가 모두 972를 넘어야 성립한다 [CELL:45].
3. **free 재현성** — b4096/u0.85는 free 2,112~2,130 MiB로 D01 free를 만족했고 u0.90(1,296~1,314)보다 800 MiB 이상 높지만, 3-rep 재현이 없다 [RB:122][CELL:37].

## 5. 최종 권고

**조건 충족 후 실행** (지금 실행 아님, 보류 아님).

이유: preflight가 조건부 GO이며, (a)(b)(c) 라이브 확인과 A1~A7 사람 승인이 선행 조건이기 때문이다 [PF:23]. 다만 output 조기 stop이 util과 무관하게 재발했으므로 [CELL:44], 이 run의 목적은 D01 PASS 기대가 아니라 아직 3-rep가 없는 b4096/u0.85 셀의 재현성 판정으로 한정한다 [CELL:43].
