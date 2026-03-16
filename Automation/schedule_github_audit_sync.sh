#!/bin/bash

# PLATFORM: Linux/macOS only. Windows users: run via WSL2.
# See Documentation/WINDOWS-WSL-SETUP.md
#
# Schedule GitHub Audit Sync
#
# Sets up a daily cron job to sync GitHub audit data from JARVIS ECR to Confluence.
# Enforces go/no-go gates before enabling automation.
#

set -euo pipefail

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
JARVIS_ROOT="${JARVIS_ROOT:-$(cd "$SCRIPT_DIR/.." && pwd)}"
SYNC_SCRIPT="$JARVIS_ROOT/Automation/sync_github_audit_to_confluence.py"
GATE_SCRIPT="$JARVIS_ROOT/Automation/github_audit_go_no_go.py"
LOG_ROOT="$JARVIS_ROOT/Shared-Outputs/logs"
OPS_LOG_DIR="$LOG_ROOT/operations"
OPS_LOG="$OPS_LOG_DIR/schedule_github_audit_sync.log"
RUN_LOG="$LOG_ROOT/github_audit_sync.log"
GATE_REPORT="$JARVIS_ROOT/test-reports/github_audit_go_no_go.json"

mkdir -p "$OPS_LOG_DIR"
log() { echo "$(date -u +"%Y-%m-%dT%H:%M:%SZ") - schedule-github-audit-sync - INFO - $*" | tee -a "$OPS_LOG"; }
warn() { echo -e "$(date -u +"%Y-%m-%dT%H:%M:%SZ") - schedule-github-audit-sync - WARN - $*" | tee -a "$OPS_LOG"; }
err() { echo -e "$(date -u +"%Y-%m-%dT%H:%M:%SZ") - schedule-github-audit-sync - ERROR - $*" | tee -a "$OPS_LOG"; }

retry() {
  local attempts="$1"; shift
  local delay="$1"; shift
  local n=1
  until "$@"; do
    if [[ $n -ge $attempts ]]; then
      return 1
    fi
    sleep "$delay"
    n=$((n+1))
    delay=$((delay*2))
  done
}

log "Starting GitHub Audit Sync cron setup"
log "JARVIS_ROOT=$JARVIS_ROOT"

if [[ ! -f "$SYNC_SCRIPT" ]]; then
  err "Sync script not found: $SYNC_SCRIPT"
  exit 1
fi

if [[ ! -f "$GATE_SCRIPT" ]]; then
  err "Go/no-go script not found: $GATE_SCRIPT"
  exit 1
fi

log "Running go/no-go gates before scheduling"
if ! python3 "$GATE_SCRIPT" --output "$GATE_REPORT"; then
  err "Go/no-go failed. Review: $GATE_REPORT"
  exit 1
fi
log "Go/no-go passed. Proceeding with cron scheduling"

CRON_ENTRY="0 6 * * * cd \"$JARVIS_ROOT\" && /usr/bin/python3 \"$SYNC_SCRIPT\" >> \"$RUN_LOG\" 2>&1"
log "Cron entry: $CRON_ENTRY"

if crontab -l 2>/dev/null | grep -q "sync_github_audit_to_confluence.py"; then
  warn "Existing sync cron job detected"
  echo
  crontab -l | grep "sync_github_audit_to_confluence.py" || true
  echo
  read -p "Replace existing job? (y/n) " -n 1 -r
  echo
  if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    warn "Cancelled by user"
    exit 0
  fi
  crontab -l | grep -v "sync_github_audit_to_confluence.py" | crontab -
  log "Removed old sync cron job"
fi

if ! retry 3 1 bash -c "(crontab -l 2>/dev/null; echo \"$CRON_ENTRY\") | crontab -"; then
  err "Failed to install cron entry after retries"
  exit 1
fi

if crontab -l | grep -q "sync_github_audit_to_confluence.py"; then
  log "Cron job verified successfully"
  crontab -l | grep "sync_github_audit_to_confluence.py" | tee -a "$OPS_LOG"
else
  err "Cron verification failed"
  exit 1
fi

log "Setup complete"
echo -e "${GREEN}✅ Cron setup complete${NC}"
echo "Schedule: daily at 6:00 AM"
echo "Run log:  $RUN_LOG"
echo "Ops log:  $OPS_LOG"
echo "Gate report: $GATE_REPORT"
