#!/usr/bin/env bash
# Create ~/Downloads/20260304-Scans4Vaishali.zip from the 8 Vaishali scan assessment folders.
# Run after all 8 scans are complete (e.g. after run-assessment-scan.sh for each repo).

set -euo pipefail
REPO_AUDIT="/home/tgg/Cursor_Projects/Projects/protect/repo-audit"
ZIP_OUT="${HOME}/Downloads/20260304-Scans4Vaishali.zip"

FOLDERS=(
  "DFH-dbk-adminplatform-portlet-businessBankingAdmin-develop-Security-Assessment"
  "DFH-dbk-niis-c-fis-cardsuite-codeconnect-Security-Assessment"
  "DFH-dbk-cas-BB_OLS-Security-Assessment"
  "DFH-dbk-mnv-mosaic-Security-Assessment"
  "DFH-dbk-pmthub-domain-service-security_compliance_MMP-3011-Security-Assessment"
  "DFH-dbk-diis-fiserv-premier-connect3-Security-Assessment"
  "DFH-dbk-diis-fis-horizon-xchange-Security-Assessment"
  "DFH-dbk-diis-fiserv-dna-coreapi-Security-Assessment"
)

missing=()
for f in "${FOLDERS[@]}"; do
  [[ -d "$REPO_AUDIT/$f" ]] || missing+=("$f")
done

if [[ ${#missing[@]} -gt 0 ]]; then
  echo "Waiting for ${#missing[@]} scan(s) to complete: ${missing[*]}"
  exit 1
fi

mkdir -p "$(dirname "$ZIP_OUT")"
cd "$REPO_AUDIT"
zip -r "$ZIP_OUT" "${FOLDERS[@]}"
echo "Created: $ZIP_OUT"
ls -la "$ZIP_OUT"
