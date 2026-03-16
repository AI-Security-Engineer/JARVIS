#!/usr/bin/env bash
# Comprehensive connectivity test for all AI nodes
# Tests: SSH, Sudo, NetBird, and Cursor-Agent
# Version: 1.0.0
# Date: 2026-01-07
# Compliance: JARVIS MCP Harness Rules - Logging, Error Control, SDLC/SecDevOps
# Run from CommandCenter or any node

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
REPORT_FILE="${JARVIS_ROOT}/Shared-Outputs/connectivity-report-$(date +%Y%m%d_%H%M%S).md"

# Ensure log directories exist
mkdir -p "${LOG_DIR}/operations" "${LOG_DIR}/errors" "${LOG_DIR}/audit"

declare -A nodes=(
  ["CommandCenter"]="192.168.1.98:augustine"
  ["Chrome"]="192.168.1.109:augustine"
  ["Silver"]="192.168.1.142:augustine"
  ["RoguePurple"]="192.168.1.248:tgg"
  ["TeamPurple"]="192.168.1.191:augustine"
  ["ThinkBlack"]="192.168.1.251:abcinc"
)

# Cursor-agent ports (default: 8080)
CURSOR_AGENT_PORT=8080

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
}

trap 'cleanup' EXIT
trap 'error_handler ${LINENO} $?' ERR

# ============================================================================
# Test Functions
# ============================================================================

test_ssh() {
    local name="$1"
    local ip="$2"
    local user="$3"

    log_info "Testing SSH connectivity to ${name} (${user}@${ip})"

    if ssh -o ConnectTimeout=5 -o StrictHostKeyChecking=no -o BatchMode=yes \
       "$user@$ip" "echo 'SSH OK'" 2>/dev/null; then
        echo "  ✓ SSH: Accessible"
        log_info "SSH accessible for ${name}"
        return 0
    else
        echo "  ✗ SSH: Not accessible"
        log_error "SSH not accessible for ${name}"
        return 1
    fi
}

test_sudo() {
    local name="$1"
    local ip="$2"
    local user="$3"

    log_info "Testing sudo access on ${name} (${user}@${ip})"

    if ssh -o ConnectTimeout=5 -o StrictHostKeyChecking=no "$user@$ip" \
       "sudo -n echo 'SUDO OK'" 2>/dev/null; then
        echo "  ✓ SUDO: Passwordless sudo works"
        log_info "Passwordless sudo works for ${name}"
        return 0
    else
        echo "  ✗ SUDO: Passwordless sudo NOT configured"
        log_warn "Passwordless sudo NOT configured for ${name}"
        return 1
    fi
}

test_netbird_installed() {
    local name="$1"
    local ip="$2"
    local user="$3"

    log_info "Checking NetBird installation on ${name}"

    if ssh -o ConnectTimeout=5 -o StrictHostKeyChecking=no "$user@$ip" \
       "which netbird" 2>/dev/null >/dev/null; then
        echo "  ✓ NetBird: Installed"
        log_info "NetBird installed on ${name}"
        return 0
    else
        echo "  ✗ NetBird: Not installed"
        log_warn "NetBird not installed on ${name}"
        return 1
    fi
}

test_netbird_running() {
    local name="$1"
    local ip="$2"
    local user="$3"

    log_info "Checking NetBird status on ${name}"

    local status=$(ssh -o ConnectTimeout=5 -o StrictHostKeyChecking=no "$user@$ip" \
                   "netbird status 2>/dev/null | head -1 || echo 'Not running'" 2>/dev/null || echo "Cannot check")

    if echo "$status" | grep -qi "connected\|running"; then
        echo "  ✓ NetBird: Running ($status)"
        log_info "NetBird running on ${name}: ${status}"

        # Check if running as user (not root)
        local process_user=$(ssh -o ConnectTimeout=5 -o StrictHostKeyChecking=no "$user@$ip" \
                           "ps aux | grep '[n]etbird' | awk '{print \$1}' | head -1" 2>/dev/null || echo "unknown")

        if [[ "$process_user" == "$user" ]] || [[ "$process_user" == "root" ]]; then
            if [[ "$process_user" == "$user" ]]; then
                echo "  ✓ NetBird: Running as user ($user)"
                log_info "NetBird running as user ${user} on ${name}"
            else
                echo "  ⚠ NetBird: Running as root (should be $user)"
                log_warn "NetBird running as root on ${name} (should be ${user})"
            fi
        fi

        # Get NetBird IP
        local netbird_ip=$(ssh -o ConnectTimeout=5 -o StrictHostKeyChecking=no "$user@$ip" \
                          "netbird status 2>/dev/null | grep -i 'ip' | awk '{print \$2}' | head -1" 2>/dev/null || echo "")

        if [[ -n "$netbird_ip" ]]; then
            echo "  → NetBird IP: $netbird_ip"
            log_info "NetBird IP for ${name}: ${netbird_ip}"
        fi

        return 0
    else
        echo "  ✗ NetBird: Not running or not connected"
        log_warn "NetBird not running on ${name}: ${status}"
        return 1
    fi
}

test_netbird_ssh_flag() {
    local name="$1"
    local ip="$2"
    local user="$3"

    log_info "Checking NetBird --allow-server-ssh flag on ${name}"

    # Check if NetBird process has --allow-server-ssh flag
    local has_flag=$(ssh -o ConnectTimeout=5 -o StrictHostKeyChecking=no "$user@$ip" \
                    "ps aux | grep '[n]etbird' | grep -q 'allow-server-ssh' && echo 'yes' || echo 'no'" 2>/dev/null || echo "unknown")

    if [[ "$has_flag" == "yes" ]]; then
        echo "  ✓ NetBird: --allow-server-ssh flag present"
        log_info "NetBird has --allow-server-ssh flag on ${name}"
        return 0
    else
        echo "  ⚠ NetBird: --allow-server-ssh flag may not be set"
        log_warn "NetBird may not have --allow-server-ssh flag on ${name}"
        return 1
    fi
}

test_cursor_agent_installed() {
    local name="$1"
    local ip="$2"
    local user="$3"

    log_info "Checking cursor-agent installation on ${name}"

    if ssh -o ConnectTimeout=5 -o StrictHostKeyChecking=no "$user@$ip" \
       "which cursor-agent" 2>/dev/null >/dev/null; then
        echo "  ✓ Cursor-Agent: Installed"
        log_info "Cursor-agent installed on ${name}"
        return 0
    else
        echo "  ⊘ Cursor-Agent: Not installed (optional)"
        log_info "Cursor-agent not installed on ${name} (optional component)"
        return 2  # Return 2 for "not applicable"
    fi
}

test_cursor_agent_running() {
    local name="$1"
    local ip="$2"
    local user="$3"

    log_info "Checking cursor-agent status on ${name}"

    # Check if cursor-agent process is running
    local is_running=$(ssh -o ConnectTimeout=5 -o StrictHostKeyChecking=no "$user@$ip" \
                      "pgrep -f cursor-agent >/dev/null && echo 'yes' || echo 'no'" 2>/dev/null || echo "unknown")

    if [[ "$is_running" == "yes" ]]; then
        echo "  ✓ Cursor-Agent: Running"
        log_info "Cursor-agent running on ${name}"
        return 0
    else
        echo "  ⊘ Cursor-Agent: Not running (optional)"
        log_info "Cursor-agent not running on ${name} (optional component)"
        return 2
    fi
}

test_cursor_agent_connectivity() {
    local name="$1"
    local ip="$2"
    local user="$3"

    log_info "Testing cursor-agent connectivity to ${name} (${ip}:${CURSOR_AGENT_PORT})"

    # Test via LAN IP
    if curl -s --connect-timeout 3 "http://${ip}:${CURSOR_AGENT_PORT}/health" >/dev/null 2>&1; then
        echo "  ✓ Cursor-Agent: Accessible via LAN (${ip}:${CURSOR_AGENT_PORT})"
        log_info "Cursor-agent accessible via LAN on ${name}"
        return 0
    else
        echo "  ⊘ Cursor-Agent: Not accessible via LAN (may not be configured)"
        log_info "Cursor-agent not accessible via LAN on ${name} (may not be configured)"
        return 2
    fi
}

# ============================================================================
# Main Script
# ============================================================================

main() {
    log_info "Starting ${SCRIPT_NAME}"
    log_info "JARVIS_ROOT: ${JARVIS_ROOT}"
    log_info "Log file: ${LOG_FILE}"

    echo "============================================"
    echo "Comprehensive AI Nodes Connectivity Test"
    echo "============================================"
    echo "Date: $(date '+%Y-%m-%d %H:%M:%S')"
    echo ""

    # Initialize report
    {
        echo "# AI Nodes Connectivity Test Report"
        echo ""
        echo "**Date:** $(date '+%Y-%m-%d %H:%M:%S')"
        echo "**Test Script:** ${SCRIPT_NAME}"
        echo ""
        echo "## Test Results"
        echo ""
        echo "| Node | SSH | Sudo | NetBird Installed | NetBird Running | NetBird User | Cursor-Agent Installed | Cursor-Agent Running | Cursor-Agent Accessible |"
        echo "|------|-----|------|------------------|-----------------|--------------|----------------------|---------------------|------------------------|"
    } > "${REPORT_FILE}"

    local total_nodes=0
    local ssh_ok=0
    local sudo_ok=0
    local netbird_installed=0
    local netbird_running=0
    local netbird_user_ok=0
    local cursor_agent_installed=0
    local cursor_agent_running=0
    local cursor_agent_accessible=0

    for name in "${!nodes[@]}"; do
        IFS=':' read -r ip user <<< "${nodes[$name]}"
        total_nodes=$((total_nodes + 1))

        echo "=== $name ($ip) ==="
        echo "  User: $user"
        log_info "Testing node: ${name} (${ip}) with user: ${user}"

        # Test SSH
        local ssh_result=0
        if test_ssh "$name" "$ip" "$user"; then
            ssh_ok=$((ssh_ok + 1))
            ssh_result=1
        fi

        # Test Sudo (only if SSH works)
        local sudo_result=0
        if [[ $ssh_result -eq 1 ]]; then
            if test_sudo "$name" "$ip" "$user"; then
                sudo_ok=$((sudo_ok + 1))
                sudo_result=1
            fi
        fi

        # Test NetBird Installation
        local netbird_installed_result=0
        if [[ $ssh_result -eq 1 ]]; then
            if test_netbird_installed "$name" "$ip" "$user"; then
                netbird_installed=$((netbird_installed + 1))
                netbird_installed_result=1
            fi
        fi

        # Test NetBird Running
        local netbird_running_result=0
        local netbird_user_check=0
        if [[ $netbird_installed_result -eq 1 ]]; then
            if test_netbird_running "$name" "$ip" "$user"; then
                netbird_running=$((netbird_running + 1))
                netbird_running_result=1

                # Check if running as correct user
                local process_user=$(ssh -o ConnectTimeout=5 -o StrictHostKeyChecking=no "$user@$ip" \
                                   "ps aux | grep '[n]etbird' | awk '{print \$1}' | head -1" 2>/dev/null || echo "unknown")
                if [[ "$process_user" == "$user" ]]; then
                    netbird_user_ok=$((netbird_user_ok + 1))
                    netbird_user_check=1
                fi
            fi
            test_netbird_ssh_flag "$name" "$ip" "$user" || true
        fi

        # Test Cursor-Agent Installation
        local cursor_agent_installed_result=0
        if [[ $ssh_result -eq 1 ]]; then
            if test_cursor_agent_installed "$name" "$ip" "$user"; then
                cursor_agent_installed=$((cursor_agent_installed + 1))
                cursor_agent_installed_result=1
            fi
        fi

        # Test Cursor-Agent Running
        local cursor_agent_running_result=0
        if [[ $cursor_agent_installed_result -eq 1 ]]; then
            if test_cursor_agent_running "$name" "$ip" "$user"; then
                cursor_agent_running=$((cursor_agent_running + 1))
                cursor_agent_running_result=1
            fi
        fi

        # Test Cursor-Agent Connectivity
        local cursor_agent_accessible_result=0
        if [[ $cursor_agent_running_result -eq 1 ]]; then
            if test_cursor_agent_connectivity "$name" "$ip" "$user"; then
                cursor_agent_accessible=$((cursor_agent_accessible + 1))
                cursor_agent_accessible_result=1
            fi
        fi

        # Add to report
        {
            echo "| $name | $([ $ssh_result -eq 1 ] && echo '✓' || echo '✗') | $([ $sudo_result -eq 1 ] && echo '✓' || echo '✗') | $([ $netbird_installed_result -eq 1 ] && echo '✓' || echo '✗') | $([ $netbird_running_result -eq 1 ] && echo '✓' || echo '✗') | $([ $netbird_user_check -eq 1 ] && echo '✓' || echo '✗') | $([ $cursor_agent_installed_result -eq 1 ] && echo '✓' || echo '⊘') | $([ $cursor_agent_running_result -eq 1 ] && echo '✓' || echo '⊘') | $([ $cursor_agent_accessible_result -eq 1 ] && echo '✓' || echo '⊘') |"
        } >> "${REPORT_FILE}"

        echo ""
    done

    # Summary
    echo "============================================"
    echo "Summary"
    echo "============================================"
    echo "Total Nodes: $total_nodes"
    echo ""
    echo "SSH Access:"
    echo "  ✓ Working: $ssh_ok/$total_nodes"
    echo ""
    echo "Sudo Access:"
    echo "  ✓ Working: $sudo_ok/$total_nodes"
    echo ""
    echo "NetBird:"
    echo "  ✓ Installed: $netbird_installed/$total_nodes"
    echo "  ✓ Running: $netbird_running/$total_nodes"
    echo "  ✓ Running as user: $netbird_user_ok/$total_nodes"
    echo ""
    echo "Cursor-Agent:"
    echo "  ✓ Installed: $cursor_agent_installed/$total_nodes"
    echo "  ✓ Running: $cursor_agent_running/$total_nodes"
    echo "  ✓ Accessible: $cursor_agent_accessible/$total_nodes"
    echo ""

    log_info "Summary: SSH=$ssh_ok/$total_nodes, Sudo=$sudo_ok/$total_nodes, NetBird=$netbird_running/$total_nodes, Cursor-Agent=$cursor_agent_running/$total_nodes"

    # Add summary to report
    {
        echo ""
        echo "## Summary"
        echo ""
        echo "- **Total Nodes:** $total_nodes"
        echo "- **SSH Access:** $ssh_ok/$total_nodes"
        echo "- **Sudo Access:** $sudo_ok/$total_nodes"
        echo "- **NetBird Installed:** $netbird_installed/$total_nodes"
        echo "- **NetBird Running:** $netbird_running/$total_nodes"
        echo "- **NetBird Running as User:** $netbird_user_ok/$total_nodes"
        echo "- **Cursor-Agent Installed:** $cursor_agent_installed/$total_nodes"
        echo "- **Cursor-Agent Running:** $cursor_agent_running/$total_nodes"
        echo "- **Cursor-Agent Accessible:** $cursor_agent_accessible/$total_nodes"
        echo ""
        echo "## Next Steps"
        echo ""
        if [[ $ssh_ok -lt $total_nodes ]]; then
            echo "- ⚠ Configure SSH key access for nodes without SSH"
        fi
        if [[ $sudo_ok -lt $total_nodes ]]; then
            echo "- ⚠ Configure passwordless sudo for nodes without sudo"
        fi
        if [[ $netbird_installed -lt $total_nodes ]]; then
            echo "- ⚠ Install NetBird on nodes without it"
        fi
        if [[ $netbird_running -lt $total_nodes ]]; then
            echo "- ⚠ Start NetBird on nodes without it running"
        fi
        if [[ $netbird_user_ok -lt $netbird_running ]]; then
            echo "- ⚠ Configure NetBird to run as local user (not root)"
        fi
        echo ""
        echo "**Report saved to:** ${REPORT_FILE}"
    } >> "${REPORT_FILE}"

    echo "✅ Test complete!"
    echo "📄 Report saved to: ${REPORT_FILE}"
    log_info "Report saved to: ${REPORT_FILE}"
}

main "$@"
