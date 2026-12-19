# run-measure.ps1 - G21 SGLang v0.5.9 + IQuest-Coder-V1-14B-Instruct-int4 (mem-fraction 0.85): warm 1-rep measurement.
# Task w1. Write scope: this experiment directory only.
# A-plan invariant: production local-llm-vllm is stopped for this run only.
# The finally block always runs: compose down -> start production -> wait healthy -> /health=200 -> docker ps -> nvidia-smi.
# Forbidden: docker pull/run/rm, compose down -v, changing other containers, git operations.
# One warm rep is measured: warmup request (excluded from aggregation) -> 60 s -> 1 warm rep.
# If the rep shows HTTP 400 it is retried exactly once with prompt 15000.
$ErrorActionPreference = 'Stop'

$root = "C:\Users\<user>\Desktop\work\<workspace>\docs\research\2026-12-ornith15-iquest\experiments\g21-sglang-iquest-u085"
Set-Location $root
$raw = Join-Path $root "raw"
$metrics = Join-Path $root "metrics"
$warmupDir = Join-Path $metrics "warmup"
$compose = Join-Path $root "compose-exp.yml"
$resultMd = Join-Path $root "measure-result.md"
$bench = "C:\Users\<user>\Desktop\work\<workspace>\.opencode\state\ornith15-iquest\bench_5x15k_fix.py"
$proj = "orn15-g21"
$container = "orn15-g21"
$prodContainer = "local-llm-vllm"
$expPort = 18014
$prodPort = 18000
$label = "g21-iquest-sglang-b8192-u085-r1"
New-Item -ItemType Directory -Force -Path $raw, $metrics, $warmupDir | Out-Null

$st = [ordered]@{
  started_at            = (Get-Date).ToString("o")
  prompt_tokens_nominal = 15200
  http_400_seen         = $false
  retried_15000         = $false
  warmup_done           = $false
  rep_done              = $false
  bench_exit            = $null
  bench_label           = $null
  bench_json            = $null
  bench_error           = $null
  exp_down              = $false
  prod_start            = $false
  prod_healthy          = $false
  prod_health_code      = $null
  prod_recovered        = $false
  finished_at           = $null
  notes                 = @()
}

function Log([string]$msg) { Write-Output ("[{0}] {1}" -f (Get-Date -Format "HH:mm:ss"), $msg) }

function Fmt($v, [int]$digits = 2) {
  if ($null -eq $v) { return "n/a" }
  if ($v -is [bool]) { return ("{0}" -f $v) }
  try { return ([double]$v).ToString("F" + $digits) } catch { return ("{0}" -f $v) }
}

function Invoke-Docker {
  # Runs docker with stderr merged into the output stream and teed to a log file.
  param(
    [Parameter(Mandatory = $true)][string]$LogPath,
    [Parameter(Mandatory = $true)][string[]]$DockerArgs
  )
  $ErrorActionPreference = 'Continue'
  & docker @DockerArgs 2>&1 | Tee-Object -FilePath $LogPath | ForEach-Object { "$_" } | Out-Null
  return $LASTEXITCODE
}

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

function Invoke-Bench {
  param([int]$PromptTokens, [string]$LabelName, [string]$OutDir, [string]$LogName)
  $pyArgs = @(
    $bench,
    "--base-url", ("http://127.0.0.1:{0}/v1" -f $expPort),
    "--vllm-base-url", ("http://127.0.0.1:{0}" -f $expPort),
    "--model", "iquest14",
    "--streams", "5",
    "--prompt-tokens", "$PromptTokens",
    "--shared-overhead", "23",
    "--max-tokens", "1024",
    "--reps", "1",
    "--prompt-mode", "shared",
    "--cold-mode", "warm",
    "--cold-reset", "none",
    "--label", $LabelName,
    "--trace",
    "--out-dir", $OutDir
  )
  # Out-Host keeps console + log output out of the function output stream so only the exit code is returned.
  & python @pyArgs 2>&1 | Tee-Object -FilePath (Join-Path $raw $LogName) | Out-Host
  $code = $LASTEXITCODE
  $ErrorActionPreference = 'Stop'
  return $code
}

try {
  Log "S0: pre-state (docker ps / nvidia-smi)"
  & docker ps --format "{{.Names}} | {{.Image}} | {{.Status}}" | Tee-Object -FilePath (Join-Path $raw "docker-ps-pre-measure.txt")
  & nvidia-smi --query-gpu=memory.used,memory.free --format=csv | Tee-Object -FilePath (Join-Path $raw "nvidia-smi-pre-measure.csv")

  Log "S1: production stop ($prodContainer)"
  $stopCode = Invoke-Docker -LogPath (Join-Path $raw "prod-stop-measure.txt") -DockerArgs @("stop", $prodContainer)
  if ($stopCode -ne 0) { throw "docker stop $prodContainer failed (exit $stopCode)" }
  Start-Sleep -Seconds 5

  Log "S2: verify 0 vLLM containers"
  $vllm = @(& docker ps --format "{{.Names}}" | Where-Object { $_ -match "vllm" })
  if ($vllm.Count -gt 0) { throw ("vLLM container(s) still running after production stop: " + ($vllm -join ", ")) }

  Log "S3: compose up ($proj)"
  $upCode = Invoke-Docker -LogPath (Join-Path $raw "compose-up-measure.log") -DockerArgs @("compose", "-f", $compose, "-p", $proj, "up", "-d")
  if ($upCode -ne 0) { throw "docker compose up failed (exit $upCode)" }

  Log "S4: container count check"
  $running = @(& docker ps --filter ("label=com.docker.compose.project={0}" -f $proj) --format "{{.Names}}")
  if ($running.Count -ne 1) { throw ("expected exactly 1 running container for project {0}, got {1}: {2}" -f $proj, $running.Count, ($running -join ", ")) }

  Log "S5: SGLang /health poll (10s x 60)"
  $h = Wait-Http200 -Url ("http://127.0.0.1:{0}/health" -f $expPort) -IntervalSec 10 -MaxTries 60 -Container $container
  if (-not $h.ok) { throw ("SGLang /health was not 200 after {0} tries (exited={1})" -f $h.tries, $h.exited) }
  Log ("health ok after {0}s" -f $h.seconds)

  Log "S6: /v1/models"
  $models = (& curl.exe -s --max-time 10 ("http://127.0.0.1:{0}/v1/models" -f $expPort))
  $models | Out-File -FilePath (Join-Path $raw "models-measure.json") -Encoding utf8
  if (-not $models) { throw "/v1/models returned empty" }

  Log "S7: warmup request x1 (excluded from aggregation)"
  $warmupExit = Invoke-Bench -PromptTokens 15200 -LabelName ($label + "-warmup") -OutDir $warmupDir -LogName "bench-warmup.stdout.txt"
  $st.warmup_done = $true
  Log ("warmup exit={0}" -f $warmupExit)

  Log "S8: sleep 60 s"
  Start-Sleep -Seconds 60

  Log "S9: measured warm rep 1 (prompt 15200)"
  $st.bench_label = $label
  $st.bench_json = Join-Path $metrics ($label + ".json")
  $st.bench_exit = Invoke-Bench -PromptTokens 15200 -LabelName $label -OutDir $metrics -LogName "bench-r1.stdout.txt"
  $st.rep_done = $true

  $rawText = ""
  if (Test-Path $st.bench_json) { $rawText = Get-Content $st.bench_json -Raw }
  if ($rawText -match "HTTP 400") {
    $st.http_400_seen = $true
    $st.notes += "HTTP 400 on the first rep; single retry with prompt 15000"
    Log "S10: HTTP 400 detected - single retry with prompt 15000"
    Start-Sleep -Seconds 15
    $st.retried_15000 = $true
    $st.bench_label = $label + "-p15000"
    $st.bench_json = Join-Path $metrics ($label + "-p15000.json")
    $st.bench_exit = Invoke-Bench -PromptTokens 15000 -LabelName ($label + "-p15000") -OutDir $metrics -LogName "bench-r1-p15000.stdout.txt"
  }
}
catch {
  $st.bench_error = $_.Exception.Message
  Log ("ERROR: " + $_.Exception.Message)
}
finally {
  # Recovery must attempt every step even if one fails, so relax Stop for this block.
  $ErrorActionPreference = 'Continue'

  Log "finally: compose down"
  try {
    $downCode = Invoke-Docker -LogPath (Join-Path $raw "compose-down-measure.log") -DockerArgs @("compose", "-f", $compose, "-p", $proj, "down")
    $st.exp_down = ($downCode -eq 0)
    if ($downCode -ne 0) { $st.notes += ("compose down exit " + $downCode) }
  } catch {
    $st.exp_down = $false
    $st.notes += ("compose down failed: " + $_.Exception.Message)
  }

  Log "finally: production start ($prodContainer)"
  try {
    $startCode = Invoke-Docker -LogPath (Join-Path $raw "prod-start-measure.txt") -DockerArgs @("start", $prodContainer)
    $st.prod_start = ($startCode -eq 0)
  } catch {
    $st.prod_start = $false
    $st.notes += ("production start failed: " + $_.Exception.Message)
  }

  Log "finally: wait production healthy (5s x 60)"
  $healthy = $false
  for ($i = 1; $i -le 60; $i++) {
    Start-Sleep -Seconds 5
    $hs = (& docker inspect -f "{{.State.Health.Status}}" $prodContainer 2>$null)
    $hs = ("$hs").Trim()
    if ($hs -eq "healthy") { $healthy = $true; break }
  }
  $st.prod_healthy = $healthy

  Log "finally: production /health = 200 (5s x 60)"
  $code = $null
  for ($i = 1; $i -le 60; $i++) {
    $code = (& curl.exe -s -o NUL -w "%{http_code}" --max-time 5 ("http://127.0.0.1:{0}/health" -f $prodPort))
    $code = ("$code").Trim()
    if ($code -eq "200") { break }
    Start-Sleep -Seconds 5
  }
  $st.prod_health_code = $code
  $st.prod_recovered = ($healthy -and ($code -eq "200"))

  & docker ps --format "{{.Names}} | {{.Image}} | {{.Status}}" | Tee-Object -FilePath (Join-Path $raw "docker-ps-post-measure.txt")
  & nvidia-smi --query-gpu=memory.used,memory.free --format=csv | Tee-Object -FilePath (Join-Path $raw "nvidia-smi-post-measure.csv")
  & nvidia-smi | Out-File -FilePath (Join-Path $raw "nvidia-smi-post-measure-full.txt") -Encoding utf8

  $st.finished_at = (Get-Date).ToString("o")
  $st | ConvertTo-Json -Depth 4 | Out-File -FilePath (Join-Path $raw "result-measure.json") -Encoding utf8

  $payload = $null
  if ($st.bench_json -and (Test-Path $st.bench_json)) {
    try { $payload = Get-Content $st.bench_json -Raw | ConvertFrom-Json }
    catch { $st.notes += ("bench JSON parse failed: " + $_.Exception.Message) }
  }

  $lines = @()
  $lines += "# G21 SGLang v0.5.9 + IQuest-14B int4 (mem-fraction 0.85) - warm 1-rep measurement"
  $lines += ""
  $lines += "| item | value |"
  $lines += "|---|---|"
  $lines += ("| label | {0} |" -f $st.bench_label)
  $lines += ("| prompt_tokens nominal | {0} |" -f $st.prompt_tokens_nominal)
  $lines += ("| http_400_seen | {0} |" -f $st.http_400_seen)
  $lines += ("| retried_with_15000 | {0} |" -f $st.retried_15000)
  $lines += ("| warmup_done (excluded) | {0} |" -f $st.warmup_done)
  $lines += ("| rep_done | {0} |" -f $st.rep_done)
  $lines += ("| bench_exit | {0} |" -f $st.bench_exit)
  if ($st.bench_error) { $lines += ("| error | {0} |" -f (("$($st.bench_error)") -replace "\|", "/")) }
  $lines += ""
  if ($payload -and $payload.runs -and $payload.runs.Count -gt 0) {
    $run = $payload.runs[0]
    $lines += "## Measured rep"
    $lines += ""
    $lines += "| rep | cache | output p95 | TTFT p95 | free MiB | success | D01 overall |"
    $lines += "|---|---|---|---|---|---|---|"
    $lines += ("| {0} | {1} | {2} | {3} | {4} | {5}/{6} | {7} |" -f $run.rep, $run.cache_state, (Fmt $run.output_tokens_p95), (Fmt $run.ttft_ms_p95), (Fmt $run.vram_free_min_mib 0), $run.success, $run.streams, $run.d01.overall)
    $lines += ""
    $lines += "## D01 six axes"
    $lines += ""
    $lines += "| axis | value | threshold | pass |"
    $lines += "|---|---|---|---|"
    foreach ($axis in @("concurrency", "prompt_tokens", "output_tokens", "success", "ttft_p95", "free_mib")) {
      $c = $run.d01.checks.$axis
      $lines += ("| {0} | {1} | {2} | {3} |" -f $axis, (Fmt $c.value), (Fmt $c.threshold), $c.pass)
    }
  } else {
    $lines += "## Measured rep"
    $lines += ""
    $lines += "No rep JSON produced (HTTP 400 or failure); see raw logs."
  }
  $lines += ""
  $lines += "## finally recovery"
  $lines += ""
  $lines += "| item | value |"
  $lines += "|---|---|"
  $lines += ("| exp_down | {0} |" -f $st.exp_down)
  $lines += ("| prod_start | {0} |" -f $st.prod_start)
  $lines += ("| prod_healthy | {0} |" -f $st.prod_healthy)
  $lines += ("| prod_health_code | {0} |" -f $st.prod_health_code)
  $lines += ("| prod_recovered | {0} |" -f $st.prod_recovered)
  $lines += ("| finished_at | {0} |" -f $st.finished_at)
  if ($st.notes.Count -gt 0) {
    $lines += ""
    $lines += "## notes"
    $lines += ""
    foreach ($n in $st.notes) { $lines += ("- " + $n) }
  }
  $lines += ""
  $lines += "raw logs: raw/bench-warmup.stdout.txt, raw/bench-r1*.stdout.txt, raw/compose-up-measure.log, raw/compose-down-measure.log, raw/prod-start-measure.txt, raw/docker-ps-post-measure.txt, raw/nvidia-smi-post-measure.csv"
  $lines | Out-File -FilePath $resultMd -Encoding utf8

  Log ("prod_recovered={0} healthy={1} health_code={2}" -f $st.prod_recovered, $st.prod_healthy, $st.prod_health_code)
}
