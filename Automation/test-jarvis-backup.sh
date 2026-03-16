#!/usr/bin/env bash
# ============================================================================
# JARVIS Backup Test Script
# Tests all JARVIS capabilities after backup restoration
#
# Usage: ./test-jarvis-backup.sh [backup-directory]
# ============================================================================

set -euo pipefail

BACKUP_DIR="${1:-$(pwd)}"
JARVIS_ROOT="${BACKUP_DIR}"

echo "============================================"
echo "JARVIS Backup Verification Test"
echo "============================================"
echo "Backup Directory: ${BACKUP_DIR}"
echo "JARVIS Root: ${JARVIS_ROOT}"
echo ""

# Check if verification script exists
VERIFY_SCRIPT="${BACKUP_DIR}/scripts/verify-capabilities.py"
if [[ ! -f "${VERIFY_SCRIPT}" ]]; then
    echo "❌ Verification script not found: ${VERIFY_SCRIPT}"
    echo "   This backup may not include the verification script."
    exit 1
fi

echo "✅ Verification script found"
echo ""

# Run verification
echo "Running capability verification..."
echo ""

python3 "${VERIFY_SCRIPT}" --output "${BACKUP_DIR}/capability-verification-report.json"

echo ""
echo "============================================"
echo "Verification Complete"
echo "============================================"
echo ""
echo "📄 Reports generated:"
echo "   JSON: ${BACKUP_DIR}/capability-verification-report.json"
echo "   Markdown: ${BACKUP_DIR}/capability-verification-report.md"
echo ""
echo "Review the reports to see:"
echo "  ✅ Which features are working"
echo "  ⚠️  Which features need configuration"
echo "  ❌ Any errors found"
echo ""
