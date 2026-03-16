#!/usr/bin/env bash

# PLATFORM: Linux/macOS only. Windows users: run via WSL2.
# See Documentation/WINDOWS-WSL-SETUP.md
# Restart NetBird on all AI nodes
# Version: 2.0.0
# Date: 2025-12-28
# Compliance: JARVIS MCP Harness Rules - Logging, Error Control, SDLC/SecDevOps
# Run from CommandCenter

set -euo pipefail

# ============================================================================
# Configuration
# ============================================================================

SCRIPT_NAME="$(basename "${BASH_SOURCE[0]}" .sh)"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
JARVIS_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
LOG_DIR="${JARVIS_ROOT}/Shared-Outputs/logs"
LOG_FILE="${LOG_DIR}/operations/${SCRIPT_NAME}_$(date +%Y%m%d_%H%M%S).log"
ERROR_LOG="${LOG_DIR}/errors/${SCRIPT_NAME}_$(date +%Y%m%d_%H%M%S).log"
AUDIT_LOG="${LOG_DIR}/audit/${SCRIPT_NAME}_$(date +%Y%m%d_%H%M%S).log"

# Ensure log directories exist
mkdir -p "${LOG_DIR}/operations" "${LOG_DIR}/errors" "${LOG_DIR}/audit"

declare -A nodes=(
  ["CommandCenter"]="192.168.1.98:augustine"
  ["Chrome"]="192.168.1.109:augustine"
  ["Silver"]="192.168.1.142:augustine"
  ["RoguePurple"]="192.168.1.248:tgg"
  ["TeamPurple"]="192.168.1.191:augustine"
)

# ============================================================================
# Logging Functions
# ============================================================================

log() {
    local level="$1"
    shift
    local message="$*"
    local timestamp=$(date '+%Y-%m-%d %H:%M:%S')

    echo "[${timestamp}] [${level}] ${message}" | tee -a "${LOG_FILE}"

    if [[ "${level}" == "ERROR" || "${level}" == "CRITICAL" ]]; then
        echo "[${timestamp}] [${level}] ${message}" >> "${ERROR_LOG}"
    fi

    if [[ "${level}" == "INFO" || "${level}" == "WARN" || "${level}" == "ERROR" || "${level}" == "CRITICAL" ]]; then
        echo "[${timestamp}] [${level}] ${message}" >> "${AUDIT_LOG}"
    fi

    if command -v python3 >/dev/null 2>&1 && [[ -f "${JARVIS_ROOT}/Automation/logging_utility.py" ]]; then
        python3 -c "
from Automation.logging_utility import JarvisLogger, LogLevel
import sys
logger = JarvisLogger(context_name='${SCRIPT_NAME}')
try:
    logger.log(LogLevel.${level}, '${SCRIPT_NAME}', '${message//\'/\\\'}')
except:
    pass
" 2>/dev/null || true
    fi
}

log_info() { log "INFO" "$@"; }
log_warn() { log "WARN" "$@"; }
log_error() { log "ERROR" "$@"; }
log_critical() { log "CRITICAL" "$@"; }

# ============================================================================
# Error Handling
# ============================================================================

cleanup() {
    local exit_code=$?
    if [[ $exit_code -ne 0 ]]; then
        log_error "Script failed with exit code: ${exit_code}"
        log_error "Check error log: ${ERROR_LOG}"
    else
        log_info "Script completed successfully"
    fi
    exit $exit_code
}

error_handler() {
    local line_number=$1
    local error_code=$2
    log_error "Error on line ${line_number} with exit code ${error_code}"
    log_error "Stack trace: $(caller)"
}

trap 'cleanup' EXIT
trap 'error_handler ${LINENO} $?' ERR

# ============================================================================
# Input Validation
# ============================================================================

validate_ip() {
    local ip="$1"
    if ! [[ "${ip}" =~ ^[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}$ ]]; then
        log_error "Invalid IP address format: ${ip}"
        return 1
    fi
    return 0
}

# ============================================================================
# Main Script
# ============================================================================

main() {
    log_info "Starting ${SCRIPT_NAME}"
    log_info "JARVIS_ROOT: ${JARVIS_ROOT}"
    log_info "Log file: ${LOG_FILE}"

    echo "============================================"
    echo "Restarting NetBird on All AI Nodes"
    echo "============================================"
    echo ""

    success_count=0
    fail_count=0
    skipped_count=0

    for name in "${!nodes[@]}"; do
        IFS=':' read -r ip user <<< "${nodes[$name]}"

        echo "=== $name ($ip) ==="
        log_info "Processing node: ${name} (${ip})"

        # Validate IP
        if ! validate_ip "$ip"; then
            log_error "Invalid IP for ${name}: ${ip}"
            fail_count=$((fail_count + 1))
            continue
        fi

        # Skip RoguePurple (we're on it)
        if [[ "$ip" == "192.168.1.248" ]]; then
            echo "  → Skipping (this is RoguePurple - run locally)"
            echo "  → Run: netbird down && netbird up --allow-server-ssh"
            log_info "Skipping RoguePurple (local system)"
            skipped_count=$((skipped_count + 1))
            echo ""
            continue
        fi

        # Test SSH first
        if ! ssh -o ConnectTimeout=3 -o StrictHostKeyChecking=no -o BatchMode=yes "$user@$ip" "echo 'test'" 2>/dev/null; then
            echo "  ✗ SSH not accessible - skipping"
            log_error "SSH not accessible for ${name} (${ip})"
            fail_count=$((fail_count + 1))
            echo ""
            continue
        fi

        # Check if NetBird is installed
        if ! ssh -o ConnectTimeout=3 -o StrictHostKeyChecking=no "$user@$ip" "which netbird" 2>/dev/null >/dev/null; then
            echo "  ⚠ NetBird not installed - skipping"
            log_warn "NetBird not installed on ${name} (${ip})"
            skipped_count=$((skipped_count + 1))
            echo ""
            continue
        fi

        # Restart NetBird with --allow-server-ssh flag
        echo "  → Restarting NetBird with --allow-server-ssh..."
        log_info "Restarting NetBird on ${name} (${ip}) with --allow-server-ssh"
        if ssh -o ConnectTimeout=3 -o StrictHostKeyChecking=no "$user@$ip" "netbird down 2>/dev/null; netbird up --allow-server-ssh" 2>/dev/null; then
            echo "  ✓ NetBird restarted with --allow-server-ssh"
            log_info "NetBird restarted successfully on ${name}"

            # Wait a moment and check status
            sleep 3
            status=$(ssh -o ConnectTimeout=3 -o StrictHostKeyChecking=no "$user@$ip" "netbird status 2>/dev/null | head -1 || echo 'Status unknown'" 2>/dev/null || echo "Cannot check")
            echo "  → Status: $status"
            log_info "NetBird status on ${name}: ${status}"

            success_count=$((success_count + 1))
        else
            echo "  ✗ Failed to restart NetBird"
            log_error "Failed to restart NetBird on ${name} (${ip})"
            fail_count=$((fail_count + 1))
        fi

        echo ""
    done

    echo "============================================"
    echo "Summary"
    echo "============================================"
    echo "  ✓ Success: $success_count"
    echo "  ✗ Failed: $fail_count"
    echo "  ⊘ Skipped: $skipped_count"
    echo ""

    log_info "Summary: Success=${success_count}, Failed=${fail_count}, Skipped=${skipped_count}"

    if [[ $success_count -gt 0 ]]; then
        echo "✅ NetBird restarted on $success_count node(s)"
        log_info "NetBird restarted on ${success_count} node(s)"
    fi

    if [[ $fail_count -gt 0 ]]; then
        echo "⚠️  $fail_count node(s) failed - check SSH/sudo access"
        log_warn "${fail_count} node(s) failed - check error log: ${ERROR_LOG}"
    fi

    echo ""
    echo "Note: Restart NetBird on RoguePurple manually:"
    echo "  netbird down && netbird up --allow-server-ssh"
    log_info "Reminder: Restart NetBird on RoguePurple manually"
}

main "$@"
