# PowerShell script to activate JARVIS virtual environment
# Usage: .\Automation\activate-venv.ps1

$JARVIS_ROOT = Split-Path -Parent $PSScriptRoot
$VENV_ACTIVATE = Join-Path $JARVIS_ROOT "venv" "bin" "Activate.ps1"

if (Test-Path $VENV_ACTIVATE) {
    Write-Host "Activating JARVIS virtual environment..." -ForegroundColor Green
    & $VENV_ACTIVATE
    Write-Host "✅ Virtual environment activated" -ForegroundColor Green
    Write-Host ""
    Write-Host "You can now run Playwright scripts:" -ForegroundColor Cyan
    Write-Host "  python3 Automation\github-oauth-playwright.py work" -ForegroundColor Yellow
    Write-Host "  python3 Automation\github-oauth-playwright.py personal" -ForegroundColor Yellow
} else {
    Write-Host "❌ Virtual environment not found at: $VENV_ACTIVATE" -ForegroundColor Red
    Write-Host "Creating virtual environment..." -ForegroundColor Yellow

    # Create venv
    Set-Location $JARVIS_ROOT
    python3 -m venv venv

    # Activate it
    & (Join-Path $JARVIS_ROOT "venv" "bin" "Activate.ps1")

    # Install Playwright
    Write-Host "Installing Playwright..." -ForegroundColor Yellow
    pip install playwright
    playwright install chromium

    Write-Host "✅ Virtual environment created and Playwright installed" -ForegroundColor Green
}
