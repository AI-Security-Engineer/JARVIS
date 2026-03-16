#!/bin/bash
#
# JARVIS ClamAV Automated Scan Script
# Performs scheduled virus/malware scans with logging and reporting
# Aligned with NIST CSF 2.0 PROTECT and DETECT functions
# Optimized for minimal system impact with exclusions and resource limits
#
# Usage: ./clamav-automated-scan.sh [scan_type] [target_path]
#   scan_type: full|quick|home (default: quick)
#   target_path: directory to scan (default: /home/augustine)
#

set -euo pipefail

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
JARVIS_ROOT="$(dirname "$SCRIPT_DIR")"
LOG_DIR="${JARVIS_ROOT}/Shared-Outputs/clamav-scans"
REPORT_DIR="${LOG_DIR}/reports"
SCAN_TYPE="${1:-quick}"
TARGET_PATH="${2:-/home/augustine}"

# Create log directories
mkdir -p "$LOG_DIR" "$REPORT_DIR"

# Timestamp for this scan
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
LOG_FILE="${LOG_DIR}/scan_${TIMESTAMP}.log"
REPORT_FILE="${REPORT_DIR}/scan_report_${TIMESTAMP}.txt"
SUMMARY_FILE="${REPORT_DIR}/scan_summary_${TIMESTAMP}.json"

# ClamAV configuration with performance optimizations
# Exclude large directories that don't need scanning (virtual environments, build artifacts, etc.)
EXCLUDE_DIRS=(
    ".venv*"
    "node_modules"
    ".git"
    ".cache"
    ".local/lib"
    ".local/share"
    "__pycache__"
    "*.pyc"
    ".pytest_cache"
    "dist"
    "build"
    ".tox"
    ".mypy_cache"
    ".ruff_cache"
    ".venv"
    ".venv-*"
    "venv"
    "env"
    ".env"
    "target"
    ".gradle"
    ".idea"
    ".vscode"
    ".cargo"
    "*.iso"
    "*.img"
    "*.qcow2"
    "*.vmdk"
    "*.vdi"
    "*.ova"
    "*.ovf"
    ".npm"
    ".yarn"
    ".pnp"
    "coverage"
    ".nyc_output"
    ".next"
    ".nuxt"
    ".output"
    "*.log"
    "*.tmp"
)

# Build exclude options
EXCLUDE_OPTS=""
for dir in "${EXCLUDE_DIRS[@]}"; do
    EXCLUDE_OPTS="$EXCLUDE_OPTS --exclude=$dir"
done

# File size limits to prevent scanning huge files (max 100MB per file, max 10GB total scan size)
CLAMSCAN_OPTS=""
case "$SCAN_TYPE" in
    full)
        CLAMSCAN_OPTS="--recursive --infected --remove --bell --max-filesize=100M --max-scansize=10G $EXCLUDE_OPTS"
        SCAN_NAME="Full System Scan (Optimized)"
        ;;
    quick)
        CLAMSCAN_OPTS="--recursive --infected --bell --max-filesize=100M --max-scansize=10G $EXCLUDE_OPTS"
        SCAN_NAME="Quick Scan (Optimized)"
        ;;
    home)
        CLAMSCAN_OPTS="--recursive --infected --bell --max-filesize=100M --max-scansize=10G $EXCLUDE_OPTS"
        SCAN_NAME="Home Directory Scan (Optimized)"
        TARGET_PATH="/home/augustine"
        ;;
    *)
        echo "ERROR: Invalid scan type: $SCAN_TYPE" >&2
        echo "Valid types: full, quick, home" >&2
        exit 1
        ;;
esac

# Logging function
log() {
    echo "[$(date +"%Y-%m-%d %H:%M:%S")] $*" | tee -a "$LOG_FILE"
}

# Start scan
log "=========================================="
log "JARVIS ClamAV Automated Scan"
log "Scan Type: $SCAN_NAME"
log "Target: $TARGET_PATH"
log "Timestamp: $TIMESTAMP"
log "=========================================="

# Check if ClamAV is available
# Prefer clamdscan (uses daemon, much faster) over clamscan
if command -v clamdscan &> /dev/null && systemctl is-active --quiet clamav-daemon.service; then
    CLAMAV_CMD="clamdscan"
    log "Using clamdscan (daemon mode) for faster scanning"
elif command -v clamscan &> /dev/null; then
    CLAMAV_CMD="clamscan"
    log "Using clamscan (standalone mode) - consider enabling clamav-daemon for better performance"
else
    log "ERROR: Neither clamdscan nor clamscan found. Is ClamAV installed?"
    exit 1
fi

# Check if virus definitions are up to date
log "Checking ClamAV version and database..."
if [ "$CLAMAV_CMD" = "clamdscan" ]; then
    CLAM_VERSION=$(clamdscan --version 2>&1 | head -n1)
else
    CLAM_VERSION=$(clamscan --version 2>&1 | head -n1)
fi
log "ClamAV Version: $CLAM_VERSION"

# Perform scan with reduced priority to minimize system impact
# Use nice (CPU priority 19 = lowest) and ionice (I/O class 3 = idle)
log "Starting scan with reduced priority (nice=19, ionice=idle)..."
log "Excluded directories: ${EXCLUDE_DIRS[*]}"
log "File size limits: max 100MB per file, max 10GB total"
SCAN_START=$(date +%s)

# Run scan with lowest priority to avoid impacting system performance
# Note: Service already sets Nice=19 and IOSchedulingClass=3, but we add it here too for manual runs
# clamdscan uses daemon and is much faster, but has different option syntax
SCAN_EXIT_CODE=1
if [ "$CLAMAV_CMD" = "clamdscan" ]; then
    # clamdscan uses different syntax - it connects to daemon
    # Note: clamdscan doesn't support all exclude patterns the same way, but daemon handles it
    log "Running clamdscan (daemon mode) - faster and more efficient"
    if nice -n 19 ionice -c 3 clamdscan --multiscan --fdpass --log="$REPORT_FILE" "$TARGET_PATH" 2>&1 | tee -a "$LOG_FILE"; then
        SCAN_EXIT_CODE=0
    else
        SCAN_EXIT_CODE=$?
    fi
else
    # Use clamscan with all options
    log "Running clamscan (standalone mode)"
    if nice -n 19 ionice -c 3 clamscan $CLAMSCAN_OPTS "$TARGET_PATH" > "$REPORT_FILE" 2>&1; then
        SCAN_EXIT_CODE=0
    else
        SCAN_EXIT_CODE=$?
    fi
fi

if [ $SCAN_EXIT_CODE -eq 0 ]; then
    SCAN_STATUS="CLEAN"
    log "Scan completed successfully - No threats detected"
else
    SCAN_STATUS="THREATS_FOUND"
    log "WARNING: Scan completed with exit code $SCAN_EXIT_CODE - Threats may have been detected"
fi

SCAN_END=$(date +%s)
SCAN_DURATION=$((SCAN_END - SCAN_START))

# Parse scan results
INFECTED_COUNT=$(grep -c "Infected files:" "$REPORT_FILE" 2>/dev/null || echo "0")
SCANNED_FILES=$(grep "Scanned files:" "$REPORT_FILE" | awk '{print $3}' || echo "0")
KNOWN_VIRUSES=$(grep "Known viruses:" "$REPORT_FILE" | awk '{print $3}' || echo "0")

# Create JSON summary for integration with JARVIS
cat > "$SUMMARY_FILE" <<EOF
{
  "scan_id": "${TIMESTAMP}",
  "scan_type": "${SCAN_TYPE}",
  "scan_name": "${SCAN_NAME}",
  "target_path": "${TARGET_PATH}",
  "timestamp": "$(date -Iseconds)",
  "status": "${SCAN_STATUS}",
  "exit_code": ${SCAN_EXIT_CODE},
  "duration_seconds": ${SCAN_DURATION},
  "statistics": {
    "scanned_files": ${SCANNED_FILES},
    "infected_files": ${INFECTED_COUNT},
    "known_viruses": ${KNOWN_VIRUSES}
  },
  "clamav_version": "${CLAM_VERSION}",
  "clamav_command": "${CLAMAV_CMD}",
  "log_file": "${LOG_FILE}",
  "report_file": "${REPORT_FILE}"
}
EOF

# Log summary
log "=========================================="
log "Scan Summary:"
log "  Status: $SCAN_STATUS"
log "  Duration: ${SCAN_DURATION} seconds"
log "  Files Scanned: $SCANNED_FILES"
log "  Infected Files: ${INFECTED_COUNT}"
log "  Known Viruses: $KNOWN_VIRUSES"
log "=========================================="

# If threats found, log alert
if [ "$SCAN_EXIT_CODE" -ne 0 ] || [ "$INFECTED_COUNT" -gt 0 ]; then
    log "ALERT: Threats detected! Review report: $REPORT_FILE"
    # Could integrate with JARVIS alerting here
fi

# Clean up old reports (keep last 30 days)
find "$REPORT_DIR" -name "scan_*" -type f -mtime +30 -delete 2>/dev/null || true
find "$LOG_DIR" -name "scan_*.log" -type f -mtime +30 -delete 2>/dev/null || true

log "Scan complete. Report saved to: $REPORT_FILE"
log "Summary saved to: $SUMMARY_FILE"

exit $SCAN_EXIT_CODE
