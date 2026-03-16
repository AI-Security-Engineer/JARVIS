#!/usr/bin/env python3
"""
Signal Quality Gate Agent
Pre-Agent B control point to prevent low-signal data from cascading.
"""

import json
import os
import uuid
import glob
from datetime import datetime

# --- Configuration ---
INPUT_DIR = "/home/augustine/Cursor_Projects/JARVIS/Shared-Outputs/AppSec-Intelligence/data"
SCHEMA_DIR = "/home/augustine/Cursor_Projects/JARVIS/Shared-Outputs/AppSec-Intelligence/schemas"
OUTPUT_DIR = "/home/augustine/Cursor_Projects/JARVIS/Shared-Outputs/AppSec-Intelligence/data"
AGENT_ID = f"agent-gate-{uuid.uuid4().hex[:8]}"

# Stopwords that MUST be rejected
STOPWORDS = {
    "to", "the", "a", "an", "in", "on", "at", "for", "of", "with", "by",
    "and", "or", "but", "is", "are", "was", "were", "be", "been", "being",
    "have", "has", "had", "do", "does", "did", "completed", "managed",
    "management", "project", "application", "repo", "repository", "below",
    "earlier", "continues", "already", "doesn", "persists", "name", "link",
    "security", "that", "you", "as", "has", "is", "in", "and", "but", "to",
    "the", "a", "an", "for", "of", "with", "by", "or", "on", "at", "from",
    "up", "about", "into", "through", "during", "including", "against",
    "among", "throughout", "despite", "towards", "upon", "concerning",
    "Project", "application", "management", "Security", "Link", "name"
}

def load_latest_agent_a_output():
    """Load the most recent Agent A output."""
    files = glob.glob(os.path.join(INPUT_DIR, "agent_a_output_*.json"))
    if not files:
        return None
    latest_file = max(files, key=os.path.getctime)
    print(f"[{AGENT_ID}] Loading Agent A output from {latest_file}")
    with open(latest_file, 'r') as f:
        return json.load(f)

def assess_application_quality(applications):
    """Assess application signal quality."""
    if not applications:
        return "INSUFFICIENT", []

    # Filter out stopwords and generic tokens
    rejected = {
        "stopwords": [],
        "generic_tokens": [],
        "single_occurrence": []
    }
    accepted = []

    # Count occurrences (simplified: assume each entry is unique mention)
    # In real implementation, would need to track across emails
    app_counts = {}
    for app in applications:
        app_lower = app.lower().strip()
        if app_lower in STOPWORDS:
            rejected["stopwords"].append(app)
        elif len(app) < 3:
            rejected["generic_tokens"].append(app)
        else:
            app_counts[app] = app_counts.get(app, 0) + 1
            accepted.append(app)

    # Remove single-occurrence if we had occurrence tracking
    # For now, accept all non-stopword applications

    if not accepted:
        return "INSUFFICIENT", rejected

    # Check if any are proper nouns (capitalized, multi-word, or known patterns)
    proper_nouns = [a for a in accepted if (
        a[0].isupper() and len(a.split()) > 1
    ) or any(c.isupper() for c in a[1:])]

    if len(accepted) >= 3 and len(proper_nouns) >= 2:
        return "HIGH", rejected
    elif len(accepted) >= 2:
        return "MEDIUM", rejected
    else:
        return "LOW", rejected

def assess_people_quality(people):
    """Assess people signal quality."""
    if not people:
        return "INSUFFICIENT"

    # Filter out system accounts
    real_people = []
    for p in people:
        if isinstance(p, str):
            # Check if it's a system account
            if "noreply@" in p.lower() or "service-now.com" in p.lower():
                continue
            # Check if it has email format
            if "<" in p and ">" in p and "@" in p:
                real_people.append(p)
            elif "@" in p:
                real_people.append(p)

    if len(real_people) >= 5:
        return "HIGH"
    elif len(real_people) >= 3:
        return "MEDIUM"
    elif len(real_people) >= 1:
        return "LOW"
    else:
        return "INSUFFICIENT"

def calculate_signal_quality_score(app_quality, people_quality, findings):
    """Calculate overall signal quality score."""
    app_scores = {"HIGH": 100, "MEDIUM": 60, "LOW": 30, "INSUFFICIENT": 0}
    people_scores = {"HIGH": 100, "MEDIUM": 60, "LOW": 30, "INSUFFICIENT": 0}

    app_score = app_scores.get(app_quality, 0)
    people_score = people_scores.get(people_quality, 0)

    # Process score: manual processes = 100, NCR references = 50, neither = 0
    process_score = 0
    if findings.get("manual_processes"):
        process_score = 100
    elif findings.get("tool_references", {}).get("ncr"):
        process_score = 50

    total = (app_score * 0.5) + (people_score * 0.3) + (process_score * 0.2)
    return int(total)

def run_agent():
    """Execute Signal Quality Gate Agent."""
    print(f"[{AGENT_ID}] Starting Signal Quality Gate assessment...")

    agent_a_data = load_latest_agent_a_output()
    if not agent_a_data:
        print(f"[{AGENT_ID}] ERROR: No Agent A output found. BLOCKED.")
        return None

    # Validate Agent A output structure
    required_fields = ["findings", "risks_identified"]
    for field in required_fields:
        if field not in agent_a_data:
            print(f"[{AGENT_ID}] ERROR: Agent A output missing required field '{field}'. BLOCKED.")
            return None

    findings = agent_a_data.get("findings", {})
    applications = findings.get("applications_mentioned", [])
    people = findings.get("people_identified", [])

    # Assess quality
    app_quality, rejected_apps = assess_application_quality(applications)
    people_quality = assess_people_quality(people)

    # Calculate score
    signal_score = calculate_signal_quality_score(app_quality, people_quality, findings)

    # Determine if safe to proceed
    safe_to_proceed = (
        signal_score >= 50 and
        app_quality in ["HIGH", "MEDIUM"] and
        people_quality in ["HIGH", "MEDIUM"]
    )

    # Generate blocking reasons
    blocking_reasons = []
    if not safe_to_proceed:
        if app_quality == "INSUFFICIENT":
            blocking_reasons.append(f"Application signal quality is INSUFFICIENT: {len(applications)} applications found, all rejected as stopwords/generic tokens")
        if people_quality == "INSUFFICIENT":
            blocking_reasons.append(f"People signal quality is INSUFFICIENT: {len(people)} people found, all are system accounts or invalid")
        if signal_score < 50:
            blocking_reasons.append(f"Signal quality score below threshold: {signal_score} < 50")

    # Determine recommended next agent
    if safe_to_proceed:
        recommended = "Agent B (GitHub Correlation)"
    elif signal_score >= 30:
        recommended = "STOP"
    else:
        recommended = "BLOCKED"

    # Build accepted entities
    accepted_apps = [a for a in applications if a.lower() not in STOPWORDS and len(a) >= 3]
    accepted_people = [p for p in people if "noreply@" not in p.lower() and "service-now.com" not in p.lower()]

    output = {
        "agent_id": AGENT_ID,
        "agent_role": "Signal Quality Gate",
        "signal_quality_score": signal_score,
        "application_signal_quality": app_quality,
        "people_signal_quality": people_quality,
        "safe_to_proceed": safe_to_proceed,
        "blocking_reasons": blocking_reasons,
        "recommended_next_agent": recommended,
        "data_sources_used": [agent_a_data.get("data_sources_used", [])],
        "assumptions": [
            "Agent A output is authoritative",
            "Stopwords list is comprehensive",
            "Single-occurrence tracking requires email-level analysis (not implemented)"
        ],
        "rejected_entities": rejected_apps,
        "accepted_entities": {
            "applications": accepted_apps,
            "people": accepted_people
        },
        "handoff_summary": (
            f"Signal Quality Gate Assessment:\n"
            f"- Overall Score: {signal_score}/100\n"
            f"- Application Quality: {app_quality}\n"
            f"- People Quality: {people_quality}\n"
            f"- Safe to Proceed: {safe_to_proceed}\n"
            f"- Blocking Reasons: {len(blocking_reasons)} ({', '.join(blocking_reasons) if blocking_reasons else 'None'})\n"
            f"- Recommended Action: {recommended}\n"
            f"- Rejected Entities: {len(rejected_apps.get('stopwords', []))} stopwords, {len(rejected_apps.get('generic_tokens', []))} generic tokens\n"
            f"- Accepted Entities: {len(accepted_apps)} applications, {len(accepted_people)} people"
        )
    }

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = os.path.join(OUTPUT_DIR, f"agent_gate_output_{timestamp}.json")

    with open(output_path, 'w') as f:
        json.dump(output, f, indent=2)

    print(f"[{AGENT_ID}] Assessment complete:")
    print(f"  Signal Quality Score: {signal_score}/100")
    print(f"  Application Quality: {app_quality}")
    print(f"  People Quality: {people_quality}")
    print(f"  Safe to Proceed: {safe_to_proceed}")
    if blocking_reasons:
        print(f"  Blocking Reasons: {', '.join(blocking_reasons)}")
    print(f"[{AGENT_ID}] Output written to {output_path}")

    return output_path

if __name__ == "__main__":
    run_agent()
