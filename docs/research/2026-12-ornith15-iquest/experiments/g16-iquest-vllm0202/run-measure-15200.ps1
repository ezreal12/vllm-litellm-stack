# run-measure-15200.ps1 - G16 IQuest-14B int4 @15,200 1 warm rep (vLLM v0.20.2, b8192, util 0.85)
# try:   production stop -> compose up -> health 10s x 60 -> /v1/models -> warmup 1x (excluded) -> 60 s -> warm rep 1
# finally: compose down -> production start -> /health=200 -> docker ps -> nvidia-smi
# 400 rule: exactly one retry at 15,000.
$ErrorActionPreference = "Continue"
Set-Location "C:\Users\<user>\Desktop\work\<workspace>"

$root    = "docs\research\2026-12-ornith15-iquest\experiments\g16-iquest-vllm0202"
$metrics = "$root\metrics-15200"
$raw     = "$root\raw"
New-Item -ItemType Directory -Force -Path $metrics | Out-Null
New-Item -ItemType Directory -Force -Path "$metrics\warmup" | Out-Null
New-Item -ItemType Directory -Force -Path $raw | Out-Null

$bench   = ".opencode\state\ornith15-iquest\bench_5x15k_fix.py"
$compose = "$root\compose-exp.yml"

$prodRecovered = $false
$prodHealth    = "not_checked"
$measureStatus = "not_started"
$retried       = $false

function Invoke-Bench([int]$promptTokens, [string]$label, [string]$outDir, [string]$coldMode) {
  $lines = python $bench `
    --base-url http://127.0.0.1:18012/v1 `
    --vllm-base-url http://127.0.0.1:18012 `
    --model=iquest14 `
    --streams=5 `
    --prompt-tokens=$promptTokens `
    --shared-overhead=23 `
    --max-tokens=1024 `
    --reps=1 `
    --prompt-mode=shared `
    --cold-mode=$coldMode `
    --cold-reset=none `
    --label=$label `
    --trace `
    --out-dir=$outDir
  $code = $LASTEXITCODE
  foreach ($l in @($lines)) { Write-Host $l }
  return $code
}

function Test-Http400([string]$csvPath) {
  if (-not (Test-Path $csvPath)) { return $false }
  $rows = @(Import-Csv $csvPath)
  $bad = @($rows | Where-Object { ($_.error -match 'HTTP 400') -or ($_.status -eq '400') })
  return ($bad.Count -gt 0)
}

function Wait-Health([string]$url, [int]$attempts, [int]$sleepSec) {
  for ($i = 1; $i -le $attempts; $i++) {
    $code = (curl.exe -s -o NUL -w "%{http_code}" $url).Trim()
    Write-Host ("health attempt {0}/{1}: {2} -> {3}" -f $i, $attempts, $url, $code)
    if ($code -eq "200") { return $true }
    Start-Sleep -Seconds $sleepSec
  }
  return $false
}

try {
  # --- S1: stop production ---
  docker stop local-llm-vllm
  docker ps --filter "ancestor=vllm/vllm-openai:v0.11.0" --format "{{.Names}} {{.Status}}"

  # --- S2: start experiment ---
  docker compose -f $compose -p iq14-g16 up -d
  if ($LASTEXITCODE -ne 0) { throw "compose up failed: $LASTEXITCODE" }

  # --- S3: health / models ---
  $healthy = Wait-Health "http://127.0.0.1:18012/health" 60 10
  if (-not $healthy) { throw "experiment /health never returned 200" }
  curl.exe -s http://127.0.0.1:18012/v1/models
  Write-Output ""

  # --- warmup 1x (excluded from aggregate) ---
  $warmExit = Invoke-Bench 15200 "g16-iquest-vllm0202-b8192-u085-r1-15200-warmup" "$metrics\warmup" "cold"
  Write-Output "WARMUP_EXIT=$warmExit"
  if ($warmExit -ne 0) { throw "warmup failed with exit code $warmExit" }

  Start-Sleep -Seconds 60

  # --- measured warm rep @ 15,200 ---
  $label = "g16-iquest-vllm0202-b8192-u085-r1-15200"
  $measureExit = Invoke-Bench 15200 $label $metrics "warm"
  $measureStatus = "exit_$measureExit"
  Write-Output "MEASURE_EXIT=$measureExit"

  # --- HTTP 400 -> exactly one retry @ 15,000 ---
  if (Test-Http400 "$metrics\${label}-requests.csv") {
    $retried = $true
    Write-Output "HTTP_400_DETECTED=retry_15000_once"
    Start-Sleep -Seconds 15
    $retryLabel = "g16-iquest-vllm0202-b8192-u085-r1-15200-retry15000"
    $retryExit = Invoke-Bench 15000 $retryLabel $metrics "warm"
    $measureStatus = "retry_exit_$retryExit"
    Write-Output "RETRY_EXIT=$retryExit"
    if (Test-Http400 "$metrics\${retryLabel}-requests.csv") {
      $measureStatus = "retry_http400"
    }
  }
}
catch {
  $measureStatus = "error: $($_.Exception.Message)"
  Write-Output "ERROR: $($_.Exception.Message)"
}
finally {
  # --- F1: experiment down ---
  docker compose -f $compose -p iq14-g16 down
  # --- F2: production start + health ---
  docker start local-llm-vllm
  $prodOk = Wait-Health "http://127.0.0.1:18000/health" 60 5
  $prodHealth = if ($prodOk) { "200" } else { "NOT_200" }
  $prodRecovered = $prodOk
  docker ps
  nvidia-smi
}

Write-Output "PROD_RECOVERED=$prodRecovered"
Write-Output "PROD_HEALTH=$prodHealth"
Write-Output "MEASURE_STATUS=$measureStatus"
Write-Output "RETRIED_15000=$retried"
Write-Output "RUN_MEASURE_15200_DONE"
