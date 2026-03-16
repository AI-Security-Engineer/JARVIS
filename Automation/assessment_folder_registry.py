#!/usr/bin/env python3
"""
JARVIS Framework - Assessment Folder Registry (ONE REPO = ONE FOLDER Enforcement)

This module enforces the JARVIS Framework rule: "ONE REPO = ONE FOLDER"

It ensures that:
1. Each GitHub repository has exactly ONE security assessment folder
2. Existing folders are always reused (never duplicated)
3. Folder lookups handle various naming conventions (DFH-*, DBK-*, etc.)
4. New folders are only created when no existing folder is found

Usage:
    from assessment_folder_registry import get_or_create_assessment_folder

    # Automatically finds existing folder or creates new one
    project_path = get_or_create_assessment_folder("dfh-digital-insight", "dbk-cbs2")
"""

import os
import re
from pathlib import Path
from typing import Optional, Tuple

# Default projects directory (outside JARVIS workspace per framework rules)
PROJECTS_DIR = Path(os.environ.get('JARVIS_PROJECTS_DIR', Path.home() / 'Cursor_Projects' / 'Projects'))
# GitHub repo assessments live under protect/repo-audit (NIST CSF PR.PS)
REPO_AUDIT_DIR = PROJECTS_DIR / 'protect' / 'repo-audit'


BRANCH_MAX_LENGTH = 50
BRANCH_SAFE_RE = re.compile(r"[a-zA-Z0-9_.-]+")


def sanitize_branch(branch: str) -> str:
    """
    Sanitize branch name for use in folder names.
    Replaces / with _ (to show subsidiary structure); keeps - as-is.
    Allows only [a-zA-Z0-9_.-]; truncates to BRANCH_MAX_LENGTH.
    """
    if not branch or not branch.strip():
        return ""
    s = branch.strip().replace("/", "_")
    # Keep only filesystem-safe chars
    parts = BRANCH_SAFE_RE.findall(s)
    s = "".join(parts) or s[:BRANCH_MAX_LENGTH]
    return s[:BRANCH_MAX_LENGTH] if len(s) > BRANCH_MAX_LENGTH else s


def normalize_repo_name(repo_name: str) -> str:
    """
    Normalize repository name for comparison.

    Examples:
        dbk-cbs2 -> dbk-cbs2
        DBK-CBS2 -> dbk-cbs2
        dbk_cbs2 -> dbk-cbs2
    """
    return repo_name.lower().replace('_', '-')


def find_existing_assessment_folder(
    owner: str,
    repo: str,
    branch: Optional[str] = None,
    projects_dir: Optional[Path] = None,
) -> Optional[Path]:
    """
    Search for existing security assessment folder matching this repository (and branch when specified).

    When branch is specified, looks for exact folder name from generate_assessment_folder_name.
    When branch is None, matches by normalized repo name (case-insensitive, flexible).

    Handles various naming conventions:
    - DFH-{repo}-Security-Assessment
    - DFH-{repo}-{sanitized_branch}-Security-Assessment
    - DBK-{repo}-Security-Assessment
    - {owner}-{repo}-Security-Assessment

    Args:
        owner: GitHub repository owner (e.g., 'dfh-digital-insight')
        repo: GitHub repository name (e.g., 'dbk-cbs2')
        branch: Optional branch name; when set, match exact branch-named folder
        projects_dir: Projects directory path

    Returns:
        Path to existing folder, or None if not found
    """
    if projects_dir is None:
        projects_dir = REPO_AUDIT_DIR
    if not projects_dir.exists():
        return None

    if branch:
        # Exact match: folder name must equal generated name for this (owner, repo, branch)
        expected_name = generate_assessment_folder_name(owner, repo, branch)
        exact_path = projects_dir / expected_name
        if exact_path.is_dir():
            return exact_path
        return None

    # No branch: match exact no-branch folder name (case-insensitive) so we don't reuse a branch-named folder
    expected_no_branch = generate_assessment_folder_name(owner, repo, None)
    exact_path = projects_dir / expected_no_branch
    if exact_path.is_dir():
        return exact_path
    # Fallback: flexible match by normalized repo name (legacy folders)
    normalized_repo = normalize_repo_name(repo)
    all_assessment_folders = list(projects_dir.glob("*Security-Assessment*"))
    matches = []
    for folder in all_assessment_folders:
        folder_name_lower = folder.name.lower()
        if normalized_repo not in folder_name_lower:
            continue
        # Exclude branch-suffixed: no extra segment before -Security-Assessment
        base = re.sub(r"-?security-assessment.*$", "", folder_name_lower, flags=re.IGNORECASE)
        suffix_after_repo = base.split(normalized_repo, 1)[-1].lstrip("-")
        if suffix_after_repo:
            continue
        matches.append(folder)
    if not matches:
        return None
    if len(matches) > 1:
        print(f"⚠️  WARNING: Found {len(matches)} assessment folders for {owner}/{repo}:")
        for match in matches:
            print(f"    - {match.name}")
        matches.sort(key=lambda p: p.stat().st_mtime, reverse=True)
        print(f"    → Using most recent: {matches[0].name}")
    return matches[0]


def _base_folder_prefix(owner: str, repo: str) -> str:
    """Return the prefix (DFH-repo, DBK-repo, or Owner-repo) without -Security-Assessment."""
    if repo.startswith(('dbk-', 'dx-', 'dfh-')):
        if 'dfh' in owner.lower() or 'digital' in owner.lower():
            return f"DFH-{repo}"
        elif repo.startswith('dbk-'):
            return f"DBK-{repo}"
    owner_prefix = owner.split('-')[0].upper() if '-' in owner else owner.capitalize()
    return f"{owner_prefix}-{repo}"


def generate_assessment_folder_name(owner: str, repo: str, branch: Optional[str] = None) -> str:
    """
    Generate standardized assessment folder name.

    Convention:
    - No branch: DFH-{repo}-Security-Assessment (or DBK- / Owner-)
    - With branch: DFH-{repo}-{sanitized_branch}-Security-Assessment (/ in branch -> _)

    Examples:
        dfh-digital-insight/dbk-cbs2 -> DFH-dbk-cbs2-Security-Assessment
        dfh-digital-insight/digital-banking, epoxy-master-merge-6.7.1 -> DFH-digital-banking-epoxy-master-merge-6.7.1-Security-Assessment
        dfh-digital-insight/dbk-ts-pipeline..., release/1.1.11.1 -> ...-release_1.1.11.1-Security-Assessment
    """
    base = _base_folder_prefix(owner, repo)
    if branch and (s := sanitize_branch(branch)):
        return f"{base}-{s}-Security-Assessment"
    return f"{base}-Security-Assessment"


def get_or_create_assessment_folder(
    owner: str,
    repo: str,
    branch: Optional[str] = None,
    projects_dir: Optional[Path] = None,
    create_structure: bool = False,
    verbose: bool = True,
) -> Path:
    """
    Get existing assessment folder or create new one (ONE REPO = ONE FOLDER enforcement).

    This is the main entry point for the "ONE REPO = ONE FOLDER" rule enforcement.
    When branch is specified, folder name includes sanitized branch (e.g. ...-release_1.1.11.1-Security-Assessment).

    Args:
        owner: GitHub repository owner
        repo: GitHub repository name
        branch: Optional branch name; when set, folder name includes sanitized branch
        projects_dir: Projects directory path
        create_structure: If True, create 9-folder structure automatically
        verbose: Print status messages

    Returns:
        Path to assessment folder (existing or newly created)
    """
    if projects_dir is None:
        projects_dir = REPO_AUDIT_DIR
    # Step 1: Search for existing folder
    existing = find_existing_assessment_folder(owner, repo, branch, projects_dir)

    if existing:
        if verbose:
            print(f"✓ Found existing assessment folder: {existing.name}")
            print("  (enforcing ONE REPO = ONE FOLDER rule)")
        return existing

    # Step 2: Generate new folder name
    projects_dir.mkdir(parents=True, exist_ok=True)
    folder_name = generate_assessment_folder_name(owner, repo, branch)
    new_folder = projects_dir / folder_name

    if verbose:
        print(f"✓ Creating new assessment folder: {folder_name}")
        print(f"  (no existing folder found for {owner}/{repo})")

    # Step 3: Create folder
    new_folder.mkdir(parents=True, exist_ok=True)

    # Step 4: Create 9-folder structure if requested
    if create_structure:
        from create_security_assessment_project import create_security_assessment_structure
        create_security_assessment_structure(new_folder, verbose=verbose)

    return new_folder


def validate_one_repo_one_folder(projects_dir: Optional[Path] = None) -> Tuple[bool, list]:
    """
    Validate that all repositories follow the ONE REPO = ONE FOLDER rule.

    Returns:
        (is_valid, violations) where violations is a list of (repo, folders) tuples
    """
    if projects_dir is None:
        projects_dir = REPO_AUDIT_DIR
    if not projects_dir.exists():
        return True, []
    # Find all security assessment folders
    assessment_folders = list(projects_dir.glob("*Security-Assessment*"))

    # Group by normalized repo name
    repo_to_folders = {}
    for folder in assessment_folders:
        # Extract repo name from folder name
        # Handle: DFH-dbk-cbs2-Security-Assessment -> dbk-cbs2
        #         DBK-cbs2-Security-Assessment -> cbs2
        name = folder.name
        # Remove Security-Assessment suffix
        name = re.sub(r'-?Security-Assessment.*$', '', name, flags=re.IGNORECASE)
        # Remove org prefix (DFH-, DBK-, etc.)
        name = re.sub(r'^[A-Z]+-', '', name)

        normalized = normalize_repo_name(name)
        if normalized not in repo_to_folders:
            repo_to_folders[normalized] = []
        repo_to_folders[normalized].append(folder)

    # Find violations (repos with multiple folders)
    violations = []
    for repo, folders in repo_to_folders.items():
        if len(folders) > 1:
            violations.append((repo, folders))

    is_valid = len(violations) == 0
    return is_valid, violations


# NIST CSF 2.0 heuristic classifier
_CSF_HEURISTICS = [
    (["pentest", "penetration", "red-team", "redteam"], "respond/pentest"),
    (["incident", "investigation", "breach"], "respond/incident"),
    (["osint", "recon", "email-intelligence"], "identify/osint"),
    (["vuln-assessment", "jira-security", "appsec-open"], "identify/vuln-assessment"),
    (["threat-model"], "identify/threat-model"),
    (["asset-mgmt", "redundant"], "identify/asset-mgmt"),
    (["repo-audit", "security-assessment", "security-review", "dfh-", "dbk-", "ncr-", "lodo", "monevo", "talkdesk", "fiid", "posh", "sie-step", "pr-461"], "protect/repo-audit"),
    (["iam", "entra", "identity", "access-mgmt"], "protect/iam"),
    (["training", "neovim", "byobu-multi"], "protect/training"),
    (["infra", "proxmox", "cloud-compute", "maxa", "maxebpf", "dynatrace"], "protect/infra"),
    (["appsec", "contrast-capability", "contrast-security", "github-repo-security-tool"], "protect/appsec"),
    (["govern/risk", "project-7510", "cursor-audit", "cursor-remediation", "polaris-onboarding"], "govern/risk"),
    (["compliance/nist", "nist-csf"], "govern/compliance/nist"),
    (["compliance/ffiec", "ffiec", "quarterly-pen"], "govern/compliance/ffiec"),
    (["policy", "sdlc-policy", "wisp"], "govern/policy"),
    (["ai-rmf", "ai-model-review"], "govern/ai-rmf"),
    (["research/tools", "snyk-pov", "microsoft-security-copilot", "falcon-mcp"], "research/tools"),
    (["slm-performance", "ai-note", "ai-micro", "three-pillars", "money-movement", "d3-cursor", "terafina", "maxebpf"], "research/emerging-tech"),
    (["di-quality", "jarvis-framework-assessment"], "research/applications"),
    (["monitor", "kali-vm-dast"], "detect/monitoring"),
    (["test-compliance", "test-e2e", "test-project"], "tooling/tests"),
    (["jarvis", "mcp-server", "mcp-integration", "multi-agent", "agent", "chatbot", "gpu-chatbot", "unified-chatbot"], "tooling"),
    (["taxes", "compass", "outlook-email", "scholarship"], "personal"),
]


def classify_project(project_name: str) -> str:
    """Classify a project folder name into a NIST CSF 2.0 category path.

    Uses heuristic keyword matching against the project name (case-insensitive).
    Falls back to 'research/applications' for unknown projects.

    Args:
        project_name: The folder name of the project (not a full path).

    Returns:
        A CSF category path string, e.g. 'protect/repo-audit'.
    """
    name_lower = project_name.lower()
    for keywords, category in _CSF_HEURISTICS:
        if any(kw in name_lower for kw in keywords):
            return category
    return "research/applications"


def _typed_base_path(category: str, projects_root: str = None) -> "Path":
    """Return the absolute Path for a given CSF category under the projects root.

    Args:
        category: CSF category string, e.g. 'protect/repo-audit'.
        projects_root: Override the default projects root. Defaults to
            ~/Cursor_Projects/Projects/.

    Returns:
        A pathlib.Path for the category directory (created if it does not exist).
    """
    from pathlib import Path
    root = Path(projects_root) if projects_root else Path.home() / "Cursor_Projects" / "Projects"
    target = root / category
    target.mkdir(parents=True, exist_ok=True)
    return target


if __name__ == "__main__":
    import sys

    # CLI usage for manual validation
    if len(sys.argv) > 1 and sys.argv[1] == "--validate":
        print("Validating ONE REPO = ONE FOLDER rule...")
        is_valid, violations = validate_one_repo_one_folder()

        if is_valid:
            print("✅ All repositories follow ONE REPO = ONE FOLDER rule")
            sys.exit(0)
        else:
            print(f"❌ Found {len(violations)} violations:")
            for repo, folders in violations:
                print(f"\n  Repository: {repo}")
                print(f"  Folders ({len(folders)}):")
                for folder in folders:
                    print(f"    - {folder.name}")
            sys.exit(1)

    # Example usage
    if len(sys.argv) < 3:
        print("Usage:")
        print("  python3 assessment_folder_registry.py <owner> <repo> [branch]")
        print("  python3 assessment_folder_registry.py --validate")
        print("\nExample:")
        print("  python3 assessment_folder_registry.py dfh-digital-insight dbk-cbs2")
        print("  python3 assessment_folder_registry.py dfh-digital-insight digital-banking epoxy-master-merge-6.7.1")
        sys.exit(1)

    owner = sys.argv[1]
    repo = sys.argv[2]

    branch_arg = sys.argv[3] if len(sys.argv) > 3 else None
    folder = get_or_create_assessment_folder(owner, repo, branch=branch_arg, create_structure=True)
    print(f"\n✓ Assessment folder: {folder}")
