#!/usr/bin/env python3
"""
GitHub Audit Go/No-Go Gates

Aggregates preflight and readiness gates into one executable decision.
"""

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime, UTC
from pathlib import Path
from typing import Any, Dict, List


JARVIS_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(JARVIS_ROOT))

from Automation.evidence_control_registry import EvidenceControlRegistry
from Automation.github_audit_preflight import run_preflight

DEFAULT_EVIDENCE_ID = "35111d5e-4d81-49f7-9d85-277cf003679e"


def gate_preflight() -> Dict[str, Any]:
    report = run_preflight()
    return {
        "name": "G1_preflight",
        "required": True,
        "passed": report["status"] == "pass",
        "details": report,
    }


def gate_evidence(evidence_id: str) -> Dict[str, Any]:
    try:
        ecr = EvidenceControlRegistry()
        ev = ecr.get_evidence(evidence_id)
        passed = bool(ev)
        status = (ev or {}).get("validation_status")
        return {
            "name": "G2_ecr_evidence",
            "required": True,
            "passed": passed,
            "details": {
                "evidence_id": evidence_id,
                "found": passed,
                "validation_status": status,
            },
        }
    except Exception as exc:
        return {
            "name": "G2_ecr_evidence",
            "required": True,
            "passed": False,
            "details": {"error": str(exc), "evidence_id": evidence_id},
        }


def gate_sync_validate(run_sync_validate: bool) -> Dict[str, Any]:
    if not run_sync_validate:
        return {
            "name": "G3_sync_validate",
            "required": False,
            "passed": True,
            "details": {"skipped": True, "reason": "flag_not_set"},
        }
    cmd = [
        sys.executable,
        str(JARVIS_ROOT / "Automation" / "sync_github_audit_to_confluence.py"),
        "--validate",
    ]
    proc = subprocess.run(cmd, cwd=str(JARVIS_ROOT), capture_output=True, text=True)
    return {
        "name": "G3_sync_validate",
        "required": False,
        "passed": proc.returncode == 0,
        "details": {
            "returncode": proc.returncode,
            "stdout_tail": proc.stdout[-1000:],
            "stderr_tail": proc.stderr[-1000:],
        },
    }


def gate_tests(run_tests: bool) -> Dict[str, Any]:
    if not run_tests:
        return {
            "name": "G4_tests",
            "required": False,
            "passed": True,
            "details": {"skipped": True, "reason": "flag_not_set"},
        }
    test_file = JARVIS_ROOT / "tests" / "test_github_audit_sync.py"
    if not test_file.exists():
        return {
            "name": "G4_tests",
            "required": False,
            "passed": True,
            "details": {"skipped": True, "reason": "test_file_missing"},
        }
    cmd = [sys.executable, str(test_file)]
    proc = subprocess.run(cmd, cwd=str(JARVIS_ROOT), capture_output=True, text=True)
    return {
        "name": "G4_tests",
        "required": False,
        "passed": proc.returncode == 0,
        "details": {
            "returncode": proc.returncode,
            "stdout_tail": proc.stdout[-1000:],
            "stderr_tail": proc.stderr[-1000:],
        },
    }


def run_gates(evidence_id: str, run_sync_validate: bool, run_tests: bool) -> Dict[str, Any]:
    gates: List[Dict[str, Any]] = [
        gate_preflight(),
        gate_evidence(evidence_id),
        gate_sync_validate(run_sync_validate),
        gate_tests(run_tests),
    ]
    failed_required = [g["name"] for g in gates if g["required"] and not g["passed"]]
    return {
        "timestamp": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
        "component": "github_audit_go_no_go",
        "status": "go" if not failed_required else "no_go",
        "failed_required": failed_required,
        "gates": gates,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Run GitHub audit go/no-go gates.")
    parser.add_argument(
        "--evidence-id", default=os.environ.get("GITHUB_AUDIT_EVIDENCE_ID", DEFAULT_EVIDENCE_ID)
    )
    parser.add_argument("--run-sync-validate", action="store_true")
    parser.add_argument("--run-tests", action="store_true")
    parser.add_argument("--output", help="Optional JSON output path")
    args = parser.parse_args()

    report = run_gates(args.evidence_id, args.run_sync_validate, args.run_tests)
    text = json.dumps(report, indent=2)
    print(text)
    if args.output:
        out = Path(args.output)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")

    return 0 if report["status"] == "go" else 1


if __name__ == "__main__":
    raise SystemExit(main())
