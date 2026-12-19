# run-rep.ps1 - G15 3-rep measurement continuation (vLLM v0.20.2, Ornith bnb NF4, b4096, util 0.85)
#
# Already executed and recorded before this script (do NOT re-run rep0: its cache is
# now warm, so a re-run would be warm-cache while labeled cold and would overwrite
# the valid cold raw artifacts):
#   warmup (excluded from aggregate):
#     python .opencode\state\ornith15-iquest\bench_5x15k_fix.py --base-url http://127.0.0.1:18011/v1 --vllm-base-url http://127.0.0.1:18011 --model ornith15 --streams 5 --prompt-tokens 15340 --shared-overhead 23 --max-tokens 1024 --reps 1 --prompt-mode shared --cold-mode cold --cold-reset none --label g15-ornith-vllm0202-b4096-u085-warmup --trace --out-dir docs\research\2026-12-ornith15-iquest\experiments\g15-ornith-vllm0202\metrics\warmup
#   rep0 (cold):
#     python .opencode\state\ornith15-iquest\bench_5x15k_fix.py --base-url http://127.0.0.1:18011/v1 --vllm-base-url http://127.0.0.1:18011 --model ornith15 --streams 5 --prompt-tokens 15340 --shared-overhead 23 --max-tokens 1024 --reps 1 --prompt-mode shared --cold-mode cold --cold-reset none --label g15-ornith-vllm0202-b4096-u085-r3-rep0 --trace --out-dir docs\research\2026-12-ornith15-iquest\experiments\g15-ornith-vllm0202\metrics
#
# Remaining reps: rep1 (warm), rep2 (warm), 60 s idle between each.

$ErrorActionPreference = "Stop"
Set-Location "C:\Users\<user>\Desktop\work\<workspace>"

$bench = ".opencode\state\ornith15-iquest\bench_5x15k_fix.py"
$common = @(
  "--base-url", "http://127.0.0.1:18011/v1",
  "--vllm-base-url", "http://127.0.0.1:18011",
  "--model", "ornith15",
  "--streams", "5",
  "--prompt-tokens", "15340",
  "--shared-overhead", "23",
  "--max-tokens", "1024",
  "--reps", "1",
  "--prompt-mode", "shared",
  "--cold-reset", "none",
  "--trace",
  "--out-dir", "docs\research\2026-12-ornith15-iquest\experiments\g15-ornith-vllm0202\metrics"
)

Start-Sleep -Seconds 60

python $bench @common --cold-mode warm --label g15-ornith-vllm0202-b4096-u085-r3-rep1
if ($LASTEXITCODE -ne 0) { throw "rep1 failed with exit code $LASTEXITCODE" }

Start-Sleep -Seconds 60

python $bench @common --cold-mode warm --label g15-ornith-vllm0202-b4096-u085-r3-rep2
if ($LASTEXITCODE -ne 0) { throw "rep2 failed with exit code $LASTEXITCODE" }

Write-Output "RUN_REP_PS1_DONE"
