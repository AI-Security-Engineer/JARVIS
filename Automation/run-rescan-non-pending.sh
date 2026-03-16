#!/usr/bin/env bash
# JARVIS — Rescan non-pending repos for updated artifacts
# Reads Automation/rescan-non-pending-20260306.txt (format: owner/repo [branch])
# Run from JARVIS root with credentials loaded.
set -euo pipefail

JARVIS_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
MANIFEST="${JARVIS_ROOT}/Automation/rescan-non-pending-20260306.txt"
LOG_DIR="${JARVIS_ROOT}/Shared-Outputs/logs"
mkdir -p "$LOG_DIR"
LOG="${LOG_DIR}/rescan-non-pending-$(date +%Y%m%d-%H%M%S).log"

cd "$JARVIS_ROOT"
if [[ -f Automation/load-credentials.sh ]]; then
  source Automation/load-credentials.sh 2>/dev/null || true
fi

total=0
ok=0
fail=0
while IFS= read -r line || [[ -n "$line" ]]; do
  line="${line%%#*}"
  line="$(echo "$line" | xargs)"
  [[ -z "$line" ]] && continue
  repo="${line%% *}"
  branch=""
  if [[ "$line" != "$repo" ]]; then
    branch="${line#* }"
  fi
  if [[ ! "$repo" =~ ^[^/]+/[^/]+$ ]]; then
    echo "[SKIP] Invalid repo: $line" | tee -a "$LOG"
    continue
  fi
  ((total++)) || true
  if [[ -n "$branch" ]]; then
    echo "[$total] Scanning $repo @ $branch ..." | tee -a "$LOG"
    if ./Automation/run-assessment-scan.sh "$repo" "$branch" >> "$LOG" 2>&1; then
      ((ok++)) || true
      echo "  OK" | tee -a "$LOG"
    else
      ((fail++)) || true
      echo "  FAIL" | tee -a "$LOG"
    fi
  else
    echo "[$total] Scanning $repo (default branch) ..." | tee -a "$LOG"
    if ./Automation/run-assessment-scan.sh "$repo" >> "$LOG" 2>&1; then
      ((ok++)) || true
      echo "  OK" | tee -a "$LOG"
    else
      ((fail++)) || true
      echo "  FAIL" | tee -a "$LOG"
    fi
  fi
done < "$MANIFEST"

echo "" | tee -a "$LOG"
echo "Done. Total: $total | OK: $ok | Fail: $fail | Log: $LOG" | tee -a "$LOG"
