# JARVIS Framework — macOS Installation Guide

**Last updated:** 2026-03-12
**Audience:** macOS users installing JARVIS for security assessments and automation

---

## Prerequisites

- **macOS 12+** (Monterey or later)
- **Xcode Command Line Tools** — required for Git, clang, and many Homebrew formulae:

  ```bash
  xcode-select --install
  ```

- **Homebrew** — package manager for JARVIS dependencies
  - Apple Silicon (M1/M2/M3): installs to `/opt/homebrew`
  - Intel: installs to `/usr/local`

---

## Quick Start

One-command install from the JARVIS repo root:

```bash
./Automation/install-jarvis-macos.sh
```

This script is idempotent: it skips components already installed. It will:
- Install Homebrew (if missing)
- Install Python 3.10+, Node, Go, pipx, and **uv** (JARVIS prefers uv over pip/venv where possible)
- Run `brew bundle --file=Brewfile --no-lock`
- Install semgrep and checkov via pipx
- Optionally create a `.venv` with **uv** for JARVIS Python deps (faster than pip/venv)
- Install Mermaid CLI via npm
- Run tool bootstrap (`--fix --regen`)
- Create `jarvis-credentials/credentials.env` from example (if missing)

After the script completes:
1. Edit `jarvis-credentials/credentials.env` with your tokens (e.g., `GITHUB_TOKEN`)
2. Run capability discovery: `python3 Automation/capability-discovery.py --format json --output .cursor/capability-report.json`

---

## Manual Step-by-Step

### 1. Install Homebrew

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

Follow the post-install instructions to add Homebrew to PATH. For Apple Silicon, add:

```bash
echo 'eval "$(/opt/homebrew/bin/brew shellenv)"' >> ~/.zprofile && eval "$(/opt/homebrew/bin/brew shellenv)"
```

### 2. Clone JARVIS

```bash
mkdir -p ~/Cursor_Projects
git clone <jarvis-repo-url> ~/Cursor_Projects/JARVIS
cd ~/Cursor_Projects/JARVIS
```

Replace `<jarvis-repo-url>` with your JARVIS repository URL.

### 3. Install Dependencies via Brewfile

```bash
brew bundle --file=Brewfile --no-lock
```

This declaratively installs Rule 08 security tools and prerequisites (Python, Node, Go, pipx, **uv**, trivy, grype, semgrep, gitleaks, etc.). See [Brewfile](../Brewfile) for the full list. **uv** is used by JARVIS where possible for faster Python env and dependency installs than pip/venv.

### 4. (Optional) Use uv for JARVIS Python Environment

JARVIS prefers **uv** where possible (faster than pip/venv). To create a project venv and install dependencies:

```bash
uv venv .venv
source .venv/bin/activate   # or on Windows: .venv\Scripts\activate
uv pip install -r requirements.txt
```

Or a one-liner: `uv venv .venv && uv pip install -r requirements.txt`. The install script does this automatically if `uv` is present and `.venv` does not exist.

### 5. Install Python Tools via pipx

```bash
pipx install semgrep
pipx install checkov
```

If pipx is not on PATH, add `~/.local/bin`:

```bash
export PATH="$HOME/.local/bin:$PATH"
```

### 6. Install Mermaid CLI via npm

```bash
npm install -g @mermaid-js/mermaid-cli
```

This provides `mmdc` for diagram rendering in the M365 document pipeline.

### 7. Set Up Credentials

```bash
mkdir -p jarvis-credentials
cp Documentation/credentials.env.example jarvis-credentials/credentials.env
```

Edit `jarvis-credentials/credentials.env` and add your tokens (e.g., `GITHUB_TOKEN`, `GITHUB_WORK_TOKEN` for assessments).

### 8. Run Tool Bootstrap

```bash
python3 Automation/jarvis-tool-bootstrap.py --fix --regen
```

This verifies all 30 Rule 08 tools, installs any missing ones, and regenerates `.cursor/jarvis-kali-capabilities.json` and `.cursor/tool-inventory-local.json`.

### 9. Run Capability Discovery

```bash
python3 Automation/capability-discovery.py --format json --output .cursor/capability-report.json
```

---

## Apple Silicon vs Intel

| Aspect | Apple Silicon (M1/M2/M3) | Intel |
|--------|--------------------------|-------|
| Homebrew prefix | `/opt/homebrew` | `/usr/local` |
| brew binary | `/opt/homebrew/bin/brew` | `/usr/local/bin/brew` |
| PATH addition | `export PATH="/opt/homebrew/bin:$PATH"` | `export PATH="/usr/local/bin:$PATH"` |

The install script and many JARVIS scripts check both locations. If you use Intel, ensure `/usr/local/bin` is in PATH before `/opt/homebrew/bin`.

---

## Running a GitHub Security Assessment

```bash
source Automation/load-credentials.sh
./Automation/run-assessment-scan.sh owner/repo
```

Example:

```bash
source Automation/load-credentials.sh
./Automation/run-assessment-scan.sh dfh-digital-insight/dbk-cbs2
```

The scan pipeline (Semgrep, Trivy, OSV-Scanner, Syft, etc.) may take 15–30+ minutes for large repos. Do not run with short timeouts.

---

## Known macOS Differences

- **DAST tools (wpscan, whatweb):** May require Ruby gems or additional setup; these are optional in the `optional_dast` tier.
- **Kali-specific DAST scripts:** Scripts that invoke Kali-only tools (e.g., some nmap NSE scripts, Kali-specific DAST capture scripts) do not run on macOS.
- **Docker Desktop:** Required for container-related tools (Trivy container scanning, Hadolint). Install via `brew install --cask docker` or from [Docker Desktop for Mac](https://www.docker.com/products/docker-desktop).

---

## Troubleshooting

### PATH Issues

If tools are not found, ensure Homebrew and pipx directories are in PATH:

```bash
export PATH="/opt/homebrew/bin:/usr/local/bin:$HOME/.local/bin:$HOME/go/bin:$PATH"
```

Add to `~/.zshrc` or `~/.zprofile` for persistence.

### Brew Link Failures

If `brew link` fails (e.g., Python version conflicts):

```bash
brew unlink python@3.12
brew link --overwrite python@3.12
```

Or use a specific Python:

```bash
export PATH="/opt/homebrew/opt/python@3.12/bin:$PATH"
```

### Python Version Conflicts

JARVIS requires Python 3.10+. If `python3` points to a different version:

```bash
brew install python@3.12
brew link --overwrite python@3.12
```

### pipx Tools Not Found

Ensure `~/.local/bin` is in PATH and run:

```bash
pipx ensurepath
```

Then restart your terminal.

### mmdc Not Found

If Mermaid CLI failed to install globally, try:

```bash
npx @mermaid-js/mermaid-cli
```

Or reinstall with a specific Node version:

```bash
npm install -g @mermaid-js/mermaid-cli
```

---

## Related Documentation

- [CROSS-PLATFORM-SETUP.md](./CROSS-PLATFORM-SETUP.md) — Platform support matrix and high-level setup
- [WINDOWS-WSL-SETUP.md](./WINDOWS-WSL-SETUP.md) — Windows users via WSL2
- [Brewfile](../Brewfile) — Declarative Homebrew dependency list
- `.cursorrules` — Pre-session protocol (bootstrap + capability discovery)
