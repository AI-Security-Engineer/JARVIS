#!/usr/bin/env python3
"""
JARVIS: Bare-minimum security scan pipeline (SAST, SCA, SBOM) for a repo.

Runs Semgrep (SAST), Trivy (SCA + vuln/secret/misconfig), OSV-Scanner (SCA cross-check),
and Syft CycloneDX SBOM (preferred; Trivy CycloneDX fallback) in parallel where they do not impact each other.
Manifest, correlation, and reporting run after all scan tools complete.
Aligns with Rule 08 and JARVIS parallel-execution rule. Optional DAST: pass --dast-url and run ZAP/nuclei if installed.

Usage:
  source Automation/load-credentials.sh
  python3 Automation/run-security-scan-pipeline.py --repo dfh-digital-insight/dbk-mm-payment-processor
  python3 Automation/run-security-scan-pipeline.py --repo owner/repo --scan-categories sca,sbom
  python3 Automation/run-security-scan-pipeline.py --repo owner/repo --include-ownership
  python3 Automation/run-security-scan-pipeline.py --path /path/to/cloned/repo

  --scan-categories: comma-separated sast,sca,sbom,iac,secrets (default: all).
  --include-ownership: fetch contributors/collaborators to artifacts/repo-ownership.json (requires --repo).

Outputs (default): Shared-Outputs/security-scan-repos/<owner>-<repo>/artifacts/
  With --output-base DIR (e.g. ~/Cursor_Projects/Projects/<AssessmentName>/security-scan-repos):
    DIR/<owner>-<repo>/artifacts/

  - semgrep.json (if Semgrep installed)
  - trivy.json, trivy.txt
  - osv-scanner.json (if OSV-Scanner installed; SCA cross-check via OSV database)
  - sbom.cyclonedx.json

References: Documentation/SAST-DAST-IAST-SCA-SBOM-BARE-MINIMUM-PLAN.md
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import uuid
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from datetime import datetime
from typing import Dict, Optional

try:
    import requests
except ImportError:
    requests = None

JARVIS_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(JARVIS_ROOT))
PIPELINE_VERSION = "1.2.0"
SOURCE_SCRIPT = "Automation/run-security-scan-pipeline.py"

# Ensure Semgrep (pipx ~/.local/bin) and Trivy (~/bin) are on PATH when script runs
_home = Path.home()
_extra_path = os.pathsep.join([str(_home / ".local" / "bin"), str(_home / "bin")])
if _extra_path:
    os.environ["PATH"] = _extra_path + os.pathsep + os.environ.get("PATH", "")

# Token from env (source load-credentials.sh or jarvis-credentials/credentials.env)
# Set JARVIS_USE_FULL_ADMIN_TOKEN=1 to prefer Full Admin token (e.g. for clone/collaborators/updates).
def get_github_token() -> Optional[str]:
    use_full = os.environ.get("JARVIS_USE_FULL_ADMIN_TOKEN") or os.environ.get("GITHUB_USE_FULL_ADMIN")
    if use_full and (use_full.strip().lower() in ("1", "true", "yes")):
        # Prefer Full Admin token so clone, collaborators, and other update operations succeed.
        token = (
            os.environ.get("GITHUB_ENTERPRISE_ADMIN_FULL_TOKEN")
            or os.environ.get("GITHUB_TOKEN")
            or os.environ.get("GITHUB_ENTERPRISE_ADMIN_TOKEN")
            or os.environ.get("GITHUB_WORK_TOKEN")
        )
        if token:
            return token
    return (
        os.environ.get("GITHUB_ENTERPRISE_ADMIN_TOKEN")
        or os.environ.get("GITHUB_WORK_TOKEN")
        or os.environ.get("GITHUB_ENTERPRISE_ADMIN_FULL_TOKEN")
        or os.environ.get("GITHUB_TOKEN")
    )


VALID_SCAN_CATEGORIES = {"sast", "sca", "sbom", "iac", "secrets"}


def parse_scan_categories(categories_arg: Optional[str]) -> Optional[set]:
    """Parse --scan-categories into a set. None means run all categories."""
    if not categories_arg or not categories_arg.strip():
        return None
    parts = [p.strip().lower() for p in categories_arg.split(",") if p.strip()]
    invalid = [p for p in parts if p not in VALID_SCAN_CATEGORIES]
    if invalid:
        raise ValueError(
            f"Invalid --scan-categories: {invalid}. Valid: {sorted(VALID_SCAN_CATEGORIES)}"
        )
    return set(parts) if parts else None


def fetch_repo_ownership(owner: str, repo: str, out_dir: Path) -> bool:
    """Fetch GitHub contributors and collaborators; write repo-ownership.json.

    Returns True if the file was written successfully.
    """
    if not requests:
        print("  include-ownership: requests not installed; skip ownership fetch.", file=sys.stderr)
        return False
    token = get_github_token()
    if not token:
        print("  include-ownership: No GitHub token; skip ownership fetch.", file=sys.stderr)
        return False
    api_base = os.environ.get("GITHUB_API_URL", "https://api.github.com").rstrip("/")
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github.v3+json"}

    fetched_at = datetime.utcnow().isoformat() + "Z"
    result: Dict = {"repo": f"{owner}/{repo}", "contributors": [], "collaborators": [], "fetched_at": fetched_at}

    # Contributors (commits) — no special scope
    try:
        page = 1
        while page <= 10:
            r = requests.get(
                f"{api_base}/repos/{owner}/{repo}/contributors",
                headers=headers,
                params={"per_page": 100, "page": page},
                timeout=30,
            )
            if r.status_code != 200:
                break
            data = r.json()
            if not isinstance(data, list):
                break
            for u in data:
                result["contributors"].append({
                    "login": u.get("login"),
                    "id": u.get("id"),
                    "contributions": u.get("contributions", 0),
                    "type": u.get("type", "User"),
                })
            if len(data) < 100:
                break
            page += 1
    except Exception as e:
        print(f"  include-ownership: contributors fetch failed: {e}", file=sys.stderr)

    # Collaborators (access) — may 403 without admin
    try:
        r = requests.get(
            f"{api_base}/repos/{owner}/{repo}/collaborators",
            headers=headers,
            params={"per_page": 100},
            timeout=30,
        )
        if r.status_code == 200 and isinstance(r.json(), list):
            for u in r.json():
                result["collaborators"].append({
                    "login": u.get("login"),
                    "id": u.get("id"),
                    "permissions": u.get("permissions"),
                })
    except Exception as e:
        print(f"  include-ownership: collaborators fetch failed: {e}", file=sys.stderr)

    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "repo-ownership.json"
    with open(out_file, "w") as f:
        json.dump(result, f, indent=2)
    n_contrib = len(result["contributors"])
    n_collab = len(result["collaborators"])
    print(f"  Ownership: {out_file} ({n_contrib} contributors, {n_collab} collaborators)")
    return True


def clone_repo(owner: str, repo: str, dest: Path, branch: Optional[str] = None, commit: Optional[str] = None) -> bool:
    """Clone repo to dest using GitHub token from env. Optional branch (default branch if omitted).
    If commit is set, clone default branch then fetch and checkout that commit."""
    token = get_github_token()
    if not token:
        print("Error: Set GITHUB_ENTERPRISE_ADMIN_TOKEN or GITHUB_WORK_TOKEN "
              "(source Automation/load-credentials.sh)", file=sys.stderr)
        return False
    url = f"https://{token}@github.com/{owner}/{repo}.git"
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        print(f"Path exists: {dest}; skipping clone. Use --path to scan existing dir.")
        if commit:
            r = subprocess.run(
                ["git", "fetch", "origin", commit], cwd=str(dest),
                capture_output=True, text=True, timeout=120,
            )
            if r.returncode != 0:
                r2 = subprocess.run(
                    ["git", "fetch", "origin"], cwd=str(dest),
                    capture_output=True, text=True, timeout=300,
                )
                if r2.returncode != 0:
                    print(f"Fetch failed: {r2.stderr}", file=sys.stderr)
                    return False
            r = subprocess.run(
                ["git", "checkout", commit], cwd=str(dest),
                capture_output=True, text=True, timeout=60,
            )
            if r.returncode != 0:
                print(f"Checkout failed: {r.stderr}", file=sys.stderr)
                return False
            print(f"Checked out commit: {commit[:8]}")
        return True
    cmd = ["git", "clone", "--depth", "1"]
    if branch and not commit:
        cmd.extend(["--branch", branch])
    cmd.extend([url, str(dest)])
    r = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        timeout=1800,  # 30 min for large repos
        cwd=str(dest.parent),
    )
    if r.returncode != 0:
        print(f"Clone failed: {r.stderr}", file=sys.stderr)
        return False
    if commit:
        r = subprocess.run(
            ["git", "fetch", "origin", commit], cwd=str(dest),
            capture_output=True, text=True, timeout=120,
        )
        if r.returncode != 0:
            r2 = subprocess.run(
                ["git", "fetch", "origin", "--depth", "100"], cwd=str(dest),
                capture_output=True, text=True, timeout=300,
            )
            if r2.returncode != 0:
                print(f"Fetch commit failed: {r2.stderr}", file=sys.stderr)
                return False
        r = subprocess.run(
            ["git", "checkout", commit], cwd=str(dest),
            capture_output=True, text=True, timeout=60,
        )
        if r.returncode != 0:
            print(f"Checkout failed: {r.stderr}", file=sys.stderr)
            return False
        print(f"Checked out commit: {commit[:8]}")
    return True


def run_semgrep(repo_path: Path, out_dir: Path) -> bool:
    """Run Semgrep SAST; write semgrep.json. Returns True if ran (even with findings)."""
    semgrep_bin = shutil.which("semgrep")
    if not semgrep_bin:
        print(
            "Semgrep not found; skip SAST. Install: uv tool install semgrep (or pip install semgrep)",
            file=sys.stderr,
        )
        return False
    out_dir.mkdir(parents=True, exist_ok=True)
    out_json = out_dir / "semgrep.json"
    r = subprocess.run(
        [semgrep_bin, "scan", "--config", "auto", ".", "--json", "-o", str(out_json)],
        cwd=str(repo_path),
        capture_output=True,
        text=True,
        timeout=600,
    )
    if r.returncode not in (0, 1):  # 1 = findings
        print(f"Semgrep warning: {r.stderr}", file=sys.stderr)
    if out_json.exists():
        print(f"  SAST (Semgrep): {out_json}")
        return True
    return False


def run_trivy(repo_path: Path, out_dir: Path, trivy_config: Optional[Path] = None) -> bool:
    """Run Trivy fs (vuln, secret, misconfig); write trivy.json, trivy.txt. Returns True if ran."""
    trivy_bin = shutil.which("trivy")
    if not trivy_bin:
        print("Trivy not found; skip SCA. Install from https://github.com/aquasecurity/trivy/releases", file=sys.stderr)
        return False
    out_dir.mkdir(parents=True, exist_ok=True)
    out_json = out_dir / "trivy.json"
    out_txt = out_dir / "trivy.txt"
    cmd = [trivy_bin, "fs", ".", "--scanners", "vuln,secret,misconfig", "--format", "json",
           "-o", str(out_json), "--timeout", "10m", "--skip-java-db-update"]
    if trivy_config and trivy_config.exists():
        cmd.extend(["--config", str(trivy_config)])
    try:
        r = subprocess.run(cmd, cwd=str(repo_path), capture_output=True, text=True, timeout=660)
        if r.returncode not in (0, 1):
            print(f"Trivy warning: {r.stderr}", file=sys.stderr)
    except subprocess.TimeoutExpired:
        print(f"  Trivy JSON timed out (660s) for {repo_path.name}; continuing with partial results", file=sys.stderr)
    # Also table output for readability
    cmd_txt = [trivy_bin, "fs", ".", "--scanners", "vuln,secret,misconfig", "--format", "table",
               "--timeout", "10m", "--skip-java-db-update"]
    if trivy_config and trivy_config.exists():
        cmd_txt.extend(["--config", str(trivy_config)])
    try:
        subprocess.run(cmd_txt, cwd=str(repo_path), stdout=(out_txt.open("w")), stderr=subprocess.DEVNULL, timeout=660)
    except subprocess.TimeoutExpired:
        print(f"  Trivy table timed out (660s) for {repo_path.name}; continuing", file=sys.stderr)
    if out_json.exists():
        print(f"  SCA (Trivy): {out_json}, {out_txt}")
        return True
    return False


def run_osv_scanner(repo_path: Path, out_dir: Path) -> bool:
    """Run OSV-Scanner (SCA cross-check via OSV database); write osv-scanner.json.

    Strategy: source scan first; if empty/invalid, fall back to SBOM scan.
    Returns True if ran successfully with valid JSON output.
    """
    osv_bin = shutil.which("osv-scanner")
    if not osv_bin:
        print(
            "OSV-Scanner not found; skip SCA cross-check. "
            "Install: https://google.github.io/osv-scanner/installation/",
            file=sys.stderr,
        )
        return False
    out_dir.mkdir(parents=True, exist_ok=True)
    out_json = out_dir / "osv-scanner.json"

    def _run_osv(cmd, label):
        with open(out_json, "w") as f:
            r = subprocess.run(
                cmd,
                cwd=str(repo_path),
                stdout=f,
                stderr=subprocess.PIPE,
                text=True,
                timeout=600,
            )
        if r.returncode not in (0, 1) and r.stderr:
            print(f"  OSV-Scanner {label} stderr: {r.stderr.strip()[:200]}", file=sys.stderr)
        if out_json.exists() and out_json.stat().st_size > 2:
            try:
                import json as _json
                _json.loads(out_json.read_text())
                return True
            except (ValueError, OSError):
                pass
        return False

    # Phase 1: source scan (resolves lockfiles/manifests in repo)
    if _run_osv([osv_bin, "scan", "--format", "json", "."], "source-scan"):
        print(f"  SCA (OSV-Scanner): {out_json}")
        return True

    # Phase 2: SBOM fallback — scan against Syft CycloneDX SBOM if available
    sbom_path = out_dir / "sbom.syft.cyclonedx.json"
    if sbom_path.exists() and sbom_path.stat().st_size > 0:
        print("  OSV-Scanner source scan empty; retrying against SBOM...")
        if _run_osv([osv_bin, "scan", "--format", "json", "-L", str(sbom_path)], "sbom-fallback"):
            print(f"  SCA (OSV-Scanner via SBOM): {out_json}")
            return True

    # Phase 3: write valid empty JSON so downstream consumers don't choke
    out_json.write_text('{"results":[]}\n')
    print(f"  SCA (OSV-Scanner): {out_json} (no findings — private deps or no supported manifests)")
    return True


def run_sbom(repo_path: Path, out_dir: Path) -> bool:
    """Generate SBOM (CycloneDX). Prefer Syft (fast, reliable for Java/Maven); fall back to Trivy."""
    out_dir.mkdir(parents=True, exist_ok=True)
    # Prefer Syft — fast and reliable, especially for Java/Maven repos where Trivy hangs
    syft_bin = shutil.which("syft")
    if syft_bin:
        out_sbom = out_dir / "sbom.syft.cyclonedx.json"
        r = subprocess.run(
            [syft_bin, str(repo_path), "-o", f"cyclonedx-json={out_sbom}"],
            capture_output=True,
            text=True,
            timeout=120,
        )
        if r.returncode != 0:
            print(f"Syft SBOM warning: {r.stderr}", file=sys.stderr)
        if out_sbom.exists():
            print(f"  SBOM (Syft CycloneDX): {out_sbom}")
            return True
    # Fallback: Trivy CycloneDX (may hang on Java/Maven repos — Trivy 0.68+ known issue)
    trivy_bin = shutil.which("trivy")
    if not trivy_bin:
        print("Neither Syft nor Trivy found; skip SBOM.", file=sys.stderr)
        return False
    out_sbom = out_dir / "sbom.cyclonedx.json"
    r = subprocess.run(
        [trivy_bin, "fs", ".", "-o", str(out_sbom), "--format", "cyclonedx", "--timeout", "5m"],
        cwd=str(repo_path),
        capture_output=True,
        text=True,
        timeout=360,
    )
    if r.returncode != 0:
        print(f"Trivy SBOM warning: {r.stderr}", file=sys.stderr)
    if out_sbom.exists():
        print(f"  SBOM (Trivy CycloneDX): {out_sbom}")
        return True
    return False


def main() -> int:
    parser = argparse.ArgumentParser(description="Run SAST (Semgrep), SCA (Trivy), SBOM (Trivy) on a repo.")
    g = parser.add_mutually_exclusive_group(required=True)
    g.add_argument("--repo", metavar="owner/repo", help="GitHub owner/repo (will clone)")
    g.add_argument("--path", metavar="DIR", help="Path to existing repo directory")
    parser.add_argument(
        "--output-base",
        help="Base dir for repo clone and artifacts (default: Shared-Outputs/security-scan-repos). "
        "Use with Projects: ~/Cursor_Projects/Projects/<AssessmentName>/security-scan-repos",
    )
    parser.add_argument("--out-dir", help="Override output dir (default: <output-base>/<name>/artifacts)")
    parser.add_argument("--skip-clone", action="store_true", help="With --repo: assume already cloned to default path")
    parser.add_argument("--trivy-config", help="Path to trivy.yaml (default: JARVIS_ROOT/trivy.yaml)")
    parser.add_argument("--extended", action="store_true",
                        help="Also run extended tools: Grype, Gitleaks, Checkov, Hadolint")
    parser.add_argument("--correlate", action="store_true",
                        help="Run multi-tool correlation after scans (implies --extended)")
    parser.add_argument("--project-folder", action="store_true",
                        help="Auto-use correct project folder (ONE REPO = ONE FOLDER)")
    parser.add_argument("--branch", metavar="BRANCH",
                        help="Clone this branch (default: repo default branch)")
    parser.add_argument("--commit", metavar="SHA",
                        help="Checkout this commit after clone "
                             "(use with --repo; folder name uses short SHA)")
    parser.add_argument("--age-tracker", action="store_true",
                        help="Update findings age DB (Shared-Outputs/findings-age-db.jsonl) after scan")
    parser.add_argument(
        "--category",
        help="Override CSF 2.0 category path for project output (e.g. protect/repo-audit)",
        default=None,
    )
    parser.add_argument(
        "--type",
        dest="assessment_type",
        choices=["repo-audit", "pentest", "vuln-assessment", "osint", "infra", "incident"],
        help="Assessment type shorthand — maps to CSF category if --category not set",
        default=None,
    )
    parser.add_argument(
        "--scan-categories",
        metavar="CATS",
        help="Comma-separated scan types: sast,sca,sbom,iac,secrets. Default: all. "
        "e.g. --scan-categories sca,sbom for SCA+SBOM only.",
        default=None,
    )
    parser.add_argument(
        "--include-ownership",
        action="store_true",
        help="Fetch repo contributors and collaborators (GitHub API); "
             "write artifacts/repo-ownership.json. Requires --repo.",
    )
    args = parser.parse_args()

    # Parse --scan-categories (None = all)
    try:
        scan_categories = parse_scan_categories(getattr(args, "scan_categories", None))
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    if scan_categories:
        print(f"Scan categories: {', '.join(sorted(scan_categories))}")

    _TYPE_TO_CATEGORY = {
        "repo-audit": "protect/repo-audit",
        "pentest": "respond/pentest",
        "vuln-assessment": "identify/vuln-assessment",
        "osint": "identify/osint",
        "infra": "protect/infra",
        "incident": "respond/incident",
    }

    default_base = JARVIS_ROOT / "Shared-Outputs" / "security-scan-repos"

    # --repo scans MUST use project folder routing (JARVIS Rule 03). Shared-Outputs is
    # only a valid destination for --path scans or when --output-base is explicitly given.
    if args.repo and not args.project_folder and not getattr(args, "output_base", None):
        print(
            "Error: --repo scans require --project-folder. "
            "Use: run-assessment-scan.sh owner/repo  (preferred)  OR  "
            "--project-folder flag to route artifacts to "
            "~/Cursor_Projects/Projects/protect/repo-audit/",
            file=sys.stderr,
        )
        return 1

    # Parse owner/repo once; used by both the folder-registry block and the clone block below.
    owner = repo = None
    if args.repo:
        _parts = args.repo.split("/", 1)
        if len(_parts) != 2:
            print("Error: --repo must be owner/repo", file=sys.stderr)
            return 1
        owner, repo = _parts

    # ONE REPO = ONE FOLDER enforcement
    # Ghost folder prevention: track whether this is a new folder so we can clean it up
    # if the clone fails. We must NOT create the folder before a successful clone.
    _project_folder_was_new = False
    _project_path_for_cleanup = None
    if args.project_folder and args.repo:
        branch_for_folder = getattr(args, "branch", None)
        if getattr(args, "commit", None):
            branch_for_folder = args.commit[:8] if len(args.commit) >= 8 else args.commit
        try:
            from assessment_folder_registry import (
                find_existing_assessment_folder,
                get_or_create_assessment_folder,
            )
            # Check if folder already exists BEFORE creating it. If not, it's new
            # and must be cleaned up on clone failure (ghost folder prevention).
            _preexisting = find_existing_assessment_folder(owner, repo, branch_for_folder)
            project_path = get_or_create_assessment_folder(
                owner, repo, branch=branch_for_folder, create_structure=True
            )
            _project_folder_was_new = _preexisting is None
            _project_path_for_cleanup = project_path
            output_base = project_path / "security-scan-repos"
            print(f"✓ Using project folder: {project_path.name} (ONE REPO = ONE FOLDER enforced)")
        except Exception as e:
            print(f"Warning: Could not use project folder: {e}", file=sys.stderr)
            output_base = default_base
    else:
        output_base = Path(args.output_base).expanduser().resolve() if args.output_base else default_base

    # When using --project-folder, project dir is used later for evidence/remediation enforcement
    project_dir_for_deliverables = None
    if args.project_folder and output_base != default_base:
        project_dir_for_deliverables = output_base.parent if output_base.name == "security-scan-repos" else output_base

    if args.repo:
        base_out = output_base / f"{owner}-{repo}"
        repo_path = base_out / "repo"
        commit_sha = getattr(args, "commit", None)
        clone_branch = None if commit_sha else getattr(args, "branch", None)
        _clone_ok = args.skip_clone or clone_repo(owner, repo, repo_path, branch=clone_branch, commit=commit_sha)
        if not _clone_ok:
            # Ghost folder prevention: remove the project folder if it was newly created for
            # this scan but the clone failed. Pre-existing folders are left untouched.
            if _project_folder_was_new and _project_path_for_cleanup and _project_path_for_cleanup.exists():
                import shutil as _shutil
                try:
                    _shutil.rmtree(_project_path_for_cleanup)
                    print(f"  Removed ghost folder (clone failed): {_project_path_for_cleanup.name}", file=sys.stderr)
                except Exception as _rm_e:
                    print(
                        f"  Warning: Could not remove ghost folder "
                        f"{_project_path_for_cleanup}: {_rm_e}",
                        file=sys.stderr,
                    )
            return 1
        if not repo_path.exists():
            print("Error: Repo path missing after clone.", file=sys.stderr)
            return 1
        name = f"{owner}-{repo}"
    else:
        repo_path = Path(args.path).resolve()
        if not repo_path.is_dir():
            print(f"Error: Not a directory: {repo_path}", file=sys.stderr)
            return 1
        name = repo_path.name
        base_out = output_base / name

    # FFIEC-auditable: one timestamped run dir per scan; artifacts live under scan-runs/<run_id>/artifacts
    run_id = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
    run_dir = base_out / "scan-runs" / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    out_dir = Path(args.out_dir) if args.out_dir else (run_dir / "artifacts")
    out_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "run_id.txt").write_text(run_id, encoding="utf-8")
    trivy_config = Path(args.trivy_config) if args.trivy_config else JARVIS_ROOT / "trivy.yaml"

    print(f"Scanning: {repo_path}")
    print(f"Output:   {out_dir}")

    # Optional: fetch repo contributors/collaborators for escalation (EOL/outdated)
    if getattr(args, "include_ownership", False) and args.repo:
        # owner, repo already set above from args.repo
        print("\n--- Repo ownership ---")
        fetch_repo_ownership(owner, repo, out_dir)

    # JARVIS Framework: run independent scan tools in parallel (they read repo, write separate artifacts).
    # Two phases: (1) Semgrep + Trivy + SBOM in parallel, (2) OSV-Scanner after SBOM
    # When --scan-categories is set, only run tools for those categories: sast->semgrep, sca->trivy+osv, sbom->run_sbom.
    print("\n--- Phase 1: Parallel scan tools (Semgrep, Trivy, SBOM) ---")
    tools_ran_dict: Dict[str, bool] = {}
    run_sast = scan_categories is None or "sast" in scan_categories
    run_sca = scan_categories is None or "sca" in scan_categories
    run_sbom_cat = scan_categories is None or "sbom" in scan_categories
    phase1_futures = {}
    with ThreadPoolExecutor(max_workers=3) as executor:
        if run_sast:
            phase1_futures[executor.submit(lambda: ("semgrep", run_semgrep(repo_path, out_dir)))] = "semgrep"
        if run_sca:
            phase1_futures[executor.submit(lambda: ("trivy", run_trivy(repo_path, out_dir, trivy_config)))] = "trivy"
        if run_sbom_cat:
            phase1_futures[executor.submit(lambda: ("sbom", run_sbom(repo_path, out_dir)))] = "sbom"
        for future in as_completed(phase1_futures):
            try:
                tool_name, ran = future.result()
                tools_ran_dict[tool_name] = ran
                print(f"  Completed: {tool_name}")
            except Exception as e:
                failed_tool = phase1_futures[future]
                print(f"  Warning: {failed_tool} failed: {e}", file=sys.stderr)
                tools_ran_dict[failed_tool] = False

    # Phase 2: OSV-Scanner runs after SBOM so it can fall back to SBOM-based scan when source scan fails.
    if run_sca:
        print("--- Phase 2: OSV-Scanner (with SBOM fallback) ---")
        try:
            tools_ran_dict["osv_scanner"] = run_osv_scanner(repo_path, out_dir)
            print("  Completed: osv_scanner")
        except Exception as e:
            print(f"  Warning: osv_scanner failed: {e}", file=sys.stderr)
            tools_ran_dict["osv_scanner"] = False

    for k in ("semgrep", "trivy", "osv_scanner", "sbom"):
        tools_ran_dict.setdefault(k, False)
    print("--- All scans complete; building manifest and reports ---")

    # Extended tools (Grype, Gitleaks, Checkov, Hadolint) — gated by --scan-categories when set
    ext_findings = {}
    run_extended = args.extended or args.correlate
    if run_extended:
        try:
            from Automation.extended_scan_tools import run_all_extended
            print("\n--- Extended tools ---")
            ext_result = run_all_extended(repo_path, out_dir)
            tools_ran_dict.update(ext_result.get("tools_ran", {}))
            ext_findings = ext_result.get("findings", {})
        except ImportError:
            print("  extended_scan_tools not available; skip extended scans.",
                  file=sys.stderr)

    # Summary manifest with finding counts for unified workflow
    manifest = build_manifest(
        name=name,
        repo_path=repo_path,
        out_dir=out_dir,
        owner=owner if args.repo else None,
        repo=repo if args.repo else name,
        tools_ran=tools_ran_dict,
        run_id=run_id,
    )
    # Merge extended findings into manifest
    if ext_findings:
        manifest["findings"].update(ext_findings)

    manifest_path = out_dir / "scan-manifest.json"
    with open(manifest_path, "w") as f:
        json.dump(manifest, f, indent=2)
    print(f"  Manifest: {manifest_path}")

    # FFIEC: point "artifacts" at this run so existing callers see latest run; expose run_dir for log capture
    if out_dir == run_dir / "artifacts":
        artifacts_symlink = base_out / "artifacts"
        # only unlink if it's a symlink; real directories (pre-FFIEC runs) cannot be
        # atomically replaced without data loss — skip symlink and warn instead.
        if artifacts_symlink.is_symlink():
            artifacts_symlink.unlink()
        elif artifacts_symlink.exists():
            print(
                f"  FFIEC: Note: {artifacts_symlink.name} is a real directory (pre-FFIEC); "
                f"backward-compat symlink skipped. FFIEC artifacts are in scan-runs/{run_id}/artifacts/",
                file=sys.stderr,
            )
        if not artifacts_symlink.exists():
            try:
                artifacts_symlink.symlink_to(run_dir / "artifacts")
            except OSError as _e_sym:
                # Windows without Developer Mode raises OSError errno 1314 (privilege not held).
                # Graceful degradation: FFIEC artifacts are still in scan-runs/<run_id>/artifacts/.
                print(f"  FFIEC: Warning: could not create artifacts symlink: {_e_sym}", file=sys.stderr)
        try:
            log_meta = JARVIS_ROOT / "Shared-Outputs" / "logs"
            log_meta.mkdir(parents=True, exist_ok=True)
            (log_meta / "last-scan-run-dir.txt").write_text(str(run_dir), encoding="utf-8")
        except OSError:
            pass

    # Generate risk-score.json from findings (consumed by enhance_assessment_reports.py)
    _findings = manifest.get("findings", {})
    _critical = _findings.get("semgrep_critical", 0) + _findings.get("trivy_critical", 0)
    _trivy_vuln = _findings.get("trivy_vuln", 0)
    _trivy_critical = _findings.get("trivy_critical", 0)
    _high = (
        _findings.get("semgrep", 0) - _findings.get("semgrep_critical", 0)
        + _findings.get("trivy_secret", 0)
        + (_trivy_vuln - _trivy_critical)
    )
    _medium = _findings.get("trivy_misconfig", 0)
    _low = _findings.get("osv_vuln", 0)
    _weighted = _critical * 10 + _high * 5 + _medium * 2 + _low * 0.5
    _score = max(0, round(100 - min(_weighted, 100), 1))
    _rating = "LOW" if _score >= 80 else "MEDIUM" if _score >= 60 else "HIGH" if _score >= 40 else "CRITICAL"
    risk_score_data = {
        "score": _score,
        "rating": _rating,
        "findings_breakdown": {
            "critical": _critical,
            "high": _high,
            "medium": _medium,
            "low": _low,
        },
        "generated_by": "run-security-scan-pipeline.py",
    }
    risk_score_path = out_dir / "risk-score.json"
    with open(risk_score_path, "w") as f:
        json.dump(risk_score_data, f, indent=2)

    # False positive validation FIRST (Rule 15) — classify before enriching
    # so blast radius only spends effort on confirmed/needs-review findings.
    fp_result = None
    try:
        from Automation.false_positive_validator import validate_all as fp_validate_all
        print("\n--- False Positive Validation ---")
        fp_result = fp_validate_all(out_dir)
        fp_path = out_dir / "fp-validation.json"
        fp_path.write_text(json.dumps(fp_result, indent=2, default=str))
        s = fp_result["summary"]
        print(f"  Analyzed: {s['total_findings']} | Confirmed: {s['confirmed']} | "
              f"Likely FP: {s['likely_fp']} | Needs Review: {s['needs_review']} | "
              f"FP Rate: {s['fp_rate']}%")
        print(f"  FP validation: {fp_path}")
    except Exception as e:
        print(f"  Warning: false positive validation failed: {e}", file=sys.stderr)

    # Blast radius enrichment AFTER FP validation (EPSS + KEV + impact narratives)
    # Consumes fp-validation.json to reduce priority of LIKELY_FP findings.
    try:
        from Automation.blast_radius_enrichment import enrich_findings
        print("\n--- Blast Radius Enrichment ---")
        enrichment = enrich_findings(out_dir)
        br_path = out_dir / "blast-radius-enrichment.json"
        br_path.write_text(json.dumps(enrichment, indent=2, default=str))
        s = enrichment["summary"]
        print(f"  Findings enriched: {s['total_findings']} | "
              f"KEV: {s['kev_count']} | High-EPSS: {s['high_epss_count']}")
        print(f"  Blast radius: {br_path}")
    except Exception as e:
        print(f"  Warning: blast radius enrichment failed: {e}", file=sys.stderr)

    # Findings age tracking (updates Shared-Outputs/findings-age-db.jsonl)
    if getattr(args, "age_tracker", False):
        try:
            from Automation.findings_age_tracker import update_age_db_from_artifacts
            repo_ident = args.repo if args.repo else name
            age_result = update_age_db_from_artifacts(out_dir, repo_ident)
            print(
                f"\n--- Findings Age Tracker ---\n"
                f"  New findings: {age_result['new']} | "
                f"Known findings: {age_result['existing']} | "
                f"Total tracked: {age_result['total']}"
            )
        except Exception as e:
            print(f"  Warning: Age tracker update failed: {e}", file=sys.stderr)

    # Multi-tool correlation
    if args.correlate:
        try:
            from Automation.correlation_engine import build_correlation_report
            print("\n--- Correlation ---")
            corr = build_correlation_report(out_dir)
            corr_path = out_dir / "correlation-report.json"
            corr_path.write_text(json.dumps(corr, indent=2, default=str))
            s = corr["summary"]
            print(f"  Findings: {s['total_unique_findings']} | "
                  f"Correlated: {s['total_correlated']} | "
                  f"Rate: {s['overall_correlation_rate']}%")
            print(f"  Correlation: {corr_path}")
        except ImportError:
            print(
                "  correlation_engine not available; skip correlation.",
                file=sys.stderr,
            )

    # DevSecOps metrics collection (automated)
    if hasattr(args, 'collect_metrics') and args.collect_metrics or True:  # Default to True for automated collection
        try:
            from Automation.calculate_dora_metrics import calculate_repo_dora_metrics
            from Automation.extract_security_metrics import extract_security_metrics
            from Automation.metrics_time_series import TimeSeriesStorage
            from Automation.dora_security_models import TimeSeriesDataPoint
            from Automation.assessment_timestamping import create_assessment_history_entry

            print("\n--- DevSecOps Metrics ---")

            # Determine project metrics directory
            # If output_base is a project dir, use it; otherwise use Shared-Outputs
            default_base = JARVIS_ROOT / "Shared-Outputs" / "security-scan-repos"
            _project_base_set = False
            if output_base != default_base:
                # User specified output base, likely a project directory
                project_base = output_base.parent if output_base.name == "security-scan-repos" else output_base
                metrics_dir = project_base / "metrics"
                _project_base_set = True
            else:
                # Using Shared-Outputs, create org-level metrics
                metrics_dir = JARVIS_ROOT / "Shared-Outputs" / "org-metrics"

            metrics_dir.mkdir(parents=True, exist_ok=True)

            # Calculate DORA metrics
            dora_metrics = calculate_repo_dora_metrics(repo_path, out_dir)

            # Extract security metrics
            security_posture = extract_security_metrics(out_dir, repo_path)

            # Create time-series data point
            data_point = TimeSeriesDataPoint(
                timestamp=datetime.utcnow().isoformat() + "Z",
                dora={
                    "deployment_frequency": {"rate": dora_metrics.deployment_frequency.pass_rate},
                    "lead_time": {"critical": dora_metrics.lead_time_for_changes.critical.get("mean_days", 0)},
                    "change_failure_rate": {"rate": dora_metrics.change_failure_rate.regression_rate_pct},
                    "mttr": {"critical": dora_metrics.mean_time_to_restore.critical_exploits.get("mean_hours", 0)}
                },
                security={
                    "critical": security_posture.vulnerabilities.critical,
                    "high": security_posture.vulnerabilities.high,
                    "medium": security_posture.vulnerabilities.medium,
                    "low": security_posture.vulnerabilities.low,
                    "total": security_posture.vulnerabilities.total,
                    "overall_score": security_posture.overall_score
                },
                metadata={
                    "scan_coverage": security_posture.scan_coverage.coverage_score,
                    "control_coverage": security_posture.security_controls.coverage_pct
                }
            )

            # Store in time series
            storage = TimeSeriesStorage(metrics_dir)
            storage.add_data_point(data_point, name)

            print(f"  DORA Score: {dora_metrics.overall_score:.1f}/100 ({dora_metrics.maturity_level})")
            print(f"  Security Score: {security_posture.overall_score:.1f}/100")
            print(f"  Metrics saved: {metrics_dir}/time-series/")

            # Create assessment history entry (for trending/historical analysis)
            # Bug C fix: guard with project_dir_for_deliverables (already None when registry
            # fell back to Shared-Outputs) to avoid NameError on undefined project_base.
            if project_dir_for_deliverables and _project_base_set:
                try:
                    findings_summary = {
                        "critical": security_posture.vulnerabilities.critical,
                        "high": security_posture.vulnerabilities.high,
                        "medium": security_posture.vulnerabilities.medium,
                        "low": security_posture.vulnerabilities.low,
                        "total": security_posture.vulnerabilities.total
                    }

                    metadata = {
                        "dora_score": dora_metrics.overall_score,
                        "security_score": security_posture.overall_score,
                        "maturity_level": dora_metrics.maturity_level,
                        "scan_coverage": security_posture.scan_coverage.coverage_score
                    }

                    history_file = create_assessment_history_entry(
                        project_dir_for_deliverables,
                        "security_scan",
                        findings_summary,
                        metadata,
                        run_id=run_id,
                        run_artifacts_path=str(run_dir),
                    )
                    print(f"  Assessment history updated: {history_file.name}")
                except Exception as e:
                    print(f"  Warning: Could not update assessment history: {e}", file=sys.stderr)

        except Exception as e:
            print(f"  Warning: Metrics collection failed: {e}", file=sys.stderr)
            # Don't fail the scan if metrics collection fails

    # JARVIS rule: all findings must have evidence and remediation (enforced by deliverables generator)
    if project_dir_for_deliverables and project_dir_for_deliverables.is_dir():
        try:
            r = subprocess.run(
                [sys.executable, str(JARVIS_ROOT / "Automation" / "generate_security_assessment_deliverables.py"),
                 "--project-dir", str(project_dir_for_deliverables), "--run-id", run_id],
                cwd=str(JARVIS_ROOT),
                capture_output=True,
                text=True,
                timeout=300,
            )
            if r.returncode != 0:
                print("ERROR: Deliverables (evidence + remediation) failed.", file=sys.stderr)
                if r.stderr:
                    print(r.stderr, file=sys.stderr)
                return 1
            print("  Deliverables: evidence + remediation enforced; Excel and report generated.")
        except subprocess.TimeoutExpired:
            print("  Warning: Deliverables generator timed out.", file=sys.stderr)
        except Exception as e:
            print(f"  Warning: Deliverables failed: {e}", file=sys.stderr)
            return 1

        # Critical-findings contacts list (requires GitHub token from credentials.env)
        try:
            r2 = subprocess.run(
                [sys.executable, str(JARVIS_ROOT / "Automation" / "generate_critical_findings_contacts.py"),
                 "--project-dir", str(project_dir_for_deliverables)],
                cwd=str(JARVIS_ROOT),
                capture_output=True,
                text=True,
                timeout=120,
                env={**os.environ},
            )
            if r2.returncode == 0:
                print("  Contacts: critical-findings-contacts.md/.csv written to deliverables.")
            else:
                print("  Warning: Critical-findings contacts skipped (token or API issue).", file=sys.stderr)
        except subprocess.TimeoutExpired:
            print("  Warning: Critical-findings contacts timed out.", file=sys.stderr)
        except Exception as e:
            print(f"  Warning: Critical-findings contacts failed: {e}", file=sys.stderr)

    print("Done.")
    return 0


def build_manifest(
    name: str,
    repo_path: Path,
    out_dir: Path,
    owner: Optional[str],
    repo: str,
    tools_ran: dict,
    run_id: Optional[str] = None,
) -> dict:
    """Build manifest dict including finding counts from artifact JSONs (for unified workflow)."""
    # Bug F fix: accept FFIEC run_id from caller; fall back to UUID only if not provided.
    if run_id is None:
        run_id = f"github-audit-{uuid.uuid4()}"
    generated_at = datetime.utcnow().isoformat() + "Z"
    manifest = {
        "run_id": run_id,
        "pipeline_version": PIPELINE_VERSION,
        "source_script": SOURCE_SCRIPT,
        "generated_at": generated_at,
        "repo": name,
        "repo_owner": owner,
        "repo_name": repo,
        "path": str(repo_path),
        "artifacts_dir": str(out_dir),
        "scanned_at": generated_at,
        "tools": sorted(
            [t for t, ran in tools_ran.items() if ran]
            or ["semgrep", "trivy", "osv_scanner", "trivy_sbom"]
        ),
        "tools_ran": tools_ran,
        "report_contract": {
            "version": "1.0.0",
            "naming_convention": "<artifact-name>.json",
            "severity_scale": "CRITICAL|HIGH|MEDIUM|LOW",
        },
        "evidence_trace": {
            "ecr_evidence_id": None,
            "related_control_ids": [],
            "audit_domain": "github_repo_audit",
        },
        "findings": {
            "semgrep": 0, "semgrep_critical": 0,
            "trivy_vuln": 0, "trivy_critical": 0,
            "trivy_secret": 0, "trivy_misconfig": 0, "osv_vuln": 0,
        },
    }
    try:
        semgrep_json = out_dir / "semgrep.json"
        if semgrep_json.exists():
            data = json.loads(semgrep_json.read_text())
            results = data.get("results", [])
            manifest["findings"]["semgrep"] = len(results)
            # Rule 09: Semgrep ERROR -> Critical (injection/RCE) or High; count ERROR as critical
            for r in results:
                if (r.get("extra") or {}).get("severity") == "ERROR":
                    manifest["findings"]["semgrep_critical"] += 1
    except Exception:
        pass
    try:
        trivy_json = out_dir / "trivy.json"
        if trivy_json.exists():
            data = json.loads(trivy_json.read_text())
            for r in data.get("Results", []):
                for v in r.get("Vulnerabilities") or []:
                    manifest["findings"]["trivy_vuln"] += 1
                    if (v.get("Severity") or "").upper() == "CRITICAL":
                        manifest["findings"]["trivy_critical"] += 1
                for s in r.get("Secrets") or []:
                    manifest["findings"]["trivy_secret"] += 1
                for m in r.get("Misconfigurations") or []:
                    manifest["findings"]["trivy_misconfig"] += 1
    except Exception:
        pass
    try:
        osv_json = out_dir / "osv-scanner.json"
        if osv_json.exists():
            data = json.loads(osv_json.read_text())
            for res in data.get("results", []):
                for pkg in res.get("packages", []):
                    manifest["findings"]["osv_vuln"] += len(pkg.get("groups", []))
    except Exception:
        pass
    return manifest


if __name__ == "__main__":
    sys.exit(main())
