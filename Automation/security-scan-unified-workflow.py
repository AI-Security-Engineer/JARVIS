#!/usr/bin/env python3
"""
JARVIS: Unified security scan workflow — daisychain multiple OSS tools across one or more repos.

Uses GitHub Enterprise Admin token (jarvis-credentials/credentials.env) to clone repos,
then runs Semgrep (SAST), Trivy (SCA), OSV-Scanner (SCA cross-check), Trivy (SBOM) per repo
and aggregates results into one unified report. Use --deliverables to also generate M365
Excel + comprehensive DOCX with cross-tool correlation (Trivy, OSV-Scanner, Grype).

Usage:
  source Automation/load-credentials.sh
  python3 Automation/security-scan-unified-workflow.py \
    --project-name DFH-Payment-Repos-Security-Assessment \
    --repo dfh-digital-insight/dbk-mm-payment-processor \
    --repo dfh-digital-insight/dbk-mm-instant-payments
  python3 Automation/security-scan-unified-workflow.py --project-name My-Assessment --repos-file repos.txt

Repos file: one owner/repo per line; # comments and blank lines ignored.
Example: Automation/security-scan-repos.example.txt

Outputs (JARVIS: assessments as Projects under ~/Cursor_Projects/Projects/):
  With --project-name P: ~/Cursor_Projects/Projects/P/
    README.md              — assessment overview
    unified-report.json    — aggregated manifests and finding counts
    unified-report.md      — human-readable summary
    security-scan-repos/   — per-repo clones and artifacts (Semgrep, Trivy, OSV-Scanner, SBOM)
    deliverables/         — (if --deliverables) Excel + comprehensive DOCX with tool correlation
  Without --project-name: Shared-Outputs/security-scan-unified/<timestamp>/ (legacy)

References: Documentation/SAST-DAST-IAST-SCA-SBOM-BARE-MINIMUM-PLAN.md
            Automation/run-security-scan-pipeline.py
"""

import argparse
import json
import os
import subprocess
import sys
import uuid
from pathlib import Path
from datetime import datetime
from typing import List, Optional

JARVIS_ROOT = Path(__file__).resolve().parent.parent
# Ensure JARVIS_ROOT is on sys.path so `from Automation.X import Y` works
if str(JARVIS_ROOT) not in sys.path:
    sys.path.insert(0, str(JARVIS_ROOT))
PIPELINE_SCRIPT = JARVIS_ROOT / "Automation" / "run-security-scan-pipeline.py"
SHARED_OUT = JARVIS_ROOT / "Shared-Outputs" / "security-scan-repos"
UNIFIED_OUT = JARVIS_ROOT / "Shared-Outputs" / "security-scan-unified"
PROJECTS_ROOT = Path.home() / "Cursor_Projects" / "Projects"
WORKFLOW_VERSION = "1.1.0"
SOURCE_SCRIPT = "Automation/security-scan-unified-workflow.py"


def get_github_token() -> Optional[str]:
    return (
        os.environ.get("GITHUB_ENTERPRISE_ADMIN_TOKEN")
        or os.environ.get("GITHUB_WORK_TOKEN")
        or os.environ.get("GITHUB_TOKEN")
    )


def load_repos_from_file(path: Path) -> List[str]:
    """One owner/repo per line; strip comments and blanks."""
    lines = path.read_text().strip().splitlines()
    repos = []
    for line in lines:
        line = line.split("#")[0].strip()
        if not line:
            continue
        if "/" in line:
            repos.append(line)
        else:
            print(f"Warning: skip invalid line (expected owner/repo): {line}", file=sys.stderr)
    return repos


def run_pipeline_for_repo(
    repo_spec: str,
    trivy_config: Optional[Path] = None,
    skip_clone: bool = False,
    output_base: Optional[Path] = None,
) -> Optional[dict]:
    """Run run-security-scan-pipeline.py for one repo; return manifest dict if success."""
    cmd = [sys.executable, str(PIPELINE_SCRIPT), "--repo", repo_spec]
    if skip_clone:
        cmd.append("--skip-clone")
    if trivy_config:
        cmd.extend(["--trivy-config", str(trivy_config)])
    if output_base is not None:
        cmd.extend(["--output-base", str(output_base)])
    try:
        r = subprocess.run(cmd, cwd=str(JARVIS_ROOT), capture_output=False, text=True, timeout=1800)
    except subprocess.TimeoutExpired:
        print(f"  Pipeline timed out (1800s) for {repo_spec}; collecting partial results", file=sys.stderr)
    else:
        if r.returncode != 0:
            print(
                f"  Pipeline returned non-zero ({r.returncode}) for {repo_spec}; collecting partial results",
                file=sys.stderr,
            )
    # Read manifest written by pipeline
    parts = repo_spec.split("/", 1)
    if len(parts) != 2:
        return None
    owner, repo = parts
    name = f"{owner}-{repo}"
    base = output_base if output_base is not None else SHARED_OUT
    manifest_path = base / name / "artifacts" / "scan-manifest.json"
    if not manifest_path.exists():
        return {"repo": name, "repo_spec": repo_spec, "error": "manifest not found"}
    try:
        manifest = json.loads(manifest_path.read_text())
        manifest["repo_spec"] = repo_spec
        return manifest
    except Exception as e:
        return {"repo": name, "repo_spec": repo_spec, "error": str(e)}


def aggregate_manifests(manifests: List[dict]) -> dict:
    """Build unified report from per-repo manifests."""
    total_semgrep = sum(m.get("findings", {}).get("semgrep", 0) for m in manifests if "findings" in m)
    total_trivy_vuln = sum(m.get("findings", {}).get("trivy_vuln", 0) for m in manifests if "findings" in m)
    total_trivy_secret = sum(m.get("findings", {}).get("trivy_secret", 0) for m in manifests if "findings" in m)
    total_trivy_misconfig = sum(m.get("findings", {}).get("trivy_misconfig", 0) for m in manifests if "findings" in m)
    total_osv_vuln = sum(m.get("findings", {}).get("osv_vuln", 0) for m in manifests if "findings" in m)
    generated_at = datetime.utcnow().isoformat() + "Z"
    return {
        "run_id": f"github-audit-unified-{uuid.uuid4()}",
        "pipeline_version": WORKFLOW_VERSION,
        "source_script": SOURCE_SCRIPT,
        "workflow": "security-scan-unified",
        "repos_scanned": len(manifests),
        "repos": manifests,
        "totals": {
            "semgrep_findings": total_semgrep,
            "trivy_vulnerabilities": total_trivy_vuln,
            "trivy_secrets": total_trivy_secret,
            "trivy_misconfigurations": total_trivy_misconfig,
            "osv_vulnerabilities": total_osv_vuln,
        },
        "generated_at": generated_at,
        "report_contract": {
            "version": "1.0.0",
            "severity_scale": "CRITICAL|HIGH|MEDIUM|LOW",
            "required_metadata": ["run_id", "generated_at", "pipeline_version", "source_script"],
        },
        "evidence_trace": {
            "ecr_evidence_id": None,
            "related_control_ids": [],
            "audit_domain": "github_repo_audit",
        },
    }


def write_project_readme(project_dir: Path, project_name: str, repos: List[str], generated_at: str) -> None:
    """Write README.md for the assessment project."""
    readme = project_dir / "README.md"
    lines = [
        f"# {project_name}",
        "",
        "Security assessment (SAST, SCA, SBOM) via JARVIS unified workflow.",
        "",
        f"**Generated:** {generated_at}",
        "",
        "## Repos scanned",
        "",
    ]
    for r in repos:
        lines.append(f"- {r}")
    lines.extend(
        [
            "",
            "## Contents",
            "",
            "- `unified-report.json` — aggregated findings (machine-readable)",
            "- `unified-report.md` — summary report",
            "- `security-scan-repos/` — per-repo clones and artifacts "
            "(Semgrep, Trivy, OSV-Scanner, SBOM)",
            "- `deliverables/` — (optional) M365 Excel + DOCX; "
            "use `--deliverables` flag or run deliverables script separately",
            "",
        ]
    )
    readme.write_text("\n".join(lines))


def write_unified_report(report: dict, out_dir: Path) -> None:
    """Write unified-report.json and unified-report.md."""
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / "unified-report.json"
    with open(json_path, "w") as f:
        json.dump(report, f, indent=2)
    md_path = out_dir / "unified-report.md"
    lines = [
        "# Unified Security Scan Report",
        "",
        f"**Generated:** {report.get('generated_at', '')}",
        f"**Repos scanned:** {report.get('repos_scanned', 0)}",
        "",
        "## Totals",
        "",
        "| Tool | Count |",
        "|------|-------|",
        f"| Semgrep (SAST) findings | {report.get('totals', {}).get('semgrep_findings', 0)} |",
        f"| Trivy vulnerabilities | {report.get('totals', {}).get('trivy_vulnerabilities', 0)} |",
        f"| Trivy secrets | {report.get('totals', {}).get('trivy_secrets', 0)} |",
        f"| Trivy misconfigurations | {report.get('totals', {}).get('trivy_misconfigurations', 0)} |",
        f"| OSV-Scanner vulnerabilities | {report.get('totals', {}).get('osv_vulnerabilities', 0)} |",
        "",
        "## Per-repo",
        "",
    ]
    for m in report.get("repos", []):
        spec = m.get("repo_spec") or m.get("repo", "")
        findings = m.get("findings", {})
        err = m.get("error")
        if err:
            lines.append(f"- **{spec}**: error — {err}")
        else:
            lines.append(f"- **{spec}**")
            lines.append(f"  - SAST (Semgrep): {findings.get('semgrep', 0)}")
            tv = findings.get("trivy_vuln", 0)
            ts = findings.get("trivy_secret", 0)
            tm = findings.get("trivy_misconfig", 0)
            lines.append(
                f"  - Trivy vuln: {tv}, secret: {ts}, misconfig: {tm}"
            )
            lines.append(f"  - OSV-Scanner vuln: {findings.get('osv_vuln', 0)}")
            lines.append(f"  - Artifacts: `{m.get('artifacts_dir', '')}`")
        lines.append("")
    md_path.write_text("\n".join(lines))
    print(f"Unified report: {json_path}")
    print(f"Summary:        {md_path}")


def main() -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Unified security scan workflow: clone repos with "
            "GitHub token, run SAST/SCA/SBOM, aggregate report."
        ),
    )
    parser.add_argument(
        "--repo", action="append", metavar="owner/repo",
        help="Repo to scan (repeat for multiple)",
    )
    parser.add_argument(
        "--repos-file", metavar="FILE",
        help="File with one owner/repo per line",
    )
    parser.add_argument(
        "--project-name", metavar="NAME",
        help=(
            "Assessment project name; outputs go to "
            "~/Cursor_Projects/Projects/<NAME>/"
        ),
    )
    parser.add_argument(
        "--trivy-config",
        help="Path to trivy.yaml (default: JARVIS_ROOT/trivy.yaml)",
    )
    parser.add_argument(
        "--skip-clone", action="store_true",
        help="Assume repos already cloned (re-run pipeline only)",
    )
    parser.add_argument(
        "--out-dir",
        help=(
            "Override output dir (default: project dir if "
            "--project-name, else Shared-Outputs/.../<timestamp>)"
        ),
    )
    parser.add_argument(
        "--deliverables", action="store_true",
        help=(
            "Generate M365 deliverables (Excel + DOCX) with "
            "tool correlation after scans complete"
        ),
    )
    parser.add_argument(
        "--extended", action="store_true", help="Run extended tools (Grype, Gitleaks, Checkov, Hadolint) per repo"
    )
    parser.add_argument(
        "--correlate", action="store_true", help="Run multi-tool correlation per repo (implies --extended)"
    )
    parser.add_argument("--risk-score", action="store_true", help="Generate per-repo risk scores after scans")
    args = parser.parse_args()

    repos = list(args.repo) if args.repo else []
    if args.repos_file:
        path = Path(args.repos_file)
        if not path.is_absolute():
            path = JARVIS_ROOT / path
        if not path.exists():
            print(f"Error: repos file not found: {path}", file=sys.stderr)
            return 1
        repos.extend(load_repos_from_file(path))
    if not repos:
        print("Error: specify --repo owner/repo (repeat) and/or --repos-file FILE", file=sys.stderr)
        return 1

    token = get_github_token()
    if not token and not args.skip_clone:
        print(
            "Error: Set GITHUB_ENTERPRISE_ADMIN_TOKEN or GITHUB_WORK_TOKEN (source Automation/load-credentials.sh)",
            file=sys.stderr,
        )
        return 1

    trivy_config = Path(args.trivy_config) if args.trivy_config else JARVIS_ROOT / "trivy.yaml"
    project_dir = None
    output_base = None
    if args.project_name:
        project_dir = PROJECTS_ROOT / args.project_name.strip()
        project_dir.mkdir(parents=True, exist_ok=True)
        output_base = project_dir / "security-scan-repos"
        out_dir = project_dir
    elif args.out_dir:
        out_dir = Path(args.out_dir).expanduser().resolve()
    else:
        ts = datetime.utcnow().strftime("%Y%m%d-%H%M%S")
        out_dir = UNIFIED_OUT / ts

    print(f"Unified workflow: {len(repos)} repo(s)")
    if project_dir:
        print(f"Project (assessment): {project_dir}")
    print(f"Token: {'set' if token else 'not set (--skip-clone only)'}")
    print()

    # Import optional extended modules
    ext_scan = None
    corr_engine = None
    risk_scorer = None
    do_extended = args.extended or args.correlate
    if do_extended:
        try:
            from Automation.extended_scan_tools import run_all_extended

            ext_scan = run_all_extended
        except ImportError:
            print("  extended_scan_tools not available; skip extended scans.", file=sys.stderr)
    if args.correlate:
        try:
            from Automation.correlation_engine import build_correlation_report

            corr_engine = build_correlation_report
        except ImportError:
            print("  correlation_engine not available; skip correlation.", file=sys.stderr)
    if args.risk_score:
        try:
            from Automation.repo_risk_scorer import score_from_artifacts

            risk_scorer = score_from_artifacts
        except ImportError:
            print("  repo_risk_scorer not available; skip risk scoring.", file=sys.stderr)

    manifests = []
    for i, repo_spec in enumerate(repos, 1):
        print(f"[{i}/{len(repos)}] {repo_spec}")
        m = run_pipeline_for_repo(
            repo_spec,
            trivy_config=trivy_config,
            skip_clone=args.skip_clone,
            output_base=output_base,
        )
        if m:
            # Post-pipeline extended scans per repo
            artifacts_dir = m.get("artifacts_dir")
            repo_path = m.get("path")
            if artifacts_dir and repo_path and ext_scan:
                try:
                    print(f"  Extended scan: {repo_spec}")
                    ext_result = ext_scan(Path(repo_path), Path(artifacts_dir))
                    m.setdefault("tools_ran", {}).update(ext_result.get("tools_ran", {}))
                    m.setdefault("findings", {}).update(ext_result.get("findings", {}))
                except Exception as e:
                    print(f"  Extended scan error: {e}", file=sys.stderr)
            if artifacts_dir and corr_engine:
                try:
                    corr = corr_engine(Path(artifacts_dir))
                    corr_path = Path(artifacts_dir) / "correlation-report.json"
                    corr_path.write_text(json.dumps(corr, indent=2, default=str))
                    s = corr["summary"]
                    print(
                        f"  Correlation: {s['total_correlated']}/{s['total_unique_findings']} "
                        f"({s['overall_correlation_rate']}%)"
                    )
                    m["correlation_summary"] = s
                except Exception as e:
                    print(f"  Correlation error: {e}", file=sys.stderr)
            if artifacts_dir and risk_scorer:
                try:
                    risk = risk_scorer(Path(artifacts_dir))
                    risk_path = Path(artifacts_dir) / "risk-score.json"
                    risk_path.write_text(json.dumps(risk, indent=2))
                    print(f"  Risk: {risk['score']}/100 ({risk['rating']})")
                    m["risk_score"] = {"score": risk["score"], "rating": risk["rating"]}
                except Exception as e:
                    print(f"  Risk scoring error: {e}", file=sys.stderr)
            manifests.append(m)
        else:
            manifests.append({"repo_spec": repo_spec, "error": "pipeline failed"})
        print()

    report = aggregate_manifests(manifests)
    write_unified_report(report, out_dir)
    if project_dir and args.project_name:
        write_project_readme(
            project_dir,
            args.project_name,
            repos,
            report.get("generated_at", ""),
        )
        print(f"Project README: {project_dir / 'README.md'}")
        if getattr(args, "deliverables", False):
            try:
                deliverables_script = JARVIS_ROOT / "Automation" / "generate_security_assessment_deliverables.py"
                if deliverables_script.exists():
                    subprocess.run(
                        [
                            sys.executable,
                            str(deliverables_script),
                            "--project-dir",
                            str(project_dir),
                            "--project-name",
                            args.project_name,
                            "--output-dir",
                            str(project_dir / "deliverables"),
                        ],
                        cwd=str(JARVIS_ROOT),
                        check=False,
                    )
            except Exception as e:
                print(f"Deliverables generation skipped: {e}", file=sys.stderr)
    print("Done.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
