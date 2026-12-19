# C16 감사 r3 — 잔여 모순과 수정 문구

- 작성: 2026-12-04 (KST), task w0 (wave 1, profile write), run `run_inst_af82cb368efc40538611_67`
- 목적: C16(`출처/원자료/상충 0`)의 **잔여 모순**을 확정하고, **본문을 고치지 않은 채** `file:line`·실제 값·수정 문구만 남긴다.
- 방법: 이 턴에 `docs/research/2026-12-ornith-iquest/` 아래 다음 파일을 직접 읽고 대조했다.
  - `README.md`
  - `decision/integration-plan.md`
  - `models/ornith/native-ornith-runtime.md`
  - `models/ornith/native-ornith-arch.md` (검증용 §4.2)
  - `engines/alternatives/native-sglang.md`
  - `engines/alternatives/native-quant-kernels.md`
  - `experiments/raw/compose-exp-ornith.yml`
  - `experiments/iquest/bringup-iquest.md` (포트·경로 대조)
  - `api-plan/gpu-queue.md:150-189` (0.0.0.0 예제 대조)
  - 디렉토리: `.opencode/state/ornith-iquest*/`
- 표기: `[파일:줄]`=이 턴에 읽은 파일. `계산`=산술. 값은 원문에서 그대로 인용했다.
- 범위: 이 파일은 감사 기록이다. 아래 "수정 문구"는 **적용하지 않았다**. 대상 파일은 이 task의 쓰기 범위(`audit-r3/**`, `.opencode/state/ornith-iquest-r3/w0/**`) 밖이다.

## 0. 결론

C16을 PASS로 닫은 문서(`README.md:57`, `decision/decision.md:140`)와 달리, **r2 정정이 적용되지 않은 잔여 모순이 C16 직접 6건 + 정합성 2건 = 8건** 남아 있다. 성격은 세 부류다.

1. **integration-plan이 이미 해소된 raw compose 상태를 "미수정"으로 서술** — K1/K2 잔여.
2. **Ornith weights 상한 표기가 문서마다 `4.38–8.0`(runtime)과 `4.38–7.22`(README/decision)로 갈림** — 정본 미확정.
3. **문서 간 실행 계약 불일치** — 포트(18001 단일 vs 18002 병용), C12/C13 원자료 유무, baseline 모델명, 임시 compose 경로.

| # | 잔여 모순 | 성격 |
|---|---|---|
| R1 | `integration-plan.md:105`가 raw compose의 parser를 `hermes`로 서술 | 문서 stale (K1) |
| R2 | `integration-plan.md:208`가 raw compose의 parser/포트를 `hermes`/`0.0.0.0`으로 서술 | 문서 stale (K1/K2) |
| R3 | `native-ornith-runtime.md:52` weights 상한 `8.0` vs README/decision 정본 `7.22` | 표기 불일치 |
| R4 | 실험 포트: `integration-plan.md:12`(18001만) vs `README.md:93`(18001/18002) | 계약 불일치 |
| R5 | C12/C13 원자료: `integration-plan.md:209`(없음·전체 BLOCKED) vs `README.md` §7(w3 raw 존재) | 판정 stale |
| R6 | baseline 모델명: `native-sglang.md:21`(`Qwen2.5-7B`) vs 프로덕션(`Qwen2.5-Coder-7B`) | 표기 오류 (K3) |
| R7 | 임시 compose 경로: `integration-plan.md:45,131,141`(`ornith-iquest/w5`) vs 실제(`ornith-iquest-r2/w{2,3}`) | 경로 불일치 |
| R8 | raw compose `--quantization fp8`(:30-31) vs "Ornith 4-bit" 실험 전제 | 전제 불일치 (N1) |

> R1–R8 중 C16 "상충 0"을 직접 깨는 것은 R1–R6이다. R7·R8은 실행/기록 정합성 문제로 함께 남긴다.

---

## 1. K1/K2 잔여 — integration-plan이 옛 compose를 서술

### R1. `integration-plan.md:105` — parser가 `hermes`라는 서술

- **위치**: `decision/integration-plan.md:105`
- **현재 서술**:
  > `3. Ornith parser는 **vLLM에서 `qwen3_xml`**이다. `hermes`가 아니다 [파일 models/ornith/native-ornith-arch.md:280-291]. 현 experiments/raw/compose-exp-ornith.yml:28-30의 hermes는 **고쳐야 한다**(w7 쓰기 범위 밖).`
- **실제 값** (`experiments/raw/compose-exp-ornith.yml`, 이 턴 read):
  - `:28-29` = `- "--tool-call-parser"` / `- "qwen3_xml"` → **이미 `qwen3_xml`**이다. `hermes`가 아니다.
  - `:13-31` 전체 command에 `hermes` 문자열은 없다.
- **판정**: K1은 raw 파일에서 **이미 해소**됐다. integration-plan만 옛 상태를 서술한다. (README는 `README.md:104`에서 "K1/K2 해소"로 정정됨.)
- **수정 문구** (`:105`):
  > Ornith parser는 vLLM에서 `qwen3_xml`이다(`hermes` 아님, `[파일 models/ornith/native-ornith-arch.md:280-291]`). 현재 `experiments/raw/compose-exp-ornith.yml:28-29`도 `qwen3_xml`이므로 **K1은 해소**됐다.

### R2. `integration-plan.md:208` — parser·포트가 미수정이라는 서술

- **위치**: `decision/integration-plan.md:208`
- **현재 서술**:
  > `3. experiments/raw/compose-exp-ornith.yml의 parser(hermes)와 포트 바인드(0.0.0.0) — **수정 필요, w7 범위 밖**.`
- **실제 값**:
  - parser: `compose-exp-ornith.yml:28-29` = `qwen3_xml` (hermes 아님).
  - 포트 publish: `compose-exp-ornith.yml:8-9` = `ports:` / `- "127.0.0.1:18001:8000"` → **localhost 전용**. `0.0.0.0` publish 아님.
  - `:24-25`의 `--host` / `0.0.0.0`은 **컨테이너 내부 vLLM 바인드**이며, 호스트 노출은 `:8-9`에서 `127.0.0.1`로 제한된다. 같은 패턴이 `api-plan/gpu-queue.md:155`(publish `127.0.0.1`) + `:169-170`(`--host 0.0.0.0`)에도 있다.
- **판정**: K1 **해소**, K2 **해소**. "수정 필요"는 사실과 다르다.
- **수정 문구** (`:208`):
  > 3. `experiments/raw/compose-exp-ornith.yml`은 **K1/K2 충족**: `:28-29`=`qwen3_xml`, `:8-9`=`127.0.0.1:18001:8000`(localhost 전용). `:24-25`의 `--host 0.0.0.0`은 컨테이너 내부 바인드일 뿐 호스트 노출이 아니다. **추가 수정 불필요.**

> 참고: `integration-plan.md:59`의 baseline profile `--tool-call-parser hermes`는 **baseline(Qwen2.5-Coder)** 값이라 맞다. R1/R2는 Ornith profile/raw 파일에 대한 서술만 문제다.

---

## 2. Ornith 4-bit weights 상한 — `8.0` vs `7.22`

### R3. `native-ornith-runtime.md:52`의 `(범위 4.38–8.0)`

- **위치**: `models/ornith/native-ornith-runtime.md:52`
- **현재 서술**:
  > `| 4-bit 가중치 | 7.22 GiB (범위 4.38–8.0) | native-ornith-arch.md §4.2 |`
- **문서 내부 불일치**:
  - 같은 문서 `:204-207` 표는 5개 시나리오 모두 weights를 **7.22**로 계산한다.
  - `:14`와 `:17`도 "가중치 ~7.2 GiB"로 적는다.
- **실제 값 (정본 대조)**
  - `models/ornith/native-ornith-arch.md:195` = `합계 = 7.223 GiB`(임베딩·lm_head bf16 유지 현실치).
  - `native-ornith-arch.md:198` = `4.382 GiB`(전량 4-bit 하한).
  - `native-ornith-arch.md:199` = `현실 범위는 **4.38–7.22 GiB**이고 … **최대 ~8 GiB**까지 올라갈 수 있다.` → **8.0은 "최대 우발치"이지 정본 범위가 아니다.**
  - `README.md:76` = `**4.38–7.22GiB**(하한 4.38=전량 4-bit, 현실 7.22=임베딩·lm_head bf16 유지)`.
  - `README.md:118`(N3)은 runtime의 `8.0`을 "넓은 추정 상단일 뿐, 수치 정본은 4.38–7.22"로 이미 지적했다.
  - `decision/decision.md:58` = `**4.38–7.22GiB 범위**`.
- **판정**: 8.0은 arch `:199`의 "최대 ~8 GiB"와 일치하는 우발 상한이나, **범위 표기(`4.38–8.0`)로 쓰면 현실 범위(`4.38–7.22`)와 혼동**된다. 3단 표기(하한/현실/최대)로 통일해야 한다.
- **수정 문구** (`:52`):
  > `| 4-bit 가중치 | **7.22 GiB**(현실치; 전량 4-bit 하한 4.38, 체크포인트·vision tower에 따라 최대 ~8.0) | native-ornith-arch.md §4.2(:195,198,199) |`
- **동반 정정**: `README.md:118`(N3)의 "정본 4.38–7.22"를 "**하한 4.38 / 현실 7.22 / 최대 ~8.0**"으로 바꿔 arch `:199`와 맞춘다. `decision/decision.md:58`도 동일하게 3단 표기로 맞춘다(단, decision.md는 이 task 필수 대상은 아님).

---

## 3. 기타 상충

### R4. 실험 포트 계약 — 18001 단일 vs 18001/18002

- **위치**: `decision/integration-plan.md:12`
- **현재 서술**:
  > `4. 실험 포트는 127.0.0.1:18001:8000만 허용한다. 0.0.0.0 publish 금지 [파일 api-plan/gpu-queue.md:52-55].`
  - `integration-plan.md:54,65,77,89`의 4개 profile도 전부 `127.0.0.1:18001:8000`이다.
- **실제 값**:
  - `README.md:93` = `Ornith은 18001, IQuest는 18002`.
  - `README.md:138` = IQuest-14B 실측 구성 포트 `127.0.0.1:18002`.
  - `experiments/iquest/bringup-iquest.md:46` = `포트는 127.0.0.1:18002:8000만 publish했다`; `:52` = `포트 127.0.0.1:18002:8000`; `:96`/`:97`도 `18002`.
- **판정**: 계획(18001 단일)과 실행(IQuest 18002)이 다르다. 하나로 통일해야 한다.
- **수정 문구** (`:12`):
  > 실험 포트는 모델별 1개만 쓴다. **Ornith `127.0.0.1:18001:8000`, IQuest `127.0.0.1:18002:8000`**. `0.0.0.0` publish 금지 `[파일 api-plan/gpu-queue.md:52-55]`.
  - `:54,65`(baseline/ornith)는 18001 유지, `:77,89`(iquest7/iquest14)는 `127.0.0.1:18002:8000`으로 바꾼다.

### R5. C12/C13 원자료·판정 — "없음/전체 BLOCKED" vs 실측 raw 존재

- **위치**: `decision/integration-plan.md:209`
- **현재 서술**:
  > `4. w6 실험 원자료 — **없음(추가 stop)**. C12/C13 FAIL(원자료 부재), 전체 BLOCKED.`
- **실제 값** (이 턴 read):
  - `README.md:56`(C12) = `FAIL(BLOCKED)`, C13 = `PASS(5/5 용량) / FAIL(D01)`, 근거 `[raw:experiments/iquest/raw/attempt2-int4/perf-c5-long-r1.json:2-31]`.
  - `README.md:138` 이하 §7 = IQuest-14B int4 5/5 실측(TTFT p95 53,873ms, preempt 0, KV max 80.7%, free min 669MiB).
  - `README.md:169` = 실험 경로 `.opencode/state/ornith-iquest-r2/w{2,3}/`.
  - 실제 raw 디렉토리 존재: `experiments/iquest/raw/attempt2-int4/`, `experiments/ornith/raw/` (README §1·§6·§7).
- **판정**: "C12/C13 원자료 부재"는 **w2/w3 실행 전 상태**다. 현재는 IQuest raw가 있고 C13 판정이 갈렸다. integration-plan §10.4만 stale.
- **수정 문구** (`:209`):
  > 4. 실험 원자료 — **부분 존재**. Ornith(w2)는 기동/health/restore raw만 있고 5×15K metrics는 없다 → C12 **BLOCKED**. IQuest(w3)는 `attempt2-int4/perf-c5-long-r1.json`으로 5/5 실측 → C13 **PASS(용량)/FAIL(D01 TTFT·free)**. 상세는 `README.md` §6–§7.

### R6. baseline 모델명 — `Qwen2.5-7B` vs `Qwen2.5-Coder-7B` (K3)

- **위치**: `engines/alternatives/native-sglang.md:21`
- **현재 서술**:
  > `| baseline 모델 | Qwen/Qwen2.5-7B-Instruct-AWQ, vLLM 0.11.0, 32k, 5 slots | ... |`
- **실제 값**:
  - `README.md:75` = baseline `Qwen2.5-Coder-7B AWQ`.
  - `README.md:113`(K3)이 이 불일치를 이미 등록: `native-sglang.md:21`(`Qwen2.5-7B`) vs `infra/docker-compose.yml:24`(`Qwen2.5-Coder-7B`).
  - `models/ornith/native-ornith-runtime.md:30`도 프로덕션을 `Qwen/Qwen2.5-Coder-7B-Instruct-AWQ`로 적는다.
  - KV 수치(56 KiB)는 두 표기가 같은 계열이라 결론 영향은 없다(README:113).
- **판정**: K3는 "기록됨"일 뿐 **문서 본문은 미수정**이다. C16 상충 0을 위해 고쳐야 한다.
- **수정 문구** (`:21`):
  > `| baseline 모델 | Qwen/Qwen2.5-Coder-7B-Instruct-AWQ, vLLM 0.11.0, 32k, 5 slots | docs/research/2026-11-speed/W09-workload.md:5; infra/docker-compose.yml:24 |`

### R7. 임시 compose 경로 — `ornith-iquest/w5` vs 실제 `ornith-iquest-r2/w{2,3}`

- **위치**: `decision/integration-plan.md:45`, `:131`, `:141`
- **현재 서술**:
  - `:45` = `계약 위치는 .opencode/state/ornith-iquest/w5/compose/exp-<run_id>.yml이다`.
  - `:131`, `:141` = `docker compose ... -f .opencode\state\ornith-iquest\w5\compose\exp-<run_id>.yml ...`.
- **실제 값** (디렉토리 확인):
  - `.opencode/state/ornith-iquest/w5/` = **빈 디렉토리**(파일 0개). `compose/` 하위도 없다.
  - 실제 실험 compose: `.opencode/state/ornith-iquest-r2/w2/compose-exp-ornith.yml`, `.opencode/state/ornith-iquest-r2/w3/compose-exp-iquest-fp8.yml`, `...-int4.yml`.
  - `README.md:169` = `.opencode/state/ornith-iquest-r2/w{2,3}/`.
  - `experiments/iquest/bringup-iquest.md:45` = `.opencode/state/ornith-iquest-r2/w3/compose-exp-iquest-{fp8,int4}.yml`.
- **판정**: 계획이 지목한 `w5/compose/exp-<run_id>.yml`은 존재하지 않는다. 실제 경로와 다르다.
- **수정 문구** (`:45`, `:131`, `:141`):
  > 계약/실행 경로는 `.opencode/state/ornith-iquest-r2/w{2,3}/compose-exp-{ornith,iquest-*}.yml`이다(실측). `-p {ornith,iquest}-exp`로만 기동한다.

### R8. raw compose `--quantization fp8` vs "Ornith 4-bit" 전제

- **위치**: `experiments/raw/compose-exp-ornith.yml:30-31`
- **현재 서술/값**: `:30-31` = `- "--quantization"` / `- "fp8"`.
- **실제 값 (대조)**
  - `README.md:118`(N1) = "현 `compose-exp-ornith.yml:30-31`의 `--quantization fp8`은 4-bit 실험 취지와 불일치 … w2의 healthy run도 `quantization: fp8`으로 떴다 … Ornith 4-bit 경로는 **미검증**."
  - `README.md:120-130` §6 표의 healthy run도 `quantization: fp8` 전제.
  - `native-ornith-runtime.md:52`·`:114`는 4-bit 체크포인트를 전제로 한다.
- **판정**: compose가 `fp8`을 강제하면 이 run은 "4-bit weights"가 아니라 FP8 weights다. 실험 이름/판정과 실제 로드가 어긋난다.
- **수정 문구** (`:30-31`):
  - 4-bit 체크포인트를 실제로 쓰려면 `--quantization fp8` 두 줄을 **삭제**하고 체크포인트의 `quantization_config` 자동 인식에 맡긴다(`native-ornith-runtime.md:114` 원칙).
  - FP8 run을 유지하려면 compose 주석과 README §6 제목을 `Ornith FP8 weights run`으로 바꾸고, "4-bit" 판정과 분리한다.

---

## 4. 문서 상태 판정

- `README.md:57`은 C16을 **PASS**로 적고 `README.md:104`는 K1/K2 **해소**로 적는다. 그러나 R3–R6가 남아 있어 **C16은 `PASS(잔여 6건)`가 아니라 `PARTIAL`**로 내려야 정확하다.
- `decision/decision.md:140`의 "C16 … 해소 → PASS"도 같은 이유로 **PARTIAL**로 정정해야 한다.
- R1·R2는 integration-plan 내부 stale이고, README는 이미 정정됐으므로 **문서 간 상충**으로 남는다(README 완료 ≠ integration-plan 완료).

---

## 5. 수정 대상 요약 (본문 미수정, 적용은 후속 task)

| # | 파일:줄 | 현재 | 수정 |
|---|---|---|---|
| R1 | `decision/integration-plan.md:105` | raw compose가 `hermes`라 고쳐야 함 | `qwen3_xml`이며 **K1 해소** |
| R2 | `decision/integration-plan.md:208` | parser `hermes`·포트 `0.0.0.0` 수정 필요 | `qwen3_xml`·`127.0.0.1:18001`이며 **K2 해소**, 추가 수정 불필요 |
| R3 | `models/ornith/native-ornith-runtime.md:52` | `7.22 GiB (범위 4.38–8.0)` | `7.22(현실)/4.38(하한)/최대 ~8.0` 3단 표기 |
| R3b | `README.md:118` | "정본 4.38–7.22" | `4.38 / 7.22 / 최대 ~8.0` 3단으로 완화 |
| R4 | `decision/integration-plan.md:12,77,89` | 18001 단일 | Ornith 18001, IQuest 18002 |
| R5 | `decision/integration-plan.md:209` | C12/C13 원자료 없음·전체 BLOCKED | C12 BLOCKED, C13 PASS(용량)/FAIL(D01) |
| R6 | `engines/alternatives/native-sglang.md:21` | `Qwen2.5-7B-Instruct-AWQ` | `Qwen2.5-Coder-7B-Instruct-AWQ` |
| R7 | `decision/integration-plan.md:45,131,141` | `ornith-iquest/w5/...` | `ornith-iquest-r2/w{2,3}/...` |
| R8 | `experiments/raw/compose-exp-ornith.yml:30-31` | `--quantization fp8` 강제 | 삭제(자동 인식) 또는 run을 FP8로 명명 |
| R9 | `README.md:57`, `decision/decision.md:140` | C16 PASS | PARTIAL(잔여 6건) |

---

## 6. 근거·한계 (미확인)

- 이 감사는 **문서·raw 파일·디렉토리 대조**이며 GPU 실측이 아니다. 이 턴에 GPU 명령은 실행하지 않았다.
- Ornith 4-bit 실제 적재 크기, hybrid KV, vision tower 로드 여부는 **미확인**이다(`native-ornith-runtime.md:210-211`, `README.md:76`). weights `4.38 / 7.22 / 최대 ~8.0`은 `native-ornith-arch.md:195,198,199`의 산술이며 체크포인트 확정값이 아니다.
- IQuest-14B 수치(TTFT p95 53,873ms 등)는 `README.md:138-160`이 인용한 `experiments/iquest/raw/attempt2-int4/perf-c5-long-r1.json` 기반이며, 이 감사는 그 JSON을 재파싱하지 않았다(미확인).
- 프로덕션 compose/.env는 읽지도 수정하지도 않았다. `infra/docker-compose.yml:24` 인용은 README:113의 2차 인용이다.
- raw compose의 `--quantization fp8`이 실제 실행에서 어떻게 적용됐는지는 `README.md:118`(N1)의 2차 기록에 의존한다(미확인).
