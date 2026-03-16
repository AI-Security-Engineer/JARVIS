#!/usr/bin/env python3
"""
JARVIS: Ensure assessment folders have requisite documentation per framework rules.

For each project dir (e.g. last 10 assessments):
  1. If security-scan-repos/<name>/artifacts exist: run generate_security_assessment_deliverables
  2. Ensure reports/ has comprehensive report + threat-model visual (copy from deliverables + threat-models)
  3. Run convert_all_md_to_word_with_mermaid on reports/ for DOCX and mermaid_images

Threat models (OTM, XML, YAML, Mermaid) are generated project-wide by:
  - python3 Automation/generate_iriusrisk_threat_models.py
  - python3 Automation/generate_threat_model_mermaid.py
Run those once from repo root to refresh all projects.

Usage:
  python3 Automation/ensure_assessment_documentation.py --last 10
  python3 Automation/ensure_assessment_documentation.py --last-10-repos   # same 10 as run_last_10_repos_one_per_folder (by name)
  python3 Automation/ensure_assessment_documentation.py --project-dir ~/Cursor_Projects/Projects/DFH-dbk-cbs2-Security-Assessment
"""

import argparse
import subprocess
import sys
from pathlib import Path
from typing import List

JARVIS_ROOT = Path(__file__).resolve().parent.parent
PROJECTS_BASE = Path.home() / "Cursor_Projects" / "Projects"


def discover_artifact_dirs(project_dir: Path):
    base = project_dir / "security-scan-repos"
    if not base.is_dir():
        return []
    return [
        (name_dir.name, name_dir / "artifacts")
        for name_dir in base.iterdir()
        if name_dir.is_dir() and (name_dir / "artifacts").is_dir()
    ]


def has_artifacts(project_dir: Path) -> bool:
    return len(discover_artifact_dirs(project_dir)) > 0


def last_n_assessment_folders(n: int) -> List[Path]:
    """Return last N *-Security-Assessment folders by mtime (excluding Test, Polaris)."""
    if not PROJECTS_BASE.is_dir():
        return []
    dirs = [
        PROJECTS_BASE / d.name
        for d in PROJECTS_BASE.iterdir()
        if d.is_dir()
        and d.name.endswith("-Security-Assessment")
        and "Test" not in d.name
        and "Polaris" not in d.name
    ]
    dirs.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    return dirs[:n]


def folders_for_last_10_repos() -> List[Path]:
    """Return the 10 assessment folder paths from run_last_10_repos_one_per_folder.DEFAULT_REPOS (by name, not mtime)."""
    automation_dir = JARVIS_ROOT / "Automation"
    if str(automation_dir) not in sys.path:
        sys.path.insert(0, str(automation_dir))
    from assessment_folder_registry import generate_assessment_folder_name
    try:
        from run_last_10_repos_one_per_folder import DEFAULT_REPOS
    except ImportError:
        return []
    result = []
    for owner, repo, branch in DEFAULT_REPOS:
        name = generate_assessment_folder_name(owner, repo, branch)
        path = PROJECTS_BASE / name
        result.append(path)
    return result


def run_deliverables(project_dir: Path) -> bool:
    r = subprocess.run(
        [sys.executable, str(JARVIS_ROOT / "Automation" / "generate_security_assessment_deliverables.py"), "--project-dir", str(project_dir)],
        cwd=str(JARVIS_ROOT),
        capture_output=True,
        text=True,
        timeout=300,
    )
    if r.returncode != 0 and r.stderr:
        print(r.stderr, file=sys.stderr)
    return r.returncode == 0


def latest_deliverable_md(project_dir: Path):
    d = project_dir / "deliverables"
    if not d.is_dir():
        return None
    candidates = list(d.glob("Comprehensive-Security-Assessment-Report-*.md"))
    if not candidates:
        return None
    return max(candidates, key=lambda p: p.stat().st_mtime)


def latest_threat_model_visual(project_dir: Path):
    tm = project_dir / "threat-models"
    if not tm.is_dir():
        return None
    candidates = list(tm.glob("*-threat-model-visual.md"))
    if not candidates:
        return None
    return max(candidates, key=lambda p: p.stat().st_mtime)


def _repo_short_from_project_dir(project_dir: Path) -> str:
    """Derive repo short name for Rule 12.8.6 filename (e.g. DFH-dbk-niis-c-diis-Security-Assessment -> dbk-niis-c-diis)."""
    name = project_dir.name
    if name.endswith("-Security-Assessment"):
        name = name[: -len("-Security-Assessment")]
    for prefix in ("DFH-", "NCR-", "DBK-", "LodoSoftware-"):
        if name.startswith(prefix):
            name = name[len(prefix) :]
            break
    return name or "report"


def copy_to_reports(project_dir: Path) -> None:
    """Copy latest deliverable and threat-model visual to reports/ with Rule 12.8.6 date/time in filename."""
    reports = project_dir / "reports"
    reports.mkdir(parents=True, exist_ok=True)
    from datetime import datetime
    # Rule 12.8.6: COMPREHENSIVE-SECURITY-ASSESSMENT-{repo}-{YYYY-MM-DD-HHMM}.md
    ts = datetime.utcnow().strftime("%Y-%m-%d-%H%M")
    repo_short = _repo_short_from_project_dir(project_dir)
    # Comprehensive report
    md = latest_deliverable_md(project_dir)
    if md and md.exists():
        dest = reports / f"COMPREHENSIVE-SECURITY-ASSESSMENT-{repo_short}-{ts}.md"
        if not dest.exists() or dest.stat().st_mtime < md.stat().st_mtime:
            import shutil
            shutil.copy2(md, dest)
    # Threat model visual (same date/time for traceability)
    vis = latest_threat_model_visual(project_dir)
    if vis and vis.exists():
        dest = reports / f"Threat-Model-Mermaid-Visual-{repo_short}-{ts}.md"
        if not dest.exists() or dest.stat().st_mtime < vis.stat().st_mtime:
            import shutil
            shutil.copy2(vis, dest)


def run_convert_reports(project_dir: Path) -> bool:
    reports = project_dir / "reports"
    if not reports.is_dir():
        return True
    r = subprocess.run(
        [sys.executable, str(JARVIS_ROOT / "Automation" / "convert_all_md_to_word_with_mermaid.py"), "--path", str(reports)],
        cwd=str(JARVIS_ROOT),
        capture_output=True,
        text=True,
        timeout=120,
    )
    return r.returncode == 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Ensure assessment folders have requisite documentation.")
    ap.add_argument("--last", type=int, metavar="N", help="Process last N assessment folders (by mtime)")
    ap.add_argument("--last-10-repos", action="store_true", help="Process the 10 folders from run_last_10_repos_one_per_folder.DEFAULT_REPOS (by name)")
    ap.add_argument("--project-dir", type=str, action="append", dest="project_dirs", help="Process this project dir (repeatable)")
    ap.add_argument("--skip-deliverables", action="store_true", help="Do not run deliverables generator (only copy + convert)")
    ap.add_argument("--dry-run", action="store_true", help="Only print what would be done")
    args = ap.parse_args()

    if args.last:
        project_dirs = last_n_assessment_folders(args.last)
        print(f"Last {args.last} assessment folders: {[p.name for p in project_dirs]}")
    elif getattr(args, "last_10_repos", False):
        project_dirs = folders_for_last_10_repos()
        print(f"Last 10 repos (by name): {[p.name for p in project_dirs]}")
    elif args.project_dirs:
        project_dirs = [Path(p).expanduser().resolve() for p in args.project_dirs]
    else:
        print("Provide --last N, --last-10-repos, or --project-dir <path>", file=sys.stderr)
        return 1

    for project_dir in project_dirs:
        if not project_dir.is_dir():
            print(f"Skip (not a dir): {project_dir}")
            continue
        print(f"\n--- {project_dir.name} ---")
        if args.dry_run:
            print(f"  has_artifacts: {has_artifacts(project_dir)}")
            continue
        if has_artifacts(project_dir) and not args.skip_deliverables:
            if run_deliverables(project_dir):
                print("  Deliverables: OK")
            else:
                print("  Deliverables: FAILED (see stderr)")
        elif not has_artifacts(project_dir):
            print("  Deliverables: skipped (no security-scan-repos/artifacts)")
        copy_to_reports(project_dir)
        if run_convert_reports(project_dir):
            print("  Reports (MD→DOCX + mermaid): OK")
        else:
            print("  Reports convert: failed")
    print("\nDone.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
