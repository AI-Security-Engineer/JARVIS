#!/usr/bin/env bash
#
# JARVIS: Install llama-throughput-lab for SLM performance testing on limited hardware.
# PRD: Documentation/PRD-SLM-Performance-Testing-Limited-Hardware.md
#
# Usage: ./install-slm-throughput-lab.sh
# Exit codes: 0 success, 2 invalid (e.g. lab repo missing)
#
set -euo pipefail

SCRIPT_NAME="$(basename "${BASH_SOURCE[0]}" .sh)"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
JARVIS_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
LOG_DIR="${JARVIS_ROOT}/Shared-Outputs/logs"
LAB_DIR="${JARVIS_ROOT}/Integrations/llama-throughput-lab"
if ! mkdir -p "${LOG_DIR}" "${LOG_DIR}/errors" 2>/dev/null || ! [[ -w "${LOG_DIR}" ]]; then
    LOG_DIR="${JARVIS_ROOT}/logs/slm-throughput-lab"
    mkdir -p "${LOG_DIR}" "${LOG_DIR}/errors"
fi
LOG_FILE="${LOG_DIR}/${SCRIPT_NAME}_$(date +%Y%m%d_%H%M%S).log"
ERROR_LOG="${LOG_DIR}/errors/${SCRIPT_NAME}_$(date +%Y%m%d_%H%M%S).log"

log() { echo "[$(date '+%Y-%m-%d %H:%M:%S')] [${1}] ${*:2}" | tee -a "${LOG_FILE}"; }
log_info() { log "INFO" "$@"; }
log_warn() { log "WARN" "$@"; }
log_error() { log "ERROR" "$@"; }
log_error_to_err() { echo "[$(date '+%Y-%m-%d %H:%M:%S')] [ERROR] $*" >> "${ERROR_LOG}"; }

cleanup() {
    local exit_code=$?
    if [[ $exit_code -ne 0 ]]; then
        log_error "Script failed with exit code: ${exit_code}"
        log_error_to_err "Script failed with exit code: ${exit_code}"
    else
        log_info "Install completed successfully"
    fi
    exit $exit_code
}
trap 'cleanup' EXIT

# --- Validate ---
if [[ ! -d "${LAB_DIR}" ]]; then
    log_error "llama-throughput-lab not found at ${LAB_DIR}"
    log_info "Run: cd ${JARVIS_ROOT}/Integrations && git clone https://github.com/alexziskind1/llama-throughput-lab.git"
    exit 2
fi

log_info "Starting ${SCRIPT_NAME}; JARVIS_ROOT=${JARVIS_ROOT}"
log_info "Lab dir: ${LAB_DIR}"

# --- dialog ---
if ! command -v dialog &>/dev/null; then
    log_warn "dialog not installed (required for ./run_llama_tests.py launcher)"
    if command -v apt-get &>/dev/null; then
        log_info "Install with: sudo apt-get update && sudo apt-get install -y dialog"
    elif command -v dnf &>/dev/null; then
        log_info "Install with: sudo dnf install -y dialog"
    elif command -v pacman &>/dev/null; then
        log_info "Install with: sudo pacman -S --noconfirm dialog"
    else
        log_info "Install dialog (e.g. brew install dialog on macOS)"
    fi
    try_install="n"
    if [[ -t 0 ]]; then
        read -r -p "Try install now? [y/N] " try_install 2>/dev/null || true
    fi
    if [[ "${try_install,,}" == "y" || "${try_install,,}" == "yes" ]]; then
        if command -v apt-get &>/dev/null; then
            sudo apt-get update -qq && sudo apt-get install -y dialog && log_info "dialog installed"
        elif command -v dnf &>/dev/null; then
            sudo dnf install -y dialog && log_info "dialog installed"
        elif command -v pacman &>/dev/null; then
            sudo pacman -S --noconfirm dialog && log_info "dialog installed"
        fi
    fi
    if ! command -v dialog &>/dev/null; then
        log_warn "Skipping dialog. You can still run tests via Automation/run-slm-performance-tests.sh"
    fi
else
    log_info "dialog already installed"
fi

# --- Python venv ---
VENV_DIR="${LAB_DIR}/.venv"
if [[ ! -d "${VENV_DIR}" ]]; then
    log_info "Creating Python venv at ${VENV_DIR}"
    python3 -m venv "${VENV_DIR}"
    log_info "Venv created"
else
    log_info "Venv already exists at ${VENV_DIR}"
fi

# --- Next steps ---
log_info "Next: configure (Automation/configure-slm-throughput-lab.sh) then run tests (Automation/run-slm-performance-tests.sh)"
log_info "See Integrations/llama-throughput-lab/JARVIS-LAPTOP-SETUP.md for SLM and tuning tips"
exit 0
