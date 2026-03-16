#!/usr/bin/env bash
#
# JARVIS: Run full sweep of SLM throughput tests and sweeps (single, concurrent, round_robin, threads_sweep, round_robin_sweep, full_sweep).
# PRD: Documentation/PRD-SLM-Performance-Testing-Limited-Hardware.md
#
# Usage: ./run-slm-full-sweep.sh
# Requires: LLAMA_SERVER_BIN, LLAMA_MODEL_PATH (and LD_LIBRARY_PATH for prebuilt). Configure first.
#
set -euo pipefail

SCRIPT_NAME="$(basename "${BASH_SOURCE[0]}" .sh)"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
JARVIS_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
LAB_DIR="${JARVIS_ROOT}/Integrations/llama-throughput-lab"
RESULTS_BASE="${JARVIS_ROOT}/logs/slm-throughput-lab/results"
LOG_DIR="${JARVIS_ROOT}/logs/slm-throughput-lab"
LOG_FILE="${LOG_DIR}/${SCRIPT_NAME}_$(date +%Y%m%d_%H%M%S).log"
ENV_FILE="${RESULTS_BASE}/slm-throughput-lab.env"

mkdir -p "${RESULTS_BASE}" "${LOG_DIR}"

log() { echo "[$(date '+%Y-%m-%d %H:%M:%S')] [${1}] ${*:2}" | tee -a "${LOG_FILE}"; }
log_info() { log "INFO" "$@"; }
log_error() { log "ERROR" "$@"; }

# Load env from configure
if [[ -f "${ENV_FILE}" ]]; then
  set -a
  # shellcheck source=/dev/null
  source "${ENV_FILE}"
  set +a
  log_info "Loaded ${ENV_FILE}"
fi

# Prebuilt needs lib path (optional)
BIN_DIR=""
if [[ -n "${LLAMA_SERVER_BIN:-}" && -f "${LLAMA_SERVER_BIN}" ]]; then
  BIN_DIR=$(dirname "${LLAMA_SERVER_BIN}")
  if [[ -f "${BIN_DIR}/libllama.so" ]] || compgen -G "${BIN_DIR}/libggml*.so" >/dev/null 2>&1; then
    export LD_LIBRARY_PATH="${BIN_DIR}:${LD_LIBRARY_PATH:-}"
  fi
fi

PYTHON_BIN="${LAB_DIR}/.venv/bin/python"
[[ -x "${PYTHON_BIN}" ]] || PYTHON_BIN=$(command -v python3)
export PYTHONPATH="${LAB_DIR}:${PYTHONPATH:-}"

# Laptop defaults from 308-cell full sweep best (instances=4 parallel=2 concurrency=128 → 42.8 tok/s)
export LLAMA_N_PREDICT=64
export LLAMA_READY_TIMEOUT=300
export LLAMA_SERVER_ARGS="${LLAMA_SERVER_ARGS:---threads 6 --threads-http 2 --parallel 2}"
export LLAMA_RESULTS_DIR="${RESULTS_BASE}"
export LLAMA_SERVER_INSTANCES=4
export LLAMA_NUM_REQUESTS=8
export LLAMA_CONCURRENCY=128
export LLAMA_WARMUP_REQUESTS=1

log_info "=== Full sweep started ==="
log_info "RESULTS_BASE=${RESULTS_BASE}"

run_test() {
  local name="$1"
  shift
  log_info "--- Running: $name ---"
  ( cd "${LAB_DIR}" && "${PYTHON_BIN}" "$@" ) 2>&1 | tee -a "${LOG_FILE}"
  [[ ${PIPESTATUS[0]} -eq 0 ]]
}

FAILED=0

# 1. Tests
run_test "test_single" -m unittest tests.test_llama_server_single || ((FAILED++)) || true
run_test "test_concurrent" -m unittest tests.test_llama_server_concurrent || ((FAILED++)) || true
run_test "test_round_robin" -m unittest tests.test_llama_server_round_robin || ((FAILED++)) || true

# 2. Threads sweep
run_test "threads_sweep" tests/test_llama_server_threads_sweep.py || ((FAILED++)) || true

# 3. Round-robin sweep (laptop: small token and concurrency lists)
export LLAMA_MAX_TOKENS_LIST="32,64"
export LLAMA_CONCURRENCY_LIST="2,4"
export LLAMA_BATCH_LIST="default"
export LLAMA_UBATCH_LIST="default"
run_test "round_robin_sweep" scripts/round_robin_sweep.py || ((FAILED++)) || true

# 4. Full sweep (laptop: best combo from 308-cell sweep — instances=4 parallel=2 concurrency=128)
export LLAMA_INSTANCES_LIST="4"
export LLAMA_PARALLEL_LIST="2"
export LLAMA_CONCURRENCY_LIST="128"
export LLAMA_BATCH_LIST="default"
export LLAMA_UBATCH_LIST="default"
run_test "full_sweep" scripts/full_sweep.py || ((FAILED++)) || true

log_info "=== Full sweep finished === failed=${FAILED} log=${LOG_FILE}"
[[ $FAILED -eq 0 ]] && exit 0 || exit 1
