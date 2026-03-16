#!/usr/bin/env bash
JARVIS_ROOT="/home/tgg/Cursor_Projects/JARVIS"
PROJECTS_ROOT="$HOME/Cursor_Projects/Projects"
LOG="$JARVIS_ROOT/logs/team-gamma-beta-enhance.log"
MANIFEST_TS="$JARVIS_ROOT/repo-manifest-appsec-baseline-20260222.json"

set -a && source "$JARVIS_ROOT/jarvis-credentials/credentials.env" && set +a

log() { echo "[$(date '+%H:%M:%S')] $*" | tee -a "$LOG"; }

log "Team Gamma+Beta: starting enhance+compliance pass on 41 repos"
PASS=0; FAIL=0; SKIP=0

while IFS= read -r project_dir; do
    dir_name=$(basename "$project_dir")

    # Check for scan artifacts
    artifacts=$(find "$project_dir" -name "semgrep.json" -o -name "trivy.json" 2>/dev/null | head -1)
    if [[ -z "$artifacts" ]]; then
        log "  SKIP (no artifacts): $dir_name"
        ((SKIP++)) || true; continue
    fi

    # Check if already enhanced
    comp=$(find "$project_dir" -name "COMPREHENSIVE*.md" 2>/dev/null | head -1)
    if [[ -n "$comp" ]] && grep -q "JARVIS-ENHANCED" "$comp" 2>/dev/null; then
        log "  SKIP (already enhanced): $dir_name"
        ((SKIP++)) || true; continue
    fi

    log "  [Team Gamma] enhancing: $dir_name"
    if nice -n 10 python3 "$JARVIS_ROOT/Automation/enhance_assessment_reports.py" \
        --project-dir "$project_dir" >> "$LOG" 2>&1; then
        log "  [Team Gamma] ✓ enhanced: $dir_name"

        log "  [Team Gamma] DOCX: $dir_name"
        nice -n 10 python3 "$JARVIS_ROOT/Automation/convert_all_md_to_word_with_mermaid.py" \
            --path "$project_dir/reports" >> "$LOG" 2>&1 \
            && log "  [Team Gamma] ✓ DOCX done: $dir_name" \
            || log "  [Team Gamma] ⚠ DOCX failed: $dir_name"

        log "  [Team Beta] compliance mapping: $dir_name"
        if [[ -f "$JARVIS_ROOT/Automation/compliance_framework_mapper.py" ]]; then
            nice -n 10 python3 "$JARVIS_ROOT/Automation/compliance_framework_mapper.py" \
                --project-dir "$project_dir" >> "$LOG" 2>&1 \
                && log "  [Team Beta] ✓ compliance map done: $dir_name" \
                || log "  [Team Beta] ⚠ compliance map failed: $dir_name"
        fi
        ((PASS++)) || true
    else
        log "  [Team Gamma] ✗ enhance FAILED: $dir_name"
        ((FAIL++)) || true
    fi

done < <(find "$PROJECTS_ROOT" -maxdepth 1 -type d -name "DFH-*" \
    -newer "$MANIFEST_TS" 2>/dev/null | sort)

log "Team Gamma+Beta complete: enhanced=$PASS failed=$FAIL skipped=$SKIP"
