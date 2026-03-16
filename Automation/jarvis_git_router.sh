#!/usr/bin/env bash
# jarvis_git_router.sh
# JARVIS Git Repository Router
#
# Purpose: Manage and update multiple Git repos with policy-driven classification
#          (PERSONAL, WORK, ADMIN_AUDIT) and authentication routing
#
# Framework: JARVIS Automation Script
# Compliance: NIST CSF 2.0 (PROTECT, DETECT, RESPOND, RECOVER)
# Author: JARVIS Framework
# Date: 2026-01-09
# Version: 1.0.0
#
# JARVIS Framework Integration:
#   - Related: Automation/git-repo-inventory.py (inventory/discovery)
#   - Related: Automation/validate-git-remote.py (remote validation)
#   - Logging: Shared-Outputs/logs/operations/ (structured logging)
#   - Audit: Shared-Outputs/logs/audit/ (compliance audit trail)
#
# Capability Discovery Note:
#   - git-repo-inventory.py exists for repo discovery/inventory
#   - This script adds policy-driven routing and multi-remote management
#   - Complements existing Git tooling without duplication
#
# Backup Requirements (JARVIS Rule 2):
#   - This script modifies project metadata (.jarvis-project.conf)
#   - Before bulk operations: Run jarvis-backup-manager.py --backup-personal
#   - Script logs all operations for audit trail
#
# Testing Requirements (JARVIS Rule 3):
#   - Test cases documented in script comments (bottom of file)
#   - Integration tests should verify classification persistence
#   - Security tests for token handling and exfiltration prevention

set -euo pipefail

# Exit codes
EXIT_OK=0
EXIT_USER_ACTION=2
EXIT_CONFIG_NEEDED=3
EXIT_ERROR=4

# ============================================================================
# Configuration
# ============================================================================

SCRIPT_NAME="$(basename "$0" .sh)"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
JARVIS_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
LOG_DIR="${JARVIS_ROOT}/Shared-Outputs/logs"
LOG_FILE="${LOG_DIR}/operations/${SCRIPT_NAME}_$(date +%Y%m%d_%H%M%S).log"
AUDIT_LOG="${LOG_DIR}/audit/${SCRIPT_NAME}_$(date +%Y%m%d_%H%M%S).log"
ERROR_LOG="${LOG_DIR}/errors/${SCRIPT_NAME}_$(date +%Y%m%d_%H%M%S).log"

# Ensure log directories exist
mkdir -p "${LOG_DIR}/operations" "${LOG_DIR}/errors" "${LOG_DIR}/audit"

# Load credentials from single source (jarvis-credentials/credentials.env)
CREDENTIALS_FILE="${JARVIS_ROOT}/jarvis-credentials/credentials.env"
if [[ -f "${CREDENTIALS_FILE}" ]]; then
    set -a
    # shellcheck source=../jarvis-credentials/credentials.env
    source "${CREDENTIALS_FILE}" 2>/dev/null || true
    set +a
fi

# Defaults
CONFIG_FILE="${HOME}/.config/jarvis/git-router.conf"
WORKSPACE="${HOME}/Cursor_Projects"
DEFAULT_CLASSIFICATION="ASK"
DEFAULT_MIRROR_TO_PERSONAL="false"
AUTH_MODE="SSH"
NO_CONFIRM=false
LOCAL_BACKUP_REMOTE_URL=""
LOCAL_BACKUP_REMOTE_NAME="local_backup"
ALLOW_ADMIN_AUDIT_LOCAL_BACKUP="false"
NON_INTERACTIVE=false
STASH=false
INIT_MISSING=false
ALLOW_INITIAL_COMMIT=false
OPERATION="update"

# Colors for output
RED='\033[0;31m'
YELLOW='\033[1;33m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# ============================================================================
# Logging Functions (JARVIS Framework Pattern)
# ============================================================================

log() {
    local level="$1"
    shift
    local message="$*"
    local timestamp=$(date '+%Y-%m-%d %H:%M:%S')
    local redacted_message

    # Redact secrets from log messages
    redacted_message=$(redact_secrets "$message")

    # Write to appropriate log file
    echo "[${timestamp}] [${level}] ${redacted_message}" | tee -a "${LOG_FILE}"

    # Write errors to error log
    if [[ "${level}" == "ERROR" || "${level}" == "CRITICAL" ]]; then
        echo "[${timestamp}] [${level}] ${redacted_message}" >> "${ERROR_LOG}"
    fi

    # Write audit events to audit log (NIST CSF 2.0 compliance)
    if [[ "${level}" == "AUDIT" ]] || [[ "$message" =~ (classification|mirror|push|admin_audit|exfiltration) ]]; then
        echo "[${timestamp}] [AUDIT] ${redacted_message}" >> "${AUDIT_LOG}"
    fi

    # Color-coded console output
    case "${level}" in
        ERROR|CRITICAL)
            echo -e "${RED}[${level}]${NC} ${redacted_message}" >&2
            ;;
        WARN)
            echo -e "${YELLOW}[${level}]${NC} ${redacted_message}" >&2
            ;;
        INFO)
            echo -e "${GREEN}[${level}]${NC} ${redacted_message}" >&2
            ;;
        AUDIT)
            echo -e "${BLUE}[${level}]${NC} ${redacted_message}" >&2
            ;;
        *)
            echo "[${level}] ${redacted_message}" >&2
            ;;
    esac
}

log_info() { log "INFO" "$@"; }
log_warn() { log "WARN" "$@"; }
log_error() { log "ERROR" "$@"; }
log_critical() { log "CRITICAL" "$@"; }
log_debug() { log "DEBUG" "$@"; }
log_audit() { log "AUDIT" "$@"; }

# ============================================================================
# Secret Redaction (JARVIS Framework Pattern)
# ============================================================================

redact_secrets() {
    local text="$1"
    # Redact common secret patterns (GitHub tokens, API keys, etc.)
    echo "${text}" | sed -E \
        -e 's/(password|passwd|pwd)[[:space:]]*[:=][[:space:]]*[^[:space:]]+/password: [REDACTED]/gi' \
        -e 's/(token|api_key|apikey|secret)[[:space:]]*[:=][[:space:]]*[^[:space:]]+/\1: [REDACTED]/gi' \
        -e 's/ghp_[a-zA-Z0-9]+/[REDACTED_GITHUB_TOKEN]/g' \
        -e 's/github_pat_[a-zA-Z0-9_]+/[REDACTED_GITHUB_PAT]/g' \
        -e 's/sk-[a-zA-Z0-9]{20,}/[REDACTED_OPENAI_KEY]/g' \
        -e 's/Bearer [a-zA-Z0-9\-\._~+/]+=*/Bearer [REDACTED_TOKEN]/g'
}

# ============================================================================
# Error Handling (JARVIS Framework Pattern)
# ============================================================================

cleanup() {
    local exit_code=$?

    # Cleanup temp files
    if [[ -n "${TEMP_ASKPASS:-}" ]] && [[ -f "$TEMP_ASKPASS" ]]; then
        rm -f "$TEMP_ASKPASS"
    fi

    # Log completion
    if [[ $exit_code -ne 0 ]]; then
        log_error "Script failed with exit code: ${exit_code}"
        log_error "Check error log: ${ERROR_LOG}"
    else
        log_info "Script completed successfully"
        log_info "Log file: ${LOG_FILE}"
        if [[ -f "${AUDIT_LOG}" ]]; then
            log_info "Audit log: ${AUDIT_LOG}"
        fi
    fi

    exit $exit_code
}

error_handler() {
    local line_number=$1
    local error_code=$2
    log_error "Error on line ${line_number} with exit code ${error_code}"
    log_error "Stack trace: $(caller)"
}

# Set up error handlers
trap 'cleanup' EXIT
trap 'error_handler ${LINENO} $?' ERR

# Help
show_help() {
    cat <<EOF
Usage: $SCRIPT_NAME [OPTIONS] [OPERATION]

OPERATIONS:
  --scan            List detected projects and their classification
  --update          Fetch + fast-forward only merge from upstream (default)
  --push            Push current branch to upstream (skips ADMIN_AUDIT)
  --mirror          Push to local_backup (only if allowed)

OPTIONS:
  -h, --help                    Show this help message
  -w, --workspace PATH          Workspace directory (default: ~/Cursor_Projects)
  -c, --config FILE             Config file path (default: ~/.config/jarvis/git-router.conf)
  --non-interactive             Don't prompt for classification (use defaults or exit)
  --no-confirm                  Skip confirmation prompts
  --stash                       Stash local changes before operations
  --init-missing                Initialize missing repos (requires --allow-initial-commit for commits)
  --allow-initial-commit        Allow creating initial commit when initializing

EXAMPLES:
  $SCRIPT_NAME --scan
  $SCRIPT_NAME --update
  $SCRIPT_NAME --push --stash
  $SCRIPT_NAME --mirror --no-confirm

EXIT CODES:
  0  Success
  2  User action required (dirty repo, confirmation needed)
  3  Configuration needed
  4  Unexpected error
EOF
}

# Parse arguments
parse_args() {
    while [[ $# -gt 0 ]]; do
        case "$1" in
            -h|--help)
                show_help
                exit $EXIT_OK
                ;;
            -w|--workspace)
                WORKSPACE="$2"
                shift 2
                ;;
            -c|--config)
                CONFIG_FILE="$2"
                shift 2
                ;;
            --non-interactive)
                NON_INTERACTIVE=true
                shift
                ;;
            --no-confirm)
                NO_CONFIRM=true
                shift
                ;;
            --stash)
                STASH=true
                shift
                ;;
            --init-missing)
                INIT_MISSING=true
                shift
                ;;
            --allow-initial-commit)
                ALLOW_INITIAL_COMMIT=true
                shift
                ;;
            --scan)
                OPERATION="scan"
                shift
                ;;
            --update)
                OPERATION="update"
                shift
                ;;
            --push)
                OPERATION="push"
                shift
                ;;
            --mirror)
                OPERATION="mirror"
                shift
                ;;
            *)
                log_error "Unknown option: $1"
                show_help
                exit $EXIT_ERROR
                ;;
        esac
    done
}

# Load config file
load_config() {
    if [[ ! -f "$CONFIG_FILE" ]]; then
        log_error "Config file not found: $CONFIG_FILE"
        mkdir -p "$(dirname "$CONFIG_FILE")"
        create_template_config
        log_error "Created template config. Please edit it and try again."
        exit $EXIT_CONFIG_NEEDED
    fi

    # Source config file (simple KEY=VALUE format)
    while IFS='=' read -r key value || [[ -n "$key" ]]; do
        # Skip comments and empty lines
        [[ "$key" =~ ^[[:space:]]*# ]] && continue
        [[ -z "${key// }" ]] && continue

        # Remove leading/trailing whitespace
        key="${key%%=*}"
        key="${key%"${key##*[![:space:]]}"}"
        value="${value#*=}"
        value="${value#"${value%%[![:space:]]*}"}"
        value="${value%"${value##*[![:space:]]}"}"

        # Remove quotes if present
        value="${value#\"}"
        value="${value%\"}"
        value="${value#\'}"
        value="${value%\'}"

        [[ -z "$key" ]] && continue

        # Set variable
        case "$key" in
            WORKSPACE)
                WORKSPACE="$value"
                ;;
            PERSONAL_REMOTE_URL)
                PERSONAL_REMOTE_URL="$value"
                ;;
            WORK_REMOTE_URL)
            WORK_REMOTE_URL="$value"
                ;;
            LOCAL_BACKUP_REMOTE_URL)
                LOCAL_BACKUP_REMOTE_URL="$value"
                ;;
            LOCAL_BACKUP_REMOTE_NAME)
                LOCAL_BACKUP_REMOTE_NAME="$value"
                ;;
            ADMIN_REMOTE_URL)
                ADMIN_REMOTE_URL="$value"
                ;;
            DEFAULT_CLASSIFICATION)
                DEFAULT_CLASSIFICATION="$value"
                ;;
            DEFAULT_MIRROR_TO_PERSONAL)
                DEFAULT_MIRROR_TO_PERSONAL="$value"
                ;;
            ALLOW_ADMIN_AUDIT_LOCAL_BACKUP)
                ALLOW_ADMIN_AUDIT_LOCAL_BACKUP="$value"
                ;;
            AUTH_MODE)
                AUTH_MODE="$value"
                ;;
            WORK_GITHUB_TOKEN_ENV)
                WORK_GITHUB_TOKEN_ENV="$value"
                ;;
            PERSONAL_GITHUB_TOKEN_ENV)
                PERSONAL_GITHUB_TOKEN_ENV="$value"
                ;;
            ADMIN_GITHUB_TOKEN_ENV)
                ADMIN_GITHUB_TOKEN_ENV="$value"
                ;;
            NO_MIRROR_PATH_REGEX)
                NO_MIRROR_PATH_REGEX="$value"
                ;;
        esac
    done < "$CONFIG_FILE"
}

# Create template config
create_template_config() {
    cat > "$CONFIG_FILE" <<'EOF'
# JARVIS Git Router Configuration

# Workspace
WORKSPACE=~/Cursor_Projects

# Remote URLs (fill in your actual URLs)
PERSONAL_REMOTE_URL=git@github.com:<personal_user>/<personal_backup_repo>.git
WORK_REMOTE_URL=git@github.com:<work_org>/<work_repo_or_group>.git
LOCAL_BACKUP_REMOTE_URL=/path/to/local/full-backup.git
LOCAL_BACKUP_REMOTE_NAME=local_backup
ADMIN_REMOTE_URL=git@github.com:<company_org>/<admin_audit_repo_or_group>.git

# Default behaviors
DEFAULT_CLASSIFICATION=ASK   # ASK|PERSONAL|WORK|ADMIN_AUDIT
DEFAULT_MIRROR_TO_PERSONAL=false
ALLOW_ADMIN_AUDIT_LOCAL_BACKUP=false

# Credential routing
AUTH_MODE=SSH  # SSH|HTTPS_TOKEN

# If AUTH_MODE=HTTPS_TOKEN, use env var names from jarvis-credentials/credentials.env (single source):
WORK_GITHUB_TOKEN_ENV=GITHUB_WORK_TOKEN
PERSONAL_GITHUB_TOKEN_ENV=GITHUB_PERSONAL_ACCESS_TOKEN
ADMIN_GITHUB_TOKEN_ENV=GITHUB_ENTERPRISE_ADMIN_TOKEN

# Optional: enforce no-mirror patterns (regex, evaluated in bash)
NO_MIRROR_PATH_REGEX='(^|/)(work|client|internal|corp)(/|$)'
EOF
}

# Validate config
validate_config() {
    local missing=()

    [[ -z "${PERSONAL_REMOTE_URL:-}" ]] && missing+=("PERSONAL_REMOTE_URL")
    [[ -z "${WORK_REMOTE_URL:-}" ]] && missing+=("WORK_REMOTE_URL")
    [[ -z "${LOCAL_BACKUP_REMOTE_URL:-}" ]] && missing+=("LOCAL_BACKUP_REMOTE_URL")
    [[ -z "${ADMIN_REMOTE_URL:-}" ]] && missing+=("ADMIN_REMOTE_URL")

    if [[ ${#missing[@]} -gt 0 ]]; then
        log_error "Missing required config values: ${missing[*]}"
        exit $EXIT_CONFIG_NEEDED
    fi

    if [[ -n "${LOCAL_BACKUP_REMOTE_URL:-}" ]]; then
        if [[ "$LOCAL_BACKUP_REMOTE_URL" =~ github\.com|gitlab\.com|bitbucket\.org ]]; then
            log_error "LOCAL_BACKUP_REMOTE_URL must be internal-only (never GitHub/GitLab/Bitbucket)"
            exit $EXIT_CONFIG_NEEDED
        fi
        if [[ ! "$LOCAL_BACKUP_REMOTE_URL" =~ ^/ ]] && \
           [[ ! "$LOCAL_BACKUP_REMOTE_URL" =~ ^file:// ]] && \
           [[ ! "$LOCAL_BACKUP_REMOTE_URL" =~ ^ssh://internal(/|$) ]] && \
           [[ ! "$LOCAL_BACKUP_REMOTE_URL" =~ ^git@internal[^:]*: ]]; then
            log_error "LOCAL_BACKUP_REMOTE_URL must be an absolute path, file://, ssh://internal, or git@internal host"
            exit $EXIT_CONFIG_NEEDED
        fi
    fi

    if [[ "$AUTH_MODE" == "HTTPS_TOKEN" ]]; then
        case "${CLASSIFICATION:-}" in
            WORK)
                if [[ -z "${WORK_GITHUB_TOKEN_ENV:-}" ]] || [[ -z "${!WORK_GITHUB_TOKEN_ENV:-}" ]]; then
                    log_error "Missing token environment variable: ${WORK_GITHUB_TOKEN_ENV:-WORK_GITHUB_TOKEN_ENV}"
                    exit $EXIT_CONFIG_NEEDED
                fi
                ;;
            PERSONAL)
                if [[ -z "${PERSONAL_GITHUB_TOKEN_ENV:-}" ]] || [[ -z "${!PERSONAL_GITHUB_TOKEN_ENV:-}" ]]; then
                    log_error "Missing token environment variable: ${PERSONAL_GITHUB_TOKEN_ENV:-PERSONAL_GITHUB_TOKEN_ENV}"
                    exit $EXIT_CONFIG_NEEDED
                fi
                ;;
            ADMIN_AUDIT)
                if [[ -z "${ADMIN_GITHUB_TOKEN_ENV:-}" ]] || [[ -z "${!ADMIN_GITHUB_TOKEN_ENV:-}" ]]; then
                    log_error "Missing token environment variable: ${ADMIN_GITHUB_TOKEN_ENV:-ADMIN_GITHUB_TOKEN_ENV}"
                    exit $EXIT_CONFIG_NEEDED
                fi
                ;;
        esac
    fi
}

# Get token for HTTPS auth
get_token() {
    local classification="$1"
    local token_env

    case "$classification" in
        WORK)
            token_env="${WORK_GITHUB_TOKEN_ENV:-}"
            ;;
        PERSONAL)
            token_env="${PERSONAL_GITHUB_TOKEN_ENV:-}"
            ;;
        ADMIN_AUDIT)
            token_env="${ADMIN_GITHUB_TOKEN_ENV:-}"
            ;;
        *)
            log_error "Unknown classification: $classification"
            return 1
            ;;
    esac

    if [[ -z "$token_env" ]]; then
        log_error "No token environment variable configured for $classification"
        return 1
    fi

    echo "${!token_env}"
}

# Create GIT_ASKPASS script for HTTPS token auth
create_askpass_script() {
    local token="$1"
    TEMP_ASKPASS=$(mktemp)
    chmod 700 "$TEMP_ASKPASS"
    cat > "$TEMP_ASKPASS" <<EOF
#!/bin/sh
echo "$token"
EOF
    echo "$TEMP_ASKPASS"
}

# Convert remote URL for HTTPS token auth
convert_url_for_token() {
    local url="$1"
    # Convert git@github.com:user/repo.git to https://github.com/user/repo.git
    if [[ "$url" =~ git@([^:]+):(.+)\.git$ ]]; then
        echo "https://${BASH_REMATCH[1]}/${BASH_REMATCH[2]}.git"
    else
        echo "$url"
    fi
}

# Execute git command with appropriate auth
git_with_auth() {
    local classification="$1"
    shift
    local git_cmd=("$@")

    if [[ "$AUTH_MODE" == "HTTPS_TOKEN" ]]; then
        local token
        token=$(get_token "$classification")
        if [[ -z "$token" ]]; then
            return 1
        fi

        local askpass_script
        askpass_script=$(create_askpass_script "$token")
        GIT_ASKPASS="$askpass_script" GIT_TERMINAL_PROMPT=0 git "${git_cmd[@]}"
    else
        git "${git_cmd[@]}"
    fi
}

# Check if directory is a Git repo
is_git_repo() {
    local dir="$1"
    [[ -d "$dir/.git" ]] || git -C "$dir" rev-parse --git-dir &>/dev/null
}

# Detect projects in workspace
detect_projects() {
    local projects=()

    if [[ ! -d "$WORKSPACE" ]]; then
        log_error "Workspace does not exist: $WORKSPACE"
        exit $EXIT_ERROR
    fi

    for item in "$WORKSPACE"/*; do
        [[ ! -d "$item" ]] && continue
        local project_name=$(basename "$item")
        [[ "$project_name" == ".git" ]] && continue

        if is_git_repo "$item"; then
            projects+=("$item")
        elif [[ -f "$item/.git/config" ]] || [[ -f "$item/.git/config.worktree" ]]; then
            projects+=("$item")
        fi
    done

    printf '%s\n' "${projects[@]}"
}

# Load project metadata
load_project_metadata() {
    local project_dir="$1"
    local metadata_file="$project_dir/.jarvis-project.conf"

    CLASSIFICATION=""
    MIRROR_TO_PERSONAL=""

    if [[ -f "$metadata_file" ]]; then
        while IFS='=' read -r key value || [[ -n "$key" ]]; do
            # Skip comments and empty lines
            [[ "$key" =~ ^[[:space:]]*# ]] && continue
            [[ -z "${key// }" ]] && continue

            key="${key%%=*}"
            key="${key%"${key##*[![:space:]]}"}"
            value="${value#*=}"
            value="${value#"${value%%[![:space:]]*}"}"
            value="${value%"${value##*[![:space:]]}"}"

            [[ -z "$key" ]] && continue

            case "$key" in
                CLASSIFICATION)
                    CLASSIFICATION="$value"
                    ;;
                MIRROR_TO_PERSONAL)
                    MIRROR_TO_PERSONAL="$value"
                    ;;
            esac
        done < "$metadata_file"
    fi
}

# Save project metadata
save_project_metadata() {
    local project_dir="$1"
    local metadata_file="$project_dir/.jarvis-project.conf"

    cat > "$metadata_file" <<EOF
CLASSIFICATION=$CLASSIFICATION
MIRROR_TO_PERSONAL=$MIRROR_TO_PERSONAL
EOF
}

# Prompt for classification
prompt_classification() {
    local project_name="$1"

    if [[ "$NON_INTERACTIVE" == "true" ]]; then
        log_error "Classification must be explicitly declared at creation (non-interactive mode)"
        return 1
    fi

    echo "Classification for project: $project_name"
    echo "1) PERSONAL"
    echo "2) WORK"
    echo "3) ADMIN_AUDIT"
    read -p "Select [1-3]: " choice

    case "$choice" in
        1)
            CLASSIFICATION="PERSONAL"
            ;;
        2)
            CLASSIFICATION="WORK"
            ;;
        3)
            CLASSIFICATION="ADMIN_AUDIT"
            ;;
        *)
            log_error "Invalid choice"
            return 1
            ;;
    esac
}

# Prompt for mirror permission
prompt_mirror_permission() {
    local project_name="$1"
    local classification="$2"

    if [[ "$classification" == "ADMIN_AUDIT" ]] || [[ "$classification" == "WORK" ]]; then
        log_warn "⚠️  SECURITY WARNING: Enabling mirror for $classification project may exfiltrate code to local backup."
        if [[ "$NON_INTERACTIVE" == "true" ]] || [[ "$NO_CONFIRM" == "true" ]]; then
            MIRROR_TO_PERSONAL="false"
            return 0
        fi
        read -p "Enable mirror to local backup? [y/N]: " confirm
        if [[ "$confirm" =~ ^[Yy]$ ]]; then
            MIRROR_TO_PERSONAL="true"
        else
            MIRROR_TO_PERSONAL="false"
        fi
    else
        if [[ "$NON_INTERACTIVE" == "true" ]]; then
            MIRROR_TO_PERSONAL="$DEFAULT_MIRROR_TO_PERSONAL"
            return 0
        fi
        read -p "Enable mirror to local backup? [Y/n]: " confirm
        if [[ "$confirm" =~ ^[Nn]$ ]]; then
            MIRROR_TO_PERSONAL="false"
        else
            MIRROR_TO_PERSONAL="true"
        fi
    fi
}

# Check if path matches no-mirror regex
check_no_mirror_path() {
    local project_path="$1"

    if [[ -n "${NO_MIRROR_PATH_REGEX:-}" ]]; then
        if [[ "$project_path" =~ $NO_MIRROR_PATH_REGEX ]]; then
            return 0  # Matches, should not mirror
        fi
    fi
    return 1  # Does not match, can mirror
}

refuse_external_for_local_backup() {
    local remote_url="$1"
    if [[ "$remote_url" =~ github\.com|gitlab\.com|bitbucket\.org ]]; then
        log_critical "Refusing local_backup push to external SaaS: $remote_url"
        exit $EXIT_CONFIG_NEEDED
    fi
    if [[ ! "$remote_url" =~ ^/ ]] && \
       [[ ! "$remote_url" =~ ^file:// ]] && \
       [[ ! "$remote_url" =~ ^ssh://internal(/|$) ]] && \
       [[ ! "$remote_url" =~ ^git@internal[^:]*: ]]; then
        log_critical "Refusing local_backup push to non-internal URL: $remote_url"
        exit $EXIT_CONFIG_NEEDED
    fi
}

# Get expected remote URL for classification
get_remote_url() {
    local classification="$1"

    case "$classification" in
        PERSONAL)
            echo "$PERSONAL_REMOTE_URL"
            ;;
        WORK)
            echo "$WORK_REMOTE_URL"
            ;;
        ADMIN_AUDIT)
            echo "$ADMIN_REMOTE_URL"
            ;;
        *)
            log_error "Unknown classification: $classification"
            return 1
            ;;
    esac
}

# Ensure remotes are configured
ensure_remotes() {
    local project_dir="$1"
    local classification="$2"
    local expected_url

    expected_url=$(get_remote_url "$classification")
    if [[ "$AUTH_MODE" == "HTTPS_TOKEN" ]]; then
        expected_url=$(convert_url_for_token "$expected_url")
    fi

    # Check origin remote
    local current_origin
    current_origin=$(git -C "$project_dir" remote get-url origin 2>/dev/null || echo "")

    if [[ -z "$current_origin" ]]; then
        if [[ "$NO_CONFIRM" != "true" ]]; then
            log_info "Adding origin remote: $expected_url"
            git -C "$project_dir" remote add origin "$expected_url"
        else
            git -C "$project_dir" remote add origin "$expected_url"
        fi
    elif [[ "$current_origin" != "$expected_url" ]]; then
        log_warn "Origin remote mismatch for $(basename "$project_dir")"
        log_warn "  Current: $current_origin"
        log_warn "  Expected: $expected_url"
        if [[ "$NO_CONFIRM" != "true" ]]; then
            read -p "Update origin remote? [y/N]: " confirm
            if [[ "$confirm" =~ ^[Yy]$ ]]; then
                git -C "$project_dir" remote set-url origin "$expected_url"
            fi
        else
            git -C "$project_dir" remote set-url origin "$expected_url"
        fi
    fi

    # Check local_backup remote
    if [[ "$MIRROR_TO_PERSONAL" == "true" ]]; then
        local personal_url
        personal_url="$LOCAL_BACKUP_REMOTE_URL"
        if [[ "$AUTH_MODE" == "HTTPS_TOKEN" ]]; then
            personal_url=$(convert_url_for_token "$personal_url")
        fi

        local current_backup
        current_backup=$(git -C "$project_dir" remote get-url "$LOCAL_BACKUP_REMOTE_NAME" 2>/dev/null || echo "")

        if [[ -z "$current_backup" ]]; then
            git -C "$project_dir" remote add "$LOCAL_BACKUP_REMOTE_NAME" "$personal_url"
        elif [[ "$current_backup" != "$personal_url" ]]; then
            log_warn "Local backup remote mismatch for $(basename "$project_dir")"
            if [[ "$NO_CONFIRM" != "true" ]]; then
                read -p "Update local_backup remote? [y/N]: " confirm
                if [[ "$confirm" =~ ^[Yy]$ ]]; then
                    git -C "$project_dir" remote set-url "$LOCAL_BACKUP_REMOTE_NAME" "$personal_url"
                fi
            else
                git -C "$project_dir" remote set-url "$LOCAL_BACKUP_REMOTE_NAME" "$personal_url"
            fi
        fi
    else
        # Remove local_backup if it exists and mirroring is disabled
        if git -C "$project_dir" remote get-url "$LOCAL_BACKUP_REMOTE_NAME" &>/dev/null; then
            git -C "$project_dir" remote remove "$LOCAL_BACKUP_REMOTE_NAME" 2>/dev/null || true
        fi
    fi
}

# Check if repo is dirty
is_dirty() {
    local project_dir="$1"
    [[ -n "$(git -C "$project_dir" status --porcelain 2>/dev/null)" ]]
}

# Stash changes
stash_changes() {
    local project_dir="$1"
    git -C "$project_dir" stash push -m "jarvis_git_router auto-stash $(date +%Y-%m-%d-%H%M%S)"
}

# Initialize repo
init_repo() {
    local project_dir="$1"

    if is_git_repo "$project_dir"; then
        return 0
    fi

    log_info "Initializing Git repo: $(basename "$project_dir")"
    git -C "$project_dir" init -b main

    if [[ "$ALLOW_INITIAL_COMMIT" == "true" ]]; then
        if [[ -n "$(find "$project_dir" -mindepth 1 -maxdepth 1 ! -name '.git' ! -name '.jarvis-project.conf')" ]]; then
            git -C "$project_dir" add -A
            git -C "$project_dir" commit -m "Initial commit (jarvis_git_router)"
        fi
    fi
}

# Update project (fetch + fast-forward)
update_project() {
    local project_dir="$1"
    local classification="$2"

    log_info "Updating $(basename "$project_dir")..."

    # Fetch
    git_with_auth "$classification" -C "$project_dir" fetch --prune origin

    # Get current branch
    local current_branch
    current_branch=$(git -C "$project_dir" rev-parse --abbrev-ref HEAD 2>/dev/null || echo "")

    if [[ -z "$current_branch" ]]; then
        log_warn "No current branch, skipping update"
        return 0
    fi

    # Check if tracking branch exists
    local tracking_branch
    tracking_branch=$(git -C "$project_dir" rev-parse --abbrev-ref --symbolic-full-name "@{u}" 2>/dev/null || echo "")

    if [[ -z "$tracking_branch" ]]; then
        # Set upstream to remote default branch
        local default_branch
        default_branch=$(git_with_auth "$classification" -C "$project_dir" symbolic-ref refs/remotes/origin/HEAD 2>/dev/null | sed 's@^refs/remotes/origin/@@' || echo "main")
        git -C "$project_dir" branch --set-upstream-to="origin/$default_branch" "$current_branch" 2>/dev/null || true
        tracking_branch="origin/$default_branch"
    fi

    # Check if fast-forward is possible
    local local_commit remote_commit base_commit
    local_commit=$(git -C "$project_dir" rev-parse "$current_branch" 2>/dev/null || echo "")
    remote_commit=$(git -C "$project_dir" rev-parse "$tracking_branch" 2>/dev/null || echo "")

    if [[ -z "$local_commit" ]] || [[ -z "$remote_commit" ]]; then
        log_warn "Cannot determine commit status"
        return 0
    fi

    if [[ "$local_commit" == "$remote_commit" ]]; then
        log_info "  Already up to date"
        return 0
    fi

    # Check if fast-forward is possible
    base_commit=$(git -C "$project_dir" merge-base "$local_commit" "$remote_commit" 2>/dev/null || echo "")

    if [[ "$base_commit" == "$local_commit" ]]; then
        # Fast-forward possible
        git -C "$project_dir" merge --ff-only "$tracking_branch"
        log_info "  Fast-forwarded to $tracking_branch"
    else
        log_error "  Branch has diverged. Local: $local_commit, Remote: $remote_commit"
        log_error "  Manual intervention required. Run: git merge or git rebase"
        return $EXIT_USER_ACTION
    fi
}

# Push to upstream
push_to_upstream() {
    local project_dir="$1"
    local classification="$2"

    if [[ "$classification" == "ADMIN_AUDIT" ]]; then
        log_warn "Skipping push for ADMIN_AUDIT project: $(basename "$project_dir")"
        log_audit "Push blocked for ADMIN_AUDIT project: $(basename "$project_dir") (read-only enforcement)"
        return 0
    fi

    log_info "Pushing $(basename "$project_dir") to upstream..."

    local current_branch
    current_branch=$(git -C "$project_dir" rev-parse --abbrev-ref HEAD 2>/dev/null || echo "")

    if [[ -z "$current_branch" ]]; then
        log_warn "  No current branch"
        return 0
    fi

    git_with_auth "$classification" -C "$project_dir" push origin "$current_branch"
    log_info "  Pushed $current_branch to origin"
}

# Mirror to local backup
mirror_to_personal() {
    local project_dir="$1"
    local classification="$2"

    if [[ "$MIRROR_TO_PERSONAL" != "true" ]]; then
        log_info "Mirroring disabled for $(basename "$project_dir")"
        return 0
    fi

    if [[ "$classification" == "ADMIN_AUDIT" ]] && [[ "$ALLOW_ADMIN_AUDIT_LOCAL_BACKUP" != "true" ]]; then
        log_warn "ADMIN_AUDIT is read-only; local_backup push blocked: $(basename "$project_dir")"
        log_audit "Local backup push blocked for ADMIN_AUDIT project: $(basename "$project_dir")"
        return 0
    fi

    if ! git -C "$project_dir" remote get-url "$LOCAL_BACKUP_REMOTE_NAME" &>/dev/null; then
        log_warn "Local backup remote not configured for $(basename "$project_dir")"
        return 0
    fi

    log_info "Mirroring $(basename "$project_dir") to local backup..."

    local current_branch
    current_branch=$(git -C "$project_dir" rev-parse --abbrev-ref HEAD 2>/dev/null || echo "")

    if [[ -z "$current_branch" ]]; then
        log_warn "  No current branch"
        return 0
    fi

    local backup_url
    backup_url=$(git -C "$project_dir" remote get-url "$LOCAL_BACKUP_REMOTE_NAME")
    refuse_external_for_local_backup "$backup_url"
    git_with_auth "PERSONAL" -C "$project_dir" push "$LOCAL_BACKUP_REMOTE_NAME" "$current_branch"
    log_info "  Mirrored $current_branch to ${LOCAL_BACKUP_REMOTE_NAME}"
}

# Process single project
process_project() {
    local project_dir="$1"
    local project_name=$(basename "$project_dir")

    log_info "Processing project: $project_name"

    if [[ "$OPERATION" == "scan" ]]; then
        load_project_metadata "$project_dir"
        local class_display="${CLASSIFICATION:-UNCLASSIFIED}"
        local remotes
        remotes=$(git -C "$project_dir" remote -v 2>/dev/null || true)
        echo "  $project_name: $class_display (mirror=${MIRROR_TO_PERSONAL:-unset})"
        if [[ -n "$remotes" ]]; then
            echo "$remotes"
        else
            echo "  (no remotes)"
        fi
        return 0
    fi

    # Initialize if needed
    if ! is_git_repo "$project_dir"; then
        if [[ "$INIT_MISSING" == "true" ]]; then
            init_repo "$project_dir"
        else
            log_warn "Skipping non-Git directory: $project_name"
            return 0
        fi
    fi

    # Load or prompt for metadata
    load_project_metadata "$project_dir"

    if [[ -z "$CLASSIFICATION" ]]; then
        if [[ "$NON_INTERACTIVE" == "true" ]]; then
            log_error "Missing .jarvis-project.conf for $project_name (non-interactive mode)"
            return $EXIT_CONFIG_NEEDED
        fi
        if ! prompt_classification "$project_name"; then
            log_error "Failed to determine classification for $project_name"
            return $EXIT_USER_ACTION
        fi
    fi

    if [[ -z "$MIRROR_TO_PERSONAL" ]]; then
        if ! prompt_mirror_permission "$project_name" "$CLASSIFICATION"; then
            log_error "Failed to determine mirror permission for $project_name"
            return $EXIT_USER_ACTION
        fi
    fi

    if [[ "$CLASSIFICATION" == "ADMIN_AUDIT" ]] && [[ "$ALLOW_ADMIN_AUDIT_LOCAL_BACKUP" != "true" ]]; then
        MIRROR_TO_PERSONAL="false"
    fi

    # Check no-mirror path regex
    if check_no_mirror_path "$project_dir"; then
        if [[ "$MIRROR_TO_PERSONAL" == "true" ]]; then
            log_warn "Path matches NO_MIRROR_PATH_REGEX, disabling mirror"
            MIRROR_TO_PERSONAL="false"
        fi
    fi

    # Save metadata
    save_project_metadata "$project_dir"
    log_audit "Project classified: ${project_name} -> ${CLASSIFICATION}, mirror=${MIRROR_TO_PERSONAL}"

    # Validate config for this classification
    local old_classification="${CLASSIFICATION:-}"
    CLASSIFICATION="$CLASSIFICATION"
    validate_config
    CLASSIFICATION="$old_classification"

    # Ensure remotes
    ensure_remotes "$project_dir" "$CLASSIFICATION"
    log_audit "Remotes configured for: ${project_name} (${CLASSIFICATION})"

    # Check if dirty
    if is_dirty "$project_dir"; then
        if [[ "$STASH" == "true" ]]; then
            stash_changes "$project_dir"
        else
            log_error "Repository is dirty: $project_name"
            log_error "Use --stash to stash changes automatically"
            return $EXIT_USER_ACTION
        fi
    fi

    # Execute operation
    case "$OPERATION" in
        scan)
            echo "  $project_name: $CLASSIFICATION (mirror=$MIRROR_TO_PERSONAL)"
            ;;
        update)
            update_project "$project_dir" "$CLASSIFICATION" || return $?
            ;;
        push)
            push_to_upstream "$project_dir" "$CLASSIFICATION" || return $?
            ;;
        mirror)
            mirror_to_personal "$project_dir" "$CLASSIFICATION" || return $?
            ;;
    esac

    return 0
}

# ============================================================================
# Main Function
# ============================================================================

main() {
    log_info "Starting ${SCRIPT_NAME}"
    log_info "JARVIS_ROOT: ${JARVIS_ROOT}"
    log_info "Log file: ${LOG_FILE}"
    log_audit "Git router operation initiated: ${OPERATION}"

    parse_args "$@"
    load_config
    WORKSPACE="${WORKSPACE/#\~/$HOME}"
    validate_config

    log_info "JARVIS Git Router - Operation: $OPERATION"
    log_info "Workspace: $WORKSPACE"
    log_audit "Workspace: ${WORKSPACE}, Auth mode: ${AUTH_MODE}"

    local projects
    mapfile -t projects < <(detect_projects)

    if [[ ${#projects[@]} -eq 0 ]]; then
        log_warn "No projects detected in workspace"
        log_audit "No projects found in workspace: ${WORKSPACE}"
        exit $EXIT_OK
    fi

    log_info "Detected ${#projects[@]} project(s)"
    log_audit "Projects detected: ${#projects[@]}"

    local errors=0
    local processed=0
    local skipped=0

    for project in "${projects[@]}"; do
        if process_project "$project"; then
            ((processed++))
        else
            local status=$?
            if [[ $status -eq $EXIT_CONFIG_NEEDED ]]; then
                exit $EXIT_CONFIG_NEEDED
            fi
            ((errors++))
            ((skipped++))
        fi
    done

    log_info "Summary: ${processed} processed, ${skipped} skipped, ${errors} errors"
    log_audit "Operation complete: ${processed} processed, ${skipped} skipped, ${errors} errors"

    if [[ $errors -gt 0 ]]; then
        exit $EXIT_USER_ACTION
    fi

    exit $EXIT_OK
}

# ============================================================================
# Script Entry Point
# ============================================================================

# Initialize logging
log_info "=========================================="
log_info "JARVIS Git Router v1.0.0"
log_info "Framework: JARVIS Automation"
log_info "Compliance: NIST CSF 2.0"
log_info "=========================================="

# Run main
main "$@"

# ============================================================================
# TEST NOTES (JARVIS Framework Testing Requirements)
# ============================================================================
#
# Setup template config:
#   mkdir -p ~/.config/jarvis
#   ./Automation/jarvis_git_router.sh  # Will create template and exit
#   # Edit ~/.config/jarvis/git-router.conf with real values
#
# Create three test repos:
#   mkdir -p ~/Cursor_Projects/{test-personal,test-work,test-admin}
#   cd ~/Cursor_Projects/test-personal && git init -b main && echo "personal" > README && git add . && git commit -m "init"
#   cd ~/Cursor_Projects/test-work && git init -b main && echo "work" > README && git add . && git commit -m "init"
#   cd ~/Cursor_Projects/test-admin && git init -b main && echo "admin" > README && git add . && git commit -m "init"
#
# Test scan:
#   ./Automation/jarvis_git_router.sh --scan
#
# Test update:
#   ./Automation/jarvis_git_router.sh --update
#
# Test push:
#   ./Automation/jarvis_git_router.sh --push
#
# Test mirror:
#   ./Automation/jarvis_git_router.sh --mirror
#
# Test token mode with missing env vars:
#   # Set AUTH_MODE=HTTPS_TOKEN in config
#   # Ensure jarvis-credentials/credentials.env has GITHUB_WORK_TOKEN (single source)
#   ./Automation/jarvis_git_router.sh --update  # Should exit with code 3
#
# Test admin_audit read-only:
#   # Classify test-admin as ADMIN_AUDIT
#   ./Automation/jarvis_git_router.sh --push  # Should skip test-admin with warning
#
# Test audit logging:
#   # Check audit logs after operations
#   cat ~/Cursor_Projects/JARVIS/Shared-Outputs/logs/audit/jarvis_git_router_*.log
#
# Test secret redaction:
#   # Operations with tokens should show [REDACTED] in logs
#   # Verify no tokens appear in log files
#   grep -i "token\|secret\|password" ~/Cursor_Projects/JARVIS/Shared-Outputs/logs/operations/jarvis_git_router_*.log
#
# Integration with git-repo-inventory.py:
#   # Run inventory first to discover repos
#   python3 Automation/git-repo-inventory.py --out /tmp/inventory.md
#   # Then use router to manage them
#   ./Automation/jarvis_git_router.sh --scan
