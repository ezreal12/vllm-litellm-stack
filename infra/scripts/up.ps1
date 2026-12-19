<#
.SYNOPSIS
    로컬 LLM 스택을 기동하고 vLLM healthy 를 기다린 뒤 워밍업을 1회 실행한다.

.DESCRIPTION
    한 번의 호출로 "기동 -> healthy wait -> 워밍업" 을 끝낸다.
      1) docker compose up -d
      2) vLLM 컨테이너 health 상태가 healthy 가 될 때까지 대기 (기본 900초)
      3) python infra/scripts/warmup.py --once --nonce up-<시각>  (콜드 스타트 흡수)
    LiteLLM 은 vLLM healthy 이후에 뜨므로, 워밍업 전에 LiteLLM 이 200 을 줄 때까지
    짧게 재시도한다(최대 -GatewayTimeout 초).

    이 파일은 UTF-8 BOM 으로 저장한다. PowerShell 5.1 이 한글 주석을 파싱하지 못하는 문제를 막는다.

.PARAMETER SkipComposeUp
    docker compose up -d 를 건너뛴다. 다른 워커가 측정 중이라 컨테이너 재생성 위험을
    만들고 싶지 않을 때 쓴다(측정 창 보호). 대기+워밍업만 수행한다.

.PARAMETER VllmTimeout
    vLLM healthy 대기 상한(초). 기본 900.

.PARAMETER GatewayTimeout
    LiteLLM 준비 대기 상한(초). 기본 240.

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File infra\scripts\up.ps1

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File infra\scripts\up.ps1 -SkipComposeUp
#>
[CmdletBinding()]
param(
    [switch]$SkipComposeUp,
    [int]$VllmTimeout = 900,
    [int]$GatewayTimeout = 240
)

$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
# 콘솔 코드페이지가 CP949 인 환경에서도 리다이렉트 로그가 UTF-8 로 남게 한다.
try { [Console]::OutputEncoding = [System.Text.Encoding]::UTF8 } catch { }

$InfraDir = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$RepoRoot = Split-Path -Parent $InfraDir
$VllmContainer = 'local-llm-vllm'
$WarmupScript = Join-Path $InfraDir 'scripts\warmup.py'
$GatewayLiveness = 'http://127.0.0.1:14000/health/liveliness'

function Write-Step {
    param([string]$Message)
    $stamp = (Get-Date).ToString('yyyy-MM-ddTHH:mm:sszzz')
    Write-Host "[$stamp] $Message"
}

$startedAt = Get-Date
Write-Step "up.ps1 시작 (repo=$RepoRoot, skipComposeUp=$SkipComposeUp)"

if (-not $SkipComposeUp) {
    Write-Step '1/3 docker compose up -d'
    Push-Location $InfraDir
    try {
        & docker compose up -d
        if ($LASTEXITCODE -ne 0) { throw "docker compose up -d 실패 (exit $LASTEXITCODE)" }
    }
    finally {
        Pop-Location
    }
}
else {
    Write-Step '1/3 docker compose up -d 생략 (-SkipComposeUp)'
}

Write-Step "2/3 $VllmContainer healthy 대기 (상한 ${VllmTimeout}s)"
$deadline = (Get-Date).AddSeconds($VllmTimeout)
$healthy = $false
while ((Get-Date) -lt $deadline) {
    $state = (& docker inspect --format '{{if .State.Health}}{{.State.Health.Status}}{{else}}{{.State.Status}}{{end}}' $VllmContainer 2>$null)
    if ($state -eq 'healthy') { $healthy = $true; break }
    Start-Sleep -Seconds 5
}
if (-not $healthy) {
    throw "$VllmContainer 가 ${VllmTimeout}s 안에 healthy 가 되지 않았습니다. docker compose logs --tail 80 vllm 로 확인하세요."
}
$vllmReadyAt = Get-Date
Write-Step "vLLM healthy ($([int]($vllmReadyAt - $startedAt).TotalSeconds)s)"

Write-Step "LiteLLM 준비 대기 ($GatewayLiveness, 상한 ${GatewayTimeout}s)"
$gwDeadline = (Get-Date).AddSeconds($GatewayTimeout)
$gatewayReady = $false
while ((Get-Date) -lt $gwDeadline) {
    try {
        $resp = Invoke-WebRequest -Uri $GatewayLiveness -UseBasicParsing -TimeoutSec 5
        if ($resp.StatusCode -eq 200) { $gatewayReady = $true; break }
    }
    catch {
        Start-Sleep -Seconds 3
    }
}
if (-not $gatewayReady) {
    Write-Warning "LiteLLM 이 ${GatewayTimeout}s 안에 준비되지 않았습니다. 워밍업을 그대로 시도합니다."
}

$nonce = 'up-' + $vllmReadyAt.ToString('yyyyMMdd-HHmmss')
Write-Step "3/3 워밍업 1회 (nonce=$nonce)"
$warmupStart = Get-Date
& python $WarmupScript --once --nonce $nonce
$warmupExit = $LASTEXITCODE
$warmupMs = [int]((Get-Date) - $warmupStart).TotalMilliseconds

$finishedAt = Get-Date
Write-Step ("완료: warmup exit=$warmupExit, warmup=${warmupMs}ms, 전체=$([int]($finishedAt - $startedAt).TotalSeconds)s")
if ($warmupExit -ne 0) {
    throw "워밍업이 실패했습니다 (exit $warmupExit). LiteLLM 로그와 infra/.env 키 설정을 확인하세요."
}

[pscustomobject]@{
    started_at        = $startedAt.ToString('yyyy-MM-ddTHH:mm:sszzz')
    finished_at       = $finishedAt.ToString('yyyy-MM-ddTHH:mm:sszzz')
    skip_compose_up   = [bool]$SkipComposeUp
    vllm_healthy_sec  = [int]($vllmReadyAt - $startedAt).TotalSeconds
    warmup_nonce      = $nonce
    warmup_ms         = $warmupMs
    warmup_exit       = $warmupExit
    total_sec         = [int]($finishedAt - $startedAt).TotalSeconds
}
