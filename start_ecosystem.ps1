# GoodSpace Ecosystem - Unified Multi-Dashboard Launcher
# Launches the Backend, GoodSpace Customer Storefront, and ResolveAI Admin Dashboard on separate URLs

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "       GoodSpace Ecosystem Multi-Dashboard Launcher      " -ForegroundColor Green
Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Starting services on dedicated URLs:" -ForegroundColor Yellow
Write-Host "  1. Backend API:             http://localhost:8000 (Docs: http://localhost:8000/docs)" -ForegroundColor White
Write-Host "  2. GoodSpace Storefront:    http://localhost:5173" -ForegroundColor White
Write-Host "  3. ResolveAI Dashboard:     http://localhost:5174" -ForegroundColor White
Write-Host ""

$rootPath = $PSScriptRoot

# 1. Start Backend API in a new PowerShell window
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$rootPath\backend'; Write-Host 'Starting Canonical FastAPI Backend on http://localhost:8000...' -ForegroundColor Cyan; .\venv\Scripts\uvicorn.exe app.main:app --host 127.0.0.1 --port 8000 --reload"

# 2. Start GoodSpace Customer Storefront in a new PowerShell window
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$rootPath\GoodSpace\Goodspace'; Write-Host 'Starting GoodSpace Storefront on http://localhost:5173...' -ForegroundColor Green; npm run dev"

# 3. Start ResolveAI Admin Intelligence Dashboard in a new PowerShell window
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$rootPath\ResolveAI\frontend'; Write-Host 'Starting ResolveAI Admin Dashboard on http://localhost:5174...' -ForegroundColor Magenta; npm run dev"

Write-Host "All 3 services have been launched in separate terminal windows." -ForegroundColor Green
