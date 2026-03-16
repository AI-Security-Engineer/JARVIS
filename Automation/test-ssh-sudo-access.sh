#!/usr/bin/env bash

# PLATFORM: Linux/macOS only. Windows users: run via WSL2.
# See Documentation/WINDOWS-WSL-SETUP.md
# Test SSH and sudo access to all NetBird AI nodes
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
    echo "Testing SSH and Sudo Access to NetBird AI Nodes"
    echo "============================================"
    echo ""

    access_status=()
    sudo_status=()

    for name in "${!nodes[@]}"; do
        IFS=':' read -r ip user <<< "${nodes[$name]}"

        echo "=== $name ($ip) ==="
        echo "  Expected user: $user"
        log_info "Testing node: ${name} (${ip}) with user: ${user}"

        # Validate IP
        if ! validate_ip "$ip"; then
            log_error "Invalid IP for ${name}: ${ip}"
            access_status+=("$name:✗")
            sudo_status+=("$name:?")
            continue
        fi

        # Test SSH connectivity
        if ssh -o ConnectTimeout=3 -o StrictHostKeyChecking=no -o BatchMode=yes "$user@$ip" "echo 'SSH OK'" 2>/dev/null; then
            echo "  ✓ SSH: Accessible (key-based auth works)"
            log_info "SSH accessible for ${name} (${ip})"
            access_status+=("$name:✓")

            # Get actual hostname and user
            actual_hostname=$(ssh -o ConnectTimeout=3 -o StrictHostKeyChecking=no "$user@$ip" "hostname" 2>/dev/null || echo "unknown")
            actual_user=$(ssh -o ConnectTimeout=3 -o StrictHostKeyChecking=no "$user@$ip" "whoami" 2>/dev/null || echo "unknown")
            echo "  → Hostname: $actual_hostname"
            echo "  → Actual user: $actual_user"
            log_info "Hostname: ${actual_hostname}, User: ${actual_user} for ${name}"

            # Test sudo access
            if ssh -o ConnectTimeout=3 -o StrictHostKeyChecking=no "$user@$ip" "sudo -n echo 'SUDO OK'" 2>/dev/null; then
                echo "  ✓ SUDO: Passwordless sudo works"
                log_info "Passwordless sudo works for ${name}"
                sudo_status+=("$name:✓")
            else
                echo "  ✗ SUDO: Passwordless sudo NOT configured"
                log_warn "Passwordless sudo NOT configured for ${name}"
                sudo_status+=("$name:✗")
            fi

            # Check NetBird status
            netbird_status=$(ssh -o ConnectTimeout=3 -o StrictHostKeyChecking=no "$user@$ip" "netbird status 2>/dev/null | head -1 || echo 'NetBird not installed'" 2>/dev/null || echo "Cannot check")
            echo "  → NetBird: $netbird_status"
            log_info "NetBird status for ${name}: ${netbird_status}"

        else
            echo "  ✗ SSH: Not accessible or requires password"
            log_error "SSH not accessible for ${name} (${ip})"
            access_status+=("$name:✗")
            sudo_status+=("$name:?")
        fi

        echo ""
    done

    echo "============================================"
    echo "Summary"
    echo "============================================"
    echo ""
    echo "SSH Access:"
    for status in "${access_status[@]}"; do
        echo "  $status"
    done
    echo ""
    echo "Sudo Access:"
    for status in "${sudo_status[@]}"; do
        echo "  $status"
    done
    echo ""

    log_info "Test completed - SSH: ${#access_status[@]} nodes, Sudo: ${#sudo_status[@]} nodes"
}

main "$@"
