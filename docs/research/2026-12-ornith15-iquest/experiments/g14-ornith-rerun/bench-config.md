# G14 Ornith `b4096` / util 0.85 3-rep 재실행 설정

- task `w2` (wave 1, profile write), run `run_inst_af82cb368efc40538611_78`
- 작성: 2026-12-09 KST
- 목적: G12 16 cell 중 유일한 D01 PASS 셀(Ornith `b4096` / util 0.85, warm)을 **새 run G14**로 3-rep 재현한다. G12를 재실행하지 않는다.
- 이 문서는 **설정 기록**이다. 아래 명령은 기록만 하며, 이 Task는 실행하지 않는다(추론·Docker·다운로드·git 조작 없음).

## 1. 입력 근거

| 입력 | 경로 | 이 문서가 쓰는 값 |
|---|---|---|
| G12 raw stdout | `experiments/g12-batch-util/raw/bench-g12-ornith-b4096-u085.stdout.txt` | `prefix: target=15340 recorded=15340` |
| G12 요약 §1 | `experiments/g12-batch-util/summary.md` §1 | ornith b4096 u0.85 warm = 유일 D01 PASS (TTFT p95 1,383.2 ms, free 2,130 MiB, output p95 1,023.0) |
| 하네스 명세 | `bench-spec.md` | 하네스 플래그·지표 정의·D01 6축·파일 스키마·검증 V1–V10 |
| 실행 런북 | `runbook.md` | 워밍업 1회(집계 제외), rep 사이 60 s, A안 전이 |
| G12 metrics JSON | `experiments/g12-batch-util/metrics/g12-ornith-b4096-u085.json:6` | `command` 필드 원문(§3.1) |

## 2. 서버 구성 (G12와 동일, 바꾸지 않음)

G12 `summary.md` §1 기준.

| 항목 | 값 | 근거 |
|---|---|---|
| 모델 | `ornith-ai/Ornith-1.5-9B` (`--quantization bitsandbytes`, NF4) | summary §1 |
| served-model-name | `ornith15` | G12 command |
| 포트 | `127.0.0.1:18011` | summary §1 |
| max-model-len | 16,384 | summary §1 |
| max-num-seqs | 5 | summary §1 |
| kv-cache-dtype | fp8 | summary §1 |
| prefix caching | on (`--enable-prefix-caching`) | summary §1 |
| batch | `b4096` (max-num-batched-tokens 4,096) | G12 config 표기 |
| GPU util | `u0.85` (gpu-memory-utilization 0.85) | G12 config 표기 |
| max_tokens | 1,024 | summary §1 |
| tool-call / reasoning parser | `qwen3_xml` / `qwen3` | summary §1 |
| 엔진 이미지 | `vllm/vllm-openai:v0.19.1` | summary §1 |

- `b4096`/`u0.85`의 정확한 vLLM 플래그 문자열은 G12 기동 스냅샷 `experiments/g12-batch-util/raw/compose-g12-ornith-b4096-u085.yml`과 `raw/container-inspect-g12-ornith-b4096-u085.json`을 그대로 따른다(이 문서에서 재작성하지 않는다).
- A안: 프로덕션 `local-llm-vllm` stop → 실험 compose up → `/health` 200 → 측정 → 실험 down → 프로덕션 start → healthy/200/vLLM ≤1 (runbook §1–5).

## 3. 하네스 호출 명령

### 3.1 근거 — G12 metrics JSON `command` 필드 (그대로 인용)

`experiments/g12-batch-util/metrics/g12-ornith-b4096-u085.json:6`의 값(JSON escape `\\` 해제 후):

```bat
C:\Users\<user>\Desktop\work\<workspace>\.opencode\state\ornith15-iquest\bench_5x15k_fix.py --base-url http://127.0.0.1:18011/v1 --vllm-base-url http://127.0.0.1:18011 --model ornith15 --streams 5 --prompt-tokens 15340 --shared-overhead 23 --max-tokens 1024 --reps 2 --prompt-mode shared --cold-mode cold --cold-reset none --label g12-ornith-b4096-u085 --trace --out-dir docs\research\2026-12-ornith15-iquest\experiments\g12-batch-util\metrics
```

### 3.2 G14 3-rep 측정 명령 (위 명령에서 `--reps`·`--label`·`--out-dir`만 변경)

```bat
C:\Users\<user>\Desktop\work\<workspace>\.opencode\state\ornith15-iquest\bench_5x15k_fix.py --base-url http://127.0.0.1:18011/v1 --vllm-base-url http://127.0.0.1:18011 --model ornith15 --streams 5 --prompt-tokens 15340 --shared-overhead 23 --max-tokens 1024 --reps 3 --prompt-mode shared --cold-mode cold --cold-reset none --label g14-ornith-b4096-u085-r3 --trace --out-dir docs\research\2026-12-ornith15-iquest\experiments\g14-ornith-rerun\metrics
```

- 5동시(`--streams 5`), 15,340 프롬프트(`--prompt-tokens 15340 --shared-overhead 23`), `--max-tokens 1024`, 포트 18011.

### 3.3 워밍업 1회 (집계 제외)

```bat
C:\Users\<user>\Desktop\work\<workspace>\.opencode\state\ornith15-iquest\bench_5x15k_fix.py --base-url http://127.0.0.1:18011/v1 --vllm-base-url http://127.0.0.1:18011 --model ornith15 --streams 5 --prompt-tokens 15340 --shared-overhead 23 --max-tokens 1024 --reps 1 --prompt-mode shared --cold-mode cold --cold-reset none --label g14-ornith-b4096-u085-warmup --trace --out-dir docs\research\2026-12-ornith15-iquest\experiments\g14-ornith-rerun\metrics\warmup
```

- 워밍업은 별도 out-dir(`metrics\warmup`)에 기록해 `nvidia-smi.csv`가 본 측정과 섞이지 않게 하고, 3-rep 집계에 포함하지 않는다.
- `--cold-reset none`이므로 cold/warm 라벨은 컨테이너 재시작이 아니라 하네스 라벨이다(bench-spec §3).

### 3.4 간격 (60 s)

| 구간 | 대기 |
|---|---|
| 워밍업 → rep 0 | 60 s |
| rep 0 → rep 1 | 60 s |
| rep 1 → rep 2 | 60 s |

- Windows: `timeout /t 60 /nobreak`
- `--reps 3` 한 호출로 돌릴 때 rep 사이 60 s는 하네스/래퍼가 보장해야 한다. 하네스가 rep 간 대기를 넣지 않으면 rep별 `--reps 1` 호출로 나누고(라벨 `g14-ornith-b4096-u085-r3-rep0/1/2`) 각 호출 사이에 `timeout /t 60 /nobreak`를 둔다.

## 4. 출력 경로

- prefix/label: `g14-ornith-b4096-u085-r3`
- metrics: `docs\research\2026-12-ornith15-iquest\experiments\g14-ornith-rerun\metrics\`
  - `g14-ornith-b4096-u085-r3.json`
  - `g14-ornith-b4096-u085-r3-requests.csv`
  - `g14-ornith-b4096-u085-r3-summary.csv`
  - `g14-ornith-b4096-u085-r3-stream.jsonl`
  - `nvidia-smi.csv`
  - 워밍업: `metrics\warmup\g14-ornith-b4096-u085-warmup.json` (집계 제외)
- raw: `docs\research\2026-12-ornith15-iquest\experiments\g14-ornith-rerun\raw\`
  - `bench-g14-ornith-b4096-u085-r3.stdout.txt`, `bench-g14-ornith-b4096-u085-r3.stderr.txt`
  - `vllm-g14-ornith-b4096-u085-r3.log`
  - `compose-g14-ornith-b4096-u085-r3.yml`
  - `container-inspect-g14-ornith-b4096-u085-r3.json`
  - `nvidia-smi-pre-g14-ornith-b4096-u085-r3.csv`, `nvidia-smi-up-...csv`, `nvidia-smi-post-...csv`

## 5. D01 6축과 판정

bench-spec §6의 임계값. 하네스가 rep마다 `d01.checks`를 계산하고 summary CSV의 `d01_overall`에 기록한다.

| check | 값 | 기준 | PASS 조건 |
|---|---|---:|---|
| concurrency | `streams` | 5 | `>= 5` |
| prompt_tokens | `prompt_tokens_p50` | 15,360 | `>= 14,592` (95%) |
| output_tokens | `output_tokens_p95` | 1,024 | `>= 972` (95%) |
| success | `success_rate` | 1.0 | `>= 0.999` |
| ttft_p95 | `ttft_ms_p95` | 25,000 ms | `<= 25,000` |
| free_mib | `vram_free_min_mib` | 1,024 MiB | `>= 1,024` |

`d01.overall = 모든 check 통과`. 3 valid reps = `success==streams`이고 TTFT 값이 존재하는 rep 수(`aggregate.valid_reps`).

판정은 요약이 아니라 원자료(JSON/CSV/nvidia-smi)로만 한다(bench-spec §7 V1–V10). 판정 명령:

```powershell
$p = "docs\research\2026-12-ornith15-iquest\experiments\g14-ornith-rerun\metrics\g14-ornith-b4096-u085-r3.json"
$j = Get-Content $p -Raw | ConvertFrom-Json
foreach ($r in $j.runs) {
  [pscustomobject]@{
    rep         = $r.rep
    cold        = $r.cold
    concurrency = ($r.streams -ge 5)
    prompt      = ($r.prompt_tokens_p50 -ge 14592)
    output      = ($r.output_tokens_p95 -ge 972)
    success     = ($r.success_rate -ge 0.999)
    ttft_p95    = ($r.ttft_ms_p95 -le 25000)
    free_mib    = ($r.vram_free_min_mib -ge 1024)
    d01         = $r.d01.overall
  }
}
"aggregate: d01_all_reps_pass=$($j.aggregate.d01_all_reps_pass) valid_reps=$($j.aggregate.valid_reps)"
```

- 임계값은 JSON의 `d01_thresholds`에도 기록된다.
- 원자료 확인: `nvidia-smi.csv` 헤더 11열(V7), `requests.csv` 행수 == `sum(streams)`·`summary.csv` 행수 == `reps`(V6), `script_sha256` 존재(V10), 비밀값 패턴 없음(V9).

## 6. ignore_eos

- **기본: 사용하지 않는다.** G12 command에도 없다(§3.1).
- **승인 A2가 있을 때만 1회** 사용한다. 이때도 라벨을 `g14-ornith-b4096-u085-r3-ignore-eos`로 분리하고 out-dir도 분리해 본 3-rep 집계와 섞지 않는다.
- 하네스의 ignore_eos 옵션 이름은 실행 전 `--help`로 확인한다. 이 문서는 확인하지 않은 플래그 이름을 쓰지 않는다.

## 7. 주의

- G12 16 cell·best 3 reps를 재실행하지 않는다. 이 문서는 G14 새 run만 정의한다.
- 기존 `experiments/**`, `docs/JOURNAL.md`, `README.md`, `infra/**`를 수정하지 않는다.
- 이 문서의 명령은 기록용이다. 이 Task는 실행하지 않는다.
