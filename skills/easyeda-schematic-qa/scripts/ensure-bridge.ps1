# 确保 easyeda-api Bridge 服务在跑（端口 49620-49629）。
# 用法: powershell -NoProfile -ExecutionPolicy Bypass -File ensure-bridge.ps1
$ErrorActionPreference = 'SilentlyContinue'
$skill = if ($env:EASYEDA_API_SKILL_DIR) { $env:EASYEDA_API_SKILL_DIR } else { Join-Path $PSScriptRoot '..\..\easyeda-api' }
$server = Join-Path $skill 'scripts\bridge-server.mjs'

# 1) 已在跑？
foreach ($p in 49620..49629) {
    try {
        $r = Invoke-WebRequest -Uri "http://localhost:$p/health" -TimeoutSec 2 -UseBasicParsing
        if ($r.Content -match '"easyeda-bridge"') {
            Write-Output "bridge already running on $p : $($r.Content)"
            exit 0
        }
    } catch { }
}

# 2) 启动
if (-not (Test-Path $server)) { Write-Output "bridge-server.mjs not found: $server"; exit 1 }
if (-not (Test-Path (Join-Path $skill 'node_modules'))) {
    Push-Location $skill
    npm install --silent 2>&1 | Out-Null
    Pop-Location
}
Start-Process -FilePath 'node' -ArgumentList "`"$server`"" -WorkingDirectory $skill -WindowStyle Hidden | Out-Null
Start-Sleep -Seconds 4

# 3) 复核
foreach ($p in 49620..49629) {
    try {
        $r = Invoke-WebRequest -Uri "http://localhost:$p/health" -TimeoutSec 2 -UseBasicParsing
        if ($r.Content -match '"easyeda-bridge"') {
            Write-Output "started on $p : $($r.Content)"
            exit 0
        }
    } catch { }
}
Write-Output 'bridge failed to start'
exit 1
