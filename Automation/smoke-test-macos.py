#!/usr/bin/env python3
"""
macOS-specific smoke test for JARVIS Homebrew support.

Verifies that the JARVIS framework is correctly configured for macOS
(Homebrew, cross-platform scripts, bootstrap strategies).
"""

import importlib.util
import re
import subprocess
import sys
from pathlib import Path

JARVIS_ROOT = Path(__file__).resolve().parent.parent
AUTOMATION = JARVIS_ROOT / "Automation"


def run_check(name: str, ok: bool, desc: str) -> bool:
    status = "PASS" if ok else "FAIL"
    print(f"{status}: {desc}")
    return ok


def main() -> int:
    passed = 0
    total = 8

    # 1. Brewfile exists
    brewfile = JARVIS_ROOT / "Brewfile"
    if run_check("Brewfile", brewfile.exists(), "Brewfile exists"):
        passed += 1

    # 2. Bootstrap syntax
    bootstrap = AUTOMATION / "jarvis-tool-bootstrap.py"
    r = subprocess.run(
        [sys.executable, "-m", "py_compile", str(bootstrap)],
        capture_output=True,
        text=True,
        cwd=str(JARVIS_ROOT),
    )
    if run_check("Bootstrap syntax", r.returncode == 0, "Bootstrap compiles without syntax errors"):
        passed += 1

    # 3. brew_cask in bootstrap source
    src = bootstrap.read_text(encoding="utf-8")
    if run_check("brew_cask", "brew_cask" in src, "brew_cask appears in bootstrap source"):
        passed += 1

    # 4. All tools have non-apt strategy
    sys.path.insert(0, str(JARVIS_ROOT))
    spec = importlib.util.spec_from_file_location(
        "bootstrap", AUTOMATION / "jarvis-tool-bootstrap.py"
    )
    bootstrap_mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bootstrap_mod)
    INSTALL_STRATEGIES = bootstrap_mod.INSTALL_STRATEGIES
    ALL_TOOLS = bootstrap_mod.ALL_TOOLS
    tool_names = [t[0] for t in ALL_TOOLS]
    apt_only = [
        t for t in tool_names
        if t in INSTALL_STRATEGIES
        and all(s["type"] == "apt" for s in INSTALL_STRATEGIES[t])
    ]
    if run_check(
        "Non-apt strategy",
        len(apt_only) == 0,
        f"No tool is apt-only (apt-only: {apt_only or 'none'})",
    ):
        passed += 1

    # 5. No readlink -f in core scripts
    core_scripts = [
        "install-jarvis-macos.sh",
        "run-assessment-scan.sh",
        "load-credentials.sh",
        "test-github-multi-account.sh",
        "package-github-config.sh",
    ]
    bad_readlink = []
    for name in core_scripts:
        path = AUTOMATION / name
        if path.exists() and re.search(r"readlink\s+-f", path.read_text(encoding="utf-8")):
            bad_readlink.append(name)
    if run_check(
        "No readlink -f",
        len(bad_readlink) == 0,
        f"Core scripts without readlink -f ({bad_readlink or 'all ok'})",
    ):
        passed += 1

    # 6. No sed -i without extension in macOS-scoped scripts
    # Skip sed commands that run remotely via ssh (those target Linux hosts).
    # Handles backslash line-continuation (ssh ... \<newline>  "sed -i ...").
    platform_header = re.compile(r"#\s*PLATFORM:\s*Linux/macOS", re.I)
    gnu_sed_pat = re.compile(r"""sed\s+-i\s+['"]s""")
    bad_sed = []
    for sh in AUTOMATION.glob("*.sh"):
        text = sh.read_text(encoding="utf-8")
        if not platform_header.search(text):
            continue
        lines = text.splitlines()
        in_ssh_block = False
        for line in lines:
            stripped = line.strip()
            if "ssh " in line or "ssh\t" in line:
                in_ssh_block = True
            if in_ssh_block:
                if not stripped.endswith("\\"):
                    in_ssh_block = False
                continue
            if gnu_sed_pat.search(line):
                bad_sed.append(sh.name)
                break
    if run_check(
        "No GNU sed -i",
        len(bad_sed) == 0,
        f"macOS scripts without GNU sed -i ({bad_sed or 'all ok'})",
    ):
        passed += 1

    # 7. mmdc and pandoc in ALL_TOOLS
    has_mmdc = "mmdc" in tool_names
    has_pandoc = "pandoc" in tool_names
    if run_check(
        "mmdc and pandoc",
        has_mmdc and has_pandoc,
        f"mmdc and pandoc in ALL_TOOLS (mmdc={has_mmdc}, pandoc={has_pandoc})",
    ):
        passed += 1

    # 8. Dry-run bootstrap
    r = subprocess.run(
        [
            sys.executable,
            str(AUTOMATION / "jarvis-tool-bootstrap.py"),
            "--dry-run", "--fix", "--quiet",
        ],
        capture_output=True,
        text=True,
        cwd=str(JARVIS_ROOT),
    )
    if run_check("Dry-run bootstrap", r.returncode == 0, "Bootstrap dry-run --fix --quiet exits 0"):
        passed += 1

    print(f"\n{passed}/{total} checks passed")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
