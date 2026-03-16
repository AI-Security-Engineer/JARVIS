#!/usr/bin/env bash
# JARVIS Cluster Node Bootstrap
# Run ON a remote node to prepare it for JARVIS distributed work.
# Can be piped via SSH: ssh purpleteam 'bash -s' < Automation/cluster-bootstrap-node.sh
#
# What it does:
#   1. Detects OS + hardware
#   2. Installs uv, Docker (if missing)
#   3. Clones/updates JARVIS
#   4. Runs uv sync
#   5. Reports readiness

set -euo pipefail

GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m'

log()  { echo -e "[$(date +%H:%M:%S)] $*"; }
pass() { echo -e "  ${GREEN}OK${NC} $*"; }
fail() { echo -e "  ${RED}FAIL${NC} $*"; }

JARVIS_DIR="$HOME/Cursor_Projects/JARVIS"
PROJECTS_DIR="$HOME/Cursor_Projects/Projects"

log "=== JARVIS Node Bootstrap ==="
log "Host: $(hostname)"
log "User: $(whoami)"
log "OS:   $(uname -s) $(uname -m)"

# ── Hardware ──────────────────────────────────────────────
log ""
log "--- Hardware ---"
if command -v nproc &>/dev/null; then
    CORES=$(nproc)
else
    CORES=$(sysctl -n hw.ncpu 2>/dev/null || echo "?")
fi

if command -v free &>/dev/null; then
    RAM=$(free -g | awk '/Mem:/{print $2}')
else
    RAM=$(($(sysctl -n hw.memsize 2>/dev/null) / 1073741824))
fi

pass "CPU: $CORES cores"
pass "RAM: ${RAM}GB"

if command -v nvidia-smi &>/dev/null; then
    GPU=$(nvidia-smi --query-gpu=name,memory.total --format=csv,noheader 2>/dev/null || echo "driver error")
    pass "GPU: $GPU"
else
    log "  GPU: none detected"
fi

# ── Sudo ──────────────────────────────────────────────────
log ""
log "--- Sudo ---"
if sudo -n true 2>/dev/null; then
    pass "Passwordless sudo: YES"
    HAVE_SUDO=true
else
    fail "Passwordless sudo: NO (some installs may need manual intervention)"
    HAVE_SUDO=false
fi

# ── Docker ────────────────────────────────────────────────
log ""
log "--- Docker ---"
if command -v docker &>/dev/null; then
    pass "Docker: $(docker --version | head -c 50)"
    if docker info &>/dev/null; then
        pass "Docker daemon: running"
    else
        fail "Docker daemon: not running or no permissions"
        if $HAVE_SUDO; then
            log "  Attempting to start Docker..."
            sudo systemctl start docker 2>/dev/null || true
            sudo usermod -aG docker "$(whoami)" 2>/dev/null || true
        fi
    fi
else
    fail "Docker: NOT INSTALLED"
    if $HAVE_SUDO; then
        log "  Installing Docker..."
        if [[ "$(uname -s)" == "Linux" ]]; then
            curl -fsSL https://get.docker.com | sudo sh
            sudo usermod -aG docker "$(whoami)"
            pass "Docker installed. Log out/in for group to take effect."
        fi
    else
        log "  Cannot install without sudo. Ask admin to install Docker."
    fi
fi

# ── Python + uv ──────────────────────────────────────────
log ""
log "--- Python + uv ---"
if command -v python3 &>/dev/null; then
    pass "Python: $(python3 --version)"
else
    fail "Python3: NOT INSTALLED"
fi

if command -v uv &>/dev/null; then
    pass "uv: $(uv --version)"
else
    log "  Installing uv..."
    curl -LsSf https://astral.sh/uv/install.sh | sh
    export PATH="$HOME/.local/bin:$PATH"
    if command -v uv &>/dev/null; then
        pass "uv installed: $(uv --version)"
    else
        fail "uv installation failed"
    fi
fi

# ── Node.js ──────────────────────────────────────────────
log ""
log "--- Node.js ---"
if command -v node &>/dev/null; then
    pass "Node: $(node --version)"
else
    fail "Node.js: NOT INSTALLED"
    log "  Install with: curl -fsSL https://deb.nodesource.com/setup_22.x | sudo bash - && sudo apt install -y nodejs"
fi

# ── Git ──────────────────────────────────────────────────
log ""
log "--- Git ---"
if command -v git &>/dev/null; then
    pass "Git: $(git --version | head -c 20)"
else
    fail "Git: NOT INSTALLED"
fi

# ── JARVIS ───────────────────────────────────────────────
log ""
log "--- JARVIS Framework ---"
mkdir -p "$HOME/Cursor_Projects"
mkdir -p "$PROJECTS_DIR"

if [ -d "$JARVIS_DIR/.git" ]; then
    pass "JARVIS: present at $JARVIS_DIR"
    cd "$JARVIS_DIR"
    git pull --ff-only 2>/dev/null && pass "Git pull: updated" || log "  Git pull: skipped (local changes or no remote)"
else
    log "  Cloning JARVIS..."
    git clone https://github.com/AI-Business-Consulting/JARVIS.git "$JARVIS_DIR" 2>/dev/null && pass "Cloned JARVIS" || fail "Clone failed (may need auth)"
fi

if [ -d "$JARVIS_DIR" ] && [ -f "$JARVIS_DIR/pyproject.toml" ]; then
    cd "$JARVIS_DIR"
    if command -v uv &>/dev/null; then
        log "  Running uv sync..."
        uv sync 2>&1 | tail -5
        pass "uv sync complete"
    fi

    if [ -d "jarvis-mcp-server" ] && command -v npm &>/dev/null; then
        log "  Installing MCP server deps..."
        cd jarvis-mcp-server && npm install --omit=dev 2>&1 | tail -3
        pass "MCP server deps installed"
        cd ..
    fi
fi

# ── Summary ──────────────────────────────────────────────
log ""
log "═══════════════════════════════════════════════════════"
log "  Node Bootstrap Complete: $(hostname)"
log "  Ready for: jarvis-cluster deploy / build / run"
log "═══════════════════════════════════════════════════════"
