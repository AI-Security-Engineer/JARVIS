#!/usr/bin/env bash
# Run security scan pipeline for the "last 10" repos (digital-banking first with branch, then rest).
# Prerequisite: remove clone for branch-specific repos so fresh clone uses correct branch:
#   rm -rf ~/Cursor_Projects/Projects/DFH-digital-banking-Security-Assessment/security-scan-repos/dfh-digital-insight-digital-banking/repo
#   rm -rf ~/Cursor_Projects/Projects/DFH-dbk-ts-pipeline-batch-importer-Security-Assessment/security-scan-repos/dfh-digital-insight-dbk-ts-pipeline-batch-importer/repo
# Usage: source jarvis-credentials/credentials.env  # or load-credentials.sh
#        bash Automation/run_last_10_repos_scans.sh

set -euo pipefail
JARVIS_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$JARVIS_ROOT"
export PATH="$HOME/.local/bin:$HOME/bin:$PATH"
[ -f jarvis-credentials/credentials.env ] && set -a && . jarvis-credentials/credentials.env && set +a

run_one() {
  local repo="$1"
  local branch="${2:-}"
  echo "=== Scanning $repo ${branch:+ (branch: $branch)} ==="
  if python3 Automation/run-security-scan-pipeline.py --repo "$repo" ${branch:+--branch "$branch"} --project-folder; then
    echo "  OK: $repo"
  else
    echo "  FAILED: $repo"
    return 1
  fi
}

# 1. digital-banking (branch) - ensure clone dir removed first so branch is used
# 2-10
run_one "dfh-digital-insight/digital-banking" "epoxy-master-merge-6.7.1" || true
run_one "dfh-digital-insight/dbk-niis-c-jha-symitar-symxchange" || true
run_one "dfh-digital-insight/dbk-ts-pipeline-batch-importer" "release/1.1.11.1" || true
run_one "dfh-digital-insight/dbk-account-preferences-deploy-resources-nonprod" || true
run_one "dfh-digital-insight/dbk-cbs2" || true
run_one "dfh-digital-insight/dbk-mm-instant-payments" || true
run_one "dfh-digital-insight/dbk-psa-application-automatedsavings" || true
run_one "dfh-digital-insight/dbk-sie-authentications" || true
run_one "dfh-digital-insight/Instant-Payments" || true
run_one "ncr/dbk-mnv-mosaic" || true

echo "Done. Check project deliverables in ~/Cursor_Projects/Projects/*-Security-Assessment/deliverables/"
