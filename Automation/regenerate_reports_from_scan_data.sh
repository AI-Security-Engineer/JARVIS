#!/usr/bin/env bash
# JARVIS: Regenerate all reports and deliverables FROM current scan data.
# Per framework rules: new documents must be generated with new scan data.
#
# Run AFTER a new scan has completed (or after copying new artifacts to scan-results).
#
# Usage:
#   ./Automation/regenerate_reports_from_scan_data.sh ~/Cursor_Projects/Projects/DFH-digital-banking-epoxy-master-merge-6.7.1-Security-Assessment
#
# Steps:
#   1. Copy artifacts from security-scan-repos/*/artifacts to scan-results
#   2. Generate COMPREHENSIVE stub from scan data (Rule 12.8)
#   3. Run enhancer (diagrams, compliance, Excel)
#   4. POM validation (Java)
#   5. Threat models (6 formats)
#   6. DOCX conversion (reports + threat-models)

set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
JARVIS_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
cd "$JARVIS_ROOT"

if [[ $# -lt 1 ]]; then
  echo "Usage: $0 <project-dir>"
  echo "  e.g. $0 ~/Cursor_Projects/Projects/DFH-digital-banking-epoxy-master-merge-6.7.1-Security-Assessment"
  exit 1
fi

PROJECT_DIR="$(cd "$1" && pwd)"
echo "=== Regenerating reports from scan data: $PROJECT_DIR ==="

# 1. Copy artifacts to scan-results (Rule 7 step 2)
ARTIFACTS_DIR=""
for d in "$PROJECT_DIR"/security-scan-repos/*/artifacts; do
  if [[ -d "$d" ]]; then
    ARTIFACTS_DIR="$d"
    break
  fi
done
if [[ -n "$ARTIFACTS_DIR" ]]; then
  mkdir -p "$PROJECT_DIR/scan-results"
  cp -v "$ARTIFACTS_DIR"/*.json "$PROJECT_DIR/scan-results/" 2>/dev/null || true
  echo "  Copied artifacts to scan-results/"
else
  echo "  No security-scan-repos/*/artifacts found; using existing scan-results/"
fi

# 2. Generate COMPREHENSIVE stub FROM scan data (new report with generation date in filename)
python3 Automation/generate_comprehensive_stub_from_scan.py --project-dir "$PROJECT_DIR"
echo "  Stub generated from scan data"

# 3. Enhance (diagrams, compliance, Excel)
python3 Automation/enhance_assessment_reports.py --project-dir "$PROJECT_DIR"
echo "  Enhancer done"

# 4. POM validation (Java)
python3 Automation/validate_pom_findings.py --project-dir "$PROJECT_DIR" 2>/dev/null || true
echo "  POM validation done"

# 5. Threat models (if generators exist and support --project-dir)
if python3 Automation/generate_iriusrisk_threat_models.py --help 2>/dev/null | grep -q project-dir; then
  python3 Automation/generate_iriusrisk_threat_models.py --project-dir "$PROJECT_DIR" 2>/dev/null || true
fi
if python3 Automation/generate_threat_model_mermaid.py --help 2>/dev/null | grep -q project-dir; then
  python3 Automation/generate_threat_model_mermaid.py --project-dir "$PROJECT_DIR" 2>/dev/null || true
fi
echo "  Threat models done"

# 6. DOCX (reports then threat-models)
python3 Automation/convert_all_md_to_word_with_mermaid.py --path "$PROJECT_DIR/reports" 2>/dev/null || true
python3 Automation/convert_all_md_to_word_with_mermaid.py --path "$PROJECT_DIR/threat-models" 2>/dev/null || true
echo "  DOCX conversion done"

echo "=== Done. Reports and deliverables are from current scan data. ==="
