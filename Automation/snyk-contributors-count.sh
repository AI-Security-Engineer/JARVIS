#!/usr/bin/env bash
# Run Snyk SCM Contributors Count for GitHub (estimate developers who might need Snyk).
# Requires: Node 22+ and snyk-scm-contributors-count installed (npm i -g snyk-scm-contributors-count)
#            Or run via npx: npx snyk-scm-contributors-count ...
#
# Usage (Option 1 – credentials.env, recommended):
#   In jarvis-credentials/credentials.env set: GITHUB_TOKEN=ghp_... or GITHUB_WORK_TOKEN=ghp_...
#   Optional: SNYK_CONTRIBUTORS_ORGS=org1,org2   SNYK_EXCLUSION_FILE=/path/to/exclude.txt
#   ./Automation/snyk-contributors-count.sh
#
# Usage (Option 2 – export in shell):
#   export GITHUB_TOKEN=ghp_...
#   export SNYK_CONTRIBUTORS_ORGS=org1,org2   # optional
#   ./Automation/snyk-contributors-count.sh
#
# Output: contributor count (and JSON if --json passed). Use count as estimate for Snyk licensing.
# See: Documentation/SNYK-SCM-CONTRIBUTORS-COUNT-INSTALL-GUIDE.md

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
JARVIS_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
CREDS="${JARVIS_ROOT}/jarvis-credentials/credentials.env"

# Load credentials.env when present (Option 1: single source for token and optional SNYK_* vars)
if [[ -f "$CREDS" ]]; then
  set +u
  source "$CREDS" 2>/dev/null || true
  set -u
fi

# Token: prefer GITHUB_TOKEN, then GITHUB_WORK_TOKEN (from credentials.env or env)
if [[ -z "${GITHUB_TOKEN:-}" ]] && [[ -n "${GITHUB_WORK_TOKEN:-}" ]]; then
  export GITHUB_TOKEN="$GITHUB_WORK_TOKEN"
fi

if [[ -z "${GITHUB_TOKEN:-}" ]]; then
  echo "ERROR: GITHUB_TOKEN not set. Set GITHUB_TOKEN or GITHUB_WORK_TOKEN in jarvis-credentials/credentials.env, or export GITHUB_TOKEN." >&2
  echo "Option 1: In jarvis-credentials/credentials.env add: GITHUB_WORK_TOKEN=ghp_..." >&2
  exit 1
fi

# Orgs (comma-separated). Optional; if unset, tool may use all orgs the token can access
ORGS_ARG=()
if [[ -n "${SNYK_CONTRIBUTORS_ORGS:-}" ]]; then
  ORGS_ARG=(--orgs "$SNYK_CONTRIBUTORS_ORGS")
fi

# Optional: exclusion file (emails to exclude from count)
EXCLUDE_ARG=()
if [[ -n "${SNYK_EXCLUSION_FILE:-}" ]] && [[ -f "${SNYK_EXCLUSION_FILE:-}" ]]; then
  EXCLUDE_ARG=(--exclusionFilePath "$SNYK_EXCLUSION_FILE")
fi

# JSON output for reporting
JSON_ARG=()
if [[ "${1:-}" == "--json" ]]; then
  JSON_ARG=(--json)
fi

# Snyk guidance: --skipSnykMonitoredRepos = use SCM repos only (no Snyk token required)
SKIP_SNYK_FLAG=(--skipSnykMonitoredRepos)

# Run: prefer global install, else npx
RUNNER=""
if command -v snyk-scm-contributors-count &>/dev/null; then
  RUNNER="snyk-scm-contributors-count"
elif command -v npx &>/dev/null; then
  RUNNER="npx snyk-scm-contributors-count"
else
  echo "ERROR: snyk-scm-contributors-count not found. Install with: npm i -g snyk-scm-contributors-count" >&2
  echo "Requires Node 22+. See: Documentation/SNYK-SCM-CONTRIBUTORS-COUNT-INSTALL-GUIDE.md" >&2
  exit 1
fi

echo "Running: $RUNNER github --token *** ${ORGS_ARG[*]} ${SKIP_SNYK_FLAG[*]} ${JSON_ARG[*]}" >&2
$RUNNER github --token "$GITHUB_TOKEN" "${ORGS_ARG[@]}" "${SKIP_SNYK_FLAG[@]}" "${EXCLUDE_ARG[@]}" "${JSON_ARG[@]}"
