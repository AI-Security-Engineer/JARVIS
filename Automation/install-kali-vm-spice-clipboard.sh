#!/usr/bin/env bash

# PLATFORM: Linux/Kali only (DAST/Kali tooling). Not supported on macOS/Windows.
# See Documentation/CROSS-PLATFORM-SETUP.md
# Install SPICE clipboard delayed-start units on Kali VM (guest).
# Run this on the Kali guest as the desktop user (not root).
# Requires: spice-vdagent and spice-vdagentd installed (apt install spice-vdagent).
#
# Usage (from JARVIS repo on Kali or from this script's directory):
#   ./Automation/install-kali-vm-spice-clipboard.sh
#   # or from Automation:
#   ./install-kali-vm-spice-clipboard.sh

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# Source units live in kali-vm-spice/ next to this script
UNITS_SRC="${SCRIPT_DIR}/kali-vm-spice"
USER_UNIT_DIR="${HOME}/.config/systemd/user"
USER_DROPIN_DIR="${USER_UNIT_DIR}/spice-vdagent.service.d"

if [[ ! -d "${UNITS_SRC}" ]]; then
  echo "ERROR: Unit files directory not found: ${UNITS_SRC}" >&2
  exit 1
fi

mkdir -p "${USER_UNIT_DIR}" "${USER_DROPIN_DIR}"

# Install timer and delayed service
for f in spice-vdagent-delayed.timer spice-vdagent-delayed.service; do
  if [[ -f "${UNITS_SRC}/${f}" ]]; then
    cp -f "${UNITS_SRC}/${f}" "${USER_UNIT_DIR}/"
    echo "Installed ${USER_UNIT_DIR}/${f}"
  fi
done

# Install override for spice-vdagent.service (reduce log noise)
if [[ -f "${UNITS_SRC}/spice-vdagent.service.d/override.conf" ]]; then
  cp -f "${UNITS_SRC}/spice-vdagent.service.d/override.conf" "${USER_DROPIN_DIR}/"
  echo "Installed ${USER_DROPIN_DIR}/override.conf"
fi

systemctl --user daemon-reload
systemctl --user enable --now spice-vdagent-delayed.timer
echo "Enabled spice-vdagent-delayed.timer (starts vdagent ~8s after login)."
echo "Start the agent now: systemctl --user start spice-vdagent.service"
systemctl --user start spice-vdagent.service 2>/dev/null || true
echo "Done. Check: systemctl --user status spice-vdagent.service"
