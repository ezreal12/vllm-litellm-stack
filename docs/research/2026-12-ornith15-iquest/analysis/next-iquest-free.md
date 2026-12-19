# next-iquest-free — IQuest-14B 16GB free 산술 (G02 / G12 best / G13 fast)

- task **w2** (wave 1, profile write), run `run_inst_af82cb368efc40538611_73`, 작성 2026-12-08 KST
- 목적: IQuest-14B(int4) 3개 구성의 `weights + KV + 비가시 overhead + free` 산술을 16,311 MiB GPU 예산에 맞춰 닫고, **free ≥ 1,024 MiB 불가**를 근거로 확정한다.
- 입력만 사용: `analysis/metrics.md`, `docs/JOURNAL.md` §13.3·§13.5, `experiments/g02-iquest14-baseline/raw/vllm-startup.log`, `experiments/g13-iquest-fast-tokenizer/summary.md`. 원자료 JSON 전체 순회·신규 실행·다운로드·Docker·하드웨어 변경 없음.
- 표기: `[raw:경로:행]`=원자료, `[파일:경로]`=요약 문서, `계산`=산술.

## 0. 기준 상수 (한 곳에 고정)

| 상수 | 값 | 근거 |
|---|---:|---|
| GPU 총량 | **16,311 MiB** | `docs/JOURNAL.md` §13.4 "used 14,992/16,311 MiB" |
| weights (IQuest int4) | **8,294 MiB** (8.1 GiB) | `experiments/g02-iquest14-baseline/raw/vllm-startup.log:37` "Model loading took 8.1 GiB memory" |
| KV pool | **4,270 MiB** (4.17 GiB) / **78,048 tok** | `vllm-startup.log:48` "Available KV cache memory: 4.17 GiB", `:50` "GPU KV cache size: 78,048 tokens" |
| 비가시 overhead (모델 상수) | **3,464 MiB** (계산) | G02 측정 free로 역산: 16,311 − 8,294 − 4,270 − 282 = 3,464 |

- **비가시 overhead 정의**: weights·KV로 설명되지 않는 나머지. CUDA graph(로그 `:47` 추정 0.42 GiB, `:64` 실제 0.05 GiB), activation/workspace, torch.compile 버퍼, WDDM 예약, vLLM 런타임. G02 단일 로그로 총액을 역산해 **공통 상수 3,464 MiB**로 적용한다(구성별 분해는 로그에 없음).
- 참고 naive 잔여(overhead 무시) = 16,311 − 8,294 − 4,270 = **3,747 MiB**. 실제 free는 여기서 overhead를 뺀 값이다.

## 1. 3구성 산술 표

계산식: `계산 free = 16,311 − weights 8,294 − KV 4,270 − overhead 3,464 = 282 MiB`. `차이 = 계산 free − 측정 free`.

| 구성 | weights (MiB) | KV (MiB) | 비가시 overhead (MiB) | 계산 free (MiB) | 측정 free (MiB) | 차이 (MiB) |
|---|---:|---:|---:|---:|---:|---:|
| **G02** IQuest int4 / v0.19.1 / shared 15,350 (util 0.87) | 8,294 | 4,270 | 3,464 | 282 | **282** | 0 |
| **G12 best** IQuest b8192 / u0.85 3-rep (util 0.85) | 8,294 | 4,270¹ | 3,464 | 282 | **575** | **−293** |
| **G13 fast** IQuest int4 + `/tok/fast` (util 0.87) | 8,294 | 4,270 | 3,464 | 282 | **237** | **+45** |

- 측정 free 출처: G02=`analysis/metrics.md` §1·§3(rep0 382/rep1 380/rep2 282, min 282; `docs/JOURNAL.md` §13.3 "free min 282 MiB"). G12 best=`analysis/metrics.md` §1 G12b2·§6.2(579/577/575, min 575; `docs/JOURNAL.md` §13.3 "free 575 MiB"). G13=`experiments/g13-iquest-fast-tokenizer/summary.md:40,54`(239/239/237, min 237).
- ¹ G12은 util 0.85라 KV pool이 4.17 GiB와 정확히 같지 않다. 허용 입력에 G12 startup 로그가 없어 **KV=4.17 GiB를 기준값으로 고정**했고, 이 가정이 아래 −293 차이의 주된 원인이다.

## 2. free ≥ 1,024 MiB 불가 (3줄)

1. weights 8,294 + KV 4,270 = **12,564 MiB**가 고정으로 빠지고, 16,311에서 남는 이론 잔여는 3,747 MiB뿐이다.
2. 여기서 CUDA graph·activation·WDDM 등 **비가시 overhead ≈ 3,464 MiB**가 빠져 실제 free는 **282 MiB**(G02)·**575 MiB**(G12 best)·**237 MiB**(G13)로 수렴한다.
3. free 1,024까지 **최소 449 MiB(G12 best 기준), G02 기준 742 MiB 부족**하며, util·batch·tokenizer를 바꿔도 최대 575 MiB < 1,024 — **weights/KV를 줄이지 않는 한 구조적 불가**다.

## 3. 50 MiB 이상 차이 설명

- **G12 best −293 MiB** (측정 575 > 계산 282): util 0.85는 util 0.87보다 vLLM이 예약하는 총량이 작아 KV/workspace가 줄고, 그만큼 GPU 바깥 free가 늘어난다. 표의 KV를 G02 기준 4.17 GiB로 고정한 탓에 계산 free가 과소평가됐다. util 0.85의 실제 KV pool은 78,048 tok보다 작다(허용 입력에 수치 없음). 즉 **overhead가 줄어서가 아니라 예약 KV가 줄어서** free가 커진 것이며, 그래도 1,024에는 449 MiB 미달이다.
- **G13 fast +45 MiB** (측정 237 < 계산 282): 50 MiB 미만이라 실행 간 변동/토크나이저 경로 차이 범위로 본다. fast tokenizer는 GPU 메모리보다 CPU 토크나이즈 경로를 바꾸므로 free를 늘리지 못했고, G02 대비 −45 MiB는 재현 1회 한계다.

## 4. 결론

- IQuest-14B int4는 **G02·G12 best·G13 fast 모두 free ≥ 1,024 MiB 불가**. 최선(G12 best, util 0.85)도 575 MiB로 449 MiB 부족하다.
- free 축을 만족하려면 **weights 또는 KV를 줄이는 모델·양자화·컨텍스트 변경**이 필요하며, batch/util/tokenizer 튜닝만으로는 도달하지 못한다(`docs/JOURNAL.md` §13.5 "IQuest-14B는 16GB에서 free≥1 GiB가 구조적 불가").
