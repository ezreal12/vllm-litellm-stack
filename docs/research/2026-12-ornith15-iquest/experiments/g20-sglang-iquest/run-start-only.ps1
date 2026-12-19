# run-start-only.ps1 - G20 bring-up gate for SGLang v0.5.9 + IQuest-Coder-V1-14B-Instruct-int4 (start only, no benchmark).
# Task: w1, run run_inst_af82cb368efc40538611_110. One attempt only (single SGLang IQuest try).
# A-plan invariant: production local-llm-vllm is stopped for this run only.
# The finally block always runs: compose down -> start production -> wait healthy -> /health=200.
# Forbidden: docker pull/run, compose down -v, changing other containers, git operations.
$ErrorActionPreference = 'Stop'

$root = "C:\Users\<user>\Desktop\work\<workspace>\docs\research\2026-12-ornith15-iquest\experiments\g20-sglang-iquest"
Set-Location $root
$raw = Join-Path $root "raw"
$compose = Join-Path $root "compose-exp.yml"
$summary = Join-Path $root "start-result.md"
$proj = "orn15-g20"
$container = "orn15-g20"
$prodContainer = "local-llm-vllm"
$expPort = 18014
$prodPort = 18000
New-Item -ItemType Directory -Force -Path $raw | Out-Null

$result = [ordered]@{
  started_at         = (Get-Date).ToString("o")
  production_stopped = $false
  vllm_containers    = $null
  gpu_used_mib       = $null
  gpu_free_mib       = $null
  compose_up         = $false
  container_count    = $null
  health_200         = $false
  health_seconds     = $null
  container_exited   = $false
  models_endpoint    = $null
  kv_log_found       = $false
  task_status        = "RUNNING"
  blocked_reason     = $null
  error              = $null
  exp_down           = $false
  prod_start         = $false
  prod_healthy       = $false
  prod_health_code   = $null
  prod_recovered     = $false
  finished_at        = $null
  notes              = @()
}

function Log([string]$msg) { Write-Output ("[{0}] {1}" -f (Get-Date -Format "HH:mm:ss"), $msg) }

function Invoke-Docker {
  # Runs docker with stderr merged into the output stream and teed to a log file.
  # $ErrorActionPreference is relaxed to Continue inside this function so docker's stderr
  # progress lines are not promoted to terminating NativeCommandError; the caller judges
  # success by the returned $LASTEXITCODE value.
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

$blockedReason = $null

try {
  Log "S0: pre-state (docker ps / nvidia-smi)"
  & docker ps --format "{{.Names}} | {{.Image}} | {{.Status}}" | Tee-Object -FilePath (Join-Path $raw "docker-ps-pre.txt")
  & nvidia-smi --query-gpu=memory.used,memory.free --format=csv | Tee-Object -FilePath (Join-Path $raw "nvidia-smi-pre.csv")

  Log "S1: production stop ($prodContainer)"
  $stopCode = Invoke-Docker -LogPath (Join-Path $raw "prod-stop.txt") -DockerArgs @("stop", $prodContainer)
  $result.production_stopped = ($stopCode -eq 0)
  Start-Sleep -Seconds 5

  Log "S2: verify 0 vLLM containers, read GPU memory"
  $vllm = @(& docker ps --format "{{.Names}}" | Where-Object { $_ -match "vllm" })
  $result.vllm_containers = ($vllm -join ",")
  $gpu = (& nvidia-smi --query-gpu=memory.used,memory.free --format=csv,noheader,nounits)
  $gpu = ("$gpu").Trim()
  if ($gpu) {
    $parts = $gpu -split ","
    $result.gpu_used_mib = [int]$parts[0].Trim()
    $result.gpu_free_mib = [int]$parts[1].Trim()
  }
  if ($vllm.Count -gt 0) {
    $blockedReason = "vllm-running"
    throw ("vLLM container(s) still running after production stop: " + ($vllm -join ", "))
  }

  Log "S3: compose up ($proj)"
  $upCode = Invoke-Docker -LogPath (Join-Path $raw "compose-up.log") -DockerArgs @("compose", "-f", $compose, "-p", $proj, "up", "-d")
  $result.compose_up = ($upCode -eq 0)
  if ($upCode -ne 0) {
    $blockedReason = "compose-up"
    throw "docker compose up failed (exit $upCode)"
  }

  Log "S4: container count check"
  $running = @(& docker ps --filter ("label=com.docker.compose.project={0}" -f $proj) --format "{{.Names}}")
  $result.container_count = $running.Count
  if ($running.Count -ne 1) {
    $blockedReason = "container-count"
    throw ("expected exactly 1 running container for project {0}, got {1}: {2}" -f $proj, $running.Count, ($running -join ", "))
  }

  Log "S5: SGLang /health poll (10s x 60)"
  $h = Wait-Http200 -Url ("http://127.0.0.1:{0}/health" -f $expPort) -IntervalSec 10 -MaxTries 60 -Container $container
  $result.health_200 = $h.ok
  $result.health_seconds = $h.seconds
  $result.container_exited = $h.exited
  Log ("health ok={0} seconds={1} exited={2}" -f $h.ok, $h.seconds, $h.exited)

  Log "S6: save startup log and KV lines"
  $startupLog = Join-Path $raw "startup.log"
  Invoke-Docker -LogPath $startupLog -DockerArgs @("logs", $container) | Out-Null
  Select-String -Path $startupLog -Pattern "KV|kvcache|max_total_num_tokens|memory pool|OutOfMemory|OOM|not supported|Error|Not enough memory" | Out-File -FilePath (Join-Path $raw "kv-log.txt") -Encoding utf8
  $kv = Get-Content (Join-Path $raw "kv-log.txt") -Raw
  if ($kv -and ($kv -match "max_total_num_tokens" -or $kv -match "KV")) { $result.kv_log_found = $true }

  if (-not $h.ok) {
    if ($kv -and ($kv -match "OutOfMemory|OOM|out of memory|Not enough memory")) { $blockedReason = "OOM" } else { $blockedReason = "health" }
    throw ("SGLang /health was not 200 after {0} tries (exited={1})" -f $h.tries, $h.exited)
  }

  Log "S7: /v1/models"
  $models = (& curl.exe -s --max-time 10 ("http://127.0.0.1:{0}/v1/models" -f $expPort))
  $models | Out-File -FilePath (Join-Path $raw "models.json") -Encoding utf8
  $result.models_endpoint = $models

  $result.task_status = "STARTED"

  Log "S8: summary table"
  @(
    "# G20 SGLang bring-up (start only) - summary",
    "",
    "| item | value |",
    "|---|---|",
    ("| started_at | {0} |" -f $result.started_at),
    ("| container | {0} |" -f $container),
    ("| compose_project | {0} |" -f $proj),
    ("| port | {0} |" -f $expPort),
    ("| production_stopped | {0} |" -f $result.production_stopped),
    ("| vllm_containers | {0} |" -f $result.vllm_containers),
    ("| gpu_used_mib | {0} |" -f $result.gpu_used_mib),
    ("| gpu_free_mib | {0} |" -f $result.gpu_free_mib),
    ("| container_count | {0} |" -f $result.container_count),
    ("| health_200 | {0} |" -f $result.health_200),
    ("| health_seconds | {0} |" -f $result.health_seconds),
    ("| kv_log_found | {0} |" -f $result.kv_log_found),
    ("| models_endpoint | {0} |" -f ((("$($result.models_endpoint)") -replace "\|", "/") -replace "\r?\n", " ")),
    ("| task_status | {0} |" -f $result.task_status)
  ) | Out-File -FilePath $summary -Encoding utf8
}
catch {
  $result.task_status = "BLOCKED"
  if ($blockedReason) { $result.blocked_reason = $blockedReason } else { $result.blocked_reason = "health" }
  $result.error = $_.Exception.Message
  $result.notes += ("EXCEPTION: " + $_.Exception.Message)
  Log ("BLOCKED({0}): {1}" -f $result.blocked_reason, $_.Exception.Message)
  Add-Content -Path $summary -Value @(
    "",
    "## BLOCKED",
    "",
    "| item | value |",
    "|---|---|",
    "| task_status | BLOCKED |",
    ("| blocked_reason | {0} |" -f $result.blocked_reason),
    ("| error | {0} |" -f (("$($result.error)") -replace "\|", "/") -replace "\r?\n", " ")
  ) -Encoding utf8
}
finally {
  # Recovery must attempt every step even if one fails, so relax Stop for this block.
  $ErrorActionPreference = 'Continue'

  Log "finally: compose down"
  try {
    $downCode = Invoke-Docker -LogPath (Join-Path $raw "compose-down.log") -DockerArgs @("compose", "-f", $compose, "-p", $proj, "down")
    $result.exp_down = ($downCode -eq 0)
    if ($downCode -ne 0) { $result.notes += ("compose down exit " + $downCode) }
  } catch {
    $result.exp_down = $false
    $result.notes += ("compose down failed: " + $_.Exception.Message)
  }

  Log "finally: production start ($prodContainer)"
  try {
    $startCode = Invoke-Docker -LogPath (Join-Path $raw "prod-start.txt") -DockerArgs @("start", $prodContainer)
    $result.prod_start = ($startCode -eq 0)
  } catch {
    $result.prod_start = $false
    $result.notes += ("production start failed: " + $_.Exception.Message)
  }

  Log "finally: wait production healthy (5s x 60)"
  $healthy = $false
  for ($i = 1; $i -le 60; $i++) {
    Start-Sleep -Seconds 5
    $st = (& docker inspect -f "{{.State.Health.Status}}" $prodContainer 2>$null)
    $st = ("$st").Trim()
    if ($st -eq "healthy") { $healthy = $true; break }
  }
  $result.prod_healthy = $healthy

  Log "finally: production /health = 200 (5s x 60)"
  $code = $null
  for ($i = 1; $i -le 60; $i++) {
    $code = (& curl.exe -s -o NUL -w "%{http_code}" --max-time 5 ("http://127.0.0.1:{0}/health" -f $prodPort))
    $code = ("$code").Trim()
    if ($code -eq "200") { break }
    Start-Sleep -Seconds 5
  }
  $result.prod_health_code = $code
  $result.prod_recovered = ($healthy -and ($code -eq "200"))

  & docker ps --format "{{.Names}} | {{.Image}} | {{.Status}}" | Tee-Object -FilePath (Join-Path $raw "docker-ps-post.txt")
  & nvidia-smi --query-gpu=memory.used,memory.free --format=csv | Tee-Object -FilePath (Join-Path $raw "nvidia-smi-post.csv")
  & nvidia-smi | Out-File -FilePath (Join-Path $raw "nvidia-smi-post-full.txt") -Encoding utf8

  $result.finished_at = (Get-Date).ToString("o")
  $result | ConvertTo-Json -Depth 4 | Out-File -FilePath (Join-Path $raw "result.json") -Encoding utf8

  Add-Content -Path $summary -Value @(
    "",
    "## Recovery",
    "",
    "| item | value |",
    "|---|---|",
    ("| exp_down | {0} |" -f $result.exp_down),
    ("| prod_start | {0} |" -f $result.prod_start),
    ("| prod_healthy | {0} |" -f $result.prod_healthy),
    ("| prod_health_code | {0} |" -f $result.prod_health_code),
    ("| prod_recovered | {0} |" -f $result.prod_recovered),
    ("| finished_at | {0} |" -f $result.finished_at)
  ) -Encoding utf8

  Log ("prod_recovered={0} healthy={1} health_code={2}" -f $result.prod_recovered, $result.prod_healthy, $result.prod_health_code)
}
