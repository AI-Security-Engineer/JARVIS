#!/bin/bash
# Linux/macOS script to run GitHub OAuth with Playwright
# Usage: ./Automation/run-github-oauth.sh [work|personal]

if [ $# -eq 0 ]; then
    echo "Usage: $0 [work|personal]"
    exit 1
fi

ACCOUNT_TYPE="$1"

if [ "$ACCOUNT_TYPE" != "work" ] && [ "$ACCOUNT_TYPE" != "personal" ]; then
    echo "❌ Invalid account type. Must be 'work' or 'personal'"
    exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
JARVIS_ROOT="$(dirname "$SCRIPT_DIR")"
VENV_ACTIVATE="$JARVIS_ROOT/venv/bin/activate"
SCRIPT="$JARVIS_ROOT/Automation/github-oauth-playwright.py"

# Activate venv
if [ -f "$VENV_ACTIVATE" ]; then
    echo "Activating virtual environment..."
    source "$VENV_ACTIVATE"
else
    echo "❌ Virtual environment not found. Run: source Automation/activate-venv.sh"
    exit 1
fi

# Run the script
echo "Running GitHub OAuth for $ACCOUNT_TYPE account..."
python3 "$SCRIPT" "$ACCOUNT_TYPE"
