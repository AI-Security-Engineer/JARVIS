#!/usr/bin/env python3
"""
JARVIS: Comparative analysis and primary tool selection for NIST CSF 2.0.
Reads: config/nist-csf-tool-inventory.yaml, Shared-Outputs/nist-csf-tool-runs/test_results.json (optional).
Scores tools per selection methodology; produces comparison matrices and selection matrix
(primary tool and runner-up per category). Outputs JSON and Markdown report.
"""

import argparse
import json
import sys
from pathlib import Path
from collections import defaultdict
from datetime import datetime, timezone

JARVIS_ROOT = Path(__file__).resolve().parent.parent
INVENTORY_YAML = JARVIS_ROOT / "config" / "nist-csf-tool-inventory.yaml"
TEST_RESULTS_JSON = JARVIS_ROOT / "Shared-Outputs" / "nist-csf-tool-runs" / "test_results.json"
OUT_DIR = JARVIS_ROOT / "Shared-Outputs" / "nist-csf-tool-runs"
REPORT_JSON = OUT_DIR / "comparison_and_selection.json"
REPORT_MD = OUT_DIR / "NIST-CSF-2.0-Tool-Comparison-And-Selection.md"

# Selection criteria weights (must sum to 1.0)
WEIGHTS = {
    "coverage_breadth": 0.25,
    "performance_impact": 0.20,  # inverted: high impact -> low score
    "ease_of_use": 0.15,
    "maintenance": 0.15,
    "compliance_value": 0.20,
    "cost": 0.05,
}

# Qualitative -> numeric (1-5). For performance_impact we invert: low impact = 5, high = 1.
QUAL_TO_SCORE = {"low": 4, "medium": 3, "high": 5}  # for coverage, ease, maintenance, compliance, cost
PERF_TO_SCORE = {"low": 5, "medium": 3, "high": 1}   # inverted
COST_TO_SCORE = {"free": 5, "varies": 3, "low": 4, "moderate": 3, "significant": 2, "high": 1}


def load_inventory():
    import yaml
    with open(INVENTORY_YAML, encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_test_results():
    if not TEST_RESULTS_JSON.exists():
        return {}
    with open(TEST_RESULTS_JSON, encoding="utf-8") as f:
        return json.load(f)


def score_tool(tool_id: str, t: dict, test_results: dict) -> tuple[float, dict]:
    """Return (weighted_score, dict of criterion -> score)."""
    scores = {}
    # coverage_breadth
    v = (t.get("coverage_breadth") or "medium").lower()
    scores["coverage_breadth"] = QUAL_TO_SCORE.get(v, 3)
    # performance_impact (inverted)
    v = (t.get("performance_impact") or "medium").lower()
    scores["performance_impact"] = PERF_TO_SCORE.get(v, 3)
    # ease_of_use
    v = (t.get("ease_of_use") or "medium").lower()
    scores["ease_of_use"] = QUAL_TO_SCORE.get(v, 3)
    # maintenance
    v = (t.get("maintenance") or "medium").lower()
    scores["maintenance"] = QUAL_TO_SCORE.get(v, 3)
    # compliance_value
    v = (t.get("compliance_value") or "medium").lower()
    scores["compliance_value"] = QUAL_TO_SCORE.get(v, 3)
    # cost
    v = (str(t.get("cost") or "free").lower())
    scores["cost"] = COST_TO_SCORE.get(v, 5)

    # If test failed, cap ease_of_use and coverage
    tr = (test_results.get("tools") or {}).get(tool_id, {})
    if not tr.get("passed", True):
        scores["ease_of_use"] = min(scores["ease_of_use"], 2)
        scores["coverage_breadth"] = min(scores["coverage_breadth"], 3)

    weighted = sum(WEIGHTS[k] * scores[k] for k in WEIGHTS)
    return round(weighted, 2), scores


def main():
    ap = argparse.ArgumentParser(description="Compare NIST CSF 2.0 tools and select primary per category")
    ap.add_argument("--no-test-results", action="store_true", help="Do not use test results (score from inventory only)")
    args = ap.parse_args()

    if not INVENTORY_YAML.exists():
        print(f"Inventory not found: {INVENTORY_YAML}", file=sys.stderr)
        sys.exit(2)

    inv = load_inventory()
    test_results = {} if args.no_test_results else load_test_results()
    tools = inv.get("tools", {})
    categories_def = inv.get("categories", {})

    # Flatten category list: [GV.OC, GV.RM, ..., RC.CO]
    all_categories = []
    for func, sub in categories_def.items():
        for cat_id, _ in sub.items():
            all_categories.append(cat_id)

    # Per-tool weighted score and criterion scores
    tool_scores = {}
    for tid, t in tools.items():
        weighted, criteria = score_tool(tid, t, test_results)
        tool_scores[tid] = {"weighted": weighted, "criteria": criteria, "name": t.get("name", tid)}

    # Per-category: list of (tool_id, weighted_score) sorted by score desc
    category_tools = defaultdict(list)
    for tid, t in tools.items():
        for cat in t.get("categories") or []:
            category_tools[cat].append((tid, tool_scores[tid]["weighted"]))
    for cat in category_tools:
        category_tools[cat].sort(key=lambda x: -x[1])

    # Selection: primary and runner-up per category
    selection = {}
    for cat in all_categories:
        ranked = category_tools.get(cat, [])
        primary = ranked[0][0] if ranked else None
        runner_up = ranked[1][0] if len(ranked) > 1 else None
        selection[cat] = {
            "primary": primary,
            "primary_name": tools.get(primary, {}).get("name", primary) if primary else None,
            "runner_up": runner_up,
            "runner_up_name": tools.get(runner_up, {}).get("name", runner_up) if runner_up else None,
            "candidates": [r[0] for r in ranked],
        }

    # Build report payload
    report = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "methodology": "NIST-CSF-2.0-Tool-Selection-Methodology.md",
        "weights": WEIGHTS,
        "tool_scores": {k: {"weighted": v["weighted"], "criteria": v["criteria"], "name": v["name"]} for k, v in tool_scores.items()},
        "comparison_by_category": {
            cat: [{"tool": tid, "score": sc, "name": tool_scores[tid]["name"]} for tid, sc in category_tools[cat]]
            for cat in sorted(category_tools.keys())
        },
        "selection": selection,
    }

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with open(REPORT_JSON, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(f"Report JSON: {REPORT_JSON}")

    # Markdown report
    lines = [
        "# NIST CSF 2.0 Tool Comparison and Selection",
        "",
        f"**Generated:** {report['timestamp']}",
        "**Methodology:** [NIST-CSF-2.0-Tool-Selection-Methodology.md](../../Documentation/NIST-CSF-2.0-Tool-Selection-Methodology.md)",
        "",
        "## 1. Selection Summary (Primary Tool per Category)",
        "",
        "| Category | Primary Tool | Runner-up | Candidates |",
        "|----------|--------------|-----------|------------|",
    ]
    for cat in all_categories:
        sel = selection.get(cat, {})
        prim = sel.get("primary_name") or sel.get("primary") or "—"
        run = sel.get("runner_up_name") or sel.get("runner_up") or "—"
        cand = ", ".join(sel.get("candidates", [])[:5]) or "—"
        lines.append(f"| {cat} | {prim} | {run} | {cand} |")
    lines.extend([
        "",
        "## 2. Comparison by Category (Ranked by Weighted Score)",
        "",
    ])
    for cat in sorted(category_tools.keys()):
        lines.append(f"### {cat}")
        lines.append("")
        for i, (tid, sc) in enumerate(category_tools[cat][:10], 1):
            name = tool_scores[tid]["name"]
            lines.append(f"- **{i}. {name}** ({tid}): weighted score = {sc}")
        lines.append("")
    lines.extend([
        "## 3. Tool Scores (Weighted and Criteria)",
        "",
        "| Tool | Weighted | Coverage | Perf | Ease | Maint | Compliance | Cost |",
        "|------|----------|----------|------|------|-------|------------|------|",
    ])
    for tid in sorted(tool_scores.keys()):
        s = tool_scores[tid]
        c = s["criteria"]
        lines.append(
            f"| {s['name']} | {s['weighted']} | {c.get('coverage_breadth')} | {c.get('performance_impact')} | "
            f"{c.get('ease_of_use')} | {c.get('maintenance')} | {c.get('compliance_value')} | {c.get('cost')} |"
        )
    lines.append("")
    lines.append("## 4. Rationale (Summary)")
    lines.append("")
    lines.append("- **GOVERN (GV):** Policy/compliance tools (OpenSCAP, InSpec) and supply chain (Trivy) selected where applicable; process areas (GV.OC, GV.RR) use Confluence/documentation.")
    lines.append("- **IDENTIFY (ID):** Lynis and Trivy cover ID.AM/ID.RA; nmap/osquery for asset discovery; Vuls for aggregation.")
    lines.append("- **PROTECT (PR):** Lynis and OpenSCAP for hardening; Trivy for misconfig; fail2ban for PR.AA.")
    lines.append("- **DETECT (DE):** Lynis, auditd, AIDE, rkhunter/chkrootkit, ClamAV; primary by score per category.")
    lines.append("- **RESPOND (RS):** Process/runbook audit where no single tool; TheHive/MISP/Velociraptor optional.")
    lines.append("- **RECOVER (RC):** Restic/Borg/Duplicity for RC.RP/RC.IM; Lynis backup checks; RC.CO = documentation.")
    lines.append("")
    lines.append("---")
    lines.append("*Review and adjust selection criteria in Documentation/NIST-CSF-2.0-Tool-Selection-Methodology.md; re-run compare-nist-csf-tools.py to regenerate.*")
    REPORT_MD.write_text("\n".join(lines), encoding="utf-8")
    print(f"Report MD:   {REPORT_MD}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
