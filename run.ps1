# One-click local runner for AI Code Error Finder (Windows PowerShell)
$ErrorActionPreference = "Stop"

if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    Write-Host "Python 3.10+ is required. Download it from https://www.python.org/downloads/" -ForegroundColor Red
    exit 1
}

if (-not (Test-Path "venv")) {
    Write-Host "Creating virtual environment..."
    python -m venv venv
}

Write-Host "Installing dependencies..."
.\venv\Scripts\python.exe -m pip install -q --upgrade pip
.\venv\Scripts\python.exe -m pip install -q -r requirements.txt

if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host ""
    Write-Host "Created .env from .env.example." -ForegroundColor Yellow
    Write-Host "Get a free Gemini API key at: https://aistudio.google.com/apikey" -ForegroundColor Cyan
    Write-Host "Paste it into .env (LLM_API_KEY=...) and re-run .\run.ps1" -ForegroundColor Yellow
    exit 0
}

$envText = Get-Content ".env" -Raw
if ($envText -match "your_gemini_api_key_here" -or $envText -notmatch "LLM_API_KEY=\S+") {
    Write-Host "Please paste your Gemini API key into .env (https://aistudio.google.com/apikey) first." -ForegroundColor Yellow
    exit 1
}

Write-Host "Starting AI Code Error Finder at http://127.0.0.1:8001 ..." -ForegroundColor Green
Start-Process "http://127.0.0.1:8001"
.\venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8001 --reload
