#!/bin/bash
# Fix Cursor Landlock Sandbox Errors
# This script enables Landlock LSM in the kernel boot parameters

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOG_DIR="${SCRIPT_DIR}/../Shared-Outputs/logs"
mkdir -p "$LOG_DIR"

LOG_FILE="${LOG_DIR}/fix-cursor-landlock-$(date +%Y%m%d-%H%M%S).log"

log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $*" | tee -a "$LOG_FILE"
}

error_exit() {
    log "ERROR: $*"
    exit 1
}

# Check if running as root
if [[ $EUID -ne 0 ]]; then
    error_exit "This script must be run as root (use sudo)"
fi

log "Starting Cursor Landlock sandbox fix..."

# Check current LSM configuration
CURRENT_LSM=$(cat /sys/kernel/security/lsm 2>/dev/null || echo "")
log "Current LSM modules: $CURRENT_LSM"

# Check if Landlock is already enabled
if echo "$CURRENT_LSM" | grep -q "landlock"; then
    log "Landlock is already enabled. No changes needed."
    exit 0
fi

# Check if kernel supports Landlock
if ! grep -q "CONFIG_SECURITY_LANDLOCK=y" /boot/config-$(uname -r) 2>/dev/null; then
    error_exit "Kernel does not have Landlock support compiled in (CONFIG_SECURITY_LANDLOCK=y)"
fi

log "Kernel has Landlock support. Enabling in boot parameters..."

# Backup GRUB configuration
GRUB_FILE="/etc/default/grub"
if [[ ! -f "$GRUB_FILE" ]]; then
    error_exit "GRUB configuration file not found: $GRUB_FILE"
fi

BACKUP_FILE="${GRUB_FILE}.backup.$(date +%Y%m%d-%H%M%S)"
cp "$GRUB_FILE" "$BACKUP_FILE"
log "Backed up GRUB configuration to: $BACKUP_FILE"

# Read current GRUB_CMDLINE_LINUX_DEFAULT
CURRENT_CMDLINE=$(grep "^GRUB_CMDLINE_LINUX_DEFAULT=" "$GRUB_FILE" | cut -d'"' -f2 || echo "")

# Check if security= parameter already exists
if echo "$CURRENT_CMDLINE" | grep -q "security="; then
    log "Found existing security= parameter. Updating LSM list..."
    # Extract current LSM list and add landlock
    NEW_CMDLINE=$(echo "$CURRENT_CMDLINE" | sed -E 's/security=([^ ]+)/security=landlock,\1/')
else
    log "No security= parameter found. Adding new parameter..."
    # Add security= parameter with landlock first, then existing LSMs
    if [[ -z "$CURRENT_CMDLINE" ]]; then
        NEW_CMDLINE="security=landlock,lockdown,capability,yama,apparmor"
    else
        NEW_CMDLINE="$CURRENT_CMDLINE security=landlock,lockdown,capability,yama,apparmor"
    fi
fi

# Update GRUB configuration
sed -i'' -e "s|^GRUB_CMDLINE_LINUX_DEFAULT=.*|GRUB_CMDLINE_LINUX_DEFAULT=\"$NEW_CMDLINE\"|" "$GRUB_FILE"
log "Updated GRUB_CMDLINE_LINUX_DEFAULT to: $NEW_CMDLINE"

# Update GRUB
log "Updating GRUB configuration..."
if command -v update-grub &> /dev/null; then
    update-grub
elif command -v grub-mkconfig &> /dev/null; then
    grub-mkconfig -o /boot/grub/grub.cfg
else
    error_exit "Cannot find update-grub or grub-mkconfig"
fi

log "GRUB configuration updated successfully."
log ""
log "=========================================="
log "IMPORTANT: REBOOT REQUIRED"
log "=========================================="
log "Landlock has been enabled in the boot parameters."
log "You must reboot the system for the changes to take effect:"
log "  sudo reboot"
log ""
log "After reboot, verify Landlock is enabled:"
log "  cat /sys/kernel/security/lsm"
log "  (should include 'landlock' in the list)"
log ""
log "Then restart Cursor to verify sandbox errors are resolved."
log "=========================================="

log "Fix script completed successfully."
log "Log file: $LOG_FILE"
