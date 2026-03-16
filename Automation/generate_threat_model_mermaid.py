#!/usr/bin/env python3
"""
JARVIS Framework - Threat Model Mermaid Visualization Generator

Reads OTM JSON and threats JSON from each project's threat-models/ directory
and generates human-readable Mermaid diagrams embedded in Markdown reports.

Produces:
  1. Architecture & Trust Zone diagram (flowchart)
  2. STRIDE distribution (pie chart)
  3. Severity distribution (pie chart)
  4. Threat-to-component mapping (flowchart)
  5. Tool coverage (pie chart)
  6. Top threats table

Output: {project}/threat-models/{repo}-threat-model-visual.md

This is a JARVIS Framework standard: all threat models MUST have
both machine-readable (JSON/XML/YAML/OTM) and human-readable (Mermaid) formats.
"""

import argparse
import json
import os
import sys
from datetime import datetime
from collections import Counter

# ── Auto-discover all assessed projects ────────────────────────────────────
PROJECTS_BASE = os.path.expanduser("~/Cursor_Projects/Projects/protect/repo-audit")


def _auto_discover_projects():
    """Auto-discover all *-Security-Assessment project folders."""
    projects = []
    if not os.path.isdir(PROJECTS_BASE):
        return projects
    for entry in sorted(os.listdir(PROJECTS_BASE)):
        if not entry.endswith("-Security-Assessment"):
            continue
        proj_path = os.path.join(PROJECTS_BASE, entry)
        if not os.path.isdir(proj_path):
            continue
        tm_dir = os.path.join(proj_path, "threat-models")
        sr_dir = os.path.join(proj_path, "scan-results")
        if not os.path.isdir(tm_dir) and not os.path.isdir(sr_dir):
            continue
        short = entry.replace("-Security-Assessment", "")
        for prefix in ("DFH-", "NCR-", "DBK-", "LodoSoftware-"):
            if short.startswith(prefix):
                short = short[len(prefix):]
                break
        projects.append((entry, short))
    return projects


def _short_name_from_folder(folder_name: str) -> str:
    """Derive repo short name from project folder name."""
    short = folder_name.replace("-Security-Assessment", "")
    for prefix in ("DFH-", "NCR-", "DBK-", "LodoSoftware-"):
        if short.startswith(prefix):
            short = short[len(prefix) :]
            break
    return short


PROJECTS = _auto_discover_projects()

# STRIDE full names
STRIDE_NAMES = {
    "S": "Spoofing",
    "T": "Tampering",
    "R": "Repudiation",
    "I": "Information Disclosure",
    "D": "Denial of Service",
    "E": "Elevation of Privilege",
}

# Severity colors for styling
SEV_STYLE = {
    "CRITICAL": "#dc3545",
    "HIGH": "#fd7e14",
    "MEDIUM": "#ffc107",
    "LOW": "#28a745",
    "INFO": "#17a2b8",
}


def load_threat_data(project_dir: str, repo_name: str):
    """Load OTM and threats JSON for a project."""
    tm_dir = os.path.join(project_dir, "threat-models")
    otm_path = os.path.join(tm_dir, f"{repo_name}-threat-model.otm.json")
    threats_path = os.path.join(tm_dir, f"{repo_name}-threats.json")

    otm = {}
    threats_data = {}

    if os.path.isfile(otm_path):
        try:
            with open(otm_path) as f:
                otm = json.load(f)
        except (json.JSONDecodeError, ValueError):
            pass
    if os.path.isfile(threats_path):
        try:
            with open(threats_path) as f:
                threats_data = json.load(f)
        except (json.JSONDecodeError, ValueError):
            pass

    return otm, threats_data


def sanitize_mermaid_text(text: str) -> str:
    """Sanitize text for Mermaid - no \\n, escape quotes."""
    if not text:
        return ""
    text = text.replace("\\n", " ")
    text = text.replace("\n", " ")
    text = text.replace('"', "'")
    text = text.replace("<", "&lt;")
    text = text.replace(">", "&gt;")
    # Truncate long text
    if len(text) > 60:
        text = text[:57] + "..."
    return text


def generate_architecture_diagram(otm: dict, repo_name: str) -> str:
    """Generate a trust zone / architecture flowchart from OTM data.

    Uses LR layout to prevent vertical overlap. No floating diamond nodes.
    No subgraphs (which cause overlap in Mermaid rendering).
    """
    trust_zones = otm.get("trustZones", [])
    components = otm.get("components", [])
    dataflows = otm.get("dataflows", [])
    otm.get("threats", [])

    if not trust_zones and not components:
        return ""

    lines = ["```mermaid", "flowchart LR"]

    # Build trust zone lookup
    tz_map = {tz["id"]: tz["name"] for tz in trust_zones}

    tz_colors = {
        "Source Code Repository": "#e3f2fd",
        "CI/CD Pipeline": "#fff3e0",
        "Container Runtime": "#fce4ec",
        "Application Runtime": "#e8f5e9",
        "Data Store": "#f3e5f5",
    }

    # Simple node-per-component with color coding by trust zone
    for comp in components:
        cid = comp["id"].replace("-", "_")
        cname = sanitize_mermaid_text(comp["name"])
        tz_id = comp.get("parent", {}).get("trustZone", "")
        tz_name = tz_map.get(tz_id, "Unknown")
        fill = tz_colors.get(tz_name, "#f5f5f5")
        ctype = comp.get("type", "service")

        if ctype == "datastore":
            lines.append(f'    {cid}[("{cname}")]')
        else:
            lines.append(f'    {cid}["{cname}"]')
        lines.append(f"    style {cid} fill:{fill},stroke:#333")

    # Render dataflows
    for df in dataflows:
        src = df.get("source", "").replace("-", "_")
        dst = df.get("destination", "").replace("-", "_")
        label = sanitize_mermaid_text(df.get("name", ""))
        lines.append(f'    {src} -->|"{label}"| {dst}')

    lines.append("```")
    return "\n".join(lines)


def generate_stride_pie(threats_data: dict) -> str:
    """Generate STRIDE distribution pie chart."""
    stride = threats_data.get("strideSummary", {})
    if not stride or all(v == 0 for v in stride.values()):
        return ""

    lines = ["```mermaid", 'pie title STRIDE Threat Distribution']
    for letter, count in sorted(stride.items(), key=lambda x: -x[1]):
        if count > 0:
            name = STRIDE_NAMES.get(letter, letter)
            lines.append(f'    "{name}" : {count}')
    lines.append("```")
    return "\n".join(lines)


def generate_severity_pie(threats: list) -> str:
    """Generate severity distribution pie chart."""
    sev_counts = Counter()
    for t in threats:
        sev = t.get("severity", "UNKNOWN").upper()
        sev_counts[sev] += 1

    if not sev_counts:
        return ""

    # Order: Critical, High, Medium, Low, Info
    order = ["CRITICAL", "HIGH", "MEDIUM", "LOW", "INFO"]
    lines = ["```mermaid", 'pie title Findings by Severity']
    for sev in order:
        if sev in sev_counts:
            lines.append(f'    "{sev.title()}" : {sev_counts[sev]}')
    # Add any remaining
    for sev, count in sev_counts.items():
        if sev not in order:
            lines.append(f'    "{sev.title()}" : {count}')
    lines.append("```")
    return "\n".join(lines)


def generate_tool_coverage_pie(threats: list) -> str:
    """Generate tool coverage pie chart."""
    tool_counts = Counter()
    for t in threats:
        tool = t.get("source_tool", "unknown")
        tool_counts[tool] += 1

    if not tool_counts:
        return ""

    lines = ["```mermaid", 'pie title Findings by Security Tool']
    for tool, count in sorted(tool_counts.items(), key=lambda x: -x[1]):
        display = tool.title().replace("_", " ")
        lines.append(f'    "{display}" : {count}')
    lines.append("```")
    return "\n".join(lines)


def generate_threat_flow(threats: list, repo_name: str) -> str:
    """Generate threat category breakdown as a table (more reliable than flowcharts for many categories)."""
    if not threats:
        return ""

    # Group threats by category
    cat_threats = {}
    for t in threats:
        cat = t.get("category", "other")
        sev = t.get("severity", "UNKNOWN").upper()
        if cat not in cat_threats:
            cat_threats[cat] = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0, "total": 0}
        if sev in cat_threats[cat]:
            cat_threats[cat][sev] += 1
        else:
            cat_threats[cat]["LOW"] += 1
        cat_threats[cat]["total"] += 1

    lines = [
        "| Category | Total | Critical | High | Medium | Low |",
        "|----------|-------|----------|------|--------|-----|",
    ]
    for cat, sevs in sorted(cat_threats.items(), key=lambda x: -x[1]["total"]):
        cat_display = cat.replace("_", " ").title()
        c = sevs.get("CRITICAL", 0)
        h = sevs.get("HIGH", 0)
        m = sevs.get("MEDIUM", 0)
        lo = sevs.get("LOW", 0)
        t = sevs["total"]
        lines.append(f"| {cat_display} | {t} | {c or '-'} | {h or '-'} | {m or '-'} | {lo or '-'} |")

    return "\n".join(lines)


def generate_risk_quadrant(threats: list) -> str:
    """Generate a risk quadrant using Mermaid quadrant chart."""
    if not threats or len(threats) < 2:
        return ""

    lines = ["```mermaid", "quadrantChart"]
    lines.append('    title Risk Assessment Quadrant')
    lines.append('    x-axis "Low Likelihood" --> "High Likelihood"')
    lines.append('    y-axis "Low Impact" --> "High Impact"')
    lines.append('    quadrant-1 "Immediate Action"')
    lines.append('    quadrant-2 "Monitor Closely"')
    lines.append('    quadrant-3 "Accept / Defer"')
    lines.append('    quadrant-4 "Scheduled Fix"')

    # Place threats on the quadrant based on severity
    sev_coords = {
        "CRITICAL": (0.85, 0.90),
        "HIGH": (0.70, 0.75),
        "MEDIUM": (0.45, 0.50),
        "LOW": (0.25, 0.25),
    }

    seen_coords = set()
    for t in threats[:15]:  # Limit to 15 for readability
        sev = t.get("severity", "MEDIUM").upper()
        base_x, base_y = sev_coords.get(sev, (0.5, 0.5))
        # Jitter to avoid overlap
        name = sanitize_mermaid_text(t.get("name", "Unknown"))
        if len(name) > 30:
            name = name[:27] + "..."
        # Create unique coords
        x, y = base_x, base_y
        attempt = 0
        while (round(x, 2), round(y, 2)) in seen_coords and attempt < 10:
            x += 0.03 * (attempt % 3 - 1)
            y += 0.03 * ((attempt // 3) % 3 - 1)
            x = max(0.05, min(0.95, x))
            y = max(0.05, min(0.95, y))
            attempt += 1
        seen_coords.add((round(x, 2), round(y, 2)))
        lines.append(f'    "{name}": [{x:.2f}, {y:.2f}]')

    lines.append("```")
    return "\n".join(lines)


def generate_cwe_summary_table(threats: list) -> str:
    """Generate a markdown table of CWEs found."""
    cwe_map = {}
    for t in threats:
        cwe = t.get("cwe", "N/A")
        sev = t.get("severity", "UNKNOWN").upper()
        if cwe not in cwe_map:
            cwe_map[cwe] = {"count": 0, "max_sev": sev, "categories": set()}
        cwe_map[cwe]["count"] += 1
        cwe_map[cwe]["categories"].add(t.get("category", "other"))
        # Track highest severity
        order = {"CRITICAL": 4, "HIGH": 3, "MEDIUM": 2, "LOW": 1}
        if order.get(sev, 0) > order.get(cwe_map[cwe]["max_sev"], 0):
            cwe_map[cwe]["max_sev"] = sev

    if not cwe_map:
        return ""

    lines = [
        "| CWE | Count | Max Severity | Categories |",
        "|-----|-------|-------------|------------|",
    ]
    for cwe, info in sorted(cwe_map.items(), key=lambda x: -x[1]["count"]):
        cats = ", ".join(sorted(info["categories"]))
        lines.append(f"| {cwe} | {info['count']} | {info['max_sev'].title()} | {cats} |")

    return "\n".join(lines)


def generate_top_threats_table(threats: list) -> str:
    """Generate markdown table of top threats by severity."""
    sev_order = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}
    sorted_threats = sorted(threats, key=lambda t: sev_order.get(t.get("severity", "LOW").upper(), 99))

    lines = [
        "| # | Severity | Threat | Tool | CWE | STRIDE |",
        "|---|----------|--------|------|-----|--------|",
    ]
    for idx, t in enumerate(sorted_threats[:20], 1):
        sev = t.get("severity", "?").upper().title()
        name = t.get("name", "Unknown")
        if len(name) > 55:
            name = name[:52] + "..."
        tool = t.get("source_tool", "?")
        cwe = t.get("cwe", "N/A")
        stride = ", ".join(s.replace("_", " ").title() for s in t.get("stride", []))
        lines.append(f"| {idx} | **{sev}** | {name} | {tool} | {cwe} | {stride} |")

    return "\n".join(lines)


def build_report(project_name: str, repo_name: str, otm: dict, threats_data: dict) -> str:
    """Build the complete Mermaid-based threat model visualization report."""
    threats = threats_data.get("threats", [])
    total = threats_data.get("totalThreats", len(threats))
    risk_rating = threats_data.get("riskRating", "N/A")
    date = threats_data.get("date", datetime.now().strftime("%Y-%m-%d"))

    stride_summary = threats_data.get("strideSummary", {})
    stride_text = " | ".join(f"**{STRIDE_NAMES.get(k, k)}**: {v}" for k, v in stride_summary.items() if v > 0)

    # Count severities
    sev_counts = Counter(t.get("severity", "UNKNOWN").upper() for t in threats)
    sev_text = " | ".join(f"**{k.title()}**: {v}" for k, v in sorted(sev_counts.items(), key=lambda x: {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}.get(x[0], 99)))

    sections = []

    # Header
    sections.append(f"# Threat Model Visualization: {repo_name}")
    sections.append("")
    sections.append(f"**Project**: {project_name}")
    sections.append(f"**Assessment Date**: {date}")
    sections.append(f"**Risk Rating**: {risk_rating}")
    sections.append(f"**Total Threats**: {total}")
    sections.append(f"**Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} by JARVIS Framework")
    sections.append("")
    sections.append("---")
    sections.append("")

    # Executive summary
    sections.append("## 1. Executive Summary")
    sections.append("")
    if total == 0:
        sections.append("No threats were identified from the automated security scanning tools. This does not mean the application is free of vulnerabilities - manual review is still recommended.")
    else:
        sections.append(f"The security assessment of **{repo_name}** identified **{total} threats** across multiple security domains.")
        sections.append("")
        sections.append(f"**Severity Breakdown**: {sev_text}")
        sections.append("")
        if stride_text:
            sections.append(f"**STRIDE Coverage**: {stride_text}")
        sections.append("")

    # Architecture diagram
    arch = generate_architecture_diagram(otm, repo_name)
    if arch:
        sections.append("## 2. Architecture & Trust Zones")
        sections.append("")
        sections.append("This diagram shows the application's trust boundaries, components, and data flows as assessed by the JARVIS security scanning pipeline.")
        sections.append("")
        sections.append(arch)
        sections.append("")

    # Severity distribution
    sev_pie = generate_severity_pie(threats)
    if sev_pie:
        sections.append("## 3. Severity Distribution")
        sections.append("")
        sections.append(sev_pie)
        sections.append("")

    # STRIDE distribution
    stride_pie = generate_stride_pie(threats_data)
    if stride_pie:
        sections.append("## 4. STRIDE Threat Distribution")
        sections.append("")
        sections.append("Threats classified using the STRIDE methodology (Spoofing, Tampering, Repudiation, Information Disclosure, Denial of Service, Elevation of Privilege):")
        sections.append("")
        sections.append(stride_pie)
        sections.append("")

    # Tool coverage
    tool_pie = generate_tool_coverage_pie(threats)
    if tool_pie:
        sections.append("## 5. Security Tool Coverage")
        sections.append("")
        sections.append("Distribution of findings across JARVIS-Kali security scanning tools:")
        sections.append("")
        sections.append(tool_pie)
        sections.append("")

    # Threat categories flow
    threat_flow = generate_threat_flow(threats, repo_name)
    if threat_flow:
        sections.append("## 6. Threat Category Breakdown")
        sections.append("")
        sections.append("Threats grouped by category with severity indicators:")
        sections.append("")
        sections.append(threat_flow)
        sections.append("")

    # Risk quadrant
    risk_quad = generate_risk_quadrant(threats)
    if risk_quad:
        sections.append("## 7. Risk Assessment Quadrant")
        sections.append("")
        sections.append("Threats plotted by likelihood and impact. Upper-right quadrant requires immediate action:")
        sections.append("")
        sections.append(risk_quad)
        sections.append("")

    # Top threats table
    if threats:
        top_table = generate_top_threats_table(threats)
        sections.append("## 8. Top Threats Detail")
        sections.append("")
        sections.append(top_table)
        sections.append("")

    # CWE summary
    if threats:
        cwe_table = generate_cwe_summary_table(threats)
        if cwe_table:
            sections.append("## 9. CWE Summary")
            sections.append("")
            sections.append(cwe_table)
            sections.append("")

    # Compliance mapping
    sections.append("## 10. Compliance Framework Mapping")
    sections.append("")
    sections.append("| Framework | Relevant Controls | Status |")
    sections.append("|-----------|------------------|--------|")
    sections.append("| NIST CSF 2.0 | PR.DS (Data Security), DE.CM (Continuous Monitoring) | Assessed |")
    sections.append("| OWASP ASVS | V2 (Auth), V5 (Validation), V8 (Data Protection) | Assessed |")
    sections.append("| FFIEC | Architecture, Development & Acquisition | Assessed |")
    sections.append("")

    # Import instructions
    sections.append("## 11. Machine-Readable Formats")
    sections.append("")
    sections.append("The following machine-readable threat model files are available for import into IriusRisk or other threat modeling platforms:")
    sections.append("")
    sections.append("| Format | File | Purpose |")
    sections.append("|--------|------|---------|")
    sections.append(f"| OTM JSON | `{repo_name}-threat-model.otm.json` | Open Threat Model standard - primary import format |")
    sections.append(f"| IriusRisk XML | `{repo_name}-threat-model.xml` | IriusRisk-native XML format |")
    sections.append(f"| YAML | `{repo_name}-threat-model.yaml` | Human-editable YAML format |")
    sections.append(f"| Threats JSON | `{repo_name}-threats.json` | Simplified threats list for programmatic use |")
    sections.append(f"| Mermaid Report | `{repo_name}-threat-model-visual.md` | This document (human-readable visualization) |")
    sections.append("")

    sections.append("---")
    sections.append("")
    sections.append("*Generated by JARVIS Framework - Automated Security Assessment Pipeline*")

    return "\n".join(sections)


def process_project(project_name: str, repo_name: str, project_dir_override: str = None) -> bool:
    """Process a single project and generate the Mermaid visualization."""
    project_dir = project_dir_override if project_dir_override else os.path.join(PROJECTS_BASE, project_name)
    tm_dir = os.path.join(project_dir, "threat-models")

    if not os.path.isdir(tm_dir):
        print(f"  SKIP: {project_name} - no threat-models/ directory")
        return False

    otm, threats_data = load_threat_data(project_dir, repo_name)

    if not otm and not threats_data:
        print(f"  SKIP: {project_name} - no threat model data found")
        return False

    report = build_report(project_name, repo_name, otm, threats_data)
    out_path = os.path.join(tm_dir, f"{repo_name}-threat-model-visual.md")

    with open(out_path, "w") as f:
        f.write(report)

    threat_count = threats_data.get("totalThreats", 0)
    print(f"  Generated: {repo_name}-threat-model-visual.md ({threat_count} threats visualized)")
    return True


def main():
    parser = argparse.ArgumentParser(
        description="JARVIS threat model Mermaid visual generator. By default processes all assessment projects; use --project-dir to process a single project."
    )
    parser.add_argument(
        "--project-dir",
        type=str,
        metavar="PATH",
        help="Process only this project directory (e.g. ~/Cursor_Projects/Projects/DFH-accounts-Security-Assessment). Writes to project/threat-models/<repo>-threat-model-visual.md",
    )
    args = parser.parse_args()

    if args.project_dir:
        proj_dir = os.path.abspath(os.path.expanduser(args.project_dir))
        if not os.path.isdir(proj_dir):
            print(f"Error: Not a directory: {proj_dir}", file=sys.stderr)
            sys.exit(1)
        project_name = os.path.basename(proj_dir.rstrip(os.sep))
        repo_name = _short_name_from_folder(project_name)
        projects_to_run = [(project_name, repo_name, proj_dir)]
    else:
        projects_to_run = [(p, r, None) for p, r in PROJECTS]

    print("=" * 70)
    print("JARVIS Framework - Threat Model Mermaid Visualization Generator")
    print("=" * 70)
    print()

    success = 0
    for item in projects_to_run:
        project_name, repo_name = item[0], item[1]
        proj_dir_override = item[2] if len(item) > 2 else None
        print(f"  Processing: {project_name}")
        if process_project(project_name, repo_name, proj_dir_override):
            success += 1

    print()
    print(f"  COMPLETE: Generated Mermaid visualizations for {success}/{len(projects_to_run)} projects")


if __name__ == "__main__":
    main()
