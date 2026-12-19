# next-ornith-runbook — Ornith `b4096/util 0.85` 3-rep 재실행(A안) 실행 계획

- task **w2** (wave 1, profile write), run `run_inst_af82cb368efc40538611_74`, 작성 2026-12-08 KST
- 범위: **문서 분석만.** 이 턴에서 추론·모델 다운로드·Docker 기동/중지·하드웨어 변경·유료 API를 하지 않았다. 아래 명령은 다음 run에서 **사람 승인 후** 실행할 계획이다.
- 입력(이 턴에 읽은 것): `docs/research/2026-12-ornith15-iquest/runbook.md`, `docs/research/2026-12-ornith15-iquest/analysis/metrics.md`, `docs/research/2026-12-ornith15-iquest/experiments/g12-batch-util/summary.md`, `docs/research/2026-12-ornith15-iquest/preflight.md`, `docs/JOURNAL.md` §13.5·§13.9.
- 수치 출처 제한: 이 문서의 수치는 `runbook.md`, `analysis/metrics.md`, `experiments/g12-batch-util/summary.md`, `preflight.md` 네 파일만 인용한다. 결정 문장은 `docs/JOURNAL.md` §13.5·§13.9를 인용한다.
- 표기: `[경로:행]` = 이 턴에 읽은 파일의 물리 행. `미실행` = 이 문서에서 명령을 돌리지 않음.

## 0. 이 runbook의 지위

- G12 16 cell과 G12 best 3-rep는 **재실행 금지**다. 이 계획은 G12를 다시 돌리는 것이 아니라, 16 cell에서 유일하게 D01 PASS였던 `b4096/util 0.85` warm 1회를 **새 run에서 3-rep로 재현**하는 것이다. 근거: `docs/JOURNAL.md:1047`(“`b4096 / util 0.85`(+ 필요 시 `ignore_eos`) 고정 **3-rep 새 run**으로 재현한다(G12 재실행 금지)”), `docs/research/2026-12-ornith15-iquest/analysis/metrics.md:142`(16-cell PASS는 u0.85 warm 1회였으나 best 3-rep는 u0.90으로 수행되어 3-rep PASS 미확보).
- 가장 가까운 후보와 미확정 항목: `docs/JOURNAL.md:1015` — Ornith bnb NF4 `b4096/util 0.85`가 가장 가깝고, 부족 항목은 **free 재현성**과 **output 조기 stop**이며 3-rep 재현이 없다.
- A안 불변 조건: 실험 전 프로덕션 `local-llm-vllm`을 stop하고, 종료 후 start하여 `healthy`·`/health=200`·vLLM ≤1을 확인한다. 근거: `docs/research/2026-12-ornith15-iquest/runbook.md:4`, `docs/research/2026-12-ornith15-iquest/preflight.md:115-121`.

## 1. A안 순서 (7단계)

| # | 단계 | 명령 요지 | 성공 gate | 근거 |
|---|---|---|---|---|
| S1 | 프로덕션 stop | `docker inspect local-llm-vllm --format "{{.State.Health.Status}}"` → `docker stop local-llm-vllm` → `docker ps --filter ancestor=vllm/vllm-openai:v0.11.0` → `nvidia-smi --query-gpu=memory.used,memory.free --format=csv` | vLLM 실행 컨테이너 **0개**, `used`가 12 GiB 이상 감소. 30 s 내 미종료면 `docker kill` **1회만** | `runbook.md:19-26` |
| S2 | 실험 컨테이너 **1개** 기동 | `docker compose -f "%EXP_ROOT%\g14\compose-exp.yml" -p orn15-g14 up -d` (임시 compose/project) | 실험 컨테이너 1개, `127.0.0.1:18011` publish, API key 없는 localhost 전용 | `runbook.md:12-13`, `runbook.md:30-31`, `preflight.md:117-120` |
| S3 | health / ready 확인 | `curl /health` 폴링(10 s × 60회) + `curl /v1/models` | `/health` **200 ≤600 s**, `/v1/models` 200이고 id가 `--served-model-name`과 일치, 기동 로그에 KV 캐시 줄 존재 | `runbook.md:14`, `runbook.md:32-36` |
| S4 | 3-rep 측정 | 워밍업 1회(집계 제외) → 5스트림 동시 전송 → rep 사이 60 s, 3회 | 5스트림 success 15/15, D01 6축 평가 기록, raw·config·metrics·nvidia-smi·D01 표 보존 | `runbook.md:40-42`, `metrics.md:6-7` |
| S5 | 실험 down | `docker compose -f "%EXP_ROOT%\g14\compose-exp.yml" -p orn15-g14 down` → 실험 컨테이너 0개 확인 | 실험 컨테이너 **0개**, `-v` 금지(모델 캐시 유지) | `runbook.md:46-51` |
| S6 | 프로덕션 start | `docker start local-llm-vllm` → healthy 폴링(5 s × 60회) | `running|healthy` | `runbook.md:55-58` |
| S7 | 최종 확인 | `docker inspect` → `curl /health` → `docker ps` → `nvidia-smi` | **`/health=200`**, vLLM **1개 이하**, `used`가 프로덕션 기준선(약 15.1–15.5 GiB)으로 복귀 | `runbook.md:60-65` |

> S2~S4는 **동시에 vLLM 1개**만 존재해야 한다. 측정 중 vLLM 2개가 보이면 S4를 즉시 중단하고 S1부터 재시작한다. 근거: `docs/research/2026-12-ornith15-iquest/runbook.md:74`, `docs/research/2026-12-ornith15-iquest/runbook.md:80`, `docs/research/2026-12-ornith15-iquest/preflight.md:116`.

## 2. 고정 config (실험 변수와 분리)

| 항목 | 고정값 | 근거 |
|---|---|---|
| 모델 | `ornith-ai/Ornith-1.5-9B`, **bnb NF4** (`--quantization bitsandbytes`) | `g12-batch-util/summary.md:6`, `metrics.md:33` |
| 배치 | **`b4096`** (`--max-num-batched-tokens 4096`) | `g12-batch-util/summary.md:6`, `metrics.md:109-110` |
| GPU util | **`0.85`** (`--gpu-memory-utilization 0.85`) | `g12-batch-util/summary.md:16`, `metrics.md:110` |
| `max_tokens` | **1,024** | `runbook.md:15`, `metrics.md:6`, `g12-batch-util/summary.md:8` |
| 동시성 | **5동시** (5스트림) | `metrics.md:6`, `g12-batch-util/summary.md:8` |
| 프롬프트 | **shared prefix, recorded 15,340** | `g12-batch-util/summary.md:6`, `metrics.md:33` |
| `temperature` | **0** | `metrics.md:6` |
| `max-model-len` | 16,384 | `g12-batch-util/summary.md:8` |
| `max-num-seqs` | 5 | `g12-batch-util/summary.md:8` |
| KV 캐시 dtype | `fp8` | `g12-batch-util/summary.md:8` |
| prefix caching | `--enable-prefix-caching` | `g12-batch-util/summary.md:8` |
| 포트 | Ornith `127.0.0.1:18011` | `runbook.md:13`, `g12-batch-util/summary.md:6` |
| 기동 대기 상한 | 600 s | `runbook.md:14` |

**`ignore_eos`는 고정값이 아니라 실험 변수로만 표기한다.** 이번 후보 config의 측정 공통옵션에는 `ignore_eos`가 없다(`docs/research/2026-12-ornith15-iquest/experiments/g12-batch-util/summary.md:8`의 공통 옵션 목록에 미포함). output 조기 stop의 원인은 아직 미확정이므로(`docs/research/2026-12-ornith15-iquest/analysis/metrics.md:142`, `docs/JOURNAL.md:1047`), `ignore_eos`는 “A안 후보 변수”로만 두고 기본 3-rep에는 넣지 않는다. `ignore_eos`를 켜는 조건은 §5 승인 항목에서 사람이 정한다.

## 3. 단계별 성공 gate와 중단 조건

### 3.1 성공 gate (전부 통과해야 run 완료)

| gate | 통과 기준 | 근거 |
|---|---|---|
| G-stop | vLLM 실행 컨테이너 0개, `used` 12 GiB 이상 감소 | `runbook.md:26` |
| G-health | 실험 `/health` 200 ≤600 s, `/v1/models` 200·id 일치, KV 캐시 로그 존재 | `runbook.md:36` |
| G-measure | 5스트림 success 15/15, D01 6축(동시성 5·prompt≥14,592·output p95≥972·success≥0.999·TTFT p95≤25,000 ms·free≥1,024 MiB) 전부 기록 | `metrics.md:7` |
| G-down | 실험 컨테이너 0개(`-v` 미사용) | `runbook.md:51` |
| G-prod | `running|healthy`, **`/health=200`**, vLLM **≤1**, `used` 기준선 복귀 | `runbook.md:60-65` |

- D01 판정 주의: **free 미달은 “중단”이 아니라 D01 FAIL**이다(`docs/research/2026-12-ornith15-iquest/analysis/metrics.md:7`, `docs/research/2026-12-ornith15-iquest/preflight.md:132` R6). 성공 gate G-measure는 “수치를 남겼는가”이고, D01 PASS/FAIL은 별도 판정이다.

### 3.2 중단 조건 (하나라도 발생하면 S5 down → S6 start로 즉시 복구)

| 조건 | 처리 | 근거 |
|---|---|---|
| health 실패(`/health` 600 s 초과) | 로그에서 `OutOfMemory`·`not supported`·`KV cache` 확인. 다운로드 지연이면 1회 1,200 s 연장, 미지원이면 `blocked` | `runbook.md:73` |
| **free < 1,024 MiB** | 해당 rep를 **D01 free FAIL로 확정·기록**(자동 중단 아님). 단 OOM/할당 실패로 전이하면 즉시 중단 | `metrics.md:7`, `preflight.md:132`, `runbook.md:71` |
| **OOM / 기동 실패** | 실험 down → 프로덕션 start. 해당 run `blocked(OOM)`, 로그 tail 보존 | `runbook.md:71` |
| **vLLM 2개** | 즉시 실험 컨테이너 stop, 프로덕션만 남기고 S1부터 재시작 | `runbook.md:74`, `runbook.md:80` |
| HTTP 400(context) | recorded를 15,200으로 낮춰 **1회** 재시도, 재발 시 `blocked` | `runbook.md:72`, `preflight.md:133` R7 |
| 5스트림 실패 | 그 rep 폐기, 2 rep 연속이면 run `failed` | `runbook.md:75` |
| 프로덕션 unhealthy | 실험 전부 down → `docker restart local-llm-vllm` → 5분 대기 → 실패 시 `blocked` 보고 | `runbook.md:76` |
| Docker 데몬 사망 | Desktop 재기동(≤160 s) 후 `docker ps` 확인 → S1부터 | `runbook.md:77` |
| 포트 점유 | `netstat -ano`로 PID 확인, 실험 컨테이너만 정리 | `runbook.md:78` |

- **S9(즉시 down→start)**: vLLM 2개, 프로덕션 복구 실패, GPU 미인식, 동일 원인 3회 반복, 디스크 <10 GiB. 근거: `runbook.md:80`.

## 4. 출력 경로 (제안: `experiments/g14-ornith-rerun/`)

G12까지는 `experiments/g01`~`g13`만 존재하므로(이 턴 `dir` 확인), 이번 재실행은 **새 디렉토리 `g14`**로 분리해 G12 원자료와 섞지 않는다. 파일명 규약은 runbook과 G12 관례를 따른다.

```text
docs/research/2026-12-ornith15-iquest/experiments/g14-ornith-rerun/
  summary.md                         # run 요약 + D01 3-rep 표
  metrics/
    g14-ornith-b4096-u085-r3.json    # 3-rep 집계(cycle JSON)
    g14-summary.csv                  # rep별 요약
    g14-requests.csv                 # 요청별
    g14-stream.jsonl                 # 스트림 청크
    nvidia-smi.csv                   # GPU 통합 샘플
  raw/
    12-vllm-startup.log
    20-config-snapshot.yml
    30-perf-c5-r0..2.json
    31-metrics-c5-r0..2.json
    32-nvidia-smi-c5-r0..2.csv
    33-summary.json
    d01.md
    compose-exp.yml
    container-inspect-*.json
```

- 기록 파일 목록 근거: `runbook.md:42`. metrics/raw/summary 분리와 파일 접두어 관례 근거: `g12-batch-util/summary.md:67-70`.
- 완료 시 프로덕션 복구 증거(`prod_recovered=true`, vLLM 1개·`/health=200`)를 `summary.md`에 남긴다. 근거: `g12-batch-util/summary.md:75-76`, `metrics.md:141`.

## 5. 실행 전 사람 승인이 필요한 항목

| # | 승인 항목 | 이유 / 근거 |
|---|---|---|
| A1 | **프로덕션 `local-llm-vllm` 중단 창**과 복구 책임자 지정 | A안은 프로덕션 stop을 전제로 한다(`runbook.md:4`, `preflight.md:115-121`). 서비스 영향 시간을 사람이 승인해야 한다. |
| A2 | **`ignore_eos` 사용 여부**(기본 미사용, output 조기 stop 재현 시 1회만) | 고정 config에 없고 원인 미확정(`g12-batch-util/summary.md:8`, `metrics.md:142`, `docs/JOURNAL.md:1047`). 변수로 켜려면 사전 승인. |
| A3 | **모델 가중치 로컬 존재 확인 / 필요 시 다운로드 승인** | preflight 시점 로컬 캐시에 대상 모델이 없어 다운로드가 필요했다(`preflight.md:84`, `preflight.md:104`). 현재 캐시 상태는 실행 전 재확인한다. |
| A4 | **디스크 여유 확인** (S9 중단 기준 <10 GiB) | `runbook.md:80`, preflight 시점 여유 `preflight.md:103`. |
| A5 | **3-rep·rep 간 60 s·워밍업 1회** 측정 예산 승인 | `runbook.md:40-42`. |
| A6 | **출력 경로 `experiments/g14-ornith-rerun/` 신설** 승인 | G12 원자료와 분리 보존(§4). |
| A7 | **실제 명령 실행 자체**(이 문서는 미실행) | 이 task는 문서 분석만 수행했다. |

## 6. 경계·미해결

- output 조기 stop 원인은 미확정이다. 후보는 EOS/정지 토큰, 프롬프트 템플릿, `ignore_eos`, `max_tokens`이며 `metrics.md:142`는 16-cell PASS가 u0.85 warm 1회뿐임을, `docs/JOURNAL.md:1047`은 output p95<972를 단일 병목으로 지목한다.
- free 재현성: b4096/u0.85는 free 2,112~2,130 MiB로 D01 free를 만족했으나(`g12-batch-util/summary.md:16`, `metrics.md:110`), 3-rep 재현이 없다(`docs/JOURNAL.md:1015`).
- IQuest-14B는 이 계획의 대상이 아니다. free≥1 GiB가 구조적 불가로 판정됐다(`docs/JOURNAL.md:1016`, `metrics.md:48`).
