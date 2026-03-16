#!/usr/bin/env bash
#
# JARVIS: Adaptive SLM prompt — try models and n_predict tiers until a satisfactory
# response is returned (see config/slm-models.yaml). Ensures a response is always produced.
# Runs as regular user; no sudo required.
# Auto-sets venv and LLAMA_* / LD_LIBRARY_PATH if unset.
# Framework: error control, logging, SDLC/SecDevOps (see .cursor/rules/23-logging-and-visibility.md).
# Usage: ./slm-adaptive-prompt.sh /path/to/prompt.txt
#        Or: echo "prompt" | ./slm-adaptive-prompt.sh
# Exit codes: 0 success/fallback, 2 invalid input or missing prereqs
#
set -euo pipefail

SCRIPT_NAME="slm-adaptive-prompt"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
JARVIS_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
LAB_DIR="${JARVIS_ROOT}/Integrations/llama-throughput-lab"
RESULTS_BASE="${JARVIS_ROOT}/logs/slm-throughput-lab/results"
ENV_FILE="${RESULTS_BASE}/slm-throughput-lab.env"

# Log dir: prefer Shared-Outputs, fallback to logs/slm-throughput-lab
LOG_DIR="${JARVIS_ROOT}/Shared-Outputs/logs"
[[ -d "${LOG_DIR}" && -w "${LOG_DIR}" ]] || LOG_DIR="${JARVIS_ROOT}/logs/slm-throughput-lab"
mkdir -p "${LOG_DIR}" "${LOG_DIR}/errors" 2>/dev/null || true
LOG_FILE="${LOG_DIR}/${SCRIPT_NAME}.log"
ERROR_LOG="${LOG_DIR}/errors/${SCRIPT_NAME}.log"

log() { echo "[$(date '+%Y-%m-%d %H:%M:%S')] [${1}] ${*:2}" | tee -a "${LOG_FILE}" 2>/dev/null || true; }
log_info() { log "INFO" "$@"; }
log_error() { log "ERROR" "$@"; echo "[$(date '+%Y-%m-%d %H:%M:%S')] [ERROR] $*" >> "${ERROR_LOG}" 2>/dev/null || true; }

cleanup() {
  local exit_code=$?
  if [[ $exit_code -ne 0 ]]; then
    log_error "Script exited with code: ${exit_code}"
  fi
  exit $exit_code
}
trap 'cleanup' EXIT

# Warn if running as root (e.g. Cursor launched with sudo)
if [[ "$(id -u 2>/dev/null)" = "0" ]]; then
  log_info "Running as root; prefer regular user"
  echo "slm-adaptive-prompt: Running as root. Prefer running as a regular user (no sudo needed)." >&2
fi

log_info "Starting ${SCRIPT_NAME}; JARVIS_ROOT=${JARVIS_ROOT}"

# Load saved env first so we can fill only what's missing
if [[ -f "${ENV_FILE}" ]]; then
  set -a
  # shellcheck source=/dev/null
  source "${ENV_FILE}"
  set +a
  log_info "Loaded env from ${ENV_FILE}"
fi

# --- Ensure prerequisites: venv, LLAMA_SERVER_BIN, LLAMA_MODEL_PATH, LD_LIBRARY_PATH ---

# 1) Lab venv + PyYAML (no system pip needed on Kali)
LAB_VENV="${LAB_DIR}/.venv"
PYTHON_BIN="${LAB_VENV}/bin/python"
if [[ ! -x "${PYTHON_BIN}" ]]; then
  echo "Creating lab venv at ${LAB_VENV} and installing PyYAML..." >&2
  python3 -m venv "${LAB_VENV}" || { echo "Need python3-venv (e.g. apt install python3-venv)." >&2; exit 2; }
  "${LAB_VENV}/bin/pip" install --quiet PyYAML
  PYTHON_BIN="${LAB_VENV}/bin/python"
fi
if ! "${PYTHON_BIN}" -c "import yaml" 2>/dev/null; then
  echo "Installing PyYAML in lab venv..." >&2
  "${LAB_VENV}/bin/pip" install --quiet PyYAML
fi

# 2) LLAMA_SERVER_BIN: discover if unset (prebuilt in lab, or build dir, or PATH)
if [[ -z "${LLAMA_SERVER_BIN:-}" || ! -x "${LLAMA_SERVER_BIN}" ]]; then
  _bin=""
  for cand in \
    "${LAB_DIR}/llama-b7898/llama-server" \
    "${LAB_DIR}/build/bin/llama-server" \
    "${JARVIS_ROOT}/llama.cpp/build/bin/llama-server"; do
    if [[ -x "${cand}" ]]; then _bin="${cand}"; break; fi
  done
  if [[ -z "${_bin}" ]]; then
    for d in "${LAB_DIR}"/llama-*/llama-server "${LAB_DIR}"/build/bin/llama-server; do
      if [[ -x "${d}" ]]; then _bin="${d}"; break; fi
    done
  fi
  if [[ -z "${_bin}" ]] && command -v llama-server &>/dev/null; then
    _bin="$(command -v llama-server)"
  fi
  if [[ -n "${_bin}" ]]; then
    export LLAMA_SERVER_BIN="${_bin}"
    echo "Using LLAMA_SERVER_BIN=${LLAMA_SERVER_BIN}" >&2
  else
    log_error "No llama-server found. Set LLAMA_SERVER_BIN or put binary in ${LAB_DIR}/llama-b7898/"
    echo "slm-adaptive-prompt: No llama-server found. Set LLAMA_SERVER_BIN or put it in ${LAB_DIR}/llama-b7898/ or build llama.cpp." >&2
    exit 2
  fi
  unset _bin
fi

# 3) LLAMA_MODEL_PATH: use first .gguf in lab models/ if unset (roster is in config; Python resolves paths)
if [[ -z "${LLAMA_MODEL_PATH:-}" || ! -f "${LLAMA_MODEL_PATH}" ]]; then
  _first_gguf=""
  if [[ -d "${LAB_DIR}/models" ]]; then
    _first_gguf=$(find "${LAB_DIR}/models" -maxdepth 1 -name "*.gguf" -type f 2>/dev/null | head -n1)
  fi
  if [[ -n "${_first_gguf}" ]]; then
    export LLAMA_MODEL_PATH="${_first_gguf}"
    echo "Using LLAMA_MODEL_PATH=${LLAMA_MODEL_PATH}" >&2
  fi
  unset _first_gguf
fi

# 4) LD_LIBRARY_PATH: prepend dir of llama-server when it's inside the lab (for libllama.so etc.)
if [[ -n "${LLAMA_SERVER_BIN:-}" && -x "${LLAMA_SERVER_BIN}" ]]; then
  _bin_dir="$(dirname "${LLAMA_SERVER_BIN}")"
  if [[ "${LLAMA_SERVER_BIN}" == "${LAB_DIR}"* ]]; then
    export LD_LIBRARY_PATH="${_bin_dir}:${LD_LIBRARY_PATH:-}"
  fi
  unset _bin_dir
fi

export PYTHONPATH="${LAB_DIR}:${PYTHONPATH:-}"
export JARVIS_ROOT="${JARVIS_ROOT}"

ADAPTIVE_PY="${SCRIPT_DIR}/run_adaptive_prompt.py"
if [[ $# -ge 1 && -n "${1:-}" ]]; then
  [[ -f "$1" ]] || { log_error "Not a file: $1"; echo "Not a file: $1" >&2; exit 2; }
  log_info "Invoking Python adaptive prompt with file: $1"
  exec "${PYTHON_BIN}" "${ADAPTIVE_PY}" "$1"
fi
log_info "Invoking Python adaptive prompt (stdin)"
exec "${PYTHON_BIN}" "${ADAPTIVE_PY}"
