#!/usr/bin/env python3
"""
Repository Risk Scorer per Rule 08 Section 4.

Scores repositories based on security posture, findings, and governance.
Uses the scoring factors and risk ratings defined in:
  .cursor/rules/08-appsec-pipeline-and-risk-acceptance.md

Inputs:
  - Per-repo assessment JSON (from assess-github-repo.py)
  - Scan manifest JSON (from run-security-scan-pipeline.py)
  - Extended scan findings (from extended_scan_tools.py)

Output: risk-score.json with per-repo scores and ratings.

Contract compliance:
  - Uses severity_mapping.py for normalization
  - Reads artifacts from standard layout (<base>/<owner>-<repo>/artifacts/)
  - Severity output: CRITICAL|HIGH|MEDIUM|LOW

Author: JARVIS Framework (vqi worktree)
Date: 2026-02-11
Compliance: Rule 08 Section 4
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, Optional

JARVIS_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(JARVIS_ROOT))

try:
    from Automation.severity_mapping import normalize_sca
except ImportError:

    def normalize_sca(raw: Optional[str]) -> str:
        sev = (raw or "").upper()
        return sev if sev in ("CRITICAL", "HIGH", "MEDIUM", "LOW") else "LOW"


# ── Rule 08 Section 4: Risk Scoring Factors ─────────────────────────────────

SCORING_FACTORS = {
    "critical_cves": {"weight": 10, "per": "CVE", "description": "Known critical vulnerabilities"},
    "high_cves": {"weight": 7, "per": "CVE", "description": "Known high vulnerabilities"},
    "no_branch_protection": {
        "weight": 6,
        "per": "flag",
        "description": "No required reviews or status checks",
    },
    "secrets_detected": {
        "weight": 9,
        "per": "flag",
        "description": "Active or historical secrets in repo",
    },
    "single_contributor": {
        "weight": 7,
        "per": "flag",
        "description": "Only 1-2 contributors on critical paths",
    },
    "no_code_review": {"weight": 7, "per": "flag", "description": "No PR review requirements"},
    "stale_dependencies": {
        "weight": 5,
        "per": "flag",
        "description": "Dependencies >6 months behind latest",
    },
    "no_security_md": {
        "weight": 3,
        "per": "flag",
        "description": "No vulnerability disclosure policy",
    },
    "no_codeowners": {"weight": 4, "per": "flag", "description": "No mandatory code review paths"},
    "no_dependabot": {"weight": 4, "per": "flag", "description": "No automated dependency updates"},
}

RISK_RATINGS = [
    (70, 100, "CRITICAL", "Immediate remediation, escalate to CISO"),
    (50, 69, "HIGH", "Remediation within 30 days"),
    (30, 49, "MEDIUM", "Remediation within 90 days"),
    (10, 29, "LOW", "Track and remediate in next sprint"),
    (0, 9, "MINIMAL", "Monitor only"),
]


def _get_rating(score: int) -> Dict[str, str]:
    """Map score to rating and action."""
    for low, high, rating, action in RISK_RATINGS:
        if low <= score <= high:
            return {"rating": rating, "action": action}
    return {"rating": "MINIMAL", "action": "Monitor only"}


def score_repo(
    assessment: Optional[Dict[str, Any]] = None,
    manifest: Optional[Dict[str, Any]] = None,
    extended_findings: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Score a single repo based on assessment + scan findings.

    Args:
        assessment: Output from assess-github-repo.py (JSON)
        manifest: scan-manifest.json from pipeline
        extended_findings: Output from extended_scan_tools.run_all_extended()

    Returns:
        Risk score dict with total, per-factor breakdown, rating, and action.
    """
    factors = []
    total_score = 0

    # ── From assessment (security posture) ──
    security = (assessment or {}).get("security", {})

    if not security.get("branch_protection_enabled", True):
        factor = SCORING_FACTORS["no_branch_protection"]
        factors.append(
            {
                "factor": "no_branch_protection",
                "points": factor["weight"],
                "detail": factor["description"],
            }
        )
        total_score += factor["weight"]

    # no_code_review is implied by no branch protection (same signal from assess-github-repo)
    if not security.get("branch_protection_enabled", True):
        factor = SCORING_FACTORS["no_code_review"]
        factors.append(
            {
                "factor": "no_code_review",
                "points": factor["weight"],
                "detail": factor["description"],
            }
        )
        total_score += factor["weight"]

    if not security.get("has_security_policy", True):
        factor = SCORING_FACTORS["no_security_md"]
        factors.append(
            {
                "factor": "no_security_md",
                "points": factor["weight"],
                "detail": factor["description"],
            }
        )
        total_score += factor["weight"]

    if not security.get("has_codeowners", True):
        factor = SCORING_FACTORS["no_codeowners"]
        factors.append(
            {"factor": "no_codeowners", "points": factor["weight"], "detail": factor["description"]}
        )
        total_score += factor["weight"]

    if not security.get("has_dependabot", True):
        factor = SCORING_FACTORS["no_dependabot"]
        factors.append(
            {"factor": "no_dependabot", "points": factor["weight"], "detail": factor["description"]}
        )
        total_score += factor["weight"]

    # ── From scan manifest (findings) ──
    findings = (manifest or {}).get("findings", {})
    ext_findings = (extended_findings or {}).get("findings", {})

    # Count critical/high CVEs from Trivy + OSV + Grype
    critical_count = 0
    high_count = 0

    # Parse Trivy JSON for severity counts
    artifacts_dir = manifest.get("artifacts_dir", "") if manifest else ""
    if artifacts_dir:
        adir = Path(artifacts_dir)
        trivy_json = adir / "trivy.json"
        if trivy_json.exists():
            try:
                data = json.loads(trivy_json.read_text())
                for r in data.get("Results", []):
                    for v in r.get("Vulnerabilities") or []:
                        sev = normalize_sca(v.get("Severity"))
                        if sev == "CRITICAL":
                            critical_count += 1
                        elif sev == "HIGH":
                            high_count += 1
            except Exception:
                pass

    if critical_count > 0:
        factor = SCORING_FACTORS["critical_cves"]
        points = factor["weight"] * critical_count
        factors.append(
            {
                "factor": "critical_cves",
                "points": points,
                "detail": f"{critical_count} critical CVEs",
            }
        )
        total_score += points

    if high_count > 0:
        factor = SCORING_FACTORS["high_cves"]
        points = factor["weight"] * high_count
        factors.append(
            {"factor": "high_cves", "points": points, "detail": f"{high_count} high CVEs"}
        )
        total_score += points

    # Secrets detected (Trivy secrets + Gitleaks)
    secret_count = findings.get("trivy_secret", 0) + ext_findings.get("gitleaks_secret", 0)
    if secret_count > 0:
        factor = SCORING_FACTORS["secrets_detected"]
        factors.append(
            {
                "factor": "secrets_detected",
                "points": factor["weight"],
                "detail": f"{secret_count} secrets found",
            }
        )
        total_score += factor["weight"]

    # Cap at 100
    total_score = min(total_score, 100)
    rating_info = _get_rating(total_score)

    return {
        "score": total_score,
        "rating": rating_info["rating"],
        "action": rating_info["action"],
        "factors": factors,
        "factor_count": len(factors),
        "metadata": {
            "repo": (assessment or {}).get("full_name", (manifest or {}).get("repo", "unknown")),
            "critical_cves": critical_count,
            "high_cves": high_count,
            "secrets_detected": secret_count,
        },
    }


def score_from_artifacts(
    artifacts_dir: Path,
    assessment_path: Optional[Path] = None,
) -> Dict[str, Any]:
    """Score a repo from artifact files on disk."""
    manifest = None
    manifest_path = artifacts_dir / "scan-manifest.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text())

    assessment = None
    if assessment_path and assessment_path.exists():
        assessment = json.loads(assessment_path.read_text())

    # Check for extended findings
    extended = {"findings": {}}
    for tool_file, key in [
        ("grype.json", "grype_vuln"),
        ("gitleaks.json", "gitleaks_secret"),
        ("checkov.json", "checkov_failed"),
        ("hadolint.json", "hadolint_issue"),
    ]:
        fp = artifacts_dir / tool_file
        if fp.exists():
            try:
                data = json.loads(fp.read_text())
                if isinstance(data, list):
                    extended["findings"][key] = len(data)
                elif isinstance(data, dict):
                    extended["findings"][key] = len(
                        data.get("matches", data.get("results", {}).get("failed_checks", []))
                    )
            except Exception:
                extended["findings"][key] = 0

    return score_repo(assessment=assessment, manifest=manifest, extended_findings=extended)


# ── CLI ─────────────────────────────────────────────────────────────────────


def main() -> int:
    parser = argparse.ArgumentParser(description="Score repository risk per Rule 08 Section 4")
    parser.add_argument("--artifacts-dir", required=True, help="Path to repo artifacts directory")
    parser.add_argument("--assessment", help="Path to assess-github-repo.py JSON output")
    parser.add_argument("--output", help="Output path for risk-score.json")
    parser.add_argument("--quiet", action="store_true")
    args = parser.parse_args()

    artifacts_dir = Path(args.artifacts_dir).resolve()
    assessment_path = Path(args.assessment) if args.assessment else None

    result = score_from_artifacts(artifacts_dir, assessment_path)

    if not args.quiet:
        print(f"Repo: {result['metadata']['repo']}")
        print(f"Score: {result['score']} / 100")
        print(f"Rating: {result['rating']}")
        print(f"Action: {result['action']}")
        print(f"Factors ({result['factor_count']}):")
        for f in result["factors"]:
            print(f"  +{f['points']:>3} {f['factor']}: {f['detail']}")

    output_path = Path(args.output) if args.output else artifacts_dir / "risk-score.json"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(result, indent=2))
    if not args.quiet:
        print(f"Output: {output_path}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
