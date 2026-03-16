import json
import os
import uuid
import glob
from datetime import datetime
from difflib import get_close_matches

# --- Configuration ---
INPUT_DIR = "/home/augustine/Cursor_Projects/JARVIS/Shared-Outputs/AppSec-Intelligence/data"
REPO_INVENTORY_PATH = "/home/augustine/Cursor_Projects/JARVIS/Projects/GitHub-MCP-Server/repository-inventory/outputs/repository_inventory_20251221_063105.json"
OUTPUT_DIR = "/home/augustine/Cursor_Projects/JARVIS/Shared-Outputs/AppSec-Intelligence/data"
AGENT_ID = f"agent-b-github-{uuid.uuid4().hex[:8]}"

def load_latest_email_findings():
    files = glob.glob(os.path.join(INPUT_DIR, "agent_a_output_*.json"))
    if not files:
        return None
    latest_file = max(files, key=os.path.getctime)
    print(f"[{AGENT_ID}] Loading email findings from {latest_file}")
    with open(latest_file, 'r') as f:
        return json.load(f)

def load_repo_inventory():
    print(f"[{AGENT_ID}] Loading repo inventory form {REPO_INVENTORY_PATH}")
    with open(REPO_INVENTORY_PATH, 'r') as f:
        data = json.load(f)
        return data.get("repositories", [])

def assess_application_signal_quality(applications):
    """Assess if application signals are sufficient per Canonical Mission HARD RULE."""
    if not applications:
        return "INSUFFICIENT", "No applications found"

    # Stopwords that MUST be rejected
    stopwords = {"to", "the", "a", "an", "in", "on", "at", "for", "of", "with", "by",
                "and", "or", "but", "is", "are", "was", "were", "be", "been", "being",
                "have", "has", "had", "do", "does", "did", "completed", "managed",
                "management", "project", "application", "repo", "repository", "below",
                "earlier", "continues", "already", "doesn", "persists", "name", "link",
                "security", "that", "you", "as", "has", "is", "in", "and", "but", "to",
                "the", "a", "an", "for", "of", "with", "by", "or", "on", "at", "from",
                "up", "about", "into", "through", "during", "including", "against",
                "among", "throughout", "despite", "towards", "upon", "concerning",
                "Project", "application", "management", "Security", "Link", "name"}

    # Filter out stopwords
    valid_apps = [a for a in applications if a.lower() not in stopwords and len(a) >= 3]

    if not valid_apps:
        return "INSUFFICIENT", "All applications are stopwords or generic tokens"

    # Check if any are proper nouns or hyphenated systems
    proper_nouns = [a for a in valid_apps if a[0].isupper() or "-" in a]

    if len(valid_apps) >= 3 and len(proper_nouns) >= 2:
        return "HIGH", None
    elif len(valid_apps) >= 2:
        return "MEDIUM", None
    elif len(valid_apps) >= 1:
        return "LOW", None
    else:
        return "INSUFFICIENT", "Insufficient valid applications after filtering"

def run_agent():
    email_data = load_latest_email_findings()
    if not email_data:
        print(f"[{AGENT_ID}] ERROR: No email findings found. BLOCKED.")
        return None

    repo_data = load_repo_inventory()

    # Extract signals from Email Agent
    email_people = email_data["findings"]["people_identified"]
    email_apps = email_data["findings"]["applications_mentioned"]

    # CANONICAL MISSION HARD RULE: If application signal quality is low, return NO FINDINGS
    app_quality, quality_reason = assess_application_signal_quality(email_apps)

    if app_quality == "INSUFFICIENT":
        print(f"[{AGENT_ID}] Application signal quality is INSUFFICIENT: {quality_reason}")
        print(f"[{AGENT_ID}] Per Canonical Mission HARD RULE: Returning INSUFFICIENT SIGNAL")

        output = {
            "agent_id": AGENT_ID,
            "agent_role": "GitHub Correlation",
            "confidence_level": 0,
            "data_sources_used": [REPO_INVENTORY_PATH, "Agent A Output"],
            "assumptions": ["Application signal quality insufficient per Canonical Mission"],
            "findings": {
                "repositories": []
            },
            "risks_identified": ["insufficient_signal"],
            "recommended_next_actions": [
                "Improve Agent A application extraction",
                "Re-run Agent A with stricter filtering"
            ],
            "handoff_summary": f"INSUFFICIENT SIGNAL: Application signal quality is INSUFFICIENT ({quality_reason}). Per Canonical Mission HARD RULE, no findings returned."
        }

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = os.path.join(OUTPUT_DIR, f"agent_b_output_{timestamp}.json")
        with open(output_path, 'w') as f:
            json.dump(output, f, indent=2)
        print(f"[{AGENT_ID}] Output written to {output_path}")
        return output_path

    # Helper: Clean email addresses
    # "Name <email>" -> "email"
    cleaned_emails = []
    for p in email_people:
        if "<" in p and ">" in p:
            cleaned_emails.append(p.split("<")[1].strip(">").lower())
        else:
            cleaned_emails.append(p.lower())

    print(f"[{AGENT_ID}] Application signal quality: {app_quality}. Proceeding with correlation...")
    print(f"[{AGENT_ID}] Searching across {len(repo_data)} repositories...")

    findings = {
        "repositories": []
    }
    risks = set()

    # 1. Match Apps to Repos (Fuzzy) - but only if signal quality is sufficient
    # Map repo name key -> "repository_name"
    repo_names = [r.get("repository_name") for r in repo_data if r.get("repository_name")]

    # Filter out stopwords before matching
    stopwords = {"to", "the", "a", "an", "in", "on", "at", "for", "of", "with", "by",
                "and", "or", "but", "is", "are", "was", "were", "be", "been", "being",
                "have", "has", "had", "do", "does", "did", "completed", "managed",
                "management", "project", "application", "repo", "repository", "below",
                "earlier", "continues", "already", "doesn", "persists", "name", "link",
                "security", "that", "you", "as", "has", "is", "in", "and", "but", "to",
                "the", "a", "an", "for", "of", "with", "by", "or", "on", "at", "from",
                "up", "about", "into", "through", "during", "including", "against",
                "among", "throughout", "despite", "towards", "upon", "concerning",
                "Project", "application", "management", "Security", "Link", "name"}

    valid_apps = [a for a in email_apps if a.lower() not in stopwords and len(a) >= 3]

    # HARD RULE: Do not force fuzzy matches if signal quality is low
    if app_quality == "LOW":
        print(f"[{AGENT_ID}] Signal quality is LOW. Skipping fuzzy matching to avoid false correlations.")
    else:
        for app in valid_apps:
            # Direct or close match (only if signal quality is MEDIUM or HIGH)
            matches = get_close_matches(app, repo_names, n=1, cutoff=0.7)  # Higher threshold
            if matches:
                repo_name = matches[0]
                # Find full repo details
                repo_detail = next((r for r in repo_data if r.get("repository_name") == repo_name), None)

                findings["repositories"].append({
                    "repo_name": repo_name,
                    "inferred_application": app,
                    "contributors": [],
                    "owning_team": repo_detail.get("department", "Unknown") if repo_detail else "Unknown",
                    "confidence": "MEDIUM",
                    "match_reason": f"Fuzzy match with email mention '{app}' (signal quality: {app_quality})"
                })

    # 2. Match People to Repos (Ownership)
    for r in repo_data:
        repo_email = r.get("email", "").lower() if r.get("email") else ""
        repo_name = r.get("repository_name")
        if repo_email and repo_email in cleaned_emails:
            findings["repositories"].append({
                "repo_name": repo_name,
                "inferred_application": repo_name,
                "contributors": [repo_email],
                "owning_team": r.get("department", "Unknown"),
                "confidence": "HIGH",
                "match_reason": f"Repo contact email matches identified person '{repo_email}'"
            })

    # Deduplicate findings
    unique_repos = {r["repo_name"]: r for r in findings["repositories"]}.values()
    findings["repositories"] = list(unique_repos)

    if not findings["repositories"]:
        risks.add("no_appsec_signals")

    # Check for Orphaned Repos (High Risk)
    for r in findings["repositories"]:
        repo_detail = next((rd for rd in repo_data if rd.get("repository_name") == r["repo_name"]), None)
        # Check if 'email' field is missing/null in inventory
        if repo_detail and not repo_detail.get("email"):
             risks.add("orphaned_repo")

    # CANONICAL MISSION: Confidence discipline - corroborated findings may exceed 70 but must not exceed 85
    # Calculate base confidence
    base_confidence = 50
    if findings["repositories"]:
        high_conf_count = len([r for r in findings["repositories"] if r.get("confidence") == "HIGH"])
        if high_conf_count > 0:
            base_confidence = 80  # High-confidence matches found
        else:
            base_confidence = 60  # Only medium-confidence matches

    # Cap at 85 per Canonical Mission HARD RULE
    final_confidence = min(base_confidence, 85)

    output = {
        "agent_id": AGENT_ID,
        "agent_role": "GitHub Correlation",
        "confidence_level": final_confidence,
        "data_sources_used": [REPO_INVENTORY_PATH, "Agent A Output"],
        "assumptions": [
            "Repo inventory 'email' field represents ownership",
            "Confidence capped at 85 per Canonical Mission HARD RULE for corroborated findings"
        ],
        "findings": findings,
        "risks_identified": list(risks),
        "recommended_next_actions": [
            "Verify ownership of matched repositories via Jira",
            "Investigate 'orphaned' repositories"
        ],
        "handoff_summary": f"Correlated email signals to {len(findings['repositories'])} repositories. Found {len([r for r in findings['repositories'] if r['confidence'] == 'HIGH'])} high-confidence matches. Confidence: {final_confidence} (capped at 85 per Canonical Mission)."
    }

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = os.path.join(OUTPUT_DIR, f"agent_b_output_{timestamp}.json")

    with open(output_path, 'w') as f:
        json.dump(output, f, indent=2)

    print(f"[{AGENT_ID}] Task Complete. Output written to {output_path}")
    return output_path

if __name__ == "__main__":
    run_agent()
