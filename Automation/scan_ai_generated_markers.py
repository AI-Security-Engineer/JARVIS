#!/usr/bin/env python3
"""
Scan repository for AI-generated code markers (Rule 29).

Reports:
1. Files containing the marker @generated-by JARVIS-Agent (and optional alias).
2. Files listed in the MCP audit manifest (Shared-Outputs/logs/ai-generated-files.jsonl).
3. Optional: files in manifest but without marker (marker removed or never added).

Usage:
  python3 Automation/scan_ai_generated_markers.py [--root DIR] [--path SUBDIR] [--format json|text]
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

# Marker token (must match jarvis-mcp-server and Rule 29)
MARKER_TOKEN = "@generated-by JARVIS-Agent"
MARKER_ALIAS = "JARVIS-AI-GENERATED"

# Default paths relative to repo root
MANIFEST_REL = "Shared-Outputs/logs/ai-generated-files.jsonl"
DEFAULT_IGNORE_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", ".cursor"}
# Only scan extensions that can contain the marker (code/docs)
SCAN_EXTENSIONS = {".py", ".ts", ".js", ".jsx", ".tsx", ".sh", ".bash", ".java", ".go", ".rs", ".rb", ".md", ".sql", ".yaml", ".yml", ".html", ".htm", ".xml", ".c", ".cpp", ".h", ".hpp", ".cs", ".kt"}


def find_repo_root(start: Path) -> Path:
    """Find JARVIS repo root (directory containing .cursorrules or Automation/)."""
    current = start.resolve()
    for _ in range(20):
        if (current / ".cursorrules").exists() or (current / "Automation").is_dir():
            return current
        parent = current.parent
        if parent == current:
            break
        current = parent
    return start


def scan_for_markers(root: Path, restrict_path: Path | None) -> list[dict]:
    """Grep for marker token in text files under root (optionally under restrict_path)."""
    base = restrict_path if restrict_path else root
    if not base.is_dir():
        return []
    results = []
    for f in base.rglob("*"):
        if not f.is_file():
            continue
        if f.suffix.lower() not in SCAN_EXTENSIONS:
            continue
        rel_parts = f.relative_to(root).parts
        if any(part in DEFAULT_IGNORE_DIRS for part in rel_parts):
            continue
        # Rule 29: marker is in first 20 lines; only read that much for speed
        try:
            with open(f, encoding="utf-8", errors="replace") as fp:
                for i, line in enumerate(fp, start=1):
                    if i > 20:
                        break
                    if MARKER_TOKEN in line or MARKER_ALIAS in line:
                        results.append({
                            "file": str(f.relative_to(root)),
                            "line": i,
                            "snippet": line.strip()[:80],
                        })
                        break
        except OSError:
            continue
    return sorted(results, key=lambda x: (x["file"], x["line"]))


def load_manifest(root: Path) -> list[dict]:
    """Load ai-generated-files.jsonl; return list of { file_path, timestamp, source } with last timestamp per path."""
    manifest_path = root / MANIFEST_REL
    if not manifest_path.is_file():
        return []
    by_path: dict[str, str] = {}
    with open(manifest_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                entry = json.loads(line)
                fp = entry.get("file_path")
                ts = entry.get("timestamp", "")
                if fp:
                    by_path[fp] = ts
            except json.JSONDecodeError:
                continue
    return [{"file_path": p, "timestamp": t} for p, t in sorted(by_path.items())]


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Scan for AI-generated code markers (Rule 29). Reports files with marker and MCP manifest."
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=None,
        help="Repo root (default: auto-detect from cwd)",
    )
    parser.add_argument(
        "--path",
        type=Path,
        default=None,
        help="Restrict scan to this subdirectory (e.g. Automation/)",
    )
    parser.add_argument(
        "--format",
        choices=("text", "json"),
        default="text",
        help="Output format",
    )
    parser.add_argument(
        "--show-missing-marker",
        action="store_true",
        help="Report files in manifest that do not contain the marker",
    )
    args = parser.parse_args()

    root = args.root or find_repo_root(Path.cwd())
    restrict = None
    if args.path:
        restrict = (root / args.path) if not args.path.is_absolute() else args.path

    with_marker = scan_for_markers(root, restrict)
    manifest = load_manifest(root)

    if args.show_missing_marker and manifest:
        paths_with_marker = {r["file"] for r in with_marker}
        missing = [m for m in manifest if m["file_path"] not in paths_with_marker]
    else:
        missing = []

    out = {
        "root": str(root),
        "files_with_marker": with_marker,
        "files_in_mcp_manifest": manifest,
        "in_manifest_but_no_marker": missing if args.show_missing_marker else None,
    }

    if args.format == "json":
        print(json.dumps(out, indent=2))
        return 0

    # Text output
    print("AI-Generated Code Scan (Rule 29)")
    print("Root:", root)
    print()
    print("Files with marker (@generated-by JARVIS-Agent):")
    if not with_marker:
        print("  (none)")
    for r in with_marker:
        print(f"  {r['file']}:{r['line']}  {r['snippet']}")
    print()
    print("Files in MCP manifest (written via jarvis_write_file):")
    if not manifest:
        print("  (no manifest or empty)")
    for m in manifest:
        print(f"  {m['file_path']}  {m['timestamp']}")
    if missing:
        print()
        print("In manifest but no marker (--show-missing-marker):")
        for m in missing:
            print(f"  {m['file_path']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
