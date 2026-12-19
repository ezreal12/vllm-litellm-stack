# A03 decision — 현재 PC 최선 · 불가능 이유 · 다음 단계

- task **w5** (wave 2, profile write), run `run_inst_af82cb368efc40538611_70`, 작성 2026-12-08 KST
- 근거: 이 디렉토리의 `analysis/metrics.md`(A01)·`analysis/quality.md`(A02)와 `experiments/g01`~`g13` 원자료. 수치는 A01 표와 원자료 경로를 따른다.
- 제약(재확인): 16GB 단일 GPU만 사용, 하드웨어 구매·GPU 추가·클라우드 GPU·유료 API 금지, `infra/{docker-compose.yml,.env,litellm/config.yaml}` 불변, A안(동시 vLLM ≤1), git 변경 금지, child task/vs_plan/vs_start 금지, subagent 8개 이하.
- 재실행 금지 준수: G12 16 cell·best 3 reps 재실행 안 함, G13은 1회만 재시도(2차 성공, 3차 없음), 새 이미지 pull 반복 안 함.

## 0. 한 줄 결정

**현재 PC의 프로덕션은 교체하지 않는다(현행 `local-7b`, Qwen2.5-Coder-7B-Instruct-AWQ / vLLM 0.11.0 유지).** 어떤 실험 구성도 **3-rep 전부 D01 통과**를 확보하지 못했고, IQuest-14B는 16GB에서 free≥1GiB가 구조적으로 불가하며, Ornith는 output 조기 stop이 남았다. 대안 엔진/버전/양자화(G05~G11)는 이미지·자산 blocker로 미검증이다.

## 1. 현재 PC 최선 (기준별)

| 기준 | 최선 구성 | 핵심 수치 | 판정/원자료 |
|---|---|---|---|
| **3-rep 전부 D01 통과** | **없음** | 9개 측정 arm 전부 free(일부 ttft·output) FAIL | A01 §1 |
| **단일 rep D01 통과** | Ornith bnb NF4, `b4096 / util 0.85`, warm | TTFT p95 1,383.2 ms, free 2,112–2,130 MiB, output p95 1,023.0 | **PASS 1/16 cell** — `experiments/g12-batch-util/metrics/g12-ornith-b4096-u085.json` |
| **최저 warm TTFT** | IQuest int4 + fast tokenizer (G13) | TTFT p95 warm 305.0 / 520.9 ms, tok/s 120.4 | free 237–239 MiB FAIL — `experiments/g13-iquest-fast-tokenizer/metrics/g13-iquest-fast2.json` |
| **free 최대(모델 실험 중)** | Ornith bnb NF4, `b4096 / util 0.85` | free 2,112–2,130 MiB | util 0.85가 free 확보에 유리 — `g12-ornith-b4096-u085.json` |
| **운영 안전(오늘)** | 현행 프로덕션 `local-7b` 유지 | vLLM 0.11.0, healthy, `/health=200`, vLLM 1개 | 정본 유지(교체 근거 없음) |

**해석**
1. **D01 완전 통과는 어느 구성도 3-rep로 확보되지 않았다.** G12 유일 PASS(ornith b4096/u0.85 warm)는 1회 셀이고, best 3 reps는 b4096/u0.90으로 수행되어 재현되지 않았다(3-rep aggregate FAIL). G12 재실행 금지로 재측정하지 않았다.
2. **TTFT만 보면** IQuest int4(G02/G04 shared 690 ms, G13 fast 305 ms)와 Ornith shared(1,343 ms)가 D01(≤25 s)을 통과한다. 단, 이는 **prefix cache hit(shared)** 조건이며 unique는 Ornith 28.3 s·IQuest 90~98 s로 FAIL이다.
3. **free만 보면** Ornith `util 0.85`(2,112~2,130 MiB)가 유일하게 1 GiB를 넘는다. IQuest는 util 0.85에서도 362~579 MiB다.
4. 따라서 "성능 최선"과 "D01 통과"가 서로 다른 축이며, **한 구성이 두 축을 동시에 3-rep로 만족한 적은 없다.**

## 2. 불가능한 이유 (축별)

| 축 | 사실 | 근거 |
|---|---|---|
| **IQuest free ≥1GiB** | int4 weights 8.1 GiB + KV 4.17 GiB(78,048 tok) + WDDM 공유. free는 util 0.87에서 282–382, util 0.85에서 362–579, util 0.90에서 27–100 MiB | `g02/raw/vllm-startup.log`, A01 §3·§6 |
| **Ornith output p95 ≥972** | 16 cell 다수에서 조기 `stop`으로 output p95 < 972. free·TTFT는 통과해도 output이 미달 | A01 §6.1 |
| **unique(캐시 없음) TTFT ≤25s** | Ornith 28.3 s, IQuest 90–98 s. 5×15K prefill을 요청마다 개별 수행 | A01 §4·§5 |
| **대안 엔진 SGLang(G05/G06)** | `lmsysorg/sglang:v0.5.9` pull 불가(Windows credential helper). hello-world도 동일 오류 → 이미지 특정 문제 아님 | `g05/metrics/blocked.json` |
| **vLLM 0.20.2 A/B(G07/G08)** | `vllm/vllm-openai:v0.20.2` pull 동일 오류 | `g07/metrics/blocked.json` |
| **GGUF/NVFP4/DFlash(G09/G10/G11)** | 로컬 볼륨에 자산 0개, 0.20.2 pull 불가 | `g09|g10|g11/metrics/blocked.json` |
| **semantic/baseline 품질** | LiteLLM(14000)·프로덕션(18000) `/v1/models` 401, 비밀값 열람 금지 | `iquest-r3/raw/32-baseline-access.txt`, A02 §4 |

**A안·불변 조건 준수 확인**: 실험 중 동시 vLLM 2개 0회, 프로덕션 복구 `1개 healthy + /health=200` 확인(G05~G13 공통), `infra/*` 3파일 수정 없음, git 변경 없음, 실험 컨테이너는 임시 compose/project로만 기동. 하드웨어/클라우드/유료 API 미사용.

## 3. 다음 단계 (우선순위)

1. **Ornith output 조기 stop 규명** — `output p95 < 972`가 D01 단일 병목이다. `max_tokens`/정지 토큰/프롬프트-템플릿 오버헤드를 조사한다. **G12 재실행 금지**이므로 재측정은 **다음 wave의 새 run**으로 하고, `b4096 / util 0.85`(+ 필요 시 `ignore_eos`) 고정 3 reps + raw/metrics/D01을 남긴다.
2. **IQuest-14B는 16GB에서 free 1GiB 불가로 확정** — 14B 고집 대신 7B급/더 작은 모델 또는 KV 축소·추가 양자화를 범위 내에서 검토한다. util을 더 낮추면 KV pool이 줄어 TTFT가 악화되는 트레이드오프가 이미 G12에서 관측됐다.
3. **이미지 확보 후 G05~G08 재개** — 대화형 로그온에서 `docker login`/`pull` 1회, 또는 다른 PC에서 `docker save`→이 PC `docker load`. 확보 후 SGLang의 `qwen3_5`/`iquestcoder` 지원, 0.20.2의 bnb/compressed-tensors 호환 bring-up gate를 통과해야 본 측정으로 간다.
4. **자산 확보 후 G09~G11 재개** — GGUF Q4_K_M, NVFP4(modelopt), DFlash draft를 오프라인으로 확보. 로컬 v0.19.1 지원 여부를 먼저 확인하고, 미지원이면 0.20.2 이미지가 선행 조건이다.
5. **semantic/baseline 품질** — API key 사용이 허가되면 동일 12문항(`quality-coding.json`)으로 baseline을 측정해 우열을 판정한다. 현재 BLOCKED.
6. **fast tokenizer(G13) 반복** — TTFT/처리량 개선 신호는 있었으나 3 reps 1회 측정이다. free는 오히려 나빠졌다(282→237 MiB). 확정에는 별도 wave의 반복이 필요하다(이 wave에서 추가 반복 안 함).

## 4. 결론

- **오늘 결정: 프로덕션 유지(`local-7b`).** 근거는 "3-rep D01 통과 구성 부재" + "IQuest free 구조적 불가" + "Ornith output 미달" + "대안 엔진/버전/자산 blocked".
- **가장 가까운 후보: Ornith bnb NF4 `b4096 / util 0.85`** — free(2,112~2,130)와 TTFT(1,383)는 D01을 만족하고 output만 남았다. 단일 PASS는 1회뿐이므로 다음 wave에서 3-rep 재현이 필요하다.
- **최저 TTFT 후보: IQuest int4 + fast tokenizer** — warm 305 ms까지 내려가지만 free가 237 MiB로 D01 불가다.
- **미검증 영역(G05~G11)은 성능 우열을 주장하지 않는다.** 측정 0회이며 수치를 합성하지 않았다.

## 4. g14 3-rep 결과 반영 (2026-12-09)

- append-only: 기존 §4(결론)는 보존하고 이 섹션을 뒤에 추가한다.
- task **w1** (wave 1, profile write), run `run_inst_af82cb368efc40538611_91`. 입력: `experiments/g14-ornith-rerun/summary.md`, `metrics/g14-ornith-b4096-u085-r3.json`, `recovery-emergency.md`, `docs/JOURNAL.md` §14·§15.
- 고정 config: `ornith-ai/Ornith-1.5-9B` bnb NF4, `b4096`, util `0.85`, 5동시, shared 15,340, `max_tokens` 1,024 (`experiments/g14-ornith-rerun/metrics/g14-ornith-b4096-u085-r3.json` config).

### 4.1 3-rep D01 표

| rep | cache | success | output p95 | TTFT p95 (ms) | free MiB | D01 strict/harness | finish_reason |
|---|---|---|---|---|---|---|---|
| r0 (rep0) | cold | 5/5 (1.000) | 969.0 | 1,532.3 | 2,157 | FAIL/FAIL | stop 4 · length 1 |
| r1 (rep1) | warm | 5/5 (1.000) | 633.6 | 1,638.3 | 2,175 | FAIL/FAIL | stop 5 |
| r2 (rep2) | warm | 5/5 (1.000) | 1,023.0 | 1,611.0 | 2,175 | PASS/PASS | stop 3 · length 2 |

- aggregate: `d01_all_reps_pass` = **false**, `d01_all_reps_pass_strict` = **false** (`metrics/g14-ornith-b4096-u085-r3.json:65052,65189`).
- success **15/15** (success_rate 1.0), reps 3, preempt 0, waiting peak 0, vram_free_min 2,157 MiB, TTFT p95 1,532.3~1,638.3 ms (`metrics/g14-ornith-b4096-u085-r3.json` aggregate; `experiments/g14-ornith-rerun/summary.md`).

### 4.2 해석

- **b4096/u0.85 warm 단일 PASS는 재현되지 않았다.** G12의 유일한 D01 PASS(warm 1회)는 3-rep에서 1/3 PASS에 그쳤고 aggregate는 FAIL이다 (`docs/JOURNAL.md` §15.4).
- **output 조기 stop은 batch/util로 통제되지 않는다.** 같은 고정 config에서도 rep마다 finish_reason 분포가 달라졌고(r1은 5스트림 전부 stop), FAIL 원인은 output 축에 한정된다. free·TTFT p95·success는 3 rep 모두 D01 기준을 만족한다 (`docs/JOURNAL.md` §15.4).
- free 여유(2,157~2,175 MiB)는 이번 run에서 충분했으므로 남는 병목은 output 길이(조기 stop)다.

### 4.3 다음 선택지

1. **`ignore_eos` 1회 실험** (A2 승인 필요, 기본 미사용): 조기 stop이 EOS 때문인지 스케줄러 때문인지 분리한다. `max_tokens` 1,024 강제 시 output p95가 1,024에 도달하는지 확인한다.
2. **모델/컨텍스트 축소**: 더 작은 모델 또는 더 짧은 컨텍스트로 KV·여유를 확보해 output 분산을 줄인다 (§2의 IQuest free 불가와 같은 방향).
3. **다른 엔진 (이미지 확보 후)**: SGLang v0.5.9 또는 vLLM 0.20.2. 현재는 Docker credential blocker로 pull 불가이므로 `docker save`/`load` 또는 `docker login` 확보가 선행 조건이다 (§2).

### 4.4 프로덕션 복구 상태

- **`prod_recovered=true`**: `local-llm-vllm` vLLM 1개 healthy, `/health=200`, 실험 컨테이너 `orn15-g14` 0개 (`experiments/g14-ornith-rerun/recovery-emergency.md`).
- GPU used **15,410 MiB** (15.05 GiB)로 기준선 15.1–15.5 GiB 밴드 하한 대비 −52 MiB. 재측정에도 동일하며 데스크톱 GPU 점유 변동으로 판단, 서빙 정상성엔 영향 없음(주의로 기록, `recovery-emergency.md`).

## 5. vLLM v0.20.2 G07/G08 (2026-12-09)

- append-only: 기존 §0~§4.4는 보존하고 이 섹션을 뒤에 추가한다.
- task **w2** (wave 1, profile write), run `run_inst_af82cb368efc40538611_101`.
- 입력: `experiments/g15-ornith-vllm0202/summary.md`, `experiments/g16-iquest-vllm0202/run-stage-start.md`, `experiments/g16-iquest-vllm0202/recovery-emergency.md`.
- v0.20.2 이미지는 npipe HTTP API로 확보했다(31.8GB, `experiments/g14-ornith-rerun/npipe-pull-vllm.md`).

### 5.1 G07 Ornith v0.20.2 (3-rep, b4096 / util 0.85)

| rep | cache | output p95 | TTFT p95 | free (MiB) | success | D01 |
|---|---|---|---|---|---|---|
| r0 | cold | 959.6 | 1,485.0 ms | 2,559 | 5/5 (1.000) | FAIL |
| r1 | warm | 713.0 | 1,479.0 ms | 2,559 | 5/5 (1.000) | FAIL |
| r2 | warm | 1,024.0 | 1,539.3 ms | 2,541 | 5/5 (1.000) | PASS |
| **전 rep 종합** | | 713.0~1,024.0 | 1,479.0~1,539.3 ms | 2,541 | 15/15 | **FAIL** (`d01_all_reps_pass=false`, strict=false) |

- 판정: **G07 Ornith aggregate FAIL** — 3 rep 중 1 PASS(r2). 실패는 output 축에 한정되며(조기 stop), free·TTFT p95·success는 3 rep 모두 D01을 만족한다 (`g15/summary.md` §1).
- 즉 vLLM v0.20.2에서도 `b4096 / util 0.85`는 3-rep 전부 D01 통과가 아니다. G12의 warm 1회 PASS는 재현되지 않았다.

### 5.2 G08 IQuest v0.20.2 bring-up

- bring-up **PASS**: `/health` 200(attempt 5, 50 s), `/v1/models` 200(`max_model_len=16384`), KV 캐시 3.43 GiB = 64,224 tokens, 16,384 tokens/request concurrency 3.92x (`g16/run-stage-start.md` §3).
- 측정은 **context 초과(HTTP 400)로 0 rep**다. 이번 판정에서 G08 성능 수치는 없다.
- `max_model_len=16384`는 15,340 프롬프트 + 1,024 출력 + 템플릿·툴 오버헤드에 여유가 없어, IQuest는 이 context 설정으로 5×15K 측정을 못 한다.

### 5.3 프로덕션 복구

- **`prod_recovered=true`**: `local-llm-vllm` healthy, `/health=200`, vLLM 1개(`g16/recovery-emergency.md`; `g15/summary.md` §3).

### 5.4 권고

- **16GB 5×15K D01 기준: Ornith도 vLLM v0.20.2에서 미달**이다(aggregate FAIL, 3 rep 중 1 PASS). 엔진 버전 교체만으로는 output 조기 stop이 해소되지 않았다.
- **IQuest-14B는 max_model_len 여유 부족**: bring-up은 되지만 16,384 context에서 400으로 0 rep다. 컨텍스트를 줄이거나 모델을 줄이지 않는 한 측정 불가다.
- **다음 단계**: `ignore_eos` 실험(조기 stop 원인 분리, A2 승인 필요) 또는 7B/컨텍스트 축소 결정 중 하나를 택한다.

## 6. SGLang G05/G06 (2026-12-09)

- append-only: 기존 §0~§5.4는 보존하고 이 섹션을 뒤에 추가한다.
- task **w2** (wave 1, profile write), run `run_inst_af82cb368efc40538611_112`.
- 입력: `experiments/g19-sglang-ornith/start-result2.md`·`raw/startup.log` (G05), `experiments/g20-sglang-iquest/start-result.md`·`raw/kv-log.txt`·`raw/console-start.log` (G06).

### 6.1 G05 Ornith + SGLang v0.5.9 — OOM

| 항목 | 결과 | 근거 |
|---|---|---|
| 기동 결과 | **OOM으로 종료** (health 200 실패, 50 s 후 컨테이너 종료) | `g19/start-result2.md` (§결과 표), `g19/raw/startup.log` |
| weights | BF16 `dtype=torch.bfloat16`, `mem usage=14.77 GB`, `avail mem=0.00 GB` | `g19/raw/startup.log:131-132` |
| KV 초기화 | `Using KV cache dtype: torch.bfloat16` 후 KV pool 할당 실패 | `g19/raw/startup.log:133` |
| 오류 | `RuntimeError: Not enough memory. Please try to increase --mem-fraction-static. Current value: self.server_args.mem_fraction_static=0.9` | `g19/raw/startup.log:157-158` |

16GB GPU에서 Ornith 9B를 BF16으로 올리면 weights만 14.77 GB를 차지해 KV cache 공간이 남지 않는다(`avail mem=0.00 GB`). `--mem-fraction-static 0.9`로도 KV pool을 만들 수 없었다. SGLang에서 Ornith는 이 메모리 구성으로 불가다.

### 6.2 G06 IQuest int4 + SGLang v0.5.9 — bring-up 성공

| 항목 | 결과 | 근거 |
|---|---|---|
| 기동 결과 | **성공** — `/health` 200 (220 s, 22회 poll), `container_exited: false` | `g20/start-result.md` (§상세 결과 표) |
| KV 캐시 | `#tokens: 46526`, K size 2.48 GB, V size 2.48 GB, `avail mem=1.32 GB`, `max_total_num_tokens=46526` | `g20/raw/kv-log.txt:18-20` |
| /v1/models | `iquest14`, `max_model_len: 16384` | `g20/start-result.md` (§요약) |

IQuest-Coder-V1-14B-Instruct int4는 SGLang v0.5.9에서 16GB GPU에 정상 기동했다. KV pool은 46,526 tokens이고, K/V 각 2.48 GB(fp16)로 avail mem 1.32 GB가 남았다.

### 6.3 프로덕션 복구

- **`prod_recovered=true`** (G05·G06 공통): 실험 컨테이너 제거 후 `local-llm-vllm` 재기동 healthy, `/health=200`, vLLM 1개 (`g19/start-result2.md`; `g20/start-result.md`; `g20/raw/console-start.log:47` `prod_recovered=True healthy=True health_code=200`).

### 6.4 권고

- **Ornith는 SGLang 불가** (G05): BF16 14.77 GB weights로 16GB에서 KV 공간이 0이다. Ornith를 SGLang으로 재시도하려면 양자화(weights 크기 축소)가 선행 조건이다.
- **IQuest는 D01 1-rep 측정 후보** (G06): bring-up이 통과했으므로 KV 46,526 tokens로 5×15K 1 rep 측정을 할 수 있다. 단, 1 rep일 뿐이며 3-rep D01 판정·free≥1GiB 확보는 아직 근거가 없다.
- **다음은 G06 측정 승인**: IQuest SGLang 1-rep 측정을 진행할지 사용자 승인을 받는다.

## 7. SGLang IQuest u0.85: 메모리 해소, output 병목 (2026-12-09)

- append-only: 기존 §0~§6.4는 보존하고 이 섹션을 뒤에 추가한다.
- task **w2** (wave 1, profile write), run `run_inst_af82cb368efc40538611_116`.
- 입력: `experiments/g21-sglang-iquest-u085/measure-result.md` (G21), `experiments/g22-sglang-iquest-u085-r3/measure-result.md` (G22).
- 고정 config: IQuest-14B int4, SGLang v0.5.9, `b8192`, mem-fraction `0.85`, 5동시, prompt 15,200, warm.

### 7.1 G21 1-rep

| rep | cache | output p95 | TTFT p95 | free MiB | success | D01 |
|---|---|---|---|---|---|---|
| 0 | warm | 1,024.00 | 626.73 ms | 1,661 | 5/5 (1.000) | **PASS** |

- D01 6축 전부 PASS: concurrency 5, prompt 15,200, output 1,024.00, success 1.00, TTFT p95 626.73 ms, free 1,661 MiB (`g21/measure-result.md`).

### 7.2 G22 3-rep

| rep | cache | output p95 | TTFT p95 | free MiB | success | D01 |
|---|---|---|---|---|---|---|
| 0 | warm | 936.20 | 588.68 ms | 1,651 | 5/5 (1.000) | FAIL |
| 1 | warm | 947.00 | 409.77 ms | 1,633 | 5/5 (1.000) | FAIL |
| 2 | warm | 937.40 | 416.17 ms | 1,649 | 5/5 (1.000) | FAIL |
| **전 rep 종합** | | 936.2~947.0 | 409.8~588.7 ms | 1,633 | 15/15 | **FAIL** (`aggregate all-reps pass = False`) |

- 판정: output 축만 3 rep 전부 FAIL(936.2/947.0/937.4 < 1,024)이다. free(1,633~1,651)·TTFT p95·success는 3 rep 모두 PASS다 (`g22/measure-result.md`).

### 7.3 해석

- **메모리는 해소됐다**: SGLang u0.85에서 free가 1,633~1,661 MiB로 D01(≥1,024)을 넘는다. vLLM에서 문제였던 free 축이 더 이상 병목이 아니다.
- **남은 병목은 output이다**: 1-rep(G21)은 output 1,024.00으로 PASS했지만 3-rep(G22)는 936~947로 전부 미달이다. 조기 stop으로 output p95가 1,024에 도달하지 못한다.
- **3-rep D01 PASS는 아직 미확보**: G21 1-rep PASS는 재현되지 않았다(aggregate FAIL).

### 7.4 프로덕션 복구

- **`prod_recovered=true`**: G21·G22 모두 실험 컨테이너 down 후 프로덕션 재기동 healthy, `/health=200` (`g21/measure-result.md`; `g22/measure-result.md` finally recovery).

### 7.5 권고

- **(a)** A2 승인 시 `ignore_eos` 1회 실험으로 조기 stop 원인(EOS vs 스케줄러)을 분리한다.
- **(b)** 승인이 없으면 정지 토큰/EOS 구성을 조사한다.
- **(c)** D01 3-rep PASS는 아직 미확보이므로, 재현 전에는 이 구성을 "D01 통과"로 주장하지 않는다.


## 8. G23 ignore_eos: D01 3-rep PASS (2026-12-09)

- append-only: 기존 §0~§7.5는 보존하고 이 섹션을 뒤에 추가한다.
- task **w2** (wave 1, profile write), run `run_inst_af82cb368efc40538611_118`.
- 입력: `experiments/g23-ignore-eos/measure-result.md`, `metrics/g23-ignore-eos-rep{0,1,2}.json`.
- 고정 config: IQuest-14B int4, SGLang v0.5.9, mem-fraction `0.85`, 5동시, prompt 15,200, `max_tokens` 1,024, `ignore_eos=true`, warm (`g23/measure-result.md`; `metrics/g23-ignore-eos-rep0.json` command).

### 8.1 G23 3-rep

| rep | cache | output p95 | TTFT p95 | free MiB | success | D01 |
|---|---|---|---|---|---|---|
| 0 | warm | 1,024.00 | 720.83 ms | 1,637 | 5/5 (1.000) | **PASS** |
| 1 | warm | 1,023.60 | 384.52 ms | 1,637 | 5/5 (1.000) | **PASS** |
| 2 | warm | 1,023.80 | 509.85 ms | 1,637 | 5/5 (1.000) | **PASS** |
| **전 rep 종합** | | 1,023.6~1,024.0 | 384.52~720.83 ms | 1,637 | 15/15 | **PASS** (`aggregate all-reps pass = True`) |

- 판정: **D01 3-rep PASS** — 3 rep × 6축 전부 PASS (`g23/measure-result.md` §D01 six axes; `metrics/g23-ignore-eos-rep0.json` aggregate `d01_all_reps_pass: true`).

### 8.2 대조: ignore_eos=false 3-rep

- 같은 IQuest/SGLang u0.85 구성의 ignore_eos 없는 3-rep(G22)는 **output FAIL**(936.2/947.0/937.4 < 1,024)이었다 (§7.2).
- 즉 output 축 실패는 ignore_eos로 해소된다: 조기 stop(EOS)이 output p95 미달의 원인이었다.

### 8.3 프로덕션 복구

- **`prod_recovered=true`**: exp_down True, prod_start True, prod_healthy True, `/health=200` (`g23/measure-result.md` finally recovery).

### 8.4 권고

- **D01 기계적 조건은 `ignore_eos`로 달성**됐다(output·TTFT·free·success·동시성·prompt 3 rep 전부 PASS).
- 다음은 **품질 12문항 평가**와 채택 결정이다. ignore_eos는 output을 `max_tokens`까지 강제하므로 응답 품질(문장 완결성)을 별도로 평가해야 한다.
- **ignore_eos 없이 품질을 유지하려면 정지 토큰 원인 조사**가 선행 조건이다(EOS 구성·프롬프트 템플릿).

## 9. ignore_eos: D01 PASS, 품질 3/12 (2026-12-09)

- append-only: 기존 §0~§8.4는 보존하고 이 섹션을 뒤에 추가한다.
- task **w2** (wave 1, profile write), run `run_inst_af82cb368efc40538611_126`.
- 입력: `experiments/g24-quality/out/summary.md`, `out/summary.json`, `raw/result-quality.json`, `run-result.md`.

### 9.1 D01

- **D01 3-rep PASS는 `ignore_eos`에서 달성**됐다 (§8.1 G23: 3 rep × 6축 전부 PASS, aggregate all-reps pass = True).

### 9.2 품질 (G24 기계 rubric)

- 기계적 rubric **3/12 PASS**, **9 FAIL** (`out/summary.md` `passed: 3` / `failed: 9`; `raw/result-quality.json` `rubric_passed=3`, `rubric_total=12`).
- PASS 문항: `py_regex_email`, `py_wordcount`, `rust_parse` (`out/summary.md`).
- 9개 FAIL은 모두 `--ignore-eos`에서 `finish_reason=length` 상태의 기계 rubric 실패다(`run-result.md`는 `no_line_repeated_10x`·`last_code_fence_closed`로 요약). 의미론적 정확성 판정이 아니다 (`run-result.md`; `out/summary.json`).

### 9.3 프로덕션 복구

- **`prod_recovered=true`**: `prod_healthy=true`, `/health=200`, vLLM 1개 (`raw/result-quality.json`; `run-result.md`).

### 9.4 권고

- **`ignore_eos`를 기본 채택하지 말 것.** 기계 rubric 3/12는 품질의 필요조건 신호일 뿐이고, FAIL이 반복 루프·fence 미닫힘에 집중되므로 **인간 리뷰/추가 분석 후 결정**한다 (`out/summary.md`; `run-result.md`).
- **정지 토큰 원인 조사를 병행**한다 (§8.4와 같은 방향: EOS 구성·프롬프트 템플릿).
## 10. G08 @15,200 1-rep 결과와 문서 정리 (2026-12-10)
- 근거: `experiments/g16-iquest-vllm0202/measure-15200.md`, `metrics-15200/`(원자료). 정본 기록: `docs/JOURNAL.md` §22.2.
- 구성: IQuest-14B int4, vLLM v0.20.2, b8192, util 0.85, prompt 15,200, 5동시, warm 1 rep.
- 결과: output p95 **923.2**(FAIL, 임계 1,024), free min **873 MiB**(FAIL, 임계 1,024), TTFT p95 808.79 ms(PASS), success 5/5(PASS), HTTP 400 없음.
- 판정: D01 1-rep FAIL(output, free). §7·§8의 결론(3-rep D01 PASS는 SGLang + ignore_eos 구성에서만)을 바꾸지 않는다.
- 정정: §2의 "IQuest free 1GiB 구조적 불가"는 vLLM 구성 기준이다. SGLang u0.85에서는 free 1,633~1,661 MiB로 통과했다(§7, §8).
- 프로덕션: 측정 후 `/health` 200, vLLM 1개, `prod_recovered=true`.
- 기타 실험 문서: `experiments/g17-sglang/README.md`(SGLang v0.5.9 CPU-only CLI 확인, 측정 0회)도 이번 커밋에 포함.
