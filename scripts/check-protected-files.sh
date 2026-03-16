#!/bin/bash
#
# check-protected-files.sh
# JARVIS Protected Files Enforcement Script
#
# Purpose: Blocks commits to protected files unless PROTECTED_CHANGE_APPROVED flag is set
# Usage: Run before committing, or install as git pre-commit hook
#
# Protected files are defined in .cursorrules and include:
# - .cursorrules (root and project-specific)
# - project-config.yaml (all project configuration files)
# - synchronizations/*.yaml
# - Integrations/synchronization-engine/*
# - Automation/*.py
# - Shared-Outputs/multi-agent-prd.md, qa-validation-framework.md, etc.
# - RiskRegister/risk-register.md
# - Integrations/synchronization-dsl/*
# - Integrations/project-template.yaml
#
# Exit codes:
#   0 - Success (no protected files changed, or approved)
#   1 - Error (protected files changed without approval)
#   2 - Script error

set -euo pipefail

# Colors for output
RED='\033[0;31m'
YELLOW='\033[1;33m'
GREEN='\033[0;32m'
NC='\033[0m' # No Color

# Get the repository root (assuming script is in scripts/ directory)
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

# Protected file patterns (relative to repo root)
PROTECTED_PATTERNS=(
    ".cursorrules"
    "**/.cursorrules"
    "**/project-config.yaml"
    "**/synchronizations/*.yaml"
    "Integrations/synchronization-engine/**"
    "Automation/*.py"
    "Shared-Outputs/multi-agent-prd.md"
    "Shared-Outputs/qa-validation-framework.md"
    "Shared-Outputs/jarvis-identity-update.md"
    "Integrations/project-template.yaml"
    "Integrations/synchronization-dsl/**"
    "RiskRegister/risk-register.md"
)

# Check if PROTECTED_CHANGE_APPROVED environment variable is set
if [[ "${PROTECTED_CHANGE_APPROVED:-}" == "TRUE" ]]; then
    echo -e "${GREEN}✓ PROTECTED_CHANGE_APPROVED flag is set. Allowing protected file changes.${NC}"
    exit 0
fi

# Function to check if a file matches any protected pattern
matches_protected_pattern() {
    local file="$1"
    local file_rel="${file#$REPO_ROOT/}"

    for pattern in "${PROTECTED_PATTERNS[@]}"; do
        # Convert glob pattern to regex for matching
        local regex_pattern="${pattern}"
        regex_pattern="${regex_pattern//\*\*/.*}"
        regex_pattern="${regex_pattern//\*/[^/]*}"
        regex_pattern="^${regex_pattern}$"

        if [[ "$file_rel" =~ $regex_pattern ]]; then
            return 0
        fi
    done

    return 1
}

# Get list of changed files
# If running as git hook, use git diff; otherwise check current working directory
if git rev-parse --git-dir > /dev/null 2>&1; then
    # We're in a git repository
    if [[ -n "${GIT_INDEX_FILE:-}" ]] || git diff --cached --quiet 2>/dev/null; then
        # Pre-commit hook: check staged files
        CHANGED_FILES=$(git diff --cached --name-only --diff-filter=ACM 2>/dev/null || true)
    else
        # Post-commit or manual run: check working directory
        CHANGED_FILES=$(git diff --name-only --diff-filter=ACM 2>/dev/null || true)
    fi
else
    # Not a git repository, check all files in repo (for manual validation)
    echo -e "${YELLOW}⚠ Not in a git repository. Checking all files in repository.${NC}"
    CHANGED_FILES=$(find "$REPO_ROOT" -type f | sed "s|^$REPO_ROOT/||")
fi

# Check each changed file
VIOLATIONS=()
while IFS= read -r file; do
    [[ -z "$file" ]] && continue

    # Convert to absolute path
    if [[ "$file" = /* ]]; then
        abs_file="$file"
    else
        abs_file="$REPO_ROOT/$file"
    fi

    # Check if file exists (might be deleted)
    if [[ ! -e "$abs_file" ]]; then
        continue
    fi

    # Check if file matches protected pattern
    if matches_protected_pattern "$abs_file"; then
        VIOLATIONS+=("$file")
    fi
done <<< "$CHANGED_FILES"

# Report results
if [[ ${#VIOLATIONS[@]} -eq 0 ]]; then
    echo -e "${GREEN}✓ No protected files modified.${NC}"
    exit 0
else
    echo -e "${RED}✗ ERROR: Protected files modified without approval!${NC}"
    echo ""
    echo -e "${RED}The following protected files have been modified:${NC}"
    for file in "${VIOLATIONS[@]}"; do
        echo -e "  ${RED}•${NC} $file"
    done
    echo ""
    echo -e "${YELLOW}To allow these changes, you must:${NC}"
    echo "  1. Follow the approval workflow in .cursorrules (Protected Files section)"
    echo "  2. Get JARVIS (PM) approval"
    echo "  3. Set PROTECTED_CHANGE_APPROVED=TRUE before committing"
    echo ""
    echo -e "${YELLOW}Example:${NC}"
    echo "  export PROTECTED_CHANGE_APPROVED=TRUE"
    echo "  git commit ..."
    echo ""
    echo -e "${RED}Violations will be logged in Risk Register.${NC}"
    exit 1
fi
