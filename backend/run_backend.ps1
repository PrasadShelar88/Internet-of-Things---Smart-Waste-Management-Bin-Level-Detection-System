Set-Location $PSScriptRoot

Write-Host "Starting Smart Waste Management Backend..." -ForegroundColor Cyan

if (!(Test-Path ".venv")) {
    Write-Host "Creating virtual environment..."
    python -m venv .venv
}

& ".\.venv\Scripts\Activate.ps1"

Write-Host "Installing requirements..."
python -m pip install --upgrade pip
pip install -r requirements.txt

Write-Host ""
Write-Host "Backend running at: http://127.0.0.1:8000" -ForegroundColor Green
Write-Host "API docs:           http://127.0.0.1:8000/docs" -ForegroundColor Green
Write-Host "Keep this window open while using the frontend."
Write-Host ""

python main.py
