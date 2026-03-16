#!/bin/bash
# Setup Playwright for JARVIS
# Installs Playwright in the JARVIS virtual environment

set -e

JARVIS_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VENV_DIR="$JARVIS_ROOT/venv"

echo "JARVIS Playwright Setup"
echo "======================"
echo ""

# Check if venv exists
if [ ! -d "$VENV_DIR" ]; then
    echo "Creating virtual environment..."
    cd "$JARVIS_ROOT"
    python3 -m venv venv
    echo "✅ Virtual environment created"
fi

# Activate venv
echo "Activating virtual environment..."
source "$VENV_DIR/bin/activate"

# Install Playwright
echo "Installing Playwright..."
pip install playwright

# Install Chromium browser
echo "Installing Chromium browser..."
playwright install chromium

# Verify installation
echo ""
echo "Verifying installation..."
python3 -c "from playwright.sync_api import sync_playwright; print('✅ Playwright installed successfully')" || {
    echo "❌ Playwright verification failed"
    exit 1
}

echo ""
echo "✅ Playwright setup complete!"
echo ""
echo "To use Playwright scripts, activate the venv first:"
echo "  source venv/bin/activate"
echo ""
echo "Or run scripts with:"
echo "  source venv/bin/activate && python3 Automation/github-oauth-playwright.py [work|personal]"
