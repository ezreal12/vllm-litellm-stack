# docker-npipe-pull-sglang.ps1
# Pull lmsysorg/sglang:v0.5.9 by talking to the Docker daemon over its Windows npipe
# (\\.\pipe\dockerDesktopLinuxEngine) with plain HTTP/1.1 on a .NET NamedPipeClientStream.
# No docker CLI, no global ~/.docker/config.json or C:\config.json access.
# 1) GET /version  -> expect 200 + ApiVersion
# 2) POST /images/create?fromImage=lmsysorg/sglang&tag=v0.5.9 with X-Registry-Auth: e30= ({}), Content-Length: 0, Connection: close
# Raw response is written to raw/npipe-pull-sglang.log.
#requires -Version 5.1
$ErrorActionPreference = 'Stop'

$root    = Split-Path -Parent $MyInvocation.MyCommand.Path
$logDir  = Join-Path $root 'raw'
$logPath = Join-Path $logDir 'npipe-pull-sglang.log'
if (-not (Test-Path $logDir)) { New-Item -ItemType Directory -Force -Path $logDir | Out-Null }
if (Test-Path $logPath) { Remove-Item -Force $logPath }

$utf8 = New-Object System.Text.UTF8Encoding($false)
function Log([string]$t) { [System.IO.File]::AppendAllText($logPath, $t + "`r`n", $utf8) }

$pipeName    = 'dockerDesktopLinuxEngine'
$image       = 'lmsysorg/sglang'
$tag         = 'v0.5.9'
$pullBudgetS = 1500   # keep the whole task under the 30 min limit

function New-Pipe {
    $p = New-Object System.IO.Pipes.NamedPipeClientStream('.', $pipeName, [System.IO.Pipes.PipeDirection]::InOut, [System.IO.Pipes.PipeOptions]::None)
    $p.Connect(10000)
    return $p
}

function Send-Request($stream, [string]$req) {
    $bytes = [System.Text.Encoding]::ASCII.GetBytes($req)
    $stream.Write($bytes, 0, $bytes.Length)
    $stream.Flush()
}

function Read-Byte($stream, [int]$msTimeout) {
    $buf  = New-Object byte[] 1
    $task = $stream.ReadAsync($buf, 0, 1)
    if (-not $task.Wait($msTimeout)) { throw "read timeout after $msTimeout ms" }
    if ($task.Result -eq 0) { return -1 }
    return [int]$buf[0]
}

function Read-Line($stream, [int]$msTimeout) {
    $sb = New-Object System.Text.StringBuilder
    while ($true) {
        $b = Read-Byte $stream $msTimeout
        if ($b -lt 0) { break }
        if ($b -eq 13) { continue }
        if ($b -eq 10) { break }
        [void]$sb.Append([char]$b)
    }
    return $sb.ToString()
}

function Read-Block($stream, [int]$max, [int]$msTimeout) {
    $buf  = New-Object byte[] $max
    $task = $stream.ReadAsync($buf, 0, $max)
    if (-not $task.Wait($msTimeout)) { throw "read timeout after $msTimeout ms" }
    if ($task.Result -eq 0) { return $null }
    $n   = $task.Result
    $out = New-Object byte[] $n
    [Array]::Copy($buf, $out, $n)
    return ,$out
}

function Read-HeaderBlock($stream, [int]$msTimeout) {
    $sb = New-Object System.Text.StringBuilder
    $prev3 = @(0, 0, 0)
    while ($true) {
        $b = Read-Byte $stream $msTimeout
        if ($b -lt 0) { break }
        [void]$sb.Append([char]$b)
        if ($b -eq 10 -and $prev3[0] -eq 13 -and $prev3[1] -eq 10 -and $prev3[2] -eq 13) { break }
        $prev3[2] = $prev3[1]; $prev3[1] = $prev3[0]; $prev3[0] = $b
    }
    return $sb.ToString()
}

$exitCode = 1
$startTime = Get-Date
try {
    Log ("# npipe HTTP pull probe  {0:yyyy-MM-dd HH:mm:ss}" -f $startTime)
    Log "# pipe: \\.\pipe\$pipeName"
    Log "# image: ${image}:$tag"

    # ---------- 1) GET /version ----------
    $p = New-Pipe
    $req = "GET /version HTTP/1.1`r`nHost: docker`r`nConnection: close`r`n`r`n"
    Log "## REQUEST: GET /version HTTP/1.1 (Host: docker, Connection: close)"
    Send-Request $p $req
    $hdr = Read-HeaderBlock $p 10000
    $verBody = New-Object System.Text.StringBuilder
    while ($true) {
        $blk = Read-Block $p 4096 10000
        if ($null -eq $blk) { break }
        [void]$verBody.Append([System.Text.Encoding]::UTF8.GetString($blk))
    }
    $p.Dispose()
    Log "## RESPONSE GET /version"
    Log ($hdr.TrimEnd())
    Log $verBody.ToString()
    $statusLine = ($hdr -split "`r`n")[0]
    $apiVersion = ([regex]::Match($hdr, '(?im)^Api-?Version:\s*(.+)$')).Groups[1].Value.Trim()
    Log "# /version status: $statusLine ; ApiVersion: $apiVersion"
    if ($statusLine -notmatch ' 200 ') { throw "GET /version did not return 200: $statusLine" }

    # ---------- 2) POST /images/create ----------
    $p = New-Pipe
    $req = "POST /images/create?fromImage=$image&tag=$tag HTTP/1.1`r`n" +
           "Host: docker`r`n" +
           "X-Registry-Auth: e30=`r`n" +
           "Content-Length: 0`r`n" +
           "Connection: close`r`n`r`n"
    Log ""
    Log "## REQUEST: POST /images/create?fromImage=$image&tag=$tag"
    Log "## headers: Host: docker | X-Registry-Auth: e30= | Content-Length: 0 | Connection: close"
    Send-Request $p $req

    $hdr = Read-HeaderBlock $p 120000
    Log "## RESPONSE HEADER"
    Log ($hdr.TrimEnd())
    $statusLine = ($hdr -split "`r`n")[0]
    if ($statusLine -notmatch ' 200 ') { throw "POST /images/create did not return 200: $statusLine" }
    $chunked = $hdr -match '(?im)^Transfer-Encoding:\s*chunked'

    # ---------- stream body ----------
    $acc          = New-Object System.Text.StringBuilder
    $bytesTotal   = [long]0
    $lastProgress = @{}
    $success      = $false
    $errMsg       = $null
    $pullStart    = Get-Date

    function Handle-Line([string]$line) {
        if ([string]::IsNullOrWhiteSpace($line)) { return }
        if ($line -match '"error"') {
            Log "ERROR LINE: $line"
            $script:errMsg = $line
            return
        }
        if ($line -match '"status":"(Status: )?Downloaded newer image' -or $line -match '"status":"Image is up to date') {
            Log $line
            $script:success = $true
            return
        }
        $m = [regex]::Match($line, '"status":"([^"]*)"')
        if ($m.Success -and $m.Groups[1].Value -in @('Downloading', 'Extracting', 'Verifying Checksum', 'Download complete', 'Pulling fs layer', 'Waiting', 'Extracting')) {
            $id = ([regex]::Match($line, '"id":"([^"]*)"')).Groups[1].Value
            $now = Get-Date
            $key = "$id"
            if ($lastProgress.ContainsKey($key) -and ($now - $lastProgress[$key]).TotalSeconds -lt 5) { return }
            $lastProgress[$key] = $now
        }
        Log $line
    }

    function Feed-Text([string]$text) {
        [void]$script:acc.Append($text)
        while ($true) {
            $s = $script:acc.ToString()
            $nl = $s.IndexOf("`n")
            if ($nl -lt 0) { break }
            $line = $s.Substring(0, $nl).TrimEnd("`r")
            [void]$script:acc.Remove(0, $nl + 1)
            Handle-Line $line
        }
    }

    if ($chunked) {
        while ($true) {
            $sizeLine = (Read-Line $p 120000).Trim()
            if (-not $sizeLine) { continue }
            $size = [Convert]::ToInt64(($sizeLine.Split(';')[0]), 16)
            if ($size -eq 0) {
                while ((Read-Line $p 10000) -ne '') { }
                break
            }
            $remaining = $size
            while ($remaining -gt 0) {
                $want = [int][Math]::Min([long]$remaining, [long]65536)
                $blk  = Read-Block $p $want 120000
                if ($null -eq $blk) { throw "unexpected EOF inside chunk ($remaining bytes missing)" }
                $remaining -= $blk.Length
                $bytesTotal += $blk.Length
                Feed-Text ([System.Text.Encoding]::UTF8.GetString($blk))
            }
            Read-Line $p 10000 | Out-Null   # trailing CRLF
            if (((Get-Date) - $pullStart).TotalSeconds -gt $pullBudgetS) { throw "pull budget ($pullBudgetS s) exceeded" }
        }
    } else {
        while ($true) {
            $blk = Read-Block $p 65536 120000
            if ($null -eq $blk) { break }
            $bytesTotal += $blk.Length
            Feed-Text ([System.Text.Encoding]::UTF8.GetString($blk))
            if (((Get-Date) - $pullStart).TotalSeconds -gt $pullBudgetS) { throw "pull budget ($pullBudgetS s) exceeded" }
        }
    }
    if ($acc.Length -gt 0) { Handle-Line ($acc.ToString().TrimEnd("`r")) }
    $p.Dispose()

    $elapsed = ((Get-Date) - $pullStart).TotalSeconds
    Log "# pull stream ended: bytes=$bytesTotal elapsed_s=$([math]::Round($elapsed,1)) success=$success error=$errMsg"
    if ($success -and -not $errMsg) { $exitCode = 0 }
    else { throw "pull did not report success (error=$errMsg)" }
}
catch {
    Log "# EXCEPTION: $($_.Exception.Message)"
    $exitCode = 1
}
finally {
    Log ("# total elapsed_s={0}" -f [math]::Round(((Get-Date) - $startTime).TotalSeconds, 1))
}
exit $exitCode
