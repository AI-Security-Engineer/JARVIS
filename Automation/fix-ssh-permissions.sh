#!/usr/bin/env bash

# PLATFORM: Linux/macOS only. Windows users: run via WSL2.
# See Documentation/WINDOWS-WSL-SETUP.md
# Fix SSH permissions on remote nodes
# Version: 2.1.0
# Date: 2025-12-28
# Compliance: JARVIS MCP Harness Rules - Logging, Error Control, SDLC/SecDevOps
# This fixes common permission issues that prevent SSH key authentication
# Uses password-based SSH to fix permissions, then verifies passwordless access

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
HELPER_SCRIPT="/tmp/fix_ssh_perms_helper.sh"

# Ensure log directories exist
mkdir -p "${LOG_DIR}/operations" "${LOG_DIR}/errors" "${LOG_DIR}/audit"

declare -A nodes=(
  ["Tablet"]="192.168.1.240:augustine"
  ["ThinkBlack"]="192.168.1.251:abcinc"
  ["Chrome"]="192.168.1.109:augustine"
  ["RoguePurple"]="192.168.1.248:tgg"
  ["Silver"]="192.168.1.142:augustine"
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
    # Clean up helper script
    [[ -f "${HELPER_SCRIPT}" ]] && rm -f "${HELPER_SCRIPT}" || true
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
# Helper Functions
# ============================================================================

create_helper_script() {
    cat > "${HELPER_SCRIPT}" << 'HELPER_EOF'
#!/bin/bash
# Helper script to fix SSH permissions
# This script is copied to remote nodes and executed

set -e

USER_HOME="$1"
SSH_DIR="${USER_HOME}/.ssh"

# Create .ssh directory if it doesn't exist
mkdir -p "${SSH_DIR}"

# Fix permissions
chmod 700 "${SSH_DIR}" 2>/dev/null || true
chmod 600 "${SSH_DIR}/authorized_keys" 2>/dev/null || true

# Fix ownership (if we have sudo)
if command -v sudo >/dev/null 2>&1; then
    sudo chown -R "${USER_HOME}" "${SSH_DIR}" 2>/dev/null || true
fi

# Verify permissions
if [[ -d "${SSH_DIR}" ]] && [[ -f "${SSH_DIR}/authorized_keys" ]]; then
    DIR_PERM=$(stat -c '%a' "${SSH_DIR}" 2>/dev/null || echo "unknown")
    FILE_PERM=$(stat -c '%a' "${SSH_DIR}/authorized_keys" 2>/dev/null || echo "unknown")
    echo "Permissions: .ssh=${DIR_PERM}, authorized_keys=${FILE_PERM}"
    exit 0
else
    echo "ERROR: .ssh directory or authorized_keys not found"
    exit 1
fi
HELPER_EOF
    chmod +x "${HELPER_SCRIPT}"
    log_info "Created helper script: ${HELPER_SCRIPT}"
}

# ============================================================================
# Main Script
# ============================================================================

main() {
    log_info "Starting ${SCRIPT_NAME}"
    log_info "JARVIS_ROOT: ${JARVIS_ROOT}"
    log_info "Log file: ${LOG_FILE}"

    # Create helper script
    create_helper_script

    echo "============================================"
    echo "Fixing SSH Permissions on Remote Nodes"
    echo "============================================"
    echo ""
    echo "This script will fix permissions on remote nodes:"
    echo "  - ~/.ssh directory: 700"
    echo "  - ~/.ssh/authorized_keys: 600"
    echo ""
    echo "Note: You may be prompted for passwords if SSH keys don't work yet"
    echo ""

    success_count=0
    fail_count=0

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

        # First, try passwordless SSH
        if ssh -o ConnectTimeout=3 -o StrictHostKeyChecking=no -o BatchMode=yes "$user@$ip" "echo 'test'" 2>/dev/null; then
            echo "  ✓ Passwordless SSH already works"
            log_info "Passwordless SSH already works for ${name}"
            success_count=$((success_count + 1))
            echo ""
            continue
        fi

        # If passwordless doesn't work, use password-based SSH
        echo "  → Passwordless SSH not working, using password-based SSH"
        echo "  → You will be prompted for password"
        log_info "Using password-based SSH for ${name} (passwordless not working)"

        # Method 1: Try direct SSH command with password prompt
        echo "  → Attempting to fix permissions via SSH..."

        # Copy helper script via scp (will prompt for password)
        if scp -o ConnectTimeout=5 -o StrictHostKeyChecking=no "${HELPER_SCRIPT}" "$user@$ip:/tmp/fix_ssh_perms_helper.sh" 2>&1 | grep -v "WARNING" || true; then
            log_info "Helper script copied to ${name}"

            # Execute helper script via SSH (will prompt for password)
            if ssh -o ConnectTimeout=5 -o StrictHostKeyChecking=no "$user@$ip" \
                "bash /tmp/fix_ssh_perms_helper.sh \$HOME && rm -f /tmp/fix_ssh_perms_helper.sh" 2>&1; then
                echo "  ✓ Permissions fixed"
                log_info "Permissions fixed on ${name}"

                # Test passwordless access
                sleep 1
                if ssh -o ConnectTimeout=5 -o StrictHostKeyChecking=no -o BatchMode=yes "$user@$ip" "echo 'Passwordless access works'" 2>/dev/null; then
                    echo "  ✓ Passwordless SSH confirmed!"
                    log_info "Passwordless SSH confirmed for ${name}"
                    success_count=$((success_count + 1))
                else
                    echo "  ⚠ Permissions fixed but passwordless access still not working"
                    echo "     → May need to check SSH server configuration"
                    log_warn "Permissions fixed but passwordless access still not working for ${name}"
                    fail_count=$((fail_count + 1))
                fi
            else
                echo "  ✗ Failed to execute fix script"
                log_error "Failed to execute fix script on ${name}"
                fail_count=$((fail_count + 1))
            fi
        else
            # Fallback: Direct SSH command (will prompt for password)
            echo "  → Using direct SSH command (will prompt for password)..."
            if ssh -o ConnectTimeout=5 -o StrictHostKeyChecking=no "$user@$ip" \
                "mkdir -p ~/.ssh && \
                 chmod 700 ~/.ssh && \
                 chmod 600 ~/.ssh/authorized_keys 2>/dev/null || true && \
                 chown -R $user:$user ~/.ssh 2>/dev/null || true && \
                 echo 'Permissions fixed'" 2>&1; then
                echo "  ✓ Permissions fixed"
                log_info "Permissions fixed on ${name} (direct method)"

                # Test passwordless access
                sleep 1
                if ssh -o ConnectTimeout=5 -o StrictHostKeyChecking=no -o BatchMode=yes "$user@$ip" "echo 'Passwordless access works'" 2>/dev/null; then
                    echo "  ✓ Passwordless SSH confirmed!"
                    log_info "Passwordless SSH confirmed for ${name}"
                    success_count=$((success_count + 1))
                else
                    echo "  ⚠ Permissions fixed but passwordless access still not working"
                    echo "     → May need to check SSH server configuration"
                    log_warn "Permissions fixed but passwordless access still not working for ${name}"
                    fail_count=$((fail_count + 1))
                fi
            else
                echo "  ✗ Failed to fix permissions (password may be incorrect)"
                echo "     → Run manually: ssh $user@$ip"
                echo "     → Then: chmod 700 ~/.ssh && chmod 600 ~/.ssh/authorized_keys"
                log_error "Failed to fix permissions on ${name} (${ip})"
                fail_count=$((fail_count + 1))
            fi
        fi

        echo ""
    done

    echo "============================================"
    echo "Summary"
    echo "============================================"
    echo "  ✓ Success: $success_count"
    echo "  ✗ Failed: $fail_count"
    echo ""

    log_info "Summary: Success=${success_count}, Failed=${fail_count}"

    if [[ $success_count -gt 0 ]]; then
        echo "✅ Fixed permissions on $success_count node(s)"
        log_info "Fixed permissions on ${success_count} node(s)"
    fi

    if [[ $fail_count -gt 0 ]]; then
        log_warn "${fail_count} node(s) failed - check error log: ${ERROR_LOG}"
        echo ""
        echo "For manual fix, run on each node:"
        echo "  ssh user@ip"
        echo "  chmod 700 ~/.ssh"
        echo "  chmod 600 ~/.ssh/authorized_keys"
    fi
}

main "$@"
