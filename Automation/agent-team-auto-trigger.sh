#!/usr/bin/env bash
# Automation/agent-team-auto-trigger.sh
# Team Gamma + Beta auto-trigger: watches batch log for newly completed repos,
# immediately runs enhance + compliance mapping at nice +10.
#
# Runs as a background daemon alongside the batch scan.
# Usage: bash Automation/agent-team-auto-trigger.sh &
# Logs:  logs/team-auto-trigger.log

set -uo pipefail

JARVIS_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BATCH_LOG="$JARVIS_ROOT/logs/batch-appsec-baseline-20260222.log"
TRIGGER_LOG="$JARVIS_ROOT/logs/team-auto-trigger.log"
PROJECTS_ROOT="$HOME/Cursor_Projects/Projects/protect/repo-audit"
POLL_INTERVAL=30    # seconds between checks
ENHANCED_RECORD="$JARVIS_ROOT/logs/auto-trigger-enhanced.txt"

mkdir -p "$JARVIS_ROOT/logs"
touch "$ENHANCED_RECORD"

log() { echo "[$(date '+%Y-%m-%d %H:%M:%S')] [auto-trigger] $*"; }

log "Auto-trigger started (PID $$). Polling every ${POLL_INTERVAL}s."
log "Watching: $BATCH_LOG"
log "Projects: $PROJECTS_ROOT"

# Map repo slug → project dir name (partial match)
find_project_dir() {
    local repo_name
    repo_name=$(echo "$1" | sed 's|.*/||')   # extract last path segment
    find "$PROJECTS_ROOT" -maxdepth 1 -type d -iname "*${repo_name}*" 2>/dev/null | head -1
}

# Check if dir has scan artifacts
has_artifacts() {
    [[ -d "$1/artifacts" ]] && ls "$1/artifacts/"*.json &>/dev/null 2>&1
}

# Check if already enhanced
is_enhanced() {
    local f
    f=$(find "$1/reports" -name "COMPREHENSIVE*.md" 2>/dev/null | head -1)
    [[ -n "$f" ]] && grep -q "JARVIS-ENHANCED" "$f" 2>/dev/null
}

already_triggered() {
    grep -qxF "$1" "$ENHANCED_RECORD" 2>/dev/null
}

trigger_team_gamma() {
    local project_dir="$1"
    local dir_name
    dir_name=$(basename "$project_dir")
    log "Team Gamma: enhancing $dir_name"
    nice -n 10 python3 "$JARVIS_ROOT/Automation/enhance_assessment_reports.py" \
        --project-dir "$project_dir" >> "$TRIGGER_LOG" 2>&1 && \
    log "Team Gamma: enhance complete — $dir_name" || \
    log "Team Gamma: enhance FAILED — $dir_name"

    log "Team Gamma: DOCX conversion — $dir_name"
    nice -n 10 python3 "$JARVIS_ROOT/Automation/convert_all_md_to_word_with_mermaid.py" \
        --path "$project_dir/reports" >> "$TRIGGER_LOG" 2>&1 && \
    log "Team Gamma: DOCX done — $dir_name" || \
    log "Team Gamma: DOCX FAILED — $dir_name"
}

trigger_team_beta() {
    local project_dir="$1"
    local dir_name
    dir_name=$(basename "$project_dir")
    local mapper="$JARVIS_ROOT/Automation/compliance_framework_mapper.py"
    if [[ ! -f "$mapper" ]]; then
        log "Team Beta: compliance_framework_mapper.py not found, skipping $dir_name"
        return
    fi
    log "Team Beta: compliance mapping — $dir_name"
    nice -n 10 python3 "$mapper" --project-dir "$project_dir" >> "$TRIGGER_LOG" 2>&1 && \
    log "Team Beta: compliance map done — $dir_name" || \
    log "Team Beta: compliance map FAILED — $dir_name"
}

# ── Main poll loop ─────────────────────────────────────────────────────────────

while true; do
    if [[ ! -f "$BATCH_LOG" ]]; then
        sleep "$POLL_INTERVAL"
        continue
    fi

    # Extract completed repo slugs from batch log
    while IFS= read -r repo_slug; do
        [[ -z "$repo_slug" ]] && continue
        already_triggered "$repo_slug" && continue

        project_dir=$(find_project_dir "$repo_slug")
        if [[ -z "$project_dir" ]]; then
            log "  no project dir found for $repo_slug — will retry"
            continue
        fi

        if ! has_artifacts "$project_dir"; then
            log "  artifacts not ready yet for $repo_slug — will retry"
            continue
        fi

        # Mark as triggered before starting (prevent double-trigger)
        echo "$repo_slug" >> "$ENHANCED_RECORD"
        log "Triggering Teams Gamma + Beta for: $repo_slug → $project_dir"

        # Run enhance first, then compliance map
        # Both run in subshell so failures don't kill the loop
        (trigger_team_gamma "$project_dir") &
        GAMMA_PID=$!
        wait $GAMMA_PID
        (trigger_team_beta "$project_dir") &

    done < <(grep -E "pipeline done|scan complete" "$BATCH_LOG" 2>/dev/null \
             | grep -oP 'dfh-digital-insight/[\w-]+' | sort -u)

    # Also scan for project dirs with artifacts not yet triggered
    if [[ -d "$PROJECTS_ROOT" ]]; then
        while IFS= read -r dir; do
            [[ -z "$dir" ]] && continue
            dir_name=$(basename "$dir")
            already_triggered "$dir_name" && continue
            has_artifacts "$dir" || continue
            is_enhanced "$dir" && { echo "$dir_name" >> "$ENHANCED_RECORD"; continue; }

            log "Found unenhanced project dir: $dir_name"
            echo "$dir_name" >> "$ENHANCED_RECORD"
            (trigger_team_gamma "$dir") &
            wait $!
            (trigger_team_beta "$dir") &

        done < <(find "$PROJECTS_ROOT" -maxdepth 1 -type d 2>/dev/null)
    fi

    # Report current state
    completed=$(grep -cE "pipeline done|scan complete" "$BATCH_LOG" 2>/dev/null; true)
    completed=${completed:-0}
    triggered=$(wc -l < "$ENHANCED_RECORD" 2>/dev/null; true)
    triggered=${triggered:-0}
    active_bg=$(jobs -r 2>/dev/null | wc -l; true)
    active_bg=${active_bg:-0}
    log "Poll: batch_completed=$completed triggered=$triggered bg_jobs=$active_bg"

    # Check if batch is done
    total_repos=41
    completed_int=$(echo "$completed" | tr -d '[:space:]' | head -1)
    if [[ "${completed_int:-0}" -ge "$total_repos" ]]; then
        log "All $total_repos repos completed. Auto-trigger exiting."
        break
    fi

    sleep "$POLL_INTERVAL"
done

log "Auto-trigger finished."
