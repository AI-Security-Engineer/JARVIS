import json
import os
import uuid
import glob
from datetime import datetime

# --- Configuration ---
INPUT_DIR = "/home/augustine/Cursor_Projects/JARVIS/Shared-Outputs/AppSec-Intelligence/data"
OUTPUT_DIR = "/home/augustine/Cursor_Projects/JARVIS/Shared-Outputs/AppSec-Intelligence/data"
AGENT_ID = f"agent-e-planning-{uuid.uuid4().hex[:8]}"

def load_latest_output(agent_prefix):
    files = glob.glob(os.path.join(INPUT_DIR, f"{agent_prefix}_output_*.json"))
    if not files:
        return None
    latest_file = max(files, key=os.path.getctime)
    with open(latest_file, 'r') as f:
        return json.load(f)

def run_agent():
    print(f"[{AGENT_ID}] generating plans...")

    data_d = load_latest_output("agent_d") # Risks

    triage = []
    plans = {
        "30_day": [],
        "60_day": [],
        "90_day": [],
        "180_day": []
    }

    if data_d:
        for r in data_d.get("risks_identified", []):
            if r["severity"] == "CRITICAL":
                triage.append({
                    "action": f"Remediate {r['risk_type']}: {r['description']}",
                    "owner": "AppSec Lead",
                    "urgency": "CRITICAL"
                })
            elif r["severity"] == "HIGH":
                 plans["30_day"].append(f"Address {r['risk_type']}")

        for opp in data_d.get("automation_opportunities", []):
            plans["60_day"].append(f"Implement: {opp['description']}")

    # Standard items
    plans["90_day"].append("Complete full migration of all legacy NCR assets")
    plans["180_day"].append("Achieve 100% automated AppSec governance")

    output = {
        "agent_id": AGENT_ID,
        "agent_role": "Planning",
        "immediate_triage": triage,
        "plans": plans,
        "handoff_summary": "Generated triage and 30/60/90 plans based on aggregated risk intelligence."
    }

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = os.path.join(OUTPUT_DIR, f"agent_e_output_{timestamp}.json")

    with open(output_path, 'w') as f:
        json.dump(output, f, indent=2)

    print(f"[{AGENT_ID}] Task Complete. Output written to {output_path}")
    return output_path

if __name__ == "__main__":
    run_agent()
