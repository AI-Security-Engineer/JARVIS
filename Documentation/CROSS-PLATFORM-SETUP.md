# JARVIS Framework — Cross-Platform Setup Guide

**Last updated:** 2026-03-13
**Applies to:** JARVIS Framework v2+, all Rule 08 security tools, scan pipeline

---

## Overview

JARVIS is developed and tested primarily on **Linux** (Kali / Ubuntu). macOS is fully supported. Windows is supported with some limitations — most scan pipeline operations require WSL2 or a native Python wrapper.

**Priority order:** Linux (P0) → macOS (P1) → Windows (P2 via WSL2)

---

## Platform Support Matrix

| Feature | Linux | macOS | Windows (native) | Windows (WSL2) |
|---------|:-----:|:-----:|:----------------:|:--------------:|
| Python scripts (`Automation/*.py`) | ✅ | ✅ | ✅ | ✅ |
| Shell scripts (`Automation/*.sh`) | ✅ | ✅ | ❌ | ✅ |
| `run-assessment-scan.sh` | ✅ | ✅ | ❌ | ✅ |
| `run-assessment-scan.py` | ✅ | ✅ | ✅ | ✅ |
| `load-credentials.sh` | ✅ | ✅ | ❌ | ✅ |
| `load_credentials.py` | ✅ | ✅ | ✅ | ✅ |
| `jarvis-tool-bootstrap.py` | ✅ | ✅ | ⚠️ (partial) | ✅ |
| FFIEC symlinks (`artifacts →`) | ✅ | ✅ | ⚠️ (needs Developer Mode) | ✅ |
| Cluster scripts (SSH/rsync) | ✅ | ✅ | ❌ | ✅ |
| DAST/Kali scripts | ✅ (Kali) | ❌ | ❌ | ❌ |
| Rule 08 security tools (all 30) | ✅ | ✅ | ⚠️ (see notes) | ✅ |

---

## Linux Setup (Default — Fully Supported)

### Prerequisites
- Python 3.11+
- Git
- `apt` package manager (Kali, Ubuntu, Debian)

### Installation
```bash
git clone <jarvis-repo> ~/Cursor_Projects/JARVIS
cd ~/Cursor_Projects/JARVIS

# Load credentials
source Automation/load-credentials.sh

# Bootstrap security tools
python3 Automation/jarvis-tool-bootstrap.py --regen --quiet

# Run capability discovery
python3 Automation/capability-discovery.py --format json --output .cursor/capability-report.json
```

### Run a GitHub Security Assessment
```bash
source Automation/load-credentials.sh
./Automation/run-assessment-scan.sh owner/repo
```

### Environment Variables
```bash
# JARVIS_ROOT is auto-detected via Path(__file__).resolve().parent.parent
# Override if needed:
export JARVIS_ROOT="$HOME/Cursor_Projects/JARVIS"
export GITHUB_TOKEN="ghp_..."
```

---

## macOS Setup (Fully Supported)

See **[INSTALL-MACOS.md](./INSTALL-MACOS.md)** for the comprehensive macOS guide.

### Quick Start (one command)
```bash
./Automation/install-jarvis-macos.sh
```

### Manual Setup
```bash
git clone <jarvis-repo> ~/Cursor_Projects/JARVIS
cd ~/Cursor_Projects/JARVIS

# Install all tools via Brewfile (declarative)
brew bundle --file=Brewfile --no-lock

# Install Python security tools (uv preferred, fallback pipx)
uv tool install semgrep && uv tool install checkov 2>/dev/null || (pipx install semgrep && pipx install checkov)

# Install Mermaid CLI for doc pipeline
npm install -g @mermaid-js/mermaid-cli

# Load credentials
source Automation/load-credentials.sh

# Bootstrap: verify all tools, regenerate capabilities
python3 Automation/jarvis-tool-bootstrap.py --fix --regen

# Run capability discovery
python3 Automation/capability-discovery.py --format json --output .cursor/capability-report.json
```

### Run a GitHub Security Assessment
```bash
source Automation/load-credentials.sh
./Automation/run-assessment-scan.sh owner/repo
# OR (Python wrapper)
python3 Automation/run-assessment-scan.py owner/repo
```

### macOS Path Notes
- `~` resolves to `/Users/{username}/Cursor_Projects/`
- `JARVIS_ROOT` is auto-detected; no override needed for standard installs
- Homebrew binaries at `/opt/homebrew/bin` (Apple Silicon) or `/usr/local/bin` (Intel)
- Add to PATH: `export PATH="/opt/homebrew/bin:$PATH"`

### Brew Strategy Coverage
All 30 Rule 08 tools now have `brew` or `brew_cask` install strategies. The `Brewfile`
provides declarative one-shot installation. Tools not available as brew formulae
(semgrep, checkov) install via **uv** (`uv tool install`) or **pipx** when uv is not present.

### Known macOS Differences
- Docker requires Docker Desktop (installed as a Homebrew cask)
- Some DAST tools (wpscan, whatweb) may require Ruby gems on older macOS
- Kali-specific DAST scripts (`run-dast-via-kali.py`) do not run natively on macOS

---

## Windows Setup (via WSL2 — Recommended)

For full JARVIS functionality on Windows, use **WSL2 (Windows Subsystem for Linux)**.
Native Python scripts work, but shell scripts require WSL2.

See **[WINDOWS-WSL-SETUP.md](./WINDOWS-WSL-SETUP.md)** for step-by-step WSL2 setup.

### Minimum: Native Python (partial functionality)

```powershell
# Clone the repo (PowerShell or Git Bash)
git clone <jarvis-repo> %USERPROFILE%\Cursor_Projects\JARVIS
cd %USERPROFILE%\Cursor_Projects\JARVIS

# Load credentials (Python wrapper — replaces source load-credentials.sh)
python Automation\load_credentials.py

# Bootstrap (partial — some tools require WSL2)
python Automation\jarvis-tool-bootstrap.py --regen --quiet

# Run a GitHub Security Assessment (Python wrapper)
python Automation\run-assessment-scan.py owner/repo
```

### Windows Path Notes
- `~` resolves to `C:\Users\{username}\Cursor_Projects\`
- All Python scripts use `Path.home()` and `pathlib.Path` — Windows paths work natively
- Shell scripts (`.sh`) require WSL2 or Git Bash
- `tempfile.gettempdir()` returns `%TEMP%` (e.g., `C:\Users\{user}\AppData\Local\Temp`)

### Windows Tool Alternatives

| Tool | Windows Install Command |
|------|------------------------|
| semgrep | `uv tool install semgrep` or `pip install semgrep` |
| trivy | `winget install AquaSecurity.Trivy` |
| grype | [GitHub Releases](https://github.com/anchore/grype/releases) (`windows_amd64.zip`) |
| syft | [GitHub Releases](https://github.com/anchore/syft/releases) (`windows_amd64.zip`) |
| checkov | `uv tool install checkov` or `pip install checkov` |
| gitleaks | `winget install gitleaks` |
| hadolint | `winget install Hadolint.Hadolint` |
| tfsec | `winget install tfsec` |
| nmap | `winget install nmap` |
| gh (GitHub CLI) | `winget install GitHub.cli` |
| snyk | `npm install -g snyk` |

---

## JARVIS_ROOT Override

In rare cases where auto-detection fails, set `JARVIS_ROOT` explicitly:

```bash
# Linux / macOS
export JARVIS_ROOT="$HOME/Cursor_Projects/JARVIS"

# Windows PowerShell
$env:JARVIS_ROOT = "$env:USERPROFILE\Cursor_Projects\JARVIS"
```

All Python scripts use `Path(__file__).resolve().parent.parent` as the canonical method,
which works on all platforms without this override.

---

## FFIEC Symlinks on Windows

The FFIEC scan run retention system creates a symlink `artifacts → scan-runs/<run_id>/artifacts`.
On Windows without Developer Mode, symlink creation raises `OSError errno 1314`.

JARVIS handles this gracefully — the symlink is a convenience feature; FFIEC artifacts
are always present in `scan-runs/<run_id>/artifacts/` regardless.

To enable symlinks on Windows (optional):
1. Enable Developer Mode: Settings → System → Developer Mode → On
2. OR: Run Cursor / terminal as Administrator

---

## Related Documentation

- [WINDOWS-WSL-SETUP.md](./WINDOWS-WSL-SETUP.md) — Step-by-step WSL2 setup
- [SCAN-RUN-SCHEMA.md](./SCAN-RUN-SCHEMA.md) — FFIEC scan run directory layout
- `.cursor/rules/04-security-scan-pipeline.md` — Platform entry point table
- `.cursor/rules/30-ffiec-scan-run-retention.md` — FFIEC retention rule
