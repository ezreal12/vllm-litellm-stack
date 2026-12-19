# next-final-status: Ornith/IQuest 15K 조사 최종 상태

- 작성: 2026-12-09, [task w2] wave 1, profile write, run `run_inst_af82cb368efc40538611_91`
- 성격: 문서 정리만 했다. 실행·추론·다운로드·Docker 조작·git 조작 없음.
- 수치 출처: `experiments/g14-ornith-rerun/summary.md`, `experiments/g14-ornith-rerun/metrics/g14-ornith-b4096-u085-r3.json`, `experiments/g14-ornith-rerun/recovery-emergency.md`, `docs/JOURNAL.md` §14·§15 에서만 인용했다.
- 상태: **PAUSED (완료 아님)**. 재개는 사람 승인(A1–A7) 뒤에 가능하다.

## 0. 한 줄 판정

Ornith `b4096/u0.85` 3-rep는 **aggregate FAIL**(재현 실패), IQuest-14B는 16GB에서 **free 구조적 불가**, G09–G11 자산은 **NOT FOUND**, Docker는 **credential store 오류**로 이미지 확보 불가(대체 도구 없음), semantic 비교는 **401**, 프로덕션은 **healthy·`/health=200`**.

## 1. 완료

| 항목 | 증거 경로 | 조건 |
|---|---|---|
| Ornith `b4096/u0.85` 3-rep 측정·집계 | `experiments/g14-ornith-rerun/summary.md`, `metrics/g14-ornith-b4096-u085-r3.json` | 3 rep × 5스트림 success 15/15, aggregate 생성 → 완료 |
| Ornith 3-rep D01 판정 (aggregate FAIL) | `metrics/g14-ornith-b4096-u085-r3.json` (`d01_all_reps_pass=false`, `d01_all_reps_pass_strict=false`) | r2 1회 PASS, r0·r1 FAIL → 전 rep PASS 아님으로 확정 |
| 프로덕션 복구 | `experiments/g14-ornith-rerun/recovery-emergency.md`, `docs/JOURNAL.md` §15.5 | vLLM 1개 healthy, `/health=200`, 실험 컨테이너 0개 → `prod_recovered=true` |
| IQuest-14B free 불가 판정 | `docs/JOURNAL.md` §14.8 | free 최대 575 MiB < 요구 1,024 MiB → 구조적 불가 |
| G05–G08 이미지 사전 확인 | `analysis/next-image-preflight.md` | 이미지 3개 중 로컬 1개(vLLM v0.19.1)뿐 → 재개 불가 판정 |
| Docker 대체 도구 확인 | `analysis/next-alt-image-tools.md` | skopeo/crane/oras/podman 미설치 → registry 조회 우회 불가 |
| semantic 401 원인 확인 | `analysis/next-auth-preflight.md` | SET된 key로도 두 엔드포인트 모두 401 → 인증 문제로 판정 |
| JOURNAL §14·§15 기록 | `docs/JOURNAL.md` §14·§15 | append-only 기록 존재(PAUSE 상태 포함) |

## 2. 차단

| 항목 | 확인된 원인 | 필요한 사용자 입력 |
|---|---|---|
| Ornith 3-rep D01 PASS 재현 | output 조기 stop: r1은 5스트림 전부 stop(output p95 633.6), r0은 stop 4·length 1(969.0). aggregate FAIL이며 정확한 원인은 미확정 | `ignore_eos` 사용 여부(A2) 결정 + A1–A7 승인 |
| G05–G08 이미지(SGLang v0.5.9, vLLM v0.20.2) | Docker credential store 오류: `credsStore=desktop`(`config.json:3`), `error getting credentials - err: exit status 1, out: A specified logon session does not exist. It may already have been terminated.` **대체 도구 없음**(skopeo/crane/oras/podman 미설치) | credential helper 수정 승인 또는 다른 PC에서 `docker save`→이 PC `docker load`할 이미지 tar 제공 |
| G09–G11 자산 | 로컬 자산 **NOT FOUND**: GGUF Q4_K_M, NVFP4(modelopt), DFlash draft | 자산 파일 제공 또는 다운로드 승인 |
| IQuest-14B D01 측정 | free 구조적 불가(최대 575 MiB < 1,024 MiB), 16GB GPU 한계 | 모델 축소(7B급) 또는 KV·양자화 재검토 결정 |
| semantic/baseline 품질 비교 | `/v1/models` 401: `MINIMAX_API_KEY`는 SET이나 401, `LITELLM_MASTER_KEY`·`OPENAI_API_KEY`는 UNSET | 올바른 API key 제공 |

## 3. 재개 명령 (문서 참조만 — 실행 금지)

| # | 단계 | 참조 |
|---|---|---|
| 1 | §14 일시 중단 기록 읽기 | `docs/JOURNAL.md` §14 |
| 2 | 재개 요약 확인 | `.opencode/state/verifier-team-ornith-rerun/PAUSE.md` §3 |
| 3 | 실행 계획(조건부 GO)·A1–A7 읽기 | `analysis/next-ornith-execution.md`, `experiments/g14-ornith-rerun/README.md` §2 |
| 4 | **A1–A7 사람 승인** | `PAUSE.md` §3, `g14-ornith-rerun/README.md` §2 |
| 5 | Ornith `b4096/u0.85` 3-rep 실행 | `analysis/next-ornith-runbook.md` §1 (명령 정본) |
| 6 | 조건별 검증 | `PAUSE.md` §3 |
| 7 | 결과를 §15에 append | `docs/JOURNAL.md` §15 |
| 8 | 이미지 확보(G05–G08) 재개 | `analysis/next-image-preflight.md` §5, `analysis/next-alt-image-tools.md` |
| 9 | 자산 확보(G09–G11) 재개 | `analysis/next-assets.md` |
| 10 | semantic/baseline 재측정 | `analysis/next-auth-preflight.md` |

## 4. 핵심 결과 (수치)

- **Ornith 3-rep D01** (`summary.md`, `r3.json`):

  | rep | cache | success | output p95 | TTFT p95 (ms) | free MiB | D01 strict/harness |
  |---|---|---|---|---|---|---|
  | r0 | cold | 5/5 (1.000) | 969.0 | 1,532.3 | 2,157 | FAIL/FAIL |
  | r1 | warm | 5/5 (1.000) | 633.6 | 1,638.3 | 2,175 | FAIL/FAIL |
  | r2 | warm | 5/5 (1.000) | 1,023.0 | 1,611.0 | 2,175 | PASS/PASS |

  - aggregate: `d01_all_reps_pass=false`, `d01_all_reps_pass_strict=false`, reps 3, success 15/15(1.0), TTFT p95 1,532.3–1,638.3 ms, `vram_free_min` 2,157 MiB, preempt 0, waiting peak 0.
  - FAIL은 output 축에 한정되고 free·TTFT·success는 3 rep 모두 기준을 만족한다 (§15.4).
- **IQuest-14B**: free 최대 575 MiB로 1,024 MiB 요구가 구조적으로 불가 (§14.8).
- **G09–G11**: 자산 NOT FOUND(로컬 부재) (§14.8).
- **Docker**: `config.json:3` 에 `credsStore=desktop` (§14.8).
- **semantic**: 두 엔드포인트 모두 401 (`PAUSE.md` §2, `next-auth-preflight.md`).
- **Ornith output**: rep/상태 의존(681.8~1,023.8) (§14.8), 이번 3-rep에서도 재현되지 않았다 (§15.4).

## 5. 프로덕션 상태

- `local-llm-vllm` **1개 healthy**(`running|healthy`), **`/health=200`**, 실험 컨테이너 `orn15-g14` **0개** → `prod_recovered=true` (`recovery-emergency.md`, JOURNAL §15.5).
- GPU used **15,410 MiB**(15.05 GiB)로 기준선 밴드(15.1–15.5 GiB) 하한 대비 **−52 MiB**, 주의. 재측정에도 동일해 데스크톱 GPU 점유 변동으로 판단하며 서빙 정상성에는 영향 없음.

## 6. 검증 체크리스트

- `.opencode/state/verifier-team-g14/verify-24.md` (0 bytes, 검증 대기).
