#!/bin/bash
# Linux/macOS script to activate JARVIS virtual environment
# Usage: source Automation/activate-venv.sh
# Or: . Automation/activate-venv.sh
# JARVIS prefers uv where possible (faster than pip/venv). Falls back to python3 -m venv + pip.

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
JARVIS_ROOT="$(dirname "$SCRIPT_DIR")"
# Prefer .venv (uv-style) then venv (legacy)
VENV_ACTIVATE="$JARVIS_ROOT/.venv/bin/activate"
if [ ! -f "$VENV_ACTIVATE" ]; then
  VENV_ACTIVATE="$JARVIS_ROOT/venv/bin/activate"
fi

if [ -f "$VENV_ACTIVATE" ]; then
    echo "✅ Activating JARVIS virtual environment..."
    source "$VENV_ACTIVATE"
    echo "✅ Virtual environment activated"
    echo ""
    echo "You can now run Playwright scripts:"
    echo "  python3 Automation/github-oauth-playwright.py work"
    echo "  python3 Automation/github-oauth-playwright.py personal"
else
    echo "❌ Virtual environment not found."
    echo "Creating virtual environment (prefer uv if available)..."

    cd "$JARVIS_ROOT"
    if command -v uv &>/dev/null; then
      uv venv .venv
      source "$JARVIS_ROOT/.venv/bin/activate"
      uv pip install -r requirements.txt
      uv pip install playwright
    else
      python3 -m venv venv
      source "$JARVIS_ROOT/venv/bin/activate"
      pip install -r requirements.txt
      pip install playwright
    fi
    playwright install chromium

    echo "✅ Virtual environment created and Playwright installed"
fi
