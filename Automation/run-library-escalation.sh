#!/usr/bin/env bash
# JARVIS: Run library/code escalation list (build_library_escalation_list.py).
# Based on Automation/script-template.sh. Sources credentials when available.
# Usage: run-library-escalation.sh <query> [--no-wiz] [--excel] [--artifacts-base PATH] [--output-dir PATH]

set -euo pipefail

SCRIPT_NAME="$(basename "${BASH_SOURCE[0]}" .sh)"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
JARVIS_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
LOG_DIR="${JARVIS_ROOT}/Shared-Outputs/logs"
LOG_FILE="${LOG_DIR}/${SCRIPT_NAME}_$(date +%Y%m%d_%H%M%S).log"
ERROR_LOG="${LOG_DIR}/errors/${SCRIPT_NAME}_$(date +%Y%m%d_%H%M%S).log"
mkdir -p "${LOG_DIR}" "${LOG_DIR}/operations" "${LOG_DIR}/errors" "${LOG_DIR}/audit"

log() {
    local level="$1"
    shift
    local message="$*"
    local timestamp=$(date '+%Y-%m-%d %H:%M:%S')
    echo "[${timestamp}] [${level}] ${message}" | tee -a "${LOG_FILE}"
    if [[ "${level}" == "ERROR" || "${level}" == "CRITICAL" ]]; then
        echo "[${timestamp}] [${level}] ${message}" >> "${ERROR_LOG}"
    fi
    if command -v python3 >/dev/null 2>&1 && [[ -f "${JARVIS_ROOT}/Automation/logging_utility.py" ]]; then
        python3 -c "
import sys
sys.path.insert(0, '${JARVIS_ROOT}')
from Automation.logging_utility import JarvisLogger, LogLevel
logger = JarvisLogger(context_name='${SCRIPT_NAME}')
logger.log(LogLevel.${level}, '${SCRIPT_NAME}', '''${message//\'/\\\'}''', {}, 'operations')
" 2>/dev/null || true
    fi
}
log_info() { log "INFO" "$@"; }
log_warn() { log "WARN" "$@"; }
log_error() { log "ERROR" "$@"; }

cleanup() {
    local exit_code=$?
    if [[ $exit_code -ne 0 ]]; then
        log_error "Script failed with exit code: ${exit_code}"
    else
        log_info "Completed successfully"
    fi
    exit $exit_code
}
trap 'cleanup' EXIT
trap 'log_error "Error at line $LINENO"' ERR

validate_input() {
    if [[ -z "${1:-}" ]]; then
        log_error "Required input 'query' is empty. Usage: ${SCRIPT_NAME}.sh <query> [--no-wiz] [--excel] ..."
        return 1
    fi
    return 0
}

main() {
    log_info "Starting ${SCRIPT_NAME}"
    log_info "JARVIS_ROOT: ${JARVIS_ROOT}"

    if [[ $# -lt 1 ]] || [[ "$1" == --* ]]; then
        log_error "Usage: ${SCRIPT_NAME}.sh <query> [--no-wiz] [--excel] [--artifacts-base PATH] [--output-dir PATH]"
        exit 2
    fi
    validate_input "$1" || exit 2

    if [[ -f "${JARVIS_ROOT}/Automation/load-credentials.sh" ]]; then
        log_info "Sourcing load-credentials.sh for WIZ_* and env"
        # shellcheck source=load-credentials.sh
        source "${JARVIS_ROOT}/Automation/load-credentials.sh" 2>/dev/null || true
    fi

    if [[ ! -f "${JARVIS_ROOT}/Automation/build_library_escalation_list.py" ]]; then
        log_error "build_library_escalation_list.py not found"
        exit 1
    fi

    log_info "Running: python3 build_library_escalation_list.py $*"
    cd "${JARVIS_ROOT}"
    python3 "${JARVIS_ROOT}/Automation/build_library_escalation_list.py" "$@"
}

main "$@"
