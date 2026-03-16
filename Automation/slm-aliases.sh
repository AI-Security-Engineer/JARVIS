# JARVIS SLM prompt aliases (source this once per shell)
# Default shell: zsh. Syntax is bash/zsh compatible.
# Intended to run as a regular user; no sudo required for normal SLM use (sudo only for installations).
# Usage: source ~/Cursor_Projects/JARVIS/Automation/slm-aliases.sh
# Then: slm-prompt-demo | slm-prompt "short prompt" | slm-prompt-file /path/to/file.txt [512]
# Framework: SDLC/SecDevOps, minimal typing, copy-paste safe.

# Warn if running as root (e.g. Cursor launched with sudo); SLM commands work as regular user
_jarv_slm_check_user() {
  if [[ "$(id -u 2>/dev/null)" = "0" ]]; then
    echo "slm-aliases: Running as root. SLM prompts/downloads are intended for a regular user (no sudo). Use sudo only for installations (e.g. apt)." >&2
  fi
}
_jarv_slm_check_user

if [[ -n "${BASH_SOURCE[0]:-}" ]]; then
  _JARVIS_SLM_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
else
  _JARVIS_SLM_ROOT="${JARVIS_ROOT:-${HOME}/Cursor_Projects/JARVIS}"
  if [[ ! -d "$_JARVIS_SLM_ROOT" || ! -x "${_JARVIS_SLM_ROOT}/Automation/run-slm-use-case-prompts.sh" ]]; then
    echo "slm-aliases.sh: Could not find JARVIS root (set JARVIS_ROOT or source from this shell)." >&2
    return 1 2>/dev/null || exit 1
  fi
fi
_JARVIS_SLM_RUN="${_JARVIS_SLM_ROOT}/Automation/run-slm-use-case-prompts.sh"
_JARVIS_SLM_ADAPTIVE="${_JARVIS_SLM_ROOT}/Automation/slm-adaptive-prompt.sh"
_JARVIS_SLM_DOWNLOAD="${_JARVIS_SLM_ROOT}/Automation/download-slm-model.sh"

slm-prompt-demo() { "${_JARVIS_SLM_RUN}"; }
slm-prompt-adaptive-file() { "${_JARVIS_SLM_ADAPTIVE}" "$1"; }
slm-prompt-adaptive() {
  local f; f=$(mktemp); echo -n "$1" > "$f"
  "${_JARVIS_SLM_ADAPTIVE}" "$f"; rm -f "$f"
}
slm-prompt() { LLAMA_USE_CASE_PROMPT="$1" LLAMA_N_PREDICT="${2:-256}" "${_JARVIS_SLM_RUN}"; }
slm-prompt-file() { LLAMA_USE_CASE_PROMPT_FILE="$1" LLAMA_N_PREDICT="${2:-512}" "${_JARVIS_SLM_RUN}"; }

slm-prompt-nist() {
  local f="${1:-/tmp/nist_audit_prompt.txt}"
  echo 'Explain the Application Security and/or Security Development Operations components of a NIST CSF 2.0 audit. Specifically, what are the metrics we should be tracking from the perspective of what an FFIEC/NIST CSF 2.0 auditor will require and what format might be useful to an auditor?' > "$f"
  slm-prompt-file "$f" "${2:-512}"
}

# Download a GGUF model into the lab (preset or custom URL). See Documentation/How-To-Guides/slm-download-models.md
slm-download-model() { "${_JARVIS_SLM_DOWNLOAD}" "$@"; }
