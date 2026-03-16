#!/usr/bin/env python3
"""
Build a ZIP of the LightCLI follow-along page and assets for audience distribution.
Facilitators attach this ZIP to the Confluence training page so readers can download
and run the follow-along on their own machine.

Usage:
  python3 Automation/build_lightcli_follow_along_zip.py
  # Output: Projects/AI-Micro-Courses/deliverables/lightcli-follow-along.zip

From the JARVIS repo root.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import zipfile

JARVIS_ROOT = Path(__file__).resolve().parent.parent
WEB_DIR = JARVIS_ROOT / "Projects" / "AI-Micro-Courses" / "web"
DEFAULT_OUTPUT = JARVIS_ROOT / "Projects" / "AI-Micro-Courses" / "deliverables" / "lightcli-follow-along.zip"

# Paths to include (relative to WEB_DIR). HTML + assets so extracted folder works when opened.
INCLUDE = [
    "lightcli-training-follow-along.html",
    "assets/diagrams/process-flow.png",
    "assets/diagrams/data-flow.png",
    "assets/diagrams/flame-profile.png",
]
# Also include any .mmd and assets/vendor if present
INCLUDE_GLOB = [
    "assets/diagrams/*.png",
    "assets/diagrams/*.mmd",
    "assets/vendor/*",
]


def main() -> int:
    parser = argparse.ArgumentParser(description="Build LightCLI follow-along ZIP for distribution.")
    parser.add_argument(
        "--output",
        default=str(DEFAULT_OUTPUT),
        help="Output ZIP path",
    )
    parser.add_argument(
        "--web-dir",
        default=str(WEB_DIR),
        help="Web directory (repo Projects/.../web)",
    )
    args = parser.parse_args()

    web_dir = Path(args.web_dir).resolve()
    out_path = Path(args.output).resolve()

    if not web_dir.is_dir():
        print(f"Error: web directory not found: {web_dir}", flush=True)
        return 1

    out_path.parent.mkdir(parents=True, exist_ok=True)

    to_add: list[tuple[Path, str]] = []  # (absolute path, archive name)

    for name in INCLUDE:
        p = web_dir / name
        if p.exists():
            to_add.append((p, name))

    for pattern in INCLUDE_GLOB:
        for p in web_dir.glob(pattern):
            if p.is_file():
                rel = p.relative_to(web_dir)
                to_add.append((p, str(rel)))

    # Deduplicate by archive name
    seen: set[str] = set()
    unique: list[tuple[Path, str]] = []
    for abspath, archname in to_add:
        if archname not in seen:
            seen.add(archname)
            unique.append((abspath, archname))

    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for abspath, archname in sorted(unique, key=lambda x: x[1]):
            zf.write(abspath, archname)

    print(f"Wrote {len(unique)} files to {out_path}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
