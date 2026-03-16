#!/usr/bin/env python3
"""
JARVIS Framework - Security Assessment Report Enhancer

Enhances existing security assessment project folders with:
1. Architecture diagrams (Mermaid) in comprehensive report
2. Data flow diagrams
3. Attack chain / threat map diagrams
4. Severity distribution diagrams
5. POM file dependency analysis (Java repos)
6. Enhanced multi-sheet Excel deliverables
7. NIST CSF 2.0 compliance mapping
8. Remediation tracking
9. Repository identification in all M365 documents (Rule 13)

Usage:
    python3 enhance_assessment_reports.py --project-dir /path/to/Project
    python3 enhance_assessment_reports.py --pattern "DBK-*"
"""

import argparse
import json
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

# Ensure JARVIS root on sys.path for local imports
_JARVIS_ROOT = Path(__file__).resolve().parent.parent
if str(_JARVIS_ROOT) not in sys.path:
    sys.path.insert(0, str(_JARVIS_ROOT))

from Automation.compliance_framework_mapper import (
    map_findings_to_frameworks,
    generate_compliance_markdown,
)
from Automation.blast_radius_enrichment import (
    enrich_findings as blast_radius_enrich,
    generate_blast_radius_markdown,
    generate_blast_radius_excel_sheet,
)
from Automation.false_positive_validator import (
    validate_all as fp_validate_all,
    generate_fp_markdown,
    generate_fp_excel_sheet,
)
from Automation.severity_mapping import normalize_semgrep

def extract_repo_info_from_project(project_path):
    """
    Extract repository information from project path and artifacts.
    Implements Rule 13: Repository Identification in M365 Documents
    """
    project_name = Path(project_path).name

    # Parse project folder name patterns
    # Expected formats: DFH-{repo-name}-Security-Assessment, NCR-{repo-name}-Security-Assessment
    if '-Security-Assessment' in project_name:
        parts = project_name.replace('-Security-Assessment', '').split('-')
        if len(parts) >= 2:
            owner_prefix = parts[0]  # DFH, NCR, etc.
            repo_name = '-'.join(parts[1:])

            # Map common prefixes to GitHub organizations
            org_mapping = {
                'DFH': 'dfh-digital-insight',
                'NCR': 'dfh-digital-insight',  # NCR is also under dfh-digital-insight
                'DBK': 'dfh-digital-insight'
            }

            owner = org_mapping.get(owner_prefix, 'dfh-digital-insight')

            return {
                'owner': owner,
                'repo': repo_name,
                'full_name': f"{owner}/{repo_name}",
                'url': f"https://github.com/{owner}/{repo_name}",
                'project_name': project_name,
                'assessment_date': datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')
            }

    # Fallback: try to extract from artifacts
    security_scan_dir = Path(project_path) / "security-scan-repos"
    if security_scan_dir.exists():
        for scan_dir in security_scan_dir.iterdir():
            if scan_dir.is_dir():
                dir_name = scan_dir.name
                if '-' in dir_name:
                    parts = dir_name.split('-', 1)
                    if len(parts) == 2:
                        owner, repo = parts
                        return {
                            'owner': owner,
                            'repo': repo.replace('-', '-'),
                            'full_name': f"{owner}/{repo}",
                            'url': f"https://github.com/{owner}/{repo}",
                            'project_name': project_name,
                            'assessment_date': datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')
                        }

    # Final fallback
    return {
        'owner': 'dfh-digital-insight',
        'repo': project_name.replace('-Security-Assessment', '').lower(),
        'full_name': f"dfh-digital-insight/{project_name.replace('-Security-Assessment', '').lower()}",
        'url': f"https://github.com/dfh-digital-insight/{project_name.replace('-Security-Assessment', '').lower()}",
        'project_name': project_name,
        'assessment_date': datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')
    }

# Ensure JARVIS root on sys.path for local imports
JARVIS_ROOT = Path(__file__).resolve().parent.parent
if str(JARVIS_ROOT) not in sys.path:
    sys.path.insert(0, str(JARVIS_ROOT))


try:
    import openpyxl
    from openpyxl.styles import Font, PatternFill
    from openpyxl.utils import get_column_letter
    HAS_OPENPYXL = True
except ImportError:
    HAS_OPENPYXL = False

PROJECTS_BASE = Path("/home/jarvis/Cursor_Projects/Projects")
SEVERITY_COLORS = {
    "critical": "FF1744", "high": "FF6D00",
    "medium": "FFD600", "low": "00C853", "info": "448AFF",
}


def load_json(path):
    try:
        with open(path) as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def calculate_risk_score(findings):
    """Derive risk score from findings when risk-score.json is missing."""
    weights = {"critical": 10, "high": 5, "medium": 2, "low": 0.5, "info": 0}
    weighted = sum(weights.get(sev, 0) * len(items) for sev, items in findings.items())
    # Scale: 100 = no findings, 0 = extreme risk. Cap weighted penalty at 100.
    score = max(0, round(100 - min(weighted, 100), 1))
    if score >= 80:
        rating = "LOW"
    elif score >= 60:
        rating = "MEDIUM"
    elif score >= 40:
        rating = "HIGH"
    else:
        rating = "CRITICAL"
    return {"score": score, "rating": rating, "method": "calculated_from_findings"}


def find_scan_results(project_dir):
    # Check both scan-results and security-scan-repos/*/artifacts locations
    scan_locations = [
        project_dir / "scan-results",
        project_dir / "security-scan-repos" / "*" / "artifacts"
    ]

    # Find the actual artifacts directory
    artifacts_dirs = list(project_dir.glob("security-scan-repos/*/artifacts"))
    if artifacts_dirs:
        scan_locations.append(artifacts_dirs[0])

    results = {}
    for sr in [project_dir / "scan-results"] + artifacts_dirs:
        if not sr.exists():
            continue

        for name in [
            "scan-manifest.json", "risk-score.json", "correlation-report.json",
            "semgrep.json", "trivy.json", "grype.json", "osv-scanner.json",
            "gitleaks.json", "checkov.json", "sbom.syft.cyclonedx.json",
        ]:
            data = load_json(sr / name)
            if data:
                results[name.replace(".json", "")] = data

    return results
    hadolint_path = sr / "hadolint.txt"
    if hadolint_path.exists():
        results["hadolint"] = hadolint_path.read_text()
    return results


def analyze_pom_files(project_dir):
    poms = list(project_dir.glob("security-scan-repos/**/pom.xml"))
    if not poms:
        return None
    all_deps = []
    parent_info = {}
    for pom_path in poms:
        try:
            tree = ET.parse(pom_path)
            root = tree.getroot()
            ns = ""
            if root.tag.startswith("{"):
                ns = root.tag.split("}")[0] + "}"
            # Parent info from root pom
            repo_dirs = [d.name for d in project_dir.glob("security-scan-repos/*") if d.is_dir()]
            if pom_path.parent.name in repo_dirs:
                parent_info = {
                    "groupId": root.findtext(f"{ns}groupId", ""),
                    "artifactId": root.findtext(f"{ns}artifactId", ""),
                    "version": root.findtext(f"{ns}version", ""),
                    "packaging": root.findtext(f"{ns}packaging", "jar"),
                }
            for dep in root.iter(f"{ns}dependency"):
                all_deps.append({
                    "groupId": dep.findtext(f"{ns}groupId", "unknown"),
                    "artifactId": dep.findtext(f"{ns}artifactId", "unknown"),
                    "version": dep.findtext(f"{ns}version", "${version}"),
                    "scope": dep.findtext(f"{ns}scope", "compile"),
                    "pom": str(pom_path.relative_to(project_dir)),
                })
            for plugin in root.iter(f"{ns}plugin"):
                aid = plugin.findtext(f"{ns}artifactId", "")
                if aid:
                    all_deps.append({
                        "groupId": plugin.findtext(f"{ns}groupId", "org.apache.maven.plugins"),
                        "artifactId": aid,
                        "version": plugin.findtext(f"{ns}version", "inherited"),
                        "scope": "plugin",
                        "pom": str(pom_path.relative_to(project_dir)),
                    })
        except ET.ParseError:
            continue
    seen = set()
    unique = []
    for d in all_deps:
        key = f"{d['groupId']}:{d['artifactId']}"
        if key not in seen:
            seen.add(key)
            unique.append(d)
    return {
        "parent": parent_info, "pom_count": len(poms),
        "total_dependencies": len(unique), "dependencies": unique,
        "by_scope": dict(Counter(d["scope"] for d in unique)),
    }


def extract_repo_languages(project_dir):
    manifest = load_json(project_dir / "scan-results" / "scan-manifest.json")
    langs = manifest.get("languages", {})
    if langs:
        return langs
    ext_map = {
        ".java": "Java", ".py": "Python", ".js": "JavaScript",
        ".ts": "TypeScript", ".go": "Go", ".xml": "XML",
        ".yaml": "YAML", ".yml": "YAML", ".sh": "Shell",
    }
    counts = Counter()
    for rd in project_dir.glob("security-scan-repos/*/"):
        for f in rd.rglob("*"):
            if f.is_file() and f.suffix in ext_map:
                counts[ext_map[f.suffix]] += 1
    return dict(counts.most_common(10))


def extract_findings(scan_results):
    findings = {"critical": [], "high": [], "medium": [], "low": [], "info": []}
    # Semgrep — Rule 12: use severity_mapping (ERROR + injection/shell-injection → CRITICAL)
    for r in scan_results.get("semgrep", {}).get("results", []):
        raw = r.get("extra", {}).get("severity", "INFO")
        check_id = r.get("check_id", "")
        sev = normalize_semgrep(raw, check_id).lower()
        findings.get(sev, findings["low"]).append({
            "tool": "Semgrep", "id": check_id,
            "file": r.get("path", ""),
            "line": r.get("start", {}).get("line", 0),
            "message": r.get("extra", {}).get("message", "")[:120],
            "severity": sev,
        })
    # Grype
    for m in scan_results.get("grype", {}).get("matches", []):
        v = m.get("vulnerability", {})
        sev = v.get("severity", "Unknown").lower()
        if sev == "negligible":
            sev = "info"
        pkg = m.get("artifact", {})
        loc_path = ""
        if pkg.get("locations"):
            loc_path = pkg["locations"][0].get("path", "")
        pkg_label = f"{pkg.get('name', '')}@{pkg.get('version', '')}"
        file_val = f"{loc_path} ({pkg_label})" if loc_path else pkg_label
        findings.get(sev, findings["info"]).append({
            "tool": "Grype", "id": v.get("id", ""),
            "file": file_val,
            "line": 0, "message": v.get("description", "")[:120],
        })
    # Trivy
    for rg in scan_results.get("trivy", {}).get("Results", []):
        target = rg.get("Target", "")
        for v in rg.get("Vulnerabilities", []):
            sev = v.get("Severity", "UNKNOWN").lower()
            pkg_label = f"{v.get('PkgName', '')}@{v.get('InstalledVersion', '')}"
            file_val = f"{target} ({pkg_label})" if target else pkg_label
            findings.get(sev, findings["info"]).append({
                "tool": "Trivy", "id": v.get("VulnerabilityID", ""),
                "file": file_val,
                "line": 0, "message": v.get("Title", "")[:120],
            })
    # Gitleaks
    gl = scan_results.get("gitleaks", [])
    if isinstance(gl, list):
        for leak in gl:
            findings["high"].append({
                "tool": "Gitleaks", "id": leak.get("RuleID", ""),
                "file": leak.get("File", ""),
                "line": leak.get("StartLine", 0),
                "message": f"Secret: {leak.get('Description', '')}",
            })
    # Checkov (may be list of check_types or a dict)
    checkov_raw = scan_results.get("checkov", {})
    checkov_groups = []
    if isinstance(checkov_raw, list):
        checkov_groups = checkov_raw
    elif isinstance(checkov_raw, dict):
        checkov_groups = [checkov_raw]
    for cg in checkov_groups:
        if not isinstance(cg, dict):
            continue
        failed = cg.get("results", {})
        if isinstance(failed, dict):
            failed = failed.get("failed_checks", [])
        elif isinstance(failed, list):
            # results is already the list
            pass
        else:
            failed = []
        for chk in failed:
            if not isinstance(chk, dict):
                continue
            sev = "low" if "CKV_DOCKER" in chk.get("check_id", "") else "medium"
            findings[sev].append({
                "tool": "Checkov", "id": chk.get("check_id", ""),
                "file": chk.get("file_path", ""),
                "line": chk.get("file_line_range", [0])[0] if chk.get("file_line_range") else 0,
                "message": chk.get("check_name", "")[:120],
            })
    return findings


# ── Mermaid Diagram Generators ─────────────────────────────────────────

def gen_architecture(repo_name, languages, pom_data, has_dockerfile):
    lang = list(languages.keys())[0] if languages else "Unknown"
    fw = ""
    if pom_data:
        deps_str = " ".join(d["artifactId"] for d in pom_data.get("dependencies", []))
        if "spring" in deps_str.lower():
            fw = "Spring"
        elif "liferay" in deps_str.lower():
            fw = "Liferay"
        else:
            fw = "Java/Maven"
    elif "TypeScript" in languages or "JavaScript" in languages:
        fw = "Node.js"
    elif "Python" in languages:
        fw = "Python"
    app_label = f"{repo_name}<br/>({fw or lang})"
    lines = ['```mermaid', 'flowchart LR']
    lines.append('    subgraph tz_ext["Trust Zone: External"]')
    lines.append('        client["Client / Browser"]')
    lines.append('    end')
    lines.append('    subgraph tz_app["Trust Zone: Application"]')
    lines.append(f'        app["{app_label}"]')
    if "ui" in repo_name.lower() or "bff" in repo_name.lower():
        lines.append('        api["API Gateway / BFF"]')
    if pom_data:
        top3 = [d["artifactId"] for d in pom_data.get("dependencies", []) if d["scope"] == "compile"][:3]
        if top3:
            lines.append(f'        deps["Key Deps<br/>{"<br/>".join(top3)}"]')
    lines.append('    end')
    lines.append('    subgraph tz_cicd["Trust Zone: CI/CD"]')
    lines.append('        gha["GitHub Actions"]')
    if has_dockerfile:
        lines.append('        docker["Docker Build"]')
    lines.append('    end')
    lines.append('    subgraph tz_data["Trust Zone: Data"]')
    lines.append('        db["Database / Data Store"]')
    lines.append('    end')
    lines.append('    client --> app')
    if "ui" in repo_name.lower() or "bff" in repo_name.lower():
        lines.append('    app --> api')
        lines.append('    api --> db')
    else:
        lines.append('    app --> db')
    lines.append('    gha --> app')
    if has_dockerfile:
        lines.append('    gha --> docker')
    lines.append('```')
    return "\n".join(lines)


def gen_data_flow(repo_name, pom_data, findings):
    has_secrets = any(f["tool"] == "Gitleaks" for f in findings.get("high", []))
    has_sast = any(f["tool"] == "Semgrep" for f in findings.get("high", []) + findings.get("critical", []))
    has_sca = any(f["tool"] in ("Grype", "Trivy") for f in findings.get("high", []) + findings.get("critical", []))
    lines = ['```mermaid', 'flowchart TD']
    lines.append('    subgraph ingress["Data Ingress"]')
    lines.append('        req["HTTP Requests<br/>(Headers, Body, Params)"]')
    lines.append('        config["Configuration<br/>(env, YAML, properties)"]')
    lines.append('    end')
    lines.append('    subgraph processing["Processing Layer"]')
    if "bff" in repo_name.lower() or "ui" in repo_name.lower():
        lines.append('        route["Request Router"]')
        lines.append('        render["View Rendering"]')
    else:
        lines.append('        ctrl["Controller / Handler"]')
        lines.append('        svc["Service / Business Logic"]')
    lines.append('    end')
    lines.append('    subgraph deps["Dependency Layer"]')
    if pom_data:
        lines.append(f'        libs["{pom_data["total_dependencies"]} Dependencies"]')
    else:
        lines.append('        libs["Third-Party Libraries"]')
    lines.append('    end')
    lines.append('    subgraph egress["Data Egress"]')
    lines.append('        db["Data Store"]')
    lines.append('        ext_api["External APIs"]')
    lines.append('        resp["HTTP Response"]')
    lines.append('    end')
    lines.append('    req --> processing')
    lines.append('    config --> processing')
    lines.append('    processing --> deps')
    lines.append('    processing --> egress')
    if has_secrets:
        lines.append('    config -. "Secret Detected" .-> processing')
        lines.append('    style config fill:#ff6d00,color:#fff')
    if has_sast:
        lines.append('    processing -. "SAST Finding" .-> egress')
        lines.append('    style processing fill:#ffd600,color:#000')
    if has_sca:
        lines.append('    deps -. "Vulnerable Dep" .-> processing')
        lines.append('    style deps fill:#ff1744,color:#fff')
    lines.append('```')
    return "\n".join(lines)


def gen_threat_map(findings):
    tool_counts = Counter()
    sev_counts = {}
    for sev, items in findings.items():
        sev_counts[sev] = len(items)
        for item in items:
            tool_counts[item["tool"]] += 1
    lines = ['```mermaid', 'flowchart TD']
    lines.append('    subgraph surface["Attack Surface"]')
    nodes = []
    for tool, label, sev_target in [
        ("Semgrep", "SAST Findings", "high"),
        ("Grype", "SCA Vulnerabilities", "high"),
        ("Trivy", "SCA (Trivy)", "high"),
        ("Gitleaks", "Secret Detection", "high"),
        ("Checkov", "IaC / Container", "medium"),
    ]:
        c = tool_counts.get(tool, 0)
        if c > 0:
            node_id = tool.lower()
            lines.append(f'        {node_id}["{label}<br/>{c} findings"]')
            nodes.append((node_id, sev_target))
    lines.append('    end')
    lines.append('    subgraph impact["Impact"]')
    shown_sevs = []
    for sev in ["critical", "high", "medium", "low"]:
        if sev_counts.get(sev, 0) > 0:
            lines.append(f'        {sev}["{sev.upper()}<br/>{sev_counts[sev]}"]')
            shown_sevs.append(sev)
    lines.append('    end')
    for node_id, sev_target in nodes:
        target = sev_target if sev_target in shown_sevs else (shown_sevs[0] if shown_sevs else None)
        if target:
            lines.append(f'    {node_id} --> {target}')
    for sev in shown_sevs:
        if sev in SEVERITY_COLORS:
            lines.append(f'    style {sev} fill:#{SEVERITY_COLORS[sev]},color:#fff')
    lines.append('```')
    return "\n".join(lines)


# JARVIS Rule 09: severity colors BY NAME — Critical=red, High=orange, Medium=yellow, Low=green (always)
SEVERITY_HEX = {
    "critical": "#dc3545",
    "high": "#fd7e14",
    "medium": "#ffc107",
    "low": "#28a745",
    "info": "#17a2b8",
}


def gen_severity_pie(findings):
    """Generate severity distribution. Color is BY SEVERITY NAME (Critical always red, etc.);
    Mermaid pie assigns by slice order, so we use a flowchart with explicit style per node."""
    counts = {s: len(v) for s, v in findings.items() if v}
    if not counts:
        return ""
    order = ["critical", "high", "medium", "low", "info"]
    present = [s for s in order if s in counts]
    if not present:
        return ""
    lines = [
        "```mermaid",
        "flowchart LR",
        '    subgraph sev["Finding Severity Distribution"]',
    ]
    for s in present:
        label = s.title()
        lines.append(f'        {s}["{label}: {counts[s]}"]')
    lines.append("    end")
    for s in present:
        hex_color = SEVERITY_HEX.get(s, "#6c757d")
        text_color = "#fff" if s in ("critical", "high", "low", "info") else "#000"
        lines.append(f"    style {s} fill:{hex_color},color:{text_color}")
    lines.append("```")
    return "\n".join(lines)


def gen_assessment_pipeline(scan_results, findings):
    """Generate Assessment Pipeline diagram: tools run and finding counts (Rule 12.8.9)."""
    tool_counts = Counter(f["tool"] for bucket in findings.values() for f in bucket)
    # Tools that may have run (from scan_results) so we show 0 when no findings
    tool_keys = [
        ("semgrep", "Semgrep"),
        ("grype", "Grype"),
        ("trivy", "Trivy"),
        ("gitleaks", "Gitleaks"),
        ("checkov", "Checkov"),
    ]
    counts_by_tool = {}
    for key, display in tool_keys:
        if key in scan_results:
            counts_by_tool[display] = tool_counts.get(display, 0)
    # Add any other tools that have findings (e.g. Trufflehog)
    for tool, c in tool_counts.items():
        if tool not in counts_by_tool:
            counts_by_tool[tool] = c
    if not counts_by_tool:
        return ""
    total = sum(counts_by_tool.values())
    lines = [
        "```mermaid",
        "flowchart LR",
        '    repo["Repository"]',
    ]
    node_ids = []
    for i, (tool, count) in enumerate(counts_by_tool.items()):
        nid = tool.lower().replace(" ", "_")[:12]
        lines.append(f'    {nid}["{tool}<br/>{count}"]')
        node_ids.append((nid, tool))
    lines.append('    total["Total<br/>' + str(total) + '"]')
    lines.append("    repo --> " + node_ids[0][0])
    for i in range(len(node_ids) - 1):
        lines.append(f"    {node_ids[i][0]} --> {node_ids[i + 1][0]}")
    if node_ids:
        lines.append(f"    {node_ids[-1][0]} --> total")
    lines.append("```")
    return "\n".join(lines)


def gen_pom_section(pom_data):
    if not pom_data:
        return ""
    lines = ["## POM / Dependency Analysis", "",
             f"**POM files analyzed:** {pom_data['pom_count']}",
             f"**Total unique dependencies:** {pom_data['total_dependencies']}", "",
             "### Dependency Scope Breakdown", "",
             "| Scope | Count |", "|---|---|"]
    for scope, count in sorted(pom_data["by_scope"].items(), key=lambda x: -x[1]):
        lines.append(f"| {scope} | {count} |")
    if pom_data.get("parent", {}).get("artifactId"):
        p = pom_data["parent"]
        lines.extend(["", "### Project Coordinates", "",
                       f"- **Group ID:** `{p.get('groupId', 'N/A')}`",
                       f"- **Artifact ID:** `{p.get('artifactId', 'N/A')}`",
                       f"- **Version:** `{p.get('version', 'N/A')}`",
                       f"- **Packaging:** `{p.get('packaging', 'jar')}`"])
    deps = pom_data.get("dependencies", [])[:30]
    if deps:
        lines.extend(["", "### Dependency Inventory (Top 30)", "",
                       "| Group ID | Artifact ID | Version | Scope |",
                       "|---|---|---|---|"])
        for d in deps:
            lines.append(f"| {d['groupId']} | {d['artifactId']} | {d['version']} | {d['scope']} |")
    # Dep graph
    compile_deps = [d for d in pom_data.get("dependencies", []) if d["scope"] in ("compile", "runtime")][:12]
    if compile_deps:
        root = pom_data.get("parent", {}).get("artifactId", "app")
        lines.extend(["", "### Dependency Graph", "", "```mermaid", "flowchart TD"])
        lines.append(f'    root["{root}"]')
        for i, d in enumerate(compile_deps):
            label = f"{d['artifactId']}<br/>{d['version']}"
            lines.append(f'    dep{i}["{label}"]')
            lines.append(f'    root --> dep{i}')
        lines.append("```")
    return "\n".join(lines)


def gen_compliance_mapping(findings):
    """Generate full compliance framework mapping using the mapper module."""
    framework_map = map_findings_to_frameworks(findings)
    return generate_compliance_markdown(framework_map)


# ── Excel Generator ────────────────────────────────────────────────────

def generate_excel(project_dir, repo_name, findings, pom_data, scan_results, risk_score, repo_info=None):
    if not HAS_OPENPYXL:
        print("    WARNING: openpyxl not installed, skipping Excel")
        return
    wb = openpyxl.Workbook()
    hfont = Font(bold=True, color="FFFFFF", size=11)
    hfill = PatternFill(start_color="1a237e", fill_type="solid")

    def style_hdr(ws, n):
        for c in range(1, n + 1):
            cell = ws.cell(row=1, column=c)
            cell.font = hfont
            cell.fill = hfill

    # Sheet 1: Executive Summary
    ws = wb.active
    ws.title = "Executive Summary"
    ws.column_dimensions["A"].width = 35
    ws.column_dimensions["B"].width = 50
    risk = risk_score or {}

    # Rule 13: Repository identification in Excel
    if repo_info:
        rows = [
            ("Repository", repo_info['full_name']),
            ("GitHub URL", repo_info['url']),
            ("Assessment Date", repo_info['assessment_date']),
            ("JARVIS Project", repo_info['project_name']),
            ("Framework", "JARVIS v2.0 / NIST CSF 2.0"),
            ("Risk Score", risk.get("score", "N/A")),
        ]
        # Set workbook properties for Rule 13
        wb.properties.title = f"{repo_info['repo']} Security Assessment"
        wb.properties.subject = f"Repository: {repo_info['full_name']}"
        wb.properties.keywords = repo_info['url']
        wb.properties.description = f"GitHub: {repo_info['url']} | Scanned: {repo_info['assessment_date']}"
    else:
        rows = [
            ("Repository", repo_name),
            ("Assessment Date", datetime.now(timezone.utc).strftime("%Y-%m-%d")),
            ("Framework", "JARVIS v2.0 / NIST CSF 2.0"),
            ("Risk Score", risk.get("score", "N/A")),
        ("Risk Rating", risk.get("rating", "N/A")),
        ("", ""),
        ("FINDING SEVERITY", "COUNT"),
        ("Critical", len(findings.get("critical", []))),
        ("High", len(findings.get("high", []))),
        ("Medium", len(findings.get("medium", []))),
        ("Low", len(findings.get("low", []))),
        ("Info", len(findings.get("info", []))),
        ("Total", sum(len(v) for v in findings.values())),
    ]
    tc = Counter()
    for items in findings.values():
        for item in items:
            tc[item["tool"]] += 1
    rows.append(("", ""))
    rows.append(("TOOL COVERAGE", "FINDINGS"))
    for tool, count in tc.most_common():
        rows.append((tool, count))
    for ri, (label, value) in enumerate(rows, 1):
        ws.cell(row=ri, column=1, value=label).font = Font(bold=True)
        ws.cell(row=ri, column=2, value=value)

    # Sheet 2: All Findings
    # Rule 13: Include repo name in sheet names (truncated to avoid 31-char Excel limit)
    if repo_info:
        short_repo = repo_info['repo'][:15] if len(repo_info['repo']) > 15 else repo_info['repo']
        sheet_suffix = f"-{short_repo}"
    else:
        sheet_suffix = ""
    ws2 = wb.create_sheet(f"All Findings{sheet_suffix}")
    hdrs = ["Severity", "Tool", "ID", "File", "Line", "Description"]
    for ci, h in enumerate(hdrs, 1):
        ws2.cell(row=1, column=ci, value=h)
    style_hdr(ws2, len(hdrs))
    row = 2
    for sev in ["critical", "high", "medium", "low", "info"]:
        for item in findings.get(sev, []):
            ws2.cell(row=row, column=1, value=sev.upper())
            c = ws2.cell(row=row, column=1)
            if sev in SEVERITY_COLORS:
                c.fill = PatternFill(start_color=SEVERITY_COLORS[sev], fill_type="solid")
                if sev in ("critical", "high"):
                    c.font = Font(color="FFFFFF", bold=True)
            ws2.cell(row=row, column=2, value=item["tool"])
            ws2.cell(row=row, column=3, value=item["id"])
            ws2.cell(row=row, column=4, value=item["file"])
            ws2.cell(row=row, column=5, value=item["line"])
            ws2.cell(row=row, column=6, value=item["message"])
            row += 1
    for ci in range(1, 7):
        ws2.column_dimensions[get_column_letter(ci)].width = [12, 12, 30, 45, 8, 60][ci - 1]

    # Sheet 3: SCA Vulnerabilities
    ws3 = wb.create_sheet(f"SCA Vulnerabilities{sheet_suffix}")
    sca_h = ["CVE ID", "Package", "Installed Version", "Fixed Version", "Severity", "Tool", "Description"]
    for ci, h in enumerate(sca_h, 1):
        ws3.cell(row=1, column=ci, value=h)
    style_hdr(ws3, len(sca_h))
    row = 2
    for m in scan_results.get("grype", {}).get("matches", []):
        v = m.get("vulnerability", {})
        pkg = m.get("artifact", {})
        fix_vers = v.get("fix", {}).get("versions", [])
        ws3.cell(row=row, column=1, value=v.get("id", ""))
        ws3.cell(row=row, column=2, value=pkg.get("name", ""))
        ws3.cell(row=row, column=3, value=pkg.get("version", ""))
        ws3.cell(row=row, column=4, value=fix_vers[0] if fix_vers else "N/A")
        ws3.cell(row=row, column=5, value=v.get("severity", ""))
        ws3.cell(row=row, column=6, value="Grype")
        ws3.cell(row=row, column=7, value=v.get("description", "")[:200])
        row += 1
    for rg in scan_results.get("trivy", {}).get("Results", []):
        for v in rg.get("Vulnerabilities", []):
            ws3.cell(row=row, column=1, value=v.get("VulnerabilityID", ""))
            ws3.cell(row=row, column=2, value=v.get("PkgName", ""))
            ws3.cell(row=row, column=3, value=v.get("InstalledVersion", ""))
            ws3.cell(row=row, column=4, value=v.get("FixedVersion", "N/A"))
            ws3.cell(row=row, column=5, value=v.get("Severity", ""))
            ws3.cell(row=row, column=6, value="Trivy")
            ws3.cell(row=row, column=7, value=v.get("Title", "")[:200])
            row += 1
    for ci in range(1, 8):
        ws3.column_dimensions[get_column_letter(ci)].width = [18, 30, 18, 18, 12, 10, 50][ci - 1]

    # Sheet 4: SAST
    ws4 = wb.create_sheet(f"SAST Findings{sheet_suffix}")
    sast_h = ["Check ID", "File", "Line", "Severity", "Message", "CWE"]
    for ci, h in enumerate(sast_h, 1):
        ws4.cell(row=1, column=ci, value=h)
    style_hdr(ws4, len(sast_h))
    row = 2
    for r in scan_results.get("semgrep", {}).get("results", []):
        meta = r.get("extra", {}).get("metadata", {})
        ws4.cell(row=row, column=1, value=r.get("check_id", ""))
        ws4.cell(row=row, column=2, value=r.get("path", ""))
        ws4.cell(row=row, column=3, value=r.get("start", {}).get("line", 0))
        # Rule 12: never raw tool labels; use normalized severity (ERROR+injection → CRITICAL)
        ws4.cell(row=row, column=4, value=normalize_semgrep(r.get("extra", {}).get("severity", ""), r.get("check_id", "")))
        ws4.cell(row=row, column=5, value=r.get("extra", {}).get("message", "")[:200])
        cwe = meta.get("cwe", [])
        ws4.cell(row=row, column=6, value=", ".join(cwe if isinstance(cwe, list) else [str(cwe)]))
        row += 1
    for ci in range(1, 7):
        ws4.column_dimensions[get_column_letter(ci)].width = [40, 45, 8, 12, 60, 20][ci - 1]

    # Sheet 5: Secrets
    ws5 = wb.create_sheet(f"Secrets{sheet_suffix}")
    sec_h = ["Rule ID", "File", "Line", "Description", "Entropy", "Commit", "Author"]
    for ci, h in enumerate(sec_h, 1):
        ws5.cell(row=1, column=ci, value=h)
    style_hdr(ws5, len(sec_h))
    row = 2
    gl = scan_results.get("gitleaks", [])
    if isinstance(gl, list):
        for leak in gl:
            ws5.cell(row=row, column=1, value=leak.get("RuleID", ""))
            ws5.cell(row=row, column=2, value=leak.get("File", ""))
            ws5.cell(row=row, column=3, value=leak.get("StartLine", 0))
            ws5.cell(row=row, column=4, value=leak.get("Description", ""))
            ws5.cell(row=row, column=5, value=leak.get("Entropy", 0))
            ws5.cell(row=row, column=6, value=str(leak.get("Commit", ""))[:8])
            ws5.cell(row=row, column=7, value=leak.get("Author", ""))
            row += 1
    for ci in range(1, 8):
        ws5.column_dimensions[get_column_letter(ci)].width = [20, 40, 8, 35, 10, 12, 25][ci - 1]

    # Sheet 6: POM Dependencies
    if pom_data and pom_data.get("dependencies"):
        ws6 = wb.create_sheet(f"POM Dependencies{sheet_suffix}")
        pom_h = ["Group ID", "Artifact ID", "Version", "Scope", "POM File"]
        for ci, h in enumerate(pom_h, 1):
            ws6.cell(row=1, column=ci, value=h)
        style_hdr(ws6, len(pom_h))
        for ri, dep in enumerate(pom_data["dependencies"], 2):
            ws6.cell(row=ri, column=1, value=dep["groupId"])
            ws6.cell(row=ri, column=2, value=dep["artifactId"])
            ws6.cell(row=ri, column=3, value=dep["version"])
            ws6.cell(row=ri, column=4, value=dep["scope"])
            ws6.cell(row=ri, column=5, value=dep["pom"])
        for ci in range(1, 6):
            ws6.column_dimensions[get_column_letter(ci)].width = [35, 35, 20, 12, 50][ci - 1]

    # Sheet 7: SBOM Components
    sbom = scan_results.get("sbom.syft.cyclonedx", {})
    components = sbom.get("components", [])
    if components:
        ws7 = wb.create_sheet(f"SBOM Components{sheet_suffix}")
        sbom_h = ["Name", "Version", "Type", "PURL", "Licenses"]
        for ci, h in enumerate(sbom_h, 1):
            ws7.cell(row=1, column=ci, value=h)
        style_hdr(ws7, len(sbom_h))
        for ri, comp in enumerate(components[:500], 2):
            ws7.cell(row=ri, column=1, value=comp.get("name", ""))
            ws7.cell(row=ri, column=2, value=comp.get("version", ""))
            ws7.cell(row=ri, column=3, value=comp.get("type", ""))
            ws7.cell(row=ri, column=4, value=comp.get("purl", ""))
            lics = comp.get("licenses", [])
            ws7.cell(row=ri, column=5, value=", ".join(
                lic.get("license", {}).get("id", "") for lic in lics if isinstance(lic, dict)
            ))
        for ci in range(1, 6):
            ws7.column_dimensions[get_column_letter(ci)].width = [35, 15, 12, 55, 20][ci - 1]

    # Sheet 8: Remediation Tracking
    ws8 = wb.create_sheet(f"Remediation Tracking{sheet_suffix}")
    rem_h = ["Priority", "Finding ID", "Severity", "Tool", "Description",
             "Remediation Action", "Status", "Owner", "Due Date", "Notes"]
    for ci, h in enumerate(rem_h, 1):
        ws8.cell(row=1, column=ci, value=h)
    style_hdr(ws8, len(rem_h))
    row = 2
    pri = 1
    for sev in ["critical", "high", "medium", "low"]:
        for item in findings.get(sev, [])[:20]:
            ws8.cell(row=row, column=1, value=f"P{pri}")
            ws8.cell(row=row, column=2, value=item["id"])
            ws8.cell(row=row, column=3, value=sev.upper())
            ws8.cell(row=row, column=4, value=item["tool"])
            ws8.cell(row=row, column=5, value=item["message"][:100])
            ws8.cell(row=row, column=6, value="")
            ws8.cell(row=row, column=7, value="Open")
            ws8.cell(row=row, column=8, value="")
            ws8.cell(row=row, column=9, value="")
            ws8.cell(row=row, column=10, value="")
            row += 1
            pri += 1
    for ci in range(1, 11):
        ws8.column_dimensions[get_column_letter(ci)].width = [8, 30, 10, 10, 45, 40, 10, 15, 12, 25][ci - 1]

    # Sheet 9: Compliance Framework Mapping
    fw_map = map_findings_to_frameworks(findings)
    ws9 = wb.create_sheet(f"Compliance Mapping{sheet_suffix}")
    comp_h = ["Framework", "Control ID", "Control Name", "Findings", "Max Severity"]
    for ci, h in enumerate(comp_h, 1):
        ws9.cell(row=1, column=ci, value=h)
    style_hdr(ws9, len(comp_h))
    crow = 2
    for fw_name, fw_key in [
        ("OWASP Top 10", "owasp_top10"), ("PCI DSS 4.0", "pci_dss"),
        ("NIST CSF 2.0", "nist_csf"), ("OWASP ASVS 4.0", "asvs"),
        ("MITRE ATT&CK", "mitre_attack"),
    ]:
        for ctrl_id, data in fw_map.get(fw_key, {}).items():
            ws9.cell(row=crow, column=1, value=fw_name)
            ws9.cell(row=crow, column=2, value=ctrl_id)
            ws9.cell(row=crow, column=3, value=data.get("name", ""))
            ws9.cell(row=crow, column=4, value=data.get("count", 0))
            max_sev = data.get("severities", ["info"])[0] if data.get("severities") else "info"
            ws9.cell(row=crow, column=5, value=max_sev.upper())
            crow += 1
    for ci in range(1, 6):
        ws9.column_dimensions[get_column_letter(ci)].width = [18, 15, 55, 10, 12][ci - 1]

    # Sheet 10: Dependency Validation (Java repos)
    dep_val_path = project_dir / "scan-results" / "dependency-validation.json"
    if dep_val_path.exists():
        dep_val = load_json(dep_val_path)
        validations = dep_val.get("validations", [])
        if validations:
            ws10 = wb.create_sheet(f"Dep Validation{sheet_suffix}")
            dv_h = ["CVE", "Package", "Scope", "In SBOM", "Imported", "Classification", "Reason"]
            for ci, h in enumerate(dv_h, 1):
                ws10.cell(row=1, column=ci, value=h)
            style_hdr(ws10, len(dv_h))
            for drow, v in enumerate(validations, 2):
                ws10.cell(row=drow, column=1, value=v.get("cve_id", ""))
                ws10.cell(row=drow, column=2, value=v.get("package", ""))
                ws10.cell(row=drow, column=3, value=v.get("scope", ""))
                ws10.cell(row=drow, column=4, value="Yes" if v.get("in_sbom") else "No")
                ws10.cell(row=drow, column=5, value=v.get("imported_in_code", ""))
                cls = v.get("classification", "")
                cell = ws10.cell(row=drow, column=6, value=cls)
                if cls == "FALSE_POSITIVE":
                    cell.fill = PatternFill(start_color="00C853", fill_type="solid")
                elif cls == "CONFIRMED":
                    cell.fill = PatternFill(start_color="FF6D00", fill_type="solid")
                    cell.font = Font(color="FFFFFF", bold=True)
                ws10.cell(row=drow, column=7, value=v.get("reason", ""))
            for ci in range(1, 8):
                ws10.column_dimensions[get_column_letter(ci)].width = [22, 30, 10, 10, 15, 18, 55][ci - 1]

    # Sheet: Blast Radius & Exploitability
    artifacts_dirs = list(project_dir.glob("security-scan-repos/*/artifacts"))
    if artifacts_dirs:
        br_json_path = artifacts_dirs[0] / "blast-radius-enrichment.json"
        if br_json_path.exists():
            try:
                enrichment = json.loads(br_json_path.read_text())
                generate_blast_radius_excel_sheet(wb, enrichment, repo_info)
            except Exception as e:
                print(f"    Warning: blast radius Excel sheet failed: {e}", file=sys.stderr)

    # Sheet: FP Validation (Rule 15)
    if artifacts_dirs:
        fp_json_path = artifacts_dirs[0] / "fp-validation.json"
        if fp_json_path.exists():
            try:
                fp_data = json.loads(fp_json_path.read_text())
                generate_fp_excel_sheet(wb, fp_data, repo_info)
            except Exception as e:
                print(f"    Warning: FP validation Excel sheet failed: {e}", file=sys.stderr)

    # Rule 13: Repository identification in filename
    if repo_info:
        filename = f"{repo_info['owner'].upper()}-{repo_info['repo']}-Security-Assessment-{datetime.now(timezone.utc).strftime('%Y%m%d')}.xlsx"
    else:
        filename = f"{repo_name}-Security-Assessment.xlsx"

    out_path = project_dir / "deliverables" / filename
    wb.save(str(out_path))
    sheet_count = len(wb.sheetnames)
    print(f"    Saved Excel: {out_path.name} ({sheet_count} sheets, {row - 2} remediation items)")


# ── Report Enhancement ─────────────────────────────────────────────────
#
# ENFORCED RULE (Rule 12, Section 8):
#   The enhancer OWNS sections 3, 4, 10, 11, 12, 13 of the COMPREHENSIVE
#   report.  These sections contain auto-generated Mermaid diagrams,
#   compliance mappings, and POM analysis.  The enhancer ALWAYS regenerates
#   them — any manually-written versions are stripped and replaced.
#
#   AI agents MUST NOT write these sections in stub reports.  Doing so
#   previously caused the enhancer to skip injection ("sufficient content")
#   leaving reports without rich diagrams.  This is now prevented by the
#   _strip_enhancer_owned_sections() helper which removes stale content
#   before injection, and by the JARVIS-ENHANCED marker which records
#   when enhancement ran.
# ───────────────────────────────────────────────────────────────────────

# ---------------------------------------------------------------------------
# Attack Path Analysis — Phase 11
# Generates per-blast-type Mermaid kill chain diagrams from blast-radius data.
# ---------------------------------------------------------------------------

def _mmd(text: str, max_len: int = 55) -> str:
    """Sanitize text for Mermaid labels: no literal \\n, sanitize special chars, truncate.

    Replacement order matters — & must come first so entities like &#35; don't
    get their & double-escaped to &amp;.
    """
    text = str(text).replace("\\", "/")
    for ch, rep in [("&", "&amp;"), ("#", "&#35;"), ("<", "&lt;"), (">", "&gt;")]:
        text = text.replace(ch, rep)
    if len(text) > max_len:
        text = text[:max_len - 3] + "..."
    return text


def _path_secret_exposure(findings: list, repo_name: str, path_num: int, count: int) -> str:
    """Attack path: credential theft via hardcoded secret in source code."""
    # Pick up to 2 representative files (last 2 path components for readability)
    files = []
    for f in findings[:2]:
        fp = f.get("file", "source code").replace("\\", "/")
        parts = fp.split("/")
        files.append(_mmd("/".join(parts[-2:]) if len(parts) > 1 else fp, 42))
    file_note = files[0] if files else "source code"
    sev = findings[0].get("severity", "high").upper()
    rn = _mmd(repo_name, 28)
    return "\n".join([
        f"### Attack Path {path_num} — Credential Theft via Exposed Secrets",
        "",
        f"**{count} exposed credential(s) detected.** Hardcoded secrets in source "
        "code enable direct system access — no vulnerability exploitation required.",
        "",
        "```mermaid",
        "sequenceDiagram",
        "    actor Attacker",
        f'    participant Repo as {rn} Repository',
        f'    participant File as Exposed File<br/>({file_note})',
        "    participant Target as Target API / Cloud Service",
        "    participant Internal as Internal Systems",
        "",
        "    Attacker->>Repo: Clone or browse repository",
        f"    Repo-->>Attacker: Discovers hardcoded credential ({count} occurrence(s))",
        "    Attacker->>File: Extract API key or password from source",
        "    Attacker->>Target: Authenticate with stolen credential",
        "    Target-->>Attacker: Access granted — no exploit required",
        "    Attacker->>Internal: Lateral movement and data exfiltration",
        f"    Note over Attacker,Internal: Severity: {sev}<br/>Fix: Rotate keys and purge from git history",
        "```",
    ])


def _path_dependency_vuln(findings: list, repo_name: str, path_num: int, count: int) -> str:
    """Attack path: vulnerable third-party library exploitation."""
    top = sorted(findings, key=lambda f: f.get("cvss_base") or 0, reverse=True)[0]
    cve = _mmd(top.get("cve") or top.get("id", "CVE-Unknown"), 22)
    pkg = _mmd(top.get("package", "dependency"), 28)
    fix = _mmd(top.get("fix_version", "latest patched version"), 22)
    cvss = top.get("cvss_base", "N/A")
    sev = top.get("severity", "high").upper()
    rn = _mmd(repo_name, 26)
    return "\n".join([
        f"### Attack Path {path_num} — Vulnerable Dependency Exploitation",
        "",
        f"**{count} vulnerable dependenc{'y' if count == 1 else 'ies'} found.** "
        "Attackers exploit known CVEs in third-party libraries to compromise the application.",
        "",
        "```mermaid",
        "sequenceDiagram",
        "    actor Attacker",
        "    participant Net as Network / Internet",
        f"    participant App as {rn} Service",
        f"    participant Dep as Vulnerable: {pkg}<br/>({cve})",
        "    participant Data as Backend Data / Systems",
        "",
        "    Attacker->>Net: Send crafted malicious request",
        "    Net->>App: Request reaches application layer",
        "    App->>Dep: Request triggers vulnerable code path",
        f"    Dep-->>Attacker: Exploit succeeds (CVSS {cvss} — {sev})",
        "    Attacker->>Data: Access unauthorized resources",
        f"    Note over Attacker,Data: {cve}<br/>Fix: upgrade {pkg} to {fix}",
        "```",
    ])


def _path_code_vuln(blast_type: str, findings: list, repo_name: str, path_num: int, count: int) -> str:
    """Attack path: SAST code vulnerability (RCE, SQLi, XSS, SSRF, etc.)."""
    _labels = {
        "rce":            ("Remote Code Execution",     "crafted command injection payload", "OS / Shell"),
        "sqli":           ("SQL Injection",              "malicious SQL payload",             "Database"),
        "xss":            ("Cross-Site Scripting",       "malicious script payload",          "Victim Browser"),
        "ssrf":           ("Server-Side Request Forgery","crafted internal URL",              "Internal Network"),
        "path_traversal": ("Path Traversal",             "directory traversal (../)",         "Filesystem"),
        "deserialization":("Insecure Deserialization",   "malicious serialized object",       "Application Runtime"),
        "auth_bypass":    ("Authentication Bypass",      "crafted auth request",              "Protected Resources"),
    }
    name, payload_desc, target = _labels.get(
        blast_type, ("Code Vulnerability", "malicious payload", "System")
    )
    top = findings[0]
    fid  = _mmd(top.get("id", ""), 20)
    ffile = _mmd(top.get("file", "codebase"), 34)
    sev  = top.get("severity", "high").upper()
    return "\n".join([
        f"### Attack Path {path_num} — {name}",
        "",
        f"**{count} finding(s) of type `{blast_type}`.** "
        f"Attacker submits {payload_desc} to reach vulnerable code.",
        "",
        "```mermaid",
        "sequenceDiagram",
        "    actor Attacker",
        "    participant Input as Application Input / API Endpoint",
        f"    participant Code as Vulnerable Code<br/>({ffile})",
        f"    participant Sys as {_mmd(target, 30)}",
        "",
        f"    Attacker->>Input: Submit {_mmd(payload_desc, 38)}",
        "    Input->>Code: Input reaches unsanitized code path",
        "    Code->>Sys: Payload executes in privileged context",
        f"    Sys-->>Attacker: {_mmd(name, 35)} confirmed ({sev})",
        f"    Note over Attacker,Sys: Finding: {fid}<br/>{count} occurrence(s) — Severity: {sev}",
        "```",
    ])


def _path_iac_misconfig(findings: list, repo_name: str, path_num: int, count: int) -> str:
    """Attack path: IaC / container misconfiguration exploitation (flowchart)."""
    tools = list({f.get("tool", "IaC Scanner") for f in findings})
    tool_str = _mmd(", ".join(tools[:3]), 38)
    return "\n".join([
        f"### Attack Path {path_num} — Infrastructure Misconfiguration",
        "",
        f"**{count} IaC / container misconfiguration(s)** ({tool_str}). "
        "Misconfigurations allow attackers to bypass access controls or escalate privileges.",
        "",
        "```mermaid",
        "flowchart TD",
        f'    A["Attacker"] -->|"Discovers exposed service"| B["Misconfigured Infrastructure<br/>{count} finding(s) via {tool_str}"]',
        '    B -->|"Bypasses access controls"| C["Unauthorized Access"]',
        '    C -->|"Pivots to internal services"| D["Internal Network / Data"]',
        '    C -->|"Executes privileged operations"| E["Privilege Escalation"]',
        "    style A fill:#d62728,color:#fff",
        "    style B fill:#ff7f0e,color:#fff",
        "    style C fill:#ffc107,color:#000",
        "    style D fill:#d62728,color:#fff",
        "    style E fill:#d62728,color:#fff",
        "```",
    ])


def _path_crypto_weak(findings: list, repo_name: str, path_num: int, count: int) -> str:
    """Attack path: weak cryptography downgrade / offline cracking (flowchart)."""
    return "\n".join([
        f"### Attack Path {path_num} — Weak Cryptography",
        "",
        f"**{count} weak cryptography finding(s).** Broken or weak algorithms allow "
        "offline cracking or protocol downgrade attacks.",
        "",
        "```mermaid",
        "flowchart TD",
        '    A["Attacker"] -->|"Intercepts encrypted traffic"| B["Weak Algorithm Identified<br/>(MD5 / SHA-1 / RC4 / DES)"]',
        '    B -->|"Offline brute force or<br/>known-plaintext attack"| C["Plaintext Recovered"]',
        '    C -->|"Decrypts credentials<br/>or sensitive data"| D["Account Compromise / Data Breach"]',
        "    style A fill:#d62728,color:#fff",
        "    style B fill:#ff7f0e,color:#fff",
        "    style C fill:#ffc107,color:#000",
        "    style D fill:#d62728,color:#fff",
        "```",
    ])


def _path_generic(blast_type: str, findings: list, repo_name: str, path_num: int, count: int) -> str:
    """Minimal flowchart for blast types without a dedicated template."""
    bt_label = _mmd(blast_type.replace("_", " ").title(), 38)
    return "\n".join([
        f"### Attack Path {path_num} — {bt_label}",
        "",
        f"**{count} finding(s) of type `{blast_type}`.**",
        "",
        "```mermaid",
        "flowchart TD",
        f'    A["Attacker"] -->|"Exploits {bt_label}"| B["Vulnerable Component<br/>({count} finding(s))"]',
        '    B -->|"Achieves unauthorized objective"| C["Impact: Data or System Compromise"]',
        "    style A fill:#d62728,color:#fff",
        "    style B fill:#ff7f0e,color:#fff",
        "    style C fill:#d62728,color:#fff",
        "```",
    ])


def gen_attack_paths(enrichment: dict, repo_name: str) -> str:
    """Phase 11: Generate per-blast-type Mermaid kill chain diagrams.

    Groups confirmed findings by blast_type and renders one sequenceDiagram
    or flowchart TD per active blast type. Skips 'default' blast type unless
    it is the only type present.

    Returns empty string if no findings or all findings are blast_type='default'.
    """
    findings = enrichment.get("findings", [])
    if not findings:
        return ""

    # Priority order — most impactful / most common first
    blast_priority = [
        "secret_exposure",
        "dependency_vuln",
        "rce",
        "sqli",
        "xss",
        "ssrf",
        "path_traversal",
        "deserialization",
        "auth_bypass",
        "crypto_weak",
        "iac_misconfig",
        "default",
    ]

    by_type: dict = {}
    for f in findings:
        bt = f.get("blast_type", "default")
        by_type.setdefault(bt, []).append(f)

    # Skip 'default' unless it's the only type
    non_default = [bt for bt in by_type if bt != "default"]
    if not non_default:
        # Only 'default' — include it
        pass
    else:
        by_type.pop("default", None)

    if not by_type:
        return ""

    lines = [
        "## Attack Path Analysis",
        "",
        "_Step-by-step kill chain diagrams for each confirmed attack vector, "
        "generated from blast-radius-enrichment.json. Each path shows the "
        "specific sequence an attacker would follow to exploit this finding class._",
        "",
    ]

    path_num = 0
    _dispatch = {
        "secret_exposure": _path_secret_exposure,
        "dependency_vuln": _path_dependency_vuln,
        "iac_misconfig":   _path_iac_misconfig,
        "crypto_weak":     _path_crypto_weak,
    }

    for bt in blast_priority:
        group = by_type.get(bt)
        if not group:
            continue
        path_num += 1
        count = len(group)
        if bt in _dispatch:
            diagram = _dispatch[bt](group, repo_name, path_num, count)
        elif bt in ("rce", "sqli", "xss", "ssrf", "path_traversal", "deserialization", "auth_bypass"):
            diagram = _path_code_vuln(bt, group, repo_name, path_num, count)
        else:
            diagram = _path_generic(bt, group, repo_name, path_num, count)
        lines.append(diagram)
        lines.append("")

    # Any blast types not in the priority list
    for bt, group in by_type.items():
        if bt not in blast_priority:
            path_num += 1
            lines.append(_path_generic(bt, group, repo_name, path_num, len(group)))
            lines.append("")

    if path_num == 0:
        return ""

    return "\n".join(lines)


import re as _re

# Section headers the enhancer owns — any existing version is stripped before
# re-injection so the enhancer's auto-generated content always wins.
_ENHANCER_OWNED_HEADERS = [
    r"##\s*\d*\.?\s*Architecture Diagram",
    r"##\s*\d*\.?\s*Trust Zone",
    r"##\s*\d*\.?\s*Data Flow(?:\s+Diagram)?",
    r"##\s*\d*\.?\s*Threat Map\s*/?\s*Attack Surface",
    r"##\s*\d*\.?\s*Attack Surface",
    r"##\s*\d*\.?\s*Threat Map",
    r"##\s*\d*\.?\s*Severity Distribution",
    r"##\s*\d*\.?\s*Blast Radius\s*(?:&|and)?\s*Exploitability\s*Analysis",
    r"##\s*\d*\.?\s*False Positive\s*Validation\s*Analysis",
    r"##\s*\d*\.?\s*(?:GRC\s*/?\s*)?Compliance Framework Mapping",
    r"##\s*\d*\.?\s*NIST CSF 2\.0 Compliance Mapping",
    r"##\s*\d*\.?\s*POM\s*/?\s*Dependency Analysis",
    r"##\s*\d*\.?\s*Dependency Graph",
    r"##\s*\d*\.?\s*CISO Vulnerability Dashboard",
    r"##\s*\d*\.?\s*Attack Path Analysis",
]

_ENHANCED_MARKER = "<!-- JARVIS-ENHANCED"


def _strip_enhancer_owned_sections(content: str) -> str:
    """Remove any existing enhancer-owned sections so they can be regenerated.

    Each owned section runs from its header until the next ``## `` header or
    end-of-file, whichever comes first.
    """
    for hdr_pat in _ENHANCER_OWNED_HEADERS:
        content = _re.sub(
            hdr_pat + r"\b.*?(?=\n## |\Z)",
            "",
            content,
            flags=_re.DOTALL | _re.IGNORECASE,
        )
    # Remove any previous JARVIS-ENHANCED marker
    content = _re.sub(r"<!-- JARVIS-ENHANCED[^>]*-->\n?", "", content)
    # Collapse triple+ blank lines left by removals
    content = _re.sub(r"\n{3,}", "\n\n", content)
    return content


def enhance_report(project_dir, repo_name, findings, pom_data, languages, scan_results, risk_score, repo_info=None):
    report_files = (
        list((project_dir / "reports").glob("COMPREHENSIVE*.md"))
        or list((project_dir / "reports").glob("[Cc]omprehensive*.md"))
    )
    if not report_files:
        print("    WARNING: No report found (expected COMPREHENSIVE*.md in reports/)")
        return
    # Rule 12: Enhance the report that is NOT yet enhanced (stub just copied by
    # ensure_assessment_documentation). If all have JARVIS-ENHANCED, pick latest by mtime.
    # Using report_files[0] (arbitrary/alphabetic) caused the newly copied stub to be
    # skipped and an old file enhanced, so the "latest" deliverable had no JARVIS-ENHANCED.
    marker = "JARVIS-ENHANCED"
    unenhanced = [p for p in report_files if marker not in p.read_text()]
    if unenhanced:
        report_path = max(unenhanced, key=lambda p: p.stat().st_mtime)
    else:
        report_path = max(report_files, key=lambda p: p.stat().st_mtime)
    content = report_path.read_text()
    has_dockerfile = bool(list(project_dir.glob("security-scan-repos/**/Dockerfile")))

    # ── Step 1: Strip ALL enhancer-owned sections so we always regenerate ──
    content = _strip_enhancer_owned_sections(content)

    # ── Rule 13: Add Repository Information Header ──
    if repo_info:
        repo_header = f"""<!-- JARVIS-ENHANCED -->
# {repo_info['repo']} Security Assessment

## Repository Information

| Field | Value |
|-------|--------|
| **Repository** | {repo_info['full_name']} |
| **GitHub URL** | [{repo_info['url']}]({repo_info['url']}) |
| **Assessment Date** | {repo_info['assessment_date']} |
| **JARVIS Project** | {repo_info['project_name']} |

---

"""
        # Insert repo header after any existing title but before content
        lines = content.split('\n')
        if lines and lines[0].startswith('# '):
            # Replace existing title
            lines[0] = f"# {repo_info['repo']} Security Assessment"
            content = '\n'.join(lines)
        else:
            content = repo_header + content

        # Ensure repo header exists at start
        if 'Repository Information' not in content[:500]:
            content = repo_header + content

    # ── Step 2: Build fresh diagram/mapping sections ──────────────────────
    additions = []

    additions.append(
        "\n## Architecture Diagram\n\n"
        "Trust zones and main components (Rule 12 — auto-generated by enhancer).\n\n"
        + gen_architecture(repo_name, languages, pom_data, has_dockerfile)
    )

    additions.append(
        "\n## Data Flow Diagram\n\n"
        "Data flow through the application with risk annotations from scan findings "
        "(Rule 12 — auto-generated by enhancer).\n\n"
        + gen_data_flow(repo_name, pom_data, findings)
    )

    additions.append(
        "\n## Threat Map / Attack Surface\n\n"
        "Attack surface and potential impact visualization "
        "(Rule 12 — auto-generated by enhancer).\n\n"
        + gen_threat_map(findings)
    )

    pie = gen_severity_pie(findings)
    if pie:
        additions.append(
            "\n## Severity Distribution\n\n"
            + pie
        )

    # Assessment Pipeline (tools run and finding counts — Rule 12.8.9)
    pipeline_md = gen_assessment_pipeline(scan_results, findings)
    if pipeline_md:
        additions.append(
            "\n## Assessment Pipeline\n\n"
            "Tools executed in this assessment and finding counts "
            "(Rule 12 — auto-generated by enhancer).\n\n"
            + pipeline_md
        )

    # Blast Radius & Exploitability Analysis (EPSS + KEV + impact narratives)
    artifacts_dirs = list(project_dir.glob("security-scan-repos/*/artifacts"))
    if artifacts_dirs:
        try:
            br_json_path = artifacts_dirs[0] / "blast-radius-enrichment.json"
            if br_json_path.exists():
                enrichment = json.loads(br_json_path.read_text())
            else:
                enrichment = blast_radius_enrich(artifacts_dirs[0])
                br_json_path.write_text(json.dumps(enrichment, indent=2, default=str))
            br_md = generate_blast_radius_markdown(enrichment)
            if br_md.strip():
                additions.append("\n" + br_md)
        except Exception as e:
            print(f"    Warning: blast radius section failed: {e}", file=sys.stderr)

    # False Positive Validation Analysis (Rule 15)
    if artifacts_dirs:
        try:
            fp_json_path = artifacts_dirs[0] / "fp-validation.json"
            if fp_json_path.exists():
                fp_data = json.loads(fp_json_path.read_text())
            else:
                fp_data = fp_validate_all(artifacts_dirs[0])
                fp_json_path.write_text(json.dumps(fp_data, indent=2, default=str))
            fp_md = generate_fp_markdown(fp_data)
            if fp_md.strip():
                additions.append("\n" + fp_md)
        except Exception as e:
            print(f"    Warning: FP validation section failed: {e}", file=sys.stderr)

    full_compliance = gen_compliance_mapping(findings)
    additions.append("\n" + full_compliance)

    if pom_data:
        additions.append("\n" + gen_pom_section(pom_data))

    # Dependency validation (additive — only if JSON exists)
    dep_val_path = project_dir / "scan-results" / "dependency-validation.json"
    if dep_val_path.exists():
        dep_val = load_json(dep_val_path)
        validations = dep_val.get("validations", [])
        if validations:
            dv_lines = [
                "\n## Dependency Validation (POM False-Positive Analysis)", "",
                "SCA findings cross-referenced against Maven dependency scopes, "
                "SBOM artifact presence, and source code imports.", "",
                "| CVE | Package | Scope | In SBOM | Imported | Classification |",
                "|-----|---------|-------|---------|----------|---------------|",
            ]
            for v in validations:
                sbom_str = "Yes" if v.get("in_sbom") else "No"
                dv_lines.append(
                    f"| {v.get('cve_id', '')} | {v.get('package', '')} "
                    f"| {v.get('scope', '')} | {sbom_str} "
                    f"| {v.get('imported_in_code', '')} "
                    f"| **{v.get('classification', '')}** |"
                )
            summary = dep_val.get("summary", {})
            dv_lines.extend([
                "", f"**Summary**: {summary.get('CONFIRMED', 0)} confirmed, "
                f"{summary.get('FALSE_POSITIVE', 0)} false positives, "
                f"{summary.get('CONTEXTUAL', 0)} contextual, "
                f"{summary.get('NEEDS_REVIEW', 0)} needs review",
            ])
            additions.append("\n".join(dv_lines))

    # Phase 10: CISO Vulnerability Dashboard (matplotlib charts + 5 views)
    try:
        from generate_ciso_vulnerability_dashboard import generate_ciso_section_for_report
        ciso_md = generate_ciso_section_for_report(project_dir)
        if ciso_md.strip():
            additions.append("\n" + ciso_md)
            print("    CISO Dashboard: injected 5-view vulnerability dashboard")
    except Exception as exc:
        print(f"    CISO Dashboard skipped: {exc}", file=sys.stderr)

    # Phase 11: Attack Path Analysis (per-blast-type Mermaid kill chain diagrams)
    if artifacts_dirs:
        try:
            br_json_path = artifacts_dirs[0] / "blast-radius-enrichment.json"
            if br_json_path.exists():
                enrichment_for_paths = json.loads(br_json_path.read_text())
                attack_paths_md = gen_attack_paths(enrichment_for_paths, repo_name)
                if attack_paths_md.strip():
                    additions.append("\n" + attack_paths_md)
                    path_count = attack_paths_md.count("### Attack Path")
                    print(f"    Attack Paths: injected {path_count} kill chain diagram(s)")
        except Exception as exc:
            print(f"    Attack Paths skipped: {exc}", file=sys.stderr)

    # Phase 12: Threat Model (STRIDE) from threat-models/ when present (Rule 12.8.9)
    if repo_info:
        try:
            from Automation.inject_threat_model_into_reports import build_threat_model_section
            tm_dir = project_dir / "threat-models"
            short_repo = repo_info.get("repo") or repo_name
            threats_path = tm_dir / f"{short_repo}-threats.json"
            otm_path = tm_dir / f"{short_repo}-threat-model.otm.json"
            if threats_path.exists() and otm_path.exists():
                threats_data = json.loads(threats_path.read_text())
                otm = json.loads(otm_path.read_text())
                tm_section = build_threat_model_section(short_repo, threats_data, otm, 8)
                if tm_section.strip():
                    additions.append("\n" + tm_section)
                    print("    Threat Model (STRIDE): injected severity/STRIDE/tool/trust-zone diagrams")
        except ImportError:
            pass
        except Exception as exc:
            print(f"    Threat Model (STRIDE) skipped: {exc}", file=sys.stderr)

    # ── Step 3: Insert sections before Appendix / Scan Tool Summary ───────
    if "## Appendix" in content:
        parts = content.split("## Appendix", 1)
        content = parts[0] + "\n".join(additions) + "\n\n## Appendix" + parts[1]
    elif "## Scan Tool Summary" in content:
        parts = content.split("## Scan Tool Summary", 1)
        content = parts[0] + "\n".join(additions) + "\n\n## Scan Tool Summary" + parts[1]
    else:
        content += "\n" + "\n".join(additions)

    # ── Step 4: Add JARVIS-ENHANCED marker ────────────────────────────────
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    marker = f"{_ENHANCED_MARKER}: {ts} -->\n"
    content = marker + content

    report_path.write_text(content)
    mcount = content.count("```mermaid")
    print(f"    Enhanced report: {len(additions)} sections regenerated, {mcount} Mermaid diagrams")


# ── Main ───────────────────────────────────────────────────────────────

def process_project(project_dir):
    project_name = project_dir.name
    repo_name = project_name.replace("-Security-Assessment", "")

    # Rule 13: Extract repository information
    repo_info = extract_repo_info_from_project(project_dir)

    print(f"\n  Processing: {project_name}")
    print(f"  {'=' * 60}")
    print(f"    Repository: {repo_info['full_name']}")

    scan_results = find_scan_results(project_dir)
    if not scan_results:
        print("    WARNING: No scan results, skipping")
        return
    pom_data = analyze_pom_files(project_dir)
    languages = extract_repo_languages(project_dir)
    findings = extract_findings(scan_results)
    risk_score = scan_results.get("risk-score", {})
    if not risk_score:
        risk_score = calculate_risk_score(findings)
    total = sum(len(v) for v in findings.values())
    print(f"    Findings: {total} total")
    if pom_data:
        print(f"    POM: {pom_data['pom_count']} files, {pom_data['total_dependencies']} deps")
    print(f"    Languages: {', '.join(list(languages.keys())[:5])}")
    print("    [1/3] Enhancing report with diagrams...")
    enhance_report(project_dir, repo_name, findings, pom_data, languages, scan_results, risk_score, repo_info)
    print("    [2/3] Generating enhanced Excel...")
    generate_excel(project_dir, repo_name, findings, pom_data, scan_results, risk_score, repo_info)
    if pom_data:
        print("    [3/3] Saving POM analysis...")
        # Create scan-results directory if it doesn't exist
        scan_results_dir = project_dir / "scan-results"
        scan_results_dir.mkdir(exist_ok=True)
        with open(scan_results_dir / "pom-analysis.json", "w") as f:
            json.dump(pom_data, f, indent=2)
    else:
        print("    [3/3] No POM files to analyze")
    print(f"    DONE: {project_name}")


def main():
    parser = argparse.ArgumentParser(description="JARVIS Assessment Report Enhancer")
    parser.add_argument("--project-dir", help="Path to specific project directory")
    parser.add_argument("--pattern", help="Glob pattern to filter projects (e.g. 'DBK-*')")
    args = parser.parse_args()
    print("=" * 70)
    print("  JARVIS Assessment Report Enhancer")
    print(f"  Date: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}")
    print("=" * 70)
    if args.project_dir:
        process_project(Path(args.project_dir))
    elif args.pattern:
        projects = sorted(PROJECTS_BASE.glob(args.pattern))
        projects = [p for p in projects if p.is_dir()]
        print(f"  Found {len(projects)} projects matching '{args.pattern}'")
        for p in projects:
            process_project(p)
    else:
        parser.print_help()
        sys.exit(1)
    print("\n" + "=" * 70)
    print("  COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    main()
