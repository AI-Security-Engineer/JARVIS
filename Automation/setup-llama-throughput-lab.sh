#!/usr/bin/env bash
# JARVIS: Setup llama-throughput-lab for local SLM throughput testing
# Use on limited hardware (e.g. Dell Latitude 7404) to find good SLM configs.
# Prereqs: llama.cpp built with llama-server; a GGUF model (see JARVIS-LAPTOP-SETUP.md).

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
JARVIS_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
LAB_DIR="${JARVIS_ROOT}/Integrations/llama-throughput-lab"

if [[ ! -d "${LAB_DIR}" ]]; then
    echo "Error: llama-throughput-lab not found at ${LAB_DIR}"
    echo "Run: cd ${JARVIS_ROOT}/Integrations && git clone https://github.com/alexziskind1/llama-throughput-lab.git"
    exit 1
fi

echo "=== JARVIS: Setting up llama-throughput-lab ==="
echo "Lab dir: ${LAB_DIR}"
echo ""

# --- dialog (required for launcher) ---
if ! command -v dialog &>/dev/null; then
    echo "'dialog' is not installed (required for ./run_llama_tests.py launcher)."
    echo "Install it with:"
    if command -v apt-get &>/dev/null; then
        echo "  sudo apt-get update && sudo apt-get install -y dialog"
    elif command -v dnf &>/dev/null; then
        echo "  sudo dnf install -y dialog"
    elif command -v pacman &>/dev/null; then
        echo "  sudo pacman -S --noconfirm dialog"
    else
        echo "  (e.g. brew install dialog on macOS)"
    fi
    echo ""
    try_install="n"
    if [[ -t 0 ]]; then
        read -r -p "Try install now? [y/N] " try_install 2>/dev/null || true
    fi
    if [[ "${try_install,,}" == "y" || "${try_install,,}" == "yes" ]]; then
        if command -v apt-get &>/dev/null; then
            sudo apt-get update -qq && sudo apt-get install -y dialog
        elif command -v dnf &>/dev/null; then
            sudo dnf install -y dialog
        elif command -v pacman &>/dev/null; then
            sudo pacman -S --noconfirm dialog
        fi
    fi
    if ! command -v dialog &>/dev/null; then
        echo "Skipping dialog install. You can still run tests directly (see README)."
    fi
else
    echo "dialog already installed."
fi

# --- Python venv (optional; lab uses stdlib only) ---
VENV_DIR="${LAB_DIR}/.venv"
if [[ ! -d "${VENV_DIR}" ]]; then
    echo "Creating Python venv at ${VENV_DIR}..."
    python3 -m venv "${VENV_DIR}"
    echo "Venv created. Activate with: source ${LAB_DIR}/.venv/bin/activate"
else
    echo "Venv already exists at ${VENV_DIR}."
fi

# --- Laptop profile ---
LAPTOP_ENV="${LAB_DIR}/env.laptop.example"
if [[ -f "${LAPTOP_ENV}" ]]; then
    echo ""
    echo "Laptop-optimized env example: ${LAPTOP_ENV}"
    echo "Source it before running (e.g. source env.laptop.example or copy to .env and source)."
fi

echo ""
echo "=== Next steps ==="
echo "1) Build llama.cpp (if not already):"
echo "   git clone https://github.com/ggerganov/llama.cpp"
echo "   cd llama.cpp && cmake -B build && cmake --build build --config Release -j"
echo ""
echo "2) Set LLAMA_CPP_DIR or LLAMA_SERVER_BIN (and optionally LLAMA_MODEL_PATH):"
echo "   export LLAMA_CPP_DIR=/path/to/llama.cpp"
echo "   export LLAMA_MODEL_PATH=/path/to/your/model.Q4_K_M.gguf"
echo ""
echo "3) For Dell 7404 / limited laptop, use laptop env and run launcher:"
echo "   cd ${LAB_DIR}"
echo "   source env.laptop.example   # or copy to .env and edit"
echo "   ./run_llama_tests.py"
echo ""
echo "See: ${LAB_DIR}/JARVIS-LAPTOP-SETUP.md for SLM and tuning tips."
echo "Done."
