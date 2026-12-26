# 确保 lceda-pro 的 MCP HTTP 服务在跑（默认 3030）。
# 注意：本脚本只保证服务端在跑；客户端侧 mcp.json 变更需按客户端要求重新加载。
$ErrorActionPreference = 'SilentlyContinue'
$port = 3030

function Test-Mcp {
    param([int]$Port)
    try {
        $body = '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"probe","version":"1.0"}}}'
        $r = Invoke-WebRequest -Uri "http://127.0.0.1:$Port/mcp" -Method POST -ContentType 'application/json' -Body $body -TimeoutSec 4 -UseBasicParsing
        return ($r.StatusCode -eq 200 -and $r.Content -match 'JLCEDA')
    } catch { return $false }
}

if (Test-Mcp -Port $port) { Write-Output "mcp already running on $port"; exit 0 }

$exe = $env:LCEDA_PRO_EXE
if (-not $exe -or -not (Test-Path -LiteralPath $exe)) {
    $cmd = Get-Command lceda-pro -ErrorAction SilentlyContinue
    if ($cmd) { $exe = $cmd.Source }
}
if (-not $exe -or -not (Test-Path -LiteralPath $exe)) {
    foreach ($candidate in @(
        (Join-Path $env:ProgramFiles 'lceda-pro\lceda-pro.exe'),
        (Join-Path $env:ProgramFiles 'EasyEDA Pro\easyeda-pro.exe'),
        (Join-Path $env:LOCALAPPDATA 'Programs\lceda-pro\lceda-pro.exe')
    )) { if (Test-Path -LiteralPath $candidate) { $exe = $candidate; break } }
}
if (-not $exe -or -not (Test-Path -LiteralPath $exe)) { Write-Output 'lceda-pro.exe not found; set LCEDA_PRO_EXE or add lceda-pro to PATH'; exit 1 }
Start-Process -FilePath $exe -ArgumentList '--mcp','http','--port',"$port" -WindowStyle Hidden | Out-Null
Start-Sleep -Seconds 6

if (Test-Mcp -Port $port) { Write-Output "started on $port"; exit 0 }
Write-Output 'mcp failed to start'
exit 1
