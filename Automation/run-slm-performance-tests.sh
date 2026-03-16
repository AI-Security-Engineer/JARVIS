#!/usr/bin/env bash
#
# JARVIS: Run SLM performance tests (single request, optional concurrent/threads sweep).
# PRD: Documentation/PRD-SLM-Performance-Testing-Limited-Hardware.md
#
# Usage:
#   ./run-slm-performance-tests.sh              # use env from configure; run single test
#   ./run-slm-performance-tests.sh --tests single,concurrent
#   ./run-slm-performance-tests.sh --skip-prereqs   # run anyway (e.g. for CI without llama)
# Exit codes: 0 all passed, 1 one or more failed, 2 prereqs missing
#
set -euo pipefail

SCRIPT_NAME="$(basename "${BASH_SOURCE[0]}" .sh)"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
JARVIS_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
LAB_DIR="${JARVIS_ROOT}/Integrations/llama-throughput-lab"
CONFIG_YAML="${JARVIS_ROOT}/config/slm-performance-testing.yaml"
OUT_DIR="${JARVIS_ROOT}/Shared-Outputs/slm-performance-testing"
ENV_FILE="${OUT_DIR}/slm-throughput-lab.env"
LOG_DIR="${JARVIS_ROOT}/Shared-Outputs/logs"
if ! mkdir -p "${LOG_DIR}" "${LOG_DIR}/errors" 2>/dev/null || ! [[ -w "${LOG_DIR}" ]]; then
    LOG_DIR="${JARVIS_ROOT}/logs/slm-throughput-lab"
    mkdir -p "${LOG_DIR}" "${LOG_DIR}/errors"
fi
LOG_FILE="${LOG_DIR}/${SCRIPT_NAME}_$(date +%Y%m%d_%H%M%S).log"
ERROR_LOG="${LOG_DIR}/errors/${SCRIPT_NAME}_$(date +%Y%m%d_%H%M%S).log"
SKIP_PREREQS=""
TESTS_OPT="single"

if ! mkdir -p "${OUT_DIR}" 2>/dev/null || ! [[ -w "${OUT_DIR}" ]]; then
    OUT_DIR="${JARVIS_ROOT}/logs/slm-throughput-lab/results"
    ENV_FILE="${OUT_DIR}/slm-throughput-lab.env"
    mkdir -p "${OUT_DIR}"
fi
RESULTS_FILE="${OUT_DIR}/test_results_$(date +%Y%m%d_%H%M%S).json"

log() { echo "[$(date '+%Y-%m-%d %H:%M:%S')] [${1}] ${*:2}" | tee -a "${LOG_FILE}"; }
log_info() { log "INFO" "$@"; }
log_warn() { log "WARN" "$@"; }
log_error() { log "ERROR" "$@"; echo "[$(date '+%Y-%m-%d %H:%M:%S')] [ERROR] $*" >> "${ERROR_LOG}"; }

cleanup() {
    local exit_code=$?
    if [[ $exit_code -ne 0 ]]; then
        log_error "Tests failed with exit code: ${exit_code}"
    fi
    exit $exit_code
}
trap 'cleanup' EXIT

while [[ $# -gt 0 ]]; do
    case "$1" in
        --tests) TESTS_OPT="$2"; shift 2 ;;
        --skip-prereqs) SKIP_PREREQS=1; shift ;;
        --help|-h)
            echo "Usage: $0 [--tests single|single,concurrent|single,threads_sweep] [--skip-prereqs]"
            exit 0
            ;;
        *) log_error "Unknown option: $1"; exit 2 ;;
    esac
done

log_info "Starting ${SCRIPT_NAME}; OUT_DIR=${OUT_DIR}"

# Load env from configure output if present
if [[ -f "${ENV_FILE}" ]]; then
    set -a
    # shellcheck source=/dev/null
    source "${ENV_FILE}"
    set +a
    log_info "Loaded env from ${ENV_FILE}"
fi

# Resolve llama-server
resolve_bin() {
    local bin_path="${LLAMA_SERVER_BIN:-}"
    if [[ -n "$bin_path" && -f "$bin_path" && -x "$bin_path" ]]; then
        echo "$bin_path"
        return
    fi
    local cpp_dir="${LLAMA_CPP_DIR:-}"
    for base in "$cpp_dir" "${LAB_DIR}/../llama.cpp" "${JARVIS_ROOT}/llama.cpp"; do
        [[ -z "$base" || ! -d "$base" ]] && continue
        for cand in "${base}/build/bin/llama-server" "${base}/build/bin/server"; do
            if [[ -f "$cand" && -x "$cand" ]]; then
                echo "$cand"
                return
            fi
        done
    done
    command -v llama-server 2>/dev/null || echo ""
}

BIN=$(resolve_bin)
if [[ -z "${SKIP_PREREQS}" && -z "$BIN" ]]; then
    log_error "Prereqs missing: llama-server not found. Run Automation/configure-slm-throughput-lab.sh or set LLAMA_CPP_DIR/LLAMA_SERVER_BIN."
    exit 2
fi
if [[ -n "$BIN" ]]; then
    export LLAMA_SERVER_BIN="$BIN"
    log_info "Using llama-server: ${BIN}"
fi
if [[ -z "$BIN" ]]; then
    exit 2
fi

# Lab tests require a GGUF model for server startup
if [[ -z "${SKIP_PREREQS}" ]]; then
    MODEL="${LLAMA_MODEL_PATH:-}"
    if [[ -z "$MODEL" || ! -f "$MODEL" ]]; then
        log_error "Prereqs missing: LLAMA_MODEL_PATH must point to an existing .gguf file. Configure or export LLAMA_MODEL_PATH."
        exit 2
    fi
    log_info "Using model: ${MODEL}"
fi

# Python for tests (lab venv or system)
PYTHON_BIN=""
if [[ -x "${LAB_DIR}/.venv/bin/python" ]]; then
    PYTHON_BIN="${LAB_DIR}/.venv/bin/python"
else
    PYTHON_BIN=$(command -v python3 || command -v python)
fi
[[ -z "$PYTHON_BIN" ]] && { log_error "python3 not found"; exit 2; }
export PYTHONPATH="${LAB_DIR}:${PYTHONPATH:-}"

# Run tests from lab dir so server discovery and model paths work
run_single() {
    ( cd "${LAB_DIR}" && "${PYTHON_BIN}" -m unittest tests.test_llama_server_single ) 2>&1 | tee -a "${LOG_FILE}"
    return ${PIPESTATUS[0]}
}

run_concurrent() {
    ( cd "${LAB_DIR}" && "${PYTHON_BIN}" -m unittest tests.test_llama_server_concurrent ) 2>&1 | tee -a "${LOG_FILE}"
    return ${PIPESTATUS[0]}
}

run_threads_sweep() {
    ( cd "${LAB_DIR}" && "${PYTHON_BIN}" tests/test_llama_server_threads_sweep.py ) 2>&1 | tee -a "${LOG_FILE}"
    return ${PIPESTATUS[0]}
}

FAILED=0
RESULTS=()
IFS=',' read -ra TLIST <<< "${TESTS_OPT}"
for t in "${TLIST[@]}"; do
    t=$(echo "$t" | tr -d ' ')
    [[ -z "$t" ]] && continue
    log_info "Running test: $t"
    case "$t" in
        single)
            if run_single; then
                RESULTS+=("single:pass")
            else
                RESULTS+=("single:fail")
                ((FAILED++)) || true
            fi
            ;;
        concurrent)
            if run_concurrent; then
                RESULTS+=("concurrent:pass")
            else
                RESULTS+=("concurrent:fail")
                ((FAILED++)) || true
            fi
            ;;
        threads_sweep)
            if run_threads_sweep; then
                RESULTS+=("threads_sweep:pass")
            else
                RESULTS+=("threads_sweep:fail")
                ((FAILED++)) || true
            fi
            ;;
        *)
            log_warn "Unknown test: $t (skipping)"
            ;;
    esac
done

# Write JSON results
TMP_RESULTS="${OUT_DIR}/.results_$$.txt"
printf '%s\n' "${RESULTS[@]}" > "${TMP_RESULTS}"
python3 -c "
import json
results = []
try:
    with open('${TMP_RESULTS}') as f:
        for line in f:
            line = line.strip()
            if ':' in line:
                a, b = line.split(':', 1)
                results.append({'test': a, 'result': b})
except Exception:
    pass
payload = {'results': results, 'failed': ${FAILED}, 'timestamp': '$(date -Iseconds)', 'log_file': '${LOG_FILE}'}
with open('${RESULTS_FILE}', 'w') as f:
    json.dump(payload, f, indent=2)
"
rm -f "${TMP_RESULTS}"

log_info "Results written to ${RESULTS_FILE}"
if [[ $FAILED -gt 0 ]]; then
    log_error "One or more tests failed (${FAILED})"
    exit 1
fi
log_info "All tests passed"
exit 0
