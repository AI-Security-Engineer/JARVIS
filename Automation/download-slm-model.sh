#!/usr/bin/env bash
#
# JARVIS: Download GGUF models into the lab models dir (or custom path).
# Runs as regular user; no sudo required. Use sudo only for system/package installations.
# Usage:
#   ./download-slm-model.sh              # download recommended presets (1.7B, then Phi-3-mini)
#   ./download-slm-model.sh 1.7b         # SmolLM2-1.7B-Instruct Q4_K_M (~1 GB, more capable)
#   ./download-slm-model.sh 360m         # SmolLM2-360M-Instruct Q4_K_M (small/fast)
#   ./download-slm-model.sh phi3         # Phi-3-mini-4k-instruct Q4_K_M (~2.4 GB, stronger)
#   ./download-slm-model.sh all          # 360M + 1.7B + Phi-3-mini
#   ./download-slm-model.sh "URL" [DEST] # custom URL (optional DEST path)
# Requires: curl or wget. Safe for zsh/bash.
#
set -euo pipefail

# Warn if running as root (downloads would create root-owned files in JARVIS tree)
if [[ "$(id -u 2>/dev/null)" = "0" ]]; then
  echo "download-slm-model: Running as root. Prefer running as a regular user so files stay user-owned." >&2
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]:-.}")" && pwd)"
JARVIS_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
LAB_MODELS="${JARVIS_ROOT}/Integrations/llama-throughput-lab/models"

# Preset URLs (Hugging Face resolve/main; override with env if needed)
SMOL_360M_Q4_URL="${SMOL_360M_Q4_URL:-https://huggingface.co/bartowski/SmolLM2-360M-Instruct-GGUF/resolve/main/SmolLM2-360M-Instruct-Q4_K_M.gguf}"
SMOL_1_7B_Q4_URL="${SMOL_1_7B_Q4_URL:-https://huggingface.co/bartowski/SmolLM2-1.7B-Instruct-GGUF/resolve/main/SmolLM2-1.7B-Instruct-Q4_K_M.gguf}"
PHI3_MINI_Q4_URL="${PHI3_MINI_Q4_URL:-https://huggingface.co/bartowski/Phi-3-mini-4k-instruct-GGUF/resolve/main/Phi-3-mini-4k-instruct-Q4_K_M.gguf}"

download_to() {
  local url="$1"
  local dest="$2"
  mkdir -p "$(dirname "$dest")"
  if command -v curl >/dev/null 2>&1; then
    if [[ -f "$dest" ]]; then
      echo "Resuming download to $dest ..." >&2
      curl -fSL -C - --connect-timeout 30 --max-time 7200 -o "$dest" "$url"
    else
      echo "Downloading to $dest ..." >&2
      curl -fSL --connect-timeout 30 --max-time 7200 -o "$dest" "$url"
    fi
  elif command -v wget >/dev/null 2>&1; then
    if [[ -f "$dest" ]]; then
      echo "Resuming download to $dest ..." >&2
      wget -q --continue --timeout=30 -O "$dest" "$url"
    else
      echo "Downloading to $dest ..." >&2
      wget -q --timeout=30 -O "$dest" "$url"
    fi
  else
    echo "Need curl or wget to download." >&2
    return 1
  fi
  echo "Saved: $dest" >&2
}

case "${1:-}" in
  1.7[Bb]|1.7)
    fname="$(basename "$SMOL_1_7B_Q4_URL")"
    download_to "$SMOL_1_7B_Q4_URL" "${LAB_MODELS}/${fname}"
    echo "Add to config/slm-models.yaml under models: if not already there (path: Integrations/llama-throughput-lab/models/${fname})." >&2
    ;;
  360[Mm]|360)
    fname="$(basename "$SMOL_360M_Q4_URL")"
    download_to "$SMOL_360M_Q4_URL" "${LAB_MODELS}/${fname}"
    ;;
  [Pp]hi3|phi3-mini|phi3mini)
    fname="$(basename "$PHI3_MINI_Q4_URL")"
    download_to "$PHI3_MINI_Q4_URL" "${LAB_MODELS}/${fname}"
    echo "Add to config/slm-models.yaml under models: path: Integrations/llama-throughput-lab/models/${fname}" >&2
    ;;
  [Aa]ll)
    fname="$(basename "$SMOL_1_7B_Q4_URL")"
    download_to "$SMOL_1_7B_Q4_URL" "${LAB_MODELS}/${fname}"
    fname="$(basename "$SMOL_360M_Q4_URL")"
    download_to "$SMOL_360M_Q4_URL" "${LAB_MODELS}/${fname}"
    fname="$(basename "$PHI3_MINI_Q4_URL")"
    download_to "$PHI3_MINI_Q4_URL" "${LAB_MODELS}/${fname}"
    echo "Roster in config/slm-models.yaml lists 360M + 1.7B + Phi-3-mini; adaptive prompt will try them in order." >&2
    ;;
  "")
    # Default: download 1.7B + Phi-3-mini (stronger)
    echo "Downloading recommended presets: SmolLM2-1.7B-Instruct Q4_K_M and Phi-3-mini-4k-instruct Q4_K_M." >&2
    fname="$(basename "$SMOL_1_7B_Q4_URL")"
    download_to "$SMOL_1_7B_Q4_URL" "${LAB_MODELS}/${fname}"
    fname="$(basename "$PHI3_MINI_Q4_URL")"
    download_to "$PHI3_MINI_Q4_URL" "${LAB_MODELS}/${fname}"
    echo "Optional: ./download-slm-model.sh 360m  for the smaller/faster model. Roster in config/slm-models.yaml uses all when present." >&2
    ;;
  http*|https*)
    if [[ $# -ge 2 ]]; then
      download_to "$1" "$2"
    else
      fname="$(basename "$1")"
      download_to "$1" "${LAB_MODELS}/${fname}"
    fi
    ;;
  *)
    echo "Usage: $0 [preset|URL [DEST]]" >&2
    echo "  preset: 1.7b, phi3, 360m, or all" >&2
    echo "  URL: custom Hugging Face resolve/main or other direct .gguf URL" >&2
    exit 2
    ;;
esac
