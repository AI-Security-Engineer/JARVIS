#!/usr/bin/env bash
# JARVIS: Orchestrator to verify Candescent JARVIS on GoodAI (192.168.1.248, macOS). Uses key-only SSH.
# Runs from RoguePurple (Kali) or personal JARVIS root: clone check, install check, capability check; optionally run one scan.
#
# Usage:
#   ./Automation/test-candescent-jarvis-on-goodai.sh           # verify only
#   ./Automation/test-candescent-jarvis-on-goodai.sh --scan owner/repo   # verify + run scan

set -euo pipefail

SCRIPT_NAME="test-candescent-jarvis-on-goodai"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
JARVIS_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
LOG_DIR="${JARVIS_ROOT}/Shared-Outputs/logs"
ERROR_LOG_DIR="${LOG_DIR}/errors"
mkdir -p "${LOG_DIR}" "${ERROR_LOG_DIR}"
LOG_FILE="${LOG_DIR}/${SCRIPT_NAME}_$(date +%Y%m%d_%H%M%S).log"
ERROR_LOG="${ERROR_LOG_DIR}/${SCRIPT_NAME}_$(date +%Y%m%d_%H%M%S).log"

log() { echo "[$(date '+%Y-%m-%d %H:%M:%S')] $*" | tee -a "${LOG_FILE}"; }
log_error() { echo "[$(date '+%Y-%m-%d %H:%M:%S')] ERROR: $*" | tee -a "${LOG_FILE}" >> "${ERROR_LOG}"; }

cleanup() {
  local code=$?
  if [[ $code -ne 0 ]]; then
    log_error "Script failed with exit code ${code}"
  fi
  exit $code
}
trap cleanup EXIT

# Parse --scan owner/repo
SCAN_REPO=""
while [[ $# -gt 0 ]]; do
  if [[ "$1" == "--scan" && -n "${2:-}" ]]; then
    SCAN_REPO="$2"
    shift 2
  else
    shift
  fi
done

# Resolve GoodAI credentials
CREDS_JSON=""
if command -v python3 >/dev/null 2>&1 && [[ -f "${JARVIS_ROOT}/Automation/goodai_credentials.py" ]]; then
  CREDS_JSON=$(cd "${JARVIS_ROOT}" && source Automation/load-credentials.sh 2>/dev/null; python3 -c "
from Automation.goodai_credentials import get_goodai_credentials
import json
c = get_goodai_credentials()
print(json.dumps(c)) if c else exit(1)
" 2>/dev/null) || true
fi

if [[ -z "${CREDS_JSON}" ]]; then
  log_error "Could not resolve GoodAI credentials. Set GOODAI_SSH_HOST, GOODAI_SSH_USER in jarvis-credentials/credentials.env."
  exit 1
fi

HOST=$(echo "${CREDS_JSON}" | python3 -c "import sys,json; print(json.load(sys.stdin).get('host',''))")
USER=$(echo "${CREDS_JSON}" | python3 -c "import sys,json; print(json.load(sys.stdin).get('user','GoodAI'))")
KEY_PATH=$(echo "${CREDS_JSON}" | python3 -c "import sys,json; print(json.load(sys.stdin).get('key_path',''))")

SSH_OPTS=(-o ConnectTimeout=15 -o BatchMode=yes)
if [[ -n "${KEY_PATH}" ]]; then
  KEY_EXPANDED="${KEY_PATH/#\~/$HOME}"
  [[ -f "${KEY_EXPANDED}" ]] && SSH_OPTS+=(-i "${KEY_EXPANDED}")
fi

FAIL=0

# Step 1: SSH key-only
log "Step 1: Verify SSH key-only to ${USER}@${HOST}..."
if ssh "${SSH_OPTS[@]}" "${USER}@${HOST}" "echo OK" 2>/dev/null | grep -q OK; then
  log "  PASS: SSH key-only auth."
else
  log_error "  FAIL: SSH key-only auth. Run ./Automation/setup-goodai-ssh-key.sh"
  FAIL=1
fi

# Step 2: Clone present
log "Step 2: Check JARVIS clone on GoodAI..."
if ssh "${SSH_OPTS[@]}" "${USER}@${HOST}" "test -d ~/Cursor_Projects/JARVIS/.git" 2>/dev/null; then
  log "  PASS: ~/Cursor_Projects/JARVIS exists with .git."
else
  log_error "  FAIL: Clone not found. Run ./Automation/clone-candescent-jarvis-to-goodai.sh"
  FAIL=1
fi

# Step 3: Capability report (install implies bootstrap)
log "Step 3: Check capability report on GoodAI..."
if ssh "${SSH_OPTS[@]}" "${USER}@${HOST}" "test -f ~/Cursor_Projects/JARVIS/.cursor/capability-report.json" 2>/dev/null; then
  log "  PASS: capability-report.json present."
else
  log_error "  FAIL: Capability report missing. Run ./Automation/run-install-jarvis-on-goodai.sh"
  FAIL=1
fi

# Step 4 (optional): Run scan
if [[ -n "${SCAN_REPO}" ]]; then
  log "Step 4: Run assessment scan: ${SCAN_REPO}..."
  if ssh "${SSH_OPTS[@]}" "${USER}@${HOST}" "cd ~/Cursor_Projects/JARVIS && source Automation/load-credentials.sh && ./Automation/run-assessment-scan.sh ${SCAN_REPO}" 2>&1 | tee -a "${LOG_FILE}"; then
    log "  PASS: Scan completed."
  else
    log_error "  FAIL: Scan failed."
    FAIL=1
  fi
else
  log "Step 4: Skip scan (use --scan owner/repo to run)."
fi

if [[ $FAIL -eq 0 ]]; then
  log "All checks passed."
  exit 0
else
  log_error "One or more checks failed. See ${LOG_FILE} and ${ERROR_LOG}"
  exit 1
fi
