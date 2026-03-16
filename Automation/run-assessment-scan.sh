#!/usr/bin/env bash
# JARVIS Framework - Single entry-point for repository security assessments
#
# Use this script for all repo scans to minimize variance. Do not run
# run-security-scan-pipeline.py directly from ad-hoc commands with short timeouts.
#
# Usage:
#   source Automation/load-credentials.sh
#   ./Automation/run-assessment-scan.sh owner/repo
#   ./Automation/run-assessment-scan.sh owner/repo branch-name
#
# Examples:
#   ./Automation/run-assessment-scan.sh dfh-digital-insight/dbk-cbs2
#   ./Automation/run-assessment-scan.sh dfh-digital-insight/digital-banking epoxy-master-merge-6.7.1
#
# Requirements:
#   - GITHUB_ENTERPRISE_ADMIN_TOKEN or GITHUB_WORK_TOKEN set (source load-credentials.sh)
#   - For clone/collaborators/updates that need full admin: set JARVIS_USE_FULL_ADMIN_TOKEN=1
#     so the pipeline uses GITHUB_ENTERPRISE_ADMIN_FULL_TOKEN from credentials.env.
#   - Python 3, semgrep, trivy, osv-scanner, syft on PATH
#   - No short timeout: run in background or terminal for large repos (pipeline may take 15–30+ min)

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
JARVIS_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
LOG_DIR="${JARVIS_ROOT}/Shared-Outputs/logs"
mkdir -p "${LOG_DIR}"
LOG_FILE="${LOG_DIR}/run-assessment-scan_$(date +%Y%m%d_%H%M%S).log"

log() { echo "[$(date '+%Y-%m-%d %H:%M:%S')] $*" | tee -a "${LOG_FILE}"; }

# ---------------------------------------------------------------------------
# Parse arguments
# ---------------------------------------------------------------------------
if [[ $# -lt 1 ]]; then
  echo "Usage: $0 owner/repo [branch]"
  echo ""
  echo "  owner/repo   GitHub repository (e.g. dfh-digital-insight/dbk-cbs2)"
  echo "  branch       Optional branch to scan (default: repo default branch)"
  echo ""
  echo "Always use this script for assessments. Do not run the pipeline with short timeouts."
  exit 1
fi

REPO="$1"
BRANCH="${2:-}"

# Validate repo format
if [[ ! "$REPO" =~ ^[^/]+/[^/]+$ ]]; then
  echo "Error: REPO must be owner/repo (e.g. dfh-digital-insight/dbk-cbs2)"
  exit 1
fi

# ---------------------------------------------------------------------------
# Credentials
# ---------------------------------------------------------------------------
if [[ -f "${JARVIS_ROOT}/Automation/load-credentials.sh" ]]; then
  source "${JARVIS_ROOT}/Automation/load-credentials.sh"
fi

if [[ -z "${GITHUB_ENTERPRISE_ADMIN_TOKEN:-}${GITHUB_WORK_TOKEN:-}${GITHUB_ENTERPRISE_ADMIN_FULL_TOKEN:-}${GITHUB_TOKEN:-}" ]]; then
  echo "Error: No GitHub token. Run: source Automation/load-credentials.sh"
  exit 1
fi

# ---------------------------------------------------------------------------
# Run pipeline (no short timeout; script runs to completion)
# ---------------------------------------------------------------------------
cd "${JARVIS_ROOT}"

log "Starting assessment scan: REPO=${REPO} BRANCH=${BRANCH:-<default>}"

ARGS=(--repo "$REPO" --project-folder --extended --correlate --age-tracker --category protect/repo-audit)
if [[ -n "${BRANCH}" ]]; then
  ARGS+=(--branch "$BRANCH")
  log "Branch specified: ${BRANCH}"
fi

log "Command: python3 Automation/run-security-scan-pipeline.py ${ARGS[*]}"
# Capture stderr to log so clone/scan errors (e.g. "Clone failed: ...") are visible in the log
if python3 Automation/run-security-scan-pipeline.py "${ARGS[@]}" 2>> "${LOG_FILE}"; then
  log "Scan completed successfully"
  exit 0
else
  log "Scan exited with error (see log above)"
  exit 1
fi
