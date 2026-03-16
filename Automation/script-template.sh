#!/usr/bin/env bash
# JARVIS Script Template
# Follows JARVIS MCP Harness Rules: Logging, Error Control, SDLC/SecDevOps Best Practices
#
# Usage: Copy this template and customize for your script
# Requirements:
#   - Proper error handling (set -euo pipefail, trap handlers)
#   - Structured logging (using logging_utility.py)
#   - Input validation
#   - Secret redaction
#   - Proper exit codes
#   - SDLC/SecDevOps compliance

set -euo pipefail

# ============================================================================
# Configuration
# ============================================================================

SCRIPT_NAME="$(basename "${BASH_SOURCE[0]}" .sh)"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
JARVIS_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
LOG_DIR="${JARVIS_ROOT}/Shared-Outputs/logs"
LOG_FILE="${LOG_DIR}/${SCRIPT_NAME}_$(date +%Y%m%d_%H%M%S).log"
ERROR_LOG="${LOG_DIR}/errors/${SCRIPT_NAME}_$(date +%Y%m%d_%H%M%S).log"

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

    # Write to log file
    echo "[${timestamp}] [${level}] ${message}" | tee -a "${LOG_FILE}"

    # Write errors to error log
    if [[ "${level}" == "ERROR" || "${level}" == "CRITICAL" ]]; then
        echo "[${timestamp}] [${level}] ${message}" >> "${ERROR_LOG}"
    fi

    # Also use Python logger if available
    if command -v python3 >/dev/null 2>&1 && [[ -f "${JARVIS_ROOT}/Automation/logging_utility.py" ]]; then
        python3 -c "
from Automation.logging_utility import JarvisLogger, LogLevel
import sys
logger = JarvisLogger(context_name='${SCRIPT_NAME}')
logger.log(LogLevel.${level}, '${SCRIPT_NAME}', '${message//\'/\\\'}')
" 2>/dev/null || true
    fi
}

log_info() { log "INFO" "$@"; }
log_warn() { log "WARN" "$@"; }
log_error() { log "ERROR" "$@"; }
log_critical() { log "CRITICAL" "$@"; }
log_debug() { log "DEBUG" "$@"; }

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

# Set up error handlers
trap 'cleanup' EXIT
trap 'error_handler ${LINENO} $?' ERR

# ============================================================================
# Input Validation
# ============================================================================

validate_input() {
    local var_name="$1"
    local var_value="$2"
    local validation_type="${3:-required}"

    case "${validation_type}" in
        required)
            if [[ -z "${var_value}" ]]; then
                log_error "Required input '${var_name}' is empty"
                return 1
            fi
            ;;
        ip)
            if ! [[ "${var_value}" =~ ^[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}$ ]]; then
                log_error "Invalid IP address format: ${var_value}"
                return 1
            fi
            ;;
        *)
            log_warn "Unknown validation type: ${validation_type}"
            ;;
    esac
    return 0
}

# ============================================================================
# Secret Redaction
# ============================================================================

redact_secrets() {
    local text="$1"
    # Redact common secret patterns
    echo "${text}" | sed -E \
        -e 's/(password|passwd|pwd)[[:space:]]*[:=][[:space:]]*[^[:space:]]+/password: [REDACTED]/gi' \
        -e 's/(token|api_key|apikey|secret)[[:space:]]*[:=][[:space:]]*[^[:space:]]+/\1: [REDACTED]/gi' \
        -e 's/ghp_[a-zA-Z0-9]+/[REDACTED_GITHUB_TOKEN]/g' \
        -e 's/sk-[a-zA-Z0-9]{20,}/[REDACTED_OPENAI_KEY]/g'
}

# ============================================================================
# Main Script Logic
# ============================================================================

main() {
    log_info "Starting ${SCRIPT_NAME}"
    log_info "JARVIS_ROOT: ${JARVIS_ROOT}"
    log_info "Log file: ${LOG_FILE}"

    # Add your script logic here
    log_info "Script execution completed"
}

# Run main function
main "$@"
