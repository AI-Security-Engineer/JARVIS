#!/usr/bin/env bash
# JARVIS: Clone Candescent JARVIS (IT-Infrastructure-and-InfoSec/JARVIS) to GoodAI (macOS) via SSH.
# Uses key-only auth (ssh GoodAI@192.168.1.248). Run from RoguePurple (192.168.1.250, Kali) or personal JARVIS root.
#
# Usage:
#   ./Automation/clone-candescent-jarvis-to-goodai.sh [clone_url]
#   Or: CANDESCENT_JARVIS_CLONE_URL=https://github.com/IT-Infrastructure-and-InfoSec/JARVIS.git ./Automation/clone-candescent-jarvis-to-goodai.sh
#
# Prereq: ./Automation/setup-goodai-ssh-key.sh succeeds (SSH key-only auth to GoodAI).

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
JARVIS_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
LOG_DIR="${JARVIS_ROOT}/Shared-Outputs/logs"
mkdir -p "${LOG_DIR}"
LOG_FILE="${LOG_DIR}/clone-candescent-jarvis-to-goodai_$(date +%Y%m%d_%H%M%S).log"

log() { echo "[$(date '+%Y-%m-%d %H:%M:%S')] $*" | tee -a "${LOG_FILE}"; }

# Resolve GoodAI credentials (host, user, key_path)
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
  log "ERROR: Could not resolve GoodAI credentials. Run from JARVIS root and ensure jarvis-credentials/credentials.env has GOODAI_SSH_HOST and GOODAI_SSH_USER."
  exit 1
fi

HOST=$(echo "${CREDS_JSON}" | python3 -c "import sys,json; print(json.load(sys.stdin).get('host',''))")
USER=$(echo "${CREDS_JSON}" | python3 -c "import sys,json; print(json.load(sys.stdin).get('user','GoodAI'))")
KEY_PATH=$(echo "${CREDS_JSON}" | python3 -c "import sys,json; print(json.load(sys.stdin).get('key_path',''))")

if [[ -z "${HOST}" ]]; then
  log "ERROR: GoodAI host is empty."
  exit 1
fi

CLONE_URL="${1:-${CANDESCENT_JARVIS_CLONE_URL:-https://github.com/IT-Infrastructure-and-InfoSec/JARVIS.git}}"
TARGET_DIR="~/Cursor_Projects/JARVIS"

log "Resolved GoodAI: ${USER}@${HOST}"
log "Clone URL: ${CLONE_URL}"
log "Target on GoodAI: ${TARGET_DIR}"

SSH_OPTS=(-o ConnectTimeout=15 -o BatchMode=yes -o StrictHostKeyChecking=accept-new)
if [[ -n "${KEY_PATH}" ]]; then
  KEY_EXPANDED="${KEY_PATH/#\~/$HOME}"
  if [[ -f "${KEY_EXPANDED}" ]]; then
    SSH_OPTS+=(-i "${KEY_EXPANDED}")
  fi
fi

# Step 1: Verify SSH
if ! ssh "${SSH_OPTS[@]}" "${USER}@${HOST}" "echo OK" 2>/dev/null | grep -q OK; then
  log "ERROR: SSH key-only auth failed. Run ./Automation/setup-goodai-ssh-key.sh first."
  exit 1
fi
log "SSH key-only auth OK."

# Step 2: Create directory and clone (if not already present)
# Prefer gh repo clone on GoodAI if default URL (uses existing gh auth on Mac)
CLONE_REPO="IT-Infrastructure-and-InfoSec/JARVIS"
if [[ "${CLONE_URL}" == *"github.com/IT-Infrastructure-and-InfoSec/JARVIS"* ]]; then
  REMOTE_CMD="mkdir -p ~/Cursor_Projects && (test -d ~/Cursor_Projects/JARVIS/.git && echo 'JARVIS already cloned' || (cd ~/Cursor_Projects && (command -v gh >/dev/null 2>&1 && gh repo clone ${CLONE_REPO} JARVIS 2>/dev/null) || (git clone '${CLONE_URL}' JARVIS)))"
else
  REMOTE_CMD="mkdir -p ~/Cursor_Projects && (test -d ~/Cursor_Projects/JARVIS/.git && echo 'JARVIS already cloned' || (cd ~/Cursor_Projects && git clone '${CLONE_URL}' JARVIS))"
fi
if ! ssh "${SSH_OPTS[@]}" "${USER}@${HOST}" "${REMOTE_CMD}" 2>&1 | tee -a "${LOG_FILE}"; then
  log "ERROR: Clone failed. On GoodAI, GitHub auth may be required: run 'gh auth login' (or gh auth login --hostname github-work) then re-run this script, or clone manually: ssh ${USER}@${HOST} and run: mkdir -p ~/Cursor_Projects && gh repo clone ${CLONE_REPO} ~/Cursor_Projects/JARVIS"
  exit 1
fi
log "Clone step completed."

# Step 3: Optional Candescent audit on GoodAI (report path printed)
log "Running Candescent personal-content audit on cloned repo..."
AUDIT_OUT=$(ssh "${SSH_OPTS[@]}" "${USER}@${HOST}" "cd ~/Cursor_Projects/JARVIS && python3 Automation/audit_candescent_repos_for_personal_content.py . --repo-name IT-Infrastructure-and-InfoSec/JARVIS 2>&1" || true)
echo "${AUDIT_OUT}" | tee -a "${LOG_FILE}"
if echo "${AUDIT_OUT}" | grep -q "finding"; then
  log "WARN: Candescent audit reported findings. Check Shared-Outputs/audits/ on GoodAI or run audit from Kali with repo path."
else
  log "Candescent audit completed (no findings or audit script not present)."
fi

log "Done. JARVIS on GoodAI: ${USER}@${HOST}:${TARGET_DIR}"
exit 0
