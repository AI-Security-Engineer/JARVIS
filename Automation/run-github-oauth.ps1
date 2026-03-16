# PowerShell script to run GitHub OAuth with Playwright
# Usage: .\Automation\run-github-oauth.ps1 [work|personal]

param(
    [Parameter(Mandatory=$true)]
    [ValidateSet("work", "personal")]
    [string]$AccountType
)

$JARVIS_ROOT = Split-Path -Parent $PSScriptRoot
$VENV_ACTIVATE = Join-Path $JARVIS_ROOT "venv" "bin" "Activate.ps1"
$SCRIPT = Join-Path $JARVIS_ROOT "Automation" "github-oauth-playwright.py"

# Activate venv
if (Test-Path $VENV_ACTIVATE) {
    Write-Host "Activating virtual environment..." -ForegroundColor Green
    & $VENV_ACTIVATE
} else {
    Write-Host "❌ Virtual environment not found. Run: .\Automation\activate-venv.ps1" -ForegroundColor Red
    exit 1
}

# Run the script
Write-Host "Running GitHub OAuth for $AccountType account..." -ForegroundColor Cyan
python3 $SCRIPT $AccountType
