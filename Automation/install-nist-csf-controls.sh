#!/usr/bin/env bash
#
# JARVIS: Install, configure, and enable NIST CSF 2.0 controls by profile or tool.
# Follows Automation/script-template.sh: error control, logging, idempotent steps.
# PRD: Documentation/PRD-NIST-CSF-2.0-Controls-Installation.md
#
# Usage:
#   ./install-nist-csf-controls.sh --profile light|medium|full
#   ./install-nist-csf-controls.sh --tool lynis [--tool auditd ...]
#   ./install-nist-csf-controls.sh --profile full --no-clamav-daemon   # install full but do not enable clamav-daemon
#
# Exit codes: 0 success, 1 failure, 2 invalid input
#
set -euo pipefail

# ============================================================================
# Configuration
# ============================================================================

SCRIPT_NAME="$(basename "${BASH_SOURCE[0]}" .sh)"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
JARVIS_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
CONFIG_JSON="${JARVIS_ROOT}/config/nist-csf-controls.json"
BACKUP_DIR="${JARVIS_ROOT}/Shared-Outputs/nist-csf-controls-backups"
LOG_DIR="${JARVIS_ROOT}/Shared-Outputs/logs"
LOG_FILE="${LOG_DIR}/${SCRIPT_NAME}_$(date +%Y%m%d_%H%M%S).log"
ERROR_LOG="${LOG_DIR}/errors/${SCRIPT_NAME}_$(date +%Y%m%d_%H%M%S).log"
mkdir -p "${LOG_DIR}" "${LOG_DIR}/errors" "${BACKUP_DIR}"

# ============================================================================
# Logging (simplified from script-template for portability)
# ============================================================================

log() { local level="$1"; shift; echo "[$(date '+%Y-%m-%d %H:%M:%S')] [${level}] $*" | tee -a "${LOG_FILE}"; }
log_info() { log "INFO" "$@"; }
log_warn() { log "WARN" "$@"; }
log_error() { log "ERROR" "$@"; echo "[$(date '+%Y-%m-%d %H:%M:%S')] [ERROR] $*" >> "${ERROR_LOG}"; }

# ============================================================================
# Error handling
# ============================================================================

cleanup() {
  local exit_code=$?
  if [[ $exit_code -ne 0 ]]; then
    log_error "Script failed with exit code ${exit_code}. Check ${ERROR_LOG}"
  else
    log_info "Install completed successfully. Log: ${LOG_FILE}"
  fi
  exit "$exit_code"
}
trap cleanup EXIT

# ============================================================================
# Helpers: config and privilege
# ============================================================================

get_profile_tools() {
  local profile="$1"
  python3 -c "
import json, sys
with open('${CONFIG_JSON}') as f:
    d = json.load(f)
tools = d.get('profiles', {}).get('${profile}', [])
print(' '.join(tools))
" 2>/dev/null || { log_error "Failed to read config ${CONFIG_JSON}"; return 1; }
}

get_tool_packages() {
  local tool="$1"
  python3 -c "
import json, sys
with open('${CONFIG_JSON}') as f:
    d = json.load(f)
t = d.get('tools', {}).get('${tool}', {})
pkg = t.get('package', '')
extra = t.get('packages_extra', [])
out = [pkg] + extra if pkg else []
print(' '.join(out))
" 2>/dev/null || true
}

get_tool_service() {
  local tool="$1"
  python3 -c "
import json, sys
with open('${CONFIG_JSON}') as f:
    d = json.load(f)
t = d.get('tools', {}).get('${tool}', {})
print(t.get('service') or '')
" 2>/dev/null || true
}

run_priv() {
  if [[ $EUID -eq 0 ]]; then
    "$@"
  else
    sudo "$@"
  fi
}

# ============================================================================
# Install: apt install (idempotent)
# ============================================================================

install_packages() {
  local tool="$1"
  local packages
  packages=$(get_tool_packages "$tool")
  [[ -z "$packages" ]] && return 0
  for pkg in $packages; do
    if dpkg -l "$pkg" &>/dev/null; then
      log_info "Already installed: $pkg"
    else
      log_info "Installing: $pkg"
      run_priv apt-get update -qq
      run_priv apt-get install -y -qq "$pkg" || { log_error "apt install failed: $pkg"; return 1; }
    fi
  done
  return 0
}

# ============================================================================
# Configure: ClamAV daemon exclusions (reduce load; see CLAMAV-PERFORMANCE-FIX)
# ============================================================================

configure_clamav() {
  local clamd_conf="/etc/clamav/clamd.conf"
  local marker="JARVIS NIST CSF 2.0 Exclusions"
  [[ ! -f "$clamd_conf" ]] && return 0
  if grep -q "$marker" "$clamd_conf" 2>/dev/null; then
    log_info "ClamAV already has JARVIS exclusions"
    return 0
  fi
  local backup="${BACKUP_DIR}/clamd.conf.$(date +%Y%m%d_%H%M%S)"
  run_priv cp "$clamd_conf" "$backup"
  log_info "Backed up ClamAV config to ${backup}"
  local home_dir="${HOME:-/home/$(whoami)}"
  run_priv tee -a "$clamd_conf" << EOF

# ${marker} - Added by install-nist-csf-controls.sh
ExcludePath ^${home_dir}/\.venv
ExcludePath ^${home_dir}/\.venv-
ExcludePath ^${home_dir}/.*/node_modules
ExcludePath ^${home_dir}/.*/\.git
ExcludePath ^${home_dir}/.*/__pycache__
ExcludePath ^${home_dir}/.*/\.pytest_cache
ExcludePath ^${home_dir}/.*/dist
ExcludePath ^${home_dir}/.*/build
EOF
  log_info "Added ClamAV exclusions. Restart clamav-daemon to apply."
  return 0
}

configure_tool() {
  local tool="$1"
  case "$tool" in
    clamav) configure_clamav ;;
    *)      ;;
  esac
}

# ============================================================================
# Enable: systemctl enable + start (idempotent)
# ============================================================================

enable_service() {
  local tool="$1"
  local do_enable="${2:-1}"
  [[ "$do_enable" != "1" ]] && return 0
  local svc
  svc=$(get_tool_service "$tool")
  [[ -z "$svc" ]] && return 0
  if systemctl is-enabled "$svc" &>/dev/null; then
    log_info "Service already enabled: $svc"
  else
    log_info "Enabling and starting: $svc"
    run_priv systemctl enable --now "$svc" || { log_warn "Could not enable $svc (may not exist yet)"; return 0; }
  fi
  return 0
}

# ============================================================================
# Main
# ============================================================================

main() {
  local profile=""
  local tools_arg=()
  local no_clamav_daemon=0

  while [[ $# -gt 0 ]]; do
    case "$1" in
      --profile)
        profile="$2"
        shift 2
        ;;
      --tool)
        tools_arg+=("$2")
        shift 2
        ;;
      --no-clamav-daemon)
        no_clamav_daemon=1
        shift
        ;;
      --help|-h)
        echo "Usage: $0 --profile light|medium|full | --tool TOOL [--tool TOOL ...] [--no-clamav-daemon]"
        echo "  --profile       Install all tools for profile (light=lynis+auditd, medium=+aide+openscap, full=+clamav+rkhunter+chkrootkit)"
        echo "  --tool TOOL     Install only TOOL (repeat for multiple)"
        echo "  --no-clamav-daemon  Do not enable clamav-daemon service (install packages only)"
        exit 0
        ;;
      *)
        log_error "Unknown option: $1"; exit 2
        ;;
    esac
  done

  if [[ -n "$profile" ]]; then
    if [[ "$profile" != "light" && "$profile" != "medium" && "$profile" != "full" ]]; then
      log_error "Invalid profile: $profile. Use light, medium, or full."
      exit 2
    fi
    mapfile -t TOOLS < <(get_profile_tools "$profile" | tr ' ' '\n')
  elif [[ ${#tools_arg[@]} -gt 0 ]]; then
    TOOLS=("${tools_arg[@]}")
  else
    log_error "Specify --profile or --tool"
    exit 2
  fi

  [[ ! -f "$CONFIG_JSON" ]] && { log_error "Config not found: $CONFIG_JSON"; exit 2; }

  log_info "JARVIS NIST CSF 2.0 controls installer"
  log_info "Profile/tools: ${TOOLS[*]}"
  log_info "Log: ${LOG_FILE}"

  for tool in "${TOOLS[@]}"; do
    log_info "--- Processing tool: $tool ---"
    install_packages "$tool" || exit 1
    configure_tool "$tool"
    if [[ "$tool" == "clamav" && "$no_clamav_daemon" -eq 1 ]]; then
      enable_service "$tool" 0
    else
      enable_service "$tool" 1
    fi
  done

  log_info "Done. Run Automation/validate-nist-csf-controls.sh to verify."
}

main "$@"
