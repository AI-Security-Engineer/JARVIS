#!/bin/bash
# Scheduled Security Review Automation
# Runs comprehensive security review analysis on AppSec emails
# Can be scheduled via cron or systemd timer

# Configuration
SCRIPT_DIR="/home/augustine/Cursor_Projects/JARVIS"
SCRIPT_PATH="${SCRIPT_DIR}/scripts/comprehensive_security_review_from_appsec_emails.py"
OUTPUT_DIR="${SCRIPT_DIR}/Shared-Outputs/security-review-automation"
LOG_DIR="${SCRIPT_DIR}/Shared-Outputs/security-review-automation/logs"
LOG_FILE="${LOG_DIR}/security_review_$(date +%Y%m%d_%H%M%S).log"

# Create log directory
mkdir -p "${LOG_DIR}"

# Load credentials from single source (jarvis-credentials/credentials.env)
if [[ -f "${SCRIPT_DIR}/Automation/load-credentials.sh" ]]; then
    source "${SCRIPT_DIR}/Automation/load-credentials.sh"
elif [[ -f "${SCRIPT_DIR}/jarvis-credentials/credentials.env" ]]; then
    set -a
    source "${SCRIPT_DIR}/jarvis-credentials/credentials.env"
    set +a
fi

# Change to script directory
cd "${SCRIPT_DIR}"

# Run analysis
echo "==========================================" >> "${LOG_FILE}"
echo "Security Review Automation Started" >> "${LOG_FILE}"
echo "Date: $(date)" >> "${LOG_FILE}"
echo "==========================================" >> "${LOG_FILE}"

python3 "${SCRIPT_PATH}" >> "${LOG_FILE}" 2>&1

EXIT_CODE=$?

if [ $EXIT_CODE -eq 0 ]; then
    echo "✅ Security review automation completed successfully" >> "${LOG_FILE}"
    echo "Log: ${LOG_FILE}" >> "${LOG_FILE}"
else
    echo "❌ Security review automation failed with exit code: ${EXIT_CODE}" >> "${LOG_FILE}"
    echo "Check log: ${LOG_FILE}" >> "${LOG_FILE}"
fi

echo "==========================================" >> "${LOG_FILE}"
echo "Security Review Automation Completed" >> "${LOG_FILE}"
echo "Date: $(date)" >> "${LOG_FILE}"
echo "==========================================" >> "${LOG_FILE}"

exit $EXIT_CODE
