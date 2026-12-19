# run-quality.ps1 - G24 quality run: SGLang v0.5.9 + IQuest-Coder-V1-14B-Instruct-int4 (mem-fraction 0.85) on port 18014.
# Task w1. Write scope: this experiment directory only.
# A-plan invariant: production local-llm-vllm is stopped for this run only.
# finally always: compose down -> start production -> wait healthy -> /health=200 -> docker ps -> nvidia-smi.
# Forbidden: docker pull/run/rm, compose down -v, git operations.
$ErrorActionPreference = 'Stop'

$root = "C:\Users\<user>\Desktop\work\<workspace>\docs\research\2026-12-ornith15-iquest\experiments\g24-quality"
Set-Location $root
$raw = Join-Path $root "raw"
$out = Join-Path $root "out"
$compose = "C:\Users\<user>\Desktop\work\<workspace>\docs\research\2026-12-ornith15-iquest\experiments\g21-sglang-iquest-u085\compose-exp.yml"
$qualityJson = "C:\Users\<user>\Desktop\work\<workspace>\docs\research\2026-12-ornith-iquest\experiments\iquest-r3\raw\quality-coding.json"
$runnerPy = Join-Path $root "run_quality.py"
$proj = "orn15-g21"
$container = "orn15-g21"
$prodContainer = "local-llm-vllm"
$expPort = 18014
$prodPort = 18000
New-Item -ItemType Directory -Force -Path $raw | Out-Null

$st = [ordered]@{
  started_at          = (Get-Date).ToString("o")
  exp_health_ok       = $false
  exp_health_seconds  = $null
  models_ok           = $false
  models_id           = $null
  quality_exit        = $null
  quality_seconds     = $null
  response_files      = 0
  summary_json_exists = $false
  summary_md_exists   = $false
  rubric_passed       = $null
  rubric_total        = $null
  exp_down            = $false
  prod_start          = $false
  prod_healthy        = $false
  prod_health_code    = $null
  vllm_count          = $null
  prod_recovered      = $false
  finished_at         = $null
  notes               = @()
}

function Log([string]$msg) { Write-Output ("[{0}] {1}" -f (Get-Date -Format "HH:mm:ss"), $msg) }

function Invoke-Docker {
  # Runs docker with stderr merged into the output stream and teed to a log file.
  param(
    [Parameter(Mandatory = $true)][string]$LogPath,
    [Parameter(Mandatory = $true)][string[]]$DockerArgs
  )
  $ErrorActionPreference = 'Continue'
  & docker @DockerArgs 2>&1 | Tee-Object -FilePath $LogPath | ForEach-Object { "$_" } | Out-Null
  $code = $LASTEXITCODE
  $ErrorActionPreference = 'Stop'
  return $code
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

try {
  Log "S0: pre-state (docker ps / nvidia-smi)"
  & docker ps --format "{{.Names}} | {{.Image}} | {{.Status}}" | Tee-Object -FilePath (Join-Path $raw "docker-ps-pre.txt")
  & nvidia-smi --query-gpu=memory.used,memory.free --format=csv | Tee-Object -FilePath (Join-Path $raw "nvidia-smi-pre.csv")

  Log "S1: production stop ($prodContainer)"
  $stopCode = Invoke-Docker -LogPath (Join-Path $raw "prod-stop.txt") -DockerArgs @("stop", $prodContainer)
  if ($stopCode -ne 0) { throw "docker stop $prodContainer failed (exit $stopCode)" }
  Start-Sleep -Seconds 5

  Log "S2: verify 0 vLLM containers"
  $vllm = @(& docker ps --format "{{.Names}}" | Where-Object { "$_" -match "vllm" })
  if ($vllm.Count -gt 0) { throw ("vLLM container(s) still running after production stop: " + ($vllm -join ", ")) }

  Log "S3: compose up ($proj)"
  $upCode = Invoke-Docker -LogPath (Join-Path $raw "compose-up.log") -DockerArgs @("compose", "-f", $compose, "-p", $proj, "up", "-d")
  if ($upCode -ne 0) { throw "docker compose up failed (exit $upCode)" }

  Log "S4: container count check"
  $running = @(& docker ps --filter ("label=com.docker.compose.project={0}" -f $proj) --format "{{.Names}}")
  if ($running.Count -ne 1) { throw ("expected exactly 1 running container for project {0}, got {1}: {2}" -f $proj, $running.Count, ($running -join ", ")) }

  Log "S5: SGLang /health poll (10s x 60)"
  $h = Wait-Http200 -Url ("http://127.0.0.1:{0}/health" -f $expPort) -IntervalSec 10 -MaxTries 60 -Container $container
  if (-not $h.ok) { throw ("SGLang /health was not 200 after {0} tries (exited={1})" -f $h.tries, $h.exited) }
  $st.exp_health_ok = $true
  $st.exp_health_seconds = $h.seconds
  Log ("health ok after {0}s" -f $h.seconds)

  Log "S6: /v1/models"
  $models = (& curl.exe -s --max-time 10 ("http://127.0.0.1:{0}/v1/models" -f $expPort)) | Out-String
  $models | Out-File -FilePath (Join-Path $raw "models.json") -Encoding utf8
  if (-not $models.Trim()) { throw "/v1/models returned empty" }
  if ($models -notmatch "iquest14") { throw "/v1/models does not list iquest14" }
  $st.models_ok = $true
  $st.models_id = "iquest14"

  Log "S7: quality runner (single run, 12 items)"
  $pyArgs = @(
    $runnerPy,
    "--base-url", ("http://127.0.0.1:{0}/v1" -f $expPort),
    "--model=iquest14",
    "--quality-json", $qualityJson,
    "--out-dir", $out,
    "--ignore-eos",
    "--max-tokens=1024"
  )
  $q0 = Get-Date
  & python @pyArgs 2>&1 | Tee-Object -FilePath (Join-Path $raw "quality-run.stdout.txt") | Out-Host
  $st.quality_exit = $LASTEXITCODE
  $st.quality_seconds = [math]::Round(((Get-Date) - $q0).TotalSeconds, 1)
  Log ("quality runner exit={0} in {1}s" -f $st.quality_exit, $st.quality_seconds)
  if ($st.quality_exit -ne 0) { $st.notes += ("quality runner exit " + $st.quality_exit) }
}
catch {
  $st.notes += ("ERROR: " + $_.Exception.Message)
  Log ("ERROR: " + $_.Exception.Message)
}
finally {
  # Recovery must attempt every step even if one fails, so relax Stop for this block.
  $ErrorActionPreference = 'Continue'

  Log "finally: compose down"
  try {
    $downCode = Invoke-Docker -LogPath (Join-Path $raw "compose-down.log") -DockerArgs @("compose", "-f", $compose, "-p", $proj, "down")
    $st.exp_down = ($downCode -eq 0)
    if ($downCode -ne 0) { $st.notes += ("compose down exit " + $downCode) }
  } catch {
    $st.exp_down = $false
    $st.notes += ("compose down failed: " + $_.Exception.Message)
  }

  Log "finally: production start ($prodContainer)"
  try {
    $startCode = Invoke-Docker -LogPath (Join-Path $raw "prod-start.txt") -DockerArgs @("start", $prodContainer)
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

  Log "finally: post-state (docker ps / nvidia-smi)"
  & docker ps --format "{{.Names}} | {{.Image}} | {{.Status}}" | Tee-Object -FilePath (Join-Path $raw "docker-ps-post.txt")
  & nvidia-smi --query-gpu=memory.used,memory.free --format=csv | Tee-Object -FilePath (Join-Path $raw "nvidia-smi-post.csv")
  & nvidia-smi | Out-File -FilePath (Join-Path $raw "nvidia-smi-post-full.txt") -Encoding utf8

  $resp = @(Get-ChildItem -Path $out -Filter "response-*.json" -ErrorAction SilentlyContinue)
  $st.response_files = $resp.Count
  $summaryPath = Join-Path $out "summary.json"
  $st.summary_json_exists = (Test-Path $summaryPath)
  $st.summary_md_exists = (Test-Path (Join-Path $out "summary.md"))
  if ($st.summary_json_exists) {
    try {
      $sum = Get-Content $summaryPath -Raw | ConvertFrom-Json
      $st.rubric_passed = $sum.passed
      $st.rubric_total = $sum.total
    } catch {
      $st.notes += ("summary.json parse failed: " + $_.Exception.Message)
    }
  }

  $vllm = @(& docker ps --format "{{.Names}}" | Where-Object { "$_" -match "vllm" })
  $st.vllm_count = $vllm.Count
  $st.prod_recovered = ($st.prod_healthy -and ("$($st.prod_health_code)" -eq "200") -and ($st.vllm_count -eq 1))
  $st.finished_at = (Get-Date).ToString("o")

  $st | ConvertTo-Json -Depth 4 | Out-File -FilePath (Join-Path $raw "result-quality.json") -Encoding utf8
  Log ("prod_recovered={0} healthy={1} health_code={2} vllm={3} responses={4} rubric={5}/{6}" -f $st.prod_recovered, $st.prod_healthy, $st.prod_health_code, $st.vllm_count, $st.response_files, $st.rubric_passed, $st.rubric_total)
}

exit 0
