#!/usr/bin/env bash

# PLATFORM: Linux/macOS only. Windows users: run via WSL2.
# See Documentation/WINDOWS-WSL-SETUP.md
# ============================================================================
# JARVIS Backup & Migration Script for ThinkBlack
# Purpose:
#   Backup JARVIS and prepare for migration to ThinkBlack (192.168.1.251)
#   Optimized for 24GB RAM system with multi-system communication support
#   Supports LAN and NetBird connectivity for cursor-agent sessions
#
# Created: 2025-01-05
# ============================================================================

set -euo pipefail

JARVIS_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUTPUT_DIR="${JARVIS_ROOT}/Shared-Outputs/packages"
DATE_TAG="$(date +%Y-%m-%d_%H%M%S)"
PKG_NAME="jarvis_thinkblack_${DATE_TAG}"
STAGING_DIR="${OUTPUT_DIR}/${PKG_NAME}"

# ThinkBlack connection details
THINKBLACK_HOST="thinkblack"
THINKBLACK_USER="abcinc"  # ThinkBlack uses 'abcinc' user
THINKBLACK_IP="192.168.1.251"
THINKBLACK_TARGET_DIR="~/Cursor_Projects/JARVIS"

# Memory optimization settings (24GB RAM)
MAX_MEMORY_GB=24
RECOMMENDED_NODE_OPTIONS="--max-old-space-size=8192"  # 8GB for Node.js
RECOMMENDED_PYTHON_OPTIONS=""

echo "============================================"
echo "JARVIS Backup & Migration for ThinkBlack"
echo "Date: ${DATE_TAG}"
echo "Source: $(hostname)"
echo "Target: ThinkBlack (${THINKBLACK_IP})"
echo "JARVIS_ROOT: ${JARVIS_ROOT}"
echo "Output: ${OUTPUT_DIR}/${PKG_NAME}.tar.gz"
echo "============================================"
echo ""

# Create staging directory
mkdir -p "${OUTPUT_DIR}"
rm -rf "${STAGING_DIR}"
mkdir -p "${STAGING_DIR}"/{jarvis-core,cursor-config,scripts,docs,config}

# ----------------------------------------------------------------------------
# 1) Backup JARVIS Core (excluding large/unnecessary files)
# ----------------------------------------------------------------------------
echo "📦 Step 1: Backing up JARVIS core files..."

# Directories to include
INCLUDE_DIRS=(
  "jarvis-mcp-server"
  "jarvis-common"
  "Integrations"
  "Projects"
  "scripts"
  "schemas"
  "data"
  "config"
  "runtime"
  "RiskRegister"
  "Automation"
  "atlassian-mcp-server"
  "cursor-docs-mcp-server"
  "pai-mcp-server"
  "quickbase-mcp-server"
  "slack-mcp-server"
  "contrast-mcp-server"
  ".cursorrules"
  "package.json"
  "requirements.txt"
  "pyproject.toml"
  ".pre-commit-config.yaml"
  "CODEOWNERS"
)

# Directories to exclude (large or unnecessary)
EXCLUDE_PATTERNS=(
  "node_modules"
  "__pycache__"
  ".git"
  "*.pyc"
  "*.log"
  "*.tmp"
  ".DS_Store"
  "*.tar.gz"
  "*.deb"
  "*.rpm"
  "Shared-Outputs/backups"
  "Shared-Outputs/packages"
  "mcp-servers-package"
  "mcp-package-transfer"
  "jarvis-cursor-complete-package"
)

# Copy JARVIS core
for dir in "${INCLUDE_DIRS[@]}"; do
  if [[ -e "${JARVIS_ROOT}/${dir}" ]]; then
    echo "  → Copying ${dir}..."
    rsync -a --exclude-from=<(printf '%s\n' "${EXCLUDE_PATTERNS[@]}") \
      "${JARVIS_ROOT}/${dir}" "${STAGING_DIR}/jarvis-core/" 2>/dev/null || true
  fi
done

# Copy essential Shared-Outputs (selective)
echo "  → Copying essential Shared-Outputs..."
mkdir -p "${STAGING_DIR}/jarvis-core/Shared-Outputs"
for item in "NETBIRD-NODE-IDENTIFICATION.md" "coordination" "system"; do
  if [[ -e "${JARVIS_ROOT}/Shared-Outputs/${item}" ]]; then
    cp -r "${JARVIS_ROOT}/Shared-Outputs/${item}" \
      "${STAGING_DIR}/jarvis-core/Shared-Outputs/" 2>/dev/null || true
  fi
done

echo "  ✓ JARVIS core backed up"

# ----------------------------------------------------------------------------
# 2) Backup MCP Configuration
# ----------------------------------------------------------------------------
echo ""
echo "📦 Step 2: Backing up MCP configuration..."
mkdir -p "${STAGING_DIR}/cursor-config/.cursor"

CURSOR_DOT_DIR="${HOME}/.cursor"
if [[ -f "${CURSOR_DOT_DIR}/mcp.json" ]]; then
  cp "${CURSOR_DOT_DIR}/mcp.json" "${STAGING_DIR}/cursor-config/.cursor/mcp.json"
  echo "  ✓ Copied ~/.cursor/mcp.json"

  # Create path-adjusted version for ThinkBlack
  sed "s|${HOME}|/home/${THINKBLACK_USER}|g" "${CURSOR_DOT_DIR}/mcp.json" \
    > "${STAGING_DIR}/cursor-config/.cursor/mcp.json.thinkblack" || true
  echo "  ✓ Created path-adjusted mcp.json.thinkblack"
else
  echo "  ⚠ Warning: ~/.cursor/mcp.json not found"
fi

# Backup MCP backups
if ls "${CURSOR_DOT_DIR}"/mcp.json.backup* 1>/dev/null 2>&1; then
  cp "${CURSOR_DOT_DIR}"/mcp.json.backup* "${STAGING_DIR}/cursor-config/.cursor/" 2>/dev/null || true
  echo "  ✓ Copied MCP backup files"
fi

# ----------------------------------------------------------------------------
# 3) Create Memory-Optimized Configuration
# ----------------------------------------------------------------------------
echo ""
echo "📦 Step 3: Creating memory-optimized configuration for 24GB RAM..."

cat > "${STAGING_DIR}/config/memory-optimization.sh" << 'MEMORY_CONFIG'
#!/usr/bin/env bash
# Memory Optimization Configuration for 24GB RAM System
# Source this file in your shell or add to ~/.bashrc

export NODE_OPTIONS="--max-old-space-size=8192"
export PYTHONUNBUFFERED=1
export PYTHONDONTWRITEBYTECODE=1

# Limit concurrent processes
export MAX_CONCURRENT_JOBS=4

# Python memory limits
export MALLOC_ARENA_MAX=2

echo "Memory optimization settings loaded for 24GB RAM system"
MEMORY_CONFIG
chmod +x "${STAGING_DIR}/config/memory-optimization.sh"

# Create systemd service limits (if needed)
cat > "${STAGING_DIR}/config/jarvis-systemd-limits.conf" << 'SYSTEMD_LIMITS'
# Systemd limits for JARVIS on 24GB RAM system
[Service]
MemoryMax=20G
MemoryHigh=18G
CPUQuota=400%
TasksMax=1000
SYSTEMD_LIMITS

echo "  ✓ Memory optimization config created"

# ----------------------------------------------------------------------------
# 4) Create Multi-System Networking Configuration
# ----------------------------------------------------------------------------
echo ""
echo "📦 Step 4: Creating multi-system networking configuration..."

cat > "${STAGING_DIR}/config/multi-system-network.yaml" << 'NETWORK_CONFIG'
# Multi-System Network Configuration for JARVIS
# Supports LAN and NetBird connectivity for cursor-agent sessions

version: "1.0.0"
last_updated: "2025-01-05"

# Network Interfaces
interfaces:
  lan:
    enabled: true
    subnet: "192.168.1.0/24"
    gateway: "192.168.1.254"
    description: "Local area network for direct system communication"

  netbird:
    enabled: true
    description: "NetBird mesh network for remote system access"
    dns_suffix: ".netbird.cloud"

# Known Systems
systems:
  - name: "CommandCenter"
    ip_lan: "192.168.1.98"
    hostname_lan: "CommandCenter.lan"
    netbird_hostname: "commandcenter.netbird.cloud"
    netbird_ip: "100.127.32.139"
    user: "augustine"
    role: "orchestration"
    cursor_agent_port: 8080

  - name: "ThinkBlack"
    ip_lan: "192.168.1.251"
    hostname_lan: "thinkblack.lan"
    netbird_hostname: "thinkblack.netbird.cloud"
    netbird_ip: ""  # Will be discovered
    user: "augustine"
    role: "execution"
    cursor_agent_port: 8080
    memory_gb: 24

  - name: "Chrome"
    ip_lan: "192.168.1.109"
    hostname_lan: "chrome.lan"
    netbird_hostname: "chrome.netbird.cloud"
    netbird_ip: ""  # Will be discovered
    user: "augustine"
    role: "execution"
    cursor_agent_port: 8080

  - name: "Silver"
    ip_lan: "192.168.1.142"
    hostname_lan: "silver.lan"
    netbird_hostname: "silver.netbird.cloud"
    netbird_ip: ""  # Will be discovered
    user: "augustine"
    role: "execution"
    cursor_agent_port: 8080

  - name: "RoguePurple"
    ip_lan: "192.168.1.248"
    hostname_lan: "roguepurple.lan"
    netbird_hostname: "roguepurple.netbird.cloud"
    netbird_ip: "100.127.173.26"
    user: "tgg"
    role: "execution"
    cursor_agent_port: 8080

# Connection Priority
connection_priority:
  - "lan"  # Prefer LAN for speed
  - "netbird"  # Fallback to NetBird

# Cursor-Agent Configuration
cursor_agent:
  enabled: true
  discovery_method: "multicast"  # multicast, static, dns
  session_timeout: 3600  # seconds
  heartbeat_interval: 30  # seconds
  reconnect_attempts: 3
  reconnect_delay: 5  # seconds
NETWORK_CONFIG

echo "  ✓ Multi-system network config created"

# ----------------------------------------------------------------------------
# 5) Create Cursor-Agent Integration Script
# ----------------------------------------------------------------------------
echo ""
echo "📦 Step 5: Creating cursor-agent integration script..."

cat > "${STAGING_DIR}/scripts/setup-cursor-agent-integration.sh" << 'CURSOR_AGENT_SCRIPT'
#!/usr/bin/env bash
# Setup Cursor-Agent Integration for Multi-System JARVIS
# This enables JARVIS to connect to cursor-agent sessions on all systems

set -euo pipefail

JARVIS_ROOT="${1:-${HOME}/Cursor_Projects/JARVIS}"
NETWORK_CONFIG="${JARVIS_ROOT}/config/multi-system-network.yaml"

echo "============================================"
echo "Setting up Cursor-Agent Integration"
echo "============================================"

# Check if network config exists
if [[ ! -f "${NETWORK_CONFIG}" ]]; then
  echo "⚠ Warning: Network config not found at ${NETWORK_CONFIG}"
  echo "  Creating default configuration..."
  mkdir -p "$(dirname "${NETWORK_CONFIG}")"
fi

# Install/update cursor-agent if needed
if ! command -v cursor-agent >/dev/null 2>&1; then
  echo "→ Installing cursor-agent..."
  # Add installation commands here based on your setup
  echo "  ⚠ cursor-agent not found. Please install manually."
else
  echo "✓ cursor-agent found: $(which cursor-agent)"
fi

# Create systemd service for cursor-agent (optional)
cat > /tmp/jarvis-cursor-agent.service << 'SERVICE_FILE'
[Unit]
Description=JARVIS Cursor-Agent Integration
After=network.target

[Service]
Type=simple
User=augustine
WorkingDirectory=/home/augustine/Cursor_Projects/JARVIS
ExecStart=/usr/bin/cursor-agent --config /home/augustine/Cursor_Projects/JARVIS/config/multi-system-network.yaml
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
SERVICE_FILE

echo ""
echo "✓ Cursor-agent integration setup complete"
echo ""
echo "To enable as systemd service (optional):"
echo "  sudo cp /tmp/jarvis-cursor-agent.service /etc/systemd/system/"
echo "  sudo systemctl daemon-reload"
echo "  sudo systemctl enable jarvis-cursor-agent"
echo "  sudo systemctl start jarvis-cursor-agent"
CURSOR_AGENT_SCRIPT
chmod +x "${STAGING_DIR}/scripts/setup-cursor-agent-integration.sh"

# ----------------------------------------------------------------------------
# 6) Create NetBird Setup Script
# ----------------------------------------------------------------------------
echo ""
echo "📦 Step 6: Creating NetBird setup script..."

cat > "${STAGING_DIR}/scripts/setup-netbird.sh" << 'NETBIRD_SCRIPT'
#!/usr/bin/env bash
# Setup NetBird for Multi-System JARVIS Communication
# Enables mesh networking between all JARVIS systems

set -euo pipefail

echo "============================================"
echo "Setting up NetBird for JARVIS"
echo "============================================"

# Check if NetBird is installed
if ! command -v netbird >/dev/null 2>&1; then
  echo "→ Installing NetBird..."
  curl -fsSL https://pkgs.netbird.io/install.sh | sh
else
  echo "✓ NetBird already installed: $(which netbird)"
fi

# Check NetBird status
echo ""
echo "→ Checking NetBird status..."
if netbird status >/dev/null 2>&1; then
  echo "✓ NetBird is running"
  netbird status
else
  echo "⚠ NetBird is not running"
  echo "→ Starting NetBird with --allow-server-ssh..."
  netbird up --allow-server-ssh || {
    echo "✗ Failed to start NetBird"
    echo "  You may need to log in: netbird up"
    exit 1
  }
fi

# Get NetBird IP
NETBIRD_IP=$(netbird status 2>/dev/null | grep -i "ip" | head -1 | awk '{print $2}' || echo "")
if [[ -n "${NETBIRD_IP}" ]]; then
  echo ""
  echo "✓ NetBird IP: ${NETBIRD_IP}"
  echo "  Update this in config/multi-system-network.yaml"
else
  echo "⚠ Could not determine NetBird IP"
fi

echo ""
echo "✓ NetBird setup complete"
NETBIRD_SCRIPT
chmod +x "${STAGING_DIR}/scripts/setup-netbird.sh"

# ----------------------------------------------------------------------------
# 7) Create Restore Script for ThinkBlack
# ----------------------------------------------------------------------------
echo ""
echo "📦 Step 7: Creating restore script for ThinkBlack..."

cat > "${STAGING_DIR}/scripts/restore-on-thinkblack.sh" << 'RESTORE_SCRIPT'
#!/usr/bin/env bash
# Restore JARVIS on ThinkBlack
# Run this script on ThinkBlack after transferring the package

set -euo pipefail

SRC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TARGET_ROOT="${HOME}/Cursor_Projects/JARVIS"
CURSOR_DOT_DIR="${HOME}/.cursor"

echo "============================================"
echo "Restoring JARVIS on ThinkBlack"
echo "============================================"
echo "Source: ${SRC_DIR}"
echo "Target: ${TARGET_ROOT}"
echo ""

# Backup existing JARVIS if it exists
if [[ -d "${TARGET_ROOT}" ]]; then
  BACKUP_DIR="${TARGET_ROOT}.backup.$(date +%Y%m%d_%H%M%S)"
  echo "→ Backing up existing JARVIS to ${BACKUP_DIR}..."
  mv "${TARGET_ROOT}" "${BACKUP_DIR}"
  echo "✓ Backup created"
fi

# Create target directory
mkdir -p "${TARGET_ROOT}"

# Restore JARVIS core
echo ""
echo "→ Restoring JARVIS core files..."
cp -r "${SRC_DIR}/jarvis-core"/* "${TARGET_ROOT}/"
echo "✓ JARVIS core restored"

# Restore MCP config
echo ""
echo "→ Restoring MCP configuration..."
mkdir -p "${CURSOR_DOT_DIR}"

if [[ -f "${SRC_DIR}/cursor-config/.cursor/mcp.json.thinkblack" ]]; then
  cp "${SRC_DIR}/cursor-config/.cursor/mcp.json.thinkblack" \
    "${CURSOR_DOT_DIR}/mcp.json"
  echo "✓ Restored ~/.cursor/mcp.json (path-adjusted)"
elif [[ -f "${SRC_DIR}/cursor-config/.cursor/mcp.json" ]]; then
  sed "s|/home/augustine|${HOME}|g" \
    "${SRC_DIR}/cursor-config/.cursor/mcp.json" > \
    "${CURSOR_DOT_DIR}/mcp.json"
  echo "✓ Restored ~/.cursor/mcp.json (manual path adjustment)"
fi

# Restore config files
echo ""
echo "→ Restoring configuration files..."
if [[ -d "${SRC_DIR}/config" ]]; then
  mkdir -p "${TARGET_ROOT}/config"
  cp -r "${SRC_DIR}/config"/* "${TARGET_ROOT}/config/"
  echo "✓ Configuration files restored"
fi

# Source memory optimization
echo ""
echo "→ Setting up memory optimization..."
if [[ -f "${TARGET_ROOT}/config/memory-optimization.sh" ]]; then
  source "${TARGET_ROOT}/config/memory-optimization.sh"
  echo "✓ Memory optimization loaded"

  # Add to bashrc if not already there
  if ! grep -q "memory-optimization.sh" "${HOME}/.bashrc" 2>/dev/null; then
    echo "" >> "${HOME}/.bashrc"
    echo "# JARVIS memory optimization" >> "${HOME}/.bashrc"
    echo "source ${TARGET_ROOT}/config/memory-optimization.sh" >> "${HOME}/.bashrc"
    echo "✓ Added to ~/.bashrc"
  fi
fi

# Install dependencies
echo ""
echo "→ Installing dependencies..."
cd "${TARGET_ROOT}"

# Python dependencies (prefer uv when available)
if [[ -f "requirements.txt" ]]; then
  if command -v uv >/dev/null 2>&1; then
    echo "  → Installing Python dependencies (uv)..."
    uv pip install -r requirements.txt || echo "  ⚠ Some Python packages may have failed"
  elif command -v pip3 >/dev/null 2>&1; then
    echo "  → Installing Python dependencies (pip)..."
    pip3 install -r requirements.txt --user || echo "  ⚠ Some Python packages may have failed"
  else
    echo "  ⚠ pip3/uv not found, skipping Python dependencies"
  fi
fi

# Node.js dependencies
if command -v npm >/dev/null 2>&1; then
  echo "  → Installing Node.js dependencies..."
  npm install || echo "  ⚠ Some Node.js packages may have failed"
fi

echo ""
echo "✅ JARVIS restoration complete!"
echo ""
echo "Next steps:"
echo "1. Run: ${TARGET_ROOT}/scripts/setup-netbird.sh"
echo "2. Run: ${TARGET_ROOT}/scripts/setup-cursor-agent-integration.sh"
echo "3. Restart Cursor IDE to load MCP configuration"
echo "4. Verify connectivity: ping other systems on LAN or NetBird"
RESTORE_SCRIPT
chmod +x "${STAGING_DIR}/scripts/restore-on-thinkblack.sh"

# ----------------------------------------------------------------------------
# 8) Create Transfer Scripts
# ----------------------------------------------------------------------------
echo ""
echo "📦 Step 8: Creating transfer scripts..."

# SSH Transfer Script (Direct IP)
cat > "${STAGING_DIR}/scripts/transfer-via-ssh-direct.sh" << TRANSFER_SSH
#!/usr/bin/env bash
# Transfer package to ThinkBlack via SSH (direct IP)
set -euo pipefail

PKG_DIR="\$(cd "\$(dirname "\${BASH_SOURCE[0]}")/.." && pwd)"
TARGET="${THINKBLACK_USER}@${THINKBLACK_IP}:${THINKBLACK_TARGET_DIR}/packages/"

echo "Transferring to ${THINKBLACK_IP}..."
scp -r "\${PKG_DIR}" "\${TARGET}"
echo "✅ Transfer complete!"
echo ""
echo "On ThinkBlack, run:"
echo "  cd ${THINKBLACK_TARGET_DIR}/packages/${PKG_NAME}"
echo "  ./scripts/restore-on-thinkblack.sh"
TRANSFER_SSH
chmod +x "${STAGING_DIR}/scripts/transfer-via-ssh-direct.sh"

# SSH Transfer Script (NetBird)
cat > "${STAGING_DIR}/scripts/transfer-via-ssh-netbird.sh" << TRANSFER_NETBIRD
#!/usr/bin/env bash
# Transfer package to ThinkBlack via SSH (NetBird)
set -euo pipefail

PKG_DIR="\$(cd "\$(dirname "\${BASH_SOURCE[0]}")/.." && pwd)"
TARGET="${THINKBLACK_USER}@${THINKBLACK_HOST}:${THINKBLACK_TARGET_DIR}/packages/"

echo "Transferring via NetBird (${THINKBLACK_HOST})..."
scp -r "\${PKG_DIR}" "\${TARGET}"
echo "✅ Transfer complete!"
TRANSFER_NETBIRD
chmod +x "${STAGING_DIR}/scripts/transfer-via-ssh-netbird.sh"

# Rsync Transfer Script
cat > "${STAGING_DIR}/scripts/transfer-via-rsync.sh" << TRANSFER_RSYNC
#!/usr/bin/env bash
# Transfer package to ThinkBlack via rsync (more efficient for updates)
set -euo pipefail

PKG_DIR="\$(cd "\$(dirname "\${BASH_SOURCE[0]}")/.." && pwd)"
TARGET="${THINKBLACK_USER}@${THINKBLACK_IP}:${THINKBLACK_TARGET_DIR}/packages/"

echo "Syncing to ${THINKBLACK_IP} via rsync..."
rsync -avz --progress "\${PKG_DIR}/" "\${TARGET}${PKG_NAME}/"
echo "✅ Sync complete!"
TRANSFER_RSYNC
chmod +x "${STAGING_DIR}/scripts/transfer-via-rsync.sh"

# ----------------------------------------------------------------------------
# 9) Create Documentation
# ----------------------------------------------------------------------------
echo ""
echo "📦 Step 9: Creating documentation..."

cat > "${STAGING_DIR}/docs/MIGRATION-GUIDE.md" << EOF
# JARVIS Migration Guide for ThinkBlack

**Created:** ${DATE_TAG}
**Source:** $(hostname)
**Target:** ThinkBlack (${THINKBLACK_IP})
**System RAM:** 24GB

## Overview

This package contains a complete JARVIS installation optimized for ThinkBlack's 24GB RAM system, with multi-system communication support via LAN and NetBird.

## Package Contents

- \`jarvis-core/\` - Complete JARVIS framework
- \`cursor-config/\` - MCP configuration
- \`config/\` - Memory optimization and network configuration
- \`scripts/\` - Setup and restore scripts
- \`docs/\` - This documentation

## Transfer Methods

### Method 1: SSH Direct (Local Network)
\`\`\`bash
cd ${OUTPUT_DIR}/${PKG_NAME}
./scripts/transfer-via-ssh-direct.sh
\`\`\`

**Requirements:**
- ThinkBlack must be on same network (192.168.1.x)
- SSH service running on ThinkBlack
- SSH key authentication configured

### Method 2: SSH via NetBird
\`\`\`bash
cd ${OUTPUT_DIR}/${PKG_NAME}
./scripts/transfer-via-ssh-netbird.sh
\`\`\`

**Requirements:**
- NetBird running and logged in on both machines
- SSH key authentication configured

### Method 3: Rsync (Efficient for Updates)
\`\`\`bash
cd ${OUTPUT_DIR}/${PKG_NAME}
./scripts/transfer-via-rsync.sh
\`\`\`

### Method 4: Manual Transfer (USB/Cloud)
\`\`\`bash
# Create archive
cd ${OUTPUT_DIR}
tar -czf ${PKG_NAME}.tar.gz ${PKG_NAME}

# Transfer via USB or cloud storage
# Then on ThinkBlack:
tar -xzf ${PKG_NAME}.tar.gz
cd ${PKG_NAME}
./scripts/restore-on-thinkblack.sh
\`\`\`

## On ThinkBlack

### Step 1: Restore JARVIS
\`\`\`bash
cd ${THINKBLACK_TARGET_DIR}/packages/${PKG_NAME}
./scripts/restore-on-thinkblack.sh
\`\`\`

### Step 2: Setup NetBird
\`\`\`bash
cd ${THINKBLACK_TARGET_DIR}
./scripts/setup-netbird.sh
\`\`\`

### Step 3: Setup Cursor-Agent Integration
\`\`\`bash
cd ${THINKBLACK_TARGET_DIR}
./scripts/setup-cursor-agent-integration.sh
\`\`\`

### Step 4: Restart Cursor IDE
Restart Cursor IDE to load the new MCP configuration.

## Memory Optimization

The system is configured for 24GB RAM with the following optimizations:

- Node.js: 8GB max heap (\`--max-old-space-size=8192\`)
- Python: Memory-efficient settings
- Max concurrent jobs: 4

These settings are automatically loaded from \`config/memory-optimization.sh\`.

## Multi-System Communication

JARVIS is configured to communicate with other systems via:

1. **LAN (Primary)**: Direct connection on 192.168.1.x network
2. **NetBird (Fallback)**: Mesh network for remote access

### Known Systems

- **CommandCenter** (192.168.1.98) - Orchestration
- **ThinkBlack** (192.168.1.251) - Execution (this system)
- **Chrome** (192.168.1.109) - Execution
- **Silver** (192.168.1.142) - Execution
- **RoguePurple** (192.168.1.248) - Execution

### Testing Connectivity

\`\`\`bash
# Test LAN connectivity
ping 192.168.1.98  # CommandCenter
ping 192.168.1.109  # Chrome
ping 192.168.1.142  # Silver

# Test NetBird connectivity
netbird status
netbird ping commandcenter.netbird.cloud
\`\`\`

## Cursor-Agent Integration

JARVIS can connect to cursor-agent sessions on all systems. The integration:

- Discovers cursor-agent instances via multicast or static configuration
- Maintains persistent connections with automatic reconnection
- Supports both LAN and NetBird connectivity

## Troubleshooting

### SSH Connection Refused
- Check SSH service: \`sudo systemctl status ssh\`
- Verify firewall rules
- Check SSH key authentication

### NetBird Timeout
- Run \`netbird up\` to log in
- Verify NetBird status: \`netbird status\`
- Check NetBird connectivity

### Memory Issues
- Check current memory usage: \`free -h\`
- Adjust \`NODE_OPTIONS\` in \`config/memory-optimization.sh\`
- Reduce \`MAX_CONCURRENT_JOBS\` if needed

### Path Issues
- Edit \`~/.cursor/mcp.json\` manually after restore
- Update \`JARVIS_ROOT\` environment variable if different

## Security Notes

- This package contains MCP configuration which may include API tokens
- Treat as sensitive data
- Use encrypted transfer methods for production
- Review \`mcp.json\` before restoring to ensure no hardcoded paths

## Post-Migration Checklist

- [ ] JARVIS restored successfully
- [ ] NetBird configured and connected
- [ ] Cursor-agent integration working
- [ ] LAN connectivity verified
- [ ] NetBird connectivity verified
- [ ] Memory optimization active
- [ ] Cursor IDE restarted with new config
- [ ] Test JARVIS commands
- [ ] Test multi-system communication
EOF

# ----------------------------------------------------------------------------
# 10) Create Archive
# ----------------------------------------------------------------------------
echo ""
echo "📦 Step 10: Creating archive..."
(cd "${OUTPUT_DIR}" && tar -czf "${PKG_NAME}.tar.gz" "${PKG_NAME}")
ARCHIVE_SIZE=$(du -h "${OUTPUT_DIR}/${PKG_NAME}.tar.gz" | cut -f1)
echo "  ✓ Created: ${OUTPUT_DIR}/${PKG_NAME}.tar.gz"
echo "  ✓ Size: ${ARCHIVE_SIZE}"

# ----------------------------------------------------------------------------
# 11) Connectivity Check
# ----------------------------------------------------------------------------
echo ""
echo "============================================"
echo "Connectivity Check"
echo "============================================"

# Check direct IP
if ping -c 1 -W 2 "${THINKBLACK_IP}" >/dev/null 2>&1; then
  echo "✅ Direct IP (${THINKBLACK_IP}): Reachable"
else
  echo "❌ Direct IP (${THINKBLACK_IP}): Not reachable"
fi

# Check SSH direct
if ssh -o ConnectTimeout=3 -o BatchMode=yes \
  "${THINKBLACK_USER}@${THINKBLACK_IP}" "echo 'test'" >/dev/null 2>&1; then
  echo "✅ SSH Direct: Working"
else
  echo "❌ SSH Direct: Not working (may need key setup)"
fi

# Check NetBird (if available)
if command -v netbird >/dev/null 2>&1; then
  if netbird status >/dev/null 2>&1; then
    echo "✅ NetBird: Running"
    # Try to ping ThinkBlack via NetBird if hostname is known
    if ping -c 1 -W 2 "${THINKBLACK_HOST}" >/dev/null 2>&1; then
      echo "✅ NetBird Hostname (${THINKBLACK_HOST}): Reachable"
    else
      echo "⚠ NetBird Hostname (${THINKBLACK_HOST}): Not reachable (may need setup)"
    fi
  else
    echo "⚠ NetBird: Not running (run 'netbird up' to start)"
  fi
else
  echo "⚠ NetBird: Not installed"
fi

echo ""
echo "============================================"
echo "✅ Backup Complete!"
echo "============================================"
echo ""
echo "Package location: ${OUTPUT_DIR}/${PKG_NAME}.tar.gz"
echo "Staging directory: ${STAGING_DIR}"
echo ""
echo "Next steps:"
echo "1. Review connectivity status above"
echo "2. Choose transfer method from:"
echo "   - ${STAGING_DIR}/scripts/transfer-via-ssh-direct.sh"
echo "   - ${STAGING_DIR}/scripts/transfer-via-ssh-netbird.sh"
echo "   - ${STAGING_DIR}/scripts/transfer-via-rsync.sh"
echo "   - Manual: Transfer ${OUTPUT_DIR}/${PKG_NAME}.tar.gz"
echo ""
echo "3. See full guide: ${STAGING_DIR}/docs/MIGRATION-GUIDE.md"
echo ""
