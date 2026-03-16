#!/usr/bin/env bash

# PLATFORM: Linux/macOS only. Windows users: run via WSL2.
# See Documentation/WINDOWS-WSL-SETUP.md
# ============================================================================
# Sync Cursor Configuration to ThinkBlack
# Purpose:
#   Sync Cursor MCP configuration to ThinkBlack (192.168.1.251)
#   Ensures ThinkBlack has identical JARVIS Cursor setup
#   Supports multi-system cursor-agent connectivity via LAN/NetBird
#
# Created: 2025-01-05
# ============================================================================

set -euo pipefail

# ThinkBlack connection details
THINKBLACK_IP="192.168.1.251"
THINKBLACK_NETBIRD_IP="100.127.57.9"
THINKBLACK_USER="abcinc"
THINKBLACK_HOST="thinkblack"
THINKBLACK_CURSOR_DIR="~/.cursor"

# Local Cursor configuration
LOCAL_CURSOR_DIR="${HOME}/.cursor"
LOCAL_MCP_CONFIG="${LOCAL_CURSOR_DIR}/mcp.json"

echo "============================================"
echo "Sync Cursor Configuration to ThinkBlack"
echo "============================================"
echo "Source: $(hostname)"
echo "Target: ThinkBlack (${THINKBLACK_IP})"
echo ""

# Check if local MCP config exists
if [[ ! -f "${LOCAL_MCP_CONFIG}" ]]; then
  echo "❌ Error: ${LOCAL_MCP_CONFIG} not found"
  exit 1
fi

echo "✓ Found local MCP configuration"

# Test connectivity (try LAN first, then NetBird)
echo ""
echo "→ Testing connectivity to ThinkBlack..."
CONNECTION_IP=""
CONNECTION_HOST=""

# Try LAN first (usually faster)
if ping -c 1 -W 2 "${THINKBLACK_IP}" >/dev/null 2>&1; then
  echo "✓ ThinkBlack LAN IP (${THINKBLACK_IP}) is reachable"
  # Test SSH on LAN
  if ssh -o ConnectTimeout=5 -o BatchMode=yes \
    "${THINKBLACK_USER}@${THINKBLACK_IP}" "echo 'SSH OK'" >/dev/null 2>&1; then
    CONNECTION_IP="${THINKBLACK_IP}"
    CONNECTION_HOST="${THINKBLACK_USER}@${THINKBLACK_IP}"
    echo "✓ SSH access confirmed via LAN"
  fi
fi

# If LAN SSH failed, try NetBird
if [[ -z "${CONNECTION_HOST}" ]]; then
  if ping -c 1 -W 2 "${THINKBLACK_NETBIRD_IP}" >/dev/null 2>&1; then
    echo "✓ ThinkBlack NetBird IP (${THINKBLACK_NETBIRD_IP}) is reachable"
    # Test SSH on NetBird
    if ssh -o ConnectTimeout=5 -o BatchMode=yes \
      "${THINKBLACK_USER}@${THINKBLACK_NETBIRD_IP}" "echo 'SSH OK'" >/dev/null 2>&1; then
      CONNECTION_IP="${THINKBLACK_NETBIRD_IP}"
      CONNECTION_HOST="${THINKBLACK_USER}@${THINKBLACK_NETBIRD_IP}"
      echo "✓ SSH access confirmed via NetBird"
    fi
  fi
fi

# Final check
if [[ -z "${CONNECTION_HOST}" ]]; then
  echo "❌ Could not establish SSH connection to ThinkBlack"
  echo "   Tried LAN IP: ${THINKBLACK_IP}"
  echo "   Tried NetBird IP: ${THINKBLACK_NETBIRD_IP}"
  echo ""
  echo "   Please ensure:"
  echo "   1. SSH key authentication is set up"
  echo "   2. SSH service is running on ThinkBlack"
  echo "   3. NetBird is connected on both systems (if using NetBird)"
  exit 1
fi

echo "→ Using connection: ${CONNECTION_HOST}"

# Create temporary directory for sync
TEMP_DIR=$(mktemp -d)
trap "rm -rf ${TEMP_DIR}" EXIT

echo ""
echo "→ Preparing configuration files..."

# Copy MCP config and adjust paths
cp "${LOCAL_MCP_CONFIG}" "${TEMP_DIR}/mcp.json"

# Adjust paths for ThinkBlack
# Replace current user's home with ThinkBlack user's home
sed -i'' -e "s|${HOME}|/home/${THINKBLACK_USER}|g" "${TEMP_DIR}/mcp.json"

# Also adjust any hardcoded paths that might be different
# (Add more path adjustments as needed)

echo "✓ Configuration prepared"

# Backup existing config on ThinkBlack
echo ""
echo "→ Backing up existing configuration on ThinkBlack..."
ssh "${CONNECTION_HOST}" << 'REMOTE_BACKUP'
  CURSOR_DIR="${HOME}/.cursor"
  if [[ -f "${CURSOR_DIR}/mcp.json" ]]; then
    BACKUP_FILE="${CURSOR_DIR}/mcp.json.backup.$(date +%Y%m%d_%H%M%S)"
    cp "${CURSOR_DIR}/mcp.json" "${BACKUP_FILE}"
    echo "✓ Backed up to ${BACKUP_FILE}"
  else
    echo "⚠ No existing mcp.json found (first-time setup)"
  fi
  mkdir -p "${CURSOR_DIR}"
REMOTE_BACKUP

# Transfer configuration
echo ""
echo "→ Transferring configuration to ThinkBlack..."
scp "${TEMP_DIR}/mcp.json" \
  "${CONNECTION_HOST}:${THINKBLACK_CURSOR_DIR}/mcp.json"

echo "✓ Configuration transferred"

# Verify on remote
echo ""
echo "→ Verifying configuration on ThinkBlack..."
ssh "${CONNECTION_HOST}" << 'REMOTE_VERIFY'
  CURSOR_DIR="${HOME}/.cursor"
  if [[ -f "${CURSOR_DIR}/mcp.json" ]]; then
    echo "✓ mcp.json exists"
    echo "  Size: $(stat -f%z "${CURSOR_DIR}/mcp.json" 2>/dev/null || stat -c%s "${CURSOR_DIR}/mcp.json" 2>/dev/null) bytes"
    echo "  Modified: $(stat -f%Sm "${CURSOR_DIR}/mcp.json" 2>/dev/null || stat -c%y "${CURSOR_DIR}/mcp.json" 2>/dev/null | cut -d' ' -f1-2)"
  else
    echo "❌ mcp.json not found after transfer"
    exit 1
  fi
REMOTE_VERIFY

# Check if JARVIS directory exists on ThinkBlack
echo ""
echo "→ Checking JARVIS installation on ThinkBlack..."
JARVIS_EXISTS=$(ssh "${CONNECTION_HOST}" \
  "test -d ~/Cursor_Projects/JARVIS && echo 'yes' || echo 'no'")

if [[ "${JARVIS_EXISTS}" == "no" ]]; then
  echo "⚠ Warning: JARVIS directory not found on ThinkBlack"
  echo "   Expected: ~/Cursor_Projects/JARVIS"
  echo "   You may need to clone or copy JARVIS separately"
else
  echo "✓ JARVIS directory found"
fi

# Check NetBird status on ThinkBlack
echo ""
echo "→ Checking NetBird status on ThinkBlack..."
NETBIRD_STATUS=$(ssh "${CONNECTION_HOST}" \
  "command -v netbird >/dev/null 2>&1 && netbird status 2>&1 | head -1 || echo 'not_installed'")

if [[ "${NETBIRD_STATUS}" == "not_installed" ]]; then
  echo "⚠ NetBird not installed on ThinkBlack"
  echo "   Install with: curl -fsSL https://pkgs.netbird.io/install.sh | sh"
elif echo "${NETBIRD_STATUS}" | grep -qi "connected\|running"; then
  echo "✓ NetBird is running on ThinkBlack"
else
  echo "⚠ NetBird installed but not running"
  echo "   Start with: netbird up --allow-server-ssh"
fi

echo ""
echo "============================================"
echo "✅ Configuration Sync Complete!"
echo "============================================"
echo ""
echo "Next steps on ThinkBlack:"
echo "1. Restart Cursor IDE to load the new MCP configuration"
echo "2. Verify JARVIS MCP servers are working"
echo "3. Test cursor-agent connectivity to other systems:"
echo "   - CommandCenter (192.168.1.98)"
echo "   - Chrome (192.168.1.109)"
echo "   - Silver (192.168.1.142)"
echo "   - RoguePurple (192.168.1.248)"
echo ""
echo "If NetBird is not running, start it for remote connectivity:"
echo "  netbird up --allow-server-ssh"
echo ""
