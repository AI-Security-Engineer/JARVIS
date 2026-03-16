#!/usr/bin/env bash
# ============================================================================
# JARVIS Backup/Restore Round-Trip Validation Test
# Rule 6 compliance: Validate before claiming success
#
# Tests the full backup → restore → verify cycle in an isolated temp directory.
# Does NOT modify the live JARVIS installation.
#
# Usage: ./test-backup-restore-roundtrip.sh [--verbose]
#
# Exit codes:
#   0 = All tests passed
#   1 = One or more tests failed
#
# PRD Reference: PRD-BACKUP-RESTORE-001
# Test IDs: T-01 through T-14
# ============================================================================

set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
JARVIS_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
VERBOSE="${1:-}"

TEST_DIR=$(mktemp -d /tmp/jarvis-roundtrip-test-XXXXXX)
BACKUP_STAGING="${TEST_DIR}/backup-staging"
RESTORE_TARGET="${TEST_DIR}/restored-jarvis"

PASS_COUNT=0
FAIL_COUNT=0
SKIP_COUNT=0
TEST_RESULTS=()

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

cleanup() {
    if [[ -d "${TEST_DIR}" ]]; then
        rm -rf "${TEST_DIR}"
    fi
}
trap 'cleanup' EXIT

# ============================================================================
# Test Helpers
# ============================================================================

assert_pass() {
    local test_id="$1"
    local desc="$2"
    ((PASS_COUNT++))
    TEST_RESULTS+=("PASS|${test_id}|${desc}")
    echo -e "  ${GREEN}PASS${NC} [${test_id}] ${desc}"
}

assert_fail() {
    local test_id="$1"
    local desc="$2"
    local detail="${3:-}"
    ((FAIL_COUNT++))
    TEST_RESULTS+=("FAIL|${test_id}|${desc}|${detail}")
    echo -e "  ${RED}FAIL${NC} [${test_id}] ${desc}"
    if [[ -n "${detail}" ]]; then
        echo -e "       ${RED}Detail: ${detail}${NC}"
    fi
}

assert_skip() {
    local test_id="$1"
    local desc="$2"
    local reason="${3:-}"
    ((SKIP_COUNT++))
    TEST_RESULTS+=("SKIP|${test_id}|${desc}|${reason}")
    echo -e "  ${YELLOW}SKIP${NC} [${test_id}] ${desc} (${reason})"
}

# ============================================================================
# Phase 1: Backup Tests
# ============================================================================

echo ""
echo "============================================"
echo "JARVIS Backup/Restore Round-Trip Test"
echo "============================================"
echo "JARVIS Root: ${JARVIS_ROOT}"
echo "Test Dir:    ${TEST_DIR}"
echo "Date:        $(date -Iseconds)"
echo ""

echo -e "${BLUE}Phase 1: Backup Creation${NC}"
echo "---"

BACKUP_OUTPUT=$(python3 "${JARVIS_ROOT}/Automation/jarvis-backup-manager.py" --backup-personal 2>&1)
BACKUP_EXIT=$?

if [[ ${BACKUP_EXIT} -ne 0 ]]; then
    assert_fail "T-00" "Backup manager execution" "Exit code: ${BACKUP_EXIT}"
    echo ""
    echo "CRITICAL: Backup failed. Cannot continue round-trip test."
    exit 1
fi

ARCHIVE_PATH=$(echo "${BACKUP_OUTPUT}" | grep -oP 'Archive: \K.*\.tar\.gz' | head -1)
if [[ -z "${ARCHIVE_PATH}" ]]; then
    assert_fail "T-00" "Backup archive path detection" "Could not find archive path in output"
    exit 1
fi

BACKUP_ID=$(basename "${ARCHIVE_PATH}" .tar.gz)
BACKUP_EXTRACTED="${JARVIS_ROOT}/Shared-Outputs/backups/${BACKUP_ID}"

assert_pass "T-00" "Backup manager executed successfully (${BACKUP_ID})"

# T-01: manifest.json exists
if [[ -f "${BACKUP_EXTRACTED}/manifest.json" ]]; then
    assert_pass "T-01" "Backup creates manifest.json"
else
    assert_fail "T-01" "Backup creates manifest.json" "File not found: ${BACKUP_EXTRACTED}/manifest.json"
fi

# T-02: manifest.json contains SHA256 for every file
if [[ -f "${BACKUP_EXTRACTED}/manifest.json" ]]; then
    FILE_COUNT=$(python3 -c "
import json
m = json.load(open('${BACKUP_EXTRACTED}/manifest.json'))
files = m.get('files', {})
has_sha = sum(1 for f in files.values() if 'sha256' in f and len(f['sha256']) == 64)
print(f'{has_sha} {len(files)}')
" 2>/dev/null)
    SHA_COUNT=$(echo "${FILE_COUNT}" | awk '{print $1}')
    TOTAL_COUNT=$(echo "${FILE_COUNT}" | awk '{print $2}')
    if [[ "${SHA_COUNT}" == "${TOTAL_COUNT}" && "${TOTAL_COUNT}" -gt 0 ]]; then
        assert_pass "T-02" "manifest.json contains SHA256 for all ${TOTAL_COUNT} files"
    else
        assert_fail "T-02" "manifest.json SHA256 coverage" "${SHA_COUNT}/${TOTAL_COUNT} files have SHA256"
    fi
else
    assert_skip "T-02" "manifest.json SHA256 coverage" "manifest.json not found"
fi

# T-03: .cursorrules exists in backup staging dir
if [[ -f "${BACKUP_EXTRACTED}/jarvis-core/.cursorrules" ]]; then
    assert_pass "T-03" ".cursorrules exists in backup staging dir"
else
    assert_fail "T-03" ".cursorrules exists in backup staging dir" "Not found in jarvis-core/"
fi

# T-04: CLAUDE.md exists in backup staging dir
if [[ -f "${BACKUP_EXTRACTED}/jarvis-core/CLAUDE.md" ]]; then
    assert_pass "T-04" "CLAUDE.md exists in backup staging dir"
else
    if [[ -f "${JARVIS_ROOT}/CLAUDE.md" ]]; then
        assert_fail "T-04" "CLAUDE.md exists in backup staging dir" "Source exists but not in backup"
    else
        assert_skip "T-04" "CLAUDE.md exists in backup staging dir" "Source CLAUDE.md does not exist"
    fi
fi

# T-14: Backup log file created
BACKUP_LOG=$(ls -t "${JARVIS_ROOT}/Shared-Outputs/logs/jarvis-backup-manager_"*.log 2>/dev/null | head -1)
if [[ -n "${BACKUP_LOG}" && -f "${BACKUP_LOG}" ]]; then
    assert_pass "T-14" "Backup log file created (${BACKUP_LOG##*/})"
else
    assert_fail "T-14" "Backup log file created" "No log file found in Shared-Outputs/logs/"
fi

# ============================================================================
# Phase 2: Restore Tests
# ============================================================================

echo ""
echo -e "${BLUE}Phase 2: Restore to Isolated Directory${NC}"
echo "---"

mkdir -p "${RESTORE_TARGET}"

RESTORE_OUTPUT=$("${JARVIS_ROOT}/Automation/restore-jarvis.sh" "${BACKUP_EXTRACTED}" "${RESTORE_TARGET}" 2>&1)
RESTORE_EXIT=$?

if [[ "${VERBOSE}" == "--verbose" ]]; then
    echo "${RESTORE_OUTPUT}"
fi

# T-05: Restore to empty dir succeeds
if [[ ${RESTORE_EXIT} -eq 0 || ${RESTORE_EXIT} -eq 2 ]]; then
    assert_pass "T-05" "Restore to empty directory succeeds (exit code: ${RESTORE_EXIT})"
else
    assert_fail "T-05" "Restore to empty directory succeeds" "Exit code: ${RESTORE_EXIT}"
fi

# T-06: .cursorrules exists after restore
if [[ -f "${RESTORE_TARGET}/.cursorrules" ]]; then
    assert_pass "T-06" ".cursorrules exists after restore (BUG-01 fix verified)"
else
    assert_fail "T-06" ".cursorrules exists after restore" "BUG-01 NOT FIXED: dotfile missing"
fi

# T-07: .cursor/rules/ exists after restore
if [[ -d "${RESTORE_TARGET}/.cursor/rules" ]]; then
    RULE_COUNT=$(ls "${RESTORE_TARGET}/.cursor/rules/"*.md 2>/dev/null | wc -l)
    assert_pass "T-07" ".cursor/rules/ exists after restore (${RULE_COUNT} rules)"
else
    assert_fail "T-07" ".cursor/rules/ exists after restore" "BUG-01 NOT FIXED: dotdir missing"
fi

# T-08: Integrations/fabric-mcp-server/ exists after restore
if [[ -d "${RESTORE_TARGET}/Integrations/fabric-mcp-server" ]]; then
    assert_pass "T-08" "Integrations/fabric-mcp-server/ exists after restore (BUG-02 fix verified)"
else
    assert_fail "T-08" "Integrations/fabric-mcp-server/ exists after restore" "BUG-02 NOT FIXED"
fi

# T-09: Restore log file created
RESTORE_LOG=$(ls -t "${RESTORE_TARGET}/Shared-Outputs/logs/restore-jarvis_"*.log 2>/dev/null | head -1)
if [[ -n "${RESTORE_LOG}" && -f "${RESTORE_LOG}" ]]; then
    assert_pass "T-09" "Restore log file created (${RESTORE_LOG##*/})"
else
    assert_fail "T-09" "Restore log file created" "No restore log found"
fi

# T-10: Restore log contains timestamps
if [[ -n "${RESTORE_LOG}" && -f "${RESTORE_LOG}" ]]; then
    TIMESTAMP_LINES=$(grep -cP '^\[\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\]' "${RESTORE_LOG}" 2>/dev/null || echo "0")
    if [[ "${TIMESTAMP_LINES}" -gt 5 ]]; then
        assert_pass "T-10" "Restore log contains timestamps (${TIMESTAMP_LINES} timestamped lines)"
    else
        assert_fail "T-10" "Restore log contains timestamps" "Only ${TIMESTAMP_LINES} timestamped lines"
    fi
else
    assert_skip "T-10" "Restore log contains timestamps" "No restore log to check"
fi

# T-11: Post-restore validation runs and reports
if echo "${RESTORE_OUTPUT}" | grep -q "Post-Restore Validation"; then
    PASS_LINES=$(echo "${RESTORE_OUTPUT}" | grep -c "PASS:" 2>/dev/null || echo "0")
    assert_pass "T-11" "Post-restore validation ran (${PASS_LINES} checks passed)"
else
    assert_fail "T-11" "Post-restore validation runs and reports" "Validation section not found in output"
fi

# T-12: Error summary present in output
if echo "${RESTORE_OUTPUT}" | grep -q "Errors:"; then
    assert_pass "T-12" "Error summary present in restore output"
else
    assert_fail "T-12" "Error summary present in restore output" "Summary section not found"
fi

# T-13: Path adjustment works for non-augustine user
CURRENT_USER="$(whoami)"
if [[ "${CURRENT_USER}" != "augustine" ]]; then
    if [[ -f "${HOME}/.cursor/mcp.json" ]]; then
        if grep -q "/home/augustine" "${HOME}/.cursor/mcp.json" 2>/dev/null; then
            assert_fail "T-13" "Path adjustment for non-augustine user" "Still contains /home/augustine"
        else
            assert_pass "T-13" "Path adjustment works for user '${CURRENT_USER}' (BUG-06 fix verified)"
        fi
    else
        assert_skip "T-13" "Path adjustment for non-augustine user" "No ~/.cursor/mcp.json to check"
    fi
else
    assert_skip "T-13" "Path adjustment for non-augustine user" "Running as augustine — cannot test"
fi

# ============================================================================
# Phase 3: Content Integrity
# ============================================================================

echo ""
echo -e "${BLUE}Phase 3: Content Integrity Checks${NC}"
echo "---"

# Check core directories exist in restored target
for dir in Automation jarvis-mcp-server jarvis-common Documentation Knowledge-Base config Integrations; do
    if [[ -d "${RESTORE_TARGET}/${dir}" ]]; then
        assert_pass "INTEG-${dir}" "${dir}/ directory present"
    else
        assert_fail "INTEG-${dir}" "${dir}/ directory present" "Missing after restore"
    fi
done

# Check MCP servers
for server in slack-mcp-server atlassian-mcp-server quickbase-mcp-server; do
    if [[ -d "${RESTORE_TARGET}/${server}" ]]; then
        assert_pass "INTEG-${server}" "${server}/ present"
    else
        assert_fail "INTEG-${server}" "${server}/ present" "Missing after restore"
    fi
done

# ============================================================================
# Results Summary
# ============================================================================

echo ""
echo "============================================"
echo "Test Results Summary"
echo "============================================"
echo -e "  ${GREEN}PASSED:  ${PASS_COUNT}${NC}"
echo -e "  ${RED}FAILED:  ${FAIL_COUNT}${NC}"
echo -e "  ${YELLOW}SKIPPED: ${SKIP_COUNT}${NC}"
echo "  TOTAL:   $((PASS_COUNT + FAIL_COUNT + SKIP_COUNT))"
echo ""

# Write JSON report
REPORT_FILE="${JARVIS_ROOT}/Shared-Outputs/logs/backup-restore-roundtrip-test_$(date +%Y%m%d_%H%M%S).json"
python3 << PYREPORT
import json
from datetime import datetime

results = []
for entry in """$(printf '%s\n' "${TEST_RESULTS[@]}")""".strip().split('\n'):
    parts = entry.split('|')
    results.append({
        "status": parts[0] if len(parts) > 0 else "UNKNOWN",
        "test_id": parts[1] if len(parts) > 1 else "",
        "description": parts[2] if len(parts) > 2 else "",
        "detail": parts[3] if len(parts) > 3 else "",
    })

report = {
    "test_suite": "backup-restore-roundtrip",
    "timestamp": datetime.now().isoformat(),
    "jarvis_root": "${JARVIS_ROOT}",
    "backup_id": "${BACKUP_ID}",
    "summary": {
        "passed": ${PASS_COUNT},
        "failed": ${FAIL_COUNT},
        "skipped": ${SKIP_COUNT},
        "total": ${PASS_COUNT} + ${FAIL_COUNT} + ${SKIP_COUNT},
    },
    "results": results,
}

with open("${REPORT_FILE}", "w") as f:
    json.dump(report, f, indent=2)
print(f"Report: ${REPORT_FILE}")
PYREPORT

# Clean up the backup we created for this test
rm -f "${ARCHIVE_PATH}" 2>/dev/null || true
rm -rf "${BACKUP_EXTRACTED}" 2>/dev/null || true

echo ""
if [[ ${FAIL_COUNT} -eq 0 ]]; then
    echo -e "${GREEN}ALL TESTS PASSED${NC}"
    exit 0
else
    echo -e "${RED}${FAIL_COUNT} TEST(S) FAILED${NC}"
    exit 1
fi
