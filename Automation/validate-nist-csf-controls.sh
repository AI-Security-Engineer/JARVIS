#!/usr/bin/env bash
#
# JARVIS: Test and validate NIST CSF 2.0 controls (smoke tests per tool).
# PRD: Documentation/PRD-NIST-CSF-2.0-Controls-Installation.md
#
# Usage:
#   ./validate-nist-csf-controls.sh [--profile light|medium|full]
#   ./validate-nist-csf-controls.sh [--tool lynis] [--tool auditd] ...
#   ./validate-nist-csf-controls.sh --json-out /path/to/results.json
#
# Exit codes: 0 all passed, 1 one or more failed, 2 invalid input
#
set -euo pipefail

SCRIPT_NAME="$(basename "${BASH_SOURCE[0]}" .sh)"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
JARVIS_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
CONFIG_JSON="${JARVIS_ROOT}/config/nist-csf-controls.json"
LOG_DIR="${JARVIS_ROOT}/Shared-Outputs/logs"
RESULTS_DIR="${JARVIS_ROOT}/Shared-Outputs/nist-csf-controls-validation"
LOG_FILE="${LOG_DIR}/${SCRIPT_NAME}_$(date +%Y%m%d_%H%M%S).log"
JSON_OUT=""
mkdir -p "${LOG_DIR}" "${LOG_DIR}/errors" "${RESULTS_DIR}"

log() { echo "[$(date '+%Y-%m-%d %H:%M:%S')] [${1}] ${*:2}" | tee -a "${LOG_FILE}"; }
log_info() { log "INFO" "$@"; }
log_warn() { log "WARN" "$@"; }
log_error() { log "ERROR" "$@"; }

get_profile_tools() {
  local profile="$1"
  python3 -c "
import json
with open('${CONFIG_JSON}') as f:
    d = json.load(f)
print(' '.join(d.get('profiles', {}).get('${profile}', [])))
" 2>/dev/null || true
}

# Run a single tool test; return 0 = pass, 1 = fail
run_test() {
  local tool="$1"
  local result="fail"
  case "$tool" in
    lynis)
      if command -v lynis &>/dev/null; then
        lynis --version &>/dev/null && result="pass"
      fi
      ;;
    auditd)
      if command -v auditctl &>/dev/null; then
        auditctl -s &>/dev/null && result="pass"
      elif command -v systemctl &>/dev/null && systemctl is-active auditd &>/dev/null; then
        result="pass"
      fi
      ;;
    aide)
      if command -v aide &>/dev/null; then
        aide --version &>/dev/null && result="pass"
      fi
      ;;
    openscap)
      if command -v oscap &>/dev/null; then
        oscap --version &>/dev/null && result="pass"
      fi
      ;;
    clamav)
      if command -v clamscan &>/dev/null || command -v clamdscan &>/dev/null; then
        (clamscan -V 2>/dev/null || clamdscan --version 2>/dev/null) && result="pass"
      fi
      ;;
    rkhunter)
      if command -v rkhunter &>/dev/null; then
        rkhunter --version &>/dev/null && result="pass"
      fi
      ;;
    chkrootkit)
      if command -v chkrootkit &>/dev/null; then
        chkrootkit -V &>/dev/null && result="pass"
      fi
      ;;
    *)
      log_warn "Unknown tool: $tool (skipping)"
      result="skip"
      ;;
  esac
  echo "$result"
}

main() {
  local profile=""
  local tools_arg=()
  while [[ $# -gt 0 ]]; do
    case "$1" in
      --profile) profile="$2"; shift 2 ;;
      --tool)    tools_arg+=("$2"); shift 2 ;;
      --json-out) JSON_OUT="$2"; shift 2 ;;
      --help|-h)
        echo "Usage: $0 [--profile light|medium|full] [--tool TOOL ...] [--json-out PATH]"
        exit 0
        ;;
      *) log_error "Unknown option: $1"; exit 2 ;;
    esac
  done

  local -a TOOLS
  if [[ -n "$profile" ]]; then
    [[ "$profile" != "light" && "$profile" != "medium" && "$profile" != "full" ]] && { log_error "Invalid profile: $profile"; exit 2; }
    mapfile -t TOOLS < <(get_profile_tools "$profile" | tr ' ' '\n')
  elif [[ ${#tools_arg[@]} -gt 0 ]]; then
    TOOLS=("${tools_arg[@]}")
  else
    # Default: validate all tools that are installed (from config)
    mapfile -t TOOLS < <(python3 -c "
import json
with open('${CONFIG_JSON}') as f:
    d = json.load(f)
for t in d.get('tools', {}):
    print(t)
" 2>/dev/null)
  fi

  [[ ! -f "$CONFIG_JSON" ]] && { log_error "Config not found: $CONFIG_JSON"; exit 2; }

  log_info "Validating NIST CSF 2.0 controls: ${TOOLS[*]}"
  local -a results
  local failed=0
  for tool in "${TOOLS[@]}"; do
    local r
    r=$(run_test "$tool")
    results+=("$tool:$r")
    if [[ "$r" == "pass" ]]; then
      log_info "  $tool: PASS"
    elif [[ "$r" == "skip" ]]; then
      log_warn "  $tool: SKIP"
    else
      log_error "  $tool: FAIL"
      ((failed++)) || true
    fi
  done

  local json_path="${JSON_OUT:-${RESULTS_DIR}/validation_$(date +%Y%m%d_%H%M%S).json}"
  local tmp_results="${RESULTS_DIR}/.validation_tmp_$$"
  printf '%s\n' "${results[@]}" > "$tmp_results"
  python3 -c "
import json
r = []
with open('${tmp_results}') as f:
    for line in f:
        line = line.strip()
        if ':' in line:
            a, b = line.split(':', 1)
            r.append({'tool': a, 'result': b})
with open('${json_path}', 'w') as f:
    json.dump({'results': r, 'failed': ${failed}, 'timestamp': '$(date -Iseconds)'}, f, indent=2)
" 2>/dev/null || true
  rm -f "$tmp_results"
  log_info "Results: ${json_path}"

  [[ $failed -gt 0 ]] && exit 1
  exit 0
}

main "$@"
