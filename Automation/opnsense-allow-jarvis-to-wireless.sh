#!/usr/bin/env bash
# opnsense-allow-jarvis-to-wireless.sh
# Adds an OPNSense firewall rule so jarvis@10.20.30.157 can connect back to hosts
# on the wireless segment (192.168.1.0/24). Uses OPNSense REST API.
#
# Prerequisites:
#   1. Enable API on OPNSense: System > Access > API > Enable API
#   2. Create an API key: Add, set "Effective Privileges" to include Firewall (read+write)
#      or "Full Admin", download the key file (apikey.txt) and note key + secret.
#   3. Provide key/secret via environment or credentials file (see below).
#
# Usage (JARVIS framework):
#   Add to jarvis-credentials/credentials.env:
#     OPNSENSE_HOST="10.20.30.1"
#     OPNSENSE_API_KEY="your-key"
#     OPNSENSE_API_SECRET="your-secret"
#   Then run (script loads credentials.env automatically):
#     ./Automation/opnsense-allow-jarvis-to-wireless.sh
#   Or: source Automation/load-credentials.sh && ./Automation/opnsense-allow-jarvis-to-wireless.sh
#
#   Optional: restrict source or destination:
#     ./Automation/opnsense-allow-jarvis-to-wireless.sh --source 10.20.30.157 --dest 192.168.1.0/24
#
# JARVIS: Uses jarvis-credentials/credentials.env for OPNSENSE_* (single source of truth).
#         Run: ./Automation/opnsense-allow-jarvis-to-wireless.sh
#         Or:  source Automation/load-credentials.sh && ./Automation/opnsense-allow-jarvis-to-wireless.sh

set -euo pipefail

# -----------------------------------------------------------------------------
# Configuration
# -----------------------------------------------------------------------------
SCRIPT_NAME="opnsense-allow-jarvis-to-wireless"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
JARVIS_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
LOG_DIR="${JARVIS_ROOT}/Shared-Outputs/logs"
LOG_FILE="${LOG_DIR}/${SCRIPT_NAME}_$(date +%Y%m%d_%H%M%S).log"
mkdir -p "${LOG_DIR}" "${LOG_DIR}/errors"

# Load JARVIS credentials first (same as load-credentials.sh)
CREDENTIALS_FILE="${JARVIS_ROOT}/jarvis-credentials/credentials.env"
if [[ -f "${CREDENTIALS_FILE}" ]]; then
    set +u
    # shellcheck source=/dev/null
    source "${CREDENTIALS_FILE}"
    set -u
fi

# Defaults: login to 10.20.30.1 unless set in credentials.env or env
OPNSENSE_HOST="${OPNSENSE_HOST:-10.20.30.1}"
SOURCE_NET="${SOURCE_NET:-10.20.30.157}"
DEST_NET="${DEST_NET:-192.168.1.0/24}"
RULE_DESCRIPTION="${RULE_DESCRIPTION:-Allow JARVIS-Kali to wireless segment}"
PROTOCOL="${PROTOCOL:-any}"
INSECURE="${INSECURE:-1}"

# -----------------------------------------------------------------------------
# Logging
# -----------------------------------------------------------------------------
log() { echo "[$(date '+%Y-%m-%d %H:%M:%S')] [$1] $*" | tee -a "${LOG_FILE}"; }
log_info() { log "INFO" "$@"; }
log_warn() { log "WARN" "$@"; }
log_error() { log "ERROR" "$@"; }

cleanup() { local c=$?; [ $c -ne 0 ] && log_error "Script failed with exit code $c"; exit $c; }
trap cleanup EXIT
trap 'log_error "Error at line $LINENO"' ERR

# -----------------------------------------------------------------------------
# Validate OPNSense credentials (from credentials.env or env)
# -----------------------------------------------------------------------------
validate_credentials() {
    if [[ -z "${OPNSENSE_API_KEY:-}" || -z "${OPNSENSE_API_SECRET:-}" ]]; then
        log_error "OPNSENSE_API_KEY and OPNSENSE_API_SECRET must be set in jarvis-credentials/credentials.env (or export)."
        log_info "Add to jarvis-credentials/credentials.env: OPNSENSE_HOST=10.20.30.1, OPNSENSE_API_KEY=..., OPNSENSE_API_SECRET=..."
        log_info "Create an API key in OPNSense: System > Access > API > Add"
        exit 1
    fi
    log_info "Using credentials from JARVIS store (credentials.env) for ${OPNSENSE_HOST}"
}

# -----------------------------------------------------------------------------
# Parse arguments
# -----------------------------------------------------------------------------
while [[ $# -gt 0 ]]; do
    case "$1" in
        --source)   SOURCE_NET="$2"; shift 2 ;;
        --dest)    DEST_NET="$2"; shift 2 ;;
        --host)    OPNSENSE_HOST="$2"; shift 2 ;;
        --insecure) INSECURE=1; shift ;;
        --secure)  INSECURE=0; shift ;;
        -h|--help)
            echo "Usage: $0 [--host OPNSENSE_HOST] [--source SOURCE] [--dest DEST] [--insecure|--secure]"
            echo "  --host       OPNSense IP/hostname (default: 10.20.30.1)"
            echo "  --source     Source network/host (default: 10.20.30.157)"
            echo "  --dest       Destination network (default: 192.168.1.0/24)"
            echo "  --insecure   Skip TLS verify (default)"
            echo "  --secure     Require TLS verify"
            echo "Credentials: jarvis-credentials/credentials.env (OPNSENSE_HOST=10.20.30.1, OPNSENSE_API_KEY, OPNSENSE_API_SECRET)"
            exit 0
            ;;
        *) log_error "Unknown option: $1"; exit 1 ;;
    esac
done

# -----------------------------------------------------------------------------
# Main
# -----------------------------------------------------------------------------
main() {
    log_info "Starting ${SCRIPT_NAME}"
    validate_credentials

    local base_url="https://${OPNSENSE_HOST}"
    local curl_insecure=""
    [[ "$INSECURE" == "1" ]] && curl_insecure="-k"

    log_info "OPNSense host: ${OPNSENSE_HOST}"
    log_info "Rule: allow ${SOURCE_NET} -> ${DEST_NET}"

    # Check if rule already exists (by description)
    local search_url="${base_url}/api/firewall/filter/searchRule?current=1&rowCount=10&searchPhrase=${RULE_DESCRIPTION}"
    local search_result
    search_result=$(curl -s -w "\n%{http_code}" $curl_insecure -u "${OPNSENSE_API_KEY}:${OPNSENSE_API_SECRET}" "${search_url}" 2>/dev/null) || true
    local http_code="${search_result##*$'\n'}"
    local body="${search_result%$'\n'*}"

    if [[ "$http_code" == "200" ]]; then
        if echo "$body" | grep -q '"rows":\[\]' || ! echo "$body" | grep -q '"uuid"'; then
            : # no existing rule, proceed
        else
            log_warn "A rule matching '${RULE_DESCRIPTION}' may already exist. Check Firewall > Rules in OPNSense."
            log_info "Delete it in the UI or use a different description; exiting to avoid duplicate."
            exit 0
        fi
    else
        log_warn "Search returned HTTP ${http_code}; proceeding to add rule anyway."
    fi

    # Build JSON per OPNSense API. interface=lan so the rule is evaluated on the
    # interface that receives traffic from 10.20.30.x (required for 10.20.30.157 -> 192.168.1.x).
    local json_payload
    json_payload=$(printf '%s' "{
        \"rule\": {
            \"description\": \"${RULE_DESCRIPTION}\",
            \"source_net\": \"${SOURCE_NET}\",
            \"destination_net\": \"${DEST_NET}\",
            \"protocol\": \"${PROTOCOL}\",
            \"interface\": \"lan\"
        }
    }")

    local add_url="${base_url}/api/firewall/filter/addRule"
    local add_response
    add_response=$(curl -s -w "\n%{http_code}" $curl_insecure -u "${OPNSENSE_API_KEY}:${OPNSENSE_API_SECRET}" \
        -H "Content-Type: application/json" \
        -d "${json_payload}" \
        "${add_url}" 2>/dev/null) || true
    local add_code="${add_response##*$'\n'}"
    local add_body="${add_response%$'\n'*}"

    if [[ "$add_code" != "200" ]]; then
        log_error "Add rule failed (HTTP ${add_code}). Response: ${add_body}"
        exit 1
    fi

    local uuid
    uuid=$(echo "$add_body" | sed -n 's/.*"uuid"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p')
    log_info "Rule added successfully. UUID: ${uuid:-unknown}"

    # Apply the firewall configuration (filter/apply returns 200; filter_base/apply returns 404)
    local apply_url="${base_url}/api/firewall/filter/apply"
    local apply_response
    apply_response=$(curl -s -w "\n%{http_code}" $curl_insecure -u "${OPNSENSE_API_KEY}:${OPNSENSE_API_SECRET}" \
        -X POST "${apply_url}" 2>/dev/null) || true
    local apply_code="${apply_response##*$'\n'}"

    if [[ "$apply_code" != "200" ]]; then
        log_warn "Apply returned HTTP ${apply_code}. Rule was added but may not be active until you apply in UI: Firewall > Rules > Apply."
    else
        log_info "Firewall configuration applied successfully."
    fi

    log_info "Done. Test from jarvis@10.20.30.157: ssh <your-user>@<your-192.168.1.x>"
}

main "$@"
