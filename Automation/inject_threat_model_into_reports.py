#!/usr/bin/env python3
"""
JARVIS Framework - Inject Threat Model Section into Assessment Reports

Reads threat model data from each project's threat-models/ directory and
appends a comprehensive Threat Model section to the main comprehensive
assessment report. Includes STRIDE analysis, severity breakdown, risk
quadrant, top threats, and references to machine-readable files.

IMPORTANT: Uses <br/> for Mermaid line breaks. NEVER uses \\n.
"""

import json
import os
import re
from collections import Counter

PROJECTS_BASE = "/home/jarvis/Cursor_Projects/Projects"

STRIDE_NAMES = {
    "S": "Spoofing",
    "T": "Tampering",
    "R": "Repudiation",
    "I": "Information Disclosure",
    "D": "Denial of Service",
    "E": "Elevation of Privilege",
}

SEV_STYLE = {
    "CRITICAL": "#dc3545",
    "HIGH": "#fd7e14",
    "MEDIUM": "#ffc107",
    "LOW": "#28a745",
}

# Map project folder -> (repo-name-for-threats-json, report-glob-pattern)
PROJECTS = [
    ("DFH-dbk-bb-payments-Security-Assessment", "dbk-bb-payments"),
    ("DFH-dbk-pmthub-domain-service-Security-Assessment", "dbk-pmthub-domain-service"),
    ("DFH-dbk-pmts-bp-tcm-Security-Assessment", "dbk-pmts-bp-tcm"),
    ("DFH-dbk-pmts-bp-bps-Security-Assessment", "dbk-pmts-bp-bps"),
    ("DFH-dbk-pmts-bp-ui-Security-Assessment", "dbk-pmts-bp-ui"),
    ("DFH-dbk-mnv-dataproc-channel-intelligence-Security-Assessment", "dbk-mnv-dataproc-channel-intelligence"),
    ("DFH-dbk-imageservice-Security-Assessment", "dbk-imageservice"),
    ("DFH-dbk-ts-pipeline-batch-importer-Security-Assessment", "dbk-ts-pipeline-batch-importer"),
    ("DFH-dbk-ts-chief-Security-Assessment", "dbk-ts-chief"),
    ("NCR-dbk-mnv-mosaic-Security-Assessment", "dbk-mnv-mosaic"),
    ("DFH-dbk-nxg-ext-admin-bff-Security-Assessment", "dbk-nxg-ext-admin-bff"),
    ("DFH-dbk-account-preferences-Security-Assessment", "dbk-account-preferences"),
    ("DFH-dbk-apigee-router-deploy-resources-prod-Security-Assessment", "dbk-apigee-router-deploy-resources-prod"),
    ("DFH-Payment-Processor-Security-Assessment", "dbk-mm-payment-processor"),
    ("DFH-Instant-Payments-Security-Assessment", "dbk-mm-instant-payments"),
    ("DFH-dbk-mnv-ci-cloud-functions-Security-Assessment", "dbk-mnv-ci-cloud-functions"),
    ("LodoSoftware-secu-web-Security-Assessment", "secu-web"),
    ("LodoSoftware-secu-mobile-Security-Assessment", "secu-mobile"),
]


def find_report(project_dir: str) -> str:
    """Find the main assessment report in a project."""
    reports_dir = os.path.join(project_dir, "reports")
    if not os.path.isdir(reports_dir):
        return ""
    # Try COMPREHENSIVE first, then KALI-SCAN
    for pattern in ["COMPREHENSIVE-SECURITY-ASSESSMENT", "KALI-SCAN-RESULTS"]:
        for f in sorted(os.listdir(reports_dir)):
            if f.startswith(pattern) and f.endswith(".md"):
                return os.path.join(reports_dir, f)
    return ""


def get_next_section_number(content: str) -> int:
    """Find the next section number by parsing existing ## headings."""
    numbers = []
    for line in content.split("\n"):
        m = re.match(r"^## (\d+)\.", line)
        if m:
            numbers.append(int(m.group(1)))
    if numbers:
        return max(numbers) + 1
    # Fallback: count ## headings
    h2_count = sum(1 for line in content.split("\n") if line.startswith("## "))
    return h2_count + 1


def sanitize_mermaid(text: str) -> str:
    """Sanitize text for Mermaid - NO \\n ever."""
    if not text:
        return ""
    text = text.replace("\\n", " ").replace("\n", " ")
    text = text.replace('"', "'").replace("<", "&lt;").replace(">", "&gt;")
    if len(text) > 55:
        text = text[:52] + "..."
    return text


def build_threat_model_section(repo_name: str, threats_data: dict, otm: dict, section_num: int) -> str:
    """Build the threat model section to inject into the report."""
    threats = threats_data.get("threats", [])
    total = threats_data.get("totalThreats", len(threats))
    risk_rating = threats_data.get("riskRating", "N/A")
    stride_summary = threats_data.get("strideSummary", {})

    # Severity counts
    sev_counts = Counter(t.get("severity", "UNKNOWN").upper() for t in threats)
    sev_order = ["CRITICAL", "HIGH", "MEDIUM", "LOW"]

    lines = []
    lines.append("")
    lines.append(f"## {section_num}. Threat Model (STRIDE Analysis)")
    lines.append("")
    lines.append(f"**Overall Risk Rating**: {risk_rating}")
    lines.append(f"**Total Threats Identified**: {total}")
    lines.append("**Assessment Framework**: STRIDE + JARVIS-Kali Security Pipeline")
    lines.append("")

    if total == 0:
        lines.append("No threats were identified from the automated security scanning tools for this repository. Manual review is still recommended.")
        lines.append("")
        _add_file_references(lines, repo_name, section_num)
        return "\n".join(lines)

    # Severity summary table
    lines.append(f"### {section_num}.1 Severity Distribution")
    lines.append("")
    lines.append("| Severity | Count |")
    lines.append("|----------|-------|")
    for sev in sev_order:
        if sev in sev_counts:
            lines.append(f"| **{sev.title()}** | {sev_counts[sev]} |")
    lines.append("")

    # Severity pie chart
    lines.append("```mermaid")
    lines.append("pie title Threat Severity Distribution")
    for sev in sev_order:
        if sev in sev_counts:
            lines.append(f'    "{sev.title()}" : {sev_counts[sev]}')
    lines.append("```")
    lines.append("")

    # STRIDE distribution
    if stride_summary and any(v > 0 for v in stride_summary.values()):
        lines.append(f"### {section_num}.2 STRIDE Threat Classification")
        lines.append("")
        lines.append("| STRIDE Category | Count | Description |")
        lines.append("|-----------------|-------|-------------|")
        for letter in ["S", "T", "R", "I", "D", "E"]:
            count = stride_summary.get(letter, 0)
            name = STRIDE_NAMES.get(letter, letter)
            if count > 0:
                lines.append(f"| **{name}** | {count} | {_stride_description(letter)} |")
        lines.append("")

        # STRIDE pie chart
        lines.append("```mermaid")
        lines.append("pie title STRIDE Threat Distribution")
        for letter in ["S", "T", "R", "I", "D", "E"]:
            count = stride_summary.get(letter, 0)
            if count > 0:
                name = STRIDE_NAMES.get(letter, letter)
                lines.append(f'    "{name}" : {count}')
        lines.append("```")
        lines.append("")

    # Tool coverage
    tool_counts = Counter(t.get("source_tool", "unknown") for t in threats)
    if tool_counts:
        lines.append(f"### {section_num}.3 Findings by Security Tool")
        lines.append("")
        lines.append("```mermaid")
        lines.append("pie title Findings by Security Tool")
        for tool, count in sorted(tool_counts.items(), key=lambda x: -x[1]):
            display = tool.title().replace("_", " ")
            lines.append(f'    "{display}" : {count}')
        lines.append("```")
        lines.append("")

    # Architecture / Trust Zone diagram from OTM
    # Uses LR layout to prevent vertical overlap; no floating diamond nodes
    trust_zones = otm.get("trustZones", [])
    components = otm.get("components", [])
    dataflows = otm.get("dataflows", [])
    if trust_zones and components:
        lines.append(f"### {section_num}.4 Architecture & Trust Zones")
        lines.append("")
        lines.append("```mermaid")
        lines.append("flowchart LR")

        # Simple linear flow: Source --> CI/CD --> Runtime
        # No subgraphs or floating nodes to avoid overlap
        comp_ids = {}
        for comp in components:
            cid = comp["id"].replace("-", "_")
            cname = sanitize_mermaid(comp["name"])
            comp_ids[comp["id"]] = cid
            ctype = comp.get("type", "service")
            tz_id = comp.get("parent", {}).get("trustZone", "")
            # Find trust zone name for styling
            tz_name = ""
            for tz in trust_zones:
                if tz["id"] == tz_id:
                    tz_name = tz["name"]
                    break

            tz_colors = {
                "Source Code Repository": "#e3f2fd",
                "CI/CD Pipeline": "#fff3e0",
                "Container Runtime": "#fce4ec",
                "Application Runtime": "#e8f5e9",
                "Data Store": "#f3e5f5",
            }
            fill = tz_colors.get(tz_name, "#f5f5f5")
            tz_name.replace(" ", "<br/>") if tz_name else ""

            if ctype == "datastore":
                lines.append(f'    {cid}[("{cname}")]')
            else:
                lines.append(f'    {cid}["{cname}"]')
            lines.append(f"    style {cid} fill:{fill},stroke:#333")

        for df in dataflows:
            src = df.get("source", "").replace("-", "_")
            dst = df.get("destination", "").replace("-", "_")
            label = sanitize_mermaid(df.get("name", ""))
            lines.append(f'    {src} -->|"{label}"| {dst}')

        lines.append("```")
        lines.append("")

        # Trust zone legend as a table instead of diagram
        lines.append("**Trust Zones:**")
        lines.append("")
        lines.append("| Zone | Trust Rating | Description |")
        lines.append("|------|-------------|-------------|")
        for tz in trust_zones:
            rating = tz.get("risk", {}).get("trustRating", "N/A")
            lines.append(f"| {tz['name']} | {rating}/100 | {tz.get('type', 'N/A')} |")
        lines.append("")

    # Top threats table
    lines.append(f"### {section_num}.5 Top Threats")
    lines.append("")
    lines.append("| # | Severity | Threat | Tool | CWE | STRIDE |")
    lines.append("|---|----------|--------|------|-----|--------|")
    sorted_threats = sorted(threats, key=lambda t: {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}.get(t.get("severity", "LOW").upper(), 99))
    for idx, t in enumerate(sorted_threats[:20], 1):
        sev = t.get("severity", "?").upper().title()
        name = t.get("name", "Unknown")
        if len(name) > 55:
            name = name[:52] + "..."
        tool = t.get("source_tool", "?")
        cwe = t.get("cwe", "N/A")
        stride = ", ".join(s.replace("_", " ").title() for s in t.get("stride", []))
        lines.append(f"| {idx} | **{sev}** | {name} | {tool} | {cwe} | {stride} |")
    lines.append("")

    # CWE summary
    cwe_map = {}
    for t in threats:
        cwe = t.get("cwe", "N/A")
        sev = t.get("severity", "UNKNOWN").upper()
        if cwe not in cwe_map:
            cwe_map[cwe] = {"count": 0, "max_sev": sev}
        cwe_map[cwe]["count"] += 1
        order = {"CRITICAL": 4, "HIGH": 3, "MEDIUM": 2, "LOW": 1}
        if order.get(sev, 0) > order.get(cwe_map[cwe]["max_sev"], 0):
            cwe_map[cwe]["max_sev"] = sev

    if cwe_map:
        lines.append(f"### {section_num}.6 CWE Summary")
        lines.append("")
        lines.append("| CWE | Count | Max Severity |")
        lines.append("|-----|-------|-------------|")
        for cwe, info in sorted(cwe_map.items(), key=lambda x: -x[1]["count"]):
            lines.append(f"| {cwe} | {info['count']} | {info['max_sev'].title()} |")
        lines.append("")

    # Threat category breakdown as table (avoids flowchart overlap issues)
    cat_sevs = {}
    for t in threats:
        cat = t.get("category", "other")
        sev = t.get("severity", "UNKNOWN").upper()
        if cat not in cat_sevs:
            cat_sevs[cat] = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0, "total": 0}
        if sev in cat_sevs[cat]:
            cat_sevs[cat][sev] += 1
        else:
            cat_sevs[cat]["LOW"] += 1
        cat_sevs[cat]["total"] += 1

    if cat_sevs:
        lines.append(f"### {section_num}.7 Threat Category Breakdown")
        lines.append("")
        lines.append("| Category | Total | Critical | High | Medium | Low |")
        lines.append("|----------|-------|----------|------|--------|-----|")
        for cat, sevs in sorted(cat_sevs.items(), key=lambda x: -x[1]["total"]):
            cat_display = cat.replace("_", " ").title()
            c = sevs.get("CRITICAL", 0)
            h = sevs.get("HIGH", 0)
            m = sevs.get("MEDIUM", 0)
            lo = sevs.get("LOW", 0)
            lines.append(f"| {cat_display} | {sevs['total']} | {c or '-'} | {h or '-'} | {m or '-'} | {lo or '-'} |")
        lines.append("")

    # Machine-readable file references
    _add_file_references(lines, repo_name, section_num)

    return "\n".join(lines)


def _add_file_references(lines: list, repo_name: str, section_num: int):
    """Add references to machine-readable threat model files."""
    lines.append(f"### {section_num}.8 Machine-Readable Threat Models (IriusRisk Import)")
    lines.append("")
    lines.append("The following threat model files are available in the `threat-models/` directory for import into IriusRisk or other threat modeling platforms:")
    lines.append("")
    lines.append("| Format | File | Purpose |")
    lines.append("|--------|------|---------|")
    lines.append(f"| **OTM JSON** | `{repo_name}-threat-model.otm.json` | Open Threat Model standard (primary IriusRisk import) |")
    lines.append(f"| **IriusRisk XML** | `{repo_name}-threat-model.xml` | IriusRisk-native XML import |")
    lines.append(f"| **YAML** | `{repo_name}-threat-model.yaml` | Human-editable YAML format |")
    lines.append(f"| **Threats JSON** | `{repo_name}-threats.json` | Simplified threats list for programmatic use |")
    lines.append(f"| **Visual Report** | `{repo_name}-threat-model-visual.md` | Full Mermaid visualization report |")
    lines.append(f"| **Visual DOCX** | `{repo_name}-threat-model-visual.docx` | M365-compatible visual report |")
    lines.append("")


def _stride_description(letter: str) -> str:
    """Return a short description for each STRIDE category."""
    descs = {
        "S": "Impersonation of users/services via exposed credentials or weak auth",
        "T": "Unauthorized modification of data, code, or configuration",
        "R": "Actions without proper audit trail or accountability",
        "I": "Exposure of sensitive data, secrets, or internal details",
        "D": "Service disruption through resource exhaustion or misconfiguration",
        "E": "Gaining higher privileges than authorized (e.g., container root)",
    }
    return descs.get(letter, "")


def process_project(project_name: str, repo_name: str) -> bool:
    """Inject threat model section into a project's assessment report."""
    project_dir = os.path.join(PROJECTS_BASE, project_name)

    # Find report
    report_path = find_report(project_dir)
    if not report_path:
        print(f"  SKIP: {project_name} - no assessment report found")
        return False

    # Check if already injected
    with open(report_path, "r") as f:
        content = f.read()

    if "Threat Model (STRIDE Analysis)" in content:
        print(f"  SKIP: {project_name} - threat model section already present")
        return True

    # Load threat data
    tm_dir = os.path.join(project_dir, "threat-models")
    threats_path = os.path.join(tm_dir, f"{repo_name}-threats.json")
    otm_path = os.path.join(tm_dir, f"{repo_name}-threat-model.otm.json")

    threats_data = {}
    otm = {}

    if os.path.isfile(threats_path):
        with open(threats_path) as f:
            threats_data = json.load(f)
    if os.path.isfile(otm_path):
        with open(otm_path) as f:
            otm = json.load(f)

    if not threats_data and not otm:
        print(f"  SKIP: {project_name} - no threat model data")
        return False

    # Determine next section number
    section_num = get_next_section_number(content)

    # Build the threat model section
    tm_section = build_threat_model_section(repo_name, threats_data, otm, section_num)

    # Strip trailing whitespace from report, then append
    content = content.rstrip()
    content += "\n\n" + tm_section

    with open(report_path, "w") as f:
        f.write(content)

    threat_count = threats_data.get("totalThreats", 0)
    print(f"  INJECTED: {project_name} -> Section {section_num} ({threat_count} threats, {os.path.basename(report_path)})")
    return True


def main():
    print("=" * 70)
    print("JARVIS Framework - Threat Model Injection into Assessment Reports")
    print("=" * 70)
    print()

    success = 0
    for project_name, repo_name in PROJECTS:
        print(f"  Processing: {project_name}")
        if process_project(project_name, repo_name):
            success += 1

    print()
    print(f"  COMPLETE: Injected threat models into {success}/{len(PROJECTS)} reports")
    print()


if __name__ == "__main__":
    main()
