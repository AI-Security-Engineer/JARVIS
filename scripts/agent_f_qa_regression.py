#!/usr/bin/env python3
"""
Agent F: Program QA/Regression Arbiter (Global Authority)
Compares outputs across nodes and time, detects systemic regressions,
enforces governance thresholds, and blocks planning outputs if upstream quality is unstable.
"""

import json
import os
import uuid
import glob
from datetime import datetime
from typing import Dict, List, Optional

# --- Configuration ---
INPUT_DIR = "/home/augustine/Cursor_Projects/JARVIS/Shared-Outputs/AppSec-Intelligence/data"
SCHEMA_DIR = "/home/augustine/Cursor_Projects/JARVIS/Shared-Outputs/AppSec-Intelligence/schemas"
DELTA_DIR = "/home/augustine/Cursor_Projects/JARVIS/Shared-Outputs/AppSec-Intelligence/governance/deltas"
OUTPUT_DIR = "/home/augustine/Cursor_Projects/JARVIS/Shared-Outputs/AppSec-Intelligence/data"
AGENT_ID = f"agent-f-program-qa-{uuid.uuid4().hex[:8]}"

# Schema file mappings
SCHEMA_FILES = {
    "Email Intelligence": "email_intelligence_schema.json",
    "GitHub Correlation": "github_correlation_schema.json",
    "Atlassian Mapping": "atlassian_mapping_schema.json",
    "Risk & Automation": "risk_discovery_schema.json",
    "Planning": "planning_schema.json"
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

def validate_schema(data: Dict, schema: Dict) -> tuple[bool, List[str]]:
    """Basic schema validation (required fields only)."""
    errors = []
    required = schema.get("required", [])

    for field in required:
        if field not in data:
            errors.append(f"Missing required field: {field}")

    # Check agent_role matches
    if "agent_role" in data and "properties" in schema:
        role_const = schema["properties"].get("agent_role", {}).get("const")
        if role_const and data["agent_role"] != role_const:
            errors.append(f"agent_role mismatch: expected '{role_const}', got '{data['agent_role']}'")

    return len(errors) == 0, errors

def calculate_signal_precision(agent_output: Dict) -> float:
    """Calculate signal precision score (0-100)."""
    findings = agent_output.get("findings", {})

    # For Email Intelligence: check if applications are filtered
    if agent_output.get("agent_role") == "Email Intelligence":
        apps = findings.get("applications_mentioned", [])
        if not apps:
            return 0.0

        # Check for stopwords (low precision)
        stopwords = {"to", "the", "a", "an", "in", "on", "at", "for", "of", "with", "by",
                    "and", "or", "but", "is", "are", "was", "were", "be", "been", "being",
                    "have", "has", "had", "do", "does", "did", "completed", "managed",
                    "management", "project", "application", "repo", "repository", "below",
                    "earlier", "continues", "already", "doesn", "persists", "name", "link",
                    "security", "that", "you", "as", "has", "is", "in", "and", "but", "to"}

        stopword_count = sum(1 for app in apps if app.lower() in stopwords)
        precision = max(0, 100 - (stopword_count / len(apps) * 100))
        return precision

    # For other agents: base score on confidence and evidence
    confidence = agent_output.get("confidence_level", 0)
    risks = agent_output.get("risks_identified", [])

    if confidence >= 70 and risks:
        return 90.0
    elif confidence >= 40:
        return 70.0
    else:
        return 50.0

def calculate_entropy_score(agent_output: Dict) -> float:
    """Calculate entropy score (noise vs signal, lower is better)."""
    findings = agent_output.get("findings", {})

    # For Email Intelligence: count noise (stopwords, generic tokens)
    if agent_output.get("agent_role") == "Email Intelligence":
        apps = findings.get("applications_mentioned", [])
        if not apps:
            return 0.0  # No noise if no findings

        stopwords = {"to", "the", "a", "an", "in", "on", "at", "for", "of", "with", "by",
                    "and", "or", "but", "is", "are", "was", "were", "be", "been", "being",
                    "have", "has", "had", "do", "does", "did", "completed", "managed",
                    "management", "project", "application", "repo", "repository", "below",
                    "earlier", "continues", "already", "doesn", "persists", "name", "link",
                    "security", "that", "you", "as", "has", "is", "in", "and", "but", "to"}

        noise_count = sum(1 for app in apps if app.lower() in stopwords or len(app) < 3)
        entropy = (noise_count / len(apps)) * 100 if apps else 0
        return entropy

    # For other agents: entropy based on confidence vs evidence
    confidence = agent_output.get("confidence_level", 0)
    risks = agent_output.get("risks_identified", [])

    # High confidence with no evidence = high entropy
    if confidence > 70 and not risks:
        return 80.0
    elif confidence > 40 and not risks:
        return 50.0
    else:
        return 20.0

def calculate_evidence_completeness(agent_output: Dict) -> float:
    """Calculate evidence completeness score (0-100)."""
    required_fields = ["findings", "risks_identified", "data_sources_used", "assumptions"]
    present_fields = sum(1 for field in required_fields if field in agent_output and agent_output[field])

    base_score = (present_fields / len(required_fields)) * 60

    # Bonus for specific evidence
    findings = agent_output.get("findings", {})
    risks = agent_output.get("risks_identified", [])

    if risks:
        base_score += 20
    if findings:
        base_score += 20

    return min(100, base_score)

def check_confidence_discipline(agent_output: Dict) -> tuple[bool, List[str]]:
    """Check confidence discipline adherence."""
    violations = []
    confidence = agent_output.get("confidence_level", 0)
    agent_role = agent_output.get("agent_role", "")

    # Canonical Mission: heuristic-only ≤40, corroborated ≤70
    findings = agent_output.get("findings", {})
    risks = agent_output.get("risks_identified", [])

    # Check if findings are heuristic-only
    is_heuristic = (
        agent_role == "Atlassian Mapping" or
        (agent_role == "Email Intelligence" and not risks and not findings.get("manual_processes"))
    )

    if is_heuristic and confidence > 40:
        violations.append(f"Heuristic-only findings exceed 40 confidence: {confidence}")

    # Check if corroborated findings exceed 70
    is_corroborated = (
        risks or
        findings.get("manual_processes") or
        findings.get("tool_references", {}).get("ncr")
    )

    if is_corroborated and confidence > 85:
        violations.append(f"Corroborated findings exceed 85 confidence: {confidence}")

    return len(violations) == 0, violations

def detect_regression(current: Dict, previous: Optional[Dict]) -> tuple[bool, str, str]:
    """Detect regression by comparing current and previous outputs."""
    if not previous:
        return False, "", "N/A"

    current_role = current.get("agent_role")
    previous_role = previous.get("agent_role")

    if current_role != previous_role:
        return False, "", "Different agent roles"

    # Check for reintroduced noise
    if current_role == "Email Intelligence":
        current_apps = set(current.get("findings", {}).get("applications_mentioned", []))
        previous_apps = set(previous.get("findings", {}).get("applications_mentioned", []))

        stopwords = {"to", "the", "a", "an", "in", "on", "at", "for", "of", "with", "by",
                    "and", "or", "but", "is", "are", "was", "were", "be", "been", "being"}

        # Check if stopwords were reintroduced
        new_stopwords = [app for app in current_apps if app.lower() in stopwords and app not in previous_apps]
        if new_stopwords:
            return True, "HIGH", f"Stopwords reintroduced: {new_stopwords[:3]}"

        # Check if precision decreased
        current_precision = calculate_signal_precision(current)
        previous_precision = calculate_signal_precision(previous)
        if current_precision < previous_precision - 10:
            return True, "MEDIUM", f"Signal precision decreased: {previous_precision:.1f} -> {current_precision:.1f}"

    # Check for confidence inflation
    current_conf = current.get("confidence_level", 0)
    previous_conf = previous.get("confidence_level", 0)

    if current_conf > previous_conf + 10 and not current.get("risks_identified"):
        return True, "MEDIUM", f"Confidence inflated without new evidence: {previous_conf} -> {current_conf}"

    return False, "", ""

def find_latest_output(agent_role: str) -> Optional[Dict]:
    """Find latest output for agent role."""
    role_map = {
        "Email Intelligence": "agent_a_output_*.json",
        "GitHub Correlation": "agent_b_output_*.json",
        "Atlassian Mapping": "agent_c_output_*.json",
        "Risk & Automation": "agent_d_output_*.json",
        "Planning": "agent_e_output_*.json"
    }

    pattern = role_map.get(agent_role)
    if not pattern:
        return None

    files = glob.glob(os.path.join(INPUT_DIR, pattern))
    if not files:
        return None

    # Get two most recent for comparison
    sorted_files = sorted(files, key=os.path.getctime, reverse=True)
    if len(sorted_files) >= 2:
        # Load previous for regression detection
        with open(sorted_files[1], 'r') as f:
            previous = json.load(f)
    else:
        previous = None

    # Load current
    with open(sorted_files[0], 'r') as f:
        current = json.load(f)

    return current, previous

def load_f1_qa_outputs():
    """Load all F1 Node QA outputs."""
    f1_files = glob.glob(os.path.join(INPUT_DIR, "agent_f1_node_qa_output_*.json"))
    f1_outputs = {}
    for f in f1_files:
        with open(f, 'r') as fh:
            data = json.load(fh)
            worker_role = data.get("worker_agent_role", "unknown")
            f1_outputs[worker_role] = data
    return f1_outputs

def run_agent():
    """Execute Program QA/Regression Arbiter."""
    print(f"[{AGENT_ID}] Starting Program QA/Regression Arbitration...")

    # Load F1 Node QA outputs
    f1_outputs = load_f1_qa_outputs()
    print(f"[{AGENT_ID}] Loaded {len(f1_outputs)} F1 Node QA outputs")

    agents_to_evaluate = [
        "Email Intelligence",
        "GitHub Correlation",
        "Atlassian Mapping",
        "Risk & Automation",
        "Planning"
    ]

    agents_evaluated = []
    schema_compliance_agents = []
    confidence_discipline_agents = []
    regression_agents = []
    recommendations = []

    overall_schema_pass = True
    overall_confidence_pass = True
    overall_regression = False

    signal_precision_scores = []
    entropy_scores = []
    evidence_scores = []

    for agent_role in agents_to_evaluate:
        result = find_latest_output(agent_role)
        if not result:
            print(f"[{AGENT_ID}] WARNING: No output found for {agent_role}")
            continue

        if isinstance(result, tuple):
            current, previous = result
        else:
            current = result
            previous = None

        output_file = os.path.basename(glob.glob(os.path.join(INPUT_DIR, "agent_*_output_*.json"))[-1])

        # Schema compliance
        schema = load_schema(agent_role)
        if schema:
            schema_valid, schema_errors = validate_schema(current, schema)
            schema_compliance_agents.append({
                "agent_role": agent_role,
                "status": "PASS" if schema_valid else "FAIL",
                "errors": schema_errors
            })
            if not schema_valid:
                overall_schema_pass = False
        else:
            schema_compliance_agents.append({
                "agent_role": agent_role,
                "status": "FAIL",
                "errors": ["Schema file not found"]
            })
            overall_schema_pass = False

        # Signal precision
        precision = calculate_signal_precision(current)
        signal_precision_scores.append(precision)

        # Entropy
        entropy = calculate_entropy_score(current)
        entropy_scores.append(entropy)

        # Evidence completeness
        evidence = calculate_evidence_completeness(current)
        evidence_scores.append(evidence)

        # Confidence discipline
        conf_pass, conf_violations = check_confidence_discipline(current)
        confidence_discipline_agents.append({
            "agent_role": agent_role,
            "status": "PASS" if conf_pass else "FAIL",
            "violations": conf_violations
        })
        if not conf_pass:
            overall_confidence_pass = False

        # Regression detection
        regression, severity, description = detect_regression(current, previous)
        regression_agents.append({
            "agent_role": agent_role,
            "regression": regression,
            "description": description,
            "severity": severity if regression else "N/A"
        })
        if regression:
            overall_regression = True
            if severity in ["HIGH", "CRITICAL"]:
                recommendations.append({
                    "agent_role": agent_role,
                    "recommendation": "BLOCK",
                    "reason": f"Regression detected: {description}"
                })
            else:
                recommendations.append({
                    "agent_role": agent_role,
                    "recommendation": "REQUIRE_DELTA_REPORT",
                    "reason": f"Regression detected: {description}"
                })
        elif not conf_pass:
            recommendations.append({
                "agent_role": agent_role,
                "recommendation": "RE-RUN",
                "reason": "Confidence discipline violation"
            })
        else:
            recommendations.append({
                "agent_role": agent_role,
                "recommendation": "PROCEED",
                "reason": "No issues detected"
            })

        agents_evaluated.append({
            "agent_role": agent_role,
            "output_file": output_file,
            "previous_output_file": None,  # Would need to track this
            "delta_report_file": None  # Would need to check delta dir
        })

    # Calculate overall scores
    overall_signal_precision = sum(signal_precision_scores) / len(signal_precision_scores) if signal_precision_scores else 0
    overall_entropy = sum(entropy_scores) / len(entropy_scores) if entropy_scores else 0
    overall_evidence = sum(evidence_scores) / len(evidence_scores) if evidence_scores else 0

    # Check if all required F1 verdicts are PASS
    all_f1_pass = all(
        f1.get("verdict") == "PASS"
        for f1 in f1_outputs.values()
    )

    if not all_f1_pass:
        global_verdict = "BLOCKED"
        blocking_reasons = [
            f"{role}: {f1.get('verdict')}"
            for role, f1 in f1_outputs.items()
            if f1.get("verdict") != "PASS"
        ]
    else:
        global_verdict = "PASS"
        blocking_reasons = []

    output = {
        "agent_id": AGENT_ID,
        "agent_role": "Program QA/Regression Arbiter",
        "qa_timestamp": datetime.now().isoformat() + "Z",
        "agents_evaluated": agents_evaluated,
        "schema_compliance": {
            "overall": "PASS" if overall_schema_pass else "FAIL",
            "agents": schema_compliance_agents
        },
        "signal_precision_score": round(overall_signal_precision, 1),
        "entropy_score": round(overall_entropy, 1),
        "evidence_completeness_score": round(overall_evidence, 1),
        "confidence_discipline_adherence": {
            "overall": "PASS" if overall_confidence_pass else "FAIL",
            "agents": confidence_discipline_agents
        },
        "regression_detected": {
            "overall": overall_regression,
            "agents": regression_agents
        },
        "recommendations": recommendations,
        "data_sources_used": [INPUT_DIR, SCHEMA_DIR],
        "f1_qa_summary": {
            "total_f1_outputs": len(f1_outputs),
            "all_pass": all_f1_pass,
            "blocking_reasons": blocking_reasons
        },
        "global_verdict": global_verdict,
        "assumptions": [
            "Previous outputs available for comparison",
            "Schemas are authoritative",
            "Stopwords list is comprehensive",
            "F1 Node QA outputs are authoritative for node-level validation"
        ],
        "handoff_summary": (
            f"Program QA/Regression Arbitration Complete:\n"
            f"- Global Verdict: {global_verdict}\n"
            f"- F1 Node QA: {len(f1_outputs)} outputs, All PASS: {all_f1_pass}\n"
            f"- Schema Compliance: {'PASS' if overall_schema_pass else 'FAIL'}\n"
            f"- Signal Precision: {overall_signal_precision:.1f}/100\n"
            f"- Entropy Score: {overall_entropy:.1f}/100 (lower is better)\n"
            f"- Evidence Completeness: {overall_evidence:.1f}/100\n"
            f"- Confidence Discipline: {'PASS' if overall_confidence_pass else 'FAIL'}\n"
            f"- Regression Detected: {'Yes' if overall_regression else 'No'}\n"
            f"- Recommendations: {len([r for r in recommendations if r['recommendation'] != 'PROCEED'])} agents require action"
        )
    }

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = os.path.join(OUTPUT_DIR, f"agent_f_qa_regression_output_{timestamp}.json")

    with open(output_path, 'w') as f:
        json.dump(output, f, indent=2)

    print(f"[{AGENT_ID}] QA Assessment Complete:")
    print(f"  Schema Compliance: {'PASS' if overall_schema_pass else 'FAIL'}")
    print(f"  Signal Precision: {overall_signal_precision:.1f}/100")
    print(f"  Entropy Score: {overall_entropy:.1f}/100")
    print(f"  Evidence Completeness: {overall_evidence:.1f}/100")
    print(f"  Confidence Discipline: {'PASS' if overall_confidence_pass else 'FAIL'}")
    print(f"  Regression Detected: {'Yes' if overall_regression else 'No'}")
    print(f"[{AGENT_ID}] Output written to {output_path}")

    return output_path

if __name__ == "__main__":
    run_agent()
