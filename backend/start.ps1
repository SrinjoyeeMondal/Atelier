# Quick start script for Windows PowerShell

Write-Host "=== Gamma Backend Quick Start ===" -ForegroundColor Cyan

# Check if .env exists
if (-not (Test-Path ".env")) {
    Write-Host "Creating .env file from template..." -ForegroundColor Yellow
    Copy-Item ".env.example" ".env"
    Write-Host "⚠️  Please edit .env and add your API keys!" -ForegroundColor Red
    Write-Host ""
}

# Check if virtual environment exists
if (-not (Test-Path "venv")) {
    Write-Host "Creating virtual environment..." -ForegroundColor Yellow
    python -m venv venv
}

# Activate virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
& .\venv\Scripts\Activate.ps1

# Install dependencies
Write-Host "Installing dependencies..." -ForegroundColor Yellow
pip install -r requirements.txt

# Create required directories
Write-Host "Creating upload and export directories..." -ForegroundColor Yellow
New-Item -ItemType Directory -Force -Path "uploads", "exports" | Out-Null

# Check database setup
Write-Host ""
Write-Host "⚠️  Database Setup Required:" -ForegroundColor Yellow
Write-Host "1. Create a PostgreSQL database"
Write-Host "2. Update DATABASE_URL in .env"
Write-Host "3. Run: alembic upgrade head"
Write-Host ""

# Ask if ready to start
$ready = Read-Host "Start the server now? (y/n)"
if ($ready -eq "y" -or $ready -eq "Y") {
    Write-Host ""
    Write-Host "Starting server..." -ForegroundColor Green
    Write-Host "API: http://localhost:8000" -ForegroundColor Cyan
    Write-Host "Docs: http://localhost:8000/docs" -ForegroundColor Cyan
    Write-Host ""
    python main.py
} else {
    Write-Host ""
    Write-Host "To start manually, run:" -ForegroundColor Cyan
    Write-Host "  python main.py"
    Write-Host ""
}
