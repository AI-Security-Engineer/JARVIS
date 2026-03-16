#!/usr/bin/env bash
# ============================================================================
# JARVIS Installation Script for Debian-based Linux Systems
# Supports: Kali Linux (bare metal), Kali Linux (WSL2), Ubuntu, Debian
#
# Usage: ./scripts/install-jarvis-debian.sh [--skip-system] [--skip-python] [--skip-node]
# ============================================================================

set -euo pipefail

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Get script directory and JARVIS root
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
JARVIS_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

# Flags
SKIP_SYSTEM=false
SKIP_PYTHON=false
SKIP_NODE=false

# Parse arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        --skip-system)
            SKIP_SYSTEM=true
            shift
            ;;
        --skip-python)
            SKIP_PYTHON=true
            shift
            ;;
        --skip-node)
            SKIP_NODE=true
            shift
            ;;
        *)
            echo -e "${RED}Unknown option: $1${NC}"
            exit 1
            ;;
    esac
done

# ============================================================================
# Detection Functions
# ============================================================================

detect_environment() {
    echo -e "${BLUE}Detecting environment...${NC}"

    # Check if running in WSL2
    if grep -qEi "(Microsoft|WSL)" /proc/version 2>/dev/null; then
        IS_WSL2=true
        echo -e "${GREEN}✓ Detected: WSL2${NC}"
    else
        IS_WSL2=false
        echo -e "${GREEN}✓ Detected: Bare metal Linux${NC}"
    fi

    # Detect distribution
    if [ -f /etc/os-release ]; then
        . /etc/os-release
        DISTRO=$ID
        VERSION=$VERSION_ID
        echo -e "${GREEN}✓ Distribution: $PRETTY_NAME${NC}"
    else
        DISTRO="unknown"
        echo -e "${YELLOW}⚠ Could not detect distribution${NC}"
    fi

    echo ""
}

check_root() {
    if [ "$EUID" -eq 0 ]; then
        echo -e "${RED}❌ Do not run this script as root. It will use sudo when needed.${NC}"
        exit 1
    fi

    # Check if sudo is available
    if ! command -v sudo &> /dev/null; then
        echo -e "${RED}❌ sudo is required but not installed.${NC}"
        exit 1
    fi
}

# ============================================================================
# System Package Installation
# ============================================================================

install_system_packages() {
    if [ "$SKIP_SYSTEM" = true ]; then
        echo -e "${YELLOW}⏭ Skipping system package installation${NC}"
        return 0
    fi

    echo -e "${BLUE}========================================${NC}"
    echo -e "${BLUE}Installing System Packages${NC}"
    echo -e "${BLUE}========================================${NC}"
    echo ""

    # Update package list
    echo -e "${BLUE}Updating package list...${NC}"
    sudo apt-get update -qq

    # Essential build tools
    echo -e "${BLUE}Installing essential build tools...${NC}"
    sudo apt-get install -y \
        build-essential \
        curl \
        wget \
        git \
        ca-certificates \
        gnupg \
        lsb-release \
        software-properties-common \
        apt-transport-https

    # Python 3 and pip
    echo -e "${BLUE}Installing Python 3 and pip...${NC}"
    if ! command -v python3 &> /dev/null; then
        sudo apt-get install -y python3 python3-pip python3-venv python3-dev
    else
        echo -e "${GREEN}✓ Python 3 already installed: $(python3 --version)${NC}"
    fi

    # Node.js (install NodeSource repository for Node.js 18+)
    echo -e "${BLUE}Installing Node.js...${NC}"
    if ! command -v node &> /dev/null; then
        NODE_VERSION="18"
        curl -fsSL https://deb.nodesource.com/setup_${NODE_VERSION}.x | sudo -E bash -
        sudo apt-get install -y nodejs
    else
        NODE_VER=$(node --version | cut -d'v' -f2 | cut -d'.' -f1)
        if [ "$NODE_VER" -lt 18 ]; then
            echo -e "${YELLOW}⚠ Node.js version is less than 18. Upgrading...${NC}"
            NODE_VERSION="18"
            curl -fsSL https://deb.nodesource.com/setup_${NODE_VERSION}.x | sudo -E bash -
            sudo apt-get install -y nodejs
        else
            echo -e "${GREEN}✓ Node.js already installed: $(node --version)${NC}"
        fi
    fi

    # Additional dependencies for Python packages
    echo -e "${BLUE}Installing Python build dependencies...${NC}"
    sudo apt-get install -y \
        libssl-dev \
        libffi-dev \
        libxml2-dev \
        libxslt1-dev \
        zlib1g-dev \
        libjpeg-dev \
        libpng-dev

    # Playwright system dependencies
    echo -e "${BLUE}Installing Playwright system dependencies...${NC}"
    sudo apt-get install -y \
        libnss3 \
        libnspr4 \
        libatk1.0-0 \
        libatk-bridge2.0-0 \
        libcups2 \
        libdrm2 \
        libdbus-1-3 \
        libxkbcommon0 \
        libxcomposite1 \
        libxdamage1 \
        libxfixes3 \
        libxrandr2 \
        libgbm1 \
        libasound2 \
        libpango-1.0-0 \
        libcairo2

    # For WSL2, may need additional packages
    if [ "$IS_WSL2" = true ]; then
        echo -e "${BLUE}Installing WSL2-specific dependencies...${NC}"
        sudo apt-get install -y \
            xvfb \
            x11-apps
    fi

    echo -e "${GREEN}✓ System packages installed${NC}"
    echo ""
}

# ============================================================================
# Python Dependencies
# ============================================================================

install_python_dependencies() {
    if [ "$SKIP_PYTHON" = true ]; then
        echo -e "${YELLOW}⏭ Skipping Python dependency installation${NC}"
        return 0
    fi

    echo -e "${BLUE}========================================${NC}"
    echo -e "${BLUE}Installing Python Dependencies${NC}"
    echo -e "${BLUE}========================================${NC}"
    echo ""

    # Check Python version
    if ! command -v python3 &> /dev/null; then
        echo -e "${RED}❌ Python 3 not found. Install system packages first.${NC}"
        exit 1
    fi

    PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
    echo -e "${GREEN}✓ Python version: $(python3 --version)${NC}"

    # Upgrade pip
    echo -e "${BLUE}Upgrading pip...${NC}"
    python3 -m pip install --upgrade pip setuptools wheel

    # Install Python dependencies
    if [ -f "$JARVIS_ROOT/requirements.txt" ]; then
        echo -e "${BLUE}Installing Python packages from requirements.txt...${NC}"
        python3 -m pip install -r "$JARVIS_ROOT/requirements.txt"
        echo -e "${GREEN}✓ Python dependencies installed${NC}"
    else
        echo -e "${YELLOW}⚠ requirements.txt not found, skipping${NC}"
    fi

    # Install Playwright browsers
    if python3 -m pip show playwright &> /dev/null; then
        echo -e "${BLUE}Installing Playwright browsers...${NC}"
        python3 -m playwright install chromium
        echo -e "${GREEN}✓ Playwright browsers installed${NC}"
    fi

    echo ""
}

# ============================================================================
# Node.js Dependencies
# ============================================================================

install_node_dependencies() {
    if [ "$SKIP_NODE" = true ]; then
        echo -e "${YELLOW}⏭ Skipping Node.js dependency installation${NC}"
        return 0
    fi

    echo -e "${BLUE}========================================${NC}"
    echo -e "${BLUE}Installing Node.js Dependencies${NC}"
    echo -e "${BLUE}========================================${NC}"
    echo ""

    # Check Node.js version
    if ! command -v node &> /dev/null; then
        echo -e "${RED}❌ Node.js not found. Install system packages first.${NC}"
        exit 1
    fi

    NODE_VERSION=$(node --version)
    NPM_VERSION=$(npm --version)
    echo -e "${GREEN}✓ Node.js version: $NODE_VERSION${NC}"
    echo -e "${GREEN}✓ npm version: $NPM_VERSION${NC}"

    # Install root package.json dependencies
    if [ -f "$JARVIS_ROOT/package.json" ]; then
        echo -e "${BLUE}Installing root Node.js dependencies...${NC}"
        cd "$JARVIS_ROOT"
        npm install
        echo -e "${GREEN}✓ Root dependencies installed${NC}"
    fi

    # Install jarvis-mcp-server dependencies
    if [ -f "$JARVIS_ROOT/jarvis-mcp-server/package.json" ]; then
        echo -e "${BLUE}Installing jarvis-mcp-server dependencies...${NC}"
        cd "$JARVIS_ROOT/jarvis-mcp-server"
        npm install
        echo -e "${GREEN}✓ jarvis-mcp-server dependencies installed${NC}"
    fi

    # Install other MCP server dependencies
    for mcp_dir in "$JARVIS_ROOT"/*-mcp-server; do
        if [ -d "$mcp_dir" ] && [ -f "$mcp_dir/package.json" ]; then
            MCP_NAME=$(basename "$mcp_dir")
            if [ "$MCP_NAME" != "jarvis-mcp-server" ]; then
                echo -e "${BLUE}Installing $MCP_NAME dependencies...${NC}"
                cd "$mcp_dir"
                npm install
                echo -e "${GREEN}✓ $MCP_NAME dependencies installed${NC}"
            fi
        fi
    done

    echo ""
}

# ============================================================================
# Verification
# ============================================================================

verify_installation() {
    echo -e "${BLUE}========================================${NC}"
    echo -e "${BLUE}Verifying Installation${NC}"
    echo -e "${BLUE}========================================${NC}"
    echo ""

    local errors=0

    # Check Python
    if command -v python3 &> /dev/null; then
        echo -e "${GREEN}✓ Python 3: $(python3 --version)${NC}"

        # Check key Python packages
        for pkg in python-docx openpyxl playwright; do
            if python3 -m pip show "$pkg" &> /dev/null; then
                VERSION=$(python3 -m pip show "$pkg" | grep Version | cut -d' ' -f2)
                echo -e "${GREEN}  ✓ $pkg: $VERSION${NC}"
            else
                echo -e "${RED}  ❌ $pkg: Not installed${NC}"
                errors=$((errors + 1))
            fi
        done
    else
        echo -e "${RED}❌ Python 3: Not found${NC}"
        errors=$((errors + 1))
    fi

    echo ""

    # Check Node.js
    if command -v node &> /dev/null; then
        echo -e "${GREEN}✓ Node.js: $(node --version)${NC}"
        echo -e "${GREEN}✓ npm: $(npm --version)${NC}"

        # Check mermaid-cli
        if command -v mmdc &> /dev/null; then
            echo -e "${GREEN}  ✓ @mermaid-js/mermaid-cli: Installed${NC}"
        else
            echo -e "${YELLOW}  ⚠ @mermaid-js/mermaid-cli: Not in PATH (may be local)${NC}"
        fi
    else
        echo -e "${RED}❌ Node.js: Not found${NC}"
        errors=$((errors + 1))
    fi

    echo ""

    if [ $errors -eq 0 ]; then
        echo -e "${GREEN}✅ All verifications passed!${NC}"
        return 0
    else
        echo -e "${RED}❌ Some verifications failed. Please review errors above.${NC}"
        return 1
    fi
}

# ============================================================================
# Main
# ============================================================================

main() {
    echo -e "${BLUE}"
    echo "=========================================="
    echo "JARVIS Installation for Debian-based Linux"
    echo "=========================================="
    echo -e "${NC}"
    echo ""

    check_root
    detect_environment

    install_system_packages
    install_python_dependencies
    install_node_dependencies

    verify_installation

    echo ""
    echo -e "${GREEN}========================================${NC}"
    echo -e "${GREEN}Installation Complete!${NC}"
    echo -e "${GREEN}========================================${NC}"
    echo ""
    echo "Next steps:"
    echo "  1. Run verification: ./scripts/verify-capabilities.py"
    echo "  2. Configure MCP settings: ~/.cursor/mcp.json"
    echo "  3. Restart Cursor IDE"
    echo ""
}

# Run main function
main "$@"
