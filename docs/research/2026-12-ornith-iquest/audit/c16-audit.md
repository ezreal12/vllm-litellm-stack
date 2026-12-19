# C16 감사 — 모순 5건과 수정 문구

- 작성: 2026-12-04 (KST), task w1 (wave 1, profile write), run `run_inst_af82cb368efc40538611_66`
- 목적: C16(`출처/원자료/상충 0`) FAIL 원인을 raw·문서 대조로 확정하고, **본문을 고치지 않은 채** 수정 목록만 남긴다.
- 방법: `README.md`, `decision/decision.md`, `engines/alternatives/native-sglang.md`, `engines/alternatives/native-quant-kernels.md`, `models/ornith/native-ornith-arch.md`, `models/ornith/native-ornith-runtime.md`, `models/iquest/native-iquest-runtime.md`, `experiments/raw/*`를 이 턴에 직접 읽고 대조.
- 표기: `[파일:줄]`=이 턴에 읽은 파일. `계산`=산술. 값은 모두 원문에서 그대로 인용했다.
- 범위: 이 파일은 감사 기록이며, 아래 "수정 문구"는 **적용하지 않았다**. 대상 파일은 이 task의 쓰기 범위 밖이다.

## 0. 결론

C16이 PARTIAL인 직접 원인은 **문서가 서로 다른 값(또는 이미 바뀐 raw 파일)을 인용하면서 그 차이를 표기하지 않은 것**이다. raw 파일 수·compose 값·Ornith KV/weights·예산 기준 5건 모두 "한 문서는 A, 다른 문서는 B"로 갈린다. 5건 중 2건(K1/K2)은 README가 **현재 raw compose와 다른 옛 값을 서술**한 것이고, 2건(Ornith KV 64 KiB, weights 4.42 GiB)은 **SGLang/양자화 문서가 arch 정본과 다른 가정을 쓴 것**, 1건(예산 14.33 vs 14.65)은 **여러 문서가 같은 14.72 GiB 판정에 서로 다른 분모를 쓴 것**이다.

| # | 모순 | 성격 | 판정 |
|---|---|---|---|
| 1 | raw 파일 수 2 vs 4 | README가 raw 실제와 불일치 | **문서 오류(README)** |
| 2 | compose `hermes`/`0.0.0.0` vs `qwen3_xml`/`127.0.0.1` | README K1/K2가 옛 compose 서술 | **문서 오류(README)** |
| 3 | Ornith KV 32 KiB vs 64 KiB | SGLang/quant가 32층·head_dim 128 가정 | **문서 오류(SGLang/quant)** |
| 4 | Ornith 4-bit 7.22 vs 4.42 GiB | 전제(임베딩 bf16 유지 vs 전량 4-bit)가 다름 | **표기 누락(양쪽)** |
| 5 | 예산 14.33 vs 14.65 GiB | util 0.90 예산 vs idle free를 혼용 | **표기 불일치(여러 문서)** |

---

## 1. raw 파일 수 — README는 2개, 실제는 4개

- **모순 위치**: `README.md:31` — "`experiments/raw/` … `compose-exp-ornith.yml`, `restore-vllm.log`만 존재. metrics 없음".
- **실제 값**: 이 턴 `dir`/`read`로 확인한 `experiments/raw/` 파일은 **4개**다.
  - `compose-exp-ornith.yml` (1,420 B)
  - `compose-up-ornith.log` (315 B) — `docker compose ... up` recreate/start 로그
  - `health-poll-ornith.log` (2,710 B) — `t=4s … t=288s state=running health=starting` 288초 폴링
  - `restore-vllm.log` (63 B)
  - "metrics 없음" 자체는 참이다(`metrics.json`/`vllm.log`/`nvidia-smi.csv` 부재). 틀린 것은 **파일 개수**다.
- **수정 문구** (README.md:31 상태 칸):
  > `experiments/raw/`에 `compose-exp-ornith.yml`, `compose-up-ornith.log`, `health-poll-ornith.log`, `restore-vllm.log` **4개**가 존재한다. 다만 `metrics.json`/`vllm.log`/`nvidia-smi.csv`는 없어 **원자료 미완료**다. `health-poll-ornith.log`는 288초까지 `health=starting`만 기록해 healthy 미도달을 보여준다.

## 2. K1/K2 — README는 `hermes`/`0.0.0.0`, 실제 compose는 `qwen3_xml`/`127.0.0.1`

- **모순 위치**:
  - `README.md:92` (K1) — "실험 compose가 Ornith에 `--tool-call-parser hermes`를 쓴다 … 실험 전 `qwen3_xml`로 교체해야 한다" (근거로 `compose-exp-ornith.yml:28-30` 인용).
  - `README.md:93` (K2) — "같은 compose가 포트를 `"18001:8000"`(모든 인터페이스)으로 publish한다 … `127.0.0.1:18001:8000`으로 고쳐야 한다" (근거로 `compose-exp-ornith.yml:8-9` 인용).
  - `README.md:110` — "K1/K2를 고친 실험 compose로 … 측정한다" (아직 안 고쳤다는 전제).
  - `README.md:55` (C16 행) — "K1/K2는 w7 범위 밖 OPEN".
- **실제 값** (`experiments/raw/compose-exp-ornith.yml`, 이 턴 read):
  - `:28-29` = `--tool-call-parser` / **`qwen3_xml`** (hermes 아님).
  - `:9` = **`"127.0.0.1:18001:8000"`** (모든 인터페이스 아님).
  - `:24-25` = `--host` / `0.0.0.0` — 이는 **컨테이너 내부 vLLM 바인드**이고, 호스트 publish는 `:9`에서 localhost로 제한돼 있다. K2가 지적한 "모든 인터페이스 publish"는 현재 파일에 해당하지 않는다.
- **판정**: K1/K2는 **이미 해소된 상태**다. README가 raw 파일의 옛 버전(또는 계획값)을 서술해 현재 파일과 어긋난다. 추가로 compose `:30-31`의 `--quantization` / `fp8`은 4-bit 실험 취지와 다르므로(감사 부수 사항) 실험자가 확인해야 하나, K1/K2 5건 범위 밖이라 여기서는 기록만 한다.
- **수정 문구** (README §5):
  > K1 **해소**: 현재 `compose-exp-ornith.yml:28-29`는 `--tool-call-parser qwen3_xml`이다(공식 vLLM 레시피와 일치).
  > K2 **해소**: 현재 `compose-exp-ornith.yml:9`는 `"127.0.0.1:18001:8000"`으로 localhost 전용이다. `:24-25`의 `--host 0.0.0.0`은 컨테이너 내부 바인드일 뿐 호스트 노출이 아니다.
  > (README.md:110의 "K1/K2를 고친 실험 compose로" 문구는 "현재 compose는 K1/K2를 충족한다"로 교체.)

## 3. Ornith KV — 32 KiB가 정본, 64 KiB는 잘못된 가정

- **모순 위치**:
  - **64 KiB 쪽(오류)**: `engines/alternatives/native-sglang.md:111` — "Ornith-9B (full-attn 상한) | 64 KiB | 4.6875 GiB"; `native-sglang.md:117` — "Qwen3.5-9B 구조(32층, 4 KV heads, head_dim 128)를 가정하면 … 2×32×4×128×2 = 65,536 B = 64 KiB/token". `engines/alternatives/native-quant-kernels.md:75` — "Ornith-9B (full-attn 상한) | 64 KiB | 4.6875 GiB | … | Qwen3.5-9B 32층·4KV 가정".
  - **32 KiB 쪽(정본)**: `models/ornith/native-ornith-arch.md:22` — "KV/token (full만) | **32,768 B = 32 KiB** | 계산: 2×8×4×256×2"; `:125-127` — `2 × 8 × 4 × 256 × 2 = 32,768 B = 32 KiB/token`. `README.md:18,41,74`, `decision/decision.md:56`, `models/ornith/native-ornith-runtime.md:53` 모두 32 KiB.
- **실제 값**: `native-ornith-arch.md`가 인용한 `config.json` 기준 — `num_hidden_layers:32`, `full_attention_interval:4`(→ full attention **8층**), `num_key_value_heads:4`, `head_dim:**256**`. 따라서 `2×8×4×256×2 = 32,768 B = 32 KiB/token`(계산 확인). 5×15K(76,800 tok) full KV = 76,800 × 32,768 = 2,516,582,400 B = **2.3438 GiB**(state 포함 시 2.5836 GiB, `arch:161-171`).
  - SGLang/quant의 64 KiB는 **full 층수를 32, head_dim을 128로 잡은** 가정 오류다. 실제(8층·256)와 곱이 2배 차이 난다: `2×32×4×128×2 = 65,536`(틀림) vs `2×8×4×256×2 = 32,768`(맞음).
- **수정 문구**:
  - `native-sglang.md:111` → "Ornith-9B (full-attn 상한) | **32 KiB** | **2.3438 GiB** | 4.42~7.22 GiB | …"
  - `native-sglang.md:117` → "Qwen3.5-9B `config.json`은 full attention 8층·4 KV heads·head_dim 256이므로 full-attn 상한은 `2×8×4×256×2 = 32,768 B = 32 KiB/token`이다(`native-ornith-arch.md:22,125-127`). 실제 hybrid KV는 이보다 작아 기동 로그로만 확정된다."
  - `native-quant-kernels.md:75` → "Ornith-9B (full-attn 상한) | **32 KiB** | **2.3438 GiB** | 16 KiB | 1.1719 GiB | full 8층·4KV·head_dim 256 가정(`arch:22`)".

## 4. Ornith 4-bit weights — 7.22 vs 4.42 GiB는 전제가 다름

- **모순 위치**:
  - **7.22 쪽**: `README.md:18,74`("4-bit 7.22 GiB"), `decision/decision.md:58`("7.22GiB (범위 4.38–8.0)"), `models/ornith/native-ornith-runtime.md:52`("7.22 GiB (범위 4.38–8.0)") — 모두 `arch:177-207` 인용.
  - **4.42 쪽**: `native-sglang.md:111,112`("4.42 GiB"), `native-sglang.md:118`("카드의 ≈19 GB bf16을 4로 나눈 명목값 4.42 GiB"), `native-quant-kernels.md:85`("4.42 GiB").
- **실제 값** (`models/ornith/native-ornith-arch.md` §4.2):
  - `:195` — "합계 = **7.223 GiB**": 임베딩+lm_head를 **bf16 유지**(2×248,320×4,096×2 = 3.789 GiB) + 나머지 4-bit(3.434 GiB). **weight-only 4-bit의 현실적 값**.
  - `:198` — "모든 파라미터를 4-bit로 보면 9,409,860,560 × 0.5 = **4.382 GiB**까지 내려간다". **전량 4-bit 하한**.
  - `native-sglang.md:118`의 4.42 GiB는 "≈19 GB(17.53 GiB) ÷ 4 = 4.38~4.42"로, 위 **전량 4-bit 하한**과 같은 계열이다.
  - 두 값 모두 실제 산술이지만 **전제가 다르다**. 문서들이 같은 모델을 7.22와 4.42로 섞어 쓰면서 어느 전제인지 표기하지 않은 것이 모순이다.
- **수정 문구**: 값은 "현실치 7.22 GiB(임베딩 bf16 유지), 전량 4-bit 하한 4.38 GiB"로 **한 쌍**으로만 표기한다.
  - `native-sglang.md:118` → "4-bit 명목은 **4.38 GiB(전량 4-bit 하한)** 이나, 임베딩·lm_head를 bf16으로 두는 현실적 스킴은 **7.22 GiB**다(`arch:195-199`). 적재 판정은 보수적으로 7.22 GiB를 쓴다."
  - `native-quant-kernels.md:85` → "4-bit(명목) **7.22 GiB**(임베딩 bf16 유지; 전량 4-bit 하한 4.38 GiB)". 표 머리글은 "4-bit(현실치)"로 바꾸고 4.38을 각주로 둔다.

## 5. 예산 14.33 vs 14.65 GiB — 서로 다른 두 값의 혼용

- **모순 위치**:
  - **둘을 구분해 쓰는 곳(정본)**: `README.md:65-66` — "util 0.90 (실측 총량) 0.90×16,311MiB = 14,680MiB = **14.33GiB**" / "idle free 15,004MiB = **14.65GiB**". `README.md:76`, `decision/decision.md:33-34,95,101` — "14.72 > idle free 14.65, > util 0.90 14.33"처럼 **둘 다** 명시.
  - **14.65를 '가용 상한/예산'으로 쓰는 곳(불일치)**: `native-sglang.md:104` — "가용 상한은 `memory.free` 15,004 MiB = 14.65 GiB를 쓰고"; `native-sglang.md:110` — "14.72 > 14.65, 런타임 몫 0"; `native-quant-kernels.md:90` — "가용 14.65 GiB를 이미 넘는다"; `native-quant-kernels.md:168` — "14.72 GiB > 14.65".
  - **분모가 또 다른 곳**: `native-iquest-runtime.md:130,136`은 `16,311 MiB` 총량을 분모로 `16,311 − 15,076 = 1,235 MiB`(런타임 몫)로 판정.
- **실제 값**(계산 확인):
  - `0.90 × 16,311 MiB = 14,679.9 MiB = 14.33 GiB` — vLLM util 0.90이 실제로 잡는 **운용 예산**.
  - `15,004 MiB = 14.65 GiB` — **부하 전 물리적 idle free**.
  - 둘은 같은 것이 아니다. README §3가 "서로 다른 값이므로 섞지 않는다"고 못 박았는데도, SGLang/quant 문서는 14.65를 "가용 상한/예산"으로 표기해 util 0.90 예산(14.33)과 혼용한다.
  - 다만 IQuest-14B 5×15K = 14.72 GiB는 **14.33과 14.65 둘 다 초과**하므로 결론(불가)은 바뀌지 않는다. 문제는 **판정 기준 수치의 불일치**다.
- **수정 문구**:
  - `native-sglang.md:104` → "가용 상한은 **util 0.90 예산 14.33 GiB**(0.90×16,311 MiB)이고, 부하 전 idle free는 14.65 GiB(15,004 MiB)다. 두 값은 다르므로 섞지 않는다."
  - `native-sglang.md:110`, `native-quant-kernels.md:90,168` → "14.72 GiB > util 0.90 예산 14.33 GiB(및 idle free 14.65 GiB)".

---

## 6. 수정 대상 요약 (본문 미수정, 적용은 별도 task)

| # | 파일:줄 | 현재 | 수정 |
|---|---|---|---|
| 1 | `README.md:31` | raw 2개만 존재 | 4개(compose-up/health-poll 포함)로 정정 |
| 2 | `README.md:92,93,110,55` | K1 `hermes`, K2 `0.0.0.0` OPEN | K1/K2 **해소**(현재 compose=`qwen3_xml`/`127.0.0.1`) |
| 3a | `native-sglang.md:111,117` | KV 64 KiB / 4.6875 GiB | 32 KiB / 2.3438 GiB |
| 3b | `native-quant-kernels.md:75` | KV 64 KiB | 32 KiB |
| 4a | `native-sglang.md:111,112,118` | weights 4.42 GiB | 7.22 GiB(현실치) + 4.38(하한) 병기 |
| 4b | `native-quant-kernels.md:85` | weights 4.42 GiB | 7.22 GiB + 4.38 하한 병기 |
| 5a | `native-sglang.md:104,110` | 14.65를 가용 상한 | 14.33(util 0.90)와 14.65(idle free) 구분 |
| 5b | `native-quant-kernels.md:90,168` | 14.65 기준 | 14.33/14.65 병기 |

## 7. 감사 한계

- GPU 실험 metrics(`metrics.json`/`vllm.log`/`nvidia-smi.csv`)는 이 턴에도 **없다**. 따라서 위 수치는 전부 문서·계산 대조이며 실측이 아니다. C12/C13/C14 판정은 이 감사로 바뀌지 않는다.
- raw compose의 `--quantization fp8`(`compose-exp-ornith.yml:30-31`)은 4-bit 실험 전제와 어긋나 보이나, 5건 모순 범위 밖이라 목록에는 넣지 않고 §2에 부수 기록만 남겼다.
- 이 감사는 문서 본문을 수정하지 않았다. 위 "수정 문구"는 후속 write task가 적용할 초안이다.
