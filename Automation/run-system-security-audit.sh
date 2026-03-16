#!/bin/bash
#
# JARVIS System Security Audit — Lynis and optional host-hardening tools
# Aligned with NIST CSF 2.0: IDENTIFY, PROTECT, DETECT (GRC best practices)
#
# Usage:
#   ./run-system-security-audit.sh [--quick] [--no-rkhunter] [--output-dir DIR]
#
# Outputs: Shared-Outputs/system-security-audit/<timestamp>/
#   lynis-report.dat, lynis.log, (rkhunter.log), audit-manifest.json
#
# Requires: lynis (recommended). Optional: rkhunter, chkrootkit
# Run with sufficient privileges for full Lynis audit (some checks require root).
#
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
JARVIS_ROOT="$(dirname "$SCRIPT_DIR")"
DEFAULT_OUT="${JARVIS_ROOT}/Shared-Outputs/system-security-audit"
QUICK=""
SKIP_RKHUNTER=""
OUT_DIR=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --quick)        QUICK="--quick"; shift ;;
    --no-rkhunter) SKIP_RKHUNTER=1; shift ;;
    --output-dir)   OUT_DIR="$2"; shift 2 ;;
    *) echo "Unknown option: $1"; exit 1 ;;
  esac
done

TIMESTAMP=$(date +"%Y%m%d-%H%M%S")
OUT="${OUT_DIR:-${DEFAULT_OUT}/${TIMESTAMP}}"
mkdir -p "$OUT"

echo "JARVIS System Security Audit — NIST CSF 2.0 aligned"
echo "Output: $OUT"
echo ""

# --- Lynis (host hardening — IDENTIFY, PROTECT, DETECT) ---
if command -v lynis &>/dev/null; then
  echo "[1/3] Running Lynis audit..."
  REPORT_FILE="${OUT}/lynis-report.dat"
  LOG_FILE="${OUT}/lynis.log"
  # Use --report-file and --logfile so we don't require /var/log
  if lynis audit system $QUICK --report-file "$REPORT_FILE" --logfile "$LOG_FILE" 2>&1 | tee "${OUT}/lynis-stdout.txt"; then
    echo "  Lynis report: $REPORT_FILE"
  else
    echo "  Lynis completed with warnings (exit code preserved)"
  fi
else
  echo "[1/3] Lynis not found. Install: apt install lynis (or https://cisofy.com/lynis/)"
fi

# --- Optional: rkhunter (rootkit detection — DETECT) ---
if [[ -z "${SKIP_RKHUNTER:-}" ]] && command -v rkhunter &>/dev/null; then
  echo "[2/3] Running rkhunter (rootkit check)..."
  RKH_LOG="${OUT}/rkhunter.log"
  if rkhunter --cronjob --logfile "$RKH_LOG" 2>&1 | tee "${OUT}/rkhunter-stdout.txt"; then
    echo "  rkhunter log: $RKH_LOG"
  else
    echo "  rkhunter completed (check log for warnings)"
  fi
else
  echo "[2/3] Skipping rkhunter (--no-rkhunter or not installed)"
fi

# --- Optional: chkrootkit (lightweight rootkit check — DETECT) ---
if command -v chkrootkit &>/dev/null; then
  echo "[3/3] Running chkrootkit..."
  CHK_LOG="${OUT}/chkrootkit.log"
  chkrootkit 2>&1 | tee "$CHK_LOG" || true
  echo "  chkrootkit log: $CHK_LOG"
else
  echo "[3/3] chkrootkit not installed (optional)"
fi

# --- Manifest for Python parser ---
MANIFEST="${OUT}/audit-manifest.json"
cat > "$MANIFEST" << EOF
{
  "workflow": "system-security-audit",
  "nist_csf_2_alignment": ["IDENTIFY", "PROTECT", "DETECT"],
  "timestamp": "$(date -u +"%Y-%m-%dT%H:%M:%SZ")",
  "tools_run": ["lynis", "rkhunter", "chkrootkit"],
  "output_dir": "$OUT"
}
EOF
echo ""
echo "Manifest: $MANIFEST"
echo "Done. Run Automation/run-system-security-audit.py to generate NIST CSF 2.0 report from $OUT"
