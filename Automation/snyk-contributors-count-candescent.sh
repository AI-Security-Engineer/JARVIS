#!/usr/bin/env bash
# Run Snyk SCM Contributors Count across GitHub orgs from the GitHub Repo Audit.
# Org list: data/github_audit_evidence.json (organization_list). Uses JARVIS credentials.
#
# Usage:
#   ./Automation/snyk-contributors-count-candescent.sh [--json]
#   ./Automation/snyk-contributors-count-candescent.sh [--fetch-all-orgs] [--json]  # fetch all orgs token can access (no audit org list)
#
# Token (JARVIS Framework – single source jarvis-credentials/credentials.env):
#   GitHub Enterprise audit (26 orgs on GHE): set GITHUB_API_URL and GITHUB_ENTERPRISE_ADMIN_TOKEN.
#     Script uses GITHUB_ENTERPRISE_ADMIN_TOKEN only (framework token for enterprise/admin, read-only all repos).
#   GitHub.com: set GITHUB_WORK_TOKEN or GITHUB_ENTERPRISE_ADMIN_TOKEN; do NOT set GITHUB_API_URL.
#
# Output: contributor count (last 90 days). Use for Snyk licensing/sizing.
# Snyk GHE example: https://github.com/snyk-tech-services/snyk-scm-contributors-count/blob/main/docs/github-enterprise-example.md
# See: Documentation/SNYK-SCM-CONTRIBUTORS-COUNT-INSTALL-GUIDE.md

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
JARVIS_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
CREDS="${JARVIS_ROOT}/jarvis-credentials/credentials.env"
AUDIT_EVIDENCE="${JARVIS_ROOT}/data/github_audit_evidence.json"

# Org list from GitHub Repo Audit results (data/github_audit_evidence.json); fallback to same 26-org list if file/jq missing
if [[ -f "$AUDIT_EVIDENCE" ]] && command -v jq &>/dev/null; then
  CANDESCENT_ORGS="$(jq -r '.organization_list | join(",")' "$AUDIT_EVIDENCE" 2>/dev/null || true)"
fi
if [[ -z "${CANDESCENT_ORGS:-}" ]]; then
  CANDESCENT_ORGS='candescent-mulesoft,dfh-corp-it,dfh-digital-insight,dfh-swt-banking-DRYRUN,dfh-swt-sre-DRYRUN,dfh-it-cio,dfh-swt-ett,dfh-swt-appsec,dfh-swt-sit,dfh-swt-banking-CLEAN-DRYRUN,dfh-swt-banking-CLEAN-RUN,dfh-swt-sre-dryrun2,dfh-swt-sre-dryrun3,dfh-swt-banking,dfh-swt-sre,dfh-ciso2,dfh-candescent-ui,dfh-swt-banking-misc,IT-Infrastructure-and-InfoSec,dfh-sre,dfh-ps-banking,dfh-ps-automation,dfh-admin-experience,dfh-sales-onboarding,dfh-itce,dfh-itai'
fi

# Load credentials
if [[ -f "$CREDS" ]]; then
  set +u
  source "$CREDS" 2>/dev/null || true
  set -u
fi

# Parse args: --json and/or --fetch-all-orgs (Snyk: --fetchAllOrgs = all orgs token can access)
JSON_ARG=()
FETCH_ALL_ORGS=false
for arg in "$@"; do
  [[ "$arg" == "--json" ]] && JSON_ARG=(--json)
  [[ "$arg" == "--fetch-all-orgs" ]] && FETCH_ALL_ORGS=true
done

# Snyk guidance: --skipSnykMonitoredRepos = use SCM repos only (no Snyk token required); may fix 0 results. Debug: DEBUG=snyk* ./script
SKIP_SNYK_FLAG=(--skipSnykMonitoredRepos)
# When --fetch-all-orgs: pass --fetchAllOrgs to tool, do NOT pass --orgs (per Snyk GHE example)
ORGS_ARG=()
if [[ "$FETCH_ALL_ORGS" != true ]]; then
  ORGS_ARG=(--orgs "$CANDESCENT_ORGS")
fi
FETCH_ALL_FLAG=()
[[ "$FETCH_ALL_ORGS" == true ]] && FETCH_ALL_FLAG=(--fetchAllOrgs)

# Resolve runner
RUNNER=""
if command -v snyk-scm-contributors-count &>/dev/null; then
  RUNNER="snyk-scm-contributors-count"
elif command -v npx &>/dev/null; then
  RUNNER="npx snyk-scm-contributors-count"
else
  echo "ERROR: snyk-scm-contributors-count not found. Install: npm i -g snyk-scm-contributors-count" >&2
  exit 1
fi

# GitHub Enterprise: if GITHUB_API_URL or SNYK_GHE_URL is set, use github-enterprise
GHE_URL="${GITHUB_API_URL:-${SNYK_GHE_URL:-}}"
# Normalize: ensure trailing slash for snyk tool; strip /api/v3 if present
if [[ -n "$GHE_URL" ]]; then
  GHE_URL="${GHE_URL%/api/v3}"
  GHE_URL="${GHE_URL%/}"
  GHE_URL="${GHE_URL}/"
fi

if [[ -n "$GHE_URL" ]] && [[ -n "${GITHUB_ENTERPRISE_ADMIN_TOKEN:-}" ]]; then
  echo "Running: $RUNNER github-enterprise --url $GHE_URL --token *** ${ORGS_ARG[0]:+--orgs <audit> }${FETCH_ALL_FLAG[*]} ${SKIP_SNYK_FLAG[*]} ${JSON_ARG[*]}" >&2
  "$RUNNER" github-enterprise --url "$GHE_URL" --token "$GITHUB_ENTERPRISE_ADMIN_TOKEN" "${ORGS_ARG[@]}" "${FETCH_ALL_FLAG[@]}" "${SKIP_SNYK_FLAG[@]}" "${JSON_ARG[@]}"
else
  # GitHub (github.com): prefer work token, then enterprise token
  TOKEN="${GITHUB_WORK_TOKEN:-${GITHUB_ENTERPRISE_ADMIN_TOKEN:-$GITHUB_TOKEN}}"
  if [[ -z "${TOKEN:-}" ]]; then
    echo "ERROR: No GitHub token. Set GITHUB_WORK_TOKEN or GITHUB_ENTERPRISE_ADMIN_TOKEN in jarvis-credentials/credentials.env" >&2
    echo "For GitHub Enterprise Server (self-hosted), set GITHUB_API_URL. For github.com, leave it unset." >&2
    exit 1
  fi
  echo "Running: $RUNNER github --token *** ${ORGS_ARG[0]:+--orgs <audit> }${FETCH_ALL_FLAG[*]} ${SKIP_SNYK_FLAG[*]} ${JSON_ARG[*]}" >&2
  "$RUNNER" github --token "$TOKEN" "${ORGS_ARG[@]}" "${FETCH_ALL_FLAG[@]}" "${SKIP_SNYK_FLAG[@]}" "${JSON_ARG[@]}"
fi
