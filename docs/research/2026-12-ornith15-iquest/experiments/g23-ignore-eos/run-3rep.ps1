# run-3rep.ps1 - G23 SGLang v0.5.9 + IQuest-Coder-V1-14B-Instruct-int4 (mem-fraction 0.85): ignore_eos warm 3-rep measurement.
# Task w1. Write scope: this experiment directory only, plus .opencode/state/verifier-team-g14/verify-53.md.
# A-plan invariant: production local-llm-vllm is stopped for this run only; the finally block always restores it.
# finally: compose down -> docker start local-llm-vllm -> wait healthy -> /health=200 -> docker ps -> nvidia-smi -> recovery rows in measure-result.md.
# Forbidden: docker pull/run/rm, compose down -v, touching other containers, git operations.
# Sequence: production stop -> compose up -> health 10s x 60 -> /v1/models -> warmup x1 (excluded) -> 60 s -> rep0 -> 60 s -> rep1 -> 60 s -> rep2.
# Each rep is its own bench call: --reps 1 --cold-mode warm --ignore-eos. On HTTP 400 a rep is retried exactly once with prompt 15000.
$ErrorActionPreference = 'Stop'

$root = "C:\Users\<user>\Desktop\work\<workspace>\docs\research\2026-12-ornith15-iquest\experiments\g23-ignore-eos"
Set-Location $root
$raw = Join-Path $root "raw"
$metrics = Join-Path $root "metrics"
$warmupDir = Join-Path $metrics "warmup"
$compose = Join-Path $root "compose-exp.yml"
$resultMd = Join-Path $root "measure-result.md"
$verifyMd = "C:\Users\<user>\Desktop\work\<workspace>\.opencode\state\verifier-team-g14\verify-53.md"
$bench = "C:\Users\<user>\Desktop\work\<workspace>\docs\research\2026-12-ornith15-iquest\experiments\g23-ignore-eos\bench_5x15k_ignore_eos.py"
$proj = "orn15-g23"
$container = "orn15-g23"
$prodContainer = "local-llm-vllm"
$expPort = 18014
$prodPort = 18000
$label = "g23-ignore-eos"
$reps = 3
$axes = @("concurrency", "prompt_tokens", "output_tokens", "success", "ttft_p95", "free_mib")

New-Item -ItemType Directory -Force -Path $raw, $metrics, $warmupDir | Out-Null
# verify-53.md is a 0-byte marker by contract.
[System.IO.File]::WriteAllText($verifyMd, "")

$st = [ordered]@{
  started_at            = (Get-Date).ToString("o")
  prompt_tokens_nominal = 15200
  warmup_done           = $false
  warmup_exit           = $null
  reps_planned          = $reps
  reps_done             = 0
  aggregate_all_reps    = $false
  exp_down              = $false
  prod_start            = $false
  prod_healthy          = $false
  prod_health_code      = $null
  prod_recovered        = $false
  finished_at           = $null
  notes                 = @()
}
$repResults = @()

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
  param([int]$PromptTokens, [string]$LabelName, [string]$OutDir, [string]$LogName, [switch]$IgnoreEos)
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
  if ($IgnoreEos) { $pyArgs += "--ignore-eos" }
  # Out-Host keeps console + log output out of the function output stream so only the exit code is returned.
  & python @pyArgs 2>&1 | Tee-Object -FilePath (Join-Path $raw $LogName) | Out-Host
  $code = $LASTEXITCODE
  $ErrorActionPreference = 'Stop'
  return $code
}

try {
  Log "S0: pre-state (docker ps / nvidia-smi)"
  & docker ps --format "{{.Names}} | {{.Image}} | {{.Status}}" | Tee-Object -FilePath (Join-Path $raw "docker-ps-pre-run.txt")
  & nvidia-smi --query-gpu=memory.used,memory.free --format=csv | Tee-Object -FilePath (Join-Path $raw "nvidia-smi-pre-run.csv")

  Log "S1: production stop ($prodContainer)"
  $stopCode = Invoke-Docker -LogPath (Join-Path $raw "prod-stop-run.txt") -DockerArgs @("stop", $prodContainer)
  if ($stopCode -ne 0) { throw "docker stop $prodContainer failed (exit $stopCode)" }
  Start-Sleep -Seconds 5

  Log "S2: verify 0 vLLM containers"
  $vllm = @(& docker ps --format "{{.Names}}" | Where-Object { $_ -match "vllm" })
  if ($vllm.Count -gt 0) { throw ("vLLM container(s) still running after production stop: " + ($vllm -join ", ")) }

  Log "S3: compose up ($proj)"
  $upCode = Invoke-Docker -LogPath (Join-Path $raw "compose-up-run.log") -DockerArgs @("compose", "-f", $compose, "-p", $proj, "up", "-d")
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
  $models | Out-File -FilePath (Join-Path $raw "models-run.json") -Encoding utf8
  if (-not $models) { throw "/v1/models returned empty" }

  Log "S7: warmup request x1 (excluded from aggregation)"
  $st.warmup_exit = Invoke-Bench -PromptTokens 15200 -LabelName ($label + "-warmup") -OutDir $warmupDir -LogName "bench-warmup.stdout.txt"
  $st.warmup_done = $true
  Log ("warmup exit={0}" -f $st.warmup_exit)

  Log "S8: sleep 60 s"
  Start-Sleep -Seconds 60

  for ($i = 0; $i -lt $reps; $i++) {
    if ($i -gt 0) {
      Log ("sleep 60 s before rep {0}" -f $i)
      Start-Sleep -Seconds 60
    }
    $labelName = ("{0}-rep{1}" -f $label, $i)
    $promptTokens = 15200
    $outJson = Join-Path $metrics ($labelName + ".json")
    $rec = [pscustomobject]@{
      rep           = $i
      label         = $labelName
      prompt_tokens = $promptTokens
      cache         = $null
      output_p95    = $null
      ttft_p95      = $null
      free_mib      = $null
      success       = $null
      streams       = $null
      overall       = $false
      checks        = $null
      http_400_seen = $false
      retried_15000 = $false
      bench_exit    = $null
      bench_json    = $outJson
      error         = $null
    }
    $repResults += $rec

    Log ("S9: warm rep {0}/{1} (prompt {2}, ignore_eos) label={3}" -f ($i + 1), $reps, $promptTokens, $labelName)
    $rec.bench_exit = Invoke-Bench -PromptTokens $promptTokens -LabelName $labelName -OutDir $metrics -LogName ("bench-rep{0}.stdout.txt" -f $i) -IgnoreEos

    $jsonText = ""
    if (Test-Path $outJson) { $jsonText = Get-Content $outJson -Raw }
    if ($jsonText -match "HTTP 400") {
      $rec.http_400_seen = $true
      $st.notes += ("rep {0}: HTTP 400; single retry with prompt 15000" -f $i)
      Log ("rep {0}: HTTP 400 detected - single retry with prompt 15000" -f $i)
      Start-Sleep -Seconds 15
      $rec.retried_15000 = $true
      $labelName = $labelName + "-p15000"
      $promptTokens = 15000
      $outJson = Join-Path $metrics ($labelName + ".json")
      $rec.label = $labelName
      $rec.prompt_tokens = $promptTokens
      $rec.bench_json = $outJson
      $rec.bench_exit = Invoke-Bench -PromptTokens $promptTokens -LabelName $labelName -OutDir $metrics -LogName ("bench-rep{0}-p15000.stdout.txt" -f $i) -IgnoreEos
      $jsonText = ""
      if (Test-Path $outJson) { $jsonText = Get-Content $outJson -Raw }
    }

    if (-not $jsonText) {
      $rec.error = "no JSON produced"
      $st.notes += ("rep {0}: no JSON produced" -f $i)
      continue
    }
    try {
      $payload = $jsonText | ConvertFrom-Json
      if ($payload.runs -and $payload.runs.Count -gt 0) {
        $run = $payload.runs[0]
        $rec.cache = $run.cache_state
        $rec.output_p95 = $run.output_tokens_p95
        $rec.ttft_p95 = $run.ttft_ms_p95
        $rec.free_mib = $run.vram_free_min_mib
        $rec.success = $run.success
        $rec.streams = $run.streams
        $rec.checks = $run.d01.checks
        $rec.overall = [bool]$run.d01.overall
      } else {
        $rec.error = "runs[] empty"
        $st.notes += ("rep {0}: runs[] empty" -f $i)
      }
    } catch {
      $rec.error = $_.Exception.Message
      $st.notes += ("rep {0}: JSON parse failed: {1}" -f $i, $_.Exception.Message)
    }
    $st.reps_done = $repResults.Count
  }

  $allPass = ($repResults.Count -eq $reps)
  foreach ($r in $repResults) { if (-not $r.overall) { $allPass = $false } }
  $st.aggregate_all_reps = $allPass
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
    $downCode = Invoke-Docker -LogPath (Join-Path $raw "compose-down-run.log") -DockerArgs @("compose", "-f", $compose, "-p", $proj, "down")
    $st.exp_down = ($downCode -eq 0)
    if ($downCode -ne 0) { $st.notes += ("compose down exit " + $downCode) }
  } catch {
    $st.exp_down = $false
    $st.notes += ("compose down failed: " + $_.Exception.Message)
  }

  Log "finally: production start ($prodContainer)"
  try {
    $startCode = Invoke-Docker -LogPath (Join-Path $raw "prod-start-run.txt") -DockerArgs @("start", $prodContainer)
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

  & docker ps --format "{{.Names}} | {{.Image}} | {{.Status}}" | Tee-Object -FilePath (Join-Path $raw "docker-ps-post-run.txt")
  & nvidia-smi --query-gpu=memory.used,memory.free --format=csv | Tee-Object -FilePath (Join-Path $raw "nvidia-smi-post-run.csv")
  & nvidia-smi | Out-File -FilePath (Join-Path $raw "nvidia-smi-post-run-full.txt") -Encoding utf8

  $st.finished_at = (Get-Date).ToString("o")
  $st | ConvertTo-Json -Depth 4 | Out-File -FilePath (Join-Path $raw "result-run.json") -Encoding utf8

  $lines = @()
  $lines += "# G23 SGLang v0.5.9 + IQuest-14B int4 (mem-fraction 0.85) - ignore_eos warm 3-rep measurement"
  $lines += ""
  $lines += "| item | value |"
  $lines += "|---|---|"
  $lines += ("| label | {0} |" -f $label)
  $lines += ("| prompt_tokens nominal | {0} |" -f $st.prompt_tokens_nominal)
  $lines += ("| ignore_eos | True (payload ignore_eos=true) |")
  $lines += ("| warmup_done (excluded) | {0} |" -f $st.warmup_done)
  $lines += ("| warmup_exit | {0} |" -f $st.warmup_exit)
  $lines += ("| reps_done | {0}/{1} |" -f $repResults.Count, $reps)
  $lines += ("| aggregate all-reps pass | {0} |" -f $st.aggregate_all_reps)
  $lines += ""
  $lines += "## Reps"
  $lines += ""
  $lines += "| rep | cache | output p95 | TTFT p95 | free MiB | success | D01 overall |"
  $lines += "|---|---|---|---|---|---|---|"
  foreach ($r in $repResults) {
    $succ = "n/a"
    if ($null -ne $r.success) { $succ = ("{0}/{1}" -f $r.success, $r.streams) }
    $lines += ("| {0} | {1} | {2} | {3} | {4} | {5} | {6} |" -f $r.rep, $r.cache, (Fmt $r.output_p95), (Fmt $r.ttft_p95), (Fmt $r.free_mib 0), $succ, $r.overall)
  }
  $lines += ""
  $lines += "## D01 six axes"
  $lines += ""
  $lines += "| rep | axis | value | threshold | pass |"
  $lines += "|---|---|---|---|---|"
  foreach ($r in $repResults) {
    foreach ($axis in $axes) {
      $c = $null
      if ($r.checks) { $c = $r.checks.$axis }
      if ($c) {
        $lines += ("| {0} | {1} | {2} | {3} | {4} |" -f $r.rep, $axis, (Fmt $c.value), (Fmt $c.threshold), $c.pass)
      } else {
        $lines += ("| {0} | {1} | n/a | n/a | False |" -f $r.rep, $axis)
      }
    }
  }
  $lines += ""
  $lines += "## Aggregate"
  $lines += ""
  $lines += "| item | value |"
  $lines += "|---|---|"
  $lines += ("| reps_done | {0}/{1} |" -f $repResults.Count, $reps)
  $lines += ("| aggregate all-reps pass | {0} |" -f $st.aggregate_all_reps)
  if ($repResults.Count -gt 0) {
    $ok = ($repResults | Where-Object { $null -ne $_.success })
    if ($ok.Count -gt 0) {
      $succSum = ($ok | Measure-Object -Property success -Sum).Sum
      $strSum = ($ok | Measure-Object -Property streams -Sum).Sum
      $lines += ("| success total | {0}/{1} |" -f $succSum, $strSum)
      $lines += ("| output p95 min..max | {0}..{1} |" -f (Fmt (($ok | Measure-Object -Property output_p95 -Minimum).Minimum)), (Fmt (($ok | Measure-Object -Property output_p95 -Maximum).Maximum)))
      $lines += ("| TTFT p95 min..max | {0}..{1} |" -f (Fmt (($ok | Measure-Object -Property ttft_p95 -Minimum).Minimum)), (Fmt (($ok | Measure-Object -Property ttft_p95 -Maximum).Maximum)))
      $lines += ("| free MiB min | {0} |" -f (Fmt (($ok | Measure-Object -Property free_mib -Minimum).Minimum) 0))
    }
  }
  $lines += ""
  $lines += "## Per-rep detail"
  $lines += ""
  $lines += "| rep | label | prompt | http_400_seen | retried_15000 | bench_exit | json | error |"
  $lines += "|---|---|---|---|---|---|---|---|"
  foreach ($r in $repResults) {
    $lines += ("| {0} | {1} | {2} | {3} | {4} | {5} | {6} | {7} |" -f $r.rep, $r.label, $r.prompt_tokens, $r.http_400_seen, $r.retried_15000, $r.bench_exit, (Split-Path $r.bench_json -Leaf), (("$($r.error)") -replace "\|", "/"))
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
  $lines += "raw logs: raw/bench-warmup.stdout.txt, raw/bench-rep*.stdout.txt, raw/compose-up-run.log, raw/compose-down-run.log, raw/prod-start-run.txt, raw/docker-ps-post-run.txt, raw/nvidia-smi-post-run.csv, raw/result-run.json"
  $lines | Out-File -FilePath $resultMd -Encoding utf8

  Log ("prod_recovered={0} healthy={1} health_code={2}" -f $st.prod_recovered, $st.prod_healthy, $st.prod_health_code)
}
