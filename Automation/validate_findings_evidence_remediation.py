#!/usr/bin/env python3
"""
JARVIS: Validate that every security finding has evidence and remediation.

Enforces the rule that all findings (Semgrep, Trivy, OSV-Scanner, Grype) must have:
  - Evidence: traceable proof (path:line for SAST; VulnID/URL or pkg@version for SCA)
  - Remediation: fix guidance (non-empty)

Use in CI, pipeline, or before generating deliverables. Exits 0 if all pass, 1 if any violation.

Usage:
  python3 Automation/validate_findings_evidence_remediation.py --project-dir ~/Cursor_Projects/Projects/My-Assessment
  python3 Automation/validate_findings_evidence_remediation.py --artifacts-base Shared-Outputs/security-scan-repos
  # From pipeline after scan:
  python3 Automation/validate_findings_evidence_remediation.py --project-dir "$PROJECT_DIR" && python3 Automation/generate_security_assessment_deliverables.py --project-dir "$PROJECT_DIR"
"""

import argparse
import sys
from pathlib import Path

JARVIS_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(JARVIS_ROOT))

from Automation.generate_security_assessment_deliverables import (
    discover_artifact_dirs,
    load_artifacts_from_dir,
    validate_findings_evidence_remediation,
)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate that every finding has evidence and remediation (JARVIS rule)."
    )
    parser.add_argument("--project-dir", type=str, help="Project directory containing security-scan-repos/")
    parser.add_argument("--artifacts-base", type=str, help="Base path for artifacts (e.g. Shared-Outputs/security-scan-repos)")
    parser.add_argument("--json", action="store_true", help="Output violations as one JSON object to stdout (for CI)")
    args = parser.parse_args()

    if args.project_dir:
        project_dir = Path(args.project_dir).expanduser().resolve()
        artifacts_dirs = discover_artifact_dirs(project_dir)
    elif args.artifacts_base:
        base = Path(args.artifacts_base).expanduser().resolve()
        if not base.is_dir():
            print(f"Error: not a directory: {base}", file=sys.stderr)
            return 1
        artifacts_dirs = [(d / "artifacts", d.name) for d in base.iterdir() if d.is_dir() and (d / "artifacts").is_dir()]
    else:
        print("Error: provide --project-dir or --artifacts-base", file=sys.stderr)
        return 1

    if not artifacts_dirs:
        print("No artifact directories found.", file=sys.stderr)
        return 0  # No findings to validate

    per_repo = []
    for art_path, name in artifacts_dirs:
        per_repo.append(load_artifacts_from_dir(art_path, name))

    passed, violations = validate_findings_evidence_remediation(per_repo)

    if passed:
        if not args.json:
            print("OK: All findings have evidence and remediation.")
        return 0

    if args.json:
        import json
        out = {"passed": False, "violation_count": len(violations), "violations": violations}
        print(json.dumps(out, indent=2))
    else:
        print("ERROR: JARVIS rule — every finding must have evidence and remediation.", file=sys.stderr)
        for v in violations:
            parts = [v["tool"], v["finding_id"], v["repo"]]
            if v.get("missing_evidence"):
                parts.append("missing_evidence")
            if v.get("missing_remediation"):
                parts.append("missing_remediation")
            print(f"  - {' | '.join(parts)}", file=sys.stderr)
        print(f"Total violations: {len(violations)}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
