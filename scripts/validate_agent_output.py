#!/usr/bin/env python3
"""
JARVIS Agent Output Validator
Validates agent outputs against epistemic_status and agent_report schemas.

Usage:
    python3 validate_agent_output.py <json_file> [--schema <schema_name>]
    python3 validate_agent_output.py <json_file> --epistemic
    python3 validate_agent_output.py <json_file> --agent-report

Exit codes:
    0: Validation passed
    1: Validation failed
    2: Invalid arguments or file not found
"""

import json
import sys
import argparse
from pathlib import Path
from typing import Dict, Any, List

try:
    from jsonschema import ValidationError, Draft202012Validator
except ImportError:
    print("ERROR: jsonschema library not found. Install with: pip install jsonschema", file=sys.stderr)
    sys.exit(2)

# Paths
JARVIS_ROOT = Path(__file__).parent.parent
SCHEMAS_DIR = JARVIS_ROOT / "schemas"
EPISTEMIC_SCHEMA = SCHEMAS_DIR / "epistemic_status.schema.json"
AGENT_REPORT_SCHEMA = SCHEMAS_DIR / "agent_report.schema.json"


def load_schema(schema_path: Path) -> Dict[str, Any]:
    """Load and parse JSON schema file."""
    if not schema_path.exists():
        print(f"ERROR: Schema file not found: {schema_path}", file=sys.stderr)
        sys.exit(2)

    try:
        with open(schema_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        print(f"ERROR: Invalid JSON in schema file: {e}", file=sys.stderr)
        sys.exit(2)


def load_json_file(file_path: Path) -> Dict[str, Any]:
    """Load and parse JSON file."""
    if not file_path.exists():
        print(f"ERROR: File not found: {file_path}", file=sys.stderr)
        sys.exit(2)

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        print(f"ERROR: Invalid JSON in file: {e}", file=sys.stderr)
        sys.exit(2)


def validate_epistemic_status(data: Dict[str, Any], schema: Dict[str, Any]) -> tuple[bool, List[str]]:
    """Validate epistemic status output with enforcement rules."""
    errors = []

    # Basic schema validation
    try:
        validator = Draft202012Validator(schema)
        validation_errors = list(validator.iter_errors(data))

        if validation_errors:
            for error in validation_errors:
                errors.append(f"Schema validation error: {error.message} at {'.'.join(str(p) for p in error.path)}")
    except ValidationError as e:
        errors.append(f"Schema validation failed: {e.message}")

    # Enforcement Rule 1: External/tool behavior claims must have evidence or be marked as assumption
    epistemic = data.get("epistemic_status", {})
    verified_claims = epistemic.get("verified_claims", [])
    epistemic.get("assumptions", [])

    for claim in verified_claims:
        evidence = claim.get("evidence", [])
        if not evidence:
            errors.append(
                f"Enforcement Rule 1 violation: Verified claim '{claim.get('claim', 'unknown')}' "
                "must have at least one evidence reference"
            )

    # Enforcement Rule 2: Blocking unknowns or high-risk unknowns require approval
    unknowns = epistemic.get("unknowns", [])
    safety = data.get("safety", {})

    has_blocking_unknown = any(uk.get("blocking", False) for uk in unknowns)
    has_high_risk_unknown = any(
        uk.get("risk_if_unresolved") in ["high", "critical"]
        for uk in unknowns
    )

    if has_blocking_unknown or has_high_risk_unknown:
        if not safety.get("requires_approval", False):
            errors.append(
                "Enforcement Rule 2 violation: Blocking or high-risk unknowns require "
                "safety.requires_approval=true"
            )
        if not safety.get("blocked_reason"):
            errors.append(
                "Enforcement Rule 2 violation: Blocking or high-risk unknowns require "
                "safety.blocked_reason to be set"
            )

    # Enforcement Rule 3: Low confidence requires hallucination risk and validation plan
    confidence = data.get("confidence", {})
    confidence_score = confidence.get("score", 1.0)

    if confidence_score < 0.70:
        hallucination_risk = safety.get("hallucination_risk", "")
        if hallucination_risk not in ["medium", "high"]:
            errors.append(
                f"Enforcement Rule 3 violation: Confidence score {confidence_score} < 0.70 "
                "requires safety.hallucination_risk to be 'medium' or 'high'"
            )

        validation_plan = epistemic.get("validation_plan", [])
        if not validation_plan:
            errors.append(
                f"Enforcement Rule 3 violation: Confidence score {confidence_score} < 0.70 "
                "requires non-empty validation_plan"
            )

    return len(errors) == 0, errors


def validate_agent_report(data: Dict[str, Any], schema: Dict[str, Any]) -> tuple[bool, List[str]]:
    """Validate agent report output."""
    errors = []

    # Basic schema validation
    try:
        validator = Draft202012Validator(schema)
        validation_errors = list(validator.iter_errors(data))

        if validation_errors:
            for error in validation_errors:
                errors.append(f"Schema validation error: {error.message} at {'.'.join(str(p) for p in error.path)}")
    except ValidationError as e:
        errors.append(f"Schema validation failed: {e.message}")

    # Check that epistemic_status_ref is valid if provided
    epistemic_ref = data.get("epistemic_status_ref")
    if epistemic_ref:
        # Could be a file path or inline JSON string
        if epistemic_ref.startswith("file://") or epistemic_ref.endswith(".json"):
            ref_path = Path(epistemic_ref.replace("file://", ""))
            if not ref_path.exists():
                errors.append(f"Epistemic status reference file not found: {epistemic_ref}")

    return len(errors) == 0, errors


def main():
    parser = argparse.ArgumentParser(
        description="Validate JARVIS agent outputs against JSON schemas",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Validate epistemic status
  python3 validate_agent_output.py output.json --epistemic

  # Validate agent report
  python3 validate_agent_output.py report.json --agent-report

  # Auto-detect schema type
  python3 validate_agent_output.py output.json
        """
    )
    parser.add_argument("file", type=Path, help="JSON file to validate")
    parser.add_argument("--epistemic", action="store_true", help="Validate as epistemic_status schema")
    parser.add_argument("--agent-report", action="store_true", help="Validate as agent_report schema")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")

    args = parser.parse_args()

    # Load JSON data
    data = load_json_file(args.file)

    # Determine schema type
    if args.epistemic:
        schema_type = "epistemic"
    elif args.agent_report:
        schema_type = "agent_report"
    else:
        # Auto-detect based on structure
        if "epistemic_status" in data:
            schema_type = "epistemic"
        elif "capability_used" in data and "findings" in data:
            schema_type = "agent_report"
        else:
            print("ERROR: Cannot auto-detect schema type. Use --epistemic or --agent-report", file=sys.stderr)
            sys.exit(2)

    # Load and validate
    if schema_type == "epistemic":
        schema = load_schema(EPISTEMIC_SCHEMA)
        is_valid, errors = validate_epistemic_status(data, schema)
    else:
        schema = load_schema(AGENT_REPORT_SCHEMA)
        is_valid, errors = validate_agent_report(data, schema)

    # Output results
    if is_valid:
        print(f"✓ Validation passed for {schema_type} schema")
        if args.verbose:
            print(f"  File: {args.file}")
            print(f"  Schema: {schema.get('title', 'Unknown')}")
        sys.exit(0)
    else:
        print(f"✗ Validation failed for {schema_type} schema", file=sys.stderr)
        print(f"  File: {args.file}", file=sys.stderr)
        print(f"  Schema: {schema.get('title', 'Unknown')}", file=sys.stderr)
        print("", file=sys.stderr)
        print("Errors:", file=sys.stderr)
        for error in errors:
            print(f"  - {error}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
