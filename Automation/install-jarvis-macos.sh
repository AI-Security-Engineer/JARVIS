#!/usr/bin/env bash
# JARVIS install for macOS: Homebrew, Python 3.10+, Node, pipx, Go, then tool bootstrap.
# Idempotent: skips installs that are already present.
# Usage: ./Automation/install-jarvis-macos.sh (run from repo root)

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
JARVIS_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

# Must be macOS
if [[ "$(uname -s)" != "Darwin" ]]; then
  echo "This script is for macOS only. Use INSTALL-LINUX.md or INSTALL-WINDOWS.md on other platforms."
  exit 1
fi

echo "JARVIS root: $JARVIS_ROOT"
cd "$JARVIS_ROOT"

# Ensure PATH includes Homebrew and common tool locations (Apple Silicon + Intel)
export PATH="/opt/homebrew/bin:/usr/local/bin:$HOME/.local/bin:$HOME/go/bin:${PATH:-}"

# Homebrew
if ! command -v brew &>/dev/null; then
  echo "Installing Homebrew..."
  /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
  # Add Homebrew to PATH for this session (Apple Silicon and Intel)
  for f in /opt/homebrew/bin/brew /usr/local/bin/brew; do
    [[ -x "$f" ]] && eval "$("$f" shellenv)" && break
  done
else
  echo "Homebrew already installed."
fi

# Python 3.10+
if ! command -v python3 &>/dev/null || ! python3 -c 'import sys; exit(0 if sys.version_info >= (3,10) else 1)' 2>/dev/null; then
  echo "Installing Python 3..."
  brew install python@3.12 2>/dev/null || brew install python@3.11 2>/dev/null || brew install python
else
  echo "Python 3.10+ already present: $(python3 --version)"
fi

# Node (for MCP)
if ! command -v node &>/dev/null; then
  echo "Installing Node.js..."
  brew install node
else
  echo "Node already present: $(node --version)"
fi

# pipx (for semgrep, checkov)
if ! command -v pipx &>/dev/null; then
  echo "Installing pipx..."
  brew install pipx
  pipx ensurepath
else
  echo "pipx already present."
fi

# uv (faster than pip/venv for Python envs; JARVIS prefers uv where possible)
if ! command -v uv &>/dev/null; then
  echo "Installing uv..."
  brew install uv
else
  echo "uv already present."
fi

# Go (for go_install tools)
if ! command -v go &>/dev/null; then
  echo "Installing Go..."
  brew install go
else
  echo "Go already present: $(go version)"
fi

# Brewfile — declarative install of all Rule 08 tools and prerequisites
if [[ -f "$JARVIS_ROOT/Brewfile" ]]; then
  echo "Installing JARVIS dependencies via Brewfile..."
  brew bundle --file="$JARVIS_ROOT/Brewfile" --no-lock || true
else
  echo "Warning: Brewfile not found at $JARVIS_ROOT/Brewfile; skipping brew bundle."
fi

# Python tools via pipx (preferred over brew for Python-based CLIs)
echo "Installing Python security tools via pipx..."
pipx install semgrep 2>/dev/null || pipx upgrade semgrep 2>/dev/null || true
pipx install checkov 2>/dev/null || pipx upgrade checkov 2>/dev/null || true

# Mermaid CLI for diagram rendering (M365 doc pipeline)
if ! command -v mmdc &>/dev/null; then
  echo "Installing Mermaid CLI (mmdc)..."
  npm install -g @mermaid-js/mermaid-cli || true
else
  echo "mmdc already present."
fi

# Optional: create .venv with uv for JARVIS Python deps (faster than pip/venv)
if command -v uv &>/dev/null && [[ ! -d "$JARVIS_ROOT/.venv" ]]; then
  echo "Creating JARVIS .venv with uv..."
  (cd "$JARVIS_ROOT" && uv venv .venv && uv pip install -r requirements.txt) || true
elif command -v uv &>/dev/null && [[ -d "$JARVIS_ROOT/.venv" ]]; then
  echo "JARVIS .venv exists; sync with: cd $JARVIS_ROOT && uv pip sync -r requirements.txt (or uv pip install -r requirements.txt)"
fi

# Tool bootstrap — verify all tools, regenerate capabilities
echo "Running JARVIS tool bootstrap..."
python3 "$JARVIS_ROOT/Automation/jarvis-tool-bootstrap.py" --fix --regen

# Credentials template
CRED_DIR="$JARVIS_ROOT/jarvis-credentials"
CRED_FILE="$CRED_DIR/credentials.env"
EXAMPLE="$JARVIS_ROOT/Documentation/credentials.env.example"
if [[ -f "$EXAMPLE" ]]; then
  if [[ ! -f "$CRED_FILE" ]]; then
    mkdir -p "$CRED_DIR"
    cp "$EXAMPLE" "$CRED_FILE"
    echo "Created $CRED_FILE from example. Edit it and add your credentials."
  else
    echo "Credentials file already exists: $CRED_FILE"
  fi
else
  echo "Warning: $EXAMPLE not found; skipping credentials template. Create jarvis-credentials/credentials.env manually if needed."
fi

echo ""
echo "Next steps:"
echo "  1. Edit jarvis-credentials/credentials.env with your tokens (if needed)."
echo "  2. Open this repo in Cursor: File → Open Folder → $JARVIS_ROOT"
echo "  3. Run pre-session protocol (Rule 00) in terminal:"
echo "     python3 Automation/jarvis-tool-bootstrap.py --regen --quiet"
echo "     python3 Automation/capability-discovery.py --format json --output .cursor/capability-report.json"
echo "  See Documentation/INSTALL-MACOS.md and .cursor/rules/00-pre-session-protocol.md"
