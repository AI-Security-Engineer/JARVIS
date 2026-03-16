#!/usr/bin/env bash
# JARVIS Batch Assessment — Vaishali 2026-03-09
# 19 repos from dfh-digital-insight for Vaishali's team
# Runs all scans in parallel, then post-processes each result.
#
# Usage:
#   cd /home/tgg/Cursor_Projects/JARVIS
#   bash Automation/batch-vaishali-20260309.sh

set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
JARVIS_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
LOG_DIR="${JARVIS_ROOT}/Shared-Outputs/logs"
BATCH_LOG="${LOG_DIR}/batch-vaishali-20260309_$(date +%Y%m%d_%H%M%S).log"
PROJECTS_ROOT="${HOME}/Cursor_Projects/Projects"
ZIP_OUTPUT="${HOME}/Downloads/Vaishali/20260309_Repos_4_Vaishali.zip"
mkdir -p "${LOG_DIR}" "${HOME}/Downloads/Vaishali"

log() { echo "[$(date '+%Y-%m-%d %H:%M%S')] $*" | tee -a "${BATCH_LOG}"; }

# ---------------------------------------------------------------------------
# Source credentials
# ---------------------------------------------------------------------------
CREDS="${JARVIS_ROOT}/jarvis-credentials/credentials.env"
if [[ -f "${CREDS}" ]]; then
    set -a; source "${CREDS}"; set +a
    log "Credentials loaded from ${CREDS}"
else
    log "ERROR: credentials.env not found at ${CREDS}"
    exit 1
fi

# ---------------------------------------------------------------------------
# Repo manifest: "owner/repo [branch]"
# Lines beginning with # are comments.
# PR URLs → scan default branch unless branch is known.
# Two entries for 'accounts' (different branches per user request).
# ---------------------------------------------------------------------------
REPOS=(
    "dfh-digital-insight/dbk-diis-fiserv-dna-coreapi"
    "dfh-digital-insight/dbk-psa-service-profileupdater gke-release"
    "dfh-digital-insight/dbk-imageservice"
    "dfh-digital-insight/dbk-niis-c-fiserv-premier-communicator-open"
    "dfh-digital-insight/dx-docs"
    "dfh-digital-insight/dbk-apex-estatements"
    "dfh-digital-insight/dbk-mm-bff main"
    "dfh-digital-insight/dbk-mm-instant-payments"
    "dfh-digital-insight/dbk-psa-application-myrewards gcp-release/main"
    "dfh-digital-insight/dbk-fsg-gateway"
    "dfh-digital-insight/dbk-diis-fis-horizon-xchange"
    "dfh-digital-insight/dbk-pmts-bp-bps security_compliance/MMP-3011"
    "dfh-digital-insight/accounts accounts-service-2.6.3"
    "dfh-digital-insight/accounts rel-2.6.4-prep"
    "dfh-digital-insight/dbk-achwire-file-def-import-service"
    "dfh-digital-insight/dbk-achwire-file-def-import-bff"
    "dfh-digital-insight/dbk-bb-c-fiserv-wirexchange"
    "dfh-digital-insight/dbk-psa-application-cashbackmall gcp-release/main"
    "dfh-digital-insight/dbk-dfa-backend-services"
)

TOTAL=${#REPOS[@]}
log "=== JARVIS Batch Assessment — Vaishali 2026-03-09 ==="
log "Total repos: ${TOTAL}"
log "Batch log: ${BATCH_LOG}"

# ---------------------------------------------------------------------------
# Phase 1: Launch all scans in parallel
# ---------------------------------------------------------------------------
declare -a PIDS=()
declare -a SCAN_LOGS=()
declare -a REPO_LABELS=()
declare -a REPO_ARGS=()
declare -a REPO_BRANCHES=()

log ""
log "=== PHASE 1: Launching ${TOTAL} parallel scans ==="

for entry in "${REPOS[@]}"; do
    read -r repo branch <<< "${entry}" 2>/dev/null || { repo="${entry}"; branch=""; }
    [[ "${entry}" == *" "* ]] || branch=""

    label="${repo//\//_}"
    if [[ -n "${branch}" ]]; then
        label="${label}__${branch//\//_}"
    fi

    scan_log="${LOG_DIR}/scan_${label}_$(date +%Y%m%d_%H%M%S).log"
    SCAN_LOGS+=("${scan_log}")
    REPO_LABELS+=("${label}")
    REPO_ARGS+=("${repo}")
    REPO_BRANCHES+=("${branch}")

    if [[ -n "${branch}" ]]; then
        log "  Launching: ${repo} @ ${branch}"
        (
            cd "${JARVIS_ROOT}"
            bash Automation/run-assessment-scan.sh "${repo}" "${branch}" > "${scan_log}" 2>&1
        ) &
    else
        log "  Launching: ${repo} (default branch)"
        (
            cd "${JARVIS_ROOT}"
            bash Automation/run-assessment-scan.sh "${repo}" > "${scan_log}" 2>&1
        ) &
    fi
    PIDS+=($!)
    # Stagger launches 3s apart to avoid git clone thundering herd
    sleep 3
done

log ""
log "All ${TOTAL} scans launched. Waiting for completion..."
log "(This may take 15–45 minutes for large repos)"

# ---------------------------------------------------------------------------
# Phase 2: Wait and collect results
# ---------------------------------------------------------------------------
SUCCEEDED=()
FAILED=()

for i in "${!PIDS[@]}"; do
    pid="${PIDS[$i]}"
    repo="${REPO_ARGS[$i]}"
    branch="${REPO_BRANCHES[$i]}"
    label="${REPO_LABELS[$i]}"
    scan_log="${SCAN_LOGS[$i]}"

    if wait "${pid}"; then
        log "  ✅ SUCCESS: ${repo} ${branch}"
        SUCCEEDED+=("${i}")
    else
        log "  ❌ FAILED:  ${repo} ${branch} (see ${scan_log})"
        FAILED+=("${i}")
    fi
done

log ""
log "=== PHASE 1 COMPLETE ==="
log "  Succeeded: ${#SUCCEEDED[@]}/${TOTAL}"
log "  Failed:    ${#FAILED[@]}/${TOTAL}"

if [[ ${#FAILED[@]} -gt 0 ]]; then
    log ""
    log "Failed repos:"
    for i in "${FAILED[@]}"; do
        log "  - ${REPO_ARGS[$i]} ${REPO_BRANCHES[$i]}"
        log "    Log: ${SCAN_LOGS[$i]}"
        tail -5 "${SCAN_LOGS[$i]}" | while read -r line; do log "    | ${line}"; done
    done
fi

# ---------------------------------------------------------------------------
# Phase 3: Discover project folders created by the scans
# ---------------------------------------------------------------------------
log ""
log "=== PHASE 3: Discovering project folders ==="

PROJECT_DIRS=()
for i in "${!REPO_ARGS[@]}"; do
    repo="${REPO_ARGS[$i]}"
    branch="${REPO_BRANCHES[$i]}"
    owner="${repo%%/*}"
    reponame="${repo##*/}"

    folder_output=$(cd "${JARVIS_ROOT}" && python3 Automation/assessment_folder_registry.py "${owner}" "${reponame}" ${branch} 2>/dev/null | grep "Folder:" | awk '{print $2}')
    if [[ -n "${folder_output}" ]] && [[ -d "${folder_output}" ]]; then
        PROJECT_DIRS+=("${folder_output}")
        log "  Found: ${folder_output}"
    else
        # Fallback: glob search
        sanitized_branch="${branch//\//_}"
        if [[ -n "${branch}" ]]; then
            pattern="${PROJECTS_ROOT}/protect/repo-audit/*${reponame}*${sanitized_branch}*"
        else
            pattern="${PROJECTS_ROOT}/protect/repo-audit/*${reponame}*"
        fi
        matches=$(find "${PROJECTS_ROOT}" -maxdepth 4 -type d -name "*${reponame}*" 2>/dev/null | head -3)
        if [[ -n "${matches}" ]]; then
            while IFS= read -r dir; do
                PROJECT_DIRS+=("${dir}")
                log "  Found (fallback): ${dir}"
            done <<< "${matches}"
        else
            log "  WARNING: No folder found for ${repo} ${branch}"
        fi
    fi
done

# Deduplicate
readarray -t PROJECT_DIRS < <(printf '%s\n' "${PROJECT_DIRS[@]}" | sort -u)
log "  Unique project dirs: ${#PROJECT_DIRS[@]}"

# ---------------------------------------------------------------------------
# Phase 4: Generate comprehensive stubs
# ---------------------------------------------------------------------------
log ""
log "=== PHASE 4: Generating comprehensive stubs ==="

for dir in "${PROJECT_DIRS[@]}"; do
    log "  Stub: ${dir}"
    if python3 "${JARVIS_ROOT}/Automation/generate_comprehensive_stub_from_scan.py" \
        --project-dir "${dir}" >> "${BATCH_LOG}" 2>&1; then
        log "    ✅ Stub generated"
    else
        log "    ⚠️  Stub generation issue (may already exist)"
    fi
done

# ---------------------------------------------------------------------------
# Phase 5: Enhance reports (10 phases: diagrams, compliance, CISO dashboard)
# ---------------------------------------------------------------------------
log ""
log "=== PHASE 5: Enhancing reports ==="

for dir in "${PROJECT_DIRS[@]}"; do
    log "  Enhance: ${dir}"
    if python3 "${JARVIS_ROOT}/Automation/enhance_assessment_reports.py" \
        --project-dir "${dir}" >> "${BATCH_LOG}" 2>&1; then
        log "    ✅ Enhanced"
    else
        log "    ⚠️  Enhancement issue"
    fi
done

# ---------------------------------------------------------------------------
# Phase 6: Convert to Word
# ---------------------------------------------------------------------------
log ""
log "=== PHASE 6: Converting to Word ==="

for dir in "${PROJECT_DIRS[@]}"; do
    reports_dir="${dir}/reports"
    if [[ -d "${reports_dir}" ]]; then
        log "  Word conversion: ${reports_dir}"
        if python3 "${JARVIS_ROOT}/Automation/convert_all_md_to_word_with_mermaid.py" \
            --path "${reports_dir}" >> "${BATCH_LOG}" 2>&1; then
            log "    ✅ Word conversion complete"
        else
            log "    ⚠️  Word conversion issue"
        fi
    fi
done

# ---------------------------------------------------------------------------
# Phase 7: Validate required files per JARVIS framework
# ---------------------------------------------------------------------------
log ""
log "=== PHASE 7: Validating JARVIS framework files ==="

REQUIRED_FILES=(
    "README.md"
    "reports"
    "deliverables"
    "docs"
    "handoffs"
)

VALIDATION_PASS=0
VALIDATION_FAIL=0

for dir in "${PROJECT_DIRS[@]}"; do
    dir_ok=true
    for req in "${REQUIRED_FILES[@]}"; do
        if [[ ! -e "${dir}/${req}" ]]; then
            log "  MISSING: ${dir}/${req}"
            # Create missing directories
            if [[ "${req}" != "README.md" ]]; then
                mkdir -p "${dir}/${req}"
                log "    Created: ${dir}/${req}"
            else
                echo "# Assessment: $(basename ${dir})" > "${dir}/README.md"
                echo "" >> "${dir}/README.md"
                echo "Security assessment generated by JARVIS Framework on $(date '+%Y-%m-%d')." >> "${dir}/README.md"
                log "    Created: ${dir}/README.md"
            fi
        fi
    done
    # Check for COMPREHENSIVE report
    comp=$(find "${dir}/reports" -name "COMPREHENSIVE*.md" 2>/dev/null | head -1)
    if [[ -z "${comp}" ]]; then
        log "  WARNING: No COMPREHENSIVE*.md in ${dir}/reports"
        VALIDATION_FAIL=$((VALIDATION_FAIL+1))
    else
        # Check for JARVIS-ENHANCED marker
        if grep -q "JARVIS-ENHANCED" "${comp}" 2>/dev/null; then
            log "  ✅ VALIDATED: $(basename ${dir})"
            VALIDATION_PASS=$((VALIDATION_PASS+1))
        else
            log "  ⚠️  Not enhanced yet: $(basename ${comp})"
            VALIDATION_FAIL=$((VALIDATION_FAIL+1))
        fi
    fi
done

log ""
log "Validation: ${VALIDATION_PASS} passed, ${VALIDATION_FAIL} need attention"

# ---------------------------------------------------------------------------
# Phase 8: Zip all project folders
# ---------------------------------------------------------------------------
log ""
log "=== PHASE 8: Creating ZIP archive ==="
log "Output: ${ZIP_OUTPUT}"

if [[ ${#PROJECT_DIRS[@]} -gt 0 ]]; then
    # Build zip with all project dirs
    cd "${PROJECTS_ROOT}"
    ZIP_ARGS=()
    for dir in "${PROJECT_DIRS[@]}"; do
        rel="${dir#${PROJECTS_ROOT}/}"
        ZIP_ARGS+=("${rel}")
    done

    if zip -r "${ZIP_OUTPUT}" "${ZIP_ARGS[@]}" >> "${BATCH_LOG}" 2>&1; then
        SIZE=$(du -sh "${ZIP_OUTPUT}" | cut -f1)
        log "✅ ZIP created: ${ZIP_OUTPUT} (${SIZE})"
    else
        log "❌ ZIP creation failed"
    fi
else
    log "⚠️  No project directories found — nothing to zip"
fi

# ---------------------------------------------------------------------------
# Final summary
# ---------------------------------------------------------------------------
log ""
log "============================================================"
log "=== BATCH ASSESSMENT COMPLETE — Vaishali 2026-03-09 ==="
log "============================================================"
log ""
log "Scan results:"
log "  Succeeded: ${#SUCCEEDED[@]}/${TOTAL} repos"
log "  Failed:    ${#FAILED[@]}/${TOTAL} repos"
log ""
log "Project folders created: ${#PROJECT_DIRS[@]}"
log "Validation passed: ${VALIDATION_PASS}"
log "Validation needs attention: ${VALIDATION_FAIL}"
log ""
log "Output ZIP: ${ZIP_OUTPUT}"
log "Batch log:  ${BATCH_LOG}"
log ""
if [[ ${#FAILED[@]} -gt 0 ]]; then
    log "⚠️  ATTENTION: ${#FAILED[@]} scans failed. Review individual logs above."
fi
