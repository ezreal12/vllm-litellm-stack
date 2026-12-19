# run-rep.ps1 - G16 IQuest-14B int4 1-rep measurement (vLLM v0.20.2, b8192, util 0.85)
# warmup 1x (excluded from aggregate) -> 60 s idle -> measured warm rep 1
#
# Deviation (documented): --prompt-tokens 15340 instead of the task's 15350.
# On v0.20.2 the chat template + nonce tail add ~11 tokens to the input, so
# 15350 + 1024 output = 16,385 > max_model_len 16,384 -> HTTP 400
# (VLLMValidationError "at least 15361 input tokens"). 15,340 keeps the D01
# shape (prompt >= 14,592, output 1024) and only changes the prompt by 10.
$ErrorActionPreference = "Stop"
Set-Location "C:\Users\<user>\Desktop\work\<workspace>"

$metrics = "docs\research\2026-12-ornith15-iquest\experiments\g16-iquest-vllm0202\metrics"
New-Item -ItemType Directory -Force -Path $metrics | Out-Null
New-Item -ItemType Directory -Force -Path "$metrics\warmup" | Out-Null

$bench = ".opencode\state\ornith15-iquest\bench_5x15k_fix.py"
$common = @(
  "--base-url", "http://127.0.0.1:18012/v1",
  "--vllm-base-url", "http://127.0.0.1:18012",
  "--model", "iquest14",
  "--streams", "5",
  "--prompt-tokens", "15320",
  "--shared-overhead", "23",
  "--max-tokens", "1024",
  "--reps", "1",
  "--prompt-mode", "shared",
  "--cold-reset", "none",
  "--trace"
)

python $bench @common --cold-mode cold --label g16-iquest-vllm0202-b8192-u085-warmup --out-dir "$metrics\warmup"
if ($LASTEXITCODE -ne 0) { throw "warmup failed with exit code $LASTEXITCODE" }

Start-Sleep -Seconds 60

python $bench @common --cold-mode warm --label g16-iquest-vllm0202-b8192-u085-r1 --out-dir $metrics
if ($LASTEXITCODE -ne 0) { throw "rep1 failed with exit code $LASTEXITCODE" }

Write-Output "RUN_REP_PS1_DONE"

