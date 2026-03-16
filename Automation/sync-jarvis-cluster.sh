#!/usr/bin/env bash

# PLATFORM: Linux/macOS only. Windows users: run via WSL2.
# See Documentation/WINDOWS-WSL-SETUP.md
set -euo pipefail

# JARVIS/SIGIL Cluster Sync Script
# Handles bidirectional sync between RoguePurple (dev) and CommandCenter (prod)
# Uses git for code and rsync for artifacts/builds

readonly SCRIPT_NAME="$(basename "$0")"
readonly JARVIS_DIR="${JARVIS_DIR:-$HOME/Cursor_Projects/JARVIS}"
readonly PROJECTS_DIR="${PROJECTS_DIR:-$HOME/Cursor_Projects/Projects}"
readonly CC_HOST="commandcenter-direct"
readonly CC_USER="augustine"
readonly CC_JARVIS="/home/augustine/Cursor_Projects/JARVIS"
readonly CC_PROJECTS="/home/augustine/Cursor_Projects/Projects"
readonly SILVER_HOST="sigil-silver"
readonly SILVER_ARCHIVE="/home/augustine/jarvis-archive"
readonly BACKUPS_HOST="sigil-backups"
readonly WEB_PLATFORM_DIR="$PROJECTS_DIR/tooling/JARVIS-Web-Platform"
readonly LOG_DIR="$JARVIS_DIR/Shared-Outputs/logs"
readonly LOG_FILE="$LOG_DIR/sync-$(date +%Y%m%d-%H%M%S).log"

mkdir -p "$LOG_DIR"

log() { echo "[$(date '+%H:%M:%S')] $*" | tee -a "$LOG_FILE"; }
err() { log "ERROR: $*"; }
ok() { log "OK: $*"; }

usage() {
    cat <<EOF
Usage: $SCRIPT_NAME [OPTIONS]

Sync JARVIS code and artifacts between cluster nodes.

Options:
  --push-code       Git commit + push from current host
  --pull-code       Git pull on CommandCenter via SSH
  --push-build      Build Next.js and rsync to CommandCenter
  --push-artifacts  Rsync scan artifacts/reports to CommandCenter
  --archive         Rsync PocketBase snapshots + audit logs to Silver
  --pbs-status      Query Backups PBS for latest snapshot status
  --full            Run all sync operations
  --dry-run         Show what would be done
  -h, --help        Show this help

Examples:
  $SCRIPT_NAME --push-code --push-build
  $SCRIPT_NAME --full
  $SCRIPT_NAME --archive
EOF
}

push_code() {
    log "=== Push Code (git) ==="
    cd "$JARVIS_DIR"

    if ! git diff --quiet 2>/dev/null || ! git diff --cached --quiet 2>/dev/null; then
        log "Uncommitted changes detected. Commit first."
        git status --short | tee -a "$LOG_FILE"
        return 1
    fi

    local branch
    branch=$(git branch --show-current)
    log "Pushing branch: $branch"
    git push origin "$branch" 2>&1 | tee -a "$LOG_FILE"
    ok "Code pushed to origin/$branch"
}

pull_code() {
    log "=== Pull Code on CommandCenter ==="
    ssh "$CC_HOST" "cd $CC_JARVIS && git pull --ff-only 2>&1" | tee -a "$LOG_FILE"
    ok "Code pulled on CommandCenter"
}

push_build() {
    log "=== Push Build to CommandCenter ==="

    if [[ ! -d "$WEB_PLATFORM_DIR" ]]; then
        err "Web platform directory not found: $WEB_PLATFORM_DIR"
        return 1
    fi

    cd "$WEB_PLATFORM_DIR"

    log "Building Next.js..."
    npx next build 2>&1 | tail -5 | tee -a "$LOG_FILE"

    log "Syncing standalone build to CommandCenter..."
    rsync -avz --delete \
        --exclude='.env*' \
        --exclude='.tokens.json' \
        --exclude='audit.jsonl' \
        .next/standalone/ \
        "${CC_HOST}:jarvis-web/" 2>&1 | tail -10 | tee -a "$LOG_FILE"

    rsync -avz .next/static/ \
        "${CC_HOST}:jarvis-web/.next/static/" 2>&1 | tail -5 | tee -a "$LOG_FILE"

    if [[ -d "public" ]]; then
        rsync -avz public/ \
            "${CC_HOST}:jarvis-web/public/" 2>&1 | tail -5 | tee -a "$LOG_FILE"
    fi

    log "Restarting jarvis-web on CommandCenter..."
    ssh "$CC_HOST" "sudo systemctl restart jarvis-web" 2>&1 | tee -a "$LOG_FILE"
    ok "Build deployed and service restarted"
}

push_artifacts() {
    log "=== Push Artifacts to CommandCenter ==="

    if [[ -d "$PROJECTS_DIR/protect/repo-audit" ]]; then
        log "Syncing security assessment artifacts..."
        rsync -avz --delete \
            "$PROJECTS_DIR/protect/repo-audit/" \
            "${CC_HOST}:${CC_PROJECTS}/protect/repo-audit/" 2>&1 | tail -10 | tee -a "$LOG_FILE"
        ok "Security artifacts synced"
    fi

    if [[ -d "$JARVIS_DIR/Shared-Outputs" ]]; then
        log "Syncing shared outputs..."
        rsync -avz \
            --exclude='backups/' \
            --exclude='logs/' \
            "$JARVIS_DIR/Shared-Outputs/" \
            "${CC_HOST}:${CC_JARVIS}/Shared-Outputs/" 2>&1 | tail -10 | tee -a "$LOG_FILE"
        ok "Shared outputs synced"
    fi
}

archive_to_silver() {
    log "=== Archive to Silver ==="

    ssh "$CC_HOST" bash -s <<'ARCHIVE'
SILVER="sigil-silver"
ARCHIVE_DIR="/home/augustine/jarvis-archive"
DATE=$(date +%Y%m%d)

ssh -i ~/.ssh/id_ed25519_jarvis_cluster augustine@10.20.30.103 "mkdir -p $ARCHIVE_DIR/{pocketbase,audit-logs,reports,scan-artifacts}" 2>/dev/null

# PocketBase snapshot
if [[ -d /var/lib/pocketbase ]]; then
    echo "Archiving PocketBase data..."
    SNAP="/tmp/pocketbase-snapshot-${DATE}.tar.gz"
    tar czf "$SNAP" -C /var/lib/pocketbase . 2>/dev/null
    scp -i ~/.ssh/id_ed25519_jarvis_cluster "$SNAP" "augustine@10.20.30.103:${ARCHIVE_DIR}/pocketbase/" 2>/dev/null
    rm -f "$SNAP"
    echo "  PocketBase snapshot archived"
fi

# Audit logs
if [[ -d /home/augustine/jarvis-web-logs ]]; then
    echo "Archiving audit logs..."
    rsync -az -e "ssh -i ~/.ssh/id_ed25519_jarvis_cluster" \
        /home/augustine/jarvis-web-logs/ \
        "augustine@10.20.30.103:${ARCHIVE_DIR}/audit-logs/" 2>/dev/null
    echo "  Audit logs archived"
fi

echo "Archive complete"
ARCHIVE
    ok "Data archived to Silver"
}

pbs_status() {
    log "=== PBS Backup Status ==="
    ssh "$CC_HOST" "ssh -i ~/.ssh/id_ed25519_jarvis_cluster augustine@10.20.30.200 'proxmox-backup-client list --repository localhost:pbs-data 2>/dev/null || echo \"PBS client not configured or no access\"'" 2>&1 | tee -a "$LOG_FILE"
}

full_sync() {
    push_code || true
    pull_code || true
    push_artifacts || true
    archive_to_silver || true
    pbs_status || true
    ok "Full sync complete"
}

main() {
    local do_push_code=false do_pull_code=false do_push_build=false
    local do_push_artifacts=false do_archive=false do_pbs=false do_full=false
    local dry_run=false

    if [[ $# -eq 0 ]]; then
        usage
        exit 0
    fi

    while [[ $# -gt 0 ]]; do
        case "$1" in
            --push-code)      do_push_code=true ;;
            --pull-code)      do_pull_code=true ;;
            --push-build)     do_push_build=true ;;
            --push-artifacts) do_push_artifacts=true ;;
            --archive)        do_archive=true ;;
            --pbs-status)     do_pbs=true ;;
            --full)           do_full=true ;;
            --dry-run)        dry_run=true ;;
            -h|--help)        usage; exit 0 ;;
            *) err "Unknown option: $1"; usage; exit 1 ;;
        esac
        shift
    done

    log "=== JARVIS Cluster Sync ==="
    log "Host: $(hostname)"
    log "Log: $LOG_FILE"

    if $dry_run; then
        log "DRY RUN mode"
        $do_push_code && log "Would: push code via git"
        $do_pull_code && log "Would: pull code on CommandCenter"
        $do_push_build && log "Would: build and rsync Next.js to CC"
        $do_push_artifacts && log "Would: rsync artifacts to CC"
        $do_archive && log "Would: archive to Silver"
        $do_pbs && log "Would: check PBS status"
        $do_full && log "Would: run full sync"
        exit 0
    fi

    $do_full && { full_sync; exit 0; }
    $do_push_code && push_code
    $do_pull_code && pull_code
    $do_push_build && push_build
    $do_push_artifacts && push_artifacts
    $do_archive && archive_to_silver
    $do_pbs && pbs_status

    log "=== Sync Complete ==="
}

main "$@"
