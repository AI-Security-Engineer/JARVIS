#!/usr/bin/env python3
"""
Candescent GitHub Download Controls — Audit Tracker

Single command to answer: what's done, what's blocked, what's next.
Reuses JARVIS infrastructure — no copies, direct imports.

Tier 2 operation (all writes auto-logged to ~/.claude/MEMORY/execution/tier2-ops.jsonl).

Usage:
  python3 Automation/candescent_github_controls_tracker.py --init
  python3 Automation/candescent_github_controls_tracker.py --dashboard
  python3 Automation/candescent_github_controls_tracker.py --next
  python3 Automation/candescent_github_controls_tracker.py --gap-ages
  python3 Automation/candescent_github_controls_tracker.py --complete T0-2
  python3 Automation/candescent_github_controls_tracker.py --register-evidence CR-004 \\
      --evidence-file reports/cr-004-verification-20260223.txt --verified-by R-03
  python3 Automation/candescent_github_controls_tracker.py --generate-risk-register
  python3 Automation/candescent_github_controls_tracker.py --generate-ra FORK-POLICY \\
      --output docs/risk-acceptances/

Author: SIGIL (R-00) — JARVIS Framework
Date: 2026-02-23
Compliance: NIST CSF 2.0 GV.RM-03, GV.RM-06
"""

import argparse
import json
import sys
import hashlib
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

JARVIS_ROOT = Path(__file__).resolve().parent.parent
PROJECT_ROOT = Path.home() / "Cursor_Projects/Projects/govern/policy/Candescent-GitHub-Download-Controls"
STATE_FILE = PROJECT_ROOT / "data" / "audit-state.json"
GAP_AGE_DB = PROJECT_ROOT / "data" / "gap-age-db.jsonl"
TIER2_LOG = Path.home() / ".claude/MEMORY/execution/tier2-ops.jsonl"
RISK_REGISTER = JARVIS_ROOT / "RiskRegister" / "risk-register.md"
RR_TEMPLATE = PROJECT_ROOT / "docs" / "risk-register-entries-template.md"

sys.path.insert(0, str(JARVIS_ROOT))

# ---------------------------------------------------------------------------
# JARVIS infrastructure imports (graceful fallbacks)
# ---------------------------------------------------------------------------

try:
    from Automation.findings_age_tracker import FindingsAgeTracker, compute_fingerprint
    _HAS_AGE_TRACKER = True
except ImportError:
    _HAS_AGE_TRACKER = False

try:
    from Automation.evidence_control_registry import EvidenceControlRegistry
    _HAS_ECR = True
except ImportError:
    _HAS_ECR = False

try:
    from Automation.assessment_timestamping import create_assessment_history_entry
    _HAS_TIMESTAMPING = True
except ImportError:
    _HAS_TIMESTAMPING = False

# ---------------------------------------------------------------------------
# Phase-0 seed data
# ---------------------------------------------------------------------------

INITIAL_STATE: Dict[str, Any] = {
    "project": "Candescent-GitHub-Download-Controls",
    "client": "Candescent / LodoSoftware",
    "enterprise_slug": "d3-banking",
    "last_updated": "",
    "tasks": {
        "T0-1": {
            "label": "Enumerate GitHub Orgs",
            "status": "complete",
            "completed_date": "2026-02-23",
            "agent": "R-03",
            "deliverable": "reports/org-list.txt",
        },
        "T0-2": {
            "label": "Critical Repo Classification",
            "status": "pending",
            "blocked_by": "Kelvin Arcelay interview",
            "agent": "R-01",
        },
        "T0-3": {
            "label": "Org Settings Audit",
            "status": "partial",
            "agent": "R-03",
            "blocker": "2FA/IP-allow-list require org owner role",
        },
        "T0-4": {
            "label": "Audit Log Streaming Status",
            "status": "blocked",
            "agent": "R-03",
            "blocker": "Requires admin:enterprise owner account",
        },
        "T0-5": {
            "label": "SIEM Identification",
            "status": "pending",
            "blocked_by": "Nathan Sloan SIEM questionnaire",
            "agent": "R-01",
        },
        "T0-6": {
            "label": "PAT Hygiene Audit",
            "status": "blocked",
            "agent": "R-03",
            "blocker": "Requires org owner role on LodoSoftware",
        },
        "T0-GAP": {
            "label": "SIGIL Gap Review",
            "status": "pending",
            "blocked_by": ["T0-3", "T0-4", "T0-6"],
            "agent": "R-00",
        },
    },
    "control_gaps": {
        "SAML-SSO": {
            "label": "SAML SSO Enforcement",
            "cr": "CR-002",
            "confirmed": True,
            "severity": "CRITICAL",
            "api_value": None,
            "target": "configured",
            "first_seen": "2026-02-23",
            "evidence_file": "reports/t0-3-graphql.json",
            "nist_csf": ["PR.AA-02", "PR.AA-03"],
            "pci_dss": ["8.3.6"],
            "ecr_evidence_id": None,
        },
        "FORK-POLICY": {
            "label": "Private Fork Restriction",
            "cr": "CR-004",
            "confirmed": True,
            "severity": "HIGH",
            "api_value": True,
            "target": False,
            "first_seen": "2026-02-23",
            "evidence_file": "reports/t0-3-org-rest.json",
            "nist_csf": ["PR.DS-01", "PR.DS-05"],
            "pci_dss": ["3.2.1"],
            "ecr_evidence_id": None,
        },
        "PAT-APPROVAL": {
            "label": "PAT Approval Policy",
            "cr": "CR-005",
            "confirmed": True,
            "severity": "HIGH",
            "api_value": None,
            "target": "required",
            "first_seen": "2026-02-23",
            "nist_csf": ["PR.AA-05", "GV.RM-01"],
            "pci_dss": ["8.6.3"],
            "ecr_evidence_id": None,
        },
        "PAT-EXPIRY": {
            "label": "PAT Expiry Enforcement (max 90d)",
            "cr": "CR-005",
            "confirmed": True,
            "severity": "HIGH",
            "api_value": None,
            "target": "max-90-days",
            "first_seen": "2026-02-23",
            "nist_csf": ["PR.AA-05"],
            "pci_dss": ["8.2.6"],
            "ecr_evidence_id": None,
        },
        "GHAS": {
            "label": "GitHub Advanced Security",
            "cr": "Phase2",
            "confirmed": True,
            "severity": "HIGH",
            "api_value": False,
            "target": True,
            "first_seen": "2026-02-23",
            "nist_csf": ["DE.CM-09"],
            "pci_dss": ["6.3.3"],
            "ecr_evidence_id": None,
        },
        "SECRET-SCAN": {
            "label": "Secret Scanning",
            "cr": "Phase2",
            "confirmed": True,
            "severity": "HIGH",
            "api_value": False,
            "target": True,
            "first_seen": "2026-02-23",
            "nist_csf": ["DE.CM-09"],
            "pci_dss": ["6.3.3"],
            "ecr_evidence_id": None,
        },
        "PUSH-PROTECT": {
            "label": "Push Protection",
            "cr": "Phase2",
            "confirmed": True,
            "severity": "HIGH",
            "api_value": False,
            "target": True,
            "first_seen": "2026-02-23",
            "nist_csf": ["DE.CM-09"],
            "pci_dss": ["6.3.3"],
            "ecr_evidence_id": None,
        },
        "AUDIT-STREAM": {
            "label": "Audit Log Streaming",
            "cr": "CR-001",
            "confirmed": False,
            "severity": "UNKNOWN",
            "api_value": None,
            "target": "enabled",
            "first_seen": None,
            "blocker": "admin:enterprise owner required",
            "nist_csf": ["DE.CM-01"],
            "pci_dss": ["10.3.2"],
            "ecr_evidence_id": None,
        },
    },
    "change_requests": {
        "CR-001": {
            "title": "Audit Log Streaming",
            "stage": "prep",
            "blocked_by": "T0-5",
            "tier": 1,
        },
        "CR-002": {
            "title": "SAML SSO Enforcement",
            "stage": "prep",
            "blocked_by": "T0-3-owner",
            "tier": 1,
        },
        "CR-003": {
            "title": "IP Allow List",
            "stage": "prep",
            "blocked_by": "R-09 CIDR + T0-3 owner",
            "tier": 1,
        },
        "CR-004": {
            "title": "Fork Restriction",
            "stage": "prep",
            "blocked_by": "T0-2",
            "tier": 1,
        },
        "CR-005": {
            "title": "PAT Policy",
            "stage": "prep",
            "blocked_by": "T0-6",
            "tier": 1,
        },
        "CR-006": {
            "title": "G2 Ruleset",
            "stage": "prep",
            "blocked_by": "T0-2",
            "tier": 1,
        },
    },
    "assessment_history": [],
}

# ---------------------------------------------------------------------------
# State I/O
# ---------------------------------------------------------------------------


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def init_state(force: bool = False) -> Dict[str, Any]:
    """Seed audit-state.json from Phase-0 confirmed findings. Idempotent unless force=True."""
    if STATE_FILE.exists() and not force:
        print(f"State already exists: {STATE_FILE}")
        print("Use --force-init to overwrite.")
        return load_state()

    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    state = dict(INITIAL_STATE)
    state["last_updated"] = _now_iso()

    # Seed gap age DB for confirmed findings
    if _HAS_AGE_TRACKER:
        tracker = FindingsAgeTracker(GAP_AGE_DB)
        for gap_id, gap in state["control_gaps"].items():
            if gap["first_seen"]:
                fp = compute_fingerprint("control-gap", gap_id, "github-org-settings", 0)
                first_dt = datetime.fromisoformat(gap["first_seen"]).replace(
                    tzinfo=timezone.utc
                )
                tracker.get_or_set_first_seen(
                    fingerprint=fp,
                    repo="d3-banking",
                    scan_date=first_dt,
                    tool="control-gap",
                    rule_id=gap_id,
                )

    save_state(state)
    log_tier2("init_state", {"state_file": str(STATE_FILE)}, "success")

    if _HAS_TIMESTAMPING:
        create_assessment_history_entry(
            PROJECT_ROOT,
            "audit",
            {"gaps_confirmed": 7, "gaps_unknown": 1, "tasks_total": 7},
            {"phase": "Phase-0", "action": "init"},
        )

    print(f"Initialized: {STATE_FILE}")
    print(f"  Tasks: {len(state['tasks'])} | Gaps: {len(state['control_gaps'])} | CRs: {len(state['change_requests'])}")
    return state


def load_state() -> Dict[str, Any]:
    if not STATE_FILE.exists():
        print(f"ERROR: State not found. Run --init first.\n  Expected: {STATE_FILE}", file=sys.stderr)
        sys.exit(1)
    with open(STATE_FILE) as f:
        return json.load(f)


def save_state(state: Dict[str, Any]) -> None:
    state["last_updated"] = _now_iso()
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(STATE_FILE, "w") as f:
        json.dump(state, f, indent=2)


# ---------------------------------------------------------------------------
# Tier 2 logging
# ---------------------------------------------------------------------------


def log_tier2(operation: str, args: Dict[str, Any], outcome: str) -> None:
    TIER2_LOG.parent.mkdir(parents=True, exist_ok=True)
    entry = {
        "ts": _now_iso(),
        "tier": 2,
        "session_id": "candescent-tracker",
        "tool": f"candescent_github_controls_tracker.{operation}",
        "args_hash": hashlib.sha256(json.dumps(args, sort_keys=True).encode()).hexdigest()[:16],
        "reason": f"Candescent audit tracker: {operation}",
        "outcome": outcome,
    }
    with open(TIER2_LOG, "a") as f:
        f.write(json.dumps(entry) + "\n")


# ---------------------------------------------------------------------------
# Gap age tracking
# ---------------------------------------------------------------------------


def get_gap_ages(state: Dict[str, Any]) -> Dict[str, Optional[int]]:
    """Return {gap_id: days_since_first_seen} using FindingsAgeTracker."""
    ages: Dict[str, Optional[int]] = {}
    if not _HAS_AGE_TRACKER:
        for gap_id, gap in state["control_gaps"].items():
            if gap.get("first_seen"):
                first = datetime.fromisoformat(gap["first_seen"]).replace(tzinfo=timezone.utc)
                ages[gap_id] = max(0, (datetime.now(timezone.utc) - first).days)
            else:
                ages[gap_id] = None
        return ages

    tracker = FindingsAgeTracker(GAP_AGE_DB)
    for gap_id, gap in state["control_gaps"].items():
        fp = compute_fingerprint("control-gap", gap_id, "github-org-settings", 0)
        ages[gap_id] = tracker.get_age_days(fp)
    return ages


# ---------------------------------------------------------------------------
# Evidence registration
# ---------------------------------------------------------------------------


def register_cr_evidence(
    cr_id: str,
    evidence_file: Path,
    verified_by: str,
    state: Dict[str, Any],
) -> str:
    """Register verification evidence in ECR; updates state + logs Tier 2. Returns evidence_id."""
    evidence_id = str(uuid.uuid4())

    if _HAS_ECR:
        try:
            ecr = EvidenceControlRegistry()
            evidence_id = ecr.register_evidence(
                control_id=f"GDC-{cr_id}",
                framework="NIST-CSF-2.0",
                evidence_type="audit_trail",
                source_system="GitHub Enterprise",
                collection_method="automated",
                retention_period=365,
                evidence_location=str(evidence_file) if evidence_file else None,
                collected_by=verified_by,
                related_controls=[f"GDC-{cr_id}"],
                metadata={"cr_id": cr_id, "project": state["project"]},
                auto_validate=True,
            )
        except FileNotFoundError:
            print("  WARNING: ECR database not initialized — evidence ID is local-only UUID.")

    # Update state with ecr_evidence_id on any gaps tied to this CR
    for gap_id, gap in state["control_gaps"].items():
        if gap.get("cr") == cr_id:
            gap["ecr_evidence_id"] = evidence_id

    # Advance CR stage to "verified"
    if cr_id in state["change_requests"]:
        state["change_requests"][cr_id]["stage"] = "verified"

    save_state(state)
    log_tier2(
        "register_cr_evidence",
        {"cr_id": cr_id, "verified_by": verified_by, "evidence_id": evidence_id},
        "success",
    )
    print(f"  Evidence ID: {evidence_id}")
    return evidence_id


# ---------------------------------------------------------------------------
# Task completion
# ---------------------------------------------------------------------------


def mark_task_complete(task_id: str, state: Dict[str, Any]) -> None:
    if task_id not in state["tasks"]:
        print(f"ERROR: Unknown task ID: {task_id}", file=sys.stderr)
        sys.exit(1)
    task = state["tasks"][task_id]
    if task["status"] == "complete":
        print(f"{task_id} is already complete.")
        return
    task["status"] = "complete"
    task["completed_date"] = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    save_state(state)
    log_tier2("mark_task_complete", {"task_id": task_id}, "success")
    print(f"Marked {task_id} complete: {task['label']}")


# ---------------------------------------------------------------------------
# Next actions
# ---------------------------------------------------------------------------


def compute_next_actions(state: Dict[str, Any]) -> List[Dict[str, Any]]:
    actions = [
        {
            "priority": 1,
            "action": "Identify LodoSoftware org owner (unknown) — escalate to Ernie Smith (Candescent org owner) to identify LodoSoftware/d3-banking enterprise admin",
            "unblocks": ["T0-3 (2FA, IP allow list)", "T0-4 (audit log)", "T0-6 (PAT inventory)"],
        },
        {
            "priority": 2,
            "action": "Ernie Smith / platform lead (TBD): complete SIEM questionnaire (R-01 template ready) — NOTE: Nathan Sloan is legal counsel, not SIEM/platform authority",
            "unblocks": ["T0-5", "CR-001 Prep"],
        },
        {
            "priority": 3,
            "action": "Kelvin Arcelay: critical repo classification interview (R-01 template ready)",
            "unblocks": ["T0-2", "CR-004 Prep", "CR-005 Prep", "CR-006 Prep"],
        },
    ]
    # Filter already-unblocked tasks
    for cr_id, cr in state["change_requests"].items():
        if cr["stage"] == "verified":
            actions = [a for a in actions if cr_id not in str(a.get("unblocks", ""))]
    return actions


# ---------------------------------------------------------------------------
# Risk register generation
# ---------------------------------------------------------------------------


def generate_risk_register_entries(state: Dict[str, Any]) -> str:
    """Return markdown for appending to RiskRegister/risk-register.md."""
    if RR_TEMPLATE.exists():
        return RR_TEMPLATE.read_text()

    # Fallback: generate from state
    lines = [
        "",
        "---",
        "",
        f"## Candescent GitHub Download Controls — Control Gaps",
        f"*Auto-generated {_now_iso()} by candescent_github_controls_tracker.py*",
        "",
        "| Gap ID | Severity | CR | NIST CSF | PCI DSS | First Seen | Status |",
        "|--------|----------|----|----------|---------|------------|--------|",
    ]
    for gap_id, gap in state["control_gaps"].items():
        nist = ", ".join(gap.get("nist_csf", []))
        pci = ", ".join(gap.get("pci_dss", []))
        first = gap.get("first_seen") or "Unknown"
        confirmed = "Confirmed" if gap["confirmed"] else "Unconfirmed"
        lines.append(
            f"| {gap_id} | {gap['severity']} | {gap['cr']} | {nist} | {pci} | {first} | {confirmed} |"
        )
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Risk acceptance generation (adapted from generate_risk_acceptance.py)
# ---------------------------------------------------------------------------


def generate_gap_ra(gap_id: str, state: Dict[str, Any], output_dir: Path) -> Path:
    """Generate risk acceptance markdown for a control gap."""
    if gap_id not in state["control_gaps"]:
        print(f"ERROR: Unknown gap ID: {gap_id}", file=sys.stderr)
        sys.exit(1)

    gap = state["control_gaps"][gap_id]
    date_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    severity = gap["severity"]
    nist = ", ".join(gap.get("nist_csf", []))

    if severity == "CRITICAL":
        timeline = "30 days (requires CISO / VP Engineering approval)"
    elif severity == "HIGH":
        timeline = "30 days"
    else:
        timeline = "90 days"

    content = f"""# Risk Acceptance Form

## RA-Candescent-{gap_id}-{date_str}

| Field | Value |
|---|---|
| **Project** | Candescent GitHub Download Controls |
| **Gap ID** | {gap_id} |
| **Severity** | {severity} |
| **CR Reference** | {gap['cr']} |
| **Date Issued** | {date_str} |
| **Expiration** | 90 days from approval |

---

## Control Gap Details

| Field | Value |
|---|---|
| **Description** | {gap.get('label', gap_id)} |
| **Current API Value** | {gap.get('api_value', 'Not audited')} |
| **Target State** | {gap.get('target', 'N/A')} |
| **NIST CSF** | {nist} |
| **PCI DSS** | {', '.join(gap.get('pci_dss', []))} |
| **First Detected** | {gap.get('first_seen', 'Unknown')} |

---

## Business Justification

_[JT McFarlin / Engineering Lead: Explain why this control gap cannot be remediated
within the standard {timeline} timeline.]_

---

## Compensating Controls

_[Describe interim compensating controls active during acceptance period.]_

---

## Remediation Plan

| Field | Value |
|---|---|
| **Target Date** | _[Within {timeline}]_ |
| **Owner** | _[Engineer/Team responsible]_ |
| **Blocker** | {gap.get('blocker', gap.get('blocked_by', 'None'))} |

---

## Indemnification

> The security team is indemnified from liability for exploitation of this known
> control gap during the acceptance period, provided this document was delivered
> and signed before any incident.

---

## Approval Signatures

| Role | Name | Date | Signature |
|---|---|---|---|
| Security Engineer (R-01) | ___________________ | __________ | ___________________ |
| Engineering Lead | ___________________ | __________ | ___________________ |
| JT McFarlin (InfoSec Senior Manager) | ___________________ | __________ | ___________________ |
| {"CISO" if severity in ("CRITICAL", "HIGH") else "Security Director"} | ___________________ | __________ | ___________________ |

---

_Generated by JARVIS Framework — candescent_github_controls_tracker.py_
_Document ID: RA-Candescent-{gap_id}-{date_str}_
"""

    output_dir.mkdir(parents=True, exist_ok=True)
    out_path = output_dir / f"RA-Candescent-{gap_id}-{date_str}.md"
    out_path.write_text(content)
    log_tier2("generate_gap_ra", {"gap_id": gap_id, "output": str(out_path)}, "success")
    return out_path


# ---------------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------------


def _status_badge(status: str) -> str:
    badges = {
        "complete": "[COMPLETE]",
        "pending": "[PENDING] ",
        "partial": "[PARTIAL] ",
        "blocked": "[BLOCKED] ",
    }
    return badges.get(status, f"[{status.upper()[:7]}]")


def print_dashboard(state: Dict[str, Any]) -> None:
    ages = get_gap_ages(state)
    now_str = datetime.now().strftime("%Y-%m-%d")
    print()
    print("══════════════════════════════════════════════════════")
    print(" CANDESCENT GITHUB CONTROLS AUDIT — STATUS DASHBOARD")
    print(f" {now_str} | {state['enterprise_slug']} | {state['client']} | 513 private repos")
    print("══════════════════════════════════════════════════════")
    print()

    # Phase 0 tasks
    tasks = state["tasks"]
    done = sum(1 for t in tasks.values() if t["status"] == "complete")
    print(f"PHASE 0 — CURRENT STATE ASSESSMENT    [{done}/{len(tasks)} complete]")
    for tid, t in tasks.items():
        badge = _status_badge(t["status"])
        label = t["label"]
        extra = ""
        if t["status"] == "complete":
            extra = t.get("completed_date", "")
        elif t["status"] in ("pending",):
            extra = f"Blocked: {t.get('blocked_by', '')}"
        elif t["status"] in ("partial", "blocked"):
            extra = t.get("blocker", "")
        elif t.get("blocked_by") and isinstance(t["blocked_by"], list):
            extra = f"Blocked: {', '.join(t['blocked_by'])}"
        print(f"  {tid:<8}{badge}  {label:<38} {extra}")
    print()

    # Control gaps
    confirmed = sum(1 for g in state["control_gaps"].values() if g["confirmed"])
    unknown = len(state["control_gaps"]) - confirmed
    print(f"CONFIRMED CONTROL GAPS    [{confirmed} confirmed | {unknown} unknown]")
    print(f"  {'GAP':<15} {'SEVERITY':<11} {'CR':<10} {'AGE':<7} NIST CSF")
    print(f"  {'─'*65}")
    for gap_id, gap in state["control_gaps"].items():
        age = ages.get(gap_id)
        age_str = f"{age}d" if age is not None else "—"
        nist = gap["nist_csf"][0] if gap.get("nist_csf") else "—"
        suffix = ""
        if not gap["confirmed"]:
            suffix = f" (BLOCKED — {gap.get('blocker', '?')})"
        print(f"  {gap_id:<15} {gap['severity']:<11} {gap['cr']:<10} {age_str:<7} {nist}{suffix}")
    print()

    # Change request pipeline
    crs = state["change_requests"]
    staged = sum(1 for c in crs.values() if c["stage"] not in ("prep", "prep-blocked"))
    executed = sum(1 for c in crs.values() if c["stage"] in ("executed", "verified"))
    verified = sum(1 for c in crs.values() if c["stage"] == "verified")
    print(f"PHASE 1 CHANGE REQUEST PIPELINE    [{staged}/{len(crs)} staged | {executed}/{len(crs)} executed | {verified}/{len(crs)} verified]")
    for cr_id, cr in crs.items():
        stage_label = f"{cr['stage'].upper()}-BLOCKED" if cr["stage"] == "prep" else cr["stage"].upper()
        blocked = f"Blocked: {cr.get('blocked_by', '')}"
        print(f"  {cr_id} [{stage_label:<14}]  {cr['title']:<28} {blocked}")
    print()

    # Next actions
    print("NEXT ACTIONS (priority order)")
    for action in compute_next_actions(state):
        unblocks = ", ".join(action["unblocks"])
        print(f"  {action['priority']}. {action['action']}")
        print(f"     → Unblocks: {unblocks}")
    print("══════════════════════════════════════════════════════")
    print()


def print_gap_ages(state: Dict[str, Any]) -> None:
    ages = get_gap_ages(state)
    print()
    print(f"  {'GAP':<15} {'SEVERITY':<11} {'FIRST SEEN':<14} {'AGE':<8} NIST CSF")
    print(f"  {'─'*65}")
    for gap_id, gap in state["control_gaps"].items():
        age = ages.get(gap_id)
        age_str = f"{age}d" if age is not None else "new/unknown"
        first = gap.get("first_seen") or "—"
        nist = ", ".join(gap.get("nist_csf", []))
        print(f"  {gap_id:<15} {gap['severity']:<11} {first:<14} {age_str:<8} {nist}")
    print()


def print_next(state: Dict[str, Any]) -> None:
    print()
    print("NEXT ACTIONS:")
    for action in compute_next_actions(state):
        print(f"  [{action['priority']}] {action['action']}")
        for u in action["unblocks"]:
            print(f"       Unblocks: {u}")
    print()


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Candescent GitHub Controls Audit Tracker",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--init", action="store_true", help="Seed audit-state.json from Phase-0")
    parser.add_argument("--force-init", action="store_true", help="Overwrite existing state")
    parser.add_argument("--dashboard", action="store_true", help="Print full status dashboard")
    parser.add_argument("--next", action="store_true", help="Show next actionable items")
    parser.add_argument("--gap-ages", action="store_true", help="Show gap age for all confirmed findings")
    parser.add_argument("--complete", metavar="TASK_ID", help="Mark a task complete (e.g. T0-2)")
    parser.add_argument(
        "--register-evidence",
        metavar="CR_ID",
        help="Register ECR evidence for a verified CR (e.g. CR-004)",
    )
    parser.add_argument("--evidence-file", metavar="PATH", help="Path to verification evidence file")
    parser.add_argument("--verified-by", metavar="ROLE_ID", default="R-03", help="Role that verified (default: R-03)")
    parser.add_argument("--generate-risk-register", action="store_true", help="Append gap entries to RiskRegister/risk-register.md")
    parser.add_argument("--generate-ra", metavar="GAP_ID", help="Generate risk acceptance doc for a gap")
    parser.add_argument("--output", metavar="DIR", default="docs/risk-acceptances", help="Output dir for --generate-ra")
    args = parser.parse_args()

    if args.init or args.force_init:
        init_state(force=args.force_init)
        return 0

    if not any([args.dashboard, args.next, args.gap_ages, args.complete,
                args.register_evidence, args.generate_risk_register, args.generate_ra]):
        parser.print_help()
        return 0

    state = load_state()

    if args.dashboard:
        print_dashboard(state)
        return 0

    if args.next:
        print_next(state)
        return 0

    if args.gap_ages:
        print_gap_ages(state)
        return 0

    if args.complete:
        mark_task_complete(args.complete, state)
        return 0

    if args.register_evidence:
        ev_file = Path(args.evidence_file) if args.evidence_file else None
        eid = register_cr_evidence(args.register_evidence, ev_file, args.verified_by, state)
        print(f"Registered evidence for {args.register_evidence}: {eid}")
        return 0

    if args.generate_risk_register:
        entries = generate_risk_register_entries(state)
        with open(RISK_REGISTER, "a") as f:
            f.write("\n\n" + entries)
        log_tier2("generate_risk_register", {"appended_to": str(RISK_REGISTER)}, "success")
        print(f"Appended CR gap entries to: {RISK_REGISTER}")
        return 0

    if args.generate_ra:
        output_dir = PROJECT_ROOT / args.output
        out_path = generate_gap_ra(args.generate_ra, state, output_dir)
        print(f"Generated: {out_path}")
        return 0

    return 0


if __name__ == "__main__":
    sys.exit(main())
