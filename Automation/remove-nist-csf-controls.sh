#!/usr/bin/env bash
#
# JARVIS: Safely remove NIST CSF 2.0 controls (stop services, disable timers, optionally purge packages).
# Use when a tool slows the system (e.g., ClamAV). PRD: Documentation/PRD-NIST-CSF-2.0-Controls-Installation.md
#
# Usage:
#   ./remove-nist-csf-controls.sh --tool clamav [--purge]
#   ./remove-nist-csf-controls.sh --profile full [--purge]
#   ./remove-nist-csf-controls.sh --list-high-impact   # list tools that may slow system
#
# Without --purge: stop and disable only (packages remain; can re-enable later).
# With --purge: stop, disable, and apt remove packages.
# Exit codes: 0 success, 1 failure, 2 invalid input
#
set -euo pipefail

SCRIPT_NAME="$(basename "${BASH_SOURCE[0]}" .sh)"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
JARVIS_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
CONFIG_JSON="${JARVIS_ROOT}/config/nist-csf-controls.json"
BACKUP_DIR="${JARVIS_ROOT}/Shared-Outputs/nist-csf-controls-backups"
LOG_DIR="${JARVIS_ROOT}/Shared-Outputs/logs"
LOG_FILE="${LOG_DIR}/${SCRIPT_NAME}_$(date +%Y%m%d_%H%M%S).log"
ERROR_LOG="${LOG_DIR}/errors/${SCRIPT_NAME}_$(date +%Y%m%d_%H%M%S).log"
mkdir -p "${LOG_DIR}" "${LOG_DIR}/errors"

log() { local level="$1"; shift; echo "[$(date '+%Y-%m-%d %H:%M:%S')] [${level}] $*" | tee -a "${LOG_FILE}"; }
log_info() { log "INFO" "$@"; }
log_warn() { log "WARN" "$@"; }
log_error() { log "ERROR" "$@"; echo "[$(date '+%Y-%m-%d %H:%M:%S')] [ERROR] $*" >> "${ERROR_LOG}"; }

cleanup() {
  local exit_code=$?
  if [[ $exit_code -ne 0 ]]; then
    log_error "Script failed with exit code ${exit_code}. Check ${ERROR_LOG}"
  else
    log_info "Remove completed. Log: ${LOG_FILE}"
  fi
  exit "$exit_code"
}
trap cleanup EXIT

run_priv() {
  if [[ $EUID -eq 0 ]]; then "$@"; else sudo "$@"; fi
}

get_profile_tools() {
  local profile="$1"
  python3 -c "
import json
with open('${CONFIG_JSON}') as f:
    d = json.load(f)
# Reverse order for removal (e.g. clamav before auditd)
tools = d.get('profiles', {}).get('${profile}', [])
print(' '.join(reversed(tools)))
" 2>/dev/null || true
}

get_tool_service() {
  local tool="$1"
  python3 -c "
import json
with open('${CONFIG_JSON}') as f:
    d = json.load(f)
print(d.get('tools', {}).get('${tool}', {}).get('service') or '')
" 2>/dev/null || true
}

get_tool_packages() {
  local tool="$1"
  python3 -c "
import json
with open('${CONFIG_JSON}') as f:
    d = json.load(f)
t = d.get('tools', {}).get('${tool}', {})
pkg = t.get('package', '')
extra = t.get('packages_extra', [])
out = (extra + [pkg]) if pkg else []
print(' '.join(out))
" 2>/dev/null || true
}

list_high_impact() {
  python3 -c "
import json
with open('${CONFIG_JSON}') as f:
    d = json.load(f)
for name, t in d.get('tools', {}).items():
    if t.get('performance_impact') == 'high':
        print(name)
" 2>/dev/null || true
}

# Stop and disable service; optionally purge packages
remove_tool() {
  local tool="$1"
  local do_purge="${2:-0}"
  local svc
  svc=$(get_tool_service "$tool")
  if [[ -n "$svc" ]]; then
    if systemctl is-active --quiet "$svc" 2>/dev/null; then
      log_info "Stopping service: $svc"
      run_priv systemctl stop "$svc" || log_warn "Could not stop $svc"
    fi
    if systemctl is-enabled --quiet "$svc" 2>/dev/null; then
      log_info "Disabling service: $svc"
      run_priv systemctl disable "$svc" || log_warn "Could not disable $svc"
    fi
  fi
  if [[ "$do_purge" -eq 1 ]]; then
    local packages
    packages=$(get_tool_packages "$tool")
    for pkg in $packages; do
      if dpkg -l "$pkg" &>/dev/null; then
        log_info "Purging package: $pkg"
        run_priv apt-get remove -y --purge "$pkg" || log_warn "Could not purge $pkg"
      fi
    done
  fi
  return 0
}

main() {
  local profile=""
  local tools_arg=()
  local purge=0
  local list_impact=0

  while [[ $# -gt 0 ]]; do
    case "$1" in
      --profile)        profile="$2"; shift 2 ;;
      --tool)          tools_arg+=("$2"); shift 2 ;;
      --purge)          purge=1; shift ;;
      --list-high-impact) list_impact=1; shift ;;
      --help|-h)
        echo "Usage: $0 --tool TOOL [--tool TOOL ...] [--purge]"
        echo "       $0 --profile light|medium|full [--purge]"
        echo "       $0 --list-high-impact"
        echo "  Without --purge: stop and disable services only (packages remain)."
        echo "  With --purge: stop, disable, and apt remove packages."
        echo "  --list-high-impact: print tools that may significantly slow the system (e.g. ClamAV)."
        exit 0
        ;;
      *) log_error "Unknown option: $1"; exit 2 ;;
    esac
  done

  if [[ "$list_impact" -eq 1 ]]; then
    list_high_impact
    exit 0
  fi

  local -a TOOLS
  if [[ -n "$profile" ]]; then
    [[ "$profile" != "light" && "$profile" != "medium" && "$profile" != "full" ]] && { log_error "Invalid profile: $profile"; exit 2; }
    mapfile -t TOOLS < <(get_profile_tools "$profile" | tr ' ' '\n')
  elif [[ ${#tools_arg[@]} -gt 0 ]]; then
    TOOLS=("${tools_arg[@]}")
  else
    log_error "Specify --profile or --tool. Use --list-high-impact to see tools that may slow the system."
    exit 2
  fi

  [[ ! -f "$CONFIG_JSON" ]] && { log_error "Config not found: $CONFIG_JSON"; exit 2; }

  log_info "JARVIS NIST CSF 2.0 controls removal"
  log_info "Tools: ${TOOLS[*]} | purge=${purge}"
  log_info "Log: ${LOG_FILE}"

  for tool in "${TOOLS[@]}"; do
    log_info "--- Removing: $tool ---"
    remove_tool "$tool" "$purge"
  done

  log_info "Done. If you removed ClamAV due to slowness, see Automation/CLAMAV-PERFORMANCE-FIX-2026-01-24.md for context."
}

main "$@"
