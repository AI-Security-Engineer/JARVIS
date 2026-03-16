#!/usr/bin/env bash
# Wait for all 8 Vaishali scan folders to exist, then create ~/Downloads/20260304-Scans4Vaishali.zip

set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
JARVIS_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
LOG_DIR="${JARVIS_ROOT}/Shared-Outputs/logs"
mkdir -p "$LOG_DIR"
LOG="$LOG_DIR/wait-and-zip-20260304.log"

while true; do
  if "$SCRIPT_DIR/create-20260304-scans-zip.sh" >> "$LOG" 2>&1; then
    echo "Zip created. See $LOG"
    exit 0
  fi
  echo "$(date '+%Y-%m-%d %H:%M:%S') Waiting for all 8 scans to complete..." >> "$LOG"
  sleep 120
done
