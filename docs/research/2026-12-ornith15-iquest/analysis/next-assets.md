# next-assets: G09-G11 자산 가용성 감사

- 작성: 2026-12-08 (KST), [task w4] wave 1, run `run_inst_af82cb368efc40538611_72`
- 성격: 분석·문서 작업만 한다. 다운로드·docker 실행·모델 로드 없음(로컬 검색만).
- 입력: `docs/JOURNAL.md` §13.4·§13.9, `experiments/g09-ornith-gguf|g10-ornith-nvfp4|g11-ornith-dflash/{metrics/blocked.json,raw/blocked-evidence.txt,summary.md}`.

## 1. 검색 루트 (로컬만)

| # | 루트 | 이번 Run 검색 방법 | 결과 |
|---|---|---|---|
| R1 | HF 캐시 `C:\Users\<user>\.cache\huggingface\hub` | `dir /b` + `dir /s /b` 를 `findstr /i "gguf nvfp4 dflash draft ornith"` 로 필터(this turn) | 매치 0건. 캐시에는 `models--answerdotai--ModernBERT-base`, `models--chopratejas--kompress-v2-base`, `models--convaiinnovations--laya`, `models--microsoft--mdeberta-v3-base`, `models--roberta-large`, `models--sentence-transformers--paraphrase-multilingual-MiniLM-L12-v2` 만 있다. Ornith 계열 없음. |
| R2 | Docker 볼륨 `orn15-models` → 컨테이너 `/orn`, `exp-iquest_exp-models` → `/iquest`, `ornith` 볼륨 → `/ornith` | 이번 Run에서는 docker 명령이 가드로 거부됨(`Verifier-Engine guard: bash refused: ... forbidden command pattern "*docker *"`). 기존 w4b probe 기록을 인용만 한다. | 아래 §2의 probe-assets/probe-files/probe-vols 결과. GGUF·NVFP4·DFlash 0건. |
| R3 | workspace `C:\Users\<user>\Desktop\work\<workspace>` | `dir /s /b /a-d` 를 `findstr /i "gguf nvfp4 dflash"`·`"draft ornith"` 로 필터(this turn) | 가중치 파일 0건. 매치는 전부 문서/상태 파일이다: `experiments/g09|g10|g11-*/**`(이 감사 대상 기록), `docs/research/2026-12-bottleneck/sources/{external/hardware/nvfp4-blog.md,models/S10-nvfp4-nvidia.md}`, `.opencode/state/agentic-r5/h4/sources/hf_7b_gguf*.{json,md}`. `hf_7b_gguf.json` 은 Ornith 자산이 아니다(`grep ornith` → 매치 없음). |

R2의 호스트 원본 경로는 `experiments/g01-ornith15-baseline/raw/container-inspect.json:187` 의 `"Source": "/var/lib/docker/volumes/orn15-models/_data"`, `experiments/g02-iquest14-baseline/raw/container-inspect.json:183` 의 `"Source": "/var/lib/docker/volumes/exp-iquest_exp-models/_data"` 로 확인된다.

## 2. 감사 표

| G | 자산 | 검색 루트 | FOUND 경로 또는 NOT FOUND | 근거 |
|---|---|---|---|---|
| G09 | Ornith-1.5-9B GGUF Q4_K_M | R1, R2, R3 | **NOT FOUND** | `experiments/g09-ornith-gguf/raw/blocked-evidence.txt:31-45` probe-assets `== GGUF`/`== gguf` 공백, `:52` probe-files `-- gguf --` 공백(`:54-66` Ornith 볼륨은 BF16 safetensors 4샤드+tokenizer/template 뿐), `:73-82` probe-vols에 Ornith 디렉터리만 존재. `experiments/g09-ornith-gguf/metrics/blocked.json:10` `reason: "GGUF asset absent from local volumes; ..."`. R1·R3은 이번 Run 매치 0건. |
| G10 | Ornith NVFP4 (modelopt) | R1, R2, R3 | **NOT FOUND** | `experiments/g10-ornith-nvfp4/raw/blocked-evidence.txt:31-45` probe-assets `== NVFP4`/`== nvfp4` 공백, `:49-68` probe-files에 NVFP4/양자화 변형 없음(BF16 4샤드만), `:73-82` 볼륨 목록에 NVFP4 디렉터리 없음. `experiments/g10-ornith-nvfp4/metrics/blocked.json:10` `reason: "NVFP4 checkpoint absent from local volumes; ... local v0.19.1 modelopt support unverified"`. R1·R3은 이번 Run 매치 0건. |
| G11 | Ornith DFlash draft (speculative) | R1, R2, R3 | **NOT FOUND** | `experiments/g11-ornith-dflash/raw/blocked-evidence.txt:31-45` probe-assets `== DFlash`/`== dflash` 공백, `:49-68` probe-files에 draft 디렉터리 없음(BF16 4샤드만), `:73-82` 볼륨 목록에 draft 없음. `experiments/g11-ornith-dflash/metrics/blocked.json:10` `reason: "DFlash draft asset absent from local volumes; ..."`. R1·R3은 이번 Run 매치 0건. |

## 3. vLLM 0.19.1 지원 여부

로컬 문서의 명시 근거가 없으므로 전부 **미확인**이다.

| G | 0.19.1 지원 여부 | 근거 |
|---|---|---|
| G09 (GGUF) | **미확인** | `experiments/g09-ornith-gguf/summary.md:18` "로컬 대안 | v0.19.1 GGUF 로더 지원 여부 **미확인**". 이 Run에는 vLLM 버전 출력을 실행할 수 없었다(docker 가드). |
| G10 (NVFP4/modelopt) | **미확인** | `experiments/g10-ornith-nvfp4/metrics/blocked.json:10` "local v0.19.1 modelopt support unverified"; `experiments/g10-ornith-nvfp4/summary.md:19` "로컬 v0.19.1은 modelopt NVFP4 로딩 경로가 **미확인**". |
| G11 (DFlash) | **미확인** | `experiments/g11-ornith-dflash/summary.md:20` "로컬 0.19.1에서의 DFlash 지원도 미확인". |

## 4. 결론

- G09·G10·G11 세 자산 모두 로컬 볼륨(R2)과 HF 캐시(R1), workspace(R3)에서 **NOT FOUND**다. Ornith 관련 로컬 자산은 `models--ornith-ai--Ornith-1.5-9B`(BF16 safetensors 4샤드)와 `Ornith-1.0-9B`(BF16)뿐이다(`experiments/g09-ornith-gguf/raw/blocked-evidence.txt:38-44,54-66`).
- 따라서 세 실험은 자산을 **오프라인으로 확보**(대화형 다운로드 또는 다른 PC에서 `docker save`/`load`, `docs/JOURNAL.md` §13.9 line 1050)한 뒤 bring-up gate를 재개한다. 0.19.1 지원 여부는 자산 확보 후 `vllm serve --help`/버전 출력으로 먼저 확인한다(§3, 전부 미확인).
- 이번 Run에서 다운로드·docker 실행은 하지 않았다. 측정 수치는 만들지 않았다(측정 0회: `experiments/g09-ornith-gguf/metrics/blocked.json:9`, `g10…:9`, `g11…:9` `measured_reps: 0`).
