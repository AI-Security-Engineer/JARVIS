#!/usr/bin/env bash
# JARVIS: Create IT-Infrastructure-and-InfoSec/JARVIS in Candescent org (internal = all org members can clone).
# JARVIS Framework: credentials from jarvis-credentials/credentials.env via load-credentials.sh only (Rule 11).
# Uses GITHUB_WORK_TOKEN (single source of truth). No secrets logged (Rule 11).
#
# Usage: from JARVIS root, run: source Automation/load-credentials.sh && ./Automation/create_candescent_jarvis_repo.sh
#   Or: ./Automation/create_candescent_jarvis_repo.sh   (script will source load-credentials.sh when present)
#
# Actions:
#   1. Create repo IT-Infrastructure-and-InfoSec/JARVIS if it does not exist (visibility: internal).
#   2. If repo exists and was private, optionally set visibility to internal (re-run with VISIBILITY=internal).
#
# Override: VISIBILITY=private ./Automation/create_candescent_jarvis_repo.sh   # if org does not support internal

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
JARVIS_ROOT="${JARVIS_ROOT:-$(cd "$SCRIPT_DIR/.." && pwd)}"

# Load credentials per JARVIS: single source jarvis-credentials/credentials.env via load-credentials.sh
if [[ -f "$JARVIS_ROOT/Automation/load-credentials.sh" ]]; then
  # shellcheck source=load-credentials.sh
  source "$JARVIS_ROOT/Automation/load-credentials.sh"
fi

if [[ -z "${GITHUB_WORK_TOKEN:-}" ]]; then
  echo "GITHUB_WORK_TOKEN is not set. Add it to jarvis-credentials/credentials.env and run: source Automation/load-credentials.sh && $0" >&2
  exit 1
fi

ORG="${GITHUB_JARVIS_ORG:-IT-Infrastructure-and-InfoSec}"
REPO="JARVIS"
FULL_REPO="${ORG}/${REPO}"
DESCRIPTION="JARVIS Framework - security assessment and compliance automation"

# API base (same pattern as create-jarvis-devsecops-repo.sh, run-assessment-scan)
API_BASE="${GITHUB_API_URL:-https://api.github.com}"
API_BASE="${API_BASE%/}"
if [[ -n "${GITHUB_API_URL:-}" && "$API_BASE" != *"/api/v3"* ]]; then
  API_BASE="${API_BASE}/api/v3"
fi

VISIBILITY="${VISIBILITY:-internal}"

echo "[$(date '+%Y-%m-%d %H:%M:%S')] Create Candescent JARVIS repo (visibility: $VISIBILITY)."

# Check if repo exists
http_check=$(curl -s -o /dev/null -w "%{http_code}" \
  -H "Authorization: Bearer ${GITHUB_WORK_TOKEN}" \
  -H "Accept: application/vnd.github.v3+json" \
  "$API_BASE/repos/${FULL_REPO}")

if [[ "$http_check" == "404" ]]; then
  echo "Creating $FULL_REPO ($VISIBILITY)..."
  if [[ "$VISIBILITY" == "internal" ]]; then
    payload="{\"name\":\"${REPO}\",\"description\":\"${DESCRIPTION}\",\"visibility\":\"internal\"}"
  else
    payload="{\"name\":\"${REPO}\",\"description\":\"${DESCRIPTION}\",\"private\":true}"
  fi
  resp=$(curl -s -w "\n%{http_code}" -X POST \
    -H "Authorization: Bearer ${GITHUB_WORK_TOKEN}" \
    -H "Accept: application/vnd.github.v3+json" \
    -H "Content-Type: application/json" \
    -d "$payload" \
    "$API_BASE/orgs/${ORG}/repos")
  http_code=$(echo "$resp" | tail -n1)
  body=$(echo "$resp" | sed '$d')
  if [[ "$http_code" == "201" ]]; then
    echo "  Created $FULL_REPO ($VISIBILITY)"
  else
    if [[ "$http_code" == "422" ]] && echo "$body" | grep -q "internal"; then
      echo "  Internal visibility not supported by org. Re-run with: VISIBILITY=private $0" >&2
    else
      echo "  Create failed HTTP $http_code: $body" >&2
    fi
    exit 1
  fi
else
  if [[ "$http_check" != "200" ]]; then
    echo "Unexpected response $http_check checking repo. Token may lack access to $FULL_REPO." >&2
    exit 1
  fi
  echo "Repo $FULL_REPO already exists."
  if [[ "$VISIBILITY" == "internal" ]]; then
    current_vis=$(curl -s -H "Authorization: Bearer ${GITHUB_WORK_TOKEN}" -H "Accept: application/vnd.github.v3+json" \
      "$API_BASE/repos/${FULL_REPO}" | python3 -c "import sys,json; print(json.load(sys.stdin).get('visibility','unknown'))" 2>/dev/null || echo "unknown")
    if [[ "$current_vis" != "internal" ]]; then
      echo "Setting visibility to internal (was: $current_vis)..."
      patch_resp=$(curl -s -w "\n%{http_code}" -X PATCH \
        -H "Authorization: Bearer ${GITHUB_WORK_TOKEN}" \
        -H "Accept: application/vnd.github.v3+json" \
        -H "Content-Type: application/json" \
        -d '{"visibility":"internal"}' \
        "$API_BASE/repos/${FULL_REPO}")
      patch_code=$(echo "$patch_resp" | tail -n1)
      if [[ "$patch_code" == "200" ]]; then
        echo "  Visibility set to internal."
      else
        echo "  Could not set internal (org may not support it). HTTP $patch_code" >&2
      fi
    fi
  fi
fi

echo "Done. Next: export and push framework content (e.g. WORK_CLONE_DIR=... ./Automation/sync_jarvis_to_candescent.sh)."
