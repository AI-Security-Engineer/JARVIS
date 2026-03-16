#!/usr/bin/env python3
"""
JARVIS Tool Bootstrap -- Auto-detect, audit, and install missing security tools.

This is the JARVIS self-healing tool management system. It:
  1. Audits all Rule 08 + supplementary tools against the current host
  2. Identifies missing tools
  3. Auto-installs missing tools (with --fix flag)
  4. Updates .cursor/tool-inventory-local.json
  5. Regenerates .cursor/jarvis-kali-capabilities.json with fresh data

Designed to be run:
  - At session start (via capability-discovery.py or .cursorrules pre-chat)
  - Manually after system updates
  - As a CI/CD pre-flight check

Usage:
  python3 Automation/jarvis-tool-bootstrap.py                    # Audit only
  python3 Automation/jarvis-tool-bootstrap.py --fix              # Install missing
  python3 Automation/jarvis-tool-bootstrap.py --fix --no-sudo    # Install without sudo
  python3 Automation/jarvis-tool-bootstrap.py --fix --dry-run    # Show what would install
  python3 Automation/jarvis-tool-bootstrap.py --regen            # Regenerate capabilities JSON

Environment Variables:
  JARVIS_SUDO_MODE    auto|always|never   (default: auto)
  JARVIS_TOOL_TIMEOUT Default timeout     (default: 600)
  JARVIS_USE_DOCKER_TOOLS   If set (e.g. 1), skip local install and print docker run command

Author: JARVIS Framework
Date: 2026-02-12
Compliance: NIST CSF 2.0, FFIEC, Rule 08
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Optional

JARVIS_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(JARVIS_ROOT))

_home = Path.home()
_os_family = "darwin" if platform.system() == "Darwin" else ("windows" if platform.system() == "Windows" else "linux")
_arch = platform.machine().lower().replace("x86_64", "amd64").replace("aarch64", "arm64")

_extra_paths = [
    str(_home / ".local" / "bin"),
    str(_home / "bin"),
    str(_home / "go" / "bin"),
    str(_home / "tools" / "dependency-check" / "bin"),
    "/usr/local/bin",
    "/snap/bin",
]
if _os_family == "darwin":
    _extra_paths.extend(["/opt/homebrew/bin", "/usr/local/bin"])
for p in _extra_paths:
    if p not in os.environ.get("PATH", ""):
        os.environ["PATH"] = p + os.pathsep + os.environ.get("PATH", "")

try:
    from Automation.tool_runner import find_tool, check_sudo_available

    _HAS_TOOL_RUNNER = True
except ImportError:
    _HAS_TOOL_RUNNER = False

    def find_tool(name):
        path = shutil.which(name)
        return {
            "tool": name,
            "path": path,
            "installed": path is not None,
            "needs_sudo": False,
            "version": None,
        }

    def check_sudo_available():
        return {
            "sudo_available": shutil.which("sudo") is not None,
            "passwordless_sudo": False,
            "sudo_mode": "unknown",
        }


def _load_jarvis_credentials() -> Dict[str, str]:
    """Load credentials from jarvis-credentials/credentials.env (JARVIS Framework pattern).

    Reads the single source of truth for all JARVIS credentials.
    Falls back to environment variables if credentials.env is not found.
    Returns a dict of key=value pairs from the file.
    """
    creds = {}
    for root in [JARVIS_ROOT, _home / "Cursor_Projects" / "JARVIS"]:
        creds_file = root / "jarvis-credentials" / "credentials.env"
        if not creds_file.exists():
            continue
        try:
            for line in creds_file.read_text().splitlines():
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                k = k.strip()
                v = v.strip().strip("'\"").strip()
                if v:
                    creds[k] = v
        except OSError:
            continue
        break  # Only read from first found credentials file
    return creds


def _get_github_token() -> Optional[str]:
    """Get GitHub token using JARVIS Framework credential chain.

    Priority: credentials.env > environment variables.
    """
    creds = _load_jarvis_credentials()
    return (
        creds.get("GITHUB_ENTERPRISE_ADMIN_TOKEN")
        or creds.get("GITHUB_WORK_TOKEN")
        or creds.get("GITHUB_TOKEN")
        or creds.get("GITHUB_PERSONAL_ACCESS_TOKEN")
        or os.environ.get("GITHUB_ENTERPRISE_ADMIN_TOKEN")
        or os.environ.get("GITHUB_WORK_TOKEN")
        or os.environ.get("GITHUB_TOKEN")
    )


# ---------- Windows tool alternatives ----------------------------------------
# These are the recommended Windows-native install commands for JARVIS tools.
# On Windows, prefer WSL2 for full compatibility with all 30 Rule 08 tools.
# See Documentation/WINDOWS-WSL-SETUP.md for step-by-step WSL2 setup.

WINDOWS_TOOL_NOTES = {
    "semgrep":          "uv tool install semgrep   OR   pip install semgrep   OR   winget install Semgrep.Semgrep",
    "trivy":            "winget install AquaSecurity.Trivy",
    "grype":            "Download from https://github.com/anchore/grype/releases (windows_amd64.zip)",
    "syft":             "Download from https://github.com/anchore/syft/releases (windows_amd64.zip)",
    "checkov":          "uv tool install checkov   OR   pip install checkov",
    "gitleaks":         "winget install gitleaks   OR   choco install gitleaks",
    "hadolint":         "winget install Hadolint.Hadolint",
    "tfsec":            "winget install tfsec   OR   choco install tfsec",
    "osv-scanner":      "Download from https://github.com/google/osv-scanner/releases (windows_amd64.zip)",
    "nmap":             "winget install nmap   OR   https://nmap.org/download.html",
    "gh":               "winget install GitHub.cli",
    "nuclei":           "Download from https://github.com/projectdiscovery/nuclei/releases",
    "subfinder":        "Download from https://github.com/projectdiscovery/subfinder/releases",
    "httpx":            "Download from https://github.com/projectdiscovery/httpx/releases",
    "dependency-check": "winget install jeremylong.DependencyCheck",
    "snyk":             "npm install -g snyk   OR   winget install Snyk.Snyk",
}


# ---------- Install strategies -----------------------------------------------

INSTALL_STRATEGIES = {
    "semgrep": [
        {"type": "uv_tool", "package": "semgrep"},
        {"type": "pipx", "package": "semgrep"},
        {"type": "pip_user", "package": "semgrep"},
    ],
    "trivy": [
        {"type": "brew", "package": "trivy"},
        {
            "type": "script",
            "url": "https://raw.githubusercontent.com/aquasecurity/trivy/main/contrib/install.sh",
            "args": ["sh", "-s", "--", "-b", str(_home / "bin")],
        },
        {"type": "apt", "package": "trivy"},
    ],
    "grype": [
        {"type": "brew", "package": "grype"},
        {
            "type": "script",
            "url": "https://raw.githubusercontent.com/anchore/grype/main/install.sh",
            "args": ["sh", "-s", "--", "-b", str(_home / "bin")],
        },
    ],
    "osv-scanner": [
        {"type": "brew", "package": "osv-scanner"},
        {
            "type": "binary_gh",
            "repo": "google/osv-scanner",
            "asset_pattern": "linux_amd64",
            "asset_pattern_darwin": "darwin_" + ("arm64" if _arch == "arm64" else "amd64"),
            "asset_pattern_windows": "windows_amd64.zip",
            "dest": str(_home / ".local" / "bin" / "osv-scanner"),
        },
        {"type": "go_install", "path": "github.com/google/osv-scanner/cmd/osv-scanner@latest"},
    ],
    "dependency-check": [
        {"type": "custom", "func": "_install_dependency_check"},
    ],
    "snyk": [
        {"type": "brew", "package": "snyk"},
        {
            "type": "binary_url",
            "url": "https://static.snyk.io/cli/latest/snyk-macos"
            if _os_family == "darwin"
            else "https://static.snyk.io/cli/latest/snyk-linux",
            "dest": str(_home / ".local" / "bin" / "snyk"),
        },
    ],
    "syft": [
        {"type": "brew", "package": "syft"},
        {
            "type": "script",
            "url": "https://raw.githubusercontent.com/anchore/syft/main/install.sh",
            "args": ["sh", "-s", "--", "-b", str(_home / "bin")],
        },
        {"type": "apt", "package": "syft"},
    ],
    "nuclei": [
        {"type": "brew", "package": "nuclei"},
        {"type": "apt", "package": "nuclei"},
        {"type": "go_install", "path": "github.com/projectdiscovery/nuclei/v3/cmd/nuclei@latest"},
    ],
    "nikto": [
        {"type": "brew", "package": "nikto"},
        {"type": "apt", "package": "nikto"},
    ],
    "zap-baseline.py": [
        {"type": "brew_cask", "package": "zap"},
        {"type": "apt", "package": "zaproxy"},
    ],
    "sqlmap": [
        {"type": "brew", "package": "sqlmap"},
        {"type": "apt", "package": "sqlmap"},
    ],
    "ffuf": [
        {"type": "brew", "package": "ffuf"},
        {"type": "apt", "package": "ffuf"},
    ],
    "gobuster": [
        {"type": "brew", "package": "gobuster"},
        {"type": "apt", "package": "gobuster"},
    ],
    "whatweb": [
        {"type": "brew", "package": "whatweb"},
        {"type": "apt", "package": "whatweb"},
    ],
    "wpscan": [
        {"type": "brew", "package": "wpscan"},
        {"type": "apt", "package": "wpscan"},
    ],
    "httpx": [
        {"type": "brew", "package": "httpx"},
        {"type": "apt", "package": "httpx-toolkit"},
    ],
    "hadolint": [
        {"type": "brew", "package": "hadolint"},
        {
            "type": "binary_gh",
            "repo": "hadolint/hadolint",
            "asset_pattern": "Linux-x86_64",
            "asset_pattern_darwin": "Darwin-" + ("arm64" if _arch == "arm64" else "x86_64"),
            "asset_pattern_windows": "Windows-x86_64.exe",
            "dest": str(_home / ".local" / "bin" / "hadolint"),
        },
        {
            "type": "binary_url",
            "url": "https://github.com/hadolint/hadolint/releases/latest/download/hadolint-Linux-x86_64",
            "dest": str(_home / ".local" / "bin" / "hadolint"),
        },
    ],
    "docker": [
        {"type": "brew_cask", "package": "docker"},
        {"type": "apt", "package": "docker.io"},
    ],
    "docker-scout": [{"type": "custom", "func": "_install_docker_scout"}],
    "gitleaks": [
        {"type": "brew", "package": "gitleaks"},
        {"type": "apt", "package": "gitleaks"},
        {"type": "go_install", "path": "github.com/gitleaks/gitleaks/v8@latest"},
    ],
    "trufflehog": [
        {"type": "brew", "package": "trufflehog"},
        {"type": "apt", "package": "trufflehog"},
    ],
    "checkov": [
        {"type": "uv_tool", "package": "checkov"},
        {"type": "pipx", "package": "checkov"},
        {"type": "pip_user", "package": "checkov"},
    ],
    "tfsec": [
        {"type": "brew", "package": "tfsec"},
        {
            "type": "binary_gh",
            "repo": "aquasecurity/tfsec",
            "asset_pattern": "tfsec-linux-amd64",
            "asset_pattern_darwin": "tfsec-darwin-" + ("arm64" if _arch == "arm64" else "amd64"),
            "asset_pattern_windows": "tfsec-windows-amd64.exe",
            "dest": str(_home / ".local" / "bin" / "tfsec"),
        },
    ],
    "nmap": [
        {"type": "brew", "package": "nmap"},
        {"type": "apt", "package": "nmap"},
    ],
    "masscan": [
        {"type": "brew", "package": "masscan"},
        {"type": "apt", "package": "masscan"},
    ],
    "naabu": [
        {"type": "brew", "package": "naabu"},
        {"type": "apt", "package": "naabu"},
        {"type": "go_install", "path": "github.com/projectdiscovery/naabu/v2/cmd/naabu@latest"},
    ],
    "subfinder": [
        {"type": "brew", "package": "subfinder"},
        {"type": "apt", "package": "subfinder"},
        {
            "type": "go_install",
            "path": "github.com/projectdiscovery/subfinder/v2/cmd/subfinder@latest",
        },
    ],
    "gh": [
        {"type": "brew", "package": "gh"},
        {"type": "custom", "func": "_install_gh"},
    ],
    "mmdc": [
        {"type": "npm_global", "package": "@mermaid-js/mermaid-cli"},
    ],
    "pandoc": [
        {"type": "brew", "package": "pandoc"},
        {"type": "apt", "package": "pandoc"},
    ],
}


# ---------- Custom install functions -----------------------------------------


def _install_dependency_check(dry_run=False, use_sudo=True):
    if dry_run:
        return True, "Would download Dependency-Check from GitHub to ~/tools/"
    import urllib.request
    import zipfile

    try:
        req = urllib.request.Request(
            "https://api.github.com/repos/jeremylong/DependencyCheck/releases/latest",
            headers={"User-Agent": "jarvis-bootstrap/1.0"},
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read())
        ver = data["tag_name"].lstrip("v")
        zip_url = (
            f"https://github.com/jeremylong/DependencyCheck/releases/"
            f"download/v{ver}/dependency-check-{ver}-release.zip"
        )
        zip_path = Path(tempfile.gettempdir()) / "dc.zip"
        urllib.request.urlretrieve(zip_url, str(zip_path))
        tools_dir = _home / "tools"
        tools_dir.mkdir(parents=True, exist_ok=True)
        # Use zipfile so we control extraction and handle versioned top-level dir
        with zipfile.ZipFile(zip_path, "r") as zf:
            zf.extractall(tools_dir)
        # Release zip has e.g. dependency-check-8.4.0/; normalize to dependency-check/
        subdirs = [p for p in tools_dir.iterdir() if p.is_dir() and "dependency-check" in p.name.lower()]
        if not subdirs:
            zip_path.unlink(missing_ok=True)
            return False, "Zip did not contain expected dependency-check directory"
        actual = subdirs[0]
        target = tools_dir / "dependency-check"
        if actual.resolve() != target.resolve():
            if target.exists():
                shutil.rmtree(target)
            actual.rename(target)
        dc_bin = target / "bin" / "dependency-check.sh"
        if not dc_bin.exists():
            zip_path.unlink(missing_ok=True)
            return False, f"Bin not found: {dc_bin}"
        link = _home / ".local" / "bin" / "dependency-check"
        link.parent.mkdir(parents=True, exist_ok=True)
        if link.exists() or link.is_symlink():
            link.unlink()
        link.symlink_to(dc_bin)
        dc_bin.chmod(0o755)
        zip_path.unlink(missing_ok=True)
        return True, f"Installed dependency-check v{ver}"
    except Exception as e:
        return False, f"Failed: {e}"


def _install_docker_scout(dry_run=False, use_sudo=True):
    if dry_run:
        return True, "Would install Docker Scout CLI plugin"
    try:
        r = subprocess.run(
            [
                "bash",
                "-c",
                "curl -fsSL https://raw.githubusercontent.com/docker/scout-cli/main/install.sh | sh",
            ],
            capture_output=True,
            text=True,
            timeout=300,
        )
        wrapper = _home / ".local" / "bin" / "docker-scout"
        wrapper.parent.mkdir(parents=True, exist_ok=True)
        wrapper.write_text('#!/bin/bash\nexec docker scout "$@"\n')
        wrapper.chmod(0o755)
        if r.returncode == 0:
            return True, "Installed Docker Scout CLI plugin"
        if Path("/usr/local/lib/docker/cli-plugins/docker-scout").exists():
            return True, "Docker Scout installed (plugin mode)"
        return False, f"Script returned {r.returncode}: {r.stderr[:200]}"
    except Exception as e:
        return False, f"Failed: {e}"


def _install_gh(dry_run=False, use_sudo=True):
    if _os_family == "windows":
        if not shutil.which("tar"):
            return False, (
                "tar not found on Windows. Install via: winget install GnuWin32.Tar "
                "or use WSL2. See Documentation/WINDOWS-WSL-SETUP.md"
            )
    if dry_run:
        return True, "Would download GitHub CLI from GitHub releases"
    import urllib.request

    try:
        req = urllib.request.Request(
            "https://api.github.com/repos/cli/cli/releases/latest",
            headers={"User-Agent": "jarvis-bootstrap/1.0"},
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read())
        ver = data["tag_name"].lstrip("v")
        if _os_family == "darwin":
            plat = f"macOS_{_arch}"
        else:
            plat = f"linux_{_arch}"
        tar_url = (
            f"https://github.com/cli/cli/releases/download/"
            f"v{ver}/gh_{ver}_{plat}.tar.gz"
        )
        _tmp = Path(tempfile.gettempdir())
        tar_path = _tmp / "gh.tar.gz"
        urllib.request.urlretrieve(tar_url, str(tar_path))
        subprocess.run(
            ["tar", "xzf", str(tar_path), "-C", str(_tmp)], check=True, capture_output=True
        )
        src = _tmp / f"gh_{ver}_{plat}" / "bin" / "gh"
        dest = _home / ".local" / "bin" / "gh"
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(str(src), str(dest))
        dest.chmod(0o755)
        tar_path.unlink(missing_ok=True)
        shutil.rmtree(str(_tmp / f"gh_{ver}_{plat}"), ignore_errors=True)
        return True, f"Installed gh v{ver}"
    except Exception as e:
        return False, f"Failed: {e}"


# ---------- Install execution engine -----------------------------------------


def _run_install_strategy(tool_name, strategy, dry_run=False, use_sudo=True):
    stype = strategy["type"]

    if stype == "apt":
        if _os_family != "linux":
            return False, "apt is Linux only (use brew on macOS, WSL on Windows)"
        pkg = strategy["package"]
        if dry_run:
            return True, f"Would run: sudo apt install -y {pkg}"
        if not use_sudo:
            return False, "apt requires sudo (skipped: --no-sudo)"
        try:
            r = subprocess.run(
                ["sudo", "apt", "install", "-y", pkg], capture_output=True, text=True, timeout=300
            )
            return (r.returncode == 0, r.stdout[-200:] if r.returncode == 0 else r.stderr[-200:])
        except Exception as e:
            return False, str(e)

    elif stype in ("brew", "brew_cask"):
        if _os_family not in ("darwin", "linux"):
            return False, "brew is macOS/Linux only (use WSL on Windows)"
        pkg = strategy["package"]
        cask_flag = ["--cask"] if stype == "brew_cask" else []
        label = f"brew install {'--cask ' if cask_flag else ''}{pkg}"
        if dry_run:
            return True, f"Would run: {label}"
        brew_bin = shutil.which("brew")
        if not brew_bin:
            return False, "Homebrew not installed (see https://brew.sh)"
        try:
            r = subprocess.run(
                [brew_bin, "install"] + cask_flag + [pkg],
                capture_output=True, text=True, timeout=600,
            )
            return (r.returncode == 0, r.stdout[-200:] if r.returncode == 0 else r.stderr[-200:])
        except Exception as e:
            return False, str(e)

    elif stype == "pip_user":
        pkg = strategy["package"]
        if dry_run:
            return True, f"Would run: pip install --user {pkg}"
        try:
            r = subprocess.run(
                [sys.executable, "-m", "pip", "install", "--user", "--break-system-packages", pkg],
                capture_output=True,
                text=True,
                timeout=300,
            )
            return (r.returncode == 0, r.stdout[-200:] if r.returncode == 0 else r.stderr[-200:])
        except Exception as e:
            return False, str(e)

    elif stype == "uv_tool":
        pkg = strategy["package"]
        if dry_run:
            return True, f"Would run: uv tool install {pkg}"
        uv_bin = shutil.which("uv")
        if not uv_bin:
            return False, "uv not installed (pip install uv or see https://docs.astral.sh/uv)"
        try:
            r = subprocess.run(
                [uv_bin, "tool", "install", pkg],
                capture_output=True,
                text=True,
                timeout=300,
            )
            return (
                r.returncode in (0, 1),
                r.stdout[-200:] if r.returncode in (0, 1) else r.stderr[-200:],
            )
        except Exception as e:
            return False, str(e)

    elif stype == "pipx":
        pkg = strategy["package"]
        if dry_run:
            return True, f"Would run: pipx install {pkg}"
        pipx_bin = shutil.which("pipx")
        if not pipx_bin:
            return False, "pipx not installed"
        try:
            r = subprocess.run(
                [pipx_bin, "install", pkg], capture_output=True, text=True, timeout=600
            )
            return (
                r.returncode in (0, 1),
                r.stdout[-200:] if r.returncode in (0, 1) else r.stderr[-200:],
            )
        except Exception as e:
            return False, str(e)

    elif stype == "go_install":
        go_path = strategy["path"]
        if dry_run:
            return True, f"Would run: go install {go_path}"
        go_bin = shutil.which("go")
        if not go_bin:
            return False, "go not installed"
        try:
            env = os.environ.copy()
            env["GOBIN"] = str(_home / ".local" / "bin")
            r = subprocess.run(
                [go_bin, "install", go_path], capture_output=True, text=True, timeout=300, env=env
            )
            return (r.returncode == 0, r.stdout[-200:] if r.returncode == 0 else r.stderr[-200:])
        except Exception as e:
            return False, str(e)

    elif stype == "binary_url":
        url = strategy["url"]
        dest = Path(strategy["dest"])
        if dry_run:
            return True, f"Would download {url} to {dest}"
        try:
            import urllib.request

            dest.parent.mkdir(parents=True, exist_ok=True)
            urllib.request.urlretrieve(url, str(dest))
            dest.chmod(0o755)
            return True, f"Downloaded to {dest}"
        except Exception as e:
            return False, str(e)

    elif stype == "binary_gh":
        repo = strategy["repo"]
        pattern = strategy.get("asset_pattern")
        pattern_darwin = strategy.get("asset_pattern_darwin")
        pattern_windows = strategy.get("asset_pattern_windows")
        if _os_family == "darwin" and pattern_darwin:
            pattern = pattern_darwin
        elif _os_family == "windows" and pattern_windows:
            pattern = pattern_windows
        if not pattern:
            return False, "binary_gh requires asset_pattern (or asset_pattern_darwin/asset_pattern_windows)"
        dest = Path(strategy["dest"])
        if dry_run:
            return True, f"Would download {repo} release matching '{pattern}' to {dest}"
        try:
            import urllib.request

            req = urllib.request.Request(
                f"https://api.github.com/repos/{repo}/releases/latest",
                headers={"User-Agent": "jarvis-bootstrap/1.0"},
            )
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read())
            asset_url = None
            for asset in data.get("assets", []):
                nm = asset["name"].lower()
                if pattern.lower() in nm and not nm.endswith((".sig", ".pem", ".sha256")):
                    asset_url = asset["browser_download_url"]
                    break
            if not asset_url:
                return False, f"No asset matching '{pattern}' in {repo}"
            dest.parent.mkdir(parents=True, exist_ok=True)
            urllib.request.urlretrieve(asset_url, str(dest))
            dest.chmod(0o755)
            return True, f"Downloaded from {repo} to {dest}"
        except Exception as e:
            return False, str(e)

    elif stype == "script":
        url = strategy["url"]
        script_args = strategy.get("args", [])
        if dry_run:
            return True, f"Would run install script from {url}"
        try:
            import urllib.request

            sp = Path(tempfile.gettempdir()) / "jarvis-install-script.sh"
            urllib.request.urlretrieve(url, str(sp))
            cmd = script_args[:1] + [str(sp)] + script_args[1:]
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            sp.unlink(missing_ok=True)
            return (r.returncode == 0, r.stdout[-200:] if r.returncode == 0 else r.stderr[-200:])
        except Exception as e:
            return False, str(e)

    elif stype == "custom":
        func_name = strategy["func"]
        func = globals().get(func_name)
        if not func:
            return False, f"Custom function {func_name} not found"
        return func(dry_run=dry_run, use_sudo=use_sudo)

    elif stype == "npm_global":
        pkg = strategy["package"]
        if dry_run:
            return True, f"Would run: npm install -g {pkg}"
        npm_bin = shutil.which("npm")
        if not npm_bin:
            return False, "npm not installed"
        try:
            r = subprocess.run(
                [npm_bin, "install", "-g", pkg], capture_output=True, text=True, timeout=300
            )
            if r.returncode == 0:
                return True, r.stdout[-200:]
            if use_sudo:
                r = subprocess.run(
                    ["sudo", npm_bin, "install", "-g", pkg],
                    capture_output=True,
                    text=True,
                    timeout=300,
                )
                return (
                    r.returncode == 0,
                    r.stdout[-200:] if r.returncode == 0 else r.stderr[-200:],
                )
            return False, r.stderr[-200:]
        except Exception as e:
            return False, str(e)

    return False, f"Unknown strategy type: {stype}"


def install_tool(tool_name, dry_run=False, use_sudo=True):
    strategies = INSTALL_STRATEGIES.get(tool_name, [])
    if not strategies:
        return False, f"No install strategy defined for '{tool_name}'"
    errors = []
    for strat in strategies:
        success, msg = _run_install_strategy(tool_name, strat, dry_run=dry_run, use_sudo=use_sudo)
        if success:
            return True, msg
        errors.append(f"  [{strat['type']}] {msg}")
    return False, "All strategies failed:\n" + "\n".join(errors)


# ---------- Tool list --------------------------------------------------------

ALL_TOOLS = [
    ("semgrep", "SAST", "required"),
    ("trivy", "SCA", "required"),
    ("grype", "SCA", "recommended"),
    ("osv-scanner", "SCA", "required"),
    ("dependency-check", "SCA", "recommended"),
    ("snyk", "SCA", "recommended"),
    ("syft", "SBOM", "required"),
    ("nuclei", "DAST", "optional_dast"),
    ("nikto", "DAST", "optional_dast"),
    ("zap-baseline.py", "DAST", "optional_dast"),
    ("hadolint", "Container", "recommended"),
    ("docker", "Container", "recommended"),
    ("docker-scout", "Container", "recommended"),
    ("gitleaks", "Secrets", "recommended"),
    ("trufflehog", "Secrets", "recommended"),
    ("checkov", "IaC", "recommended"),
    ("tfsec", "IaC", "recommended"),
    ("gh", "Posture", "required"),
    ("nmap", "RECON", "optional_dast"),
    ("masscan", "RECON", "optional_dast"),
    ("naabu", "RECON", "optional_dast"),
    ("subfinder", "RECON", "optional_dast"),
    ("sqlmap", "DAST_supplementary", "optional_dast"),
    ("ffuf", "DAST_supplementary", "optional_dast"),
    ("gobuster", "DAST_supplementary", "optional_dast"),
    ("whatweb", "DAST_supplementary", "optional_dast"),
    ("wpscan", "DAST_supplementary", "optional_dast"),
    ("httpx", "DAST_supplementary", "optional_dast"),
    ("mmdc", "DocPipeline", "recommended"),
    ("pandoc", "DocPipeline", "recommended"),
]


# ---------- Audit ------------------------------------------------------------


def audit_all(quiet=False):
    results = []
    for name, category, requirement in ALL_TOOLS:
        info = find_tool(name)
        results.append(
            {
                "tool": name,
                "category": category,
                "rule08_requirement": requirement,
                "installed": info.get("installed", False),
                "path": info.get("path"),
                "version": info.get("version"),
                "needs_sudo": info.get("needs_sudo", False),
                "has_install_strategy": name in INSTALL_STRATEGIES,
            }
        )

    # GitHub API token (read from credentials.env per JARVIS Framework)
    token = _get_github_token()
    results.append(
        {
            "tool": "github-api",
            "category": "Posture",
            "rule08_requirement": "required",
            "installed": token is not None,
            "path": "jarvis-credentials/credentials.env",
            "version": "token present (credentials.env)"
            if token
            else "NO TOKEN - check jarvis-credentials/credentials.env",
            "needs_sudo": False,
            "has_install_strategy": False,
            "notes": "Read from jarvis-credentials/credentials.env (JARVIS single source of truth)",
        }
    )

    # OSV API
    osv_bin = shutil.which("osv-scanner")
    results.append(
        {
            "tool": "osv-api",
            "category": "VersionMap",
            "rule08_requirement": "required",
            "installed": osv_bin is not None,
            "path": osv_bin or "https://api.osv.dev/v1",
            "version": "via osv-scanner" if osv_bin else "API only",
            "needs_sudo": False,
            "has_install_strategy": False,
        }
    )

    installed_count = sum(1 for r in results if r["installed"])
    missing = [r for r in results if not r["installed"]]
    missing_req = [r for r in missing if r["rule08_requirement"] == "required"]
    missing_rec = [r for r in missing if r["rule08_requirement"] == "recommended"]
    req_rec = [r for r in results if r["rule08_requirement"] in ("required", "recommended")]
    inst_rr = [r for r in req_rec if r["installed"]]
    sudo_info = check_sudo_available()

    report = {
        "audit_metadata": {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "hostname": platform.node(),
            "os": f"{platform.system()} {platform.release()}",
            "arch": platform.machine(),
            "jarvis_root": str(JARVIS_ROOT),
            "python": sys.version.split()[0],
            "tool_runner_available": _HAS_TOOL_RUNNER,
        },
        "summary": {
            "total_tools": len(results),
            "installed": installed_count,
            "missing": len(missing),
            "missing_required": len(missing_req),
            "missing_recommended": len(missing_rec),
            "compliance_pct": round(len(inst_rr) / max(len(req_rec), 1) * 100, 1),
        },
        "sudo_environment": sudo_info,
        "tools": results,
        "missing": [
            {
                "tool": r["tool"],
                "category": r["category"],
                "requirement": r["rule08_requirement"],
                "auto_installable": r.get("has_install_strategy", False),
            }
            for r in missing
        ],
    }

    if not quiet:
        print(f"\n{'=' * 65}")
        print("  JARVIS Tool Bootstrap -- Audit Results")
        print(f"{'=' * 65}")
        print(f"  Total tools:         {len(results)}")
        print(f"  Installed:           {installed_count}")
        print(f"  Missing:             {len(missing)}")
        if missing_req:
            print(f"  MISSING REQUIRED:    {len(missing_req)}  <- ACTION NEEDED")
        if missing_rec:
            print(f"  Missing recommended: {len(missing_rec)}")
        print(f"  Rule 08 compliance:  {report['summary']['compliance_pct']}%")
        print(f"  Sudo available:      {sudo_info.get('sudo_available', False)}")
        print(f"  Sudo mode:           {sudo_info.get('sudo_mode', 'unknown')}")
        if missing:
            print("\n  Missing tools:")
            for m in missing:
                auto = " (auto-installable)" if m.get("has_install_strategy") else ""
                win_note = ""
                if _os_family == "windows":
                    _wn = WINDOWS_TOOL_NOTES.get(
                        m["tool"], "see Documentation/WINDOWS-WSL-SETUP.md"
                    )
                    win_note = f"  [Windows: {_wn}]"
                print(f"    - {m['tool']} [{m['category']}, {m['rule08_requirement']}]{auto}{win_note}")
        if _os_family == "windows" and missing:
            print("\n  TIP (Windows): Use WSL2 for full Rule 08 tool support.")
            print("  See Documentation/WINDOWS-WSL-SETUP.md")
        print(f"{'=' * 65}")

    return report


# ---------- Fix missing ------------------------------------------------------


def fix_missing(report, dry_run=False, use_sudo=True, quiet=False):
    missing = report.get("missing", [])
    installable = [m for m in missing if m.get("auto_installable")]
    if not installable:
        if not quiet:
            print("\n  No auto-installable missing tools. All clear!")
        return {"installed": [], "failed": [], "skipped": []}

    if not quiet:
        action = "Would install" if dry_run else "Installing"
        print(f"\n  {action} {len(installable)} missing tools...")

    installed_list = []
    failed_list = []
    for m in installable:
        tn = m["tool"]
        if not quiet:
            pfx = "[DRY RUN] " if dry_run else ""
            print(f"    {pfx}{tn}...", end=" ", flush=True)
        ok, msg = install_tool(tn, dry_run=dry_run, use_sudo=use_sudo)
        if ok:
            installed_list.append({"tool": tn, "message": msg})
            if not quiet:
                print(f"OK ({msg[:80]})")
        else:
            failed_list.append({"tool": tn, "message": msg})
            if not quiet:
                print("FAILED")
                for line in msg.splitlines():
                    print(f"      {line}")

    skipped = [m for m in missing if not m.get("auto_installable")]
    if not quiet:
        print(
            f"\n  Results: {len(installed_list)} installed, "
            f"{len(failed_list)} failed, {len(skipped)} skipped"
        )
        if skipped:
            print("  Skipped (manual action needed):")
            for s in skipped:
                print(f"    - {s['tool']} ({s['category']})")

    return {"installed": installed_list, "failed": failed_list, "skipped": skipped}


# ---------- Regenerate capabilities JSON -------------------------------------


def regenerate_capabilities_json(report, output_path=None, quiet=False):
    output_path = output_path or (JARVIS_ROOT / ".cursor" / "jarvis-kali-capabilities.json")
    tools_list = []
    by_category = {}
    for t in report["tools"]:
        if not t["installed"]:
            continue
        entry = {
            "tool": t["tool"],
            "category": t["category"],
            "interface": "CLI",
            "installed": True,
            "path": t.get("path"),
            "version": t.get("version"),
            "requires_sudo": t.get("needs_sudo", False),
            "rule08_requirement": t["rule08_requirement"],
        }
        tools_list.append(entry)
        cat = t["category"]
        if cat not in by_category:
            by_category[cat] = []
        by_category[cat].append(
            {
                "tool": t["tool"],
                "installed": True,
                "path": t.get("path"),
                "requires_sudo": t.get("needs_sudo", False),
            }
        )

    caps = {
        "source": "jarvis-tool-bootstrap",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "host": platform.node(),
        "user": os.environ.get("USER", "unknown"),
        "tools_checked": report["summary"]["total_tools"],
        "tools_installed": report["summary"]["installed"],
        "rule08_compliance_pct": report["summary"]["compliance_pct"],
        "tools": tools_list,
        "by_category": by_category,
        "sudo_environment": report.get("sudo_environment", {}),
        "preference": "Use CLI tools for Cursor/workflows; prefer non-interactive flags.",
        "docs": "Documentation/KALI-SECURITY-TOOLING.md",
        "base_pipeline": "Automation/run-security-scan-pipeline.py",
        "extended_pipeline": "Automation/extended_scan_tools.py",
        "dast_runner": "Automation/run-dast-via-kali.py",
        "github_assessment": "Automation/assess-github-repo.py",
        "rule": ".cursor/rules/08-appsec-pipeline-and-risk-acceptance.md",
        "bootstrap": "Automation/jarvis-tool-bootstrap.py",
    }

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w") as f:
        json.dump(caps, f, indent=2, default=str)
    if not quiet:
        print(f"\n  Regenerated: {output_path}")
        print(f"  Tools: {len(tools_list)} installed of {report['summary']['total_tools']} checked")
    return output_path


def update_tool_inventory(report, quiet=False):
    output_path = JARVIS_ROOT / ".cursor" / "tool-inventory-local.json"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w") as f:
        json.dump(report, f, indent=2, default=str)
    if not quiet:
        print(f"  Updated: {output_path}")
    return output_path


# ---------- CLI --------------------------------------------------------------


def main():
    parser = argparse.ArgumentParser(
        description="JARVIS Tool Bootstrap - Audit and auto-install security tools"
    )
    parser.add_argument("--fix", action="store_true", help="Auto-install missing tools")
    parser.add_argument(
        "--dry-run", action="store_true", help="Show what would be installed without doing it"
    )
    parser.add_argument("--no-sudo", action="store_true", help="Skip installs that require sudo")
    parser.add_argument(
        "--regen", action="store_true", help="Regenerate .cursor/jarvis-kali-capabilities.json"
    )
    parser.add_argument("--quiet", "-q", action="store_true", help="Suppress console output")
    parser.add_argument("--json-output", default=None, help="Path for JSON audit output")
    args = parser.parse_args()

    # Docker mode: skip local install, print how to run pipeline via container
    if os.environ.get("JARVIS_USE_DOCKER_TOOLS"):
        if not args.quiet:
            print("JARVIS_USE_DOCKER_TOOLS=1: skipping local tool install.")
            print("Run the pipeline via Docker:")
            print('  docker run --rm -v "$(pwd):/workspace" -w /workspace jarvis-tools:latest \\')
            print("    python3 Automation/run-security-scan-pipeline.py --repo owner/repo [--project-folder]")
            print("See Documentation/INSTALL-DOCKER-TOOLS.md for build and usage.")
        return 0

    # Phase 1: Audit
    report = audit_all(quiet=args.quiet)

    # Phase 2: Fix
    fix_results = None
    if args.fix:
        fix_results = fix_missing(
            report, dry_run=args.dry_run, use_sudo=not args.no_sudo, quiet=args.quiet
        )
        if fix_results["installed"] and not args.dry_run:
            if not args.quiet:
                print("\n  Re-auditing after install...")
            report = audit_all(quiet=True)
            if not args.quiet:
                print(
                    f"  Post-install: {report['summary']['installed']}/"
                    f"{report['summary']['total_tools']} tools installed"
                )
                print(f"  Rule 08 compliance: {report['summary']['compliance_pct']}%")

    # Phase 3: Update inventory
    update_tool_inventory(report, quiet=args.quiet)

    # Phase 4: Regenerate capabilities JSON
    if args.regen or (args.fix and fix_results and fix_results["installed"] and not args.dry_run):
        regenerate_capabilities_json(report, quiet=args.quiet)

    # Phase 5: JSON output
    if args.json_output:
        out = Path(args.json_output)
        if not out.is_absolute():
            out = JARVIS_ROOT / out
        out.parent.mkdir(parents=True, exist_ok=True)
        combined = {**report}
        if fix_results:
            combined["fix_results"] = fix_results
        with open(out, "w") as f:
            json.dump(combined, f, indent=2, default=str)
        if not args.quiet:
            print(f"  Full report: {out}")

    missing_req = report["summary"].get("missing_required", 0)
    return 1 if missing_req > 0 else 0


if __name__ == "__main__":
    sys.exit(main())
