#!/usr/bin/env python3
"""
Build Model-Family Registry
Inventories models on each node, classifies into families, and creates authoritative registry.
"""

import json
import os
import sys
from datetime import datetime
from typing import Dict, Tuple

# Import model family detector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model_family_detector import detect_model_family

# --- Configuration ---
OUTPUT_DIR = "/home/augustine/Cursor_Projects/JARVIS/Shared-Outputs/AppSec-Intelligence/governance"
SCHEMA_DIR = "/home/augustine/Cursor_Projects/JARVIS/Shared-Outputs/AppSec-Intelligence/schemas"

def classify_model(model_name: str) -> Tuple[str, str]:
    """Classify model into family."""
    return detect_model_family(model_name)

def assign_role_suitability(model_name: str, model_family: str) -> Dict[str, bool]:
    """Assign role suitability flags."""
    model_lower = model_name.lower()

    # Default: most models can work
    can_worker = True
    can_qa = True
    can_executive = True

    # QA suitability: prefer stable, distinct-family models
    # Executive: prefer models known for consistent business prose
    if model_family == "Unknown":
        can_qa = False  # Don't use unknown models for QA
        can_executive = False

    # Notes for later tuning
    notes = ""
    if "preview" in model_lower or "beta" in model_lower:
        notes = "Preview/beta model - may be unstable"
        can_qa = False

    return {
        "can_worker": can_worker,
        "can_qa": can_qa,
        "can_executive": can_executive,
        "notes": notes if notes else None
    }

def build_registry() -> Dict:
    """Build model family registry."""
    print("Building Model-Family Registry...")

    # Step 1: Inventory CommandCenter models
    # Using the models from jarvis_list_available_models output
    commandcenter_models = [
        "Claude Opus",
        "Claude Sonnet 4.5",
        "GPT-4o",
        "GPT-4",
        "Gemini 2.0 Flash",
        "Gemini Pro",
        "o1",
        "o1-preview"
    ]

    print(f"CommandCenter: Found {len(commandcenter_models)} models")

    # Step 2: Attempt Chrome node inventory (simulated - would use handoff in production)
    chrome_status = "BLOCKED"  # Would be set based on handoff result
    print("Chrome: Inventory not available (would use handoff in production)")

    # Step 3: Classify all models
    all_models = []
    gaps = []
    unknown_models = []

    for model_name in commandcenter_models:
        model_family, classification_basis = classify_model(model_name)
        role_flags = assign_role_suitability(model_name, model_family)

        if model_family == "Unknown":
            unknown_models.append(model_name)
            gaps.append({
                "type": "unknown_classification",
                "description": f"Model '{model_name}' could not be classified",
                "severity": "MEDIUM",
                "mitigation": "Manual classification required"
            })

        all_models.append({
            "model_name": model_name,
            "model_family": model_family,
            "node": "CommandCenter",
            "classification_basis": classification_basis,
            **role_flags
        })

    # Step 4: Check cross-model QA feasibility
    families_on_commandcenter = set(m["model_family"] for m in all_models if m["model_family"] != "Unknown")
    if len(families_on_commandcenter) < 2:
        gaps.append({
            "type": "insufficient_diversity",
            "description": f"Only {len(families_on_commandcenter)} model family(ies) available on CommandCenter",
            "severity": "HIGH",
            "mitigation": "Cross-node QA fallback required or additional models needed"
        })

    # Step 5: Build registry
    registry = {
        "registry_version": "1.0.0",
        "generated_timestamp": datetime.now().isoformat() + "Z",
        "nodes": {
            "CommandCenter": {
                "status": "AVAILABLE",
                "inventory_timestamp": datetime.now().isoformat() + "Z",
                "model_count": len(commandcenter_models)
            },
            "Chrome": {
                "status": chrome_status,
                "inventory_timestamp": None,
                "model_count": 0
            }
        },
        "models": all_models,
        "policy": {
            "qa_must_differ_from_worker_family": True,
            "cross_node_qa_fallback": True,
            "escalation_required_if_no_diverse_model": True
        },
        "gaps": gaps
    }

    return registry

def generate_report(registry: Dict) -> str:
    """Generate human-readable report."""
    report_lines = []
    report_lines.append("=" * 70)
    report_lines.append("MODEL-FAMILY REGISTRY REPORT")
    report_lines.append("=" * 70)
    report_lines.append(f"Generated: {registry['generated_timestamp']}")
    report_lines.append(f"Registry Version: {registry['registry_version']}")
    report_lines.append("")

    # Node summary
    report_lines.append("NODE INVENTORY:")
    for node_name, node_info in registry["nodes"].items():
        report_lines.append(f"  {node_name}:")
        report_lines.append(f"    Status: {node_info['status']}")
        report_lines.append(f"    Model Count: {node_info.get('model_count', 0)}")
        if node_info.get('inventory_timestamp'):
            report_lines.append(f"    Inventory Time: {node_info['inventory_timestamp']}")
        report_lines.append("")

    # Family counts
    family_counts = {}
    for model in registry["models"]:
        family = model["model_family"]
        family_counts[family] = family_counts.get(family, 0) + 1

    report_lines.append("MODEL FAMILY DISTRIBUTION:")
    for family, count in sorted(family_counts.items()):
        report_lines.append(f"  {family}: {count} model(s)")
    report_lines.append("")

    # Unknown models
    unknown = [m for m in registry["models"] if m["model_family"] == "Unknown"]
    if unknown:
        report_lines.append("UNKNOWN MODELS (Require Manual Classification):")
        for model in unknown:
            report_lines.append(f"  - {model['model_name']}")
        report_lines.append("")

    # Cross-model QA feasibility
    families = set(m["model_family"] for m in registry["models"] if m["model_family"] != "Unknown")
    report_lines.append("CROSS-MODEL QA FEASIBILITY:")
    if len(families) >= 2:
        report_lines.append(f"  ✅ FEASIBLE: {len(families)} distinct families available")
        report_lines.append(f"  Families: {', '.join(sorted(families))}")
        report_lines.append("  Cross-model QA can be enforced on CommandCenter")
    else:
        report_lines.append(f"  ⚠️  LIMITED: Only {len(families)} family(ies) available")
        report_lines.append("  Cross-node QA fallback required")
    report_lines.append("")

    # Gaps
    if registry["gaps"]:
        report_lines.append("GAPS AND ISSUES:")
        for gap in registry["gaps"]:
            report_lines.append(f"  [{gap.get('severity', 'UNKNOWN')}] {gap['type']}: {gap['description']}")
            if gap.get('mitigation'):
                report_lines.append(f"    Mitigation: {gap['mitigation']}")
        report_lines.append("")

    # Model details
    report_lines.append("MODEL DETAILS:")
    for model in registry["models"]:
        report_lines.append(f"  {model['model_name']}:")
        report_lines.append(f"    Family: {model['model_family']}")
        report_lines.append(f"    Node: {model['node']}")
        report_lines.append(f"    Worker: {model['can_worker']}, QA: {model['can_qa']}, Executive: {model['can_executive']}")
        if model.get('notes'):
            report_lines.append(f"    Notes: {model['notes']}")
    report_lines.append("")

    report_lines.append("=" * 70)

    return "\n".join(report_lines)

def main():
    """Main execution."""
    # Build registry
    registry = build_registry()

    # Save registry JSON
    registry_path = os.path.join(OUTPUT_DIR, "model_family_registry.json")
    with open(registry_path, 'w') as f:
        json.dump(registry, f, indent=2)
    print(f"Registry saved to: {registry_path}")

    # Save schema (already created, but verify)
    schema_path = os.path.join(SCHEMA_DIR, "model_family_registry_schema.json")
    if not os.path.exists(schema_path):
        print(f"WARNING: Schema file not found at {schema_path}")
    else:
        print(f"Schema verified at: {schema_path}")

    # Generate and save report
    report = generate_report(registry)
    report_path = os.path.join(OUTPUT_DIR, "model_family_registry_report.txt")
    with open(report_path, 'w') as f:
        f.write(report)
    print(f"Report saved to: {report_path}")

    # Print summary
    print("\n" + "=" * 70)
    print("REGISTRY BUILD SUMMARY")
    print("=" * 70)
    print(f"Total Models: {len(registry['models'])}")
    families = set(m["model_family"] for m in registry["models"] if m["model_family"] != "Unknown")
    print(f"Distinct Families: {len(families)} ({', '.join(sorted(families))})")
    print(f"Unknown Models: {len([m for m in registry['models'] if m['model_family'] == 'Unknown'])}")
    print(f"Gaps Identified: {len(registry['gaps'])}")
    print("=" * 70)

    return registry_path, report_path

if __name__ == "__main__":
    main()
