#!/usr/bin/env bash
#
# JARVIS: Full NIST CSF 2.0 tool lifecycle — install all, test all, compare and select.
# 1. Install all tools from inventory (optional: --skip-heavy, --dry-run)
# 2. Test all installed tools; record results
# 3. Run comparative analysis and selection (primary tool per category)
#
# Usage:
#   ./Automation/run-full-nist-csf-tool-lifecycle.sh
#   ./Automation/run-full-nist-csf-tool-lifecycle.sh --skip-heavy
#   ./Automation/run-full-nist-csf-tool-lifecycle.sh --install-only
#   ./Automation/run-full-nist-csf-tool-lifecycle.sh --compare-only
#
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
JARVIS_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
cd "$JARVIS_ROOT"

INSTALL_ONLY=0
COMPARE_ONLY=0
SKIP_HEAVY=""
DRY_RUN=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --install-only)  INSTALL_ONLY=1; shift ;;
    --compare-only) COMPARE_ONLY=1; shift ;;
    --skip-heavy)   SKIP_HEAVY="--skip-heavy"; shift ;;
    --dry-run)      DRY_RUN="--dry-run"; shift ;;
    --help|-h)
      echo "Usage: $0 [--install-only] [--compare-only] [--skip-heavy] [--dry-run]"
      echo "  --install-only  Run only install-all-nist-csf-tools.py"
      echo "  --compare-only Run only compare-nist-csf-tools.py (no install/test)"
      echo "  --skip-heavy    Skip high-impact tools (OpenVAS, ClamAV) during install"
      echo "  --dry-run       Install dry-run (print only)"
      exit 0
      ;;
    *) echo "Unknown option: $1"; exit 2 ;;
  esac
done

echo "=============================================="
echo "JARVIS NIST CSF 2.0 Full Tool Lifecycle"
echo "=============================================="
echo ""

if [[ $COMPARE_ONLY -eq 1 ]]; then
  echo "[1/3] Skipping install and test (--compare-only)."
  python3 Automation/compare-nist-csf-tools.py
  echo ""
  echo "Done. Report: Shared-Outputs/nist-csf-tool-runs/NIST-CSF-2.0-Tool-Comparison-And-Selection.md"
  exit 0
fi

echo "[1/3] Install all tools from inventory..."
python3 Automation/install-all-nist-csf-tools.py $SKIP_HEAVY $DRY_RUN || true
echo ""

if [[ $INSTALL_ONLY -eq 1 ]]; then
  echo "Done (--install-only). Run test-all then compare next."
  exit 0
fi

echo "[2/3] Test all tools..."
python3 Automation/test-all-nist-csf-tools.py || true
echo ""

echo "[3/3] Comparative analysis and selection..."
python3 Automation/compare-nist-csf-tools.py
echo ""

echo "=============================================="
echo "Lifecycle complete."
echo "  Install: Shared-Outputs/nist-csf-tool-runs/install_results.json"
echo "  Test:    Shared-Outputs/nist-csf-tool-runs/test_results.json"
echo "  Report:  Shared-Outputs/nist-csf-tool-runs/NIST-CSF-2.0-Tool-Comparison-And-Selection.md"
echo "=============================================="
