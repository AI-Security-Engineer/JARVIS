#!/usr/bin/env python3
"""
Inventory local git repositories and extract remotes + local git identity settings.

Default scan roots:
  - ~/Cursor_Projects
  - ~/Documents

Usage:
  python3 Automation/git-repo-inventory.py --out Shared-Outputs/git-repo-inventory.md
  python3 Automation/git-repo-inventory.py --roots /path/one /path/two
"""

from __future__ import annotations

import argparse
import os
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Optional, Tuple


@dataclass(frozen=True)
class RepoInfo:
    path: str
    remotes: List[str]
    user_email: Optional[str]
    user_name: Optional[str]
    credential_helper: Optional[str]


def _run(cmd: List[str], cwd: Optional[str] = None) -> Tuple[int, str]:
    p = subprocess.run(
        cmd,
        cwd=cwd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    return p.returncode, (p.stdout or "").strip()


def _is_git_repo_dir(path: Path) -> bool:
    # Handles normal repos with ".git/" and worktrees with ".git" file.
    git_path = path / ".git"
    return git_path.is_dir() or git_path.is_file()


def _find_candidate_repos(roots: Iterable[Path]) -> List[Path]:
    repos: List[Path] = []
    seen: set[str] = set()
    for root in roots:
        if not root.exists():
            continue
        for dirpath, dirnames, filenames in os.walk(root):
            p = Path(dirpath)
            # Skip huge/cachey paths
            parts = set(p.parts)
            if ".cache" in parts or "node_modules" in parts or "venv" in parts:
                dirnames[:] = []
                continue
            if _is_git_repo_dir(p):
                rp = str(p.resolve())
                if rp not in seen:
                    seen.add(rp)
                    repos.append(p)
                # Don't descend further; nested repos are rare and usually irrelevant
                dirnames[:] = []
    return sorted(repos, key=lambda x: str(x))


def _get_repo_info(repo_dir: Path) -> RepoInfo:
    rc, toplevel = _run(["git", "rev-parse", "--show-toplevel"], cwd=str(repo_dir))
    if rc != 0 or not toplevel:
        toplevel = str(repo_dir.resolve())

    remotes: List[str] = []
    rc, remote_out = _run(["git", "remote", "-v"], cwd=toplevel)
    if rc == 0 and remote_out:
        # normalize duplicates (fetch/push)
        seen = set()
        for line in remote_out.splitlines():
            line = line.strip()
            if not line:
                continue
            # format: origin <url> (fetch)
            parts = line.split()
            if len(parts) >= 2:
                u = parts[1]
                if u not in seen:
                    seen.add(u)
                    remotes.append(u)

    def get_local(key: str) -> Optional[str]:
        rc2, out2 = _run(["git", "config", "--local", "--get", key], cwd=toplevel)
        return out2 if rc2 == 0 and out2 else None

    return RepoInfo(
        path=toplevel,
        remotes=remotes,
        user_email=get_local("user.email"),
        user_name=get_local("user.name"),
        credential_helper=get_local("credential.helper"),
    )


def _to_markdown(repos: List[RepoInfo]) -> str:
    lines: List[str] = []
    lines.append("# Local Git Repo Inventory")
    lines.append("")
    lines.append("This report lists discovered git repos, their remotes, and local git identity settings.")
    lines.append("")
    lines.append("| Repo | Remotes | user.email | user.name | credential.helper |")
    lines.append("|---|---|---|---|---|")
    for r in repos:
        remotes = "<br/>".join(r.remotes) if r.remotes else ""
        lines.append(
            f"| `{r.path}` | {remotes} | {r.user_email or ''} | {r.user_name or ''} | {r.credential_helper or ''} |"
        )
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--roots",
        nargs="*",
        default=[
            str(Path.home() / "Cursor_Projects"),
            str(Path.home() / "Documents"),
        ],
        help="Root directories to scan.",
    )
    parser.add_argument(
        "--out",
        default="Shared-Outputs/git-repo-inventory.md",
        help="Output markdown path (relative to JARVIS root if relative).",
    )
    args = parser.parse_args()

    roots = [Path(p) for p in args.roots]
    repos = _find_candidate_repos(roots)
    infos = [_get_repo_info(p) for p in repos]
    md = _to_markdown(infos)

    out_path = Path(args.out)
    if not out_path.is_absolute():
        # Treat relative as relative to current working directory (expected: JARVIS root)
        out_path = Path.cwd() / out_path
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(md, encoding="utf-8")
    print(f"Wrote {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
