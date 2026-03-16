#!/usr/bin/env bash
# JARVIS: Export framework and apply to Candescent work clone (IT-Infrastructure-and-InfoSec/JARVIS).
# Run from JARVIS root. Pushing to remote is manual (Tier 1) or set PUSH=1 to attempt push.
#
# Prereqs:
#   - GITHUB_WORK_TOKEN (or GITHUB_ENTERPRISE_ADMIN_TOKEN) in jarvis-credentials/credentials.env
#   - Optional: WORK_CLONE_DIR = path to existing clone of IT-Infrastructure-and-InfoSec/JARVIS
#
# Steps:
#   1. Export JARVIS to staging (no credentials/personal content).
#   2. If WORK_CLONE_DIR set: rsync export into clone, git add/commit, print push command.
#   3. If PUSH=1 and WORK_CLONE_DIR set: run git push work (or work remote name).
#
# Usage:
#   ./Automation/sync_jarvis_to_candescent.sh
#   WORK_CLONE_DIR=~/clones/JARVIS-work ./Automation/sync_jarvis_to_candescent.sh
#   WORK_CLONE_DIR=~/clones/JARVIS-work PUSH=1 ./Automation/sync_jarvis_to_candescent.sh

set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
JARVIS_ROOT="$(dirname "$SCRIPT_DIR")"
WORK_REMOTE="${WORK_REMOTE:-work}"
export_path=""
staging_dir=""

cleanup() {
  if [[ -n "${staging_dir:-}" && -d "$staging_dir" && "$staging_dir" == *"JARVIS-export-"* ]]; then
    : # keep staging for inspection; user can delete
  fi
}
trap cleanup EXIT

echo "[$(date '+%Y-%m-%d %H:%M:%S')] Sync JARVIS to Candescent (export → work clone)"

# Step 1: Export
export_path="$JARVIS_ROOT/../JARVIS-export-$(date +%Y%m%d)"
staging_dir="$export_path"
echo "Step 1: Exporting to $export_path ..."
python3 "$SCRIPT_DIR/export_jarvis_for_github.py" --output "$export_path" || { echo "Export failed."; exit 1; }
echo "  Done. Staging: $export_path"

# Step 2: Apply to work clone if WORK_CLONE_DIR set
WORK_CLONE_DIR="${WORK_CLONE_DIR:-}"
if [[ -z "$WORK_CLONE_DIR" ]]; then
  echo "Step 2: Skipped (WORK_CLONE_DIR not set). To apply export to a work clone:"
  echo "  WORK_CLONE_DIR=/path/to/IT-Infrastructure-and-InfoSec-JARVIS-clone $0"
  echo "Then push: cd \$WORK_CLONE_DIR && git push $WORK_REMOTE main"
  exit 0
fi

if [[ ! -d "$WORK_CLONE_DIR" ]]; then
  echo "ERROR: WORK_CLONE_DIR is not a directory: $WORK_CLONE_DIR"
  exit 1
fi
if [[ ! -d "$WORK_CLONE_DIR/.git" ]]; then
  echo "ERROR: Not a git repo: $WORK_CLONE_DIR"
  exit 1
fi

echo "Step 2: Applying export to $WORK_CLONE_DIR ..."
rsync -a --delete --exclude='.git' "$export_path/" "$WORK_CLONE_DIR/"

cd "$WORK_CLONE_DIR"
git add -A
if git diff --staged --quiet; then
  echo "  No changes to commit."
else
  git commit -m "Sync from JARVIS export $(date +%Y-%m-%d)"
  echo "  Committed."
fi

echo ""
echo "Push to Candescent (remote $WORK_REMOTE):"
echo "  cd $WORK_CLONE_DIR && git push $WORK_REMOTE \$(git branch --show-current)"
if [[ "${PUSH:-0}" == "1" ]]; then
  echo "  Pushing..."
  git push "$WORK_REMOTE" "$(git branch --show-current)" || { echo "  Push failed (check auth)."; exit 1; }
  echo "  Pushed. GoodAI: pull on Mac or re-run clone/install to get latest."
fi
