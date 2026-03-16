#!/usr/bin/env bash
# JARVIS: Run install-jarvis-macos.sh on GoodAI (192.168.1.248, macOS) via SSH. Key-only auth.
# Prereq: Candescent JARVIS already cloned on GoodAI at ~/Cursor_Projects/JARVIS (use clone-candescent-jarvis-to-goodai.sh).
# Run from RoguePurple (Kali) or any host with GoodAI SSH key.
#
# Usage: ./Automation/run-install-jarvis-on-goodai.sh

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
JARVIS_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
LOG_DIR="${JARVIS_ROOT}/Shared-Outputs/logs"
mkdir -p "${LOG_DIR}"
LOG_FILE="${LOG_DIR}/run-install-jarvis-on-goodai_$(date +%Y%m%d_%H%M%S).log"

log() { echo "[$(date '+%Y-%m-%d %H:%M:%S')] $*" | tee -a "${LOG_FILE}"; }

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
  log "ERROR: Could not resolve GoodAI credentials."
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

log "Running install-jarvis-macos.sh on ${USER}@${HOST}..."
if ! ssh "${SSH_OPTS[@]}" "${USER}@${HOST}" "cd ~/Cursor_Projects/JARVIS && ./Automation/install-jarvis-macos.sh" 2>&1 | tee -a "${LOG_FILE}"; then
  log "ERROR: Install failed."
  exit 1
fi

log "Running tool bootstrap and capability discovery on GoodAI..."
ssh "${SSH_OPTS[@]}" "${USER}@${HOST}" "cd ~/Cursor_Projects/JARVIS && python3 Automation/jarvis-tool-bootstrap.py --regen --quiet && python3 Automation/capability-discovery.py --format json --output .cursor/capability-report.json" 2>&1 | tee -a "${LOG_FILE}"

log "Done. Check capability report on GoodAI: ~/Cursor_Projects/JARVIS/.cursor/capability-report.json"
exit 0
