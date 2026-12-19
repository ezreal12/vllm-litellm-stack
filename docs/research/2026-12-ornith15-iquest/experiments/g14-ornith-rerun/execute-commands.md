# g14-ornith-rerun — execute-commands (기록용, 미실행)

- 작성: task `w2` (wave 1, profile write), run `run_inst_af82cb368efc40538611_79`, 2026-12-09 KST
- 지위: **기록 문서.** 이 문서의 명령은 하나도 실행하지 않았다(추론·Docker·다운로드·git 조작 없음).
- 입력: `README.md` §1(단계·gate), `bench-config.md` §3(하네스 호출), `compose-exp.yml`(실험 컨테이너 정의).
- **실행 금지:** A1~A7 사람 승인 전에는 어떤 블록도 실행하지 않는다(`README.md` §2). 모든 코드 블록은 `# DO NOT RUN WITHOUT A1-A7 APPROVAL`로 시작한다.
- 전제: 저장소 루트(`local_llm`)에서 PowerShell로 실행한다. 단계 순서는 `stop → up → health → measure → down → start → verify` 고정이다.
- 중단 조건 9개와 S9 복구 절차는 `README.md` §3을 따른다. 이 문서에는 복구 명령을 중복하지 않는다.

## 공통 변수

```powershell
# DO NOT RUN WITHOUT A1-A7 APPROVAL
# 저장소 루트(local_llm) 기준 상대 경로. 이후 모든 단계가 이 변수를 쓴다.
$EXP_ROOT = "docs\research\2026-12-ornith15-iquest\experiments\g14-ornith-rerun"
```

## S1 — 프로덕션 stop (gate G-stop)

gate: vLLM 실행 컨테이너 **0개**, `used` 12 GiB 이상 감소. 30 s 내 미종료면 `docker kill` **1회만**.

```powershell
# DO NOT RUN WITHOUT A1-A7 APPROVAL
docker inspect local-llm-vllm --format "{{.State.Health.Status}}"
docker stop local-llm-vllm
# gate 확인: vLLM 실행 컨테이너 0개여야 한다.
docker ps --filter ancestor=vllm/vllm-openai:v0.11.0
nvidia-smi --query-gpu=memory.used,memory.free --format=csv
# 30 s 내 종료되지 않았을 때만 1회:
# docker kill local-llm-vllm
```

## S2 — 실험 컨테이너 기동 (gate)

gate: 실험 컨테이너 **1개**, `127.0.0.1:18011` publish, API key 없는 localhost 전용.

```powershell
# DO NOT RUN WITHOUT A1-A7 APPROVAL
docker compose -f "$EXP_ROOT\compose-exp.yml" -p orn15-g14 up -d
docker ps --filter name=orn15-g14
```

## S3 — health / ready (gate G-health)

gate: `/health` **200 ≤600 s**, `/v1/models` 200·id가 `--served-model-name`(`ornith15`)과 일치, 기동 로그에 KV 캐시 줄 존재.

```powershell
# DO NOT RUN WITHOUT A1-A7 APPROVAL
# /health 폴링: 10 s × 60회
for ($i = 0; $i -lt 60; $i++) {
  $code = curl.exe -s -o NUL -w "%{http_code}" http://127.0.0.1:18011/health
  if ($code -eq "200") { "health=200 (attempt $($i + 1))"; break }
  Start-Sleep -Seconds 10
}
curl.exe -s http://127.0.0.1:18011/v1/models
docker logs orn15-g14 2>&1 | Select-String -Pattern "KV cache"
```

## S4 — 3-rep 측정 (gate G-measure)

gate: 5스트림 success **15/15**, D01 6축 평가 기록, raw·config·metrics·nvidia-smi·D01 표 보존.
워밍업 1회는 집계에서 제외하고 `metrics\warmup`에 따로 기록한다.

```powershell
# DO NOT RUN WITHOUT A1-A7 APPROVAL
# 워밍업 1회 (집계 제외) → 60 s → 3-rep 본 측정
.\.opencode\state\ornith15-iquest\bench_5x15k_fix.py --base-url http://127.0.0.1:18011/v1 --vllm-base-url http://127.0.0.1:18011 --model ornith15 --streams 5 --prompt-tokens 15340 --shared-overhead 23 --max-tokens 1024 --reps 1 --prompt-mode shared --cold-mode cold --cold-reset none --label g14-ornith-b4096-u085-warmup --trace --out-dir "$EXP_ROOT\metrics\warmup"
Start-Sleep -Seconds 60
.\.opencode\state\ornith15-iquest\bench_5x15k_fix.py --base-url http://127.0.0.1:18011/v1 --vllm-base-url http://127.0.0.1:18011 --model ornith15 --streams 5 --prompt-tokens 15340 --shared-overhead 23 --max-tokens 1024 --reps 3 --prompt-mode shared --cold-mode cold --cold-reset none --label g14-ornith-b4096-u085-r3 --trace --out-dir "$EXP_ROOT\metrics"
```

- `--reps 3` 한 호출에서 rep 사이 60 s가 보장되지 않으면 rep별 `--reps 1` 호출로 나누고(라벨 `g14-ornith-b4096-u085-r3-rep0/1/2`) 각 호출 사이에 `Start-Sleep -Seconds 60`을 둔다.
- `ignore_eos`는 기본 미사용이다. A2 승인이 있을 때만 1회, 라벨·out-dir을 분리해서 쓴다(`bench-config.md` §6).

### S4 판정 (D01 6축)

```powershell
# DO NOT RUN WITHOUT A1-A7 APPROVAL
$p = "$EXP_ROOT\metrics\g14-ornith-b4096-u085-r3.json"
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

- free 미달은 중단이 아니라 **D01 free FAIL**로 기록한다(`README.md` §1).

## S5 — 실험 down (gate G-down)

gate: 실험 컨테이너 **0개**, `-v` 금지(모델 캐시 유지).

```powershell
# DO NOT RUN WITHOUT A1-A7 APPROVAL
docker compose -f "$EXP_ROOT\compose-exp.yml" -p orn15-g14 down
docker ps -a --filter name=orn15-g14
```

## S6 — 프로덕션 start

gate: `running|healthy` (5 s × 60회 폴링).

```powershell
# DO NOT RUN WITHOUT A1-A7 APPROVAL
docker start local-llm-vllm
for ($i = 0; $i -lt 60; $i++) {
  $st = docker inspect local-llm-vllm --format "{{.State.Status}}|{{if .State.Health}}{{.State.Health.Status}}{{else}}nohealth{{end}}"
  if ($st -eq "running|healthy") { $st; break }
  Start-Sleep -Seconds 5
}
```

## S7 — 최종 확인 (gate G-prod)

gate: **`/health=200`**, vLLM **1개 이하**, `used`가 프로덕션 기준선(약 15.1–15.5 GiB)으로 복귀. 프로덕션 포트는 `127.0.0.1:18000`이다(실험은 18011).

```powershell
# DO NOT RUN WITHOUT A1-A7 APPROVAL
docker inspect local-llm-vllm --format "{{.State.Status}} {{.State.Health.Status}}"
curl.exe -s -o NUL -w "%{http_code}" http://127.0.0.1:18000/health
docker ps
nvidia-smi --query-gpu=memory.used,memory.free --format=csv
```
