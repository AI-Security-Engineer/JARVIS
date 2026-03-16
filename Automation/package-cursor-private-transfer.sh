#!/usr/bin/env bash
# ============================================================================
# Cursor Private Transfer Packager (JARVIS)
# Purpose:
#   Create a single PRIVATE bundle for migrating your Cursor MCP setup +
#   essential Cursor user preferences + JARVIS packages to another machine.
#
# What it includes (kept intentionally small):
#   - ~/.cursor/mcp.json (+ backup if present)
#   - ~/.cursor/extensions/extensions.json + installed extensions list
#   - ~/.config/Cursor/User/{settings.json,keybindings.json,snippets/}
#   - Freshly-built JARVIS packages:
#       - jarvis-cursor-complete-package.tar.gz
#       - jarvis-credentials.tar.gz
#       - mcp_env_private.tar.gz (from Automation/package_mcp_env.sh)
#
# What it EXCLUDES (large / cache-heavy):
#   - ~/.config/Cursor (Caches, Local Storage, Workspaces, etc.)
#   - ~/.config/Cursor/User/workspaceStorage, History (can be 100s of MB)
#   - ~/.cursor/chats, browser logs, and other large state
#
# Output:
#   Shared-Outputs/packages/cursor_private_transfer_<YYYY-MM-DD>.tar.gz
# ============================================================================

set -euo pipefail

JARVIS_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUTPUT_DIR="${JARVIS_ROOT}/Shared-Outputs/packages"
DATE_TAG="$(date +%Y-%m-%d)"
PKG_NAME="cursor_private_transfer_${DATE_TAG}"
STAGING_DIR="${OUTPUT_DIR}/${PKG_NAME}"

CURSOR_DOT_DIR="${HOME}/.cursor"
CURSOR_USER_DIR="${HOME}/.config/Cursor/User"

echo "============================================"
echo "Cursor Private Transfer Packager (JARVIS)"
echo "Date: ${DATE_TAG}"
echo "JARVIS_ROOT: ${JARVIS_ROOT}"
echo "Output: ${OUTPUT_DIR}/${PKG_NAME}.tar.gz"
echo "============================================"

mkdir -p "${OUTPUT_DIR}"
rm -rf "${STAGING_DIR}"
mkdir -p "${STAGING_DIR}"/{cursor-config,cursor-user,jarvis-packages,docs}

# ----------------------------------------------------------------------------
# 1) Capture MCP config (private)
# ----------------------------------------------------------------------------
mkdir -p "${STAGING_DIR}/cursor-config/.cursor"

if [[ -f "${CURSOR_DOT_DIR}/mcp.json" ]]; then
  cp "${CURSOR_DOT_DIR}/mcp.json" "${STAGING_DIR}/cursor-config/.cursor/mcp.json"
  echo "✓ Copied ~/.cursor/mcp.json"
else
  echo "⚠ Warning: ~/.cursor/mcp.json not found (MCP config will not be copied)"
fi

if [[ -f "${CURSOR_DOT_DIR}/mcp.json.backup" ]]; then
  cp "${CURSOR_DOT_DIR}/mcp.json.backup" "${STAGING_DIR}/cursor-config/.cursor/mcp.json.backup"
  echo "✓ Copied ~/.cursor/mcp.json.backup"
fi

# ----------------------------------------------------------------------------
# 2) Capture extension manifest + installed list (small)
# ----------------------------------------------------------------------------
mkdir -p "${STAGING_DIR}/cursor-config/.cursor/extensions"

if [[ -f "${CURSOR_DOT_DIR}/extensions/extensions.json" ]]; then
  cp "${CURSOR_DOT_DIR}/extensions/extensions.json" "${STAGING_DIR}/cursor-config/.cursor/extensions/extensions.json"
  echo "✓ Copied ~/.cursor/extensions/extensions.json"
else
  echo "⚠ Warning: ~/.cursor/extensions/extensions.json not found"
fi

if [[ -d "${CURSOR_DOT_DIR}/extensions" ]]; then
  # List installed extension folders (offline reproducibility)
  (cd "${CURSOR_DOT_DIR}/extensions" && ls -1d */ 2>/dev/null | sed 's:/$::' | sort) \
    > "${STAGING_DIR}/cursor-config/.cursor/extensions/installed_extensions.txt" || true
  echo "✓ Captured installed extensions list"
fi

# ----------------------------------------------------------------------------
# 3) Capture essential Cursor user prefs (small, portable)
# ----------------------------------------------------------------------------
mkdir -p "${STAGING_DIR}/cursor-user/Cursor/User"

if [[ -f "${CURSOR_USER_DIR}/settings.json" ]]; then
  cp "${CURSOR_USER_DIR}/settings.json" "${STAGING_DIR}/cursor-user/Cursor/User/settings.json"
  echo "✓ Copied Cursor User settings.json"
else
  echo "⚠ Warning: ${CURSOR_USER_DIR}/settings.json not found"
fi

if [[ -f "${CURSOR_USER_DIR}/keybindings.json" ]]; then
  cp "${CURSOR_USER_DIR}/keybindings.json" "${STAGING_DIR}/cursor-user/Cursor/User/keybindings.json"
  echo "✓ Copied Cursor User keybindings.json"
fi

if [[ -d "${CURSOR_USER_DIR}/snippets" ]]; then
  cp -r "${CURSOR_USER_DIR}/snippets" "${STAGING_DIR}/cursor-user/Cursor/User/"
  echo "✓ Copied Cursor User snippets/"
fi

# ----------------------------------------------------------------------------
# 4) Build/refresh JARVIS + MCP packages (so MCP configs remain intact)
# ----------------------------------------------------------------------------
echo ""
echo "Refreshing JARVIS packaging artifacts..."

if [[ -x "${JARVIS_ROOT}/package-cursor-jarvis.sh" ]]; then
  (cd "${JARVIS_ROOT}" && bash "${JARVIS_ROOT}/package-cursor-jarvis.sh" >/dev/null)
  echo "✓ Built jarvis-cursor-complete-package.tar.gz and jarvis-credentials.tar.gz"
else
  echo "⚠ Warning: ${JARVIS_ROOT}/package-cursor-jarvis.sh not found or not executable"
fi

if [[ -x "${JARVIS_ROOT}/Automation/package_mcp_env.sh" ]]; then
  (cd "${JARVIS_ROOT}" && bash "${JARVIS_ROOT}/Automation/package_mcp_env.sh" >/dev/null)
  echo "✓ Built Shared-Outputs/packages/mcp_env_private.tar.gz"
else
  echo "⚠ Warning: Automation/package_mcp_env.sh not found or not executable"
fi

# Copy artifacts into the single transfer bundle
for f in \
  "${JARVIS_ROOT}/jarvis-cursor-complete-package.tar.gz" \
  "${JARVIS_ROOT}/jarvis-credentials.tar.gz" \
  "${OUTPUT_DIR}/mcp_env_private.tar.gz" \
  "${OUTPUT_DIR}/mcp_env_sanitised.tar.gz"
do
  if [[ -f "${f}" ]]; then
    cp "${f}" "${STAGING_DIR}/jarvis-packages/"
  fi
done

# ----------------------------------------------------------------------------
# 5) Create restore script + README
# ----------------------------------------------------------------------------
cat > "${STAGING_DIR}/restore-on-laptop.sh" << 'RESTORE'
#!/usr/bin/env bash
set -euo pipefail

echo "============================================"
echo "Cursor + JARVIS Private Restore Script"
echo "============================================"

SRC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

mkdir -p "${HOME}/.cursor"
mkdir -p "${HOME}/.config/Cursor/User"

backup_file() {
  local f="$1"
  if [[ -f "${f}" ]]; then
    cp "${f}" "${f}.bak.$(date +%Y%m%d_%H%M%S)"
  fi
}

# Restore MCP config
if [[ -f "${SRC_DIR}/cursor-config/.cursor/mcp.json" ]]; then
  backup_file "${HOME}/.cursor/mcp.json"
  cp "${SRC_DIR}/cursor-config/.cursor/mcp.json" "${HOME}/.cursor/mcp.json"
  echo "✓ Restored ~/.cursor/mcp.json"
fi

if [[ -f "${SRC_DIR}/cursor-config/.cursor/mcp.json.backup" ]]; then
  cp "${SRC_DIR}/cursor-config/.cursor/mcp.json.backup" "${HOME}/.cursor/mcp.json.backup"
  echo "✓ Restored ~/.cursor/mcp.json.backup"
fi

# Restore extensions manifest + list
mkdir -p "${HOME}/.cursor/extensions"
if [[ -f "${SRC_DIR}/cursor-config/.cursor/extensions/extensions.json" ]]; then
  backup_file "${HOME}/.cursor/extensions/extensions.json"
  cp "${SRC_DIR}/cursor-config/.cursor/extensions/extensions.json" "${HOME}/.cursor/extensions/extensions.json"
  echo "✓ Restored ~/.cursor/extensions/extensions.json"
fi
if [[ -f "${SRC_DIR}/cursor-config/.cursor/extensions/installed_extensions.txt" ]]; then
  cp "${SRC_DIR}/cursor-config/.cursor/extensions/installed_extensions.txt" "${HOME}/.cursor/extensions/installed_extensions.txt"
  echo "✓ Wrote ~/.cursor/extensions/installed_extensions.txt"
fi

# Restore Cursor user preferences (small subset)
if [[ -f "${SRC_DIR}/cursor-user/Cursor/User/settings.json" ]]; then
  backup_file "${HOME}/.config/Cursor/User/settings.json"
  cp "${SRC_DIR}/cursor-user/Cursor/User/settings.json" "${HOME}/.config/Cursor/User/settings.json"
  echo "✓ Restored Cursor User settings.json"
fi
if [[ -f "${SRC_DIR}/cursor-user/Cursor/User/keybindings.json" ]]; then
  backup_file "${HOME}/.config/Cursor/User/keybindings.json"
  cp "${SRC_DIR}/cursor-user/Cursor/User/keybindings.json" "${HOME}/.config/Cursor/User/keybindings.json"
  echo "✓ Restored Cursor User keybindings.json"
fi
if [[ -d "${SRC_DIR}/cursor-user/Cursor/User/snippets" ]]; then
  rm -rf "${HOME}/.config/Cursor/User/snippets" 2>/dev/null || true
  cp -r "${SRC_DIR}/cursor-user/Cursor/User/snippets" "${HOME}/.config/Cursor/User/"
  echo "✓ Restored Cursor User snippets/"
fi

echo ""
echo "Next:"
echo "1) Extract and install JARVIS package:"
echo "   tar -xzf jarvis-packages/jarvis-cursor-complete-package.tar.gz"
echo "   cd jarvis-cursor-complete-package && ./install.sh"
echo ""
echo "2) Restart Cursor so MCP servers and settings load."
RESTORE
chmod +x "${STAGING_DIR}/restore-on-laptop.sh"

cat > "${STAGING_DIR}/docs/README-PRIVATE-TRANSFER.md" << EOF
# Cursor Private Transfer Bundle (JARVIS)

**Created:** ${DATE_TAG}
**Type:** PRIVATE (may contain credentials via MCP config and JARVIS credentials package)

## What this bundle contains

- \`cursor-config/.cursor/mcp.json\` (your MCP config as-is)
- \`cursor-user/Cursor/User/settings.json\`, \`keybindings.json\`, \`snippets/\` (your Cursor preferences)
- \`jarvis-packages/\`:
  - \`jarvis-cursor-complete-package.tar.gz\`
  - \`jarvis-credentials.tar.gz\` (SENSITIVE)
  - \`mcp_env_private.tar.gz\` (SENSITIVE)

## On your laptop

1. Extract this bundle:

   \`\`\`bash
   tar -xzf ${PKG_NAME}.tar.gz
   cd ${PKG_NAME}
   \`\`\`

2. Restore Cursor config + prefs:

   \`\`\`bash
   ./restore-on-laptop.sh
   \`\`\`

3. Install JARVIS MCP servers (recommended path):

   \`\`\`bash
   tar -xzf jarvis-packages/jarvis-cursor-complete-package.tar.gz
   cd jarvis-cursor-complete-package
   ./install.sh
   \`\`\`

4. Restart Cursor.

## Security notes

- Treat this entire bundle as **sensitive**.
- Prefer encrypted transfer (e.g., \`gpg --symmetric --cipher-algo AES256 <file>\`) if moving via USB/cloud.
EOF

# ----------------------------------------------------------------------------
# 6) Create final archive
# ----------------------------------------------------------------------------
echo ""
echo "Creating final archive..."
(cd "${OUTPUT_DIR}" && tar -czf "${PKG_NAME}.tar.gz" "${PKG_NAME}")
echo "✓ Created: ${OUTPUT_DIR}/${PKG_NAME}.tar.gz"
echo "Size: $(du -h "${OUTPUT_DIR}/${PKG_NAME}.tar.gz" | cut -f1)"

echo ""
echo "Done."
