#!/bin/bash
set -e

# Configuration
JARVIS_ROOT="/home/augustine/Cursor_Projects/JARVIS"
OUTPUT_DIR="${JARVIS_ROOT}/Shared-Outputs/migration"
DATE_TAG="$(date +%Y-%m-%d)"
BUNDLE_NAME="jarvis_migration_bundle_${DATE_TAG}"
STAGING_DIR="${OUTPUT_DIR}/${BUNDLE_NAME}"

echo "============================================"
echo "JARVIS Migration Packager"
echo "Target: 'chrome' (or other dev systems)"
echo "Date: ${DATE_TAG}"
echo "============================================"

# 1. Ensure clean slate
rm -rf "${STAGING_DIR}"
mkdir -p "${STAGING_DIR}"
mkdir -p "${STAGING_DIR}/configs"

# 2. Run standard private transfer packager
echo ""
echo "Step 1: Running standard Cursor private transfer packager..."
if [ -f "${JARVIS_ROOT}/Automation/package-cursor-private-transfer.sh" ]; then
    bash "${JARVIS_ROOT}/Automation/package-cursor-private-transfer.sh"
else
    echo "Error: package-cursor-private-transfer.sh not found!"
    exit 1
fi

# Find the latest package
LATEST_PKG=$(find "${JARVIS_ROOT}/Shared-Outputs/packages" -name "cursor_private_transfer_*.tar.gz" | sort -r | head -n 1)
if [ -z "${LATEST_PKG}" ]; then
    echo "Error: Could not find generated cursor_private_transfer package."
    exit 1
fi
echo "Found base package: ${LATEST_PKG}"
cp "${LATEST_PKG}" "${STAGING_DIR}/cursor_transfer.tar.gz"

# 3. Capture additional CLI configs (Codex, Gemini, Claude if available)
echo ""
echo "Step 2: Capturing CLI configurations (Codex, Gemini)..."

# Codex
if [ -d "$HOME/.codex" ]; then
    echo "  - Backing up ~/.codex..."
    tar -czf "${STAGING_DIR}/configs/codex_config.tar.gz" -C "$HOME" .codex
else
    echo "  - ~/.codex not found, skipping."
fi

# Gemini
if [ -d "$HOME/.gemini" ]; then
    echo "  - Backing up ~/.gemini..."
    tar -czf "${STAGING_DIR}/configs/gemini_config.tar.gz" -C "$HOME" .gemini
else
    echo "  - ~/.gemini not found, skipping."
fi

# Claude (check for common paths, though 'which claude' failed)
if [ -d "$HOME/.anthropic" ]; then
    echo "  - Backing up ~/.anthropic..."
    tar -czf "${STAGING_DIR}/configs/anthropic_config.tar.gz" -C "$HOME" .anthropic
fi

# 4. Create the restoration/install script for the REMOTE machine
echo ""
echo "Step 3: Creating remote install script..."

cat > "${STAGING_DIR}/install_on_remote.sh" << 'EOF'
#!/bin/bash
set -e

echo "=================================================="
echo "JARVIS & Cursor Migration Installer"
echo "=================================================="

# Detect user
USER_HOME="$HOME"
echo "Installing to user home: $USER_HOME"

# 1. Install Cursor & JARVIS Base
if [ -f "cursor_transfer.tar.gz" ]; then
    echo ""
    echo "--- Installing Cursor Settings & JARVIS ---"
    mkdir -p temp_cursor_install
    tar -xzf cursor_transfer.tar.gz -C temp_cursor_install

    # Find the restore script inside
    RESTORE_SCRIPT=$(find temp_cursor_install -name "restore-on-laptop.sh" | head -n 1)
    if [ -f "$RESTORE_SCRIPT" ]; then
        chmod +x "$RESTORE_SCRIPT"
        echo "Running restore script..."
        (cd "$(dirname "$RESTORE_SCRIPT")" && ./restore-on-laptop.sh)
    else
        echo "Warning: restore-on-laptop.sh not found in package."
    fi

    # Clean up
    rm -rf temp_cursor_install
else
    echo "Error: cursor_transfer.tar.gz missing!"
fi

# 2. Install CLI Configs
echo ""
echo "--- Installing CLI Configurations ---"

# Install global tools if missing
if ! command -v codex &> /dev/null; then
    echo "Installing @openai/codex CLI..."
    npm install -g @openai/codex || echo "Warning: Failed to install @openai/codex"
fi

if [ -f "configs/codex_config.tar.gz" ]; then
    echo "Restoring ~/.codex..."
    tar -xzf configs/codex_config.tar.gz -C "$USER_HOME"
fi

if [ -f "configs/gemini_config.tar.gz" ]; then
    echo "Restoring ~/.gemini..."
    tar -xzf configs/gemini_config.tar.gz -C "$USER_HOME"
fi

if [ -f "configs/anthropic_config.tar.gz" ]; then
    echo "Restoring ~/.anthropic..."
    tar -xzf configs/anthropic_config.tar.gz -C "$USER_HOME"
fi

# 3. GitHub Setup Instructions
echo ""
echo "--- GitHub Setup Instructions ---"
echo "To enable 'chrome' to push to GitHub, you need to configure SSH keys."
echo "1. Run: ssh-keygen -t ed25519 -C \"your_email@example.com\""
echo "2. Run: cat ~/.ssh/id_ed25519.pub"
echo "3. Add this key to GitHub: https://github.com/settings/keys"
echo "4. Test with: ssh -T git@github.com"
echo ""
echo "Alternatively, if you copied your ~/.ssh folder manually, check permissions:"
echo "chmod 600 ~/.ssh/id_ed25519"
echo ""

echo "=================================================="
echo "Migration Complete!"
echo "Please restart your terminal and Cursor."
EOF

chmod +x "${STAGING_DIR}/install_on_remote.sh"

# 5. Final Package
echo ""
echo "Step 4: Creating final transfer bundle..."
cd "${OUTPUT_DIR}"
tar -czf "${BUNDLE_NAME}.tar.gz" "${BUNDLE_NAME}"
rm -rf "${BUNDLE_NAME}"

echo "============================================"
echo "Done!"
echo "Bundle created at: ${OUTPUT_DIR}/${BUNDLE_NAME}.tar.gz"
echo "============================================"
