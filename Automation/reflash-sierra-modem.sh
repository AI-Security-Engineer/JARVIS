#!/usr/bin/env bash
# JARVIS: Reflash Sierra Wireless DW5811e/EM7455 with generic (unlocked) firmware.
# Uses firmware in Automation/sierra-firmware (downloads if missing) and qmi-firmware-update.
# Modem: DW5811e Snapdragon X7 LTE / EM7455B (SWI9X30). Result: not tied to a carrier (works with Verizon SIM).
# Reference: danielewood/sierra-wireless-modems (autoflash-7455.sh).

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
JARVIS_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
SIERRA_FIRMWARE_DIR="${JARVIS_ROOT}/Automation/sierra-firmware"

# Known generic firmware URL for EM7455 (Sierra Source; may require login or be slow)
SWI9X30C_GENERIC_URL="${SWI9X30C_GENERIC_URL:-https://source.sierrawireless.com/~/media/support_downloads/airprime/74xx/fw/02_30_01_01/7455/swi9x30c_02.30.01.01_generic_002.045_000.ashx}"
SWI9X30C_ZIP_NAME="SWI9X30C_02.30.01.01_Generic_002.045_000.zip"

deviceid=""
SWI9X30C_CWE=""
SWI9X30C_NVU=""

log() { echo "[reflash-sierra] $*" >&2; }
die() { log "ERROR: $*"; exit 1; }

# -----------------------------------------------------------------------------
# 1. Ensure firmware present: download generic ZIP if missing, then unzip
# -----------------------------------------------------------------------------
ensure_firmware() {
  mkdir -p "$SIERRA_FIRMWARE_DIR"
  cd "$SIERRA_FIRMWARE_DIR"

  SWI9X30C_CWE=$(find . -maxdepth 1 -type f -iregex '.*SWI9X30C[0-9_.]+\.cwe' 2>/dev/null | head -1)
  SWI9X30C_NVU=$(find . -maxdepth 1 -type f -iregex '.*SWI9X30C[0-9_.]+generic[0-9_.]+\.nvu' 2>/dev/null | head -1)
  [ -n "$SWI9X30C_CWE" ] && [ -n "$SWI9X30C_NVU" ] && return 0

  # Try to find from any existing zip
  local zipfile
  zipfile=$(find . -maxdepth 1 -type f \( -name 'SWI9X30C*Generic*.zip' -o -name 'SWI9X30C*generic*.zip' \) 2>/dev/null | head -1)
  if [ -n "$zipfile" ] && [ -f "$zipfile" ]; then
    log "Unzipping existing $zipfile..."
    unzip -o -q "$zipfile" 2>/dev/null || true
    SWI9X30C_CWE=$(find . -maxdepth 1 -type f -iregex '.*SWI9X30C[0-9_.]+\.cwe' 2>/dev/null | head -1)
    SWI9X30C_NVU=$(find . -maxdepth 1 -type f -iregex '.*SWI9X30C[0-9_.]+generic[0-9_.]+\.nvu' 2>/dev/null | head -1)
    [ -n "$SWI9X30C_CWE" ] && [ -n "$SWI9X30C_NVU" ] && return 0
  fi

  # Download generic firmware
  log "Downloading generic firmware for EM7455/DW5811e..."
  log "URL: $SWI9X30C_GENERIC_URL"
  if command -v curl >/dev/null 2>&1; then
    if ! curl -sL --connect-timeout 20 --max-time 300 -o "$SWI9X30C_ZIP_NAME" "$SWI9X30C_GENERIC_URL"; then
      log "Download failed (timeout or auth). Download in your browser and place in: $SIERRA_FIRMWARE_DIR"
      log "URL: $SWI9X30C_GENERIC_URL"
      log "Filename: $SWI9X30C_ZIP_NAME (or any SWI9X30C*Generic*.zip)"
      die "Then re-run this script."
    fi
  elif command -v wget >/dev/null 2>&1; then
    if ! wget -q --timeout=20 -O "$SWI9X30C_ZIP_NAME" "$SWI9X30C_GENERIC_URL"; then
      log "Download failed. Download in your browser and place in: $SIERRA_FIRMWARE_DIR"
      log "URL: $SWI9X30C_GENERIC_URL"
      die "Then re-run this script."
    fi
  else
    die "Need curl or wget to download firmware. Or place SWI9X30C*Generic*.zip in $SIERRA_FIRMWARE_DIR"
  fi

  [ -f "$SWI9X30C_ZIP_NAME" ] || die "Download did not create $SWI9X30C_ZIP_NAME"
  local size; size=$(stat -c%s "$SWI9X30C_ZIP_NAME" 2>/dev/null || stat -f%z "$SWI9X30C_ZIP_NAME" 2>/dev/null)
  if [ "${size:-0}" -lt 40000000 ]; then
    log "Downloaded file too small ($size bytes); likely login page or error. Place correct ZIP in: $SIERRA_FIRMWARE_DIR"
    die "Then re-run this script."
  fi

  log "Unzipping $SWI9X30C_ZIP_NAME..."
  unzip -o -q "$SWI9X30C_ZIP_NAME" || true
  SWI9X30C_CWE=$(find . -maxdepth 1 -type f -iregex '.*SWI9X30C[0-9_.]+\.cwe' 2>/dev/null | head -1)
  SWI9X30C_NVU=$(find . -maxdepth 1 -type f -iregex '.*SWI9X30C[0-9_.]+generic[0-9_.]+\.nvu' 2>/dev/null | head -1)
  [ -n "$SWI9X30C_CWE" ] && [ -n "$SWI9X30C_NVU" ] || die "Unzip did not produce .cwe and generic .nvu in $SIERRA_FIRMWARE_DIR"
}

# -----------------------------------------------------------------------------
# 2. Find modem (Dell DW5811e or generic Sierra EM7455)
# -----------------------------------------------------------------------------
get_modem_deviceid() {
  deviceid=""
  while [ -z "$deviceid" ]; do
    log "Waiting for modem (Dell DW5811e / EM7455)..."
    sleep 3
    deviceid=$(lsusb 2>/dev/null | grep -iE '413C:81B6|1199:9071|1199:9079' | awk '{print $6}' | head -1)
  done
  log "Found modem: $deviceid"
}

get_modem_bootloader_deviceid() {
  deviceid=""
  while [ -z "$deviceid" ]; do
    log "Waiting for modem in bootloader mode..."
    sleep 2
    deviceid=$(lsusb 2>/dev/null | grep -iE '413C:81B5|1199:9070|1199:9078' | awk '{print $6}' | head -1)
  done
  log "Found bootloader: $deviceid"
}

# -----------------------------------------------------------------------------
# 3. Flash with qmi-firmware-update
# -----------------------------------------------------------------------------
flash_modem() {
  [ -n "$SWI9X30C_CWE" ] && [ -n "$SWI9X30C_NVU" ] || die "Missing CWE/NVU"
  [ -n "$deviceid" ] || get_modem_deviceid

  if ! command -v qmi-firmware-update >/dev/null 2>&1; then
    die "qmi-firmware-update not found. Install libqmi-utils (e.g. apt install libqmi-utils)."
  fi

  log "Stopping ModemManager..."
  sudo systemctl stop ModemManager 2>/dev/null || true

  log "Resetting modem to bootloader..."
  qmi-firmware-update --reset -d "$deviceid" || die "qmi-firmware-update --reset failed"
  sleep 2
  get_modem_bootloader_deviceid

  log "Flashing generic firmware (CWE + NVU)..."
  qmi-firmware-update --update-download -d "$deviceid" "$SWI9X30C_CWE" "$SWI9X30C_NVU" || die "qmi-firmware-update --update-download failed"
  log "Flash completed. Modem will reboot."
}

# -----------------------------------------------------------------------------
# 4. Restart ModemManager
# -----------------------------------------------------------------------------
cleanup() {
  log "Starting ModemManager..."
  sudo systemctl start ModemManager 2>/dev/null || true
  log "Done. Insert Verizon SIM and check: mmcli -m 0"
}

# -----------------------------------------------------------------------------
# Main
# -----------------------------------------------------------------------------
main() {
  log "Sierra modem reflash (generic firmware, no carrier lock)"
  log "Firmware dir: $SIERRA_FIRMWARE_DIR"
  if [ "$(id -u)" -ne 0 ]; then
    log "This script must be run as root (sudo) for ModemManager and qmi-firmware-update."
    die "Run: sudo $0"
  fi

  ensure_firmware
  get_modem_deviceid

  local count; count=$(lsusb 2>/dev/null | grep -c -iE '413C:81B6|1199:9071|1199:9079' || true)
  if [ "${count:-0}" -gt 1 ]; then
    die "More than one EM7455/DW5811e found. Unplug the one you do not want to flash."
  fi

  flash_modem
  cleanup
}

trap cleanup EXIT
main "$@"
