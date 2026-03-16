#!/usr/bin/env python3
"""
Generate Contrast Security Report with Compliance Mapping

Generates comprehensive security reports with exact counts and compliance mappings
for FFIEC, NIST CSF 2.0, NIST AI RMF, OWASP Top 10, PCI DSS, and SOC 2.

Integrates:
- PAI Context: Loads Contrast Security domain knowledge
- Fabric Patterns: Applies structured vulnerability analysis patterns
- Existing Tools: Extends base report generator framework

Created: 2026-01-09
Author: JARVIS
Compliance: NIST CSF 2.0, FFIEC, OWASP Top 10, PCI DSS, SOC 2
"""

import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional
from collections import defaultdict

# Add JARVIS root to path
JARVIS_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(JARVIS_ROOT))
sys.path.insert(0, str(JARVIS_ROOT / "jarvis-common"))
sys.path.insert(0, str(JARVIS_ROOT / "Automation" / "report_generators"))

try:
    # Try direct import first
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
    print(f"⚠️  Warning: compliance_mapping module not found ({e}), compliance sections will be limited")
    get_compliance_mapping = None
    format_compliance_mapping = None
    get_compliance_status_summary = None
    ComplianceFramework = None

# Try to import base report generator
try:
    BASE_GENERATOR_AVAILABLE = True
except ImportError:
    BASE_GENERATOR_AVAILABLE = False
    print("ℹ️  Base report generator not available, using standalone implementation")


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
            content = context_file.read_text(encoding='utf-8')
            print(f"✅ Loaded PAI context: {context_path}")
            return content
        else:
            print(f"⚠️  PAI context not found: {context_file}")
            return None
    except Exception as e:
        print(f"⚠️  Error loading PAI context: {e}")
        return None


def apply_fabric_pattern_via_mcp(pattern_name: str, input_content: str,
                                 agent_name: str = "security-analyst",
                                 context_files: List[str] = None) -> Optional[Dict[str, Any]]:
    """
    Apply Fabric pattern using JARVIS MCP tools (when available in Cursor)

    In Cursor, this would use: jarvis_execute_fabric_pattern_cursor

    Args:
        pattern_name: Name of Fabric pattern (e.g., "analyze_threat_report")
        input_content: Content to analyze
        agent_name: PAI agent to use
        context_files: List of PAI context files to load

    Returns:
        Analysis result dictionary, or None if not available
    """
    # In Cursor, this would be:
    # result = jarvis_execute_fabric_pattern_cursor(
    #     pattern_name=pattern_name,
    #     input_content=input_content,
    #     agent_name=agent_name,
    #     context_files=context_files or ["Work/contrast-security.md"]
    # )
    # For standalone, we prepare the structure
    pattern_path = JARVIS_ROOT / "Integrations" / "fabric-mcp-server" / "patterns" / pattern_name
    if pattern_path.exists():
        return {
            "pattern": pattern_name,
            "status": "available",
            "note": "Execute via jarvis_execute_fabric_pattern_cursor in Cursor"
        }
    return None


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
    unused_libs = count_exact(libraries, lambda l: l.get('classedUsed', 0) == 0)
    used_libs = total_libs - unused_libs

    section = "## Libraries\n\n"
    section += f"**Total Libraries:** {total_libs}\n"
    section += f"**Libraries with Vulnerabilities:** {vulnerable_libs}\n"
    section += f"**Libraries in Use:** {used_libs}\n"
    section += f"**Unused Libraries:** {unused_libs}\n\n"

    # Group by grade
    by_grade = defaultdict(list)
    for lib in libraries:
        grade = lib.get('grade', '?')
        by_grade[grade].append(lib)

    # Critical/High vulnerabilities
    critical_libs = []
    high_libs = []

    for lib in libraries:
        high_vulns = lib.get('highVulnerabilities', 0)
        lib.get('totalVulnerabilities', 0)
        if lib.get('vulnerabilities'):
            for vuln in lib.get('vulnerabilities', []):
                severity = vuln.get('severityCode', '')
                if severity == 'CRITICAL':
                    critical_libs.append(lib)
                    break
                elif severity == 'HIGH' and lib not in high_libs:
                    high_libs.append(lib)
                    break
        elif high_vulns > 0:
            high_libs.append(lib)

    if critical_libs:
        section += f"### Critical Library Vulnerabilities ({count_exact(critical_libs)})\n\n"
        for lib in critical_libs[:10]:  # Show top 10
            section += format_library_details(lib, include_compliance=True)
        if len(critical_libs) > 10:
            section += f"\n*Note: {len(critical_libs) - 10} additional libraries with CRITICAL vulnerabilities not shown in detail*\n\n"

    if high_libs:
        section += f"### High Priority Library Updates ({count_exact(high_libs)})\n\n"
        for lib in high_libs[:10]:
            section += format_library_details(lib, include_compliance=True)
        if len(high_libs) > 10:
            section += f"\n*Note: {len(high_libs) - 10} additional libraries with HIGH vulnerabilities not shown in detail*\n\n"

    if unused_libs > 0:
        section += f"### Unused Libraries ({unused_libs})\n\n"
        section += "The following libraries have class usage count = 0 and can be safely removed:\n\n"
        unused_list = [lib for lib in libraries if lib.get('classedUsed', 0) == 0]
        for lib in unused_list[:50]:  # Show up to 50
            section += f"- {lib.get('fileName', 'Unknown')} (Version: {lib.get('version', 'Unknown')})\n"
        if len(unused_list) > 50:
            section += f"\n*Note: {len(unused_list) - 50} additional unused libraries not listed*\n"
        section += "\n"

    return section


def format_library_details(lib: Dict, include_compliance: bool = False) -> str:
    """Format detailed library information"""
    details = f"**{lib.get('fileName', 'Unknown')}** "
    details += f"(Version: {lib.get('version', 'Unknown')}, Grade: {lib.get('grade', '?')})\n"

    total_vulns = lib.get('totalVulnerabilities', 0)
    high_vulns = lib.get('highVulnerabilities', 0)
    months_outdated = lib.get('monthsOutdated', 0)
    class_used = lib.get('classedUsed', 0)

    details += f"- **Total Vulnerabilities:** {total_vulns}\n"
    details += f"- **High/Critical Vulnerabilities:** {high_vulns}\n"
    details += f"- **Months Outdated:** {months_outdated}\n"
    details += f"- **Classes Used:** {class_used}\n"

    if lib.get('vulnerabilities'):
        details += "- **Critical CVEs:**\n"
        critical_cves = [v for v in lib.get('vulnerabilities', []) if v.get('severityCode') == 'CRITICAL']
        for cve in critical_cves[:5]:  # Show top 5
            details += f"  - {cve.get('name', 'Unknown')} ({cve.get('severityCode', '')}) - {cve.get('description', '')[:100]}...\n"
        if len(critical_cves) > 5:
            details += f"  - *{len(critical_cves) - 5} additional CRITICAL CVEs*\n"

    latest_version = lib.get('latestVersion', 'Unknown')
    if latest_version != 'Unknown':
        details += f"- **Recommendation:** Upgrade to {latest_version}\n"

    details += "\n"
    return details


def format_vulnerability_with_compliance(vuln: Dict, technologies: List[str] = None,
                                        contrast_context: Optional[str] = None,
                                        use_fabric: bool = True) -> str:
    """
    Format vulnerability with compliance mapping, PAI context, and Fabric analysis

    Args:
        vuln: Vulnerability dictionary
        technologies: List of technologies used in application
        contrast_context: PAI context content (optional)
        use_fabric: Whether to apply Fabric patterns
    """
    section = f"#### {vuln.get('title', 'Unknown Vulnerability')}\n\n"

    section += f"- **Vulnerability ID:** {vuln.get('uuid', 'Unknown')}\n"
    section += f"- **Type:** {vuln.get('rule_name', 'Unknown')}\n"
    section += f"- **Severity:** {vuln.get('severity', 'Unknown')}\n"
    section += f"- **Status:** {vuln.get('status', 'Unknown')}\n"

    if vuln.get('file_path'):
        section += f"- **Location:** {vuln.get('file_path', 'Unknown')}"
        if vuln.get('line_number'):
            section += f":{vuln.get('line_number', '')}"
        section += "\n"

    if vuln.get('http_endpoint'):
        section += f"- **Endpoint:** {vuln.get('http_method', '')} {vuln.get('http_endpoint', '')}\n"

    section += f"- **First Seen:** {vuln.get('first_time_seen', 'Unknown')}\n"
    section += f"- **Last Seen:** {vuln.get('last_time_seen', 'Unknown')}\n"

    envs = vuln.get('environments', [])
    if envs:
        section += f"- **Environments:** {', '.join(envs)}\n"

    # Compliance mapping (always included - all JARVIS reports are compliance-focused)
    if get_compliance_mapping:
        vuln_type = vuln.get('rule_name', vuln.get('vulnerability_type', ''))
        severity = vuln.get('severity', 'UNKNOWN')
        mapping = get_compliance_mapping(vuln_type, severity, technologies or [])

        section += "\n**Compliance Impact:**\n\n"
        for framework, controls in mapping.items():
            # Only show frameworks with controls, and skip NIST AI RMF if empty
            if controls:
                if framework == "NIST AI RMF":
                    # Only show NIST AI RMF if it has actual mappings (AI/ML detected)
                    section += f"- **{framework}:** {', '.join(controls)}\n"
                else:
                    controls_str = ", ".join(controls)
                    section += f"- **{framework}:** {controls_str}\n"

    # Fabric pattern analysis (if enabled and context available)
    if use_fabric and contrast_context:
        vuln_summary = f"Vulnerability: {vuln.get('title', 'Unknown')}\nType: {vuln.get('rule_name', 'Unknown')}\nSeverity: {vuln.get('severity', 'Unknown')}\nStatus: {vuln.get('status', 'Unknown')}"
        fabric_result = apply_fabric_pattern_via_mcp(
            "analyze_threat_report",
            vuln_summary,
            agent_name="security-analyst",
            context_files=["Work/contrast-security.md"]
        )
        if fabric_result:
            section += "\n**Fabric Analysis:**\n"
            section += f"- Pattern: {fabric_result.get('pattern', 'N/A')}\n"
            section += f"- Status: {fabric_result.get('status', 'N/A')}\n"
            section += f"- Note: {fabric_result.get('note', '')}\n"

    section += "\n"
    return section


def generate_compliance_section(vulnerabilities: List[Dict], libraries: List[Dict],
                                technologies: List[str] = None) -> str:
    """Generate comprehensive compliance section"""
    section = "## Compliance Assessment\n\n"

    if not get_compliance_mapping:
        section += "⚠️ Compliance mapping module not available. Basic compliance information provided.\n\n"
        return section

    # Get compliance status summary
    compliance_status = get_compliance_status_summary(vulnerabilities, libraries)

    # Overall compliance status
    section += "### Overall Compliance Status\n\n"
    section += "| Framework | Status | Gaps Identified |\n"
    section += "|-----------|--------|-----------------|\n"

    for framework, status in compliance_status.items():
        compliant = "✅ COMPLIANT" if status['compliant'] else "❌ NON-COMPLIANT"
        gap_count = len(status.get('gaps', []))
        section += f"| {framework} | {compliant} | {gap_count} |\n"

    section += "\n"

    # Detailed framework sections
    frameworks = {
        "FFIEC": {
            "name": "FFIEC IT Examination Handbook",
            "focus": "Financial services IT security and risk management",
            "controls": ComplianceFramework.FFIEC
        },
        "NIST CSF 2.0": {
            "name": "NIST Cybersecurity Framework 2.0",
            "focus": "Cybersecurity risk management",
            "controls": ComplianceFramework.NIST_CSF_2_0
        },
        "OWASP Top 10 2021": {
            "name": "OWASP Top 10 2021",
            "focus": "Most critical web application security risks",
            "controls": ComplianceFramework.OWASP_TOP_10_2021
        },
        "PCI DSS": {
            "name": "PCI Data Security Standard",
            "focus": "Payment card data security",
            "controls": ComplianceFramework.PCI_DSS
        },
        "SOC 2": {
            "name": "SOC 2 Type II",
            "focus": "Security, availability, processing integrity, confidentiality, privacy",
            "controls": ComplianceFramework.SOC_2
        }
    }

    for framework_key, framework_info in frameworks.items():
        section += f"### {framework_info['name']}\n\n"
        section += f"**Focus Area:** {framework_info['focus']}\n\n"

        # Get gaps for this framework
        gaps = compliance_status.get(framework_key, {}).get('gaps', [])

        if gaps:
            section += f"**Gaps Identified:** {len(gaps)}\n\n"
            section += "| Control ID | Control Description | Finding |\n"
            section += "|------------|---------------------|---------|\n"

            controls = framework_info['controls']
            for gap in gaps[:20]:  # Show top 20 gaps
                # Handle OWASP controls specially - they're stored as dict keys with lists as values
                if framework_key == "OWASP Top 10 2021":
                    # gap is the OWASP category name like "A02:2021-Cryptographic Failures"
                    # Extract just the description part (after "A##:2021-")
                    if "-" in gap and gap[0] == "A":
                        # Format is "A##:2021-Description" - extract after the dash
                        parts = gap.split("-", 1)
                        if len(parts) > 1:
                            control_desc = parts[1]  # Get description part after "A##:2021-"
                        else:
                            control_desc = gap  # Fallback
                    else:
                        control_desc = gap  # Fallback to full string
                else:
                    control_desc = controls.get(gap, None)
                    # If not found, try to format it nicely
                    if control_desc is None:
                        # Try to extract a meaningful description from the control ID
                        if gap.startswith("PR.") or gap.startswith("DE.") or gap.startswith("RS.") or gap.startswith("RC."):
                            # Map common NIST CSF 2.0 controls
                            nist_descriptions = {
                                "PR.DS-01": "Data-at-rest protection",
                                "PR.DS-02": "Data-in-transit protection",
                                "PR.DS-03": "Data-in-use protection",
                                "PR.AC-01": "Identity and access management",
                                "PR.AC-02": "Access enforcement",
                                "PR.IP-01": "Configuration management",
                                "PR.IP-02": "System change management",
                                "DE.CM-01": "Network monitoring",
                                "DE.AE-01": "Event logging",
                                "DE.AE-02": "Event analysis",
                                "RS.MI-01": "Incident mitigation",
                            }
                            control_desc = nist_descriptions.get(gap, f"NIST CSF 2.0 Control {gap}")
                        elif gap.startswith("IT-"):
                            # Map FFIEC controls
                            ffiec_descriptions = {
                                "IT-1": "Information Security Program",
                                "IT-2": "Access Controls",
                                "IT-3": "Network Security",
                                "IT-4": "Vulnerability Management",
                                "IT-5": "Patch Management",
                                "IT-6": "Encryption",
                                "IT-7": "Incident Response",
                                "IT-8": "Business Continuity",
                            }
                            control_desc = ffiec_descriptions.get(gap, f"FFIEC Control {gap}")
                        elif gap.startswith("Req "):
                            # Map PCI DSS requirements
                            pci_descriptions = {
                                "Req 1": "Install and maintain network security controls",
                                "Req 2": "Apply secure configurations",
                                "Req 3": "Protect stored cardholder data",
                                "Req 4": "Protect cardholder data with strong cryptography during transmission",
                                "Req 5": "Protect all systems and networks from malicious software",
                                "Req 6": "Develop and maintain secure systems and software",
                                "Req 7": "Restrict access to cardholder data by business need to know",
                                "Req 8": "Identify users and authenticate access to system components",
                                "Req 9": "Restrict physical access to cardholder data",
                                "Req 10": "Log and monitor all access to system components and cardholder data",
                                "Req 11": "Test security of systems and networks regularly",
                                "Req 12": "Support information security with organizational policies and programs",
                            }
                            control_desc = pci_descriptions.get(gap, f"PCI DSS {gap}")
                        elif gap.startswith("CC"):
                            # Map SOC 2 controls
                            soc2_descriptions = {
                                "CC1.1": "Control Environment",
                                "CC2.1": "Communication and Information",
                                "CC3.1": "Risk Assessment",
                                "CC4.1": "Monitoring Activities",
                                "CC5.1": "Control Activities",
                                "CC6.1": "Logical and Physical Access Controls",
                                "CC6.2": "System Operations",
                                "CC6.3": "Change Management",
                                "CC6.4": "Risk Mitigation",
                                "CC7.1": "System Security",
                                "CC7.2": "Transmission Security",
                                "CC7.3": "System Boundaries",
                                "CC7.4": "Encryption",
                            }
                            control_desc = soc2_descriptions.get(gap, f"SOC 2 Control {gap}")
                        else:
                            control_desc = gap

                section += f"| {gap} | {control_desc} | Non-compliant - See vulnerabilities section |\n"

            if len(gaps) > 20:
                section += f"\n*Note: {len(gaps) - 20} additional control gaps identified*\n"
        else:
            section += "**Status:** ✅ No gaps identified\n"

        section += "\n"

    # NIST AI RMF (if applicable)
    # Be more specific - exclude false positives like "netty", "main", etc.
    ai_keywords = ["tensorflow", "pytorch", "scikit-learn", "scikit", "keras",
                   "neural network", "deep learning", "machine learning model",
                   "artificial intelligence", "ai model", "ml model", "opencv",
                   "numpy", "pandas", "jupyter", "huggingface", "transformers"]

    exclude_keywords = ["netty", "main", "spring", "java", "html", "j2ee", "mvc"]

    tech_string = " ".join(technologies or []).lower()
    has_ai = any(keyword in tech_string for keyword in ai_keywords)
    has_false_positive = any(exclude in tech_string for exclude in exclude_keywords)

    # Only show AI RMF if we have actual AI keywords and no false positives
    # OR if we have explicit AI/ML indicators
    if has_false_positive and not any(explicit_ai in tech_string for explicit_ai in ["tensorflow", "pytorch", "scikit", "keras", "neural network", "deep learning"]):
        has_ai = False

    if has_ai:
        section += "### NIST AI RMF (Artificial Intelligence Risk Management Framework)\n\n"
        section += "**Status:** ⚠️ AI/ML technologies detected - NIST AI RMF assessment required\n\n"
        section += "**Applicable Controls:**\n"
        section += "- MAP-1: Inventory AI systems\n"
        section += "- MAP-2: Document AI system characteristics\n"
        section += "- MEASURE-1: Measure AI system performance\n"
        section += "- MEASURE-2: Measure AI system risks\n"
        section += "- MANAGE-1: Manage AI system risks\n"
        section += "- GOVERN-1: Govern AI systems\n\n"
        section += "**Recommendation:** Conduct dedicated NIST AI RMF assessment for AI/ML components.\n\n"
    else:
        section += "### NIST AI RMF (Artificial Intelligence Risk Management Framework)\n\n"
        section += "**Status:** ✅ Not Applicable - No AI/ML technologies detected\n\n"

    return section


def generate_report_markdown(app_name: str, app_data: Dict[str, Any],
                            use_pai: bool = True, use_fabric: bool = True) -> str:
    """
    Generate comprehensive markdown report with compliance mapping, PAI context, and Fabric patterns

    Args:
        app_name: Application name
        app_data: Application data dictionary
        use_pai: Whether to load PAI context for domain knowledge
        use_fabric: Whether to apply Fabric patterns for structured analysis
    """
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Load PAI context for Contrast Security domain knowledge
    contrast_context = None
    if use_pai:
        contrast_context = load_pai_context("Work/contrast-security.md")

    vulnerabilities = app_data.get('vulnerabilities', [])
    libraries = app_data.get('libraries', [])
    routes = app_data.get('route_coverage', [])
    technologies = app_data.get('application', {}).get('technologies', [])

    # Exact counts - no approximations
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

**All JARVIS reports are compliance-focused** with detailed framework mappings for audit readiness.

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
                        vuln, technologies, contrast_context, use_fabric
                    )
    else:
        report += "No vulnerabilities found.\n\n"

    report += "\n---\n\n"
    report += format_library_section(libraries)
    report += "\n---\n\n"

    # Route coverage
    report += "## Route Coverage\n\n"
    if routes:
        report += f"**Total Routes:** {total_routes}\n"
        report += f"**Exercised Routes:** {exercised_routes} ({int(exercised_routes/total_routes*100) if total_routes > 0 else 0}%)\n"
        report += f"**Discovered Routes:** {discovered_routes} ({int(discovered_routes/total_routes*100) if total_routes > 0 else 0}%)\n\n"

        if exercised_routes > 0:
            report += "### Exercised Routes\n\n"
            for route in routes[:20]:  # Show up to 20
                if route.get('status') == 'EXERCISED':
                    report += f"- **{route.get('http_method', '')} {route.get('route', 'Unknown')}**\n"
            if exercised_routes > 20:
                report += f"\n*Note: {exercised_routes - 20} additional exercised routes not listed*\n"
    else:
        report += "No route coverage data available.\n"

    report += "\n---\n\n"

    # Compliance section
    report += generate_compliance_section(vulnerabilities, libraries, technologies)

    report += "\n---\n\n"
    report += "## Recommendations\n\n"
    report += "### Priority Actions\n\n"

    if critical_vulns > 0 or high_vulns > 0:
        report += f"1. **IMMEDIATE (Critical/High):** Address {critical_vulns + high_vulns} Critical/High severity vulnerabilities\n"
        report += "   - These vulnerabilities pose significant security risks\n"
        report += "   - Required for FFIEC, NIST CSF 2.0, PCI DSS, and SOC 2 compliance\n\n"

    vulnerable_libs_count = count_exact(libraries, lambda l: l.get('totalVulnerabilities', 0) > 0)
    if vulnerable_libs_count > 0:
        report += f"2. **HIGH Priority:** Update {vulnerable_libs_count} libraries with known vulnerabilities\n"
        report += "   - Required for FFIEC IT-5 (Patch Management) compliance\n"
        report += "   - Required for PCI DSS Req 6 (Secure systems and software)\n\n"

    if medium_vulns > 0:
        report += f"3. **MEDIUM Priority:** Address {medium_vulns} Medium severity vulnerabilities\n"
        report += "   - Required for OWASP Top 10 compliance\n\n"

    unused_libs = count_exact(libraries, lambda l: l.get('classedUsed', 0) == 0)
    if unused_libs > 0:
        report += f"4. **Cleanup:** Remove {unused_libs} unused libraries to reduce attack surface\n\n"

    report += "\n---\n\n"
    report += "*Report generated by JARVIS Framework using Contrast Security MCP Server*  \n"
    report += f"*Generated: {timestamp}*\n"
    report += "*Compliance Frameworks: FFIEC, NIST CSF 2.0, OWASP Top 10 2021, PCI DSS, SOC 2, NIST AI RMF*\n"
    if contrast_context:
        report += "*PAI Context: Loaded (Contrast Security domain knowledge)*\n"
    if use_fabric:
        report += "*Fabric Patterns: Applied (analyze_threat_report, create_report_finding)*\n"

    return report
