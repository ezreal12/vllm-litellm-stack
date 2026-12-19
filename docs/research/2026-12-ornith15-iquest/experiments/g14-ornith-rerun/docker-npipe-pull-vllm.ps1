#Requires -Version 5.1
<#
docker-npipe-pull-vllm.ps1
Pull vllm/vllm-openai:v0.20.2 from the Docker Desktop Linux engine over the
Windows named pipe HTTP API.
  - No `docker pull`, no global docker config read/write.
  - X-Registry-Auth: e30= ("{}" base64url) = anonymous registry auth.
Writes the raw responses to raw/npipe-pull-vllm.log and a summary to stdout.
#>
param(
    [string]$PipeName = 'dockerDesktopLinuxEngine',
    [string]$Image    = 'vllm/vllm-openai',
    [string]$Tag      = 'v0.20.2'
)

$ErrorActionPreference = 'Stop'

$root    = $PSScriptRoot
$rawDir  = Join-Path $root 'raw'
$logPath = Join-Path $rawDir 'npipe-pull-vllm.log'
if (-not (Test-Path $rawDir)) { New-Item -ItemType Directory -Path $rawDir | Out-Null }

$log = New-Object System.Collections.Generic.List[string]

function Write-LogLine([string]$line) {
    $script:log.Add($line)
    Write-Host $line
}

function Invoke-DockerPipe {
    param(
        [string]$PipeName,
        [string]$Method,
        [string]$Path,
        [string[]]$Headers = @(),
        [int]$ConnectTimeoutMs = 10000,
        [scriptblock]$OnBodyLine
    )

    $pipe = [System.IO.Pipes.NamedPipeClientStream]::new('.', $PipeName, [System.IO.Pipes.PipeDirection]::InOut)
    try {
        $pipe.Connect($ConnectTimeoutMs)

        $sb = [System.Text.StringBuilder]::new()
        [void]$sb.Append("$Method $Path HTTP/1.1`r`n")
        [void]$sb.Append("Host: localhost`r`n")
        foreach ($h in $Headers) { [void]$sb.Append("$h`r`n") }
        [void]$sb.Append("Connection: close`r`n`r`n")

        $req = [System.Text.Encoding]::ASCII.GetBytes($sb.ToString())
        $pipe.Write($req, 0, $req.Length)
        $pipe.Flush()

        $reader = [System.IO.StreamReader]::new($pipe, [System.Text.Encoding]::UTF8)

        $statusLine = $reader.ReadLine()
        $respHeaders = New-Object System.Collections.Generic.List[string]
        while ($true) {
            $line = $reader.ReadLine()
            if ($null -eq $line -or $line -eq '') { break }
            $respHeaders.Add($line)
        }

        $bodyLines = New-Object System.Collections.Generic.List[string]
        while (($line = $reader.ReadLine()) -ne $null) {
            if ($OnBodyLine) { & $OnBodyLine $line } else { $bodyLines.Add($line) }
        }

        return [pscustomobject]@{
            StatusLine = $statusLine
            Headers    = $respHeaders
            BodyLines  = $bodyLines
        }
    }
    finally {
        $pipe.Dispose()
    }
}

$started = Get-Date
Write-LogLine "# docker-npipe-pull-vllm.ps1"
Write-LogLine "# started: $($started.ToString('o'))"
Write-LogLine "# pipe: \\.\pipe\$PipeName"
Write-LogLine "# image: $Image`:$Tag"
Write-LogLine ""

# --- 1) GET /version ---------------------------------------------------------
Write-LogLine "=== GET /version ==="
$version = Invoke-DockerPipe -PipeName $PipeName -Method 'GET' -Path '/version'
Write-LogLine "STATUS: $($version.StatusLine)"
foreach ($h in $version.Headers) { Write-LogLine "H: $h" }
$versionBody = ($version.BodyLines -join "`n")
Write-LogLine "BODY: $versionBody"
$apiVersion = $null
if ($versionBody -match '"ApiVersion"\s*:\s*"([^"]+)"') { $apiVersion = $Matches[1] }
Write-LogLine "APIVERSION: $apiVersion"
Write-LogLine ""

# --- 2) POST /images/create --------------------------------------------------
Write-LogLine "=== POST /images/create?fromImage=$Image&tag=$Tag ==="
$script:lineCount  = 0
$errorLines = New-Object System.Collections.Generic.List[string]
$pull = Invoke-DockerPipe -PipeName $PipeName -Method 'POST' `
    -Path "/images/create?fromImage=$Image&tag=$Tag" `
    -Headers @('X-Registry-Auth: e30=', 'Content-Length: 0') `
    -OnBodyLine {
        param($line)
        $script:lineCount++
        $script:log.Add($line)
        if ($line -match '"error"') { $script:errorLines.Add($line) }
    }
$pullStatus = $pull.StatusLine
Write-LogLine "STATUS: $pullStatus"
Write-LogLine "BODY_LINES: $script:lineCount"
Write-LogLine "ERROR_LINES: $($errorLines.Count)"
foreach ($e in $errorLines) { Write-LogLine "ERR: $e" }

$finished = Get-Date
Write-LogLine ""
Write-LogLine "# finished: $($finished.ToString('o')) elapsed_s: $([int]($finished - $started).TotalSeconds)"
Write-LogLine "# result: version=$($version.StatusLine) apiversion=$apiVersion pull=$pullStatus errors=$($errorLines.Count)"

Set-Content -Path $logPath -Value $log -Encoding UTF8

Write-Host ""
Write-Host "SUMMARY"
Write-Host "  version status : $($version.StatusLine)"
Write-Host "  ApiVersion     : $apiVersion"
Write-Host "  pull status    : $pullStatus"
Write-Host "  pull lines     : $script:lineCount"
Write-Host "  error lines    : $($errorLines.Count)"
Write-Host "  log            : $logPath"

if ($version.StatusLine -notmatch '200' -or $pullStatus -notmatch '200' -or $errorLines.Count -gt 0) {
    exit 1
}
