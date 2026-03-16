#!/usr/bin/env python3
"""
JARVIS: Export framework to a staging directory for GitHub (no credentials or personal content).

Excludes: Projects/, jarvis-credentials/, Shared-Outputs/, Integrations/PAI/Context/Personal/,
conversion_audit_log.txt, node_modules/, venvs, and paths containing Scholarship-Aid, Compass, SAGE.
Keeps .gitignore and all framework files. Use the output as the content to push to a public repo.

Usage:
  python3 Automation/export_jarvis_for_github.py [--output /path/to/staging]
  Default output: JARVIS_ROOT/../JARVIS-export-YYYYMMDD
"""

from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path
from datetime import datetime

JARVIS_ROOT = Path(__file__).resolve().parent.parent

# Paths or patterns to exclude (relative to JARVIS_ROOT)
EXCLUDE_DIRS = {
    "Projects",
    "jarvis-credentials",
    "Shared-Outputs",
    "Archives",
    "runtime",
    "node_modules",
    ".venv",
    "venv",
    "env",
    ".git",
    "__pycache__",
    ".pytest_cache",
    "Integrations/PAI/Context/Personal",
    ".env-secrets",
}
EXCLUDE_FILES = {
    "conversion_audit_log.txt",
    "jarvis-credentials.tar.gz",
}
EXCLUDE_NAME_PATTERNS = re.compile(
    r"Scholarship-Aid|Compass|SAGE|Scholarship-AI-Agent",
    re.I,
)


def should_exclude(path: Path, root: Path) -> bool:
    try:
        rel = path.relative_to(root)
    except ValueError:
        return False
    parts = rel.parts
    for i in range(len(parts)):
        segment = parts[i]
        if segment in EXCLUDE_DIRS:
            return True
        if "/".join(parts[: i + 1]) == "Integrations/PAI/Context/Personal":
            return True
        if EXCLUDE_NAME_PATTERNS.search(segment):
            return True
    if path.is_file() and path.name in EXCLUDE_FILES:
        return True
    return False


def export_jarvis(output_dir: Path, root: Path) -> list[str]:
    errors = []
    copied = 0
    output_dir.mkdir(parents=True, exist_ok=True)
    for src in root.rglob("*"):
        if not src.is_file():
            continue
        try:
            if should_exclude(src, root):
                continue
            rel = src.relative_to(root)
            dest = output_dir / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dest)
            copied += 1
        except Exception as e:
            errors.append(f"{src}: {e}")
    if errors:
        for e in errors:
            print(e, file=sys.stderr)
    print(f"Copied {copied} files to {output_dir}", file=sys.stderr)
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Export JARVIS for GitHub (no credentials or personal)")
    parser.add_argument("--output", type=Path, default=None, help="Staging directory (default: ../JARVIS-export-YYYYMMDD)")
    args = parser.parse_args()
    out = args.output or (JARVIS_ROOT.parent / f"JARVIS-export-{datetime.now().strftime('%Y%m%d')}")
    errors = export_jarvis(out, JARVIS_ROOT)
    if errors:
        return 1
    print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
