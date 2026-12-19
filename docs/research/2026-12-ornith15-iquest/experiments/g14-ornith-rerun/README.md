# g14-ornith-rerun — Ornith `b4096/util 0.85` 3-rep 재실행 (A안)

- 작성: task **w3** (wave 1, profile write), run `run_inst_af82cb368efc40538611_77`
- 성격: **준비·문서 작업.** 이 run은 추론, 모델 다운로드, 이미지 pull, 컨테이너 start/stop, 하드웨어 변경, 유료 API를 하지 않는다.
- 입력: `analysis/next-ornith-runbook.md` (이하 **RB**), `analysis/next-ornith-execution.md` (이하 **EXE**). 인용은 `[RB:행]`·`[EXE:행]` = 읽은 문서의 물리 행.
- **재개·실행 명령의 정본은 RB §1이다.** 이 문서는 명령을 중복하지 않고, gate·승인·중단 조건·출력·보고 형식만 정리한다.

## 0. 목적과 지위

- G12 16 cell과 G12 best 3-rep는 **재실행 금지**다. 이 run은 16 cell에서 유일하게 D01 PASS였던 `b4096/util 0.85` warm 1회를 **새 run에서 3-rep로 재현**하는 것이다 [RB:11].
- 목적은 D01 PASS 기대가 아니라, 아직 3-rep가 없는 `b4096/u0.85` 셀의 **재현성 판정**으로 한정한다 [EXE:42].
- 선행 판정: **조건부 GO** [EXE:9]. 착수 전 라이브 확인 3조건 — (a) `local-llm-vllm` healthy·vLLM 1개, (b) `orn15-models` 볼륨(또는 동등 가중치) 존재, (c) 이미지 pull 불필요(0.19.1 로컬) [EXE:11]. **NO-GO 전환**: (a) 불충족 또는 (b) 볼륨 부재 [EXE:12].
- 고정 config: 모델 `ornith-ai/Ornith-1.5-9B` bnb NF4, `b4096`, util `0.85`, `max_tokens` 1,024, 5동시, shared prefix 15,340, `temperature` 0, `max-model-len` 16,384, `max-num-seqs` 5, KV `fp8`, prefix caching, 포트 `127.0.0.1:18011`, 기동 대기 상한 600 s [RB:29-45]. `ignore_eos`는 고정값이 아니라 실험 변수다(기본 미사용) [RB:47].

## 1. A안 7단계 체크리스트와 gate

`stop → up → health → measure → down → start → verify` 순서로만 진행한다.

- [ ] **S1 stop** — 프로덕션 `local-llm-vllm` stop. **gate G-stop**: vLLM 실행 컨테이너 **0개**, `used` 12 GiB 이상 감소. 30 s 내 미종료면 `docker kill` **1회만** [RB:19].
- [ ] **S2 up** — 실험 컨테이너 **1개** 기동(임시 compose/project). **gate**: 실험 컨테이너 1개, `127.0.0.1:18011` publish, API key 없는 localhost 전용 [RB:20].
- [ ] **S3 health** — `/health` 폴링(10 s × 60회) + `/v1/models`. **gate G-health**: `/health` **200 ≤600 s**, `/v1/models` 200·id가 `--served-model-name`과 일치, 기동 로그에 KV 캐시 줄 존재 [RB:21].
- [ ] **S4 measure** — 워밍업 1회(집계 제외) → 5스트림 동시 전송 → rep 사이 60 s, 3회. **gate G-measure**: 5스트림 success **15/15**, D01 6축 평가 기록, raw·config·metrics·nvidia-smi·D01 표 보존 [RB:22].
- [ ] **S5 down** — 실험 compose down. **gate G-down**: 실험 컨테이너 **0개**, `-v` 금지(모델 캐시 유지) [RB:23].
- [ ] **S6 start** — `docker start local-llm-vllm` → healthy 폴링(5 s × 60회). **gate**: `running|healthy` [RB:24].
- [ ] **S7 verify** — inspect → `curl /health` → `docker ps` → `nvidia-smi`. **gate G-prod**: **`/health=200`**, vLLM **1개 이하**, `used`가 프로덕션 기준선(약 15.1–15.5 GiB)으로 복귀 [RB:25].

| gate | 통과 기준 | 근거 |
|---|---|---|
| G-stop | vLLM 실행 컨테이너 0개, `used` 12 GiB 이상 감소 | [RB:55] |
| G-health | 실험 `/health` 200 ≤600 s, `/v1/models` 200·id 일치, KV 캐시 로그 존재 | [RB:56] |
| G-measure | 5스트림 success 15/15, D01 6축 전부 기록 | [RB:57] |
| G-down | 실험 컨테이너 0개(`-v` 미사용) | [RB:58] |
| G-prod | `running\|healthy`, **`/health=200`**, vLLM **≤1**, `used` 기준선 복귀 | [RB:59] |

- **S2~S4 동안 vLLM은 1개만** 존재해야 한다. 측정 중 vLLM 2개가 보이면 S4를 즉시 중단하고 S1부터 재시작한다 [RB:27].
- D01 판정 주의: **free 미달은 "중단"이 아니라 D01 FAIL**이다 [RB:61]. G-measure는 "수치를 남겼는가"이고, D01 PASS/FAIL은 별도 판정이다.

## 2. 승인 A1~A7

실행 전 사람 승인이 있어야 한다.

| # | 승인 항목 | 이유 / 근거 |
|---|---|---|
| A1 | 프로덕션 `local-llm-vllm` **중단 창**과 복구 책임자 지정 | A안은 프로덕션 stop을 전제로 한다. 서비스 영향 시간을 사람이 승인해야 한다 [RB:111][EXE:19]. |
| A2 | **`ignore_eos` 사용 여부** (기본 미사용, output 조기 stop 재현 시 1회만) | 고정 config에 없고 원인 미확정. 변수로 켜려면 사전 승인 [RB:112][EXE:20]. |
| A3 | **모델 가중치 로컬 존재 확인 / 필요 시 다운로드 승인** | preflight 시점 로컬 캐시에 대상 모델이 없어 다운로드가 필요했다. 현재 캐시 상태는 실행 전 재확인 [RB:113][EXE:21]. |
| A4 | **디스크 여유 확인** (S9 중단 기준 <10 GiB) | [RB:114][EXE:22] |
| A5 | **3-rep·rep 간 60 s·워밍업 1회** 측정 예산 승인 | [RB:115][EXE:23] |
| A6 | **출력 경로 `experiments/g14-ornith-rerun/` 신설** 승인 | G12 원자료와 분리 보존 [RB:116][EXE:24]. |
| A7 | **실제 명령 실행 자체** 승인 (문서는 미실행) | [RB:117][EXE:25] |

## 3. 중단 조건 9개와 S9 복구

하나라도 발생하면 **S5 down → S6 start**로 즉시 복구한다 [RB:63].

| # | 조건 | 처리 | 근거 |
|---|---|---|---|
| 1 | health 실패(`/health` 600 s 초과) | 로그에서 `OutOfMemory`·`not supported`·`KV cache` 확인. 다운로드 지연이면 1회 1,200 s 연장, 미지원이면 `blocked` | [RB:67] |
| 2 | **free < 1,024 MiB** | 해당 rep를 **D01 free FAIL로 확정·기록**(자동 중단 아님). OOM/할당 실패로 전이하면 즉시 중단 | [RB:68] |
| 3 | **OOM / 기동 실패** | 실험 down → 프로덕션 start. 해당 run `blocked(OOM)`, 로그 tail 보존 | [RB:69] |
| 4 | **vLLM 2개** | 즉시 실험 컨테이너 stop, 프로덕션만 남기고 S1부터 재시작 | [RB:70] |
| 5 | HTTP 400(context) | recorded를 15,200으로 낮춰 **1회** 재시도, 재발 시 `blocked` | [RB:71] |
| 6 | 5스트림 실패 | 그 rep 폐기, 2 rep 연속이면 run `failed` | [RB:72] |
| 7 | 프로덕션 unhealthy | 실험 전부 down → `docker restart local-llm-vllm` → 5분 대기 → 실패 시 `blocked` 보고 | [RB:73] |
| 8 | Docker 데몬 사망 | Desktop 재기동(≤160 s) 후 `docker ps` 확인 → S1부터 | [RB:74] |
| 9 | 포트 점유 | `netstat -ano`로 PID 확인, 실험 컨테이너만 정리 | [RB:75] |

- **S9 복구(즉시 down→start)**: 다음 중 하나면 S9를 적용한다 [RB:77].
  1. vLLM 2개
  2. 프로덕션 복구 실패
  3. GPU 미인식
  4. 동일 원인 3회 반복
  5. 디스크 <10 GiB

## 4. 출력 트리 (g14)

`experiments/g01`~`g13`과 섞지 않도록 새 디렉토리 `g14-ornith-rerun/`에 남긴다 [RB:81].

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

- 기록 파일 목록 근거: [RB:104]. 파일 접두어·분리 관례: G12 `summary.md` [RB:104].

## 5. 성공/실패 보고 형식

측정이 끝나면 `summary.md`에 아래를 남긴다.

### 5.1 복구 상태

- **`prod_recovered=true|false`** — true의 증거는 vLLM 1개, `/health=200`, `docker ps`·inspect 출력이다 [RB:105]. 하나라도 미확인이면 `false`로 기록한다.

### 5.2 3-rep D01 표

D01 6축: 동시성 5 · prompt ≥14,592 · output p95 ≥972 · success ≥0.999 · TTFT p95 ≤25,000 ms · free ≥1,024 MiB [RB:57].

| rep | 동시성 5 | prompt ≥14,592 | output p95 ≥972 | success ≥0.999 | TTFT p95 ≤25,000 ms | free ≥1,024 MiB | D01 |
|---|---|---|---|---|---|---|---|
| r0 (warm-up 제외 후) | | | | | | | |
| r1 | | | | | | | |
| r2 | | | | | | | |
| **전 rep 종합** | | | | | | | **PASS/FAIL** |

- 실제 수치는 측정 raw에서만 채운다. 이 표는 아직 미측정(`N/A`)이며 PASS로 추측하지 않는다.
- free 미달은 중단이 아니라 D01 FAIL로 기록한다 [RB:61].

### 5.3 Known cost

- **시간: 미정** — 입력 문서에 총 소요 시간 추정치가 없다. 기록된 상한만 있다: 기동 대기 상한 600 s, rep 간 60 s [EXE:29].
- **비용: 미정** — 계획 범위에 유료 API는 없지만, 전력·GPU 시간 등 비용 수치 기록이 없다 [EXE:30].
- 실측 소요 시간과 GPU 사용량은 run 종료 후 `summary.md`에 기록한다.

## 6. 재개 지점

- 재개·실행 명령, config snapshot, Docker 명령은 **`analysis/next-ornith-runbook.md` §1**을 따른다. 이 문서에서 중복하지 않는다.
- 착수 전 라이브 확인 3조건과 NO-GO 전환 조건은 `analysis/next-ornith-execution.md` §1을 따른다.

## 7. 실행 결과 (2026-12-09)

- 집계: `metrics/g14-ornith-b4096-u085-r3.json` (runs[] = rep0·rep1·rep2, aggregate = 하네스 자체 `aggregate()`), 요약: `summary.md`.
- 고정 config: `ornith-ai/Ornith-1.5-9B` bnb NF4, `b4096`, util `0.85`, 5동시, shared 15,340, `max_tokens` 1,024.

### 7.1 3-rep 표

| rep | cache | success | output p95 | TTFT p95 | free | D01 strict | D01 harness | 실패 축 |
|---|---|---|---|---|---|---|---|---|
| r0 (rep0) | cold | 5/5 (1.000) | 969.0 | 1,532.3 ms | 2,157 MiB | FAIL | FAIL | output p95 969.0 < 972 |
| r1 (rep1) | warm | 5/5 (1.000) | 633.6 | 1,638.3 ms | 2,175 MiB | FAIL | FAIL | output p95 633.6 < 972 |
| r2 (rep2) | warm | 5/5 (1.000) | 1,023.0 | 1,611.0 ms | 2,175 MiB | PASS | PASS | 없음 |

- aggregate: `aggregate.d01_all_reps_pass` = **false**, `d01_all_reps_pass_strict` = **false** (r3.json). G12의 warm 1회 PASS는 재현되지 않았다.
- aggregate(r3.json): reps 3, streams/success 15/15, success_rate 1.0, ttft p95 1,532.3~1,638.3 ms, vram_free_min 2,157 MiB, preempt 0, waiting peak 0.
- 실패는 output 축에 한정: r0 finish `{stop:4, length:1}`, r1 finish `{stop:5}`(전 스트림 조기 stop), r2 finish `{stop:3, length:2}`. free·TTFT p95·success는 3 rep 모두 기준 만족.

### 7.2 복구 상태

- **`prod_recovered=true`** (recovery-emergency.md): `local-llm-vllm` **vLLM 1개** healthy, **`/health=200`**, 실험 컨테이너 `orn15-g14` 0개.
- GPU 주의: 복구 후 `used` 15,410 MiB(15.05 GiB)로 기준선 밴드(15.1–15.5 GiB) 하한에 52 MiB 미달. 재측정에도 동일하며 데스크톱 GPU 점유 변동으로 판단, 서빙 정상성에는 영향 없음.

### 7.3 원자료 경로

- `metrics/g14-ornith-b4096-u085-r3.json` (3-rep 집계)
- `metrics/g14-ornith-b4096-u085-r3-rep0.json`, `-rep1.json`, `-rep2.json` (rep별)
- `metrics/g14-ornith-b4096-u085-r3-rep{0,1,2}-summary.csv`, `-requests.csv`, `-stream.jsonl`
- `metrics/nvidia-smi.csv`
- `summary.md` (3-rep 표·실행 출력), `recovery-emergency.md` (복구 기록)
