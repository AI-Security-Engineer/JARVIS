#!/usr/bin/env bash

# PLATFORM: Linux/macOS only. Windows users: run via WSL2.
# See Documentation/WINDOWS-WSL-SETUP.md
# ============================================================================
# Cursor Configuration Backup & Transfer Script for RoguePurple
# Purpose:
#   Backup current Cursor configuration and prepare for transfer to RoguePurple
#   Supports multiple transfer methods: SSH (direct/NetBird), rsync, manual
#
# Created: 2025-12-28
# ============================================================================

set -euo pipefail

JARVIS_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUTPUT_DIR="${JARVIS_ROOT}/Shared-Outputs/packages"
DATE_TAG="$(date +%Y-%m-%d_%H%M%S)"
PKG_NAME="cursor_config_roguepurple_${DATE_TAG}"
STAGING_DIR="${OUTPUT_DIR}/${PKG_NAME}"

CURSOR_DOT_DIR="${HOME}/.cursor"
CURSOR_USER_DIR="${HOME}/.config/Cursor/User"
CURSOR_CONFIG_DIR="${HOME}/.config/cursor"

# RoguePurple connection details
ROGUEPURPLE_HOST="roguepurple"
ROGUEPURPLE_USER="tgg"
ROGUEPURPLE_IP="192.168.1.248"
ROGUEPURPLE_NETBIRD_IP="100.127.99.151"
ROGUEPURPLE_TARGET_DIR="~/Cursor_Projects/JARVIS"

echo "============================================"
echo "Cursor Config Backup & Transfer for RoguePurple"
echo "Date: ${DATE_TAG}"
echo "JARVIS_ROOT: ${JARVIS_ROOT}"
echo "Output: ${OUTPUT_DIR}/${PKG_NAME}.tar.gz"
echo "============================================"
echo ""

# Create staging directory
mkdir -p "${OUTPUT_DIR}"
rm -rf "${STAGING_DIR}"
mkdir -p "${STAGING_DIR}"/{cursor-config,cursor-user,cursor-state,docs,scripts}

# ----------------------------------------------------------------------------
# 1) Backup MCP Configuration
# ----------------------------------------------------------------------------
echo "📦 Step 1: Backing up MCP configuration..."
mkdir -p "${STAGING_DIR}/cursor-config/.cursor"

if [[ -f "${CURSOR_DOT_DIR}/mcp.json" ]]; then
  cp "${CURSOR_DOT_DIR}/mcp.json" "${STAGING_DIR}/cursor-config/.cursor/mcp.json"
  echo "  ✓ Copied ~/.cursor/mcp.json"

  # Create path-adjusted version for RoguePurple
  sed "s|${HOME}|/home/${ROGUEPURPLE_USER}|g" "${CURSOR_DOT_DIR}/mcp.json" \
    > "${STAGING_DIR}/cursor-config/.cursor/mcp.json.roguepurple" || true
  echo "  ✓ Created path-adjusted mcp.json.roguepurple"
else
  echo "  ⚠ Warning: ~/.cursor/mcp.json not found"
fi

# Backup all mcp.json backups
if ls "${CURSOR_DOT_DIR}"/mcp.json.backup* 1>/dev/null 2>&1; then
  cp "${CURSOR_DOT_DIR}"/mcp.json.backup* "${STAGING_DIR}/cursor-config/.cursor/" 2>/dev/null || true
  echo "  ✓ Copied MCP backup files"
fi

# ----------------------------------------------------------------------------
# 2) Backup Extension Configuration
# ----------------------------------------------------------------------------
echo ""
echo "📦 Step 2: Backing up extension configuration..."
mkdir -p "${STAGING_DIR}/cursor-config/.cursor/extensions"

if [[ -f "${CURSOR_DOT_DIR}/extensions/extensions.json" ]]; then
  cp "${CURSOR_DOT_DIR}/extensions/extensions.json" \
    "${STAGING_DIR}/cursor-config/.cursor/extensions/extensions.json"
  echo "  ✓ Copied extensions.json"
fi

if [[ -d "${CURSOR_DOT_DIR}/extensions" ]]; then
  (cd "${CURSOR_DOT_DIR}/extensions" && \
    find . -maxdepth 1 -type d -name ".*" -prune -o -type d -print | \
    sed 's:^\./::' | sort) > \
    "${STAGING_DIR}/cursor-config/.cursor/extensions/installed_extensions.txt" 2>/dev/null || true
  echo "  ✓ Captured installed extensions list"
fi

# ----------------------------------------------------------------------------
# 3) Backup User Settings
# ----------------------------------------------------------------------------
echo ""
echo "📦 Step 3: Backing up user settings..."
mkdir -p "${STAGING_DIR}/cursor-user/Cursor/User"

for file in settings.json keybindings.json; do
  if [[ -f "${CURSOR_USER_DIR}/${file}" ]]; then
    cp "${CURSOR_USER_DIR}/${file}" \
      "${STAGING_DIR}/cursor-user/Cursor/User/${file}"
    echo "  ✓ Copied ${file}"
  fi
done

if [[ -d "${CURSOR_USER_DIR}/snippets" ]]; then
  cp -r "${CURSOR_USER_DIR}/snippets" \
    "${STAGING_DIR}/cursor-user/Cursor/User/" 2>/dev/null || true
  echo "  ✓ Copied snippets/"
fi

# ----------------------------------------------------------------------------
# 4) Backup Cursor State (optional, smaller files)
# ----------------------------------------------------------------------------
echo ""
echo "📦 Step 4: Backing up essential state files..."
mkdir -p "${STAGING_DIR}/cursor-state"

# CLI config
if [[ -f "${CURSOR_DOT_DIR}/cli-config.json" ]]; then
  cp "${CURSOR_DOT_DIR}/cli-config.json" \
    "${STAGING_DIR}/cursor-state/cli-config.json"
  echo "  ✓ Copied cli-config.json"
fi

# Auth config (if exists, may contain tokens)
if [[ -f "${CURSOR_CONFIG_DIR}/auth.json" ]]; then
  echo "  ⚠ Note: auth.json exists but not copied (contains sensitive tokens)"
  echo "     You may need to re-authenticate on RoguePurple"
fi

# ----------------------------------------------------------------------------
# 5) Create Restore Script for RoguePurple
# ----------------------------------------------------------------------------
echo ""
echo "📦 Step 5: Creating restore script..."
cat > "${STAGING_DIR}/scripts/restore-on-roguepurple.sh" << 'RESTORE_SCRIPT'
#!/usr/bin/env bash
# Restore Cursor Configuration on RoguePurple
# Run this script on RoguePurple after transferring the package

set -euo pipefail

SRC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CURSOR_DOT_DIR="${HOME}/.cursor"
CURSOR_USER_DIR="${HOME}/.config/Cursor/User"

echo "============================================"
echo "Restoring Cursor Configuration on RoguePurple"
echo "============================================"

# Backup existing files
backup_file() {
  local f="$1"
  if [[ -f "${f}" ]]; then
    cp "${f}" "${f}.bak.$(date +%Y%m%d_%H%M%S)"
    echo "  ✓ Backed up: ${f}"
  fi
}

# Create directories
mkdir -p "${CURSOR_DOT_DIR}"
mkdir -p "${CURSOR_USER_DIR}"
mkdir -p "${CURSOR_DOT_DIR}/extensions"

# Restore MCP config (use path-adjusted version if available)
if [[ -f "${SRC_DIR}/cursor-config/.cursor/mcp.json.roguepurple" ]]; then
  backup_file "${CURSOR_DOT_DIR}/mcp.json"
  cp "${SRC_DIR}/cursor-config/.cursor/mcp.json.roguepurple" \
    "${CURSOR_DOT_DIR}/mcp.json"
  echo "  ✓ Restored ~/.cursor/mcp.json (path-adjusted)"
elif [[ -f "${SRC_DIR}/cursor-config/.cursor/mcp.json" ]]; then
  backup_file "${CURSOR_DOT_DIR}/mcp.json"
  # Manual path adjustment needed
  sed "s|/home/augustine|${HOME}|g" \
    "${SRC_DIR}/cursor-config/.cursor/mcp.json" > \
    "${CURSOR_DOT_DIR}/mcp.json"
  echo "  ✓ Restored ~/.cursor/mcp.json (manual path adjustment)"
fi

# Restore extensions manifest
if [[ -f "${SRC_DIR}/cursor-config/.cursor/extensions/extensions.json" ]]; then
  backup_file "${CURSOR_DOT_DIR}/extensions/extensions.json"
  cp "${SRC_DIR}/cursor-config/.cursor/extensions/extensions.json" \
    "${CURSOR_DOT_DIR}/extensions/extensions.json"
  echo "  ✓ Restored extensions.json"
fi

# Restore user settings
for file in settings.json keybindings.json; do
  if [[ -f "${SRC_DIR}/cursor-user/Cursor/User/${file}" ]]; then
    backup_file "${CURSOR_USER_DIR}/${file}"
    cp "${SRC_DIR}/cursor-user/Cursor/User/${file}" \
      "${CURSOR_USER_DIR}/${file}"
    echo "  ✓ Restored ${file}"
  fi
done

# Restore snippets
if [[ -d "${SRC_DIR}/cursor-user/Cursor/User/snippets" ]]; then
  rm -rf "${CURSOR_USER_DIR}/snippets" 2>/dev/null || true
  cp -r "${SRC_DIR}/cursor-user/Cursor/User/snippets" \
    "${CURSOR_USER_DIR}/"
  echo "  ✓ Restored snippets/"
fi

# Restore CLI config
if [[ -f "${SRC_DIR}/cursor-state/cli-config.json" ]]; then
  backup_file "${CURSOR_DOT_DIR}/cli-config.json"
  cp "${SRC_DIR}/cursor-state/cli-config.json" \
    "${CURSOR_DOT_DIR}/cli-config.json"
  echo "  ✓ Restored cli-config.json"
fi

echo ""
echo "✅ Configuration restored!"
echo ""
echo "Next steps:"
echo "1. Restart Cursor IDE to load the new configuration"
echo "2. Re-authenticate if prompted (auth.json not transferred for security)"
echo "3. Install extensions from the list in:"
echo "   ${CURSOR_DOT_DIR}/extensions/installed_extensions.txt"
RESTORE_SCRIPT
chmod +x "${STAGING_DIR}/scripts/restore-on-roguepurple.sh"

# ----------------------------------------------------------------------------
# 6) Create Transfer Scripts
# ----------------------------------------------------------------------------
echo ""
echo "📦 Step 6: Creating transfer scripts..."

# SSH Transfer Script (Direct IP)
cat > "${STAGING_DIR}/scripts/transfer-via-ssh-direct.sh" << TRANSFER_SSH
#!/usr/bin/env bash
# Transfer package to RoguePurple via SSH (direct IP)
set -euo pipefail

PKG_DIR="\$(cd "\$(dirname "\${BASH_SOURCE[0]}")/.." && pwd)"
TARGET="${ROGUEPURPLE_USER}@${ROGUEPURPLE_IP}:${ROGUEPURPLE_TARGET_DIR}/packages/"

echo "Transferring to ${ROGUEPURPLE_IP}..."
scp -r "\${PKG_DIR}" "\${TARGET}"
echo "✅ Transfer complete!"
echo ""
echo "On RoguePurple, run:"
echo "  cd ${ROGUEPURPLE_TARGET_DIR}/packages/${PKG_NAME}"
echo "  ./scripts/restore-on-roguepurple.sh"
TRANSFER_SSH
chmod +x "${STAGING_DIR}/scripts/transfer-via-ssh-direct.sh"

# SSH Transfer Script (NetBird)
cat > "${STAGING_DIR}/scripts/transfer-via-ssh-netbird.sh" << TRANSFER_NETBIRD
#!/usr/bin/env bash
# Transfer package to RoguePurple via SSH (NetBird)
set -euo pipefail

PKG_DIR="\$(cd "\$(dirname "\${BASH_SOURCE[0]}")/.." && pwd)"
TARGET="${ROGUEPURPLE_USER}@${ROGUEPURPLE_HOST}:${ROGUEPURPLE_TARGET_DIR}/packages/"

echo "Transferring via NetBird (${ROGUEPURPLE_HOST})..."
scp -r "\${PKG_DIR}" "\${TARGET}"
echo "✅ Transfer complete!"
echo ""
echo "On RoguePurple, run:"
echo "  cd ${ROGUEPURPLE_TARGET_DIR}/packages/${PKG_NAME}"
echo "  ./scripts/restore-on-roguepurple.sh"
TRANSFER_NETBIRD
chmod +x "${STAGING_DIR}/scripts/transfer-via-ssh-netbird.sh"

# Rsync Transfer Script
cat > "${STAGING_DIR}/scripts/transfer-via-rsync.sh" << TRANSFER_RSYNC
#!/usr/bin/env bash
# Transfer package to RoguePurple via rsync (more efficient for updates)
set -euo pipefail

PKG_DIR="\$(cd "\$(dirname "\${BASH_SOURCE[0]}")/.." && pwd)"
TARGET="${ROGUEPURPLE_USER}@${ROGUEPURPLE_IP}:${ROGUEPURPLE_TARGET_DIR}/packages/"

echo "Syncing to ${ROGUEPURPLE_IP} via rsync..."
rsync -avz --progress "\${PKG_DIR}/" "\${TARGET}${PKG_NAME}/"
echo "✅ Sync complete!"
TRANSFER_RSYNC
chmod +x "${STAGING_DIR}/scripts/transfer-via-rsync.sh"

# ----------------------------------------------------------------------------
# 7) Create Documentation
# ----------------------------------------------------------------------------
echo ""
echo "📦 Step 7: Creating documentation..."
cat > "${STAGING_DIR}/docs/TRANSFER-GUIDE.md" << EOF
# Cursor Configuration Transfer Guide for RoguePurple

**Created:** ${DATE_TAG}
**Source:** $(hostname)
**Target:** RoguePurple (${ROGUEPURPLE_IP} / ${ROGUEPURPLE_NETBIRD_IP})

## Package Contents

- \`cursor-config/\` - MCP configuration and extensions
- \`cursor-user/\` - User settings, keybindings, snippets
- \`cursor-state/\` - CLI configuration
- \`scripts/\` - Transfer and restore scripts
- \`docs/\` - This documentation

## Transfer Methods

### Method 1: SSH Direct (Local Network)
\`\`\`bash
cd ${OUTPUT_DIR}/${PKG_NAME}
./scripts/transfer-via-ssh-direct.sh
\`\`\`

**Requirements:**
- RoguePurple must be on same network (192.168.1.x)
- SSH service running on RoguePurple
- SSH key authentication configured

### Method 2: SSH via NetBird
\`\`\`bash
cd ${OUTPUT_DIR}/${PKG_NAME}
./scripts/transfer-via-ssh-netbird.sh
\`\`\`

**Requirements:**
- NetBird running and logged in on both machines
- SSH key authentication configured
- NetBird connectivity verified

**Check NetBird status:**
\`\`\`bash
netbird status
netbird up  # If not logged in
\`\`\`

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
# Then on RoguePurple:
tar -xzf ${PKG_NAME}.tar.gz
cd ${PKG_NAME}
./scripts/restore-on-roguepurple.sh
\`\`\`

## On RoguePurple

After transfer, restore the configuration:

\`\`\`bash
cd ${ROGUEPURPLE_TARGET_DIR}/packages/${PKG_NAME}
./scripts/restore-on-roguepurple.sh
\`\`\`

Then:
1. Restart Cursor IDE
2. Re-authenticate if prompted
3. Install extensions from the list

## Connectivity Check

Test connectivity before transfer:

\`\`\`bash
# Direct IP
ping ${ROGUEPURPLE_IP}
ssh ${ROGUEPURPLE_USER}@${ROGUEPURPLE_IP} "echo 'Connected'"

# NetBird
ping ${ROGUEPURPLE_NETBIRD_IP}
ssh ${ROGUEPURPLE_HOST} "echo 'Connected'"
\`\`\`

## What Gets Transferred

✅ **Included:**
- MCP server configuration (\`mcp.json\`)
- Extension manifest and list
- User settings (\`settings.json\`)
- Keybindings (\`keybindings.json\`)
- Code snippets
- CLI configuration

❌ **Excluded (for security/size):**
- Authentication tokens (\`auth.json\`)
- Chat history
- Workspace storage
- Extension binaries (will reinstall)
- Cache files

## Path Adjustments

The restore script automatically adjusts paths from:
- \`/home/augustine\` → \`/home/${ROGUEPURPLE_USER}\`

If you have custom paths in MCP config, you may need to edit manually.

## Troubleshooting

**SSH Connection Refused:**
- Check SSH service: \`sudo systemctl status ssh\`
- Verify firewall rules
- Check SSH key authentication

**NetBird Timeout:**
- Run \`netbird up\` to log in
- Verify NetBird status: \`netbird status\`
- Check NetBird connectivity: \`netbird ping ${ROGUEPURPLE_NETBIRD_IP}\`

**Path Issues:**
- Edit \`~/.cursor/mcp.json\` manually after restore
- Update \`JARVIS_ROOT\` environment variable if different

## Security Notes

- This package contains MCP configuration which may include API tokens
- Treat as sensitive data
- Use encrypted transfer methods for production
- Review \`mcp.json\` before restoring to ensure no hardcoded paths
EOF

# ----------------------------------------------------------------------------
# 8) Create Archive
# ----------------------------------------------------------------------------
echo ""
echo "📦 Step 8: Creating archive..."
(cd "${OUTPUT_DIR}" && tar -czf "${PKG_NAME}.tar.gz" "${PKG_NAME}")
ARCHIVE_SIZE=$(du -h "${OUTPUT_DIR}/${PKG_NAME}.tar.gz" | cut -f1)
echo "  ✓ Created: ${OUTPUT_DIR}/${PKG_NAME}.tar.gz"
echo "  ✓ Size: ${ARCHIVE_SIZE}"

# ----------------------------------------------------------------------------
# 9) Connectivity Check
# ----------------------------------------------------------------------------
echo ""
echo "============================================"
echo "Connectivity Check"
echo "============================================"

# Check direct IP
if ping -c 1 -W 2 "${ROGUEPURPLE_IP}" >/dev/null 2>&1; then
  echo "✅ Direct IP (${ROGUEPURPLE_IP}): Reachable"
else
  echo "❌ Direct IP (${ROGUEPURPLE_IP}): Not reachable"
fi

# Check NetBird
if ping -c 1 -W 2 "${ROGUEPURPLE_NETBIRD_IP}" >/dev/null 2>&1; then
  echo "✅ NetBird IP (${ROGUEPURPLE_NETBIRD_IP}): Reachable"
else
  echo "❌ NetBird IP (${ROGUEPURPLE_NETBIRD_IP}): Not reachable"
  echo "   Run 'netbird up' to log in to NetBird"
fi

# Check SSH direct
if ssh -o ConnectTimeout=3 -o BatchMode=yes \
  "${ROGUEPURPLE_USER}@${ROGUEPURPLE_IP}" "echo 'test'" >/dev/null 2>&1; then
  echo "✅ SSH Direct: Working"
else
  echo "❌ SSH Direct: Not working (may need key setup)"
fi

# Check SSH NetBird
if ssh -o ConnectTimeout=3 -o BatchMode=yes \
  "${ROGUEPURPLE_HOST}" "echo 'test'" >/dev/null 2>&1; then
  echo "✅ SSH NetBird: Working"
else
  echo "❌ SSH NetBird: Not working (may need NetBird login or key setup)"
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
echo "3. See full guide: ${STAGING_DIR}/docs/TRANSFER-GUIDE.md"
echo ""
