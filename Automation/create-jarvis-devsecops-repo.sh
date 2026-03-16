#!/usr/bin/env bash
# Create IT-Infrastructure-and-InfoSec/JARVIS-DevSecOps using work account (aj518745_DFH).
# JARVIS Framework: credentials from jarvis-credentials/credentials.env via load-credentials.sh only (Rule 11, single source of truth).
# Uses GITHUB_WORK_TOKEN (least-privilege; no Enterprise Admin). No secrets logged (Rule 11).
# Usage: from JARVIS root, run: source Automation/load-credentials.sh && bash Automation/create-jarvis-devsecops-repo.sh

set -euo pipefail

JARVIS_ROOT="${JARVIS_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"
cd "$JARVIS_ROOT"

# Load credentials per JARVIS: single source jarvis-credentials/credentials.env via load-credentials.sh
if [[ -f "$JARVIS_ROOT/Automation/load-credentials.sh" ]]; then
  # shellcheck source=load-credentials.sh
  source "$JARVIS_ROOT/Automation/load-credentials.sh"
fi

if [[ -z "${GITHUB_WORK_TOKEN:-}" ]]; then
  echo "GITHUB_WORK_TOKEN is not set. Add it to jarvis-credentials/credentials.env (work account / aj518745_DFH) and run: source Automation/load-credentials.sh && bash $0" >&2
  echo "Alternatively, log in with: gh auth login --hostname github.com --hostname-alias github-work --web" >&2
  exit 1
fi

ORG="${GITHUB_JARVIS_ORG:-IT-Infrastructure-and-InfoSec}"
REPO_NAME="JARVIS-DevSecOps"
DESCRIPTION="JARVIS Framework — DevSecOps and application security automation for Cursor and Claude Code. Multi-OS (macOS, Windows, Linux, Docker), Rule 08 tools, MCP, NIST CSF 2.0 / FFIEC."
# Use GitHub Enterprise API URL if set (same as scanning/repo scripts: list_github_organizations.py, assess-github-repo.py)
API_BASE="${GITHUB_API_URL:-https://api.github.com}"
API_BASE="${API_BASE%/}"
if [[ -n "${GITHUB_API_URL:-}" && "$API_BASE" != *"/api/v3"* ]]; then
  API_BASE="${API_BASE}/api/v3"
fi

echo "Creating repo $ORG/$REPO_NAME using work account (GITHUB_WORK_TOKEN)..."
echo "API: $API_BASE"

resp=$(curl -s -w "\n%{http_code}" -X POST \
  -H "Authorization: Bearer ${GITHUB_WORK_TOKEN}" \
  -H "Accept: application/vnd.github.v3+json" \
  "$API_BASE/orgs/${ORG}/repos" \
  -d "{\"name\":\"${REPO_NAME}\",\"description\":\"${DESCRIPTION}\",\"private\":false}")

http_code=$(echo "$resp" | tail -n1)
body=$(echo "$resp" | sed '$d')

if [[ "$http_code" == "201" ]]; then
  clone_url=$(echo "$body" | python3 -c "import sys,json; print(json.load(sys.stdin).get('clone_url',''))")
  echo "Created: $clone_url"
  echo "Next: push your export to it (e.g. export then git clone in staging, add remote origin, push)."
  exit 0
fi

if [[ "$http_code" == "404" ]]; then
  echo "Org $ORG not found or token has no access." >&2
  echo "  - GitHub Enterprise: set GITHUB_API_URL in jarvis-credentials/credentials.env to your GHE API base (e.g. https://github.yourcompany.com or https://github.yourcompany.com/api/v3), then: source Automation/load-credentials.sh && bash $0" >&2
  echo "  - Ensure GITHUB_WORK_TOKEN is for a user with create-repo permission in the org." >&2
fi
if [[ "$http_code" == "422" ]]; then
  echo "Repo may already exist or name invalid. Response: $body" >&2
fi
echo "HTTP $http_code" >&2
echo "$body" >&2
exit 1
