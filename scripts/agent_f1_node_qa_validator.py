#!/usr/bin/env python3
"""
Agent F1: Node QA Validator
Validates worker agent outputs with MANDATORY model diversity.
QA model family MUST differ from worker model family.
"""

import json
import os
import uuid
import glob
import sys
from datetime import datetime
from typing import Dict, Optional, Tuple

# Import model family detector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model_family_detector import detect_model_family, select_qa_model

# --- Configuration ---
INPUT_DIR = "/home/augustine/Cursor_Projects/JARVIS/Shared-Outputs/AppSec-Intelligence/data"
SCHEMA_DIR = "/home/augustine/Cursor_Projects/JARVIS/Shared-Outputs/AppSec-Intelligence/schemas"
OUTPUT_DIR = "/home/augustine/Cursor_Projects/JARVIS/Shared-Outputs/AppSec-Intelligence/data"
AGENT_ID = f"agent-f1-qa-{uuid.uuid4().hex[:8]}"

# Worker role to schema mapping
SCHEMA_FILES = {
    "Email Intelligence": "email_intelligence_schema.json",
    "GitHub Correlation": "github_correlation_schema.json",
    "Atlassian Mapping": "atlassian_mapping_schema.json",
    "Risk & Automation": "risk_discovery_schema.json",
    "Planning": "planning_schema.json"
}

# Stopwords for entropy detection
STOPWORDS = {
    "to", "the", "a", "an", "in", "on", "at", "for", "of", "with", "by",
    "and", "or", "but", "is", "are", "was", "were", "be", "been", "being",
    "have", "has", "had", "do", "does", "did", "completed", "managed",
    "management", "project", "application", "repo", "repository", "below",
    "earlier", "continues", "already", "doesn", "persists", "name", "link",
    "security", "that", "you", "as", "has", "is", "in", "and", "but", "to"
}

def load_schema(agent_role: str) -> Optional[Dict]:
    """Load schema for agent role."""
    schema_file = SCHEMA_FILES.get(agent_role)
    if not schema_file:
        return None
    schema_path = os.path.join(SCHEMA_DIR, schema_file)
    if not os.path.exists(schema_path):
        return None
    with open(schema_path, 'r') as f:
        return json.load(f)

def validate_schema(data: Dict, schema: Dict) -> Tuple[bool, list[str]]:
    """Basic schema validation."""
    errors = []
    required = schema.get("required", [])

    for field in required:
        if field not in data:
            errors.append(f"Missing required field: {field}")

    # Check agent_role matches
    if "agent_role" in data and "properties" in schema:
        role_const = schema["properties"].get("agent_role", {}).get("const")
        if role_const and data.get("agent_role") != role_const:
            errors.append(f"agent_role mismatch: expected '{role_const}', got '{data.get('agent_role')}'")

    return len(errors) == 0, errors

def calculate_evidence_score(worker_output: Dict) -> float:
    """Calculate evidence validation score (0-100)."""
    required_fields = ["findings", "risks_identified", "data_sources_used", "assumptions"]
    present_fields = sum(1 for field in required_fields if field in worker_output and worker_output[field])

    base_score = (present_fields / len(required_fields)) * 60

    findings = worker_output.get("findings", {})
    risks = worker_output.get("risks_identified", [])

    if risks:
        base_score += 20
    if findings:
        base_score += 20

    return min(100, base_score)

def calculate_entropy_score(worker_output: Dict) -> float:
    """Calculate entropy score (noise vs signal, higher = more noise)."""
    agent_role = worker_output.get("agent_role", "")
    findings = worker_output.get("findings", {})

    if agent_role == "Email Intelligence":
        apps = findings.get("applications_mentioned", [])
        if not apps:
            return 0.0

        noise_count = sum(1 for app in apps if app.lower() in STOPWORDS or len(app) < 3)
        entropy = (noise_count / len(apps)) * 100 if apps else 0
        return entropy

    # For other agents: entropy based on confidence vs evidence
    confidence = worker_output.get("confidence_level", 0)
    risks = worker_output.get("risks_identified", [])

    if confidence > 70 and not risks:
        return 80.0
    elif confidence > 40 and not risks:
        return 50.0
    else:
        return 20.0

def check_confidence_discipline(worker_output: Dict) -> Tuple[bool, list[str]]:
    """Check confidence discipline adherence."""
    violations = []
    confidence = worker_output.get("confidence_level", 0)
    agent_role = worker_output.get("agent_role", "")

    findings = worker_output.get("findings", {})
    risks = worker_output.get("risks_identified", [])

    # Check if findings are heuristic-only
    is_heuristic = (
        agent_role == "Atlassian Mapping" or
        (agent_role == "Email Intelligence" and not risks and not findings.get("manual_processes"))
    )

    if is_heuristic and confidence > 40:
        violations.append(f"Heuristic-only findings exceed 40 confidence: {confidence}")

    # Check if corroborated findings exceed 85
    is_corroborated = (
        risks or
        findings.get("manual_processes") or
        findings.get("tool_references", {}).get("ncr")
    )

    if is_corroborated and confidence > 85:
        violations.append(f"Corroborated findings exceed 85 confidence: {confidence}")

    return len(violations) == 0, violations

def detect_regression(current: Dict, previous: Optional[Dict]) -> Tuple[bool, str]:
    """Detect regression by comparing current and previous outputs."""
    if not previous:
        return False, ""

    current_role = current.get("agent_role")
    previous_role = previous.get("agent_role")

    if current_role != previous_role:
        return False, ""

    # Check for reintroduced noise
    if current_role == "Email Intelligence":
        current_apps = set(current.get("findings", {}).get("applications_mentioned", []))
        previous_apps = set(previous.get("findings", {}).get("applications_mentioned", []))

        new_stopwords = [app for app in current_apps if app.lower() in STOPWORDS and app not in previous_apps]
        if new_stopwords:
            return True, f"Stopwords reintroduced: {new_stopwords[:3]}"

    return False, ""

def determine_verdict(
    schema_valid: bool,
    evidence_score: float,
    entropy_score: float,
    confidence_pass: bool,
    regression: bool,
    required_fixes: list[str]
) -> str:
    """Determine QA verdict based on all checks."""
    if not schema_valid:
        return "FAIL"

    if regression:
        return "NEEDS-RERUN"

    if not confidence_pass:
        return "FAIL"

    if entropy_score > 60:
        return "NEEDS-RERUN"

    if evidence_score < 50:
        return "NEEDS-RERUN"

    if required_fixes:
        return "NEEDS-RERUN"

    return "PASS"

def run_qa(worker_output_file: str, worker_model: str, available_models: list[str]) -> Optional[str]:
    """Execute Node QA Validator for a worker output."""
    print(f"[{AGENT_ID}] Starting Node QA validation...")
    print(f"[{AGENT_ID}] Worker output: {worker_output_file}")
    print(f"[{AGENT_ID}] Worker model: {worker_model}")

    # Load worker output
    with open(worker_output_file, 'r') as f:
        worker_output = json.load(f)

    worker_agent_id = worker_output.get("agent_id", "unknown")
    worker_agent_role = worker_output.get("agent_role", "unknown")

    # Detect model families
    worker_family, _ = detect_model_family(worker_model)

    # Select QA model (different family)
    qa_model, qa_status = select_qa_model(worker_model, available_models)

    if qa_status == "NO_DIVERSE_MODEL":
        print(f"[{AGENT_ID}] ERROR: No diverse model available for QA. BLOCKED.")
        # In real implementation, would escalate to other node
        qa_family = "Unknown"
        verdict = "BLOCKED"
        required_fixes = ["No QA model available from different family. Escalate to other node."]
    else:
        qa_family, _ = detect_model_family(qa_model)
        print(f"[{AGENT_ID}] QA model selected: {qa_model} (family: {qa_family})")

        # Load schema
        schema = load_schema(worker_agent_role)
        if not schema:
            print(f"[{AGENT_ID}] ERROR: Schema not found for {worker_agent_role}. BLOCKED.")
            verdict = "BLOCKED"
            required_fixes = [f"Schema file not found: {SCHEMA_FILES.get(worker_agent_role)}"]
        else:
            # Validate schema
            schema_valid, schema_errors = validate_schema(worker_output, schema)

            # Calculate scores
            evidence_score = calculate_evidence_score(worker_output)
            entropy_score = calculate_entropy_score(worker_output)
            confidence_pass, confidence_violations = check_confidence_discipline(worker_output)

            # Check for regression (load previous output if available)
            previous_output = None
            pattern_map = {
                "Email Intelligence": "agent_a_output_*.json",
                "GitHub Correlation": "agent_b_output_*.json",
                "Atlassian Mapping": "agent_c_output_*.json",
                "Risk & Automation": "agent_d_output_*.json",
                "Planning": "agent_e_output_*.json"
            }
            pattern = pattern_map.get(worker_agent_role)
            if pattern:
                files = sorted(glob.glob(os.path.join(INPUT_DIR, pattern)), key=os.path.getctime, reverse=True)
                if len(files) > 1:
                    with open(files[1], 'r') as f:
                        previous_output = json.load(f)

            regression, regression_desc = detect_regression(worker_output, previous_output)

            # Collect required fixes
            required_fixes = []
            if schema_errors:
                required_fixes.extend(schema_errors)
            if confidence_violations:
                required_fixes.extend(confidence_violations)
            if regression:
                required_fixes.append(f"Regression detected: {regression_desc}")
                required_fixes.append("Delta report required before proceeding")

            # Determine verdict
            verdict = determine_verdict(
                schema_valid, evidence_score, entropy_score,
                confidence_pass, regression, required_fixes
            )

    # Build QA output
    qa_output = {
        "qa_agent_id": AGENT_ID,
        "qa_agent_role": "Node QA Validator",
        "qa_model_family": qa_family,
        "worker_agent_id": worker_agent_id,
        "worker_agent_role": worker_agent_role,
        "worker_model_family": worker_family,
        "schema_validation": "PASS" if schema_valid else "FAIL",
        "evidence_validation_score": round(evidence_score, 1) if 'evidence_score' in locals() else 0,
        "entropy_score": round(entropy_score, 1) if 'entropy_score' in locals() else 0,
        "confidence_discipline": "PASS" if confidence_pass else "FAIL",
        "regression_detected": "YES" if regression else "NO",
        "verdict": verdict,
        "required_fixes": required_fixes if required_fixes else [],
        "data_sources_used": [worker_output_file],
        "assumptions": [
            f"Worker model: {worker_model} (family: {worker_family})",
            f"QA model: {qa_model if qa_model else 'BLOCKED'} (family: {qa_family})",
            "Model diversity enforced per QA-everywhere model"
        ],
        "handoff_summary": (
            f"Node QA Validation Complete:\n"
            f"- Worker: {worker_agent_role} ({worker_family})\n"
            f"- QA: {qa_model if qa_model else 'BLOCKED'} ({qa_family})\n"
            f"- Schema: {'PASS' if schema_valid else 'FAIL'}\n"
            f"- Evidence: {evidence_score:.1f}/100\n"
            f"- Entropy: {entropy_score:.1f}/100\n"
            f"- Confidence: {'PASS' if confidence_pass else 'FAIL'}\n"
            f"- Regression: {'YES' if regression else 'NO'}\n"
            f"- Verdict: {verdict}"
        )
    }

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = os.path.join(OUTPUT_DIR, f"agent_f1_node_qa_output_{worker_agent_role.replace(' ', '_')}_{timestamp}.json")

    with open(output_path, 'w') as f:
        json.dump(qa_output, f, indent=2)

    print(f"[{AGENT_ID}] QA Validation Complete:")
    print(f"  Verdict: {verdict}")
    print(f"  Schema: {'PASS' if schema_valid else 'FAIL'}")
    if 'evidence_score' in locals():
        print(f"  Evidence: {evidence_score:.1f}/100")
        print(f"  Entropy: {entropy_score:.1f}/100")
    print(f"[{AGENT_ID}] Output written to {output_path}")

    return output_path

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python3 agent_f1_node_qa_validator.py <worker_output_file> <worker_model> [available_models...]")
        print("Example: python3 agent_f1_node_qa_validator.py agent_a_output.json 'Claude Sonnet 4.5' 'GPT-4o' 'Gemini Pro'")
        sys.exit(1)

    worker_file = sys.argv[1]
    worker_model = sys.argv[2]
    available_models = sys.argv[3:] if len(sys.argv) > 3 else [
        "Claude Opus", "Claude Sonnet 4.5", "GPT-4o", "GPT-4", "Gemini 2.0 Flash", "Gemini Pro", "o1", "o1-preview"
    ]

    run_qa(worker_file, worker_model, available_models)
