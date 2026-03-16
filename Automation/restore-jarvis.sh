#!/usr/bin/env bash
# ============================================================================
# JARVIS Restore Script (v2.0 — patched 2026-03-01)
# Restores a full JARVIS backup including credentials, secrets, APIs, tokens
#
# Fixes applied (see PRD-BACKUP-RESTORE-001):
#   BUG-01: cp -a preserves dotfiles (.cursorrules, .cursor/)
#   BUG-02: mkdir -p for fabric-mcp-server before copy
#   BUG-03: Structured logging to Shared-Outputs/logs/
#   BUG-04: Post-restore validation with 14 checks
#   BUG-05: Error accumulation instead of abort-on-first
#   BUG-06: Dynamic source-user detection for path adjustment
#
# Usage: ./restore-jarvis.sh [BACKUP_DIR] [TARGET_DIR]
#   BACKUP_DIR: Location of backup (default: ./jarvis-backup-*)
#   TARGET_DIR: Where to restore JARVIS (default: ~/Cursor_Projects/JARVIS)
#
# Exit codes:
#   0 = All components restored, validation passed
#   1 = Critical failure — restore aborted
#   2 = Restore completed with errors
#   3 = Restore completed but validation failed
# ============================================================================

set -uo pipefail

# ============================================================================
# Configuration
# ============================================================================

SCRIPT_NAME="$(basename "${BASH_SOURCE[0]}" .sh)"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

ERROR_COUNT=0
WARN_COUNT=0
RESTORED_COMPONENTS=()
FAILED_COMPONENTS=()

# ============================================================================
# Logging (BUG-03 fix: structured logging to file + console)
# ============================================================================

_init_logging() {
    local target_root="${1:-}"
    if [[ -n "${target_root}" && -d "${target_root}" ]]; then
        LOG_DIR="${target_root}/Shared-Outputs/logs"
    else
        LOG_DIR="/tmp"
    fi
    mkdir -p "${LOG_DIR}" "${LOG_DIR}/errors" "${LOG_DIR}/audit" 2>/dev/null || LOG_DIR="/tmp"
    LOG_FILE="${LOG_DIR}/${SCRIPT_NAME}_$(date +%Y%m%d_%H%M%S).log"
    ERROR_LOG="${LOG_DIR}/errors/${SCRIPT_NAME}_$(date +%Y%m%d_%H%M%S).log"
    AUDIT_LOG="${LOG_DIR}/audit/${SCRIPT_NAME}_$(date +%Y%m%d_%H%M%S).log"
    touch "${LOG_FILE}" "${ERROR_LOG}" "${AUDIT_LOG}" 2>/dev/null || true
}

log() {
    local level="$1"; shift
    local message="$*"
    local timestamp
    timestamp=$(date '+%Y-%m-%d %H:%M:%S')
    local entry="[${timestamp}] [${level}] ${message}"

    echo "${entry}" >> "${LOG_FILE}" 2>/dev/null || true

    if [[ "${level}" == "ERROR" || "${level}" == "CRITICAL" ]]; then
        echo "${entry}" >> "${ERROR_LOG}" 2>/dev/null || true
    fi

    echo "${entry}" >> "${AUDIT_LOG}" 2>/dev/null || true

    case "${level}" in
        CRITICAL) echo -e "${RED}${entry}${NC}" ;;
        ERROR)    echo -e "${RED}${entry}${NC}" ;;
        WARN)     echo -e "${YELLOW}${entry}${NC}" ;;
        INFO)     echo -e "${GREEN}${entry}${NC}" ;;
        DEBUG)    ;; # silent on console
    esac
}

log_info()     { log "INFO" "$@"; }
log_warn()     { log "WARN" "$@"; ((WARN_COUNT++)) || true; }
log_error()    { log "ERROR" "$@"; ((ERROR_COUNT++)) || true; }
log_critical() { log "CRITICAL" "$@"; }

# ============================================================================
# Error Handling (BUG-05 fix: accumulate, don't abort on non-critical)
# ============================================================================

cleanup() {
    local exit_code=$?
    echo ""
    echo "============================================"
    if [[ ${ERROR_COUNT} -eq 0 && ${exit_code} -eq 0 ]]; then
        log_info "Restore completed successfully"
    elif [[ ${exit_code} -eq 1 ]]; then
        log_critical "Restore ABORTED due to critical failure"
    else
        log_error "Restore completed with ${ERROR_COUNT} error(s) and ${WARN_COUNT} warning(s)"
    fi
    log_info "Log file: ${LOG_FILE:-/dev/null}"
    log_info "Error log: ${ERROR_LOG:-/dev/null}"
    echo "============================================"
}

trap 'cleanup' EXIT

# ============================================================================
# Helper: copy preserving dotfiles (BUG-01 fix)
# ============================================================================

copy_tree() {
    local src="$1"
    local dest="$2"
    mkdir -p "${dest}"
    # cp -a with trailing /. copies ALL contents including dotfiles
    cp -a "${src}/." "${dest}/" 2>>"${ERROR_LOG}"
}

# ============================================================================
# Parse arguments
# ============================================================================

BACKUP_DIR="${1:-}"
TARGET_ROOT="${2:-${HOME}/Cursor_Projects/JARVIS}"

if [[ -z "${BACKUP_DIR}" ]]; then
    if ls -d "${SCRIPT_DIR}"/jarvis-backup-* >/dev/null 2>&1; then
        BACKUP_DIR=$(ls -td "${SCRIPT_DIR}"/jarvis-backup-* 2>/dev/null | head -1)
    elif ls -d "$(dirname "${SCRIPT_DIR}")"/jarvis-backup-* >/dev/null 2>&1; then
        BACKUP_DIR=$(ls -td "$(dirname "${SCRIPT_DIR}")"/jarvis-backup-* 2>/dev/null | head -1)
    elif [[ -d "${HOME}/Cursor_Projects/JARVIS-backup" ]]; then
        BACKUP_DIR="${HOME}/Cursor_Projects/JARVIS-backup"
    else
        echo -e "${RED}Error: Could not find backup directory${NC}"
        echo "Usage: $0 [BACKUP_DIR] [TARGET_DIR]"
        exit 1
    fi
fi

BACKUP_DIR="$(cd "${BACKUP_DIR}" && pwd)"
mkdir -p "${TARGET_ROOT}"
TARGET_ROOT="$(cd "${TARGET_ROOT}" && pwd)"
CURSOR_DOT_DIR="${HOME}/.cursor"

# Initialize logging — try target first, fall back to /tmp
_init_logging "${TARGET_ROOT}"

log_info "============================================"
log_info "JARVIS Full Restore v2.0"
log_info "============================================"
log_info "Backup: ${BACKUP_DIR}"
log_info "Target: ${TARGET_ROOT}"
log_info "User: $(whoami)"
log_info "Host: $(hostname)"
log_info "Date: $(date -Iseconds)"

# ============================================================================
# Validate backup structure
# ============================================================================

if [[ ! -f "${BACKUP_DIR}/backup-metadata.json" ]]; then
    log_critical "Invalid backup directory (missing backup-metadata.json)"
    exit 1
fi

BACKUP_PERSONAL="False"
SOURCE_USER="unknown"
if command -v python3 >/dev/null 2>&1; then
    BACKUP_PERSONAL=$(python3 -c "
import json, sys
m = json.load(open('${BACKUP_DIR}/backup-metadata.json'))
print(m.get('backup_personal', False))
" 2>/dev/null || echo "False")
    SOURCE_USER=$(python3 -c "
import json, sys
m = json.load(open('${BACKUP_DIR}/backup-metadata.json'))
print(m.get('source_user', 'unknown'))
" 2>/dev/null || echo "unknown")
fi

log_info "Backup mode: ${BACKUP_PERSONAL}"
log_info "Source user: ${SOURCE_USER}"

# ============================================================================
# Backup existing JARVIS
# ============================================================================

if [[ -d "${TARGET_ROOT}" ]] && [[ "$(ls -A "${TARGET_ROOT}" 2>/dev/null)" ]]; then
    BACKUP_TIMESTAMP=$(date +%Y%m%d_%H%M%S)
    BACKUP_OLD="${TARGET_ROOT}.backup.${BACKUP_TIMESTAMP}"
    log_info "Backing up existing JARVIS to ${BACKUP_OLD}"
    if mv "${TARGET_ROOT}" "${BACKUP_OLD}"; then
        RESTORED_COMPONENTS+=("pre-backup")
        log_info "Existing JARVIS preserved"
        # Re-init logging since target was moved
        mkdir -p "${TARGET_ROOT}"
        _init_logging "${TARGET_ROOT}"
    else
        log_error "Failed to backup existing JARVIS"
        FAILED_COMPONENTS+=("pre-backup")
    fi
fi

mkdir -p "${TARGET_ROOT}"
mkdir -p "${CURSOR_DOT_DIR}"

# Re-init logging into the (now-existing) target
_init_logging "${TARGET_ROOT}"

# ============================================================================
# Restore JARVIS core (BUG-01 fix: copy_tree preserves dotfiles)
# ============================================================================

log_info "Restoring JARVIS core..."
if [[ -d "${BACKUP_DIR}/jarvis-core" ]]; then
    if copy_tree "${BACKUP_DIR}/jarvis-core" "${TARGET_ROOT}"; then
        RESTORED_COMPONENTS+=("jarvis-core")
        log_info "  jarvis-core restored (including dotfiles)"
    else
        log_error "  Failed to restore jarvis-core"
        FAILED_COMPONENTS+=("jarvis-core")
    fi
else
    log_warn "  jarvis-core not found in backup"
fi

# ============================================================================
# Restore PAI core
# ============================================================================

log_info "Restoring PAI core..."
if [[ -d "${BACKUP_DIR}/pai-core" ]]; then
    mkdir -p "${TARGET_ROOT}/Integrations/PAI"
    if copy_tree "${BACKUP_DIR}/pai-core" "${TARGET_ROOT}/Integrations/PAI"; then
        RESTORED_COMPONENTS+=("pai-core")
        log_info "  PAI core restored"
    else
        log_error "  Failed to restore PAI core"
        FAILED_COMPONENTS+=("pai-core")
    fi

    if [[ -d "${BACKUP_DIR}/pai-core/pai-mcp-server" ]]; then
        if cp -a "${BACKUP_DIR}/pai-core/pai-mcp-server" "${TARGET_ROOT}/"; then
            log_info "  PAI MCP server restored"
        else
            log_error "  Failed to restore PAI MCP server"
        fi
    fi
else
    log_warn "  pai-core not found in backup"
fi

# ============================================================================
# Restore Fabric core (BUG-02 fix: mkdir -p target BEFORE copy)
# ============================================================================

log_info "Restoring Fabric core..."
if [[ -d "${BACKUP_DIR}/fabric-core" ]]; then
    mkdir -p "${TARGET_ROOT}/Integrations/fabric-mcp-server"
    if copy_tree "${BACKUP_DIR}/fabric-core" "${TARGET_ROOT}/Integrations/fabric-mcp-server"; then
        RESTORED_COMPONENTS+=("fabric-core")
        log_info "  Fabric core restored"
    else
        log_error "  Failed to restore Fabric core"
        FAILED_COMPONENTS+=("fabric-core")
    fi
else
    log_warn "  fabric-core not found in backup"
fi

# ============================================================================
# Restore MCP servers
# ============================================================================

log_info "Restoring MCP servers..."
if [[ -d "${BACKUP_DIR}/mcp-servers" ]]; then
    for server_dir in "${BACKUP_DIR}/mcp-servers"/*; do
        if [[ -d "${server_dir}" ]]; then
            server_name=$(basename "${server_dir}")
            if cp -a "${server_dir}" "${TARGET_ROOT}/${server_name}"; then
                RESTORED_COMPONENTS+=("mcp:${server_name}")
                log_info "  ${server_name} restored"
            else
                log_error "  Failed to restore ${server_name}"
                FAILED_COMPONENTS+=("mcp:${server_name}")
            fi
        fi
    done
else
    log_warn "  mcp-servers not found in backup"
fi

# ============================================================================
# Restore MCP integrations
# ============================================================================

log_info "Restoring MCP integrations..."
if [[ -d "${BACKUP_DIR}/mcp-integrations" ]]; then
    mkdir -p "${TARGET_ROOT}/Integrations"
    for integration_dir in "${BACKUP_DIR}/mcp-integrations"/*; do
        if [[ -d "${integration_dir}" ]]; then
            integration_name=$(basename "${integration_dir}")
            if cp -a "${integration_dir}" "${TARGET_ROOT}/Integrations/${integration_name}"; then
                RESTORED_COMPONENTS+=("integration:${integration_name}")
                log_info "  ${integration_name} restored"
            else
                log_error "  Failed to restore ${integration_name}"
                FAILED_COMPONENTS+=("integration:${integration_name}")
            fi
        fi
    done
else
    log_warn "  mcp-integrations not found in backup"
fi

# ============================================================================
# Restore credentials and secrets (if personal backup)
# ============================================================================

if [[ "${BACKUP_PERSONAL}" == "True" ]]; then
    log_info "Restoring credentials and secrets..."

    if [[ -d "${BACKUP_DIR}/credentials/jarvis-credentials" ]]; then
        if cp -a "${BACKUP_DIR}/credentials/jarvis-credentials" "${TARGET_ROOT}/"; then
            log_info "  jarvis-credentials restored"
        else
            log_error "  Failed to restore jarvis-credentials"
        fi
    fi

    if [[ -f "${BACKUP_DIR}/credentials/mcp-master.json" ]]; then
        mkdir -p "${TARGET_ROOT}/Integrations/mcp-harness"
        cp "${BACKUP_DIR}/credentials/mcp-master.json" \
           "${TARGET_ROOT}/Integrations/mcp-harness/mcp-master.json" && \
            log_info "  mcp-master.json restored" || \
            log_error "  Failed to restore mcp-master.json"
    fi

    if [[ -d "${BACKUP_DIR}/credentials/mcp-profiles" ]]; then
        mkdir -p "${TARGET_ROOT}/Integrations/mcp-harness/profiles"
        cp -a "${BACKUP_DIR}/credentials/mcp-profiles"/. \
              "${TARGET_ROOT}/Integrations/mcp-harness/profiles/" && \
            log_info "  mcp-harness/profiles restored" || \
            log_error "  Failed to restore mcp-harness/profiles"
    fi

    if [[ -f "${TARGET_ROOT}/Integrations/mcp-harness/profiles/mcp-communication.json" ]]; then
        log_info "  Extracting tokens from mcp-communication.json profiles..."
        python3 << 'PYTHON_EXTRACT_TOKENS' 2>>"${ERROR_LOG}" || log_warn "  Token extraction from profiles failed (non-fatal)"
import json
import os

profiles_path = os.path.expanduser("~/Cursor_Projects/JARVIS/Integrations/mcp-harness/profiles/mcp-communication.json")
mcp_config_path = os.path.expanduser("~/.cursor/mcp.json")
jarvis_root = os.path.expanduser("~/Cursor_Projects/JARVIS")

with open(profiles_path, 'r') as f:
    profiles_data = json.load(f)

if os.path.exists(mcp_config_path):
    with open(mcp_config_path, 'r') as f:
        mcp_config = json.load(f)
else:
    mcp_config = {"mcpServers": {}}

profile_servers = profiles_data.get("mcpServers", {})
for server_name, server_config in profile_servers.items():
    env_vars = server_config.get("env", {})
    if not env_vars:
        continue
    if server_name not in mcp_config["mcpServers"]:
        if server_name == "slack":
            mcp_config["mcpServers"][server_name] = {
                "command": "npx",
                "args": ["-y", "tsx", f"{jarvis_root}/slack-mcp-server/index.ts"],
                "description": "Slack MCP Server",
                "env": {}
            }
        elif server_name == "quickbase":
            mcp_config["mcpServers"][server_name] = {
                "command": "npx",
                "args": ["-y", "tsx", f"{jarvis_root}/quickbase-mcp-server/index.ts"],
                "description": "QuickBase MCP Server",
                "env": {}
            }
        else:
            mcp_config["mcpServers"][server_name] = {
                "command": "npx",
                "args": ["-y", "tsx", f"{jarvis_root}/{server_name}-mcp-server/index.ts"],
                "env": {}
            }
    if "env" not in mcp_config["mcpServers"][server_name]:
        mcp_config["mcpServers"][server_name]["env"] = {}
    for key, value in env_vars.items():
        if value:
            mcp_config["mcpServers"][server_name]["env"][key] = value

os.makedirs(os.path.dirname(mcp_config_path), exist_ok=True)
with open(mcp_config_path, 'w') as f:
    json.dump(mcp_config, f, indent=2)
print("Tokens extracted and merged")
PYTHON_EXTRACT_TOKENS
    fi

    if [[ -f "${BACKUP_DIR}/credentials/mcp.json.home" ]]; then
        log_info "  Merging additional tokens from source MCP config..."
        export JARVIS_BACKUP_DIR="${BACKUP_DIR}"
        python3 << 'PYTHON_MERGE' 2>>"${ERROR_LOG}" || log_warn "  MCP config merge failed (non-fatal)"
import json
import os

backup_dir = os.environ.get("JARVIS_BACKUP_DIR", "")
source_config_path = os.path.join(backup_dir, "credentials", "mcp.json.home")
target_config_path = os.path.expanduser("~/.cursor/mcp.json")
jarvis_root = os.path.expanduser("~/Cursor_Projects/JARVIS")

with open(source_config_path, 'r') as f:
    source_config = json.load(f)

if os.path.exists(target_config_path):
    with open(target_config_path, 'r') as f:
        target_config = json.load(f)
else:
    target_config = {"mcpServers": {}}

if "mcpServers" in source_config:
    for server_name, server_config in source_config["mcpServers"].items():
        if server_name not in target_config.get("mcpServers", {}):
            new_config = json.loads(json.dumps(server_config))
            if "args" in new_config:
                new_config["args"] = [
                    arg.replace("/home/augustine", jarvis_root) if isinstance(arg, str) else arg
                    for arg in new_config["args"]
                ]
            target_config.setdefault("mcpServers", {})[server_name] = new_config
        else:
            if "env" in server_config:
                target_env = target_config["mcpServers"][server_name].setdefault("env", {})
                for key, value in server_config["env"].items():
                    if value and not target_env.get(key):
                        target_env[key] = value

os.makedirs(os.path.dirname(target_config_path), exist_ok=True)
with open(target_config_path, 'w') as f:
    json.dump(target_config, f, indent=2)
print("Additional tokens merged")
PYTHON_MERGE
    fi

    RESTORED_COMPONENTS+=("credentials")
    log_info "  Credentials restore complete"
else
    log_info "Skipping credentials (not a personal backup)"
fi

# ============================================================================
# Restore MCP configuration (BUG-06 fix: dynamic source-user detection)
# ============================================================================

log_info "Restoring MCP configuration..."
if [[ -f "${BACKUP_DIR}/configs/mcp.json" ]]; then
    CURRENT_USER="$(whoami)"
    if [[ "${SOURCE_USER}" != "unknown" && "${SOURCE_USER}" != "${CURRENT_USER}" ]]; then
        log_info "  Adjusting paths: /home/${SOURCE_USER} -> ${HOME}"
        sed "s|/home/${SOURCE_USER}|${HOME}|g" \
            "${BACKUP_DIR}/configs/mcp.json" > \
            "${CURSOR_DOT_DIR}/mcp.json"
        log_info "  MCP config restored (paths adjusted from ${SOURCE_USER} to ${CURRENT_USER})"
    else
        cp "${BACKUP_DIR}/configs/mcp.json" "${CURSOR_DOT_DIR}/mcp.json"
        log_info "  MCP config restored"
    fi
    RESTORED_COMPONENTS+=("mcp-config")
else
    log_warn "  mcp.json not found in backup"
fi

# ============================================================================
# Restore Cursor rules
# ============================================================================

log_info "Restoring Cursor rules..."
if [[ -d "${BACKUP_DIR}/configs/cursor-rules" ]]; then
    mkdir -p "${TARGET_ROOT}/.cursor/rules"
    copy_tree "${BACKUP_DIR}/configs/cursor-rules" "${TARGET_ROOT}/.cursor/rules" && \
        log_info "  Cursor rules restored" || \
        log_error "  Failed to restore Cursor rules"
    RESTORED_COMPONENTS+=("cursor-rules")
fi

# ============================================================================
# Restore additional files
# ============================================================================

log_info "Restoring additional files..."
for dir_name in Examples schemas data runtime; do
    if [[ -d "${BACKUP_DIR}/${dir_name}" ]]; then
        if cp -a "${BACKUP_DIR}/${dir_name}" "${TARGET_ROOT}/"; then
            log_info "  ${dir_name} restored"
        else
            log_error "  Failed to restore ${dir_name}"
        fi
    fi
done

# ============================================================================
# Install dependencies
# ============================================================================

log_info "Installing dependencies..."
cd "${TARGET_ROOT}"

if [[ -f "requirements.txt" ]]; then
    if command -v uv >/dev/null 2>&1; then
        log_info "  Installing Python dependencies (uv)..."
        uv pip install -r requirements.txt 2>&1 | grep -v "already satisfied" >> "${LOG_FILE}" 2>&1 || \
            log_warn "  Some Python dependencies may have failed"
    elif command -v pip3 >/dev/null 2>&1; then
        log_info "  Installing Python dependencies (pip)..."
        pip3 install -r requirements.txt --user 2>&1 | grep -v "already satisfied" >> "${LOG_FILE}" 2>&1 || \
            log_warn "  Some Python dependencies may have failed"
    else
        log_warn "  pip3/uv not found, skipping Python dependencies"
    fi
    log_info "  Python dependencies installed"
else
    log_warn "  requirements.txt not found, skipping Python dependencies"
fi

if command -v npm >/dev/null 2>&1 && [[ -f "package.json" ]]; then
    log_info "  Installing Node.js dependencies..."
    npm install 2>&1 | tail -5 >> "${LOG_FILE}" 2>&1 || \
        log_warn "  Some Node.js dependencies may have failed"
    log_info "  Node.js dependencies installed"
else
    log_warn "  npm or package.json not found, skipping Node.js dependencies"
fi

# ============================================================================
# Make scripts executable
# ============================================================================

log_info "Making scripts executable..."
find "${TARGET_ROOT}/Automation" -type f -name "*.sh" -exec chmod +x {} \; 2>/dev/null || true
find "${TARGET_ROOT}/scripts" -type f -name "*.sh" -exec chmod +x {} \; 2>/dev/null || true
log_info "  Scripts made executable"

# ============================================================================
# Post-Restore Validation (BUG-04 fix: automated verification)
# ============================================================================

log_info "============================================"
log_info "Post-Restore Validation"
log_info "============================================"

VALIDATION_PASS=0
VALIDATION_FAIL=0

check() {
    local desc="$1"
    local path="$2"
    local type="${3:-exists}"

    case "${type}" in
        dir)
            if [[ -d "${path}" ]]; then
                log_info "  PASS: ${desc}"
                ((VALIDATION_PASS++))
            else
                log_error "  FAIL: ${desc} (directory not found: ${path})"
                ((VALIDATION_FAIL++))
            fi
            ;;
        file)
            if [[ -f "${path}" ]]; then
                log_info "  PASS: ${desc}"
                ((VALIDATION_PASS++))
            else
                log_error "  FAIL: ${desc} (file not found: ${path})"
                ((VALIDATION_FAIL++))
            fi
            ;;
        exists)
            if [[ -e "${path}" ]]; then
                log_info "  PASS: ${desc}"
                ((VALIDATION_PASS++))
            else
                log_error "  FAIL: ${desc} (not found: ${path})"
                ((VALIDATION_FAIL++))
            fi
            ;;
    esac
}

check "Automation directory"                    "${TARGET_ROOT}/Automation"                              dir
check "jarvis-mcp-server directory"             "${TARGET_ROOT}/jarvis-mcp-server"                      dir
check "jarvis-common directory"                 "${TARGET_ROOT}/jarvis-common"                          dir
check "Documentation directory"                 "${TARGET_ROOT}/Documentation"                          dir
check ".cursorrules file (dotfile)"             "${TARGET_ROOT}/.cursorrules"                           file
check "CLAUDE.md file"                          "${TARGET_ROOT}/CLAUDE.md"                              file
check ".cursor/rules directory (dotdir)"        "${TARGET_ROOT}/.cursor/rules"                          dir
check "Integrations/PAI directory"              "${TARGET_ROOT}/Integrations/PAI"                       dir
check "Integrations/fabric-mcp-server"          "${TARGET_ROOT}/Integrations/fabric-mcp-server"         dir
check "MCP config (~/.cursor/mcp.json)"         "${CURSOR_DOT_DIR}/mcp.json"                           file
check "requirements.txt"                        "${TARGET_ROOT}/requirements.txt"                       file
check "package.json"                            "${TARGET_ROOT}/package.json"                           file

if [[ "${BACKUP_PERSONAL}" == "True" ]]; then
    check "jarvis-credentials directory"        "${TARGET_ROOT}/jarvis-credentials"                     dir
    check "credentials.env file"                "${TARGET_ROOT}/jarvis-credentials/credentials.env"     file
fi

# Manifest checksum validation (if manifest exists)
if [[ -f "${BACKUP_DIR}/manifest.json" ]] && command -v python3 >/dev/null 2>&1; then
    log_info "  Validating file checksums from manifest..."
    MANIFEST_RESULT=$(python3 << PYMANIFEST 2>/dev/null
import json, hashlib, os, sys

backup_dir = "${BACKUP_DIR}"
target_root = "${TARGET_ROOT}"
manifest_path = os.path.join(backup_dir, "manifest.json")

with open(manifest_path) as f:
    manifest = json.load(f)

# Map backup-relative paths to target paths
path_map = {
    "jarvis-core/": "",
    "pai-core/": "Integrations/PAI/",
    "fabric-core/": "Integrations/fabric-mcp-server/",
}

checked = 0
failed = 0
for rel_path, info in manifest.get("files", {}).items():
    target_path = None
    for prefix, replacement in path_map.items():
        if rel_path.startswith(prefix):
            target_path = os.path.join(target_root, replacement, rel_path[len(prefix):])
            break
    if target_path is None:
        continue
    if not os.path.exists(target_path):
        continue
    checked += 1
    actual_sha = hashlib.sha256(open(target_path, "rb").read()).hexdigest()
    if actual_sha != info["sha256"]:
        failed += 1
        print(f"MISMATCH: {rel_path}", file=sys.stderr)

print(f"{checked} {failed}")
PYMANIFEST
    )
    MANIFEST_CHECKED=$(echo "${MANIFEST_RESULT}" | awk '{print $1}')
    MANIFEST_FAILED=$(echo "${MANIFEST_RESULT}" | awk '{print $2}')
    if [[ "${MANIFEST_FAILED}" == "0" ]]; then
        log_info "  PASS: Manifest checksum validation (${MANIFEST_CHECKED} files verified)"
        ((VALIDATION_PASS++))
    else
        log_error "  FAIL: Manifest checksum validation (${MANIFEST_FAILED}/${MANIFEST_CHECKED} mismatches)"
        ((VALIDATION_FAIL++))
    fi
else
    log_info "  SKIP: No manifest.json found (pre-v2.0 backup)"
fi

# ============================================================================
# Summary
# ============================================================================

echo ""
log_info "============================================"
log_info "JARVIS Restore Summary"
log_info "============================================"
log_info "Restored: ${#RESTORED_COMPONENTS[@]} component groups"
log_info "Failed:   ${#FAILED_COMPONENTS[@]} component groups"
log_info "Errors:   ${ERROR_COUNT}"
log_info "Warnings: ${WARN_COUNT}"
log_info "Validation: ${VALIDATION_PASS} passed, ${VALIDATION_FAIL} failed"
log_info ""
log_info "Log file:  ${LOG_FILE}"
log_info "Error log: ${ERROR_LOG}"
log_info "Audit log: ${AUDIT_LOG}"

if [[ ${#FAILED_COMPONENTS[@]} -gt 0 ]]; then
    log_error "Failed components: ${FAILED_COMPONENTS[*]}"
fi

echo ""
log_info "Next steps:"
log_info "  1. cd ${TARGET_ROOT}"
log_info "  2. python3 Automation/capability-discovery.py --format json --output .cursor/capability-report.json"
log_info "  3. Restart Cursor IDE to load MCP configuration"

if [[ ${VALIDATION_FAIL} -gt 0 ]]; then
    exit 3
elif [[ ${ERROR_COUNT} -gt 0 ]]; then
    exit 2
else
    exit 0
fi
