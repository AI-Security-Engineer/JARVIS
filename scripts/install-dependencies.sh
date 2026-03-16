#!/bin/bash
# JARVIS Dependency Installation Script
# Installs all required Python and Node.js dependencies

set -e

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

echo "=========================================="
echo "JARVIS Dependency Installation"
echo "=========================================="
echo ""

# Install Python dependencies
echo "Installing Python dependencies..."
if command -v pip3 &> /dev/null; then
    pip3 install -r "$ROOT_DIR/requirements.txt"
    echo "✓ Python dependencies installed"
else
    echo "❌ pip3 not found. Please install Python 3 with pip."
    exit 1
fi

# Install Node.js dependencies
echo ""
echo "Installing Node.js dependencies..."
if command -v npm &> /dev/null; then
    cd "$ROOT_DIR"
    npm install
    echo "✓ Node.js dependencies installed"
else
    echo "⚠ npm not found. Skipping Node.js dependencies."
    echo "  Install manually: npm install -g @mermaid-js/mermaid-cli"
fi

echo ""
echo "=========================================="
echo "Installation Complete"
echo "=========================================="
echo ""
echo "Verify installation:"
echo "  ./scripts/check-env.sh"
