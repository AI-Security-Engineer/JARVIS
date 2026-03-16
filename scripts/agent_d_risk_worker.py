import json
import os
import uuid
import glob
from datetime import datetime

# --- Configuration ---
INPUT_DIR = "/home/augustine/Cursor_Projects/JARVIS/Shared-Outputs/AppSec-Intelligence/data"
OUTPUT_DIR = "/home/augustine/Cursor_Projects/JARVIS/Shared-Outputs/AppSec-Intelligence/data"
AGENT_ID = f"agent-d-risk-{uuid.uuid4().hex[:8]}"

def load_latest_output(agent_prefix):
    files = glob.glob(os.path.join(INPUT_DIR, f"{agent_prefix}_output_*.json"))
    if not files:
        return None
    latest_file = max(files, key=os.path.getctime)
    with open(latest_file, 'r') as f:
        return json.load(f)

def run_agent():
    print(f"[{AGENT_ID}] Aggregating intelligence...")

    data_a = load_latest_output("agent_a") # Email
    data_b = load_latest_output("agent_b") # GitHub
    data_c = load_latest_output("agent_c") # Atlassian

    risks = []
    automation_opps = []

    # 1. Analyze Email Risks (Agent A)
    if data_a:
        for r in data_a.get("risks_identified", []):
            if r == "ncr_dependency":
                risks.append({
                    "risk_type": "NCR Dependency",
                    "description": "Legacy NCR workflows detected in active email threads",
                    "severity": "HIGH",
                    "source": "Agent A (Email)"
                })
            elif r == "manual_process":
                risks.append({
                    "risk_type": "Manual Process",
                    "description": "Manual security reviews or approvals detected",
                    "severity": "CRITICAL",
                    "source": "Agent A (Email)"
                })
                # Auto-Opp
                automation_opps.append({
                    "description": "Automate Manual Security Review Handoffs",
                    "impacted_apps": data_a["findings"]["manual_processes"],
                    "expected_benefit": "Reduce SLA time and human error"
                })

    # 2. Analyze GitHub Risks (Agent B)
    if data_b:
        repo_risks = data_b.get("risks_identified", [])
        if "orphaned_repo" in repo_risks:
             risks.append({
                "risk_type": "Orphaned Repositories",
                "description": "Repositories identified without clear ownership",
                "severity": "HIGH",
                "source": "Agent B (GitHub)"
            })

        # Find High Confidence matches to suggest automation
        high_conf_repos = [r["repo_name"] for r in data_b["findings"]["repositories"] if r["confidence"] == "HIGH"]
        if high_conf_repos:
            automation_opps.append({
                "description": "Enforce Branch Protection on Known Repos",
                "impacted_apps": high_conf_repos,
                "expected_benefit": "Prevent unreviewed code from merging"
            })

    # 3. Analyze Atlassian Risks (Agent C)
    if data_c:
        if "dead_governance_path" in data_c.get("risks_identified", []):
            risks.append({
                "risk_type": "Dead Governance Path",
                "description": "Links to legacy NCR systems found in asset map",
                "severity": "MEDIUM",
                "source": "Agent C (Atlassian)"
            })

    output = {
        "agent_id": AGENT_ID,
        "agent_role": "Risk & Automation",
        "risks_identified": risks,
        "automation_opportunities": automation_opps,
        "handoff_summary": f"Aggregated {len(risks)} distinct risks and {len(automation_opps)} automation opportunities."
    }

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = os.path.join(OUTPUT_DIR, f"agent_d_output_{timestamp}.json")

    with open(output_path, 'w') as f:
        json.dump(output, f, indent=2)

    print(f"[{AGENT_ID}] Task Complete. Output written to {output_path}")
    return output_path

if __name__ == "__main__":
    run_agent()
