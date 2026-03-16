#!/usr/bin/env bash
# Post-scan processing for Vaishali Imageservice 4.4.0 assessment
# Generates stubs, enhances, converts to Word, then zips to Imageservice_4.4.0.zip
#
# Usage: bash Automation/post-scan-imageservice-vaishali.sh
set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
JARVIS_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
LOG_DIR="${JARVIS_ROOT}/Shared-Outputs/logs"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
POST_LOG="${LOG_DIR}/post-scan-imageservice-vaishali-${TIMESTAMP}.log"
PROJECTS_ROOT="${HOME}/Cursor_Projects/Projects"
ZIP_OUTPUT="${HOME}/Downloads/Vaishali/Imageservice_4.4.0.zip"

mkdir -p "${LOG_DIR}" "${HOME}/Downloads/Vaishali"

log() { echo "[$(date '+%Y-%m-%d %H:%M:%S')] $*" | tee -a "${POST_LOG}"; }

log "=== Post-scan processing: Imageservice 4.4.0 for Vaishali ==="
log "Log: ${POST_LOG}"

PROJECT_DIRS=(
    "${PROJECTS_ROOT}/protect/repo-audit/DFH-dbk-imageservice-feature_mtd-parallel-execution-Security-Assessment"
    "${PROJECTS_ROOT}/protect/repo-audit/DFH-dbk-img-deploy-resources-prod-STG-IMG-4.4.0-12MAR-Security-Assessment"
)

# ---------------------------------------------------------------------------
# Phase 1: Generate comprehensive stubs
# ---------------------------------------------------------------------------
log ""
log "=== PHASE 1: Generating comprehensive stubs ==="
for dir in "${PROJECT_DIRS[@]}"; do
    if [[ ! -d "${dir}" ]]; then
        log "  WARNING: Directory not found: ${dir}"
        continue
    fi
    log "  Stub: $(basename ${dir})"
    if python3 "${JARVIS_ROOT}/Automation/generate_comprehensive_stub_from_scan.py" \
        --project-dir "${dir}" >> "${POST_LOG}" 2>&1; then
        log "    ✅ Stub generated"
    else
        log "    ⚠️  Stub generation issue (may already exist or scan artifacts missing)"
    fi
done

# ---------------------------------------------------------------------------
# Phase 2: Enhance reports (diagrams, compliance mapping, CISO dashboard)
# ---------------------------------------------------------------------------
log ""
log "=== PHASE 2: Enhancing reports (10 phases) ==="
for dir in "${PROJECT_DIRS[@]}"; do
    if [[ ! -d "${dir}" ]]; then continue; fi
    log "  Enhance: $(basename ${dir})"
    if python3 "${JARVIS_ROOT}/Automation/enhance_assessment_reports.py" \
        --project-dir "${dir}" >> "${POST_LOG}" 2>&1; then
        log "    ✅ Enhanced"
    else
        log "    ⚠️  Enhancement issue"
    fi
done

# ---------------------------------------------------------------------------
# Phase 3: Convert to Word
# ---------------------------------------------------------------------------
log ""
log "=== PHASE 3: Converting to Word (.docx) ==="
for dir in "${PROJECT_DIRS[@]}"; do
    if [[ ! -d "${dir}/reports" ]]; then continue; fi
    log "  Word conversion: $(basename ${dir})/reports"
    if python3 "${JARVIS_ROOT}/Automation/convert_all_md_to_word_with_mermaid.py" \
        --path "${dir}/reports" >> "${POST_LOG}" 2>&1; then
        log "    ✅ Word conversion complete"
    else
        log "    ⚠️  Word conversion issue"
    fi
done

# ---------------------------------------------------------------------------
# Phase 4: Validate JARVIS-ENHANCED marker
# ---------------------------------------------------------------------------
log ""
log "=== PHASE 4: Validation ==="
PASS=0; FAIL=0
for dir in "${PROJECT_DIRS[@]}"; do
    comp=$(find "${dir}/reports" -name "COMPREHENSIVE*.md" 2>/dev/null | head -1)
    if [[ -z "${comp}" ]]; then
        log "  ❌ NO COMPREHENSIVE report: $(basename ${dir})"
        FAIL=$((FAIL+1))
    elif grep -q "JARVIS-ENHANCED" "${comp}" 2>/dev/null; then
        log "  ✅ VALIDATED: $(basename ${comp})"
        PASS=$((PASS+1))
    else
        log "  ⚠️  Not enhanced: $(basename ${comp})"
        FAIL=$((FAIL+1))
    fi
done
log "  Validation: ${PASS} passed, ${FAIL} need attention"

# ---------------------------------------------------------------------------
# Phase 5: Create ZIP archive
# ---------------------------------------------------------------------------
log ""
log "=== PHASE 5: Creating ZIP — ${ZIP_OUTPUT} ==="

# Remove stale zip if present
[[ -f "${ZIP_OUTPUT}" ]] && rm -f "${ZIP_OUTPUT}" && log "  Removed stale zip"

cd "${PROJECTS_ROOT}"
ZIP_ARGS=()
for dir in "${PROJECT_DIRS[@]}"; do
    if [[ -d "${dir}" ]]; then
        rel="${dir#${PROJECTS_ROOT}/}"
        ZIP_ARGS+=("${rel}")
        log "  Adding: ${rel}"
    fi
done

if [[ ${#ZIP_ARGS[@]} -gt 0 ]]; then
    if zip -r "${ZIP_OUTPUT}" "${ZIP_ARGS[@]}" >> "${POST_LOG}" 2>&1; then
        SIZE=$(du -sh "${ZIP_OUTPUT}" | cut -f1)
        log "✅ ZIP created: ${ZIP_OUTPUT} (${SIZE})"
    else
        log "❌ ZIP creation failed — check log: ${POST_LOG}"
        exit 1
    fi
else
    log "❌ No project directories found — nothing to zip"
    exit 1
fi

# ---------------------------------------------------------------------------
# Summary
# ---------------------------------------------------------------------------
log ""
log "============================================================"
log "=== COMPLETE: Imageservice 4.4.0 Assessment for Vaishali ==="
log "============================================================"
log ""
log "Project folders:"
for dir in "${PROJECT_DIRS[@]}"; do
    log "  ${dir}"
done
log ""
log "ZIP: ${ZIP_OUTPUT}"
log "Log: ${POST_LOG}"
