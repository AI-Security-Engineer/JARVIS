#!/usr/bin/env bash
# JARVIS IaC: Run Terraform against ProxMox cluster
# Usage: ./run-terraform.sh [plan|apply|destroy|output] [extra terraform args...]
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TF_DIR="${SCRIPT_DIR}/terraform"
JARVIS_ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"

# Load credentials for ProxMox API token
CREDS="${JARVIS_ROOT}/jarvis-credentials/credentials.env"
if [ -f "$CREDS" ]; then
  set -a
  # shellcheck disable=SC1090
  source "$CREDS"
  set +a
fi

if ! command -v terraform &>/dev/null; then
  echo "ERROR: terraform not found. Install from https://developer.hashicorp.com/terraform/install"
  exit 1
fi

ACTION="${1:-plan}"
shift 2>/dev/null || true

echo "=== JARVIS Terraform Runner ==="
echo "Directory: ${TF_DIR}"
echo "Action:    ${ACTION}"
echo "Args:      $*"
echo "================================"

cd "$TF_DIR"

# Initialize if needed
if [ ! -d ".terraform" ]; then
  echo "Initializing Terraform..."
  terraform init
fi

case "$ACTION" in
  plan)
    terraform plan "$@"
    ;;
  apply)
    echo "WARNING: This will modify ProxMox infrastructure."
    echo "Press Ctrl+C to abort, Enter to continue..."
    read -r
    terraform apply "$@"
    ;;
  destroy)
    echo "WARNING: This will DESTROY ProxMox resources."
    echo "Press Ctrl+C to abort, Enter to continue..."
    read -r
    terraform destroy "$@"
    ;;
  output)
    terraform output "$@"
    ;;
  *)
    terraform "$ACTION" "$@"
    ;;
esac
