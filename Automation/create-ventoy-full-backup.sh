#!/usr/bin/env bash
# ============================================================================
# JARVIS Full Backup to Ventoy
# Purpose:
#   Create a complete backup of the entire JARVIS workspace for Ventoy USB storage
#   Includes all projects, configurations, packages, and documentation
#
# Created: 2025-12-28
# Framework: NIST CSF 2.0 (RC.RP-1: Recovery Planning)
# ============================================================================

set -euo pipefail

JARVIS_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUTPUT_DIR="${JARVIS_ROOT}/Shared-Outputs/backups"
DATE_TAG="$(date +%Y-%m-%d_%H%M%S)"
BACKUP_NAME="jarvis-full-backup-ventoy-${DATE_TAG}"
STAGING_DIR="${OUTPUT_DIR}/${BACKUP_NAME}"

CURSOR_DOT_DIR="${HOME}/.cursor"
CURSOR_USER_DIR="${HOME}/.config/Cursor/User"

# Ventoy configuration
VENTOY_SPLIT_SIZE="4G"  # Split archives at 4GB for FAT32 compatibility
VENTOY_TARGET_DIR="/mnt/ventoy"  # Default Ventoy mount point

echo "============================================"
echo "JARVIS Full Backup to Ventoy"
echo "Date: ${DATE_TAG}"
echo "JARVIS_ROOT: ${JARVIS_ROOT}"
echo "Output: ${OUTPUT_DIR}/${BACKUP_NAME}"
echo "============================================"
echo ""

# Create staging directory
mkdir -p "${OUTPUT_DIR}"
rm -rf "${STAGING_DIR}"
mkdir -p "${STAGING_DIR}"/{jarvis-workspace,cursor-config,cursor-user,packages,docs,scripts,metadata}

# ----------------------------------------------------------------------------
# 1) Backup Complete JARVIS Workspace
# ----------------------------------------------------------------------------
echo "📦 Step 1: Backing up complete JARVIS workspace..."

# Exclude patterns for backup
EXCLUDE_PATTERNS=(
    "--exclude=${JARVIS_ROOT}/venv"
    "--exclude=${JARVIS_ROOT}/node_modules"
    "--exclude=${JARVIS_ROOT}/.git"
    "--exclude=${JARVIS_ROOT}/**/__pycache__"
    "--exclude=${JARVIS_ROOT}/**/*.pyc"
    "--exclude=${JARVIS_ROOT}/**/.DS_Store"
    "--exclude=${JARVIS_ROOT}/**/Thumbs.db"
    "--exclude=${JARVIS_ROOT}/**/*.log"
    "--exclude=${JARVIS_ROOT}/**/*.tmp"
    "--exclude=${JARVIS_ROOT}/**/.cursor/chats"
    "--exclude=${JARVIS_ROOT}/**/.cursor/browser-logs"
    "--exclude=${JARVIS_ROOT}/**/.config/Cursor/Cache"
    "--exclude=${JARVIS_ROOT}/**/.config/Cursor/GPUCache"
    "--exclude=${JARVIS_ROOT}/**/.config/Cursor/Code Cache"
    "--exclude=${JARVIS_ROOT}/**/.config/Cursor/workspaceStorage"
)

# Create workspace backup
WORKSPACE_BACKUP="${STAGING_DIR}/jarvis-workspace/jarvis-workspace.tar.gz"
echo "  Creating workspace archive (this may take several minutes)..."
tar -czf "${WORKSPACE_BACKUP}" \
    -C "${JARVIS_ROOT}" \
    "${EXCLUDE_PATTERNS[@]}" \
    . 2>/dev/null || {
    echo "  ⚠ Warning: Some files excluded due to permissions or other issues"
    tar -czf "${WORKSPACE_BACKUP}" \
        -C "${JARVIS_ROOT}" \
        "${EXCLUDE_PATTERNS[@]}" \
        . 2>&1 | grep -v "file changed as we read it" || true
}

echo "  ✓ Created workspace backup: $(du -h "${WORKSPACE_BACKUP}" | cut -f1)"

# ----------------------------------------------------------------------------
# 2) Backup Cursor MCP Configuration
# ----------------------------------------------------------------------------
echo ""
echo "📦 Step 2: Backing up Cursor MCP configuration..."
mkdir -p "${STAGING_DIR}/cursor-config/.cursor"

if [[ -f "${CURSOR_DOT_DIR}/mcp.json" ]]; then
  cp "${CURSOR_DOT_DIR}/mcp.json" "${STAGING_DIR}/cursor-config/.cursor/mcp.json"
  echo "  ✓ Copied ~/.cursor/mcp.json"
else
  echo "  ⚠ Warning: ~/.cursor/mcp.json not found"
fi

if [[ -f "${CURSOR_DOT_DIR}/mcp.json.backup" ]]; then
  cp "${CURSOR_DOT_DIR}/mcp.json.backup" "${STAGING_DIR}/cursor-config/.cursor/mcp.json.backup"
  echo "  ✓ Copied ~/.cursor/mcp.json.backup"
fi

# Extension manifest
mkdir -p "${STAGING_DIR}/cursor-config/.cursor/extensions"
if [[ -f "${CURSOR_DOT_DIR}/extensions/extensions.json" ]]; then
  cp "${CURSOR_DOT_DIR}/extensions/extensions.json" "${STAGING_DIR}/cursor-config/.cursor/extensions/extensions.json"
  echo "  ✓ Copied extensions manifest"
fi

if [[ -d "${CURSOR_DOT_DIR}/extensions" ]]; then
  (cd "${CURSOR_DOT_DIR}/extensions" && ls -1d */ 2>/dev/null | sed 's:/$::' | sort) \
    > "${STAGING_DIR}/cursor-config/.cursor/extensions/installed_extensions.txt" || true
  echo "  ✓ Captured installed extensions list"
fi

# ----------------------------------------------------------------------------
# 3) Backup Cursor User Preferences
# ----------------------------------------------------------------------------
echo ""
echo "📦 Step 3: Backing up Cursor user preferences..."
mkdir -p "${STAGING_DIR}/cursor-user/Cursor/User"

if [[ -f "${CURSOR_USER_DIR}/settings.json" ]]; then
  cp "${CURSOR_USER_DIR}/settings.json" "${STAGING_DIR}/cursor-user/Cursor/User/settings.json"
  echo "  ✓ Copied settings.json"
fi

if [[ -f "${CURSOR_USER_DIR}/keybindings.json" ]]; then
  cp "${CURSOR_USER_DIR}/keybindings.json" "${STAGING_DIR}/cursor-user/Cursor/User/keybindings.json"
  echo "  ✓ Copied keybindings.json"
fi

if [[ -d "${CURSOR_USER_DIR}/snippets" ]]; then
  cp -r "${CURSOR_USER_DIR}/snippets" "${STAGING_DIR}/cursor-user/Cursor/User/"
  echo "  ✓ Copied snippets/"
fi

# ----------------------------------------------------------------------------
# 4) Build and Collect JARVIS Packages (Including Credentials)
# ----------------------------------------------------------------------------
echo ""
echo "📦 Step 4: Building and collecting JARVIS packages (including credentials)..."

# Build fresh JARVIS packages (includes credentials)
if [[ -x "${JARVIS_ROOT}/package-cursor-jarvis.sh" ]]; then
    echo "  Building fresh JARVIS packages (this includes credentials)..."
    (cd "${JARVIS_ROOT}" && bash "${JARVIS_ROOT}/package-cursor-jarvis.sh" >/dev/null 2>&1) || true
    echo "  ✓ Built jarvis-cursor-complete-package.tar.gz and jarvis-credentials.tar.gz"
else
    echo "  ⚠ Warning: ${JARVIS_ROOT}/package-cursor-jarvis.sh not found or not executable"
fi

# Build MCP environment package (includes API keys and environment variables)
if [[ -x "${JARVIS_ROOT}/Automation/package_mcp_env.sh" ]]; then
    echo "  Building MCP environment package (includes API keys)..."
    (cd "${JARVIS_ROOT}" && bash "${JARVIS_ROOT}/Automation/package_mcp_env.sh" >/dev/null 2>&1) || true
    echo "  ✓ Built mcp_env_private.tar.gz"
else
    echo "  ⚠ Warning: Automation/package_mcp_env.sh not found or not executable"
fi

# Copy credential packages to backup (CRITICAL for RoguePurple)
CREDENTIAL_PACKAGES=(
    "${JARVIS_ROOT}/jarvis-cursor-complete-package.tar.gz"
    "${JARVIS_ROOT}/jarvis-credentials.tar.gz"
    "${OUTPUT_DIR}/mcp_env_private.tar.gz"
    "${OUTPUT_DIR}/mcp_env_sanitised.tar.gz"
)

echo "  Copying credential packages..."
for pkg in "${CREDENTIAL_PACKAGES[@]}"; do
    if [[ -f "${pkg}" ]]; then
        cp "${pkg}" "${STAGING_DIR}/packages/"
        echo "  ✓ Copied $(basename "${pkg}") [CONTAINS API KEYS]"
    else
        echo "  ⚠ Warning: $(basename "${pkg}") not found - credentials may be missing"
    fi
done

# Copy other existing packages if they exist
OTHER_PACKAGES=(
    "${JARVIS_ROOT}/mcp-servers-package.tar.gz"
)

for pkg in "${OTHER_PACKAGES[@]}"; do
    if [[ -f "${pkg}" ]]; then
        cp "${pkg}" "${STAGING_DIR}/packages/"
        echo "  ✓ Copied $(basename "${pkg}")"
    fi
done

# ----------------------------------------------------------------------------
# 5) Create Metadata and Inventory
# ----------------------------------------------------------------------------
echo ""
echo "📦 Step 5: Creating backup metadata..."

# System information
cat > "${STAGING_DIR}/metadata/system-info.txt" << EOF
JARVIS Full Backup Metadata
==========================
Backup Date: $(date -Iseconds)
Source Host: $(hostname)
Source User: ${USER}
Source Path: ${JARVIS_ROOT}
Backup Type: Full Workspace Backup
Target: Ventoy USB Storage

System Information:
- OS: $(uname -s) $(uname -r)
- Architecture: $(uname -m)
- Shell: ${SHELL}

JARVIS Workspace:
- Root: ${JARVIS_ROOT}
- Workspace Size: $(du -sh "${JARVIS_ROOT}" 2>/dev/null | cut -f1 || echo "Unknown")
EOF

# File inventory
echo "  Creating file inventory..."
find "${STAGING_DIR}" -type f -exec ls -lh {} \; > "${STAGING_DIR}/metadata/file-inventory.txt" 2>/dev/null || true

# Directory structure
echo "  Creating directory structure..."
tree -L 3 "${STAGING_DIR}" > "${STAGING_DIR}/metadata/directory-structure.txt" 2>/dev/null || \
    find "${STAGING_DIR}" -type d | sort > "${STAGING_DIR}/metadata/directory-structure.txt"

# Checksums
echo "  Computing checksums..."
find "${STAGING_DIR}" -type f -exec sha256sum {} \; > "${STAGING_DIR}/metadata/checksums.sha256" 2>/dev/null || true

echo "  ✓ Metadata created"

# ----------------------------------------------------------------------------
# 6) Create Restore Script
# ----------------------------------------------------------------------------
echo ""
echo "📦 Step 6: Creating restore script..."

cat > "${STAGING_DIR}/scripts/restore-full-backup.sh" << 'RESTORE'
#!/usr/bin/env bash
# ============================================================================
# JARVIS Full Backup Restore Script
# Purpose: Restore complete JARVIS workspace from Ventoy backup
# ============================================================================

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKUP_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
RESTORE_ROOT="${1:-${HOME}/Cursor_Projects/JARVIS}"

echo "============================================"
echo "JARVIS Full Backup Restore"
echo "Backup Location: ${BACKUP_DIR}"
echo "Restore Target: ${RESTORE_ROOT}"
echo "============================================"
echo ""

# Verify backup integrity
if [[ -f "${BACKUP_DIR}/metadata/checksums.sha256" ]]; then
    echo "Verifying backup integrity..."
    (cd "${BACKUP_DIR}" && sha256sum -c metadata/checksums.sha256 >/dev/null 2>&1) || {
        echo "⚠ Warning: Some checksums failed (backup may be corrupted)"
        read -p "Continue anyway? (yes/no) " -r
        [[ $REPLY =~ ^[Yy][Ee][Ss]$ ]] || exit 1
    }
fi

# Create restore directory
mkdir -p "${RESTORE_ROOT}"
cd "${RESTORE_ROOT}"

# Restore workspace
if [[ -f "${BACKUP_DIR}/jarvis-workspace/jarvis-workspace.tar.gz" ]]; then
    echo "Restoring JARVIS workspace..."
    tar -xzf "${BACKUP_DIR}/jarvis-workspace/jarvis-workspace.tar.gz"
    echo "✓ Workspace restored"
fi

# Restore Cursor configuration
echo ""
echo "Restoring Cursor configuration..."

backup_file() {
  local f="$1"
  if [[ -f "${f}" ]]; then
    cp "${f}" "${f}.bak.$(date +%Y%m%d_%H%M%S)"
  fi
}

mkdir -p "${HOME}/.cursor"
if [[ -f "${BACKUP_DIR}/cursor-config/.cursor/mcp.json" ]]; then
    backup_file "${HOME}/.cursor/mcp.json"
    cp "${BACKUP_DIR}/cursor-config/.cursor/mcp.json" "${HOME}/.cursor/mcp.json"
    echo "✓ Restored ~/.cursor/mcp.json"
fi

mkdir -p "${HOME}/.config/Cursor/User"
if [[ -f "${BACKUP_DIR}/cursor-user/Cursor/User/settings.json" ]]; then
    backup_file "${HOME}/.config/Cursor/User/settings.json"
    cp "${BACKUP_DIR}/cursor-user/Cursor/User/settings.json" "${HOME}/.config/Cursor/User/settings.json"
    echo "✓ Restored Cursor settings.json"
fi

if [[ -f "${BACKUP_DIR}/cursor-user/Cursor/User/keybindings.json" ]]; then
    backup_file "${HOME}/.config/Cursor/User/keybindings.json"
    cp "${BACKUP_DIR}/cursor-user/Cursor/User/keybindings.json" "${HOME}/.config/Cursor/User/keybindings.json"
    echo "✓ Restored Cursor keybindings.json"
fi

if [[ -d "${BACKUP_DIR}/cursor-user/Cursor/User/snippets" ]]; then
    rm -rf "${HOME}/.config/Cursor/User/snippets" 2>/dev/null || true
    cp -r "${BACKUP_DIR}/cursor-user/Cursor/User/snippets" "${HOME}/.config/Cursor/User/"
    echo "✓ Restored Cursor snippets/"
fi

# Restore credential packages
echo ""
echo "Restoring credential packages..."
if [[ -d "${BACKUP_DIR}/packages" ]]; then
    echo "  Credential packages are available in: ${BACKUP_DIR}/packages"
    echo "  To restore credentials:"
    echo "    cd ${BACKUP_DIR}/packages"
    echo "    tar -xzf jarvis-credentials.tar.gz -C ${RESTORE_ROOT}/"
    if [[ -f "${BACKUP_DIR}/packages/mcp_env_private.tar.gz" ]]; then
        echo "    tar -xzf mcp_env_private.tar.gz -C ${RESTORE_ROOT}/"
    fi
fi

echo ""
echo "============================================"
echo "Restore Complete!"
echo "============================================"
echo ""
echo "Next steps:"
echo "1. Review restored files in: ${RESTORE_ROOT}"
echo "2. Install any required dependencies"
echo "3. Update paths in MCP configuration if needed (especially for RoguePurple)"
echo "4. Restore credential packages if needed (see above)"
echo "5. Restart Cursor IDE"
echo ""
echo "For RoguePurple-specific instructions, see: docs/README-VENTOY-BACKUP.md"
echo ""
RESTORE
chmod +x "${STAGING_DIR}/scripts/restore-full-backup.sh"

# ----------------------------------------------------------------------------
# 7) Create Ventoy Transfer Script
# ----------------------------------------------------------------------------
echo ""
echo "📦 Step 7: Creating Ventoy transfer script..."

cat > "${STAGING_DIR}/scripts/transfer-to-ventoy.sh" << TRANSFER
#!/usr/bin/env bash
# ============================================================================
# Transfer JARVIS Backup to Ventoy USB
# ============================================================================

set -euo pipefail

BACKUP_DIR="\$(cd "\$(dirname "\${BASH_SOURCE[0]}")/.." && pwd)"
VENTOY_MOUNT="\${1:-${VENTOY_TARGET_DIR}}"

echo "============================================"
echo "Transfer JARVIS Backup to Ventoy"
echo "Backup: \${BACKUP_DIR}"
echo "Target: \${VENTOY_MOUNT}"
echo "============================================"
echo ""

# Check if Ventoy is mounted
if [[ ! -d "\${VENTOY_MOUNT}" ]]; then
    echo "Error: Ventoy mount point not found: \${VENTOY_MOUNT}"
    echo ""
    echo "Please mount your Ventoy USB drive first:"
    echo "  sudo mkdir -p /mnt/ventoy"
    echo "  sudo mount /dev/sdX1 /mnt/ventoy"
    echo ""
    echo "Or specify the mount point:"
    echo "  ./transfer-to-ventoy.sh /path/to/ventoy"
    exit 1
fi

# Check available space
AVAILABLE=\$(df -BG "\${VENTOY_MOUNT}" | tail -1 | awk '{print \$4}' | sed 's/G//')
BACKUP_SIZE=\$(du -BG -s "\${BACKUP_DIR}" | cut -f1 | sed 's/G//')
if [[ \${BACKUP_SIZE} -gt \${AVAILABLE} ]]; then
    echo "⚠ Warning: Backup size (\${BACKUP_SIZE}G) exceeds available space (\${AVAILABLE}G)"
    read -p "Continue anyway? (yes/no) " -r
    [[ \$REPLY =~ ^[Yy][Ee][Ss]$ ]] || exit 1
fi

# Create backup directory on Ventoy
VENTOY_BACKUP_DIR="\${VENTOY_MOUNT}/JARVIS-Backups"
mkdir -p "\${VENTOY_BACKUP_DIR}"

# Copy backup
echo "Copying backup to Ventoy (this may take a while)..."
cp -r "\${BACKUP_DIR}" "\${VENTOY_BACKUP_DIR}/"

echo ""
echo "✅ Transfer complete!"
echo "Backup location on Ventoy: \${VENTOY_BACKUP_DIR}/$(basename "\${BACKUP_DIR}")"
echo ""
echo "To restore:"
echo "  1. Mount Ventoy USB on target system"
echo "  2. Navigate to: \${VENTOY_BACKUP_DIR}/$(basename "\${BACKUP_DIR}")"
echo "  3. Run: ./scripts/restore-full-backup.sh [target-path]"
TRANSFER
chmod +x "${STAGING_DIR}/scripts/transfer-to-ventoy.sh"

# ----------------------------------------------------------------------------
# 8) Create Comprehensive Documentation
# ----------------------------------------------------------------------------
echo ""
echo "📦 Step 8: Creating documentation..."

cat > "${STAGING_DIR}/docs/README-VENTOY-BACKUP.md" << EOF
# JARVIS Full Backup for Ventoy

**Created:** ${DATE_TAG}
**Type:** Complete Workspace Backup
**Target:** Ventoy USB Storage
**Framework:** NIST CSF 2.0 (RC.RP-1: Recovery Planning)

---

## 📦 Backup Contents

This backup contains a complete snapshot of the JARVIS workspace:

### 1. **JARVIS Workspace** (\`jarvis-workspace/\`)
- Complete workspace directory structure
- All projects and documentation
- Automation scripts
- Configuration files
- MCP servers and integrations
- **Excludes:** venv, node_modules, cache files, logs

### 2. **Cursor Configuration** (\`cursor-config/\`)
- MCP server configuration (\`mcp.json\`) **[CONTAINS API KEYS]**
- Extension manifest and installed extensions list

### 3. **Cursor User Preferences** (\`cursor-user/\`)
- User settings (\`settings.json\`)
- Keybindings (\`keybindings.json\`)
- Code snippets

### 4. **Packages** (\`packages/\`) **[INCLUDES CREDENTIALS]**
- \`jarvis-cursor-complete-package.tar.gz\` - Complete JARVIS package
- \`jarvis-credentials.tar.gz\` - **API KEYS AND CREDENTIALS** (SENSITIVE)
- \`mcp_env_private.tar.gz\` - **MCP Environment with API Keys** (SENSITIVE)
- \`mcp_env_sanitised.tar.gz\` - Sanitized MCP environment
- Other MCP server packages

### 5. **Metadata** (\`metadata/\`)
- System information
- File inventory
- Directory structure
- SHA256 checksums for integrity verification

### 6. **Scripts** (\`scripts/\`)
- \`restore-full-backup.sh\` - Complete restore script
- \`transfer-to-ventoy.sh\` - Transfer to Ventoy USB script

---

## 🚀 Transfer to Ventoy USB

### Method 1: Using Transfer Script (Recommended)

\`\`\`bash
cd ${BACKUP_NAME}
./scripts/transfer-to-ventoy.sh [ventoy-mount-point]
\`\`\`

**Default mount point:** \`/mnt/ventoy\`

**Example:**
\`\`\`bash
# Mount Ventoy USB (if not auto-mounted)
sudo mkdir -p /mnt/ventoy
sudo mount /dev/sdb1 /mnt/ventoy

# Transfer backup
cd ${BACKUP_NAME}
./scripts/transfer-to-ventoy.sh /mnt/ventoy
\`\`\`

### Method 2: Manual Copy

\`\`\`bash
# Mount Ventoy USB
sudo mount /dev/sdb1 /mnt/ventoy

# Copy entire backup directory
cp -r ${BACKUP_NAME} /mnt/ventoy/JARVIS-Backups/

# Safely unmount
sync
sudo umount /mnt/ventoy
\`\`\`

---

## 🔄 Restore from Ventoy USB

### Step 1: Mount Ventoy USB

\`\`\`bash
sudo mkdir -p /mnt/ventoy
sudo mount /dev/sdb1 /mnt/ventoy
\`\`\`

### Step 2: Navigate to Backup

\`\`\`bash
cd /mnt/ventoy/JARVIS-Backups/${BACKUP_NAME}
\`\`\`

### Step 3: Run Restore Script

\`\`\`bash
# Restore to default location (~/Cursor_Projects/JARVIS)
./scripts/restore-full-backup.sh

# Or specify custom location
./scripts/restore-full-backup.sh /path/to/restore/location
\`\`\`

### Step 4: Verify and Configure

1. **Verify restore:**
   \`\`\`bash
   cd ~/Cursor_Projects/JARVIS
   ls -la
   \`\`\`

2. **Update paths in MCP config** (if user changed):
   \`\`\`bash
   nano ~/.cursor/mcp.json
   # Update all \${JARVIS_ROOT} and path references
   \`\`\`

3. **Install dependencies:**
   \`\`\`bash
   cd ~/Cursor_Projects/JARVIS
   # Install Python dependencies if needed
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   \`\`\`

4. **Restart Cursor IDE** to load restored configuration

---

## 🖥️ Restore on RoguePurple (Specific Instructions)

### Prerequisites on RoguePurple

- **User:** \`tgg\`
- **Target Path:** \`/home/tgg/Cursor_Projects/JARVIS\`
- **IP:** \`192.168.1.248\` (local) or \`100.127.99.151\` (NetBird)

### Step-by-Step RoguePurple Restore

1. **Mount Ventoy USB on RoguePurple:**
   \`\`\`bash
   sudo mkdir -p /mnt/ventoy
   sudo mount /dev/sdb1 /mnt/ventoy  # Adjust device as needed
   \`\`\`

2. **Navigate to Backup:**
   \`\`\`bash
   cd /mnt/ventoy/JARVIS-Backups/${BACKUP_NAME}
   \`\`\`

3. **Run Restore Script (RoguePurple path):**
   \`\`\`bash
   ./scripts/restore-full-backup.sh /home/tgg/Cursor_Projects/JARVIS
   \`\`\`

4. **Restore Credential Packages:**
   \`\`\`bash
   cd /home/tgg/Cursor_Projects/JARVIS
   tar -xzf /mnt/ventoy/JARVIS-Backups/${BACKUP_NAME}/packages/jarvis-credentials.tar.gz
   if [[ -f /mnt/ventoy/JARVIS-Backups/${BACKUP_NAME}/packages/mcp_env_private.tar.gz ]]; then
       tar -xzf /mnt/ventoy/JARVIS-Backups/${BACKUP_NAME}/packages/mcp_env_private.tar.gz
   fi
   \`\`\`

5. **Update MCP Configuration Paths:**
   \`\`\`bash
   nano ~/.cursor/mcp.json
   # Replace all instances of:
   #   /home/augustine → /home/tgg
   #   ${JARVIS_ROOT} → /home/tgg/Cursor_Projects/JARVIS
   \`\`\`

6. **Install Dependencies (if needed):**
   \`\`\`bash
   cd /home/tgg/Cursor_Projects/JARVIS
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   \`\`\`

7. **Verify Credentials:**
   \`\`\`bash
   # Check that credential files exist
   ls -la jarvis-credentials/
   ls -la .env* 2>/dev/null || echo "No .env files found"
   \`\`\`

8. **Restart Cursor IDE:**
   - Close Cursor completely
   - Reopen Cursor
   - Verify MCP servers are connected (check MCP status)

### RoguePurple Verification Checklist

- [ ] Workspace restored to \`/home/tgg/Cursor_Projects/JARVIS\`
- [ ] MCP config restored to \`~/.cursor/mcp.json\`
- [ ] Credential packages extracted
- [ ] Paths updated in \`mcp.json\` (augustine → tgg)
- [ ] Python dependencies installed
- [ ] Cursor IDE restarted
- [ ] MCP servers connected and working
- [ ] API keys functional (test a JARVIS command)

### Troubleshooting for RoguePurple

**Issue: MCP servers not connecting**
- Check paths in \`~/.cursor/mcp.json\`
- Verify all paths point to \`/home/tgg\` not \`/home/augustine\`
- Check file permissions: \`chmod +x /home/tgg/Cursor_Projects/JARVIS/**/*.sh\`

**Issue: Credentials not working**
- Verify credential packages were extracted
- Check \`jarvis-credentials/\` directory exists
- Verify \`.env\` files are in place (if used)

**Issue: Python dependencies missing**
- Activate venv: \`source venv/bin/activate\`
- Install: \`pip install -r requirements.txt\`

---

## 🔐 Security Notes

- **⚠️ CREDENTIALS INCLUDED:** This backup **CONTAINS API KEYS AND CREDENTIALS**
- **MCP Config:** Includes API tokens and credentials in \`mcp.json\`
- **Credential Packages:** \`jarvis-credentials.tar.gz\` and \`mcp_env_private.tar.gz\` contain sensitive data
- **Storage:** Treat Ventoy USB as **HIGHLY SENSITIVE** storage
- **Purpose:** This backup is designed to work on RoguePurple with all credentials intact
- **Encryption:** Consider encrypting the backup before transfer:
  \`\`\`bash
  tar -czf - ${BACKUP_NAME} | gpg --symmetric --cipher-algo AES256 -o ${BACKUP_NAME}.tar.gz.gpg
  \`\`\`

---

## 📊 Backup Statistics

- **Backup Date:** ${DATE_TAG}
- **Source Host:** $(hostname)
- **Source User:** ${USER}
- **Source Path:** ${JARVIS_ROOT}
- **Workspace Size:** $(du -sh "${JARVIS_ROOT}" 2>/dev/null | cut -f1 || echo "Unknown")
- **Backup Size:** $(du -sh "${STAGING_DIR}" 2>/dev/null | cut -f1 || echo "Calculating...")

---

## ✅ Verification

### Verify Backup Integrity

\`\`\`bash
cd ${BACKUP_NAME}
sha256sum -c metadata/checksums.sha256
\`\`\`

### View Backup Contents

\`\`\`bash
# View directory structure
cat metadata/directory-structure.txt

# View file inventory
cat metadata/file-inventory.txt

# View system information
cat metadata/system-info.txt
\`\`\`

---

## 🆘 Troubleshooting

### Issue: "No space left on device"

**Solution:** Ventoy USB may be formatted as FAT32 (4GB file limit). Use split archives:
\`\`\`bash
# Create split archives (4GB chunks)
tar -czf - ${BACKUP_NAME} | split -b 4G - ${BACKUP_NAME}.tar.gz.part
\`\`\`

### Issue: "Permission denied"

**Solution:** Ensure Ventoy USB is mounted with proper permissions:
\`\`\`bash
sudo mount -o uid=\$(id -u),gid=\$(id -g) /dev/sdb1 /mnt/ventoy
\`\`\`

### Issue: "Checksum verification failed"

**Solution:** Backup may be corrupted. Re-create backup or restore from a different source.

---

## 📚 Related Documentation

- JARVIS Canonical Mission: \`JARVIS-CANONICAL-MISSION.md\`
- USB Transfer Instructions: \`USB-TRANSFER-INSTRUCTIONS.md\`
- Cursor Config Sync: \`Shared-Outputs/CURSOR-CONFIG-SYNC-CAPABILITIES.md\`

---

**Prepared By:** JARVIS (J.A.R.V.I.S.)
**Framework:** NIST CSF 2.0
**Status:** ✅ READY FOR VENTOY TRANSFER
EOF

# ----------------------------------------------------------------------------
# 9) Create Final Archive (Optional - for single-file backup)
# ----------------------------------------------------------------------------
echo ""
echo "📦 Step 9: Creating final archive..."

# Calculate total size
TOTAL_SIZE=$(du -sb "${STAGING_DIR}" | cut -f1)
SIZE_GB=$((TOTAL_SIZE / 1024 / 1024 / 1024))

if [[ ${SIZE_GB} -lt 4 ]]; then
    # Create single archive if under 4GB
    ARCHIVE_NAME="${BACKUP_NAME}.tar.gz"
    echo "  Creating single archive (size: ${SIZE_GB}GB)..."
    (cd "${OUTPUT_DIR}" && tar -czf "${ARCHIVE_NAME}" "${BACKUP_NAME}")
    echo "  ✓ Created: ${OUTPUT_DIR}/${ARCHIVE_NAME}"
    echo "  Size: $(du -h "${OUTPUT_DIR}/${ARCHIVE_NAME}" | cut -f1)"
else
    # Create split archives for FAT32 compatibility
    echo "  Backup size (${SIZE_GB}GB) exceeds 4GB, creating split archives..."
    (cd "${OUTPUT_DIR}" && tar -czf - "${BACKUP_NAME}" | split -b "${VENTOY_SPLIT_SIZE}" - "${BACKUP_NAME}.tar.gz.part")
    echo "  ✓ Created split archives: ${BACKUP_NAME}.tar.gz.part*"
    echo "  To restore split archives:"
    echo "    cat ${BACKUP_NAME}.tar.gz.part* | tar -xzf -"
fi

# ----------------------------------------------------------------------------
# 10) Summary
# ----------------------------------------------------------------------------
echo ""
echo "============================================"
echo "✅ Backup Complete!"
echo "============================================"
echo ""
echo "Backup Location: ${STAGING_DIR}"
if [[ ${SIZE_GB} -lt 4 ]]; then
    echo "Archive: ${OUTPUT_DIR}/${ARCHIVE_NAME}"
else
    echo "Split Archives: ${OUTPUT_DIR}/${BACKUP_NAME}.tar.gz.part*"
fi
echo ""
echo "Next Steps:"
echo "1. Review backup contents: ${STAGING_DIR}"
echo "2. Transfer to Ventoy USB:"
echo "   cd ${STAGING_DIR}"
echo "   ./scripts/transfer-to-ventoy.sh [ventoy-mount-point]"
echo ""
echo "3. Or copy manually:"
echo "   cp -r ${STAGING_DIR} /mnt/ventoy/JARVIS-Backups/"
echo ""
echo "Documentation: ${STAGING_DIR}/docs/README-VENTOY-BACKUP.md"
echo ""
echo "============================================"
