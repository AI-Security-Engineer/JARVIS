#!/usr/bin/env bash

# PLATFORM: Linux/macOS only. Windows users: run via WSL2.
# See Documentation/WINDOWS-WSL-SETUP.md
# Setup SSH key authentication to JARVIS-Kali
# Usage: ./setup-jarvis-kali-ssh.sh [host] [user]
# Author: SIGIL (Claude Opus 4.5)
# Created: 2026-02-08

set -euo pipefail

# Configuration
JARVIS_KALI_HOST="${1:-10.20.30.157}"
JARVIS_KALI_USER="${2:-jarvis}"
SSH_KEY="${HOME}/.ssh/id_ed25519"

echo "=== JARVIS-Kali SSH Setup ==="
echo "Target: ${JARVIS_KALI_USER}@${JARVIS_KALI_HOST}"
echo ""

# Check if SSH key exists
if [ ! -f "${SSH_KEY}" ]; then
    echo "Creating new SSH key..."
    ssh-keygen -t ed25519 -f "${SSH_KEY}" -C "$(hostname)-jarvis-sync" -N ""
fi

echo "SSH key: ${SSH_KEY}"
echo ""

# Test connectivity
echo "Testing connectivity..."
if ! ping -c 1 -W 3 "${JARVIS_KALI_HOST}" &>/dev/null; then
    echo "✗ Cannot reach ${JARVIS_KALI_HOST}"
    echo "  Make sure NetBird VPN is connected if using 10.x.x.x address"
    exit 1
fi
echo "✓ Host is reachable"
echo ""

# Add host key if needed
echo "Adding host key to known_hosts..."
ssh-keyscan -H "${JARVIS_KALI_HOST}" >> ~/.ssh/known_hosts 2>/dev/null || true
echo "✓ Host key added"
echo ""

# Copy SSH key
echo "Copying SSH public key to ${JARVIS_KALI_USER}@${JARVIS_KALI_HOST}..."
echo "You may be prompted for the remote password."
echo ""

if ssh-copy-id -i "${SSH_KEY}.pub" "${JARVIS_KALI_USER}@${JARVIS_KALI_HOST}"; then
    echo ""
    echo "✓ SSH key copied successfully"
else
    echo ""
    echo "✗ Failed to copy SSH key"
    echo ""
    echo "Manual method:"
    echo "  cat ${SSH_KEY}.pub | ssh ${JARVIS_KALI_USER}@${JARVIS_KALI_HOST} 'mkdir -p ~/.ssh && cat >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys'"
    exit 1
fi

# Test passwordless login
echo ""
echo "Testing passwordless SSH..."
if ssh -o BatchMode=yes -o ConnectTimeout=5 "${JARVIS_KALI_USER}@${JARVIS_KALI_HOST}" "hostname && echo 'SSH OK'" 2>/dev/null; then
    echo "✓ Passwordless SSH working!"
else
    echo "✗ Passwordless SSH not working"
    exit 1
fi

# Update credentials.env
CREDS_FILE="$(dirname "$0")/../jarvis-credentials/credentials.env"
if [ -f "${CREDS_FILE}" ]; then
    # Check if KALI_SSH_KEY_PATH is empty
    if grep -q "^KALI_SSH_KEY_PATH=$" "${CREDS_FILE}"; then
        echo ""
        echo "Updating credentials.env with SSH key path..."
        sed -i'' -e "s|^KALI_SSH_KEY_PATH=$|KALI_SSH_KEY_PATH=${SSH_KEY}|" "${CREDS_FILE}"
        echo "✓ Updated KALI_SSH_KEY_PATH in credentials.env"
    fi
fi

echo ""
echo "=== Setup Complete ==="
echo ""
echo "You can now use:"
echo "  python3 Automation/jarvis-bidirectional-sync.py --analyze"
echo "  python3 Automation/jarvis-bidirectional-sync.py --compare-tools"
echo "  python3 Automation/jarvis-bidirectional-sync.py --sync --direction push --dry-run"
