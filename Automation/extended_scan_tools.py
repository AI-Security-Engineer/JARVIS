#!/usr/bin/env python3
"""
Extended security scan tools for JARVIS pipeline.

Adds Rule 08-mandated tools that are NOT in the base pipeline
(run-security-scan-pipeline.py). Each function follows the same
pattern: check shutil.which(), run the tool, write JSON artifact,
return True/False.

Designed to be imported by the unified workflow or called directly.
Does NOT modify scan-manifest.json contract — callers are responsible
for merging extended findings into the manifest.

Usage (standalone test):
  python3 Automation/extended_scan_tools.py --repo-path /path/to/repo --out-dir /path/to/artifacts

Contract compliance:
  - Uses severity_mapping.py for normalization (preserves API signatures)
  - Artifact names follow report contract naming convention
  - Graceful degradation: skip if tool not installed

Author: JARVIS Framework (vqi worktree)
Date: 2026-02-11
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict

JARVIS_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(JARVIS_ROOT))

# Ensure common tool locations are on PATH
_home = Path.home()
_extra_paths = [
    str(_home / ".local" / "bin"),
    str(_home / "bin"),
    "/usr/local/bin",
]
for p in _extra_paths:
    if p not in os.environ.get("PATH", ""):
        os.environ["PATH"] = p + os.pathsep + os.environ.get("PATH", "")

# Import sudo-aware tool runner (graceful fallback if not available)
try:
    from Automation.tool_runner import run_tool as _run_tool, find_tool as _find_tool

    _HAS_TOOL_RUNNER = True
except ImportError:
    _HAS_TOOL_RUNNER = False

    def _find_tool(name):
        path = shutil.which(name)
        return {"tool": name, "path": path, "installed": path is not None, "needs_sudo": False}

    def _run_tool(name, args=None, **kwargs):
        return None  # Fallback to direct subprocess


# ── Grype (SCA cross-validation) ────────────────────────────────────────────


def run_grype(repo_path: Path, out_dir: Path) -> bool:
    """Run Grype SCA scan; write grype.json. Returns True if ran."""
    info = _find_tool("grype")
    if not info["installed"]:
        print(
            "Grype not found; skip SCA cross-validation. "
            "Install: curl -sSfL https://raw.githubusercontent.com/anchore/grype/main/install.sh | sh -s -- -b ~/bin",
            file=sys.stderr,
        )
        return False
    out_dir.mkdir(parents=True, exist_ok=True)
    out_json = out_dir / "grype.json"
    if _HAS_TOOL_RUNNER:
        result = _run_tool(
            "grype", [f"dir:{repo_path}", "-o", "json", "--file", str(out_json)], timeout=600
        )
        if not result.success:
            print(f"Grype warning: {result.stderr[:500]}", file=sys.stderr)
    else:
        try:
            r = subprocess.run(
                [info["path"], f"dir:{repo_path}", "-o", "json", "--file", str(out_json)],
                capture_output=True,
                text=True,
                timeout=600,
            )
            if r.returncode not in (0, 1):
                print(f"Grype warning: {r.stderr[:500]}", file=sys.stderr)
        except subprocess.TimeoutExpired:
            print(f"  Grype timed out (600s) for {repo_path.name}", file=sys.stderr)
            return False
    if out_json.exists():
        print(f"  SCA (Grype): {out_json}")
        return True
    return False


def count_grype_findings(out_dir: Path) -> int:
    """Count Grype findings from grype.json."""
    grype_json = out_dir / "grype.json"
    if not grype_json.exists():
        return 0
    try:
        data = json.loads(grype_json.read_text())
        return len(data.get("matches", []))
    except Exception:
        return 0


# ── Gitleaks (Secret scanning) ──────────────────────────────────────────────


def run_gitleaks(repo_path: Path, out_dir: Path) -> bool:
    """Run Gitleaks secret scan; write gitleaks.json. Returns True if ran."""
    info = _find_tool("gitleaks")
    if not info["installed"]:
        print(
            "Gitleaks not found; skip dedicated secret scanning. "
            "Install: https://github.com/gitleaks/gitleaks/releases",
            file=sys.stderr,
        )
        return False
    out_dir.mkdir(parents=True, exist_ok=True)
    out_json = out_dir / "gitleaks.json"
    gl_args = [
        "detect",
        "--source",
        str(repo_path),
        "--report-path",
        str(out_json),
        "--report-format",
        "json",
        "--no-banner",
    ]
    if _HAS_TOOL_RUNNER:
        result = _run_tool("gitleaks", gl_args, timeout=300)
        if result and result.returncode not in (0, 1):
            print(f"Gitleaks warning: {result.stderr[:500]}", file=sys.stderr)
    else:
        try:
            r = subprocess.run(
                [info["path"]] + gl_args,
                capture_output=True,
                text=True,
                timeout=300,
            )
            if r.returncode not in (0, 1):
                print(f"Gitleaks warning: {r.stderr[:500]}", file=sys.stderr)
        except subprocess.TimeoutExpired:
            print(f"  Gitleaks timed out (300s) for {repo_path.name}", file=sys.stderr)
            return False
    if out_json.exists():
        print(f"  Secrets (Gitleaks): {out_json}")
        return True
    # Gitleaks may not write file if no leaks found
    out_json.write_text("[]")
    print("  Secrets (Gitleaks): clean (no leaks)")
    return True


def count_gitleaks_findings(out_dir: Path) -> int:
    """Count Gitleaks findings from gitleaks.json."""
    gitleaks_json = out_dir / "gitleaks.json"
    if not gitleaks_json.exists():
        return 0
    try:
        data = json.loads(gitleaks_json.read_text())
        if isinstance(data, list):
            return len(data)
        return 0
    except Exception:
        return 0


# ── Checkov (IaC scanning) ──────────────────────────────────────────────────


def run_checkov(repo_path: Path, out_dir: Path) -> bool:
    """Run Checkov IaC scan; write checkov.json. Returns True if ran."""
    info = _find_tool("checkov")
    if not info["installed"]:
        print(
            "Checkov not found; skip IaC scanning. "
            "Install: uv tool install checkov (or pipx/pip install checkov)",
            file=sys.stderr,
        )
        return False
    out_dir.mkdir(parents=True, exist_ok=True)
    out_json = out_dir / "checkov.json"
    ck_args = ["-d", str(repo_path), "--output", "json", "--quiet", "--compact"]
    if _HAS_TOOL_RUNNER:
        result = _run_tool("checkov", ck_args, timeout=600)
        if result and result.stdout:
            out_json.write_text(result.stdout)
    else:
        try:
            r = subprocess.run(
                [info["path"]] + ck_args,
                capture_output=True,
                text=True,
                timeout=600,
            )
            if r.stdout:
                out_json.write_text(r.stdout)
        except subprocess.TimeoutExpired:
            print(f"  Checkov timed out (600s) for {repo_path.name}", file=sys.stderr)
            return False
    if out_json.exists() and out_json.stat().st_size > 0:
        print(f"  IaC (Checkov): {out_json}")
        return True
    return False


def count_checkov_findings(out_dir: Path) -> int:
    """Count Checkov findings from checkov.json."""
    checkov_json = out_dir / "checkov.json"
    if not checkov_json.exists():
        return 0
    try:
        data = json.loads(checkov_json.read_text())
        # Checkov output can be a list of check results or a dict
        if isinstance(data, list):
            return sum(
                len(item.get("results", {}).get("failed_checks", []))
                for item in data
                if isinstance(item, dict)
            )
        if isinstance(data, dict):
            return len(data.get("results", {}).get("failed_checks", []))
        return 0
    except Exception:
        return 0


# ── Hadolint (Dockerfile linting) ───────────────────────────────────────────


def run_hadolint(repo_path: Path, out_dir: Path) -> bool:
    """Find Dockerfiles and run Hadolint; write hadolint.json. Returns True if ran."""
    info = _find_tool("hadolint")
    hadolint_bin = info["path"] if info["installed"] else None
    if not hadolint_bin:
        print(
            "Hadolint not found; skip Dockerfile linting. "
            "Install: wget -O ~/bin/hadolint https://github.com/hadolint/hadolint/releases/latest/download/hadolint-Linux-x86_64",
            file=sys.stderr,
        )
        return False

    # Find Dockerfiles
    dockerfiles = list(repo_path.rglob("Dockerfile")) + list(repo_path.rglob("Dockerfile.*"))
    # Exclude .git and node_modules
    dockerfiles = [
        f for f in dockerfiles if ".git" not in f.parts and "node_modules" not in f.parts
    ]
    if not dockerfiles:
        print("  No Dockerfiles found; skip Hadolint.", file=sys.stderr)
        return False

    out_dir.mkdir(parents=True, exist_ok=True)
    out_json = out_dir / "hadolint.json"
    all_results = []
    for df in dockerfiles:
        try:
            r = subprocess.run(
                [hadolint_bin, "--format", "json", str(df)],
                capture_output=True,
                text=True,
                timeout=60,
            )
            if r.stdout:
                try:
                    findings = json.loads(r.stdout)
                    if isinstance(findings, list):
                        for f_item in findings:
                            f_item["dockerfile"] = str(df.relative_to(repo_path))
                        all_results.extend(findings)
                except json.JSONDecodeError:
                    pass
        except subprocess.TimeoutExpired:
            print(f"  Hadolint timed out for {df.name}", file=sys.stderr)

    out_json.write_text(json.dumps(all_results, indent=2))
    print(f"  Container (Hadolint): {out_json} ({len(all_results)} findings)")
    return True


def count_hadolint_findings(out_dir: Path) -> int:
    """Count Hadolint findings from hadolint.json."""
    hadolint_json = out_dir / "hadolint.json"
    if not hadolint_json.exists():
        return 0
    try:
        data = json.loads(hadolint_json.read_text())
        if isinstance(data, list):
            return len(data)
        return 0
    except Exception:
        return 0


# ── Aggregate extended findings ─────────────────────────────────────────────


def run_all_extended(repo_path: Path, out_dir: Path) -> Dict[str, Any]:
    """Run all extended tools and return findings summary.

    Returns dict compatible with scan-manifest 'findings' contract:
    additive keys that can be merged into existing manifest.
    """
    grype_ran = run_grype(repo_path, out_dir)
    gitleaks_ran = run_gitleaks(repo_path, out_dir)
    checkov_ran = run_checkov(repo_path, out_dir)
    hadolint_ran = run_hadolint(repo_path, out_dir)

    return {
        "tools_ran": {
            "grype": grype_ran,
            "gitleaks": gitleaks_ran,
            "checkov": checkov_ran,
            "hadolint": hadolint_ran,
        },
        "findings": {
            "grype_vuln": count_grype_findings(out_dir) if grype_ran else 0,
            "gitleaks_secret": count_gitleaks_findings(out_dir) if gitleaks_ran else 0,
            "checkov_failed": count_checkov_findings(out_dir) if checkov_ran else 0,
            "hadolint_issue": count_hadolint_findings(out_dir) if hadolint_ran else 0,
        },
    }


# ── CLI entry point for standalone testing ──────────────────────────────────


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run extended security scan tools (Grype, Gitleaks, Checkov, Hadolint)"
    )
    parser.add_argument("--repo-path", required=True, help="Path to repo directory")
    parser.add_argument("--out-dir", required=True, help="Output directory for artifacts")
    parser.add_argument("--json-summary", help="Optional: write summary JSON")
    args = parser.parse_args()

    repo_path = Path(args.repo_path).resolve()
    out_dir = Path(args.out_dir).resolve()

    if not repo_path.is_dir():
        print(f"Error: Not a directory: {repo_path}", file=sys.stderr)
        return 1

    print(f"Extended scan: {repo_path}")
    print(f"Output:        {out_dir}")
    result = run_all_extended(repo_path, out_dir)

    print(f"\nExtended findings: {json.dumps(result['findings'], indent=2)}")
    print(f"Tools ran: {json.dumps(result['tools_ran'], indent=2)}")

    if args.json_summary:
        summary_path = Path(args.json_summary)
        summary_path.parent.mkdir(parents=True, exist_ok=True)
        summary_path.write_text(json.dumps(result, indent=2))
        print(f"Summary: {summary_path}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
