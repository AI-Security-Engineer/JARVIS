#!/usr/bin/env bash
# JARVIS: Run run-assessment-scan.sh on GoodAI (192.168.1.248, macOS) via SSH. Key-only auth.
# Prereq: Candescent JARVIS installed on GoodAI; credentials.env and gh auth configured.
# Run from RoguePurple (Kali) or any host with GoodAI SSH key.
#
# Usage: ./Automation/run-assessment-scan-on-goodai.sh owner/repo [branch]
# Example: ./Automation/run-assessment-scan-on-goodai.sh IT-Infrastructure-and-InfoSec/some-repo

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
JARVIS_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
LOG_DIR="${JARVIS_ROOT}/Shared-Outputs/logs"
mkdir -p "${LOG_DIR}"

if [[ $# -lt 1 ]]; then
  echo "Usage: $0 owner/repo [branch]"
  echo "Example: $0 IT-Infrastructure-and-InfoSec/JARVIS"
  exit 1
fi

REPO="$1"
BRANCH="${2:-}"
if [[ ! "$REPO" =~ ^[^/]+/[^/]+$ ]]; then
  echo "Error: REPO must be owner/repo"
  exit 1
fi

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
  echo "ERROR: Could not resolve GoodAI credentials."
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

LOG_FILE="${LOG_DIR}/run-assessment-scan-on-goodai_$(date +%Y%m%d_%H%M%S).log"
echo "[$(date '+%Y-%m-%d %H:%M:%S')] Running assessment scan on GoodAI: REPO=${REPO} BRANCH=${BRANCH}" | tee "${LOG_FILE}"

REMOTE_CMD="cd ~/Cursor_Projects/JARVIS && source Automation/load-credentials.sh && ./Automation/run-assessment-scan.sh ${REPO} ${BRANCH}"
if ! ssh "${SSH_OPTS[@]}" "${USER}@${HOST}" "${REMOTE_CMD}" 2>&1 | tee -a "${LOG_FILE}"; then
  echo "Scan failed. Check log: ${LOG_FILE}"
  exit 1
fi

echo "Scan completed. Artifacts on GoodAI: ~/Cursor_Projects/Projects/protect/repo-audit/"
exit 0
