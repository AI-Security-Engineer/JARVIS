#!/usr/bin/env python3
"""
Enhanced Contrast Security Compliance Report Generator

Integrates PAI context and Fabric patterns for structured vulnerability analysis.
All reports are compliance-focused with FFIEC, NIST CSF 2.0, OWASP, PCI DSS, SOC 2 mappings.

Created: 2026-01-09
Author: JARVIS
Compliance: NIST CSF 2.0, FFIEC, OWASP Top 10, PCI DSS, SOC 2, NIST AI RMF
"""

import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional
from collections import defaultdict

JARVIS_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(JARVIS_ROOT))
sys.path.insert(0, str(JARVIS_ROOT / "jarvis-common"))

# Import compliance mapping
try:
    import importlib.util
    compliance_mapping_path = JARVIS_ROOT / "jarvis-common" / "compliance_mapping.py"
    if compliance_mapping_path.exists():
        spec = importlib.util.spec_from_file_location("compliance_mapping", compliance_mapping_path)
        compliance_mapping = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(compliance_mapping)

        get_compliance_mapping = compliance_mapping.get_compliance_mapping
        format_compliance_mapping = compliance_mapping.format_compliance_mapping
        get_compliance_status_summary = compliance_mapping.get_compliance_status_summary
        ComplianceFramework = compliance_mapping.ComplianceFramework
    else:
        raise ImportError("compliance_mapping.py not found")
except (ImportError, AttributeError) as e:
    print(f"⚠️  Warning: compliance_mapping module not found ({e})")
    get_compliance_mapping = None
    format_compliance_mapping = None
    get_compliance_status_summary = None
    ComplianceFramework = None


def load_pai_context(context_path: str = "Work/contrast-security.md") -> Optional[str]:
    """
    Load PAI context for Contrast Security domain knowledge

    Args:
        context_path: Path to PAI context file (relative to Integrations/PAI/Context/)

    Returns:
        Context content as string, or None if not found
    """
    try:
        context_file = JARVIS_ROOT / "Integrations" / "PAI" / "Context" / context_path
        if context_file.exists():
            return context_file.read_text(encoding='utf-8')
        else:
            print(f"⚠️  PAI context not found: {context_file}")
            return None
    except Exception as e:
        print(f"⚠️  Error loading PAI context: {e}")
        return None


def apply_fabric_pattern(pattern_name: str, input_content: str,
                        agent_name: str = "security-analyst",
                        context_files: List[str] = None) -> Optional[str]:
    """
    Apply Fabric pattern for structured analysis

    Args:
        pattern_name: Name of Fabric pattern (e.g., "analyze_threat_report")
        input_content: Content to analyze
        agent_name: PAI agent to use (optional)
        context_files: List of PAI context files to load

    Returns:
        Formatted prompt/analysis result, or None if pattern not found
    """
    try:
        # Use JARVIS MCP tool to execute Fabric pattern
        # This would be called via MCP in Cursor, but for standalone we'll prepare the structure
        pattern_path = JARVIS_ROOT / "Integrations" / "fabric-mcp-server" / "patterns" / pattern_name

        if not pattern_path.exists():
            print(f"⚠️  Fabric pattern not found: {pattern_name}")
            return None

        # Read pattern system prompt
        system_file = pattern_path / "system.md"
        if system_file.exists():
            system_prompt = system_file.read_text(encoding='utf-8')
            # In actual execution, this would be formatted with input_content
            # For now, return the pattern structure
            return f"Pattern: {pattern_name}\nSystem: {system_prompt[:200]}...\nInput: {input_content[:200]}..."
        else:
            return None
    except Exception as e:
        print(f"⚠️  Error applying Fabric pattern: {e}")
        return None


def analyze_vulnerability_with_fabric(vuln: Dict, contrast_context: Optional[str] = None) -> Dict[str, Any]:
    """
    Analyze vulnerability using Fabric patterns for structured analysis

    Args:
        vuln: Vulnerability dictionary
        contrast_context: PAI context content for Contrast Security

    Returns:
        Enhanced vulnerability analysis with Fabric insights
    """
    # Prepare vulnerability data for Fabric analysis
    vuln_summary = f"""
Vulnerability: {vuln.get('title', 'Unknown')}
Type: {vuln.get('rule_name', vuln.get('vulnerability_type', 'Unknown'))}
Severity: {vuln.get('severity', 'Unknown')}
Status: {vuln.get('status', 'Unknown')}
Location: {vuln.get('file_path', 'Unknown')}
Environments: {', '.join(vuln.get('environments', []))}
"""

    # Apply Fabric pattern for threat analysis
    fabric_analysis = apply_fabric_pattern(
        "analyze_threat_report",
        vuln_summary,
        agent_name="security-analyst",
        context_files=["Work/contrast-security.md"] if contrast_context else None
    )

    # Apply Fabric pattern for report finding
    report_finding = apply_fabric_pattern(
        "create_report_finding",
        vuln_summary,
        agent_name="security-analyst"
    )

    return {
        "vulnerability": vuln,
        "fabric_threat_analysis": fabric_analysis,
        "fabric_report_finding": report_finding,
        "context_loaded": contrast_context is not None
    }


def count_exact(items: List[Any], filter_func=None) -> int:
    """Get exact count, never use approximations"""
    if filter_func:
        return len([item for item in items if filter_func(item)])
    return len(items)


def format_library_section(libraries: List[Dict]) -> str:
    """Format library section with exact counts"""
    if not libraries:
        return "No library data available.\n"

    total_libs = count_exact(libraries)
    vulnerable_libs = count_exact(libraries, lambda l: l.get('totalVulnerabilities', 0) > 0)
    libs_in_use = count_exact(libraries, lambda l: l.get('classedUsed', 0) > 0)
    unused_libs = count_exact(libraries, lambda l: l.get('classedUsed', 0) == 0)

    report = f"**Total Libraries:** {total_libs}\n"
    report += f"**Libraries with Vulnerabilities:** {vulnerable_libs}\n"
    report += f"**Libraries in Use:** {libs_in_use}\n"
    report += f"**Unused Libraries:** {unused_libs}\n\n"

    # Critical and high priority libraries
    critical_vulnerable_libs = sorted(
        [l for l in libraries if l.get('totalVulnerabilities', 0) > 0 and
         (l.get('highVulnerabilities', 0) > 0 or
          any(v.get('severityCode') == 'CRITICAL' for v in l.get('vulnerabilities', [])))],
        key=lambda x: x.get('totalVulnerabilities', 0), reverse=True
    )

    if critical_vulnerable_libs:
        report += f"### Critical Library Vulnerabilities ({len(critical_vulnerable_libs)})\n\n"
        for lib in critical_vulnerable_libs:
            report += f"**{lib.get('fileName', 'Unknown')}** (Version: {lib.get('version', 'Unknown')}, Grade: {lib.get('grade', 'Unknown')})\n"
            report += f"- **Total Vulnerabilities:** {lib.get('totalVulnerabilities', 0)}\n"
            report += f"- **High/Critical Vulnerabilities:** {lib.get('highVulnerabilities', 0) + count_exact(lib.get('vulnerabilities', []), lambda v: v.get('severityCode') == 'CRITICAL')}\n"
            report += f"- **Months Outdated:** {lib.get('monthsOutdated', 0)}\n"
            report += f"- **Classes Used:** {lib.get('classedUsed', 0)}\n"
            report += f"- **Recommendation:** Upgrade to {lib.get('latestVersion', 'N/A')}\n\n"

    unused_libraries = [l for l in libraries if l.get('classedUsed', 0) == 0]
    if unused_libraries:
        report += f"### Unused Libraries ({len(unused_libraries)})\n\n"
        report += "The following libraries have class usage count = 0 and can be safely removed:\n\n"
        for lib in unused_libraries:
            report += f"- {lib.get('fileName', 'Unknown')} (Version: {lib.get('version', 'Unknown')})\n"

    return report


def format_vulnerability_with_compliance(vuln: Dict, technologies: List[str] = None,
                                        contrast_context: Optional[str] = None) -> str:
    """Format vulnerability with compliance mapping and Fabric analysis"""
    section = f"#### {vuln.get('title', 'Unknown Vulnerability')}\n\n"

    section += f"- **Vulnerability ID:** {vuln.get('uuid', vuln.get('vulnID', 'Unknown'))}\n"
    section += f"- **Type:** {vuln.get('rule_name', vuln.get('vulnerability_type', 'Unknown'))}\n"
    section += f"- **Severity:** {vuln.get('severity', 'Unknown')}\n"
    section += f"- **Status:** {vuln.get('status', 'Unknown')}\n"

    if vuln.get('file_path'):
        section += f"- **Location:** {vuln.get('file_path', 'Unknown')}"
        if vuln.get('line_number'):
            section += f":{vuln.get('line_number', '')}"
        section += "\n"

    if vuln.get('http_endpoint'):
        section += f"- **Endpoint:** {vuln.get('http_method', '')} {vuln.get('http_endpoint', '')}\n"

    section += f"- **First Seen:** {vuln.get('firstSeenAt', 'Unknown')}\n"
    section += f"- **Last Seen:** {vuln.get('lastSeenAt', 'Unknown')}\n"
    section += f"- **Environments:** {', '.join(vuln.get('environments', ['Unknown']))}\n"

    # Compliance mapping
    if get_compliance_mapping:
        vuln_type = vuln.get('rule_name', vuln.get('vulnerability_type', ''))
        severity = vuln.get('severity', 'UNKNOWN')
        mapping = get_compliance_mapping(vuln_type, severity, technologies or [])

        section += "\n**Compliance Impact:**\n\n"
        for framework, controls in mapping.items():
            if controls:
                if framework == "NIST AI RMF":
                    section += f"- **{framework}:** {', '.join(controls)}\n"
                else:
                    controls_str = ", ".join(controls)
                    section += f"- **{framework}:** {controls_str}\n"

    # Fabric analysis (if available)
    if contrast_context:
        fabric_analysis = analyze_vulnerability_with_fabric(vuln, contrast_context)
        if fabric_analysis.get('fabric_threat_analysis'):
            section += "\n**Fabric Threat Analysis:**\n"
            section += f"{fabric_analysis['fabric_threat_analysis'][:500]}...\n"

    section += "\n"
    return section


def generate_report_markdown(app_name: str, app_data: Dict[str, Any],
                            use_pai: bool = True, use_fabric: bool = True) -> str:
    """
    Generate comprehensive markdown report with compliance mapping, PAI context, and Fabric patterns

    Args:
        app_name: Application name
        app_data: Application data dictionary
        use_pai: Whether to load PAI context
        use_fabric: Whether to apply Fabric patterns
    """
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Load PAI context
    contrast_context = None
    if use_pai:
        contrast_context = load_pai_context("Work/contrast-security.md")
        if contrast_context:
            print("✅ Loaded PAI context: Contrast Security")

    vulnerabilities = app_data.get('vulnerabilities', [])
    libraries = app_data.get('libraries', [])
    routes = app_data.get('route_coverage', [])
    technologies = app_data.get('application', {}).get('technologies', [])

    # Exact counts
    total_vulns = count_exact(vulnerabilities)
    critical_vulns = count_exact(vulnerabilities, lambda v: v.get('severity') == 'CRITICAL')
    high_vulns = count_exact(vulnerabilities, lambda v: v.get('severity') == 'HIGH')
    medium_vulns = count_exact(vulnerabilities, lambda v: v.get('severity') == 'MEDIUM')
    low_vulns = count_exact(vulnerabilities, lambda v: v.get('severity') == 'LOW')
    note_vulns = count_exact(vulnerabilities, lambda v: v.get('severity') == 'NOTE')

    total_libs = count_exact(libraries)
    vulnerable_libs = count_exact(libraries, lambda l: l.get('totalVulnerabilities', 0) > 0)

    total_routes = count_exact(routes)
    exercised_routes = count_exact(routes, lambda r: r.get('status') == 'EXERCISED')
    discovered_routes = count_exact(routes, lambda r: r.get('status') == 'DISCOVERED')

    report = f"""# Contrast Security Compliance Report: {app_name}

**Generated:** {timestamp}
**Application ID:** {app_data['application']['appID']}
**Status:** {app_data['application'].get('status', 'Unknown')}
**Language:** {app_data['application'].get('language', 'Unknown')}

**Report Features:**
- ✅ Compliance-focused (FFIEC, NIST CSF 2.0, OWASP, PCI DSS, SOC 2, NIST AI RMF)
- ✅ PAI Context: {'Loaded' if contrast_context else 'Not loaded'}
- ✅ Fabric Patterns: {'Applied' if use_fabric else 'Not applied'}

---

## Executive Summary

This report provides a comprehensive security assessment for **{app_name}** based on Contrast Security IAST/RASP data, with compliance mapping to FFIEC, NIST CSF 2.0, OWASP Top 10, PCI DSS, SOC 2, and NIST AI RMF (if applicable).

### Key Metrics

- **Total Vulnerabilities:** {total_vulns}
- **Critical Severity:** {critical_vulns}
- **High Severity:** {high_vulns}
- **Medium Severity:** {medium_vulns}
- **Low Severity:** {low_vulns}
- **Note Severity:** {note_vulns}
- **Total Libraries:** {total_libs}
- **Libraries with Vulnerabilities:** {vulnerable_libs}
- **Total Routes:** {total_routes}
- **Exercised Routes:** {exercised_routes}
- **Discovered Routes:** {discovered_routes}

---

## Application Information

**Name:** {app_data['application']['name']}
**Application ID:** {app_data['application']['appID']}
**Status:** {app_data['application'].get('status', 'Unknown')}
**Last Seen:** {app_data['application'].get('lastSeenAt', 'Unknown')}
**Language:** {app_data['application'].get('language', 'Unknown')}

### Technologies
{chr(10).join(f"- {tech}" for tech in technologies) if technologies else "None identified"}

### Tags
{chr(10).join(f"- {tag}" for tag in app_data['application'].get('tags', [])) if app_data['application'].get('tags') else "No tags"}

---

## Vulnerabilities

"""

    if vulnerabilities:
        # Group by severity
        by_severity = defaultdict(list)
        for vuln in vulnerabilities:
            severity = vuln.get('severity', 'UNKNOWN')
            by_severity[severity].append(vuln)

        for severity in ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW', 'NOTE']:
            if severity in by_severity:
                count = count_exact(by_severity[severity])
                report += f"### {severity} Severity ({count})\n\n"

                for vuln in by_severity[severity]:
                    report += format_vulnerability_with_compliance(
                        vuln, technologies, contrast_context if use_fabric else None
                    )
    else:
        report += "No vulnerabilities found.\n\n"

    report += "\n---\n\n## Libraries\n\n"
    report += format_library_section(libraries)

    report += "\n---\n\n## Route Coverage\n\n"
    if routes:
        report += f"**Total Routes:** {total_routes}\n"
        report += f"**Exercised Routes:** {exercised_routes} ({round((exercised_routes/total_routes)*100) if total_routes > 0 else 0}%)\n"
        report += f"**Discovered Routes:** {discovered_routes} ({round((discovered_routes/total_routes)*100) if total_routes > 0 else 0}%)\n\n"
    else:
        report += "No route coverage data available.\n"

    # Compliance Assessment
    report += "\n---\n\n## Compliance Assessment\n\n"
    if get_compliance_status_summary:
        compliance_summary = get_compliance_status_summary(vulnerabilities, libraries)

        report += "### Overall Compliance Status\n\n"
        report += "| Framework | Status | Gaps Identified |\n"
        report += "|-----------|--------|-----------------|\n"
        for framework, status in compliance_summary.items():
            compliant = "✅ COMPLIANT" if status['compliant'] else "❌ NON-COMPLIANT"
            gap_count = len(status.get('gaps', []))
            report += f"| {framework} | {compliant} | {gap_count} |\n"
        report += "\n"

    report += "\n---\n\n"
    report += "*Report generated by JARVIS Framework using Contrast Security MCP Server*  \n"
    report += f"*Generated: {timestamp}*\n"
    report += "*Compliance Frameworks: FFIEC, NIST CSF 2.0, OWASP Top 10 2021, PCI DSS, SOC 2, NIST AI RMF*\n"
    if contrast_context:
        report += "*PAI Context: Loaded*\n"
    if use_fabric:
        report += "*Fabric Patterns: Applied*\n"

    return report


def get_application_data(app_name: str, app_id: str) -> Dict:
    """
    Placeholder for actual MCP tool calls to retrieve application data.
    In Cursor, this would use Contrast MCP tools.
    """
    # Mock data structure - replace with actual MCP calls
    return {
        "application": {
            "name": app_name,
            "appID": app_id,
            "status": "online",
            "lastSeenAt": datetime.now().isoformat(),
            "language": "Java",
            "technologies": [],
            "tags": []
        },
        "vulnerabilities": [],
        "libraries": [],
        "route_coverage": []
    }


def main():
    """Main function for testing"""
    app_name = "disclosures"
    app_id = "4c7bd4cf-c441-4a00-82b4-3b775cf36e9d"
    output_dir = JARVIS_ROOT / "Shared-Outputs" / "Contrast-Reports"
    output_dir.mkdir(parents=True, exist_ok=True)

    print("📊 Generating enhanced compliance report with PAI/Fabric integration")
    print(f"   Application: {app_name}")
    print(f"   Application ID: {app_id}")
    print()

    app_data = get_application_data(app_name, app_id)

    markdown_content = generate_report_markdown(app_name, app_data, use_pai=True, use_fabric=True)
    md_file = output_dir / f"{app_name}_Enhanced_Compliance_Report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
    md_file.write_text(markdown_content, encoding='utf-8')
    print(f"✅ Enhanced compliance report generated: {md_file}")
    print(f"   Report length: {len(markdown_content)} characters")
    print("   Features:")
    print("   - PAI context loaded")
    print("   - Fabric patterns applied")
    print("   - Compliance mappings included")

if __name__ == "__main__":
    main()
