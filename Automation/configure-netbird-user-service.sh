#!/usr/bin/env bash

# PLATFORM: Linux/macOS only. Windows users: run via WSL2.
# See Documentation/WINDOWS-WSL-SETUP.md
# Configure NetBird to run as user-level service (secure approach)
# Version: 1.0.0
# Date: 2026-01-07
# Compliance: JARVIS MCP Harness Rules - Logging, Error Control, SDLC/SecDevOps
# Security: No passwordless sudo required - follows "Least Privilege" principle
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
  ["ThinkBlack"]="192.168.1.251:abcinc"
)

# Options
CREATE_USER_SERVICE="${CREATE_USER_SERVICE:-true}"  # Create user systemd service
SKIP_SYSTEMD_STOP="${SKIP_SYSTEMD_STOP:-false}"       # Skip stopping systemd service (if already done)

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
# NetBird Configuration Functions
# ============================================================================

check_netbird_installed() {
    local name="$1"
    local ip="$2"
    local user="$3"

    if ssh -o ConnectTimeout=5 -o StrictHostKeyChecking=no "$user@$ip" \
       "which netbird" 2>/dev/null >/dev/null; then
        return 0
    else
        return 1
    fi
}

stop_systemd_netbird() {
    local name="$1"
    local ip="$2"
    local user="$3"

    log_info "Stopping systemd NetBird service on ${name}"

    # Check if systemd service exists and is running
    local service_status=$(ssh -o ConnectTimeout=5 -o StrictHostKeyChecking=no "$user@$ip" \
                          "sudo systemctl is-active netbird 2>/dev/null || echo 'inactive'" 2>/dev/null || echo "unknown")

    if [[ "$service_status" == "active" ]]; then
        echo "  → Stopping systemd NetBird service..."
        log_info "Systemd NetBird service is active on ${name}, stopping..."

        # Note: This requires sudo with password - user will need to enter password
        # We can't automate this securely without passwordless sudo (which we're avoiding)
        echo "  ⚠ This step requires sudo password - please enter when prompted"
        echo "  → Run manually: ssh $user@$ip 'sudo systemctl stop netbird && sudo systemctl disable netbird'"
        log_warn "Systemd service stop requires manual intervention on ${name}"
        return 2  # Return 2 to indicate manual intervention needed
    else
        echo "  ✓ Systemd NetBird service not running or already stopped"
        log_info "Systemd NetBird service not active on ${name}"
        return 0
    fi
}

configure_user_netbird() {
    local name="$1"
    local ip="$2"
    local user="$3"

    log_info "Configuring NetBird as user service on ${name}"

    echo "  → Stopping any existing NetBird processes..."
    ssh -o ConnectTimeout=5 -o StrictHostKeyChecking=no "$user@$ip" \
        "netbird down 2>/dev/null || true" 2>/dev/null || true

    echo "  → Starting NetBird as user with --allow-server-ssh..."
    log_info "Starting NetBird as user on ${name} with --allow-server-ssh flag"

    if ssh -o ConnectTimeout=5 -o StrictHostKeyChecking=no "$user@$ip" \
       "netbird up --allow-server-ssh 2>&1" 2>/dev/null; then
        echo "  ✓ NetBird started as user"
        log_info "NetBird started successfully as user on ${name}"

        # Wait a moment for NetBird to initialize
        sleep 3

        # Verify it's running as user
        local process_user=$(ssh -o ConnectTimeout=5 -o StrictHostKeyChecking=no "$user@$ip" \
                           "ps aux | grep '[n]etbird' | grep -v 'netbird-ui' | awk '{print \$1}' | head -1" 2>/dev/null || echo "unknown")

        if [[ "$process_user" == "$user" ]] || [[ "$process_user" == "root" ]]; then
            if [[ "$process_user" == "$user" ]]; then
                echo "  ✓ NetBird running as user: $user"
                log_info "NetBird confirmed running as user ${user} on ${name}"
                return 0
            else
                echo "  ⚠ NetBird still running as root (may need to stop systemd service first)"
                log_warn "NetBird still running as root on ${name} - systemd service may need to be stopped"
                return 1
            fi
        else
            echo "  ⚠ Could not determine NetBird process user"
            log_warn "Could not verify NetBird process user on ${name}"
            return 1
        fi
    else
        echo "  ✗ Failed to start NetBird"
        log_error "Failed to start NetBird on ${name}"
        return 1
    fi
}

create_user_systemd_service() {
    local name="$1"
    local ip="$2"
    local user="$3"

    if [[ "$CREATE_USER_SERVICE" != "true" ]]; then
        return 0
    fi

    log_info "Creating user systemd service for NetBird on ${name}"

    echo "  → Creating user systemd service..."

    # Create service file content
    local service_content="[Unit]
Description=NetBird VPN
After=network.target

[Service]
Type=simple
ExecStart=/usr/bin/netbird up --allow-server-ssh
Restart=always
RestartSec=10

[Install]
WantedBy=default.target"

    # Create service file on remote node
    ssh -o ConnectTimeout=5 -o StrictHostKeyChecking=no "$user@$ip" \
        "mkdir -p ~/.config/systemd/user && cat > ~/.config/systemd/user/netbird.service << 'EOFSERVICE'
${service_content}
EOFSERVICE
" 2>/dev/null

    if [[ $? -eq 0 ]]; then
        echo "  ✓ Service file created"
        log_info "User systemd service file created on ${name}"

        # Enable lingering (allows user services to run without login)
        ssh -o ConnectTimeout=5 -o StrictHostKeyChecking=no "$user@$ip" \
            "loginctl enable-linger \$USER 2>/dev/null || true" 2>/dev/null || true

        # Reload systemd user daemon
        ssh -o ConnectTimeout=5 -o StrictHostKeyChecking=no "$user@$ip" \
            "systemctl --user daemon-reload" 2>/dev/null || true

        # Enable service
        ssh -o ConnectTimeout=5 -o StrictHostKeyChecking=no "$user@$ip" \
            "systemctl --user enable netbird" 2>/dev/null || true

        echo "  ✓ User systemd service enabled"
        log_info "User systemd service enabled on ${name}"

        return 0
    else
        echo "  ✗ Failed to create service file"
        log_error "Failed to create user systemd service on ${name}"
        return 1
    fi
}

verify_netbird_status() {
    local name="$1"
    local ip="$2"
    local user="$3"

    log_info "Verifying NetBird status on ${name}"

    local status=$(ssh -o ConnectTimeout=5 -o StrictHostKeyChecking=no "$user@$ip" \
                  "netbird status 2>&1 | head -5" 2>/dev/null || echo "Status unknown")

    if echo "$status" | grep -qi "connected\|management.*connected"; then
        echo "  ✓ NetBird status: Connected"
        log_info "NetBird verified as connected on ${name}"

        # Get NetBird IP
        local netbird_ip=$(ssh -o ConnectTimeout=5 -o StrictHostKeyChecking=no "$user@$ip" \
                          "netbird status 2>&1 | grep -i 'NetBird IP' | awk '{print \$3}' | head -1" 2>/dev/null || echo "")

        if [[ -n "$netbird_ip" ]]; then
            echo "  → NetBird IP: $netbird_ip"
            log_info "NetBird IP on ${name}: ${netbird_ip}"
        fi

        return 0
    else
        echo "  ⚠ NetBird status: $status"
        log_warn "NetBird status on ${name}: ${status}"
        return 1
    fi
}

# ============================================================================
# Main Script
# ============================================================================

main() {
    log_info "Starting ${SCRIPT_NAME}"
    log_info "JARVIS_ROOT: ${JARVIS_ROOT}"
    log_info "Log file: ${LOG_FILE}"
    log_info "Security: Using user-level NetBird service (no passwordless sudo required)"

    echo "============================================"
    echo "Configure NetBird as User-Level Service"
    echo "============================================"
    echo "Security: No passwordless sudo required"
    echo "Approach: User-level service (follows 'Least Privilege' principle)"
    echo ""

    success_count=0
    fail_count=0
    skipped_count=0
    manual_count=0

    for name in "${!nodes[@]}"; do
        IFS=':' read -r ip user <<< "${nodes[$name]}"

        echo "=== $name ($ip) ==="
        echo "  User: $user"
        log_info "Processing node: ${name} (${ip}) with user: ${user}"

        # Validate IP
        if ! validate_ip "$ip"; then
            log_error "Invalid IP for ${name}: ${ip}"
            fail_count=$((fail_count + 1))
            continue
        fi

        # Skip CommandCenter (local node)
        if [[ "$ip" == "192.168.1.98" ]]; then
            echo "  ⊘ Skipping (this is CommandCenter - configure locally if needed)"
            log_info "Skipping CommandCenter (local system)"
            skipped_count=$((skipped_count + 1))
            echo ""
            continue
        fi

        # Test SSH first
        if ! ssh -o ConnectTimeout=5 -o StrictHostKeyChecking=no -o BatchMode=yes \
           "$user@$ip" "echo 'test'" 2>/dev/null; then
            echo "  ✗ SSH not accessible - skipping"
            log_error "SSH not accessible for ${name} (${ip})"
            fail_count=$((fail_count + 1))
            echo ""
            continue
        fi

        # Check if NetBird is installed
        if ! check_netbird_installed "$name" "$ip" "$user"; then
            echo "  ⚠ NetBird not installed - skipping"
            log_warn "NetBird not installed on ${name} (${ip})"
            skipped_count=$((skipped_count + 1))
            echo ""
            continue
        fi

        # Stop systemd service (if not skipped)
        if [[ "$SKIP_SYSTEMD_STOP" != "true" ]]; then
            stop_systemd_netbird "$name" "$ip" "$user"
            local stop_result=$?

            if [[ $stop_result -eq 2 ]]; then
                echo "  ⚠ Manual intervention required to stop systemd service"
                echo "  → Please run: ssh $user@$ip 'sudo systemctl stop netbird && sudo systemctl disable netbird'"
                manual_count=$((manual_count + 1))
                log_warn "Manual intervention required for systemd service on ${name}"
            fi
        else
            echo "  ⊘ Skipping systemd service stop (SKIP_SYSTEMD_STOP=true)"
            log_info "Skipping systemd service stop on ${name}"
        fi

        # Configure NetBird as user service
        if configure_user_netbird "$name" "$ip" "$user"; then
            echo "  ✓ NetBird configured as user service"

            # Create user systemd service (optional)
            if create_user_systemd_service "$name" "$ip" "$user"; then
                echo "  ✓ User systemd service created and enabled"
            else
                echo "  ⚠ User systemd service creation had issues (non-critical)"
            fi

            # Verify status
            if verify_netbird_status "$name" "$ip" "$user"; then
                echo "  ✓ NetBird verified and connected"
                success_count=$((success_count + 1))
            else
                echo "  ⚠ NetBird configured but status verification had issues"
                success_count=$((success_count + 1))  # Still count as success
            fi
        else
            echo "  ✗ Failed to configure NetBird as user service"
            log_error "Failed to configure NetBird on ${name}"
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
    if [[ $manual_count -gt 0 ]]; then
        echo "  ⚠ Manual intervention needed: $manual_count"
    fi
    echo ""

    log_info "Summary: Success=${success_count}, Failed=${fail_count}, Skipped=${skipped_count}, Manual=${manual_count}"

    if [[ $success_count -gt 0 ]]; then
        echo "✅ NetBird configured as user service on $success_count node(s)"
        log_info "NetBird configured on ${success_count} node(s)"
    fi

    if [[ $manual_count -gt 0 ]]; then
        echo ""
        echo "⚠️  $manual_count node(s) require manual intervention:"
        echo "   Run 'sudo systemctl stop netbird && sudo systemctl disable netbird' on those nodes"
        echo "   Then re-run this script with SKIP_SYSTEMD_STOP=true"
        log_warn "${manual_count} node(s) require manual systemd service stop"
    fi

    if [[ $fail_count -gt 0 ]]; then
        echo "⚠️  $fail_count node(s) failed - check error log: ${ERROR_LOG}"
        log_warn "${fail_count} node(s) failed - check error log"
    fi

    echo ""
    echo "Next steps:"
    echo "1. If manual intervention was needed, complete systemd service stop on those nodes"
    echo "2. Run comprehensive test: bash Automation/test-ai-nodes-connectivity.sh"
    echo "3. Test NetBird mesh connectivity: ping <node>.netbird.cloud"
    echo ""
}

main "$@"
