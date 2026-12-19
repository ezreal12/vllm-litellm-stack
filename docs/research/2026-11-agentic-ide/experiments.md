FREEZE-SHA256: 56893358b199831a394e7dbb7d59eea7a8db826fbd4acd09f0da15832c988f0f  (해시 대상 = 이 첫 줄을 제외한 나머지 전체 바이트, 2026-11-30 task a3. 재계산 절차는 §0)
# experiments — 단기 실험 3개 (2026-11-agentic-ide)

- 작성: 2026-11-30 (task a3, wave 2, run run_inst_af82cb368efc40538611_37)
- 입력: `gates.md`(G1~G5 정의·기준선), `capacity.md`(KV 산술·fp8 감도), `techniques.md`(T2·T5·T7), `ranking.md`(채택 후보 C01·C04), `docs/perf-baseline-2026-11-30.md`(직전 실측), `infra/README.md`(측정 절차), `infra/scripts/measure_5stream.py`(하네스 구현)
- 이 파일이 답하는 것: 실험 3개의 단일변수·사전등록 임계값·측정 하네스 경로·소요 시간(추정)·무효 조건, 그리고 파일 동결 해시.
- 이 파일이 답하지 않는 것: 실험 결과(이 라운드에 **실행하지 않았다**), 학습·파인튜닝 판단.

## 표기 규칙

| 표기 | 의미 |
|---|---|
| 실측 | 이 PC 에서 직접 실행한 값. **이 파일에는 0건**(실행하지 않음) |
| 기준선 | 직전 라운드(2026-11-30)가 남긴 실측 기록 인용. 인용임을 명시한다 |
| 추정 | 계산·가정에서 나온 값. 입력과 근거를 함께 적는다 |
| 미확인 | 확인하지 못한 값. 추정으로 채우지 않았다 |
| 목표 | 과제가 고정한 정의값 |

**게이트 완화 없음**: 아래 임계값은 `gates.md:7-13` 과 `README.md:26-30` 의 G1~G5, 그리고 목표 6수치(`README.md` 목표표)를 **그대로** 쓴다. 실험 편의를 위해 임계를 낮추지 않는다. 미달은 FAIL 로 남긴다.

**실행하지 않았다**: 이 라운드는 실험 **설계만** 한다. 어떤 측정도 돌리지 않았고, 아래 "기준선" 열은 전부 인용이다.

**키 취급**: 측정 스크립트는 `--api-key` 미지정 시 환경변수 또는 `infra/.env` 에서 토큰을 스스로 읽는다(`infra/scripts/measure_5stream.py:454-471`). 이 문서는 키 값을 적지 않고, 실행 로그에서도 마스킹된다(`measure_5stream.py:166-172`).

---

## 0. 동결 지점 (freeze) 과 재계산 절차

이 파일은 작성 완료 후 **본문(첫 줄 제외) 전체 바이트**의 sha256 을 계산해 첫 줄에 기록했다. 첫 줄 자체를 해시에 넣으면 해시를 쓰는 순간 값이 바뀌는 자기참조가 되므로, **해시 대상에서 첫 줄만 제외**한다. 이 규칙을 여기 고정해 두면 검증자가 같은 값을 재현할 수 있다.

재계산 명령(저장소 루트에서):

```
python -c "import hashlib,io;d=open(r'docs/research/2026-11-agentic-ide/experiments.md','rb').read().split(b'\n',1)[1];print(hashlib.sha256(d).hexdigest())"
```

또는 본문만 따로 저장한 뒤 인증 도구로:

```
python -c "d=open(r'docs/research/2026-11-agentic-ide/experiments.md','rb').read().split(b'\n',1)[1];open(r'%TEMP%\exp_body.md','wb').write(d)"
certutil -hashfile %TEMP%\exp_body.md SHA256
```

두 방법의 출력이 첫 줄의 값과 같아야 한다. 다르면 파일이 동결 이후 수정된 것이다.

---

## 1. 실험 요약

| # | 축 | 단일변수 | 1차 판정 지표 | 하네스 | 소요(추정) |
|---|---|---|---|---|---|
| E1 | 적재(VRAM) | KV 캐시 dtype: bf16 → fp8 | G5 VRAM free, G2·G3·G4 유지 | `infra/scripts/measure_5stream.py` + `nvidia-smi` | 20~30분 |
| E2 | 속도 | n-gram 추측 디코딩: 끔 → 켬 | 목표4(300토큰 턴), G3 ITL p95 | `infra/scripts/measure_5stream.py` | 15~25분 |
| E3 | 속도(지연 상충) | chunked prefill: 이미지 기본 → 명시 끔 | 24k TTFT p95 vs G3 ITL p95 | `infra/scripts/measure_5stream.py` + `infra/scripts/phase2_check.py` | 25~35분 |

**품질 축 실험은 없다.** 사유: 품질 하네스가 아직 없다(`docs/perf-baseline-2026-11-30.md:45` 가 "하네스 없음, UNMEASURED"로 기록). 하네스 경로는 `quality-harness.md:108-117` 이 계약으로만 정의했고 디렉터리는 아직 없다. **확인하지 않은 스크립트 경로를 실제 경로처럼 적지 않는다.** 이 공백은 `gaps.md` 의 Q1·Q2 와 재개 조건 R1 이 담당한다.

---

## E1 — KV 캐시 dtype bf16 → fp8 (적재 축)

**가설**: KV 를 fp8 로 낮추면 같은 VRAM 에서 32k×5 KV 가 절반이 되어 G5(부하 후 free ≥1024 MiB)가 회복되고, 동시에 G2·G3·G4 는 유지된다.

**단일변수**: `--kv-cache-dtype` 값 하나. bf16(현재, 미설정=엔진 기본) ↔ fp8.

고정 조건(양쪽 동일):

| 항목 | 값 | 근거 |
|---|---|---|
| 이미지 | `vllm/vllm-openai:v0.11.0` | `infra/README.md:217` |
| 모델 | `Qwen/Qwen2.5-7B-Instruct-AWQ` | `infra/README.md:210` |
| 컨텍스트 | 32768 | `infra/README.md:224` |
| 슬롯 | 5 (`MAX_NUM_SEQS`) | `infra/README.md:213` |
| `GPU_MEM_UTIL` | 0.90 | `infra/README.md` 설정값 표 |
| 워밍업 | 각 조건 측정 전 1회 | `infra/README.md` 4단계 |

**측정 하네스 경로(실제 존재 확인)**

- `infra/scripts/measure_5stream.py` — 5 동시 스트리밍 측정. 인자: `--streams`(기본 5), `--prompt-tokens`(기본 24000), `--max-tokens`(기본 256), `--timeout`(기본 300)(`measure_5stream.py:398-437`). 종료 코드 0 = 전 스트림 성공, 1 = 하나라도 실패(`measure_5stream.py:496`).
- `infra/scripts/phase2_check.py` — G1 수용 검사 10건(`gates.md:19-29`).
- `infra/scripts/warmup.py` — 워밍업 1회(`infra/README.md` 4단계).

**실행 명령**(저장소 루트에서 `cd infra` 후):

```
python scripts\measure_5stream.py --streams 5 --prompt-tokens 24000 --max-tokens 256
python scripts\measure_5stream.py --streams 1 --prompt-tokens 512 --max-tokens 256
python scripts\phase2_check.py
nvidia-smi --query-gpu=memory.free --format=csv
```

`nvidia-smi` 는 부하 종료 **10초 후** 1회(`gates.md:68`).

**사전등록 임계값**(변경 금지)

| 지표 | 임계 | 출처 |
|---|---|---|
| G5 VRAM free | ≥ 1024 MiB | `gates.md:13`, `:69` |
| G2 5동시 성공 | 5/5 (실패 0) | `gates.md:10`, `:40` |
| G3 ITL p95 | ≤ 50 ms | `gates.md:11`, `:49` |
| G4 단일 TTFT p95 | ≤ 800 ms | `gates.md:12`, `:57` |
| G1 phase2 | exit 0, pass 10, fail 0 | `gates.md:9`, `:28` |
| 목표4 300토큰 턴 | ≤ 8000 ms | `README.md` 목표 4 |

**판정 규칙(사전등록)**: fp8 조건에서 G5 가 PASS 로 바뀌고 G1~G4 가 모두 유지되면 **채택**. G5 는 풀리지만 G3 또는 G4 가 FAIL 이면 **기각**(지연을 잃고 용량을 얻는 교환은 이 용도에 불리). G5 도 안 풀리면 **기각**.

**소요 시간(추정)**: 조건 2개 × (엔진 재시작·healthy 대기 약 42초 + 워밍업 + 5×24k 3회 + 단일 3회) + phase2 1회. 직전 라운드 층 2 전체가 12분 38초였고(`docs/perf-baseline-2026-11-30.md:7`), 그 블록은 여러 조건을 포함했다. 조건당 10~15분으로 잡아 **총 20~30분**. 실측 아님.

**무효 조건(하나라도 걸리면 결과 폐기)**

1. sm_120 에서 fp8 KV 커널이 동작하지 않아 기동이 실패한다 → 실험 무효(현재 **미확인**, `capacity.md:252`). 이 경우 "fp8 불가"로 기록하고 끝낸다.
2. 측정 중 데스크톱·브라우저가 VRAM 을 점유해 free 값이 흔들린다(`gates.md:91` 의 예약분 문제와 구분 불가).
3. 워밍업 없이 측정했거나, 엔진 재시작으로 prefix 캐시를 비우지 않아 라운드 간 캐시 상태가 다르다(`docs/perf-baseline-2026-11-30.md:65`).
4. **품질 주장**: 이 실험으로 "fp8 KV 품질 저하 없음"을 주장하면 무효. 품질 하네스가 없어 측정 불가다.

---

## E2 — n-gram 추측 디코딩 끔 → 켬 (속도 축)

**가설**: 프롬프트 조회 기반 추측 디코딩은 draft 모델을 쓰지 않아 VRAM 추가가 0 이므로(`techniques.md:69`), G5 를 악화시키지 않고 300토큰 턴 시간을 줄인다.

**단일변수**: 추측 디코딩 설정 하나(끔 ↔ n-gram). 다른 플래그·모델·컨텍스트는 E1 고정 조건과 동일.

**0단계(선행 확인, 필수)**: 이 이미지에 n-gram 인자가 존재하는지 먼저 확인한다. 인자명은 **미확인**이다(`techniques.md:135`).

```
docker run --rm vllm/vllm-openai:v0.11.0 --help | findstr /i "spec"
```

존재하지 않으면 **실험 무효**로 종료하고 그 사실을 기록한다. 이름을 추측해 넣지 않는다(`infra/README.md` 2단계 규칙).

**측정 하네스 경로(실제 존재 확인)**

- `infra/scripts/measure_5stream.py` — 300토큰 턴 시간은 스트림별 `tokens ÷ tok/s` 로 계산한다. 스크립트가 스트림별 `tokens` 와 `tok/s` 를 출력하고(`measure_5stream.py:359-370`), 요약 JSON 에 `tok_per_s_total`·`itl_ms_p95` 를 남긴다(`measure_5stream.py:335-346`).
- 계산식: `턴 완료 시간(ms) = tokens ÷ tok_per_s × 1000`. 이는 end-to-end 정의(`measure_5stream.py:11-13`)와 같다.

**실행 명령**:

```
python scripts\measure_5stream.py --streams 1 --prompt-tokens 2000 --max-tokens 300
python scripts\measure_5stream.py --streams 5 --prompt-tokens 24000 --max-tokens 256
```

첫 줄이 목표4(300토큰 턴) 측정, 둘째 줄이 G3·G2 회귀 확인이다. 각 3회 반복.

**사전등록 임계값**(변경 금지)

| 지표 | 임계 | 출처 |
|---|---|---|
| 목표4 300토큰 턴 | ≤ 8000 ms | `README.md` 목표 4 |
| G3 ITL p95 | ≤ 50 ms | `gates.md:11` |
| G2 5동시 성공 | 5/5 | `gates.md:10` |
| G5 VRAM free | ≥ 1024 MiB (악화 없어야 함) | `gates.md:13` |
| 출력 동일성 | 켬/끔 조건의 출력 토큰 수와 텍스트가 동일 | 이 실험의 사전등록 조건 |

**판정 규칙(사전등록)**: ① 출력이 동일하고, ② 300토큰 턴이 8000 ms 이하이며, ③ G3·G2·G5 가 유지되면 **채택**. ②만 개선되고 ③이 깨지면 **기각**. 출력이 다르면 **무효**(품질 비교 불가).

**소요 시간(추정)**: 조건 2개 × (재시작·워밍업 + 3회 반복 2종) ≈ 조건당 8~12분 → **총 15~25분**. 실측 아님.

**무효 조건**

1. 0단계에서 n-gram 인자가 없다 → 실험 무효(`techniques.md:135`).
2. 출력 텍스트가 조건 간 다르다 → 무효(출력 불변 전제가 깨짐).
3. ITL 악화로 G3 가 FAIL 인데도 "빠르다"고 결론 → 판정 규칙 위반으로 무효.
4. 추측 디코딩과 구조화 출력(JSON 스키마)을 동시에 켠다 → 다른 변수가 섞인다. `reuse-audit.md:49` 가 이 조합을 기각으로 기록했다.

---

## E3 — chunked prefill 기본 → 명시 끔 (지연 상충 축)

**가설**: 24k 콜드 TTFT 가 5830.36 ms 로 매우 크므로(`docs/perf-baseline-2026-11-30.md:65`), prefill 을 쪼개 decode 와 섞으면 첫 토큰 지연이 줄어든다. 대신 ITL 이 늘 수 있다(`techniques.md:83`).

**단일변수**: chunked prefill 설정 하나(이미지 기본 ↔ 명시 끔). 나머지는 E1 고정 조건과 동일.

**0단계(선행 확인, 필수)**: 인자 존재 여부가 **미확인**이다(`techniques.md:136`).

```
docker run --rm vllm/vllm-openai:v0.11.0 --help | findstr /i "chunked"
```

없으면 실험 무효로 종료한다.

**측정 하네스 경로(실제 존재 확인)**

- `infra/scripts/measure_5stream.py` — 24k 프롬프트 TTFT p95.
- `infra/scripts/phase2_check.py` — G1 회귀(설정 변경이 수용 검사를 깨지 않는지).
- 캐시 상태 통제: 각 라운드 전 `docker compose restart vllm` 으로 prefix 캐시를 비운다(`infra/README.md` 6단계 규칙, `docs/perf-baseline-2026-11-30.md:65`).

**실행 명령**:

```
python scripts\measure_5stream.py --streams 5 --prompt-tokens 24000 --max-tokens 256
python scripts\phase2_check.py
nvidia-smi --query-gpu=memory.free --format=csv
```

**사전등록 임계값과 판단 기준**

| 지표 | 기준 | 성격 |
|---|---|---|
| 24k TTFT p95 | 기준선 5830.36 ms 대비 **30% 이상 감소** | 이 실험의 사전등록 판단 기준(게이트 아님) |
| G3 ITL p95 | ≤ 50 ms 유지 | 게이트(`gates.md:11`) |
| G2 5동시 성공 | 5/5 | 게이트(`gates.md:10`) |
| G1 phase2 | exit 0, pass 10, fail 0 | 게이트(`gates.md:9`) |
| G5 VRAM free | ≥ 1024 MiB 유지 | 게이트(`gates.md:13`) |

30% 는 **게이트가 아니라 이 실험의 채택 문턱**이다. 게이트 임계(50 ms·1024 MiB·800 ms)는 건드리지 않는다.

**판정 규칙(사전등록)**: ① TTFT p95 가 30% 이상 줄고, ② G3·G2·G1·G5 가 모두 유지되면 **채택**. ①은 달성했으나 ② 중 하나라도 FAIL 이면 **기각**(ITL 을 잃는 교환은 5동시 목표와 충돌). ① 미달이면 **기각**.

**소요 시간(추정)**: 조건 2개 × 3라운드 × (재시작 42초 + healthy 대기 + 워밍업 + 24k 5스트림 1회 + phase2 1회) ≈ 조건당 13~18분 → **총 25~35분**. 실측 아님. 재시작 대기 42초는 `docs/perf-baseline-2026-11-30.md:41` 인용.

**무효 조건**

1. chunked prefill 인자가 없다 → 무효(`techniques.md:136`).
2. 라운드 간 캐시 상태가 다르다(재시작 없이 연속 측정) → 무효. 콜드/웜 차이가 12배다(`docs/perf-baseline-2026-11-30.md:65`).
3. TTFT 만 재고 ITL 을 재지 않는다 → G3 판정 불가로 무효.
4. 이 실험으로 품질을 논한다 → 무효(하네스 없음).

---

## 2. 실험 간 의존과 순서

| 순서 | 이유 |
|---|---|
| 1. E1 | G5 가 현재 FAIL 이라(`gates.md:13`) 다른 실험의 "G5 유지" 판정 기준선이 흔들린다. E1 로 fp8 이 가능한지 먼저 확정한다 |
| 2. E2 | E1 이 G5 를 회복하면 E2 의 "G5 악화 없음" 판정이 의미를 갖는다. E1 이 실패하면 E2 는 bf16 기준으로 판정 |
| 3. E3 | E2 와 같은 스크립트·같은 조건을 쓰므로 E2 결과를 기준선으로 재사용할 수 있다 |

E1 과 E2 는 서로 다른 변수지만 **둘 다 엔진 재시작을 요구**하므로 동시에 돌릴 수 없다(단일 GPU).

---

## 3. 이 라운드에서 하지 않은 것

- 측정 실행: **없음**. 위 명령은 설계이며 실행하지 않았다.
- 품질 측정: **없음**. 하네스 미구축(`docs/perf-baseline-2026-11-30.md:45`).
- 학습·LoRA: **없음**. 금지 규칙 준수.
- `infra/.env` 값·API 키 열람·출력: **없음**.

---

## 4. 미확인 목록

| 항목 | 상태 | 확인 방법 |
|---|---|---|
| sm_120 에서 fp8 KV 커널 동작 | 미확인 | E1 기동 로그 |
| `v0.11.0` 이미지의 n-gram 추측 인자명 | 미확인 | E2 0단계 `--help` |
| `v0.11.0` 이미지의 chunked prefill 인자명 | 미확인 | E3 0단계 `--help` |
| 4bit 양자화 후 품질 | 미확인 | 품질 하네스 구축 후(Q1) |
| fp8 KV 의 품질 손실 폭 | 미확인 | 품질 하네스 + 32k/64k 조건(Q2) |
| G5 FAIL 의 원인(예약분 vs 누수) | 미확인 | 유휴 `kv_cache_usage_perc` + 엔진 정지 후 free 비교(`gates.md:91`) |

---

## 정정 이력

| 날짜 | 내용 | 근거 |
|---|---|---|
| 2026-11-30 | 최초 작성 — 실험 3개(E1 fp8 KV / E2 n-gram / E3 chunked prefill), 사전등록 임계·하네스 경로·소요 추정·무효 조건, 본문 sha256 동결 | task a3 (run_inst_af82cb368efc40538611_37) |
