# run-g05.ps1 - G19: SGLang v0.5.9 bring-up for Ornith-1.5-9B + 1 warm D01 rep.
# Plan A: production local-llm-vllm is stopped only for this run; the finally block
# always brings it back and verifies /health=200.
# Task: w1, run run_inst_af82cb368efc40538611_105.
# Forbidden here: docker pull/run/rm, compose down -v, git operations.
$ErrorActionPreference = "Continue"
$root = "C:\Users\<user>\Desktop\work\<workspace>"
Set-Location $root
$exp = "docs\research\2026-12-ornith15-iquest\experiments\g19-sglang-ornith"
$raw = Join-Path $exp "raw"
$metrics = Join-Path $exp "metrics"
$compose = Join-Path $exp "compose-exp.yml"
$proj = "orn15-g19"
$container = "orn15-g19"
$expPort = 18013
$prodPort = 18000
$bench = ".opencode\state\ornith15-iquest\bench_5x15k_fix.py"
New-Item -ItemType Directory -Force -Path $raw, $metrics | Out-Null

$result = [ordered]@{
  started_at                 = (Get-Date).ToString("o")
  production_stopped         = $false
  compose_up                 = $false
  sglang_health_200          = $false
  sglang_health_seconds      = $null
  sglang_container_exited    = $false
  models_endpoint            = $null
  kv_log_found               = $false
  harness_attempted          = $false
  harness_label              = $null
  harness_exit_code          = $null
  harness_http_400_retry     = $false
  harness_retry_label        = $null
  harness_retry_exit_code    = $null
  exp_down                   = $false
  prod_start                 = $false
  prod_healthy               = $false
  prod_health_code           = $null
  prod_recovered             = $false
  finished_at                = $null
  notes                      = @()
}

function Log([string]$msg) { Write-Output ("[{0}] {1}" -f (Get-Date -Format "HH:mm:ss"), $msg) }

function Wait-Http200 {
  param([string]$Url, [int]$IntervalSec, [int]$MaxTries, [string]$Container)
  for ($i = 1; $i -le $MaxTries; $i++) {
    Start-Sleep -Seconds $IntervalSec
    $code = (& curl.exe -s -o NUL -w "%{http_code}" --max-time 5 $Url)
    $code = ("$code").Trim()
    if ($code -eq "200") { return [pscustomobject]@{ ok = $true; seconds = $i * $IntervalSec; tries = $i; exited = $false } }
    if ($Container) {
      $running = (& docker inspect -f "{{.State.Running}}" $Container 2>$null)
      $running = ("$running").Trim()
      if ($running -ne "true") { return [pscustomobject]@{ ok = $false; seconds = $i * $IntervalSec; tries = $i; exited = $true } }
    }
  }
  return [pscustomobject]@{ ok = $false; seconds = $MaxTries * $IntervalSec; tries = $MaxTries; exited = $false }
}

$sw = [System.Diagnostics.Stopwatch]::StartNew()

try {
  & nvidia-smi --query-gpu=memory.used,memory.free --format=csv | Tee-Object -FilePath (Join-Path $raw "nvidia-smi-pre.csv")
  & docker ps --format "{{.Names}} | {{.Image}} | {{.Status}}" | Tee-Object -FilePath (Join-Path $raw "docker-ps-pre.txt")

  Log "S1: production stop"
  & docker stop local-llm-vllm 2>&1 | Tee-Object -FilePath (Join-Path $raw "prod-stop.txt")
  $result.production_stopped = ($LASTEXITCODE -eq 0)
  Start-Sleep -Seconds 5

  Log "S2: compose up"
  & docker compose -f $compose -p $proj up -d 2>&1 | Tee-Object -FilePath (Join-Path $raw "compose-up.log")
  $result.compose_up = ($LASTEXITCODE -eq 0)

  Log "S3: sglang health poll (10s x 60)"
  $h = Wait-Http200 -Url ("http://127.0.0.1:{0}/health" -f $expPort) -IntervalSec 10 -MaxTries 60 -Container $container
  $result.sglang_health_200 = $h.ok
  $result.sglang_health_seconds = $h.seconds
  $result.sglang_container_exited = $h.exited
  Log ("health ok={0} seconds={1} exited={2}" -f $h.ok, $h.seconds, $h.exited)

  & docker logs $container 2>&1 | Out-File -FilePath (Join-Path $raw "startup.log") -Encoding utf8
  & docker logs $container 2>&1 | Select-String -Pattern "KV|kvcache|max_total_num_tokens|memory pool|OOM|OutOfMemory|not supported|Error" | Out-File -FilePath (Join-Path $raw "kv-log.txt") -Encoding utf8
  $kv = Get-Content (Join-Path $raw "kv-log.txt") -Raw
  if ($kv -and ($kv -match "max_total_num_tokens" -or $kv -match "KV")) { $result.kv_log_found = $true }

  $models = (& curl.exe -s --max-time 10 ("http://127.0.0.1:{0}/v1/models" -f $expPort))
  $models | Out-File -FilePath (Join-Path $raw "models.json") -Encoding utf8
  $result.models_endpoint = $models

  if ($h.ok) {
    $result.harness_attempted = $true
    $common = @(
      "--base-url", ("http://127.0.0.1:{0}/v1" -f $expPort),
      "--vllm-base-url", ("http://127.0.0.1:{0}" -f $expPort),
      "--model", "ornith15",
      "--streams", "5",
      "--prompt-tokens", "15340",
      "--shared-overhead", "23",
      "--max-tokens", "1024",
      "--reps", "1",
      "--prompt-mode", "shared",
      "--cold-mode", "warm",
      "--cold-reset", "none",
      "--trace",
      "--out-dir", $metrics
    )
    $label = "g19-sglang-ornith-warm-r1"
    $result.harness_label = $label
    Log "S4: harness 1 warm rep ($label)"
    & python $bench @common --label $label 2>&1 | Tee-Object -FilePath (Join-Path $raw "bench-$label.log")
    $result.harness_exit_code = $LASTEXITCODE

    $jsonPath = Join-Path $metrics ($label + ".json")
    $has400 = $false
    if (Test-Path $jsonPath) {
      $payload = Get-Content $jsonPath -Raw | ConvertFrom-Json
      foreach ($run in $payload.runs) { foreach ($req in $run.requests) { if ($req.status -eq 400) { $has400 = $true } } }
    }
    if ($has400) {
      $result.harness_http_400_retry = $true
      $retryLabel = "g19-sglang-ornith-warm-r1-15200"
      $result.harness_retry_label = $retryLabel
      $retryCommon = @($common | ForEach-Object { $_ })
      $idx = [Array]::IndexOf($retryCommon, "15340")
      $retryCommon[$idx] = "15200"
      Log "HTTP 400 detected: retry once with prompt-tokens 15200 ($retryLabel)"
      & python $bench @retryCommon --label $retryLabel 2>&1 | Tee-Object -FilePath (Join-Path $raw "bench-$retryLabel.log")
      $result.harness_retry_exit_code = $LASTEXITCODE
    }
  }
  else {
    $result.notes += "SGLang did not become healthy; harness skipped."
  }
}
catch {
  $result.notes += ("EXCEPTION: " + $_.Exception.Message)
  Log ("EXCEPTION: " + $_.Exception.Message)
}
finally {
  Log "finally: compose down"
  & docker compose -f $compose -p $proj down 2>&1 | Tee-Object -FilePath (Join-Path $raw "compose-down.log")
  $result.exp_down = ($LASTEXITCODE -eq 0)

  Log "finally: production start"
  & docker start local-llm-vllm 2>&1 | Tee-Object -FilePath (Join-Path $raw "prod-start.txt")
  $result.prod_start = ($LASTEXITCODE -eq 0)

  $healthy = $false
  for ($i = 1; $i -le 60; $i++) {
    Start-Sleep -Seconds 5
    $st = (& docker inspect -f "{{.State.Health.Status}}" local-llm-vllm 2>$null)
    $st = ("$st").Trim()
    if ($st -eq "healthy") { $healthy = $true; break }
  }
  $result.prod_healthy = $healthy
  $code = (& curl.exe -s -o NUL -w "%{http_code}" --max-time 5 ("http://127.0.0.1:{0}/health" -f $prodPort))
  $code = ("$code").Trim()
  $result.prod_health_code = $code
  $result.prod_recovered = ($healthy -and ($code -eq "200"))

  & docker ps --format "{{.Names}} | {{.Image}} | {{.Status}}" | Tee-Object -FilePath (Join-Path $raw "docker-ps-post.txt")
  & nvidia-smi --query-gpu=memory.used,memory.free --format=csv | Tee-Object -FilePath (Join-Path $raw "nvidia-smi-post.csv")
  & nvidia-smi | Out-File -FilePath (Join-Path $raw "nvidia-smi-post-full.txt") -Encoding utf8

  $sw.Stop()
  $result.finished_at = (Get-Date).ToString("o")
  $result["elapsed_seconds"] = [math]::Round($sw.Elapsed.TotalSeconds, 1)
  $result | ConvertTo-Json -Depth 4 | Out-File -FilePath (Join-Path $raw "result.json") -Encoding utf8
  Log ("prod_recovered={0} healthy={1} health_code={2} elapsed={3}s" -f $result.prod_recovered, $healthy, $code, [math]::Round($sw.Elapsed.TotalSeconds, 1))
}
