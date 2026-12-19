# next-ornith-preflight — 차기 Ornith run 사전확인 (문서 재확인)

- 작성: 2026-12-08 (KST), task **w1** (wave 1, profile write), run `run_inst_af82cb368efc40538611_74`
- 성격: **문서 분석 전용.** 새 추론·모델 다운로드·Docker 기동/중지·하드웨어 변경·유료 API·새 측정은 하지 않았다. 아래 `확인 결과`는 모두 기존 문서/파일 기록의 재인용이며, `미확인`은 이번 턴에 재측정하지 않았다는 뜻이다.
- 인용 허용 소스: `preflight.md`, `runbook.md`, `analysis/metrics.md`, `experiments/g12-batch-util/summary.md`, `README.md` §4, `docs/JOURNAL.md` §13.8 (+ 존재 확인용 `glob`/`read`). 원자료 JSON 전체 순회는 하지 않았다.
- 표기: `FOUND`=기록으로 확인, `NOT FOUND`=기록상 부재, `미확인`=이번 턴 재측정/재조회 안 함.

## 1. 사전확인 표 (7항목)

| # | 항목 | 기대 | 확인 결과 | 근거 |
|---:|---|---|---|---|
| 1 | Ornith 모델 디렉토리/가중치 존재 | 차기 run이 즉시 쓸 로컬 가중치(디렉토리 또는 docker volume)가 존재 | **호스트 HF 캐시 디렉토리 = NOT FOUND** (6개 대상 모델 전부 없음). 가중치는 docker named volume `orn15-models` → `/root/.cache/huggingface` 마운트로 주입됐고, G01 기동에서 **model load 7.8 GiB / 18.2 s** 로드 성공 → 측정 시점 가중치 사용 가능. **현재 볼륨 잔존 여부 = 미확인**(재조회 안 함). | `preflight.md:84` (로컬 캐시 부재), `.opencode/state/ornith15-iquest/ornith-compose.yml:14-15,53-55` (볼륨 마운트), `analysis/metrics.md:62` (7.8 GiB 로드) |
| 2 | vLLM 0.19.1 이미지/버전 근거 | 로컬에 `vllm/vllm-openai:v0.19.1` 존재 | **FOUND** — 로컬 보유, 32,412,340,982 B(30.2 GiB), 2026-04-18. G12 측정 이미지도 동일 태그(v0.19.1). | `preflight.md:91`, `experiments/g12-batch-util/summary.md:5` |
| 3 | GPU 16,311 MiB | 단일 GPU 총 메모리 16,311 MiB (RTX 5060 Ti) | **FOUND** — 총량 16,311 MiB(15.93 GiB). G12 작성 시점 used 14,992/16,311 MiB. | `preflight.md:30`, `experiments/g12-batch-util/summary.md:76` |
| 4 | 프로덕션 `local-llm-vllm` 상태 | healthy, `/health=200`, 실행 vLLM 1개 (실험 전 stop 가능) | **FOUND(문서 기록 시점)** — `Up (healthy)`, `/health` 200, vLLM 1개. **이번 턴 라이브 재확인 = 미확인.** | `docs/JOURNAL.md:1042`, `experiments/g12-batch-util/summary.md:76` |
| 5 | G12 하네스 스크립트 경로 | 5×15K 하네스 원본·계측 사본 경로 존재 | **FOUND** — 원본 `scripts/experiments/bench_5x15k.py`, 계측 사본 `.opencode/state/ornith15-iquest/bench_5x15k_fix.py` 둘 다 `glob`으로 존재 확인. 단 두 파일 `script_sha256` 불일치 caveat 있음. | `analysis/metrics.md:180-181`, `docs/JOURNAL.md:1034` |
| 6 | 디스크 여유 | 다음 run 자산·이미지 여유 충분 | **FOUND** — 사전확인 시점 C: 여유 487.4 GiB / 1,862 GiB. **현재 잔여 여유 = 미확인**(재측정 안 함). | `preflight.md:103` |
| 7 | Docker credential blocker 현황 | 이미지 pull 가능 또는 blocker 해소 | **FOUND(blocker 미해소 기록)** — `error getting credentials … A specified logon session does not exist. It may already have been terminated.`, hello-world도 동일 실패. 해소책은 `credsStore: desktop` 수정 후 4번째 Run. **이번 턴 pull 시도 0회 → 현재 해소 여부 = 미확인.** | `analysis/metrics.md:168`, `docs/JOURNAL.md:1049` |

## 2. go/no-go 판정 (5줄 이내)

**조건부 GO.** 7항목 중 2·3·5·6은 기록상 FOUND, 1은 부분 FOUND(가중치는 docker volume 경유·현재 잔존 미확인), 4·7은 "기록은 있으나 현재 상태 미확인"이다.
착수 전 (a) `local-llm-vllm` healthy·vLLM 1개, (b) `orn15-models` 볼륨(또는 동등 가중치) 존재, (c) 이미지 pull 불필요(0.19.1 로컬) 세 가지를 실행 wave가 먼저 확인해야 한다.
(a) 불충족 또는 (b) 볼륨 부재(가중치 재다운로드 → credential blocker 재발 위험)면 **NO-GO**로 전환한다.
이 문서의 판정은 문서 근거에 한정되며, 위 세 가지 라이브 확인을 대체하지 않는다.
