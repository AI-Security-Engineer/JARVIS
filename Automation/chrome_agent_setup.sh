#!/bin/bash
# ============================================================================
# JARVIS Chrome Agent Setup Script
# Run this script ON the 'chrome' system (192.168.1.109)
# to clone the environment from CommandCenter (192.168.1.98).
# ============================================================================

set -e

# Configuration
SOURCE_HOST="192.168.1.98"
SOURCE_USER="augustine"
SOURCE_PATH="/home/augustine/Cursor_Projects/JARVIS/Shared-Outputs/migration"
BUNDLE_PATTERN="jarvis_migration_bundle_*.tar.gz"

echo "============================================"
echo "JARVIS Agent Setup (Destination: Chrome)"
echo "Source: ${SOURCE_USER}@${SOURCE_HOST}"
echo "============================================"

# 1. Fetch the migration bundle
echo ""
echo "Step 1: Fetching migration bundle from CommandCenter..."
echo "You may be asked for ${SOURCE_USER}'s password."

# We need to find the exact filename, or just try to scp the pattern (shell expansion happens on remote if quoted?)
# Safer: SSH in to find the latest file
echo "Finding latest bundle..."
LATEST_BUNDLE=$(ssh "${SOURCE_USER}@${SOURCE_HOST}" "ls -t ${SOURCE_PATH}/${BUNDLE_PATTERN} | head -n 1")

if [ -z "${LATEST_BUNDLE}" ]; then
    echo "Error: Could not find migration bundle on ${SOURCE_HOST}."
    echo "Check if '${SOURCE_PATH}' exists."
    exit 1
fi

BUNDLE_FILENAME=$(basename "${LATEST_BUNDLE}")
echo "Downloading: ${BUNDLE_FILENAME}..."

scp "${SOURCE_USER}@${SOURCE_HOST}:${LATEST_BUNDLE}" .

if [ ! -f "${BUNDLE_FILENAME}" ]; then
    echo "Error: Download failed."
    exit 1
fi

# 2. Extract and Install
echo ""
echo "Step 2: Extracting and Installing..."
tar -xzf "${BUNDLE_FILENAME}"
DIR_NAME="${BUNDLE_FILENAME%.tar.gz}"

if [ -d "${DIR_NAME}" ]; then
    cd "${DIR_NAME}"
    chmod +x install_on_remote.sh
    ./install_on_remote.sh
else
    echo "Error: Extraction directory not found."
    exit 1
fi

# 3. GitHub Configuration (Critical for "making updates")
echo ""
echo "============================================"
echo "Step 3: GitHub Authentication Setup"
echo "============================================"
echo "To allow this agent to push updates to GitHub:"

if [ ! -f ~/.ssh/id_ed25519.pub ]; then
    echo "Generating new SSH key for 'chrome'..."
    ssh-keygen -t ed25519 -C "augustine+chrome@jarvis-system" -f ~/.ssh/id_ed25519 -N ""
    echo "Key generated."
else
    echo "SSH key already exists."
fi

echo ""
echo "ACTION REQUIRED: Add this public key to your GitHub account:"
echo "--------------------------------------------------------"
cat ~/.ssh/id_ed25519.pub
echo "--------------------------------------------------------"
echo "Link: https://github.com/settings/ssh/new"
echo "Title: JARVIS Agent (Chrome)"
echo ""
echo "Once added, verify with: ssh -T git@github.com"

echo ""
echo "Setup Complete!"
