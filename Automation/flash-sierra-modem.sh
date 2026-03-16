#!/usr/bin/env bash
# JARVIS: Flash Sierra Wireless EM7455/DW5811e with generic (unlocked) firmware.
# Use after placing firmware + MBPL Tools in SIERRA_FIRMWARE_DIR.
# See: Knowledge-Base/Sierra-Wireless-EM7455-DW5811e-Firmware-Flash.md

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
JARVIS_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

# Directory containing: (1) generic firmware package, (2) extracted MBPL Tools (with fwdwl or equivalent)
SIERRA_FIRMWARE_DIR="${SIERRA_FIRMWARE_DIR:-$HOME/sierra-firmware}"
# Optional: URL to download firmware from (e.g. GitHub release or raw URL). Downloaded into SIERRA_FIRMWARE_DIR.
SIERRA_FIRMWARE_URL="${SIERRA_FIRMWARE_URL:-}"

MODEM_DEVICE=""
FIRMWARE_FILE=""
FWDWL=""

log() { echo "[flash-sierra] $*" >&2; }
die() { log "ERROR: $*"; exit 1; }

# -----------------------------------------------------------------------------
# 1. Check for modem (cdc-wdm)
# -----------------------------------------------------------------------------
find_modem() {
  for d in /dev/cdc-wdm*; do
    [ -e "$d" ] || continue
    MODEM_DEVICE="$d"
    return 0
  done
  return 1
}

# -----------------------------------------------------------------------------
# 2. Find firmware file in SIERRA_FIRMWARE_DIR
# -----------------------------------------------------------------------------
find_firmware() {
  [ -d "$SIERRA_FIRMWARE_DIR" ] || return 1
  local found=""
  while IFS= read -r -d '' f; do
    [ -f "$f" ] || continue
    case "$(basename "$f")" in
      SWI9X30*|*EM7455*|*9x30*Generic*|*generic*) found="$f"; break ;;
      *.spk|*.bin|*.zip) [ -z "$found" ] && found="$f" ;;
      *) ;;
    esac
  done < <(find "$SIERRA_FIRMWARE_DIR" -maxdepth 3 -type f \( -name '*.spk' -o -name '*.bin' -o -name '*.zip' -o -name 'SWI9X30*' -o -name '*Generic*' -o -name '*generic*' \) 2>/dev/null | tr '\n' '\0')
  FIRMWARE_FILE="$found"
  [ -n "$FIRMWARE_FILE" ]
}

# -----------------------------------------------------------------------------
# 3. Find fwdwl (Sierra firmware download utility)
# -----------------------------------------------------------------------------
find_fwdwl() {
  if command -v fwdwl >/dev/null 2>&1; then
    FWDWL="fwdwl"
    return 0
  fi
  [ -d "$SIERRA_FIRMWARE_DIR" ] || return 1
  while IFS= read -r -d '' f; do
    [ -x "$f" ] && [ -f "$f" ] || continue
    FWDWL="$f"
    return 0
  done < <(find "$SIERRA_FIRMWARE_DIR" -maxdepth 4 -type f -name 'fwdwl' 2>/dev/null | tr '\n' '\0')
  [ -n "$FWDWL" ]
}

# -----------------------------------------------------------------------------
# 4. Optional: download firmware from URL (e.g. GitHub release)
# -----------------------------------------------------------------------------
download_firmware_if_url() {
  [ -n "${SIERRA_FIRMWARE_URL:-}" ] || return 0
  mkdir -p "$SIERRA_FIRMWARE_DIR"
  local fname
  fname="$(basename "$(printf '%s\n' "${SIERRA_FIRMWARE_URL}" | sed 's/?.*//')")"
  [ -n "$fname" ] || fname="sierra-generic-firmware.bin"
  local dest="${SIERRA_FIRMWARE_DIR}/${fname}"
  log "Downloading firmware from SIERRA_FIRMWARE_URL to $dest ..."
  if command -v curl >/dev/null 2>&1; then
    curl -fsSL -o "$dest" "$SIERRA_FIRMWARE_URL" || die "Download failed (curl)."
  elif command -v wget >/dev/null 2>&1; then
    wget -q -O "$dest" "$SIERRA_FIRMWARE_URL" || die "Download failed (wget)."
  else
    die "Need curl or wget to download from SIERRA_FIRMWARE_URL."
  fi
  log "Downloaded: $dest"
}

# -----------------------------------------------------------------------------
# Main
# -----------------------------------------------------------------------------
main() {
  log "Firmware dir: $SIERRA_FIRMWARE_DIR"

  download_firmware_if_url

  if ! find_modem; then
    die "No modem found. Plug in the Sierra modem (e.g. /dev/cdc-wdm0) and try again."
  fi
  log "Modem device: $MODEM_DEVICE"

  if ! find_firmware; then
    log "No generic firmware package found in $SIERRA_FIRMWARE_DIR"
    log ""
    log "1. Sign in at https://source.sierrawireless.com"
    log "2. Download MBPL Tools and generic firmware for SWI9X30/EM7455 (see Knowledge-Base/Sierra-Wireless-EM7455-DW5811e-Firmware-Flash.md)"
    log "3. Extract MBPL_Tools_* and place the generic firmware (.spk or package) in: $SIERRA_FIRMWARE_DIR"
    log "4. Re-run this script."
    exit 2
  fi
  log "Firmware file: $FIRMWARE_FILE"

  if ! find_fwdwl; then
    log "fwdwl (Sierra firmware download tool) not found in PATH or under $SIERRA_FIRMWARE_DIR"
    log ""
    log "1. From Sierra Source, download MBPL_Tools_* and extract it."
    log "2. Either add the extracted bin directory to PATH or copy it into: $SIERRA_FIRMWARE_DIR"
    log "3. Re-run this script."
    exit 3
  fi
  log "Flash tool: $FWDWL"

  # Stop ModemManager during flash to avoid conflicts
  if systemctl is-active --quiet ModemManager 2>/dev/null; then
    log "Stopping ModemManager for flash..."
    sudo systemctl stop ModemManager
    trap 'log "Restarting ModemManager..."; sudo systemctl start ModemManager' EXIT
  fi

  log "Flashing modem $MODEM_DEVICE with $FIRMWARE_FILE ..."
  log "Do not unplug or power off during flash."
  # Sierra fwdwl typical usage: -p or -d for device, -f for firmware (see MBPL Software Integration Guide)
  if "$FWDWL" -p "$MODEM_DEVICE" -f "$FIRMWARE_FILE"; then
    log "Flash completed. Reboot or run: sudo udevadm trigger --action=change --subsystem-match=usb ; then insert Verizon SIM and check mmcli -m 0"
  elif "$FWDWL" -d "$MODEM_DEVICE" -f "$FIRMWARE_FILE"; then
    log "Flash completed. Reboot or run: sudo udevadm trigger --action=change --subsystem-match=usb ; then insert Verizon SIM and check mmcli -m 0"
  else
    die "Flash failed. Check firmware file and fwdwl usage (see MBPL Software Integration Guide PDF from Sierra Source)."
  fi
}

main "$@"
