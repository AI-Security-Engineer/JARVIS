#!/usr/bin/env bash

# PLATFORM: Linux/macOS only. Windows users: run via WSL2.
# See Documentation/WINDOWS-WSL-SETUP.md
# Restart NetBird on RoguePurple with --allow-server-ssh flag
# Version: 2.0.0
# Date: 2025-12-28
# Compliance: JARVIS MCP Harness Rules - Logging, Error Control, SDLC/SecDevOps
# Run this locally on RoguePurple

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
# Prerequisites Check
# ============================================================================

check_prerequisites() {
    if ! command -v netbird >/dev/null 2>&1; then
        log_error "NetBird not installed"
        echo "✗ NetBird not installed"
        echo "  Install with: curl -fsSL https://pkgs.netbird.io/install.sh | sh"
        exit 1
    fi
    log_info "Prerequisites check passed"
}

# ============================================================================
# Main Script
# ============================================================================

main() {
    log_info "Starting ${SCRIPT_NAME}"
    log_info "JARVIS_ROOT: ${JARVIS_ROOT}"
    log_info "Log file: ${LOG_FILE}"

    check_prerequisites

    echo "============================================"
    echo "Restarting NetBird on RoguePurple"
    echo "============================================"
    echo ""

    echo "→ Stopping NetBird..."
    log_info "Stopping NetBird"
    if netbird down 2>/dev/null; then
        log_info "NetBird stopped successfully"
    else
        log_warn "NetBird was not running or stop failed"
        echo "  (NetBird was not running)"
    fi

    echo ""
    echo "→ Starting NetBird with --allow-server-ssh..."
    log_info "Starting NetBird with --allow-server-ssh flag"
    if netbird up --allow-server-ssh; then
        echo ""
        echo "✓ NetBird started with --allow-server-ssh"
        log_info "NetBird started successfully with --allow-server-ssh"
        echo ""
        echo "→ Checking status..."
        sleep 2
        netbird_status=$(netbird status 2>&1 || echo "Status check failed")
        echo "$netbird_status"
        log_info "NetBird status: ${netbird_status}"
    else
        echo ""
        echo "✗ Failed to start NetBird"
        log_error "Failed to start NetBird"
        exit 1
    fi
}

main "$@"
