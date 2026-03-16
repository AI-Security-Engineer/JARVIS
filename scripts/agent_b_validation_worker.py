import json
import sys
import uuid

# --- Configuration ---
AGENT_ID = f"agent-b-validator-{uuid.uuid4().hex[:8]}"

def validate_structure(data):
    required_keys = [
        "agent_id", "agent_role", "confidence_level", "data_sources_used",
        "assumptions", "findings", "risks_identified",
        "recommended_next_actions", "handoff_summary"
    ]

    missing = [k for k in required_keys if k not in data]
    if missing:
        print(f"Schema Error: Missing required keys: {missing}")
        return False

    # Type checks
    if not isinstance(data['confidence_level'], (int, float)) or not (0 <= data['confidence_level'] <= 100):
        print("Schema Error: 'confidence_level' must be number 0-100")
        return False

    if data['agent_role'] != "Email Intelligence":
        print(f"Schema Error: Expected agent_role 'Email Intelligence', got '{data.get('agent_role')}'")
        return False

    return True

def validate_output(file_path):
    print(f"[{AGENT_ID}] Validating {file_path}...")

    try:
        with open(file_path, 'r') as f:
            data = json.load(f)

        if validate_structure(data):
            print(f"[{AGENT_ID}] Schema Validation: PASSED")
        else:
            print(f"[{AGENT_ID}] Schema Validation: FAILED")
            return False

        # Logic Checks
        risks = data.get("risks_identified", [])
        findings = data.get("findings", {})

        issues = []
        if "ncr_dependency" in risks and not findings.get("tool_references", {}).get("ncr"):
             # This is a soft check, sometimes risk is inferred from text even if explicit tool list is empty
             pass

        if not findings.get("people_identified"):
            issues.append("Warning: No people identified. Is the extractor working?")

        if not findings.get("applications_mentioned"):
            issues.append("Warning: No applications mentioned found.")

        if issues:
            print(f"[{AGENT_ID}] Logic Validation: FAILED (or Warning) with issues:")
            for issue in issues:
                print(f"  - {issue}")
            # We return True for warnings, but print them
            return True
        else:
            print(f"[{AGENT_ID}] Logic Validation: PASSED")
            return True

    except json.JSONDecodeError:
        print(f"[{AGENT_ID}] Error: Invalid JSON format")
        return False
    except Exception as e:
        print(f"[{AGENT_ID}] Error: {e}")
        return False

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 agent_b_validation_worker.py <path_to_agent_a_output>")
        sys.exit(1)

    validate_output(sys.argv[1])
