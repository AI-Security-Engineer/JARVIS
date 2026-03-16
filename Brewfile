# JARVIS Framework — Homebrew Dependencies (macOS)
# Install all:  brew bundle --file=Brewfile --no-lock
# Audit after:  python3 Automation/jarvis-tool-bootstrap.py --regen --quiet
#
# Formulae are ordered by JARVIS Rule 08 category.
# Casks are at the bottom (GUI / full-app installs).

# -- Prerequisites -----------------------------------------------------------
brew "python@3.12"
brew "node"
brew "go"
brew "pipx"
brew "uv"

# -- SAST --------------------------------------------------------------------
# semgrep installs via pipx (Python tool, not a Homebrew formula)

# -- SCA ---------------------------------------------------------------------
brew "trivy"
brew "grype"
brew "syft"
brew "osv-scanner"
brew "snyk"
# dependency-check: installed by bootstrap custom function (Java-based)

# -- Secrets -----------------------------------------------------------------
brew "gitleaks"
brew "trufflehog"

# -- IaC ---------------------------------------------------------------------
# checkov installs via pipx (Python tool)
brew "tfsec"

# -- Container ---------------------------------------------------------------
brew "hadolint"
# docker: see cask below

# -- Posture -----------------------------------------------------------------
brew "gh"

# -- RECON -------------------------------------------------------------------
brew "nmap"
brew "masscan"
brew "naabu"
brew "subfinder"

# -- DAST / Supplementary ---------------------------------------------------
brew "nuclei"
brew "nikto"
brew "sqlmap"
brew "ffuf"
brew "gobuster"
brew "httpx"
# whatweb, wpscan: available via brew on some taps; optional_dast tier

# -- Doc Pipeline ------------------------------------------------------------
brew "pandoc"
# mmdc (mermaid-cli): installed via npm — npm install -g @mermaid-js/mermaid-cli

# -- Casks (GUI / full apps) ------------------------------------------------
cask "docker"
# cask "zap"  # Uncomment if you need OWASP ZAP desktop
