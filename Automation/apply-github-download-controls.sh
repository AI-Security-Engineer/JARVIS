#!/usr/bin/env bash
# apply-github-download-controls.sh
# Phase 2A — Batch GitHub Download Controls Automation
#
# Usage:
#   ./apply-github-download-controls.sh --audit [--org ORG | --wave 1|2|3 | --all]
#   ./apply-github-download-controls.sh --apply [--org ORG | --wave 1|2|3] --wave-approve
#
# Tier classification:
#   --audit mode: Tier 2 (auto-approved, logged to tier2-ops.jsonl)
#   --apply mode: Tier 1 (requires --wave-approve flag, confirmed via AskUserQuestion gate)
#
# Exit codes:
#   0 — All operations succeeded
#   1 — One or more orgs failed; see JSON output for details
#   2 — Missing dependencies or bad arguments
#   3 — TIER 1 GATE NOT PASSED (--apply attempted without --wave-approve)
#
# Output: JSON written to metrics/rollout-progress-{date}.json
# Tier 2 log: ~/.claude/MEMORY/execution/tier2-ops.jsonl
#
# Prepared by: R-09 PlatformEngineer
# Reference: runbooks/R-09-PlatformEngineer-Runbook.md § Phase 2A

set -euo pipefail

# ─── Configuration ────────────────────────────────────────────────────────────
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="${PROJECT_ROOT:-$(cd "$SCRIPT_DIR/../.." && pwd)/Projects/govern/policy/Candescent-GitHub-Download-Controls}"
ORG_LIST="${PROJECT_ROOT}/reports/org-list.txt"
METRICS_DIR="${PROJECT_ROOT}/metrics"
REPORTS_DIR="${PROJECT_ROOT}/reports"
TIER2_LOG="${HOME}/.claude/MEMORY/execution/tier2-ops.jsonl"
DATE_ISO=$(date -u +"%Y-%m-%d")
DATE_TS=$(date -u +"%Y-%m-%dT%H:%M:%SZ")
SESSION_ID="apply-gdc-$$"

# Wave definitions (populate after T0-1 org list is complete)
# These are example wave groupings — update with actual org names from org-list.txt
WAVE_1_ORGS=()  # T1 critical orgs — first rollout
WAVE_2_ORGS=()  # T2 sensitive orgs
WAVE_3_ORGS=()  # Remaining orgs

# ─── Colors / Output ─────────────────────────────────────────────────────────
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

log_info()  { echo -e "${BLUE}[INFO]${NC}  $*"; }
log_ok()    { echo -e "${GREEN}[OK]${NC}    $*"; }
log_warn()  { echo -e "${YELLOW}[WARN]${NC}  $*"; }
log_error() { echo -e "${RED}[ERROR]${NC} $*" >&2; }

# ─── Argument Parsing ─────────────────────────────────────────────────────────
MODE=""
TARGET_ORG=""
TARGET_WAVE=""
WAVE_APPROVE=false
ALL_ORGS=false
OUTPUT_FILE=""

usage() {
    cat <<EOF
Usage: $(basename "$0") [OPTIONS]

Modes (required):
  --audit               Read-only audit of org settings against target state (Tier 2)
  --apply               Apply settings changes to org(s) (Tier 1 — requires --wave-approve)

Targeting (pick one):
  --org ORG             Target a single org
  --wave N              Target wave N (1, 2, or 3 — see wave definitions in script)
  --all                 Target all orgs from reports/org-list.txt (audit only; apply requires --wave)

Flags:
  --wave-approve        REQUIRED for --apply mode. Confirms Tier 1 gate has been passed.
                        Only pass this flag after SIGIL has presented AskUserQuestion gate.
  --output FILE         Override output JSON path (default: metrics/rollout-progress-DATE.json)
  --dry-run             Show what would be done without calling GitHub API
  --verbose             Print full API responses

Examples:
  # Audit all orgs (Tier 2 — safe to run now):
  ./apply-github-download-controls.sh --audit --all

  # Audit a single org:
  ./apply-github-download-controls.sh --audit --org candescent-core

  # Apply Wave 1 (Tier 1 — only after SIGIL gate):
  ./apply-github-download-controls.sh --apply --wave 1 --wave-approve

  # Dry run Wave 2 apply:
  ./apply-github-download-controls.sh --apply --wave 2 --wave-approve --dry-run
EOF
    exit 2
}

DRY_RUN=false
VERBOSE=false

while [[ $# -gt 0 ]]; do
    case "$1" in
        --audit)       MODE="audit" ;;
        --apply)       MODE="apply" ;;
        --org)         TARGET_ORG="$2"; shift ;;
        --wave)        TARGET_WAVE="$2"; shift ;;
        --all)         ALL_ORGS=true ;;
        --wave-approve) WAVE_APPROVE=true ;;
        --output)      OUTPUT_FILE="$2"; shift ;;
        --dry-run)     DRY_RUN=true ;;
        --verbose)     VERBOSE=true ;;
        -h|--help)     usage ;;
        *) log_error "Unknown argument: $1"; usage ;;
    esac
    shift
done

# ─── Validation ───────────────────────────────────────────────────────────────
[[ -z "$MODE" ]] && { log_error "Mode required: --audit or --apply"; usage; }

if [[ "$MODE" == "apply" ]]; then
    if [[ "$WAVE_APPROVE" != "true" ]]; then
        log_error "TIER 1 GATE: --apply requires --wave-approve flag."
        log_error "This flag must only be passed after SIGIL has presented AskUserQuestion gate"
        log_error "and Augustine has confirmed 'go ahead' for this wave."
        exit 3
    fi
    if [[ "$ALL_ORGS" == "true" ]]; then
        log_error "--apply --all is not permitted. Use --wave N to target specific wave batches."
        exit 2
    fi
fi

# Check dependencies
for cmd in gh jq; do
    if ! command -v "$cmd" &>/dev/null; then
        log_error "Required command not found: $cmd"
        log_error "Install gh: https://cli.github.com/"
        exit 2
    fi
done

# Check GitHub auth
if ! gh auth status &>/dev/null; then
    log_error "Not authenticated to GitHub CLI. Run: gh auth login"
    exit 2
fi

# ─── Build Org List ───────────────────────────────────────────────────────────
build_org_list() {
    local orgs=()
    if [[ -n "$TARGET_ORG" ]]; then
        orgs=("$TARGET_ORG")
    elif [[ -n "$TARGET_WAVE" ]]; then
        case "$TARGET_WAVE" in
            1) orgs=("${WAVE_1_ORGS[@]+"${WAVE_1_ORGS[@]}"}") ;;
            2) orgs=("${WAVE_2_ORGS[@]+"${WAVE_2_ORGS[@]}"}") ;;
            3) orgs=("${WAVE_3_ORGS[@]+"${WAVE_3_ORGS[@]}"}") ;;
            *) log_error "Invalid wave: $TARGET_WAVE (must be 1, 2, or 3)"; exit 2 ;;
        esac
        if [[ ${#orgs[@]} -eq 0 ]]; then
            log_warn "Wave $TARGET_WAVE org list is empty. Populate WAVE_${TARGET_WAVE}_ORGS in this script"
            log_warn "after T0-1 org list is complete (reports/org-list.txt)."
            exit 2
        fi
    elif [[ "$ALL_ORGS" == "true" ]]; then
        if [[ ! -f "$ORG_LIST" ]]; then
            log_error "Org list not found: $ORG_LIST"
            log_error "Run T0-1 first: gh api /user/orgs --paginate --jq '.[].login' | sort | tee reports/org-list.txt"
            exit 2
        fi
        while IFS= read -r org; do
            [[ -n "$org" && "$org" != "#"* ]] && orgs+=("$org")
        done < "$ORG_LIST"
    else
        log_error "Specify target: --org ORG, --wave N, or --all"
        usage
    fi
    echo "${orgs[@]+"${orgs[@]}"}"
}

# ─── Audit Single Org ─────────────────────────────────────────────────────────
audit_org() {
    local org="$1"
    local result="{}"

    log_info "Auditing org: $org"

    # Fetch org settings
    local org_data
    if ! org_data=$(gh api "orgs/${org}" 2>/dev/null); then
        log_error "  Failed to fetch org data for: $org (permission denied or org not found)"
        echo '{"org":"'"$org"'","status":"ERROR","error":"api_fetch_failed"}'
        return 1
    fi

    # Extract relevant settings
    local two_factor members_can_fork plan
    two_factor=$(echo "$org_data" | jq -r '.two_factor_requirement_enabled // false')
    members_can_fork=$(echo "$org_data" | jq -r '.members_can_fork_private_repositories // true')
    plan=$(echo "$org_data" | jq -r '.plan.name // "unknown"')

    # Check PAT policy settings (requires admin scope)
    local pat_approval="unknown"
    local pat_expiration="unknown"
    local pat_data
    if pat_data=$(gh api "orgs/${org}" --jq '{
        pat_approval: .personal_access_token_request_approval,
        pat_expiration: .personal_access_token_expiration_enforcement
    }' 2>/dev/null); then
        pat_approval=$(echo "$pat_data" | jq -r '.pat_approval // "unknown"')
        pat_expiration=$(echo "$pat_data" | jq -r '.pat_expiration // "unknown"')
    fi

    # Check IP allow list
    local ip_allow_list="unknown"
    local ip_data
    if ip_data=$(gh api "orgs/${org}" --jq '.ip_allow_list_enabled_setting' 2>/dev/null); then
        ip_allow_list="${ip_data:-unknown}"
    fi

    # Evaluate against target states
    local two_factor_gap members_fork_gap pat_approval_gap pat_expiry_gap ip_gap
    two_factor_gap="PASS"; [[ "$two_factor" != "true" ]] && two_factor_gap="FAIL"
    members_fork_gap="PASS"; [[ "$members_can_fork" != "false" ]] && members_fork_gap="FAIL"
    pat_approval_gap="PASS"; [[ "$pat_approval" != "required" ]] && pat_approval_gap="FAIL"
    pat_expiry_gap="PASS"; [[ "$pat_expiration" != "policy" ]] && pat_expiry_gap="FAIL"

    if [[ "$ip_allow_list" == "unknown" ]]; then
        ip_gap="UNKNOWN"
    elif [[ "$ip_allow_list" == "ENABLED" ]] || [[ "$ip_allow_list" == "true" ]]; then
        ip_gap="PASS"
    else
        ip_gap="FAIL"
    fi

    # Determine overall status
    local overall_status="PASS"
    for gap in "$two_factor_gap" "$members_fork_gap" "$pat_approval_gap" "$pat_expiry_gap"; do
        [[ "$gap" == "FAIL" ]] && overall_status="FAIL"
    done
    [[ "$ip_gap" == "UNKNOWN" ]] && overall_status="PARTIAL"

    local summary
    summary=$(jq -n \
        --arg org "$org" \
        --arg status "$overall_status" \
        --arg plan "$plan" \
        --arg two_factor "$two_factor" \
        --arg two_factor_gap "$two_factor_gap" \
        --arg members_can_fork "$members_can_fork" \
        --arg members_fork_gap "$members_fork_gap" \
        --arg pat_approval "$pat_approval" \
        --arg pat_approval_gap "$pat_approval_gap" \
        --arg pat_expiration "$pat_expiration" \
        --arg pat_expiry_gap "$pat_expiry_gap" \
        --arg ip_allow_list "$ip_allow_list" \
        --arg ip_gap "$ip_gap" \
        --arg ts "$DATE_TS" \
        '{
            org: $org,
            status: $status,
            audited_at: $ts,
            plan: $plan,
            settings: {
                two_factor_required: { value: $two_factor, target: "true", gap: $two_factor_gap },
                members_can_fork_private: { value: $members_can_fork, target: "false", gap: $members_fork_gap },
                pat_approval: { value: $pat_approval, target: "required", gap: $pat_approval_gap },
                pat_expiration: { value: $pat_expiration, target: "policy", gap: $pat_expiry_gap },
                ip_allow_list: { value: $ip_allow_list, target: "ENABLED", gap: $ip_gap }
            }
        }')

    [[ "$VERBOSE" == "true" ]] && echo "$summary" | jq .

    # Print status line
    if [[ "$overall_status" == "PASS" ]]; then
        log_ok "  $org — ALL PASS"
    elif [[ "$overall_status" == "PARTIAL" ]]; then
        log_warn "  $org — PARTIAL (some settings unknown — admin token needed)"
    else
        log_warn "  $org — FAIL: 2FA=${two_factor_gap} Fork=${members_fork_gap} PAT-Approval=${pat_approval_gap} PAT-Expiry=${pat_expiry_gap} IP=${ip_gap}"
    fi

    echo "$summary"
}

# ─── Apply Single Org ─────────────────────────────────────────────────────────
apply_org() {
    local org="$1"
    local changes=()
    local errors=()

    log_info "Applying download controls to org: $org"

    if [[ "$DRY_RUN" == "true" ]]; then
        log_warn "  [DRY RUN] Would apply: members_can_fork_private_repositories=false, personal_access_token_request_approval=required, personal_access_token_expiration_enforcement=policy"
        echo '{"org":"'"$org"'","status":"DRY_RUN","changes":["fork_policy","pat_approval","pat_expiration"]}'
        return 0
    fi

    # CR-004: Disable private repo forking by members
    log_info "  CR-004: Setting members_can_fork_private_repositories=false"
    if gh api "orgs/${org}" --method PATCH \
        -f members_can_fork_private_repositories=false \
        --silent 2>/dev/null; then
        log_ok "  CR-004: Fork restriction applied"
        changes+=("fork_policy_disabled")
    else
        log_error "  CR-004: Failed to set fork restriction on $org"
        errors+=("fork_policy_failed")
    fi

    # CR-005: Set PAT approval requirement
    log_info "  CR-005: Setting personal_access_token_request_approval=required"
    if gh api "orgs/${org}" --method PATCH \
        -f personal_access_token_request_approval=required \
        --silent 2>/dev/null; then
        log_ok "  CR-005: PAT approval requirement applied"
        changes+=("pat_approval_required")
    else
        log_warn "  CR-005: Failed to set PAT approval (may require Enterprise plan)"
        errors+=("pat_approval_failed")
    fi

    # CR-005: Set PAT expiration enforcement
    log_info "  CR-005: Setting personal_access_token_expiration_enforcement=policy"
    if gh api "orgs/${org}" --method PATCH \
        -f personal_access_token_expiration_enforcement=policy \
        --silent 2>/dev/null; then
        log_ok "  CR-005: PAT expiration enforcement applied"
        changes+=("pat_expiration_policy")
    else
        log_warn "  CR-005: Failed to set PAT expiration (may require Enterprise plan)"
        errors+=("pat_expiration_failed")
    fi

    # Determine result status
    local status="SUCCESS"
    [[ ${#errors[@]} -gt 0 ]] && status="PARTIAL_FAILURE"
    [[ ${#changes[@]} -eq 0 ]] && status="FAILED"

    local result
    result=$(jq -n \
        --arg org "$org" \
        --arg status "$status" \
        --arg ts "$DATE_TS" \
        --argjson changes "$(printf '%s\n' "${changes[@]}" | jq -R . | jq -s .)" \
        --argjson errors "$(printf '%s\n' "${errors[@]}" | jq -R . | jq -s .)" \
        '{org: $org, status: $status, applied_at: $ts, changes: $changes, errors: $errors}')

    echo "$result"
}

# ─── Tier 2 Log Helper ────────────────────────────────────────────────────────
log_tier2() {
    local tool="$1"
    local args_hash="$2"
    local reason="$3"
    local outcome="$4"

    mkdir -p "$(dirname "$TIER2_LOG")"
    local entry
    entry=$(jq -n \
        --arg ts "$DATE_TS" \
        --arg tier "2" \
        --arg session_id "$SESSION_ID" \
        --arg tool "$tool" \
        --arg args_hash "$args_hash" \
        --arg reason "$reason" \
        --arg outcome "$outcome" \
        '{ts: $ts, tier: $tier, session_id: $session_id, tool: $tool, args_hash: $args_hash, reason: $reason, outcome: $outcome}')
    echo "$entry" >> "$TIER2_LOG"
}

# ─── Main ─────────────────────────────────────────────────────────────────────
main() {
    mkdir -p "$METRICS_DIR" "$REPORTS_DIR"

    # Resolve output file
    [[ -z "$OUTPUT_FILE" ]] && OUTPUT_FILE="${METRICS_DIR}/rollout-progress-${DATE_ISO}.json"

    # Build org list
    local org_list_str
    org_list_str=$(build_org_list)
    if [[ -z "$org_list_str" ]]; then
        log_error "No orgs to process."
        exit 2
    fi
    read -ra ORG_ARRAY <<< "$org_list_str"

    log_info "Mode: ${MODE} | Orgs: ${#ORG_ARRAY[@]} | Output: $OUTPUT_FILE"
    [[ "$DRY_RUN" == "true" ]] && log_warn "DRY RUN mode — no API writes will occur"

    # Run per org
    local results=()
    local pass_count=0
    local fail_count=0
    local error_count=0

    for org in "${ORG_ARRAY[@]}"; do
        local org_result
        if [[ "$MODE" == "audit" ]]; then
            org_result=$(audit_org "$org" 2>&1 | tail -1) || { ((error_count++)); continue; }
        else
            org_result=$(apply_org "$org") || { ((error_count++)); continue; }
        fi
        results+=("$org_result")
        local status
        status=$(echo "$org_result" | jq -r '.status // "ERROR"')
        case "$status" in
            "PASS"|"SUCCESS") ((pass_count++)) ;;
            "FAIL"|"FAILED"|"PARTIAL_FAILURE") ((fail_count++)) ;;
            "DRY_RUN") ((pass_count++)) ;;
            *) ((error_count++)) ;;
        esac
    done

    # Assemble output JSON
    local final_output
    final_output=$(jq -n \
        --arg mode "$MODE" \
        --arg run_at "$DATE_TS" \
        --arg session_id "$SESSION_ID" \
        --argjson total "${#ORG_ARRAY[@]}" \
        --argjson pass "$pass_count" \
        --argjson fail "$fail_count" \
        --argjson errors "$error_count" \
        --argjson dry_run "$DRY_RUN" \
        --argjson wave_approve "$WAVE_APPROVE" \
        --argjson orgs "$(printf '%s\n' "${results[@]}" | jq -s '.')" \
        '{
            mode: $mode,
            run_at: $run_at,
            session_id: $session_id,
            dry_run: $dry_run,
            wave_approved: $wave_approve,
            summary: { total: $total, pass: $pass, fail: $fail, errors: $errors },
            orgs: $orgs
        }')

    echo "$final_output" > "$OUTPUT_FILE"
    log_ok "Output written: $OUTPUT_FILE"

    # Log to Tier 2 log
    log_tier2 \
        "apply-github-download-controls.sh" \
        "$(echo "${ORG_ARRAY[*]}" | md5sum | cut -c1-16)" \
        "Phase 2A rollout: mode=${MODE} wave=${TARGET_WAVE:-all}" \
        "pass=${pass_count} fail=${fail_count} errors=${error_count}"

    # Print summary
    echo ""
    log_info "─── Summary ────────────────────────────────────────────────"
    log_info "  Total orgs: ${#ORG_ARRAY[@]}"
    log_ok   "  Pass/Success: $pass_count"
    [[ $fail_count -gt 0 ]] && log_warn "  Fail/Partial: $fail_count"
    [[ $error_count -gt 0 ]] && log_error "  Errors: $error_count"
    log_info "─────────────────────────────────────────────────────────────"

    # Copy to canonical Phase-0 report path if audit mode
    if [[ "$MODE" == "audit" ]]; then
        cp "$OUTPUT_FILE" "${REPORTS_DIR}/t0-3-org-settings.json"
        log_ok "Audit results also saved to: reports/t0-3-org-settings.json"
    fi

    # Exit non-zero if any failures
    [[ $fail_count -gt 0 || $error_count -gt 0 ]] && exit 1
    exit 0
}

main "$@"
