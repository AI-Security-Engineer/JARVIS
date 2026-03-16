#!/usr/bin/env bash
#
# JARVIS: Run automated tests for NIST CSF 2.0 controls and related automation.
# Runs: pytest (unit + e2e subprocess) → behave (BDD) → pytest e2e Playwright (optional).
#
# Usage:
#   ./Automation/run_automated_tests.sh
#   ./Automation/run_automated_tests.sh --unit-only
#   ./Automation/run_automated_tests.sh --no-playwright
#   ./Automation/run_automated_tests.sh --junitxml test-reports/jarvis.xml
#
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
JARVIS_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
TEST_REPORTS="${JARVIS_ROOT}/test-reports"
UNIT_ONLY=0
NO_PLAYWRIGHT=0
JUNITXML=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --unit-only)   UNIT_ONLY=1; shift ;;
    --no-playwright) NO_PLAYWRIGHT=1; shift ;;
    --junitxml)    JUNITXML="$2"; shift 2 ;;
    --help|-h)
      echo "Usage: $0 [--unit-only] [--no-playwright] [--junitxml PATH]"
      echo "  --unit-only     Run only pytest unit tests (test_nist_csf_controls.py)"
      echo "  --no-playwright Skip Playwright E2E tests (subprocess + behave only)"
      echo "  --junitxml PATH Write JUnit XML to PATH (e.g. test-reports/jarvis.xml)"
      exit 0
      ;;
    *) echo "Unknown option: $1"; exit 2 ;;
  esac
done

mkdir -p "$TEST_REPORTS"
cd "$JARVIS_ROOT"

echo "=============================================="
echo "JARVIS Automated Tests"
echo "=============================================="
echo ""

# 1. Pytest unit tests (config, validation logic)
echo "[1/4] Pytest unit tests (config + validation logic)..."
PYTEST_ARGS=(-v "Automation/test_nist_csf_controls.py")
if [[ -n "$JUNITXML" ]]; then
  PYTEST_ARGS+=(--junitxml "$JUNITXML")
fi
python3 -m pytest "${PYTEST_ARGS[@]}" || { echo "Unit tests failed"; exit 1; }
echo ""

if [[ "$UNIT_ONLY" -eq 1 ]]; then
  echo "Done (--unit-only)."
  exit 0
fi

# 2. Behave (Cucumber-style BDD)
echo "[2/4] Behave (Cucumber-style BDD)..."
if python3 -c "import behave" 2>/dev/null; then
  python3 -m behave --no-capture -f plain 2>&1 | tee "${TEST_REPORTS}/behave.log" || { echo "Behave failed"; exit 1; }
else
  echo "  behave not installed (pip install behave or use venv). Skipping."
fi
echo ""

# 3. Pytest E2E subprocess (no browser)
echo "[3/4] Pytest E2E subprocess (install/validate/remove scripts)..."
PYTEST_E2E_ARGS=(-v "Automation/e2e/test_nist_csf_e2e_playwright.py" -k "Subprocess")
if [[ -n "$JUNITXML" ]]; then
  PYTEST_E2E_ARGS+=(--junitxml "${TEST_REPORTS}/e2e-subprocess.xml")
fi
python3 -m pytest "${PYTEST_E2E_ARGS[@]}" || { echo "E2E subprocess tests failed"; exit 1; }
echo ""

# 4. Pytest E2E Playwright (browser)
if [[ "$NO_PLAYWRIGHT" -eq 0 ]]; then
  echo "[4/4] Pytest E2E Playwright (browser)..."
  PYTEST_PW_ARGS=(-v "Automation/e2e/test_nist_csf_e2e_playwright.py" -k "Playwright")
  if [[ -n "$JUNITXML" ]]; then
    PYTEST_PW_ARGS+=(--junitxml "${TEST_REPORTS}/e2e-playwright.xml")
  fi
  python3 -m pytest "${PYTEST_PW_ARGS[@]}" || { echo "E2E Playwright tests failed (install: pip install playwright && playwright install chromium)"; exit 1; }
else
  echo "[4/4] Skipping Playwright (--no-playwright)."
fi

echo ""
echo "=============================================="
echo "All automated tests completed."
echo "=============================================="
