#!/usr/bin/env bash
# JARVIS IaC: Run Ansible playbook against SIGIL cluster
# Usage: ./run-ansible.sh [--tags TAG] [--limit HOST] [extra ansible-playbook args...]
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ANSIBLE_DIR="${SCRIPT_DIR}/ansible"
JARVIS_ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"

# Load credentials if available
CREDS="${JARVIS_ROOT}/jarvis-credentials/credentials.env"
if [ -f "$CREDS" ]; then
  set -a
  # shellcheck disable=SC1090
  source "$CREDS"
  set +a
fi

if ! command -v ansible-playbook &>/dev/null; then
  echo "ERROR: ansible-playbook not found. Install with: pip3 install ansible"
  exit 1
fi

echo "=== JARVIS Ansible Playbook Runner ==="
echo "Inventory: ${ANSIBLE_DIR}/inventory.yml"
echo "Playbook:  ${ANSIBLE_DIR}/site.yml"
echo "Args:      $*"
echo "======================================="

cd "$ANSIBLE_DIR"
ansible-playbook site.yml "$@"
