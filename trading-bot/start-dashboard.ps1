# Quick Dashboard Launcher for Windows PowerShell
# Usage: .\start-dashboard.ps1

Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "   Ichimoku Trading Bot - Dashboard Launcher" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# Navigate to script directory
$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $scriptPath

# Check if dashboard.py exists
if (-not (Test-Path "dashboard.py")) {
    Write-Host "ERROR: dashboard.py not found in $scriptPath" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host "Starting Flask dashboard server..." -ForegroundColor Yellow
Write-Host ""
Write-Host "Dashboard URL: http://127.0.0.1:5000" -ForegroundColor Green
Write-Host ""
Write-Host "Features:" -ForegroundColor Cyan
Write-Host "  • Real-time price charts with Ichimoku Cloud"
Write-Host "  • Live trading signals and analysis"
Write-Host "  • Sentiment analysis display"
Write-Host "  • Trade history and statistics"
Write-Host "  • Support/resistance levels"
Write-Host "  • Start/Stop bot controls"
Write-Host ""
Write-Host "Waiting for server to initialize..." -ForegroundColor Yellow
Start-Sleep -Seconds 2

# Try to open browser
try {
    Write-Host "Opening browser..." -ForegroundColor Yellow
    Start-Process "http://127.0.0.1:5000"
    Start-Sleep -Seconds 2
} catch {
    Write-Host "Could not open browser automatically" -ForegroundColor Yellow
    Write-Host "Please navigate to http://127.0.0.1:5000 manually" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "Starting dashboard server (Press CTRL+C to stop)..." -ForegroundColor Yellow
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# Start dashboard
try {
    python dashboard.py
} catch {
    Write-Host ""
    Write-Host "ERROR: Failed to start dashboard" -ForegroundColor Red
    Write-Host $_.Exception.Message
    Read-Host "Press Enter to exit"
    exit 1
}
