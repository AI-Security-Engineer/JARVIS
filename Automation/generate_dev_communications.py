#!/usr/bin/env python3
"""
JARVIS Framework — Dev Team Communication Generator
Generates standardized security communications to developer teams,
aligned to OWASP ASVS, MASVS, PCI DSS, OWASP Top 10, NIST CSF 2.0, and FFIEC.

Outputs to: {project_dir}/deliverables/Communications-to-DEV-team-{type}-{date}.md

Usage:
  python3 Automation/generate_dev_communications.py \\
      --project-dir ~/Cursor_Projects/Projects/DFH-{repo}-Security-Assessment \\
      --type credential-rotation \\
      --findings gitleaks.json \\
      --severity CRITICAL

Communication types:
  credential-rotation   Hardcoded secrets / exposed credentials (Tier A or Tier B)
  fix-validation        Fix validation results (pass/fail/branch-check)
  security-finding      General security finding escalation
  general               Informational update to dev team
"""

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

JARVIS = Path("/home/tgg/Cursor_Projects/JARVIS")
TODAY = datetime.now(timezone.utc).strftime("%Y-%m-%d")

# GRC Framework Reference Map by finding type
GRC_REFS = {
    "credential-rotation": {
        "OWASP Top 10 (2021)":   "A02 — Cryptographic Failures; A07 — Identification and Authentication Failures",
        "OWASP ASVS 4.0":        "V2.1 (Password Security), V2.10 (Service Authentication), V6.2 (Algorithms), V14.2 (Dependency Management)",
        "PCI DSS 4.0":           "Req 3.5 (Protect stored account data), Req 6.2 (Bespoke software security), Req 8.3 (Strong authentication), Req 8.6 (System/app accounts managed by policies)",
        "NIST CSF 2.0":          "PR.DS-01 (Data at rest protected), PR.DS-10 (Data in use protected), PR.AA-02 (Identities proofed), RS.MA-02 (Incident escalation)",
        "FFIEC":                 "Information Security Booklet: Authentication, Identity & Access Mgmt; Cybersecurity Assessment Tool (CAT): Cyber Risk Mgmt Domain D3",
    },
    "fix-validation": {
        "OWASP Top 10 (2021)":   "A06 — Vulnerable and Outdated Components; varies by finding type",
        "OWASP ASVS 4.0":        "V14.2 (Dependency Management), V14.3 (Unintended Security Disclosure)",
        "PCI DSS 4.0":           "Req 6.3 (Security vulnerabilities identified and addressed), Req 6.3.3 (All software protected from known vulnerabilities)",
        "NIST CSF 2.0":          "ID.RA-01 (Vulnerabilities identified), RS.MA-01 (Incident response executed), RC.RP-01 (Restoration plans executed)",
        "FFIEC":                 "Information Security Booklet: Vulnerability Management; Development & Acquisition Booklet: Secure SDLC",
    },
    "security-finding": {
        "OWASP Top 10 (2021)":   "A03 — Injection; A05 — Security Misconfiguration; A06 — Vulnerable Components",
        "OWASP ASVS 4.0":        "V5.1 (Input Validation), V12.1 (File Upload), V14.4 (HTTP Security Headers)",
        "OWASP MASVS":           "MASVS-CODE-4 (Injection), MASVS-RESILIENCE-2 (Security controls)",
        "PCI DSS 4.0":           "Req 6.2 (Bespoke software security), Req 6.4 (Public-facing web applications protected)",
        "NIST CSF 2.0":          "ID.RA-01 (Vulnerabilities identified), PR.PS-01 (Config management), DE.CM-01 (Networks monitored)",
        "FFIEC":                 "Information Security Booklet: Risk Assessment; Development & Acquisition Booklet",
    },
    "general": {
        "OWASP ASVS 4.0":        "General security baseline",
        "NIST CSF 2.0":          "GV.OC (Organizational Context)",
        "FFIEC":                 "Information Security Booklet",
    },
}

SEVERITY_SLAS = {
    "CRITICAL": "24 hours",
    "HIGH":     "7 days",
    "MEDIUM":   "30 days",
    "LOW":      "90 days",
}

TIER_HEADERS = {
    "A": "🔴 TIER A — IMMEDIATE ACTION REQUIRED (within 24 hours)",
    "B": "🟡 TIER B — URGENT ACTION REQUIRED (within 7 days)",
    "C": "🟠 TIER C — REMEDIATION REQUIRED (within 30 days)",
}


def generate_credential_rotation(project_dir: Path, findings_file: Path | None,
                                 severity: str, tier: str, notes: str) -> str:
    repo_name = project_dir.name.replace("-Security-Assessment", "").replace("DFH-", "")
    refs = GRC_REFS["credential-rotation"]
    sla = SEVERITY_SLAS.get(severity.upper(), "7 days")
    tier_header = TIER_HEADERS.get(tier.upper(), TIER_HEADERS["A"])

    # Try to load findings for specific file locations
    finding_details = ""
    if findings_file and findings_file.exists():
        try:
            data = json.loads(findings_file.read_text())
            items = data if isinstance(data, list) else data.get("findings", [])
            for item in items[:10]:
                path = item.get("File", item.get("file", "unknown"))
                rule = item.get("RuleID", item.get("ruleId", item.get("Description", "unknown")))
                finding_details += f"  - `{path}` — {rule}\n"
        except Exception:
            pass

    if not finding_details:
        finding_details = "  _(Run `python3 Automation/jarvis-tool-bootstrap.py --regen` to refresh artifact paths)_\n"

    return f"""# Security Communication — Credential Exposure Escalation
## {repo_name}

**Date:** {TODAY}
**From:** JARVIS Security Framework (SIGIL — R-01 GRC-Advisor)
**To:** Development Team — {repo_name}
**Severity:** {severity.upper()}
**SLA:** Remediation required within **{sla}**
**Classification:** CONFIDENTIAL — For Developer Action Only

---

## {tier_header}

---

## Finding Summary

Hardcoded credentials have been detected in the `{repo_name}` repository during the JARVIS AppSec Baseline Scan (2026-02-22). One or more secrets have been **verified as live** by TruffleHog entropy analysis.

**Credential type(s) detected:**
{finding_details}
{notes}

---

## Why This Is Critical

Exposed credentials in source code represent one of the most exploitable vulnerabilities in modern application security. Unlike code vulnerabilities that require complex exploit chains, a stolen API key or private key can be used **immediately** by any actor with repository access — including:

- Automated secret-scanning bots that crawl GitHub continuously
- Compromised developer accounts or CI/CD systems
- Insider threats with repository clone access

Once a credential is committed to git, it persists in commit history even after deletion from the working tree. **Deleting the file is not sufficient — the credential must be rotated.**

---

## Required Actions

### Step 1 — Rotate/Revoke the Credential (within {sla})
1. Identify the service that issued the credential (GCP IAM, GitHub, OAuth provider, etc.)
2. Revoke or rotate the credential in that service's admin console immediately
3. Issue a new credential and store it in the approved secrets management system (GCP Secret Manager, HashiCorp Vault, or Kubernetes Secrets with SOPS encryption)
4. Confirm the old credential is no longer valid (test revocation)

### Step 2 — Remove from Codebase + History
1. Remove the hardcoded credential from the file(s) listed above
2. Replace with a reference to the secrets manager: e.g., `${'{'}SECRET_NAME{'}'}`
3. Run `git filter-branch` or `git-filter-repo` to purge the credential from commit history
4. Force-push the cleaned history to the remote (coordinate with team leads)

### Step 3 — Prevent Recurrence
1. Add a pre-commit hook using `gitleaks` or `detect-secrets` to block future credential commits
2. Validate that `.gitignore` excludes all local credential files (`application-local.properties`, `.env`, `values-local.yaml`)
3. Add a branch protection rule requiring secret-scanning checks to pass before merge

### Step 4 — Notify JARVIS Security Team
Once rotation is confirmed, reply to this communication with:
- Date/time of credential revocation
- New secret reference location (e.g., `gcp://secret-manager/project/secret-name`)
- Git history purge confirmation (PR number or commit SHA)

---

## Compliance Obligations

Unresolved credential exposure creates direct compliance risk across:

| Framework | Relevant Control | Risk if Unresolved |
|-----------|-----------------|-------------------|
| {list(refs.items())[0][0]} | {list(refs.items())[0][1]} | Encryption key compromise |
| {list(refs.items())[1][0]} | {list(refs.items())[1][1]} | Authentication bypass |
| {list(refs.items())[2][0]} | {list(refs.items())[2][1]} | PCI audit finding — potential RoC failure |
| {list(refs.items())[3][0]} | {list(refs.items())[3][1]} | NIST control gap |
| {list(refs.items())[4][0]} | {list(refs.items())[4][1]} | FFIEC examination risk |

**PCI DSS 4.0 Req 8.6.1** specifically requires that system/application accounts and authentication factors are managed by policies that include immediate revocation when no longer required or when compromise is suspected.

**FFIEC Information Security Booklet** (2016, updated 2020) requires financial institutions to maintain controls ensuring credentials are not stored in plaintext and are immediately rotated upon suspected compromise.

---

## Evidence Reference

| Artifact | Path |
|----------|------|
| Gitleaks scan | `security-scan-repos/*/artifacts/gitleaks.json` |
| TruffleHog verification | `security-scan-repos/*/artifacts/trufflehog.json` |
| COMPREHENSIVE assessment | `reports/COMPREHENSIVE-SECURITY-ASSESSMENT-*.md` |
| JARVIS audit log | `~/.claude/MEMORY/execution/tier2-ops.jsonl` |

---

## Escalation Timeline

| Time | Action |
|------|--------|
| T+0 (now) | This communication delivered to dev team |
| T+{sla} | Credential rotation confirmed or escalated to Engineering Lead |
| T+48h (if no response) | Escalated to CISO / Security Director |
| T+72h (if unresolved) | Escalated to Compliance Officer — FFIEC/PCI breach notification assessment |

---

_Generated by JARVIS Framework — GRC-Advisor (R-01, Team Beta)_
_Assessment date: 2026-02-22 | Report standard: JARVIS Rule 12 + Rule 06_
_Frameworks: OWASP ASVS 4.0 · PCI DSS 4.0 · NIST CSF 2.0 · FFIEC IS Booklet · OWASP Top 10 (2021)_
"""


def generate_fix_validation(project_dir: Path, verdict: str, notes: str) -> str:
    repo_name = project_dir.name.replace("-Security-Assessment", "").replace("DFH-", "")
    refs = GRC_REFS["fix-validation"]

    return f"""# Security Communication — Fix Validation Result
## {repo_name}

**Date:** {TODAY}
**From:** JARVIS Security Framework (SIGIL — R-03 RepoAuditor)
**To:** Development Team — {repo_name}
**Re:** Fix Validation — Post-Remediation Rescan Results

---

## Validation Verdict: {verdict}

---

## Scan Comparison Summary

{notes}

---

## Compliance Context

Timely remediation validation is required by:

| Framework | Relevant Control |
|-----------|-----------------|
| {list(refs.items())[0][0]} | {list(refs.items())[0][1]} |
| {list(refs.items())[1][0]} | {list(refs.items())[1][1]} |
| {list(refs.items())[2][0]} | {list(refs.items())[2][1]} |
| {list(refs.items())[3][0]} | {list(refs.items())[3][1]} |
| {list(refs.items())[4][0]} | {list(refs.items())[4][1]} |

**NIST CSF 2.0 RS.MA-01** requires that incident response plans are executed according to documented procedures, including evidence of remediation verification.

**PCI DSS 4.0 Req 6.3.3** requires that all software is protected from known vulnerabilities by installing applicable security patches/updates, with critical patches installed within one month of release.

---

## Evidence Reference

| Artifact | Path |
|----------|------|
| Baseline scan | `security-scan-repos/*/artifacts/` (2026-02-22 batch) |
| Rescan artifacts | `security-scan-repos/*/artifacts/` (2026-02-22 fix-validation) |
| Delta report | `~/.claude/JARVIS/logs/delta-{repo_name}-20260222.md` |
| COMPREHENSIVE assessment | `reports/COMPREHENSIVE-SECURITY-ASSESSMENT-*.md` |

---

_Generated by JARVIS Framework — RepoAuditor (R-03, Team Alpha)_
_Frameworks: OWASP ASVS 4.0 · PCI DSS 4.0 · NIST CSF 2.0 · FFIEC IS Booklet · OWASP Top 10 (2021)_
"""


def parse_args():
    p = argparse.ArgumentParser(description="JARVIS Dev Team Communication Generator")
    p.add_argument("--project-dir", required=True, type=Path)
    p.add_argument("--type", required=True,
                   choices=["credential-rotation", "fix-validation", "security-finding", "general"])
    p.add_argument("--severity", default="HIGH", choices=["CRITICAL", "HIGH", "MEDIUM", "LOW"])
    p.add_argument("--tier", default="A", choices=["A", "B", "C"],
                   help="Escalation tier (A=immediate, B=urgent, C=30-day)")
    p.add_argument("--findings", type=Path, help="Path to findings JSON artifact")
    p.add_argument("--verdict", default="", help="Fix validation verdict string")
    p.add_argument("--notes", default="", help="Additional context to embed in the communication")
    p.add_argument("--dry-run", action="store_true", help="Print to stdout instead of writing file")
    return p.parse_args()


def main():
    args = parse_args()
    project_dir = args.project_dir.expanduser().resolve()

    if not project_dir.exists():
        print(f"ERROR: project dir not found: {project_dir}", file=sys.stderr)
        sys.exit(1)

    deliverables_dir = project_dir / "deliverables"
    deliverables_dir.mkdir(parents=True, exist_ok=True)

    filename = f"Communications-to-DEV-team-{args.type}-{TODAY}.md"
    out_path = deliverables_dir / filename

    if args.type == "credential-rotation":
        content = generate_credential_rotation(
            project_dir, args.findings,
            args.severity, args.tier, args.notes
        )
    elif args.type == "fix-validation":
        content = generate_fix_validation(project_dir, args.verdict, args.notes)
    else:
        content = f"# Security Communication — {args.type}\n\n{args.notes}\n"

    if args.dry_run:
        print(content)
    else:
        out_path.write_text(content)
        print(f"Written: {out_path}")


if __name__ == "__main__":
    main()
