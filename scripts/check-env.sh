#!/bin/bash
# JARVIS Environment Verification Script
# Checks that all required dependencies are installed and accessible

set -e

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ERRORS=0
WARNINGS=0

echo "=========================================="
echo "JARVIS Environment Verification"
echo "=========================================="
echo ""

# Check Python
echo "Checking Python..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
    echo "  ✓ Python3 found: $PYTHON_VERSION"
else
    echo "  ✗ Python3 not found"
    ((ERRORS++))
fi

# Check Python packages
echo ""
echo "Checking Python packages..."
if python3 -c "import docx" 2>/dev/null; then
    echo "  ✓ python-docx installed"
else
    echo "  ✗ python-docx not installed (pip install python-docx)"
    ((ERRORS++))
fi

if python3 -c "import markdown" 2>/dev/null; then
    echo "  ✓ markdown installed"
else
    echo "  ✗ markdown not installed (pip install markdown)"
    ((ERRORS++))
fi

if python3 -c "import yaml" 2>/dev/null; then
    echo "  ✓ PyYAML installed"
else
    echo "  ✗ PyYAML not installed (pip install PyYAML)"
    ((ERRORS++))
fi

# Check JARVIS time utility
echo ""
echo "Checking JARVIS utilities..."
if python3 "$ROOT_DIR/Automation/get_current_time.py" date &> /dev/null; then
    CURRENT_DATE=$(python3 "$ROOT_DIR/Automation/get_current_time.py" date)
    echo "  ✓ JARVIS time utility working (current date: $CURRENT_DATE)"
else
    echo "  ✗ JARVIS time utility not working"
    ((ERRORS++))
fi

# Check Node.js (optional but recommended)
echo ""
echo "Checking Node.js (optional for mermaid diagrams)..."
if command -v node &> /dev/null; then
    NODE_VERSION=$(node --version)
    echo "  ✓ Node.js found: $NODE_VERSION"

    # Check mermaid-cli
    if command -v mmdc &> /dev/null; then
        MERMAID_VERSION=$(mmdc --version 2>&1 | head -n1 || echo "unknown")
        echo "  ✓ mermaid-cli installed: $MERMAID_VERSION"
    elif command -v npx &> /dev/null; then
        echo "  ⚠ mermaid-cli not globally installed (will use npx)"
        ((WARNINGS++))
    else
        echo "  ⚠ mermaid-cli not found (npm install -g @mermaid-js/mermaid-cli)"
        ((WARNINGS++))
    fi
else
    echo "  ⚠ Node.js not found (optional, but required for mermaid diagram rendering)"
    ((WARNINGS++))
fi

# Summary
echo ""
echo "=========================================="
echo "Verification Summary"
echo "=========================================="
echo "Errors:   $ERRORS"
echo "Warnings: $WARNINGS"
echo ""

if [ $ERRORS -eq 0 ]; then
    if [ $WARNINGS -eq 0 ]; then
        echo "✅ All checks passed!"
        exit 0
    else
        echo "⚠️  All required checks passed, but some optional components are missing"
        exit 0
    fi
else
    echo "❌ Some required components are missing. Please install them before using JARVIS."
    exit 1
fi
