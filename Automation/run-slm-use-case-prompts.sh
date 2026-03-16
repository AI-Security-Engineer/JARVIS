#!/usr/bin/env bash
#
# JARVIS: Run practical use-case prompts through local SLM (4 instances + nginx).
# Tests efficacy: summarize, extract action items, security tip.
# Runs as regular user; no sudo required.
# Usage: ./run-slm-use-case-prompts.sh
# Optional: LLAMA_USE_CASE_PROMPT="Your prompt" ./run-slm-use-case-prompts.sh
#
set -euo pipefail

if [[ "$(id -u 2>/dev/null)" = "0" ]]; then
  echo "run-slm-use-case-prompts: Running as root. Prefer running as a regular user (no sudo needed)." >&2
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
JARVIS_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
LAB_DIR="${JARVIS_ROOT}/Integrations/llama-throughput-lab"
RESULTS_BASE="${JARVIS_ROOT}/logs/slm-throughput-lab/results"
ENV_FILE="${RESULTS_BASE}/slm-throughput-lab.env"

if [[ -f "${ENV_FILE}" ]]; then
  set -a
  # shellcheck source=/dev/null
  source "${ENV_FILE}"
  set +a
fi

# Ensure prerequisites when env/vars not set (same logic as slm-adaptive-prompt.sh)
if [[ -z "${LLAMA_SERVER_BIN:-}" || ! -x "${LLAMA_SERVER_BIN}" ]]; then
  _bin=""
  for cand in "${LAB_DIR}/llama-b7898/llama-server" "${LAB_DIR}/build/bin/llama-server" "${JARVIS_ROOT}/llama.cpp/build/bin/llama-server"; do
    if [[ -x "${cand}" ]]; then _bin="${cand}"; break; fi
  done
  [[ -z "${_bin}" ]] && for d in "${LAB_DIR}"/llama-*/llama-server; do [[ -x "${d}" ]] && _bin="${d}" && break; done
  [[ -z "${_bin}" ]] && command -v llama-server &>/dev/null && _bin="$(command -v llama-server)"
  if [[ -n "${_bin}" ]]; then
    export LLAMA_SERVER_BIN="${_bin}"
    echo "Using LLAMA_SERVER_BIN=${LLAMA_SERVER_BIN}" >&2
  else
    echo "run-slm-use-case-prompts: No llama-server found. Set LLAMA_SERVER_BIN or put it in ${LAB_DIR}/llama-b7898/." >&2
    exit 2
  fi
  unset _bin
fi
if [[ -z "${LLAMA_MODEL_PATH:-}" || ! -f "${LLAMA_MODEL_PATH}" ]]; then
  _first_gguf=""
  [[ -d "${LAB_DIR}/models" ]] && _first_gguf=$(find "${LAB_DIR}/models" -maxdepth 1 -name "*.gguf" -type f 2>/dev/null | head -n1)
  if [[ -n "${_first_gguf}" ]]; then
    export LLAMA_MODEL_PATH="${_first_gguf}"
    echo "Using LLAMA_MODEL_PATH=${LLAMA_MODEL_PATH}" >&2
  else
    echo "run-slm-use-case-prompts: No model found. Put a .gguf in ${LAB_DIR}/models/ or set LLAMA_MODEL_PATH." >&2
    exit 2
  fi
  unset _first_gguf
fi

BIN_DIR="$(dirname "${LLAMA_SERVER_BIN}")"
if [[ "${LLAMA_SERVER_BIN}" == "${LAB_DIR}"* ]]; then
  export LD_LIBRARY_PATH="${BIN_DIR}:${LD_LIBRARY_PATH:-}"
elif [[ -f "${BIN_DIR}/libllama.so" ]] || compgen -G "${BIN_DIR}/libggml*.so" >/dev/null 2>&1; then
  export LD_LIBRARY_PATH="${BIN_DIR}:${LD_LIBRARY_PATH:-}"
fi

export LLAMA_SERVER_INSTANCES="${LLAMA_SERVER_INSTANCES:-4}"
export LLAMA_NGINX_PORT="${LLAMA_NGINX_PORT:-9088}"
export LLAMA_READY_TIMEOUT="${LLAMA_READY_TIMEOUT:-300}"
export LLAMA_SERVER_ARGS="${LLAMA_SERVER_ARGS:---threads 6 --threads-http 2 --parallel 2}"

PYTHON_BIN="${LAB_DIR}/.venv/bin/python"
[[ -x "${PYTHON_BIN}" ]] || PYTHON_BIN=$(command -v python3)
export PYTHONPATH="${LAB_DIR}:${PYTHONPATH:-}"

exec "${PYTHON_BIN}" "${LAB_DIR}/scripts/run_use_case_prompts.py" "$@"
