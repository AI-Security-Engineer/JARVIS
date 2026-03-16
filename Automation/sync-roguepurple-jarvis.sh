#!/bin/bash

# PLATFORM: Linux/macOS only. Windows users: run via WSL2.
# See Documentation/WINDOWS-WSL-SETUP.md
# =============================================================================
# sync-roguepurple-jarvis.sh
# Bidirectional sync between RoguePurple and JARVIS-Kali
#
# This script implements a component-based sync strategy that:
# 1. Preserves unique content on each system
# 2. Syncs authoritative components in the correct direction
# 3. Never uses --delete to avoid data loss
#
# Usage: ./sync-roguepurple-jarvis.sh [--dry-run] [--backup-only] [--verify-only]
#
# Author: JARVIS Framework
# Created: 2026-02-16
# =============================================================================

set -euo pipefail

# Configuration
LOCAL_USER="tgg"
LOCAL_HOST="RoguePurple"
LOCAL_HOME="/home/tgg"
REMOTE_USER="jarvis"
REMOTE_HOST="10.20.30.157"
REMOTE_HOME="/home/jarvis"
JARVIS_PATH="Cursor_Projects/JARVIS"
PROJECTS_PATH="Cursor_Projects/Projects"
BACKUP_BASE="Cursor_Projects/SYNC-BACKUPS"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Parse arguments
DRY_RUN=""
BACKUP_ONLY=false
VERIFY_ONLY=false

while [[ $# -gt 0 ]]; do
    case $1 in
        --dry-run)
            DRY_RUN="--dry-run"
            echo -e "${YELLOW}[DRY-RUN MODE] No changes will be made${NC}"
            shift
            ;;
        --backup-only)
            BACKUP_ONLY=true
            shift
            ;;
        --verify-only)
            VERIFY_ONLY=true
            shift
            ;;
        *)
            echo "Unknown option: $1"
            echo "Usage: $0 [--dry-run] [--backup-only] [--verify-only]"
            exit 1
            ;;
    esac
done

# Logging function
log() {
    local level=$1
    shift
    local msg="$@"
    local timestamp=$(date '+%Y-%m-%d %H:%M:%S')

    case $level in
        INFO)  echo -e "${GREEN}[$timestamp] [INFO]${NC} $msg" ;;
        WARN)  echo -e "${YELLOW}[$timestamp] [WARN]${NC} $msg" ;;
        ERROR) echo -e "${RED}[$timestamp] [ERROR]${NC} $msg" ;;
        STEP)  echo -e "${BLUE}[$timestamp] [STEP]${NC} $msg" ;;
    esac
}

# Check SSH connectivity
check_connectivity() {
    log STEP "Checking SSH connectivity to $REMOTE_HOST..."
    if ssh -o ConnectTimeout=5 -o BatchMode=yes ${REMOTE_USER}@${REMOTE_HOST} "echo 'Connected'" &>/dev/null; then
        log INFO "SSH connection to ${REMOTE_USER}@${REMOTE_HOST} successful"
        return 0
    else
        log ERROR "Cannot connect to ${REMOTE_USER}@${REMOTE_HOST}"
        return 1
    fi
}

# Phase 1: Create backups
create_backups() {
    log STEP "Phase 1: Creating backups on both systems..."

    local BACKUP_DATE=$(date +%Y%m%d-%H%M%S)
    local LOCAL_BACKUP="${LOCAL_HOME}/${BACKUP_BASE}/${BACKUP_DATE}"

    # Local backup
    log INFO "Creating local backup at ${LOCAL_BACKUP}"
    mkdir -p "${LOCAL_BACKUP}"

    if [[ -z "$DRY_RUN" ]]; then
        cp "${LOCAL_HOME}/.cursor/mcp.json" "${LOCAL_BACKUP}/" 2>/dev/null || true
        cp -r "${LOCAL_HOME}/${JARVIS_PATH}/.cursor" "${LOCAL_BACKUP}/jarvis-cursor/" 2>/dev/null || true
        cp "${LOCAL_HOME}/${JARVIS_PATH}/.cursorrules" "${LOCAL_BACKUP}/" 2>/dev/null || true
        log INFO "Local backup created: ${LOCAL_BACKUP}"
    else
        log INFO "[DRY-RUN] Would create local backup at ${LOCAL_BACKUP}"
    fi

    # Remote backup
    log INFO "Creating remote backup on ${REMOTE_HOST}"
    if [[ -z "$DRY_RUN" ]]; then
        ssh ${REMOTE_USER}@${REMOTE_HOST} "
            BACKUP_DATE=\$(date +%Y%m%d-%H%M%S)
            mkdir -p ~/${BACKUP_BASE}/\${BACKUP_DATE}
            cp -r ~/${JARVIS_PATH}/.cursor ~/${BACKUP_BASE}/\${BACKUP_DATE}/jarvis-cursor/ 2>/dev/null || true
            cp ~/${JARVIS_PATH}/.cursorrules ~/${BACKUP_BASE}/\${BACKUP_DATE}/ 2>/dev/null || true
            cp ~/.cursor/mcp.json ~/${BACKUP_BASE}/\${BACKUP_DATE}/ 2>/dev/null || true
            echo \"Remote backup created at ~/${BACKUP_BASE}/\${BACKUP_DATE}\"
        "
    else
        log INFO "[DRY-RUN] Would create remote backup"
    fi
}

# Phase 2: Sync JARVIS Framework (Remote -> Local)
sync_jarvis_framework() {
    log STEP "Phase 2: Syncing JARVIS Framework (Remote -> Local)..."

    # 2.1 Sync .cursorrules
    log INFO "Syncing .cursorrules from remote..."
    scp $DRY_RUN ${REMOTE_USER}@${REMOTE_HOST}:~/${JARVIS_PATH}/.cursorrules \
        ${LOCAL_HOME}/${JARVIS_PATH}/.cursorrules 2>/dev/null || true

    # 2.2 Sync rules directory
    log INFO "Syncing rules directory from remote..."
    rsync -avz $DRY_RUN \
        ${REMOTE_USER}@${REMOTE_HOST}:~/${JARVIS_PATH}/.cursor/rules/ \
        ${LOCAL_HOME}/${JARVIS_PATH}/.cursor/rules/

    # 2.3 Sync tool capabilities
    log INFO "Syncing tool capabilities from remote..."
    scp $DRY_RUN ${REMOTE_USER}@${REMOTE_HOST}:~/${JARVIS_PATH}/.cursor/jarvis-kali-capabilities.json \
        ${LOCAL_HOME}/${JARVIS_PATH}/.cursor/ 2>/dev/null || true
    scp $DRY_RUN ${REMOTE_USER}@${REMOTE_HOST}:~/${JARVIS_PATH}/.cursor/tool-inventory-local.json \
        ${LOCAL_HOME}/${JARVIS_PATH}/.cursor/ 2>/dev/null || true

    # 2.4 Sync Automation scripts (update only)
    log INFO "Syncing Automation scripts from remote (update mode)..."
    rsync -avz --update $DRY_RUN \
        --exclude='__pycache__' \
        ${REMOTE_USER}@${REMOTE_HOST}:~/${JARVIS_PATH}/Automation/ \
        ${LOCAL_HOME}/${JARVIS_PATH}/Automation/ 2>/dev/null || true
}

# Phase 3: Sync Projects (Remote -> Local, ignore existing)
sync_projects_from_remote() {
    log STEP "Phase 3: Syncing new projects from remote..."

    rsync -avz --ignore-existing $DRY_RUN \
        --exclude='node_modules' \
        --exclude='.next' \
        --exclude='.venv' \
        --exclude='__pycache__' \
        ${REMOTE_USER}@${REMOTE_HOST}:~/${PROJECTS_PATH}/ \
        ${LOCAL_HOME}/${PROJECTS_PATH}/
}

# Phase 4: Sync Local-Only Content (Local -> Remote)
sync_local_content() {
    log STEP "Phase 4: Syncing local-only content to remote..."

    # 4.1 Sync compass-app
    if [[ -d "${LOCAL_HOME}/${PROJECTS_PATH}/compass-app" ]]; then
        log INFO "Syncing compass-app to remote..."
        rsync -avz $DRY_RUN \
            --exclude='node_modules' \
            --exclude='.next' \
            ${LOCAL_HOME}/${PROJECTS_PATH}/compass-app/ \
            ${REMOTE_USER}@${REMOTE_HOST}:~/${PROJECTS_PATH}/compass-app/
    fi

    # 4.2 Sync MCP configuration
    if [[ -f "${LOCAL_HOME}/.cursor/mcp.json" ]]; then
        log INFO "Syncing MCP configuration to remote..."
        scp $DRY_RUN ${LOCAL_HOME}/.cursor/mcp.json \
            ${REMOTE_USER}@${REMOTE_HOST}:~/.cursor/mcp.json

        # Fix paths on remote
        if [[ -z "$DRY_RUN" ]]; then
            log INFO "Fixing paths in remote mcp.json..."
            ssh ${REMOTE_USER}@${REMOTE_HOST} \
                "sed -i 's|/home/tgg|/home/jarvis|g' ~/.cursor/mcp.json"
        fi
    fi

    # 4.3 Sync Cursor plans
    log INFO "Syncing Cursor plans to remote..."
    rsync -avz $DRY_RUN \
        ${LOCAL_HOME}/.cursor/plans/ \
        ${REMOTE_USER}@${REMOTE_HOST}:~/.cursor/plans/
}

# Phase 5: Verification
verify_sync() {
    log STEP "Phase 5: Verifying sync..."

    # Check local project count
    local LOCAL_PROJECTS=$(ls ${LOCAL_HOME}/${PROJECTS_PATH}/ 2>/dev/null | wc -l)
    log INFO "Local projects: ${LOCAL_PROJECTS}"

    # Check remote project count
    local REMOTE_PROJECTS=$(ssh ${REMOTE_USER}@${REMOTE_HOST} "ls ~/${PROJECTS_PATH}/ 2>/dev/null | wc -l")
    log INFO "Remote projects: ${REMOTE_PROJECTS}"

    # Check compass-app on remote
    if ssh ${REMOTE_USER}@${REMOTE_HOST} "test -d ~/${PROJECTS_PATH}/compass-app"; then
        log INFO "compass-app exists on remote: YES"
    else
        log WARN "compass-app exists on remote: NO"
    fi

    # Check .cursorrules line count
    local LOCAL_RULES=$(wc -l < ${LOCAL_HOME}/${JARVIS_PATH}/.cursorrules 2>/dev/null || echo "0")
    local REMOTE_RULES=$(ssh ${REMOTE_USER}@${REMOTE_HOST} "wc -l < ~/${JARVIS_PATH}/.cursorrules 2>/dev/null || echo '0'")
    log INFO "Local .cursorrules: ${LOCAL_RULES} lines"
    log INFO "Remote .cursorrules: ${REMOTE_RULES} lines"

    # Check MCP config on remote
    if ssh ${REMOTE_USER}@${REMOTE_HOST} "test -f ~/.cursor/mcp.json"; then
        log INFO "MCP config exists on remote: YES"
    else
        log WARN "MCP config exists on remote: NO"
    fi

    log INFO "Verification complete!"
}

# Main execution
main() {
    echo "=============================================="
    echo "  RoguePurple <-> JARVIS-Kali Sync Script"
    echo "=============================================="
    echo ""

    # Check connectivity first
    if ! check_connectivity; then
        exit 1
    fi

    if [[ "$VERIFY_ONLY" == true ]]; then
        verify_sync
        exit 0
    fi

    # Phase 1: Backups
    create_backups

    if [[ "$BACKUP_ONLY" == true ]]; then
        log INFO "Backup-only mode. Exiting."
        exit 0
    fi

    # Phase 2: JARVIS Framework sync
    sync_jarvis_framework

    # Phase 3: Projects sync
    sync_projects_from_remote

    # Phase 4: Local content sync
    sync_local_content

    # Phase 5: Verification
    verify_sync

    echo ""
    echo "=============================================="
    log INFO "Sync completed successfully!"
    echo "=============================================="
}

# Run main
main "$@"
