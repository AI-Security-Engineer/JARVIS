#!/usr/bin/env python3
"""
Generate Contrast Security Report for Individual Application

Uses Contrast MCP tools and JARVIS/PAI/Fabric patterns to generate comprehensive
security reports for applications.

Created: 2026-01-09
Author: JARVIS
Compliance: NIST CSF 2.0, FFIEC
"""

import sys
import json
import argparse
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any

# Add JARVIS root to path
JARVIS_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(JARVIS_ROOT))
sys.path.insert(0, str(JARVIS_ROOT / "Automation" / "report_generators"))

try:
    from Automation.report_generators.generic_report_generator import GenericReportGenerator
except ImportError:
    print("⚠️  Could not import GenericReportGenerator, using basic report generation")
    GenericReportGenerator = None


def get_application_data(app_name: str, app_id: str) -> Dict[str, Any]:
    """
    Get comprehensive data for an application using Contrast MCP tools

    Note: This function should be called from within Cursor where MCP tools are available
    For now, returns structure that will be populated by MCP tool calls
    """
    return {
        "application": {
            "name": app_name,
            "appID": app_id,
            "status": "unknown",
            "lastSeenAt": None,
            "language": None,
            "technologies": [],
            "tags": [],
            "metadata": []
        },
        "vulnerabilities": [],
        "libraries": [],
        "route_coverage": [],
        "protection_rules": [],
        "session_metadata": []
    }


def format_vulnerability_data(vulns: List[Dict]) -> List[Dict[str, Any]]:
    """Format vulnerability data for report"""
    formatted = []
    for vuln in vulns:
        formatted.append({
            "vulnerability_id": vuln.get("uuid", ""),
            "title": vuln.get("title", ""),
            "severity": vuln.get("severity", ""),
            "status": vuln.get("status", ""),
            "vulnerability_type": vuln.get("rule_name", ""),
            "first_seen": vuln.get("first_time_seen", ""),
            "last_seen": vuln.get("last_time_seen", ""),
            "environment": ", ".join(vuln.get("environments", [])),
            "application": vuln.get("application", {}).get("name", ""),
            "file_path": vuln.get("file_path", ""),
            "line_number": vuln.get("line_number", ""),
            "http_method": vuln.get("http_method", ""),
            "http_endpoint": vuln.get("http_endpoint", ""),
            "remediation_guidance": vuln.get("remediation_guidance", "")
        })
    return formatted


def generate_report_markdown(app_data: Dict[str, Any], app_name: str) -> str:
    """Generate Markdown report"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    report = f"""# Contrast Security Report: {app_name}

**Generated:** {timestamp}
**Application ID:** {app_data['application']['appID']}
**Status:** {app_data['application'].get('status', 'Unknown')}
**Language:** {app_data['application'].get('language', 'Unknown')}

---

## Executive Summary

This report provides a comprehensive security assessment for **{app_name}** based on Contrast Security IAST/RASP data.

### Key Metrics

- **Total Vulnerabilities:** {len(app_data.get('vulnerabilities', []))}
- **Critical/High Severity:** {len([v for v in app_data.get('vulnerabilities', []) if v.get('severity') in ['CRITICAL', 'HIGH']])}
- **Libraries:** {len(app_data.get('libraries', []))}
- **Routes Discovered:** {len([r for r in app_data.get('route_coverage', []) if r.get('status') == 'DISCOVERED'])}
- **Routes Exercised:** {len([r for r in app_data.get('route_coverage', []) if r.get('status') == 'EXERCISED'])}

---

## Application Information

**Name:** {app_data['application']['name']}
**Application ID:** {app_data['application']['appID']}
**Status:** {app_data['application'].get('status', 'Unknown')}
**Last Seen:** {app_data['application'].get('lastSeenAt', 'Unknown')}
**Language:** {app_data['application'].get('language', 'Unknown')}

### Technologies
{chr(10).join(f"- {tech}" for tech in app_data['application'].get('technologies', [])) if app_data['application'].get('technologies') else "None identified"}

### Tags
{chr(10).join(f"- {tag}" for tag in app_data['application'].get('tags', [])) if app_data['application'].get('tags') else "No tags"}

---

## Vulnerabilities

"""

    vulns = app_data.get('vulnerabilities', [])
    if vulns:
        # Group by severity
        by_severity = {}
        for vuln in vulns:
            severity = vuln.get('severity', 'UNKNOWN')
            if severity not in by_severity:
                by_severity[severity] = []
            by_severity[severity].append(vuln)

        for severity in ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW', 'NOTE']:
            if severity in by_severity:
                report += f"\n### {severity} Severity ({len(by_severity[severity])})\n\n"
                for vuln in by_severity[severity][:10]:  # Limit to 10 per severity
                    report += f"#### {vuln.get('title', 'Unknown')}\n\n"
                    report += f"- **Type:** {vuln.get('rule_name', 'Unknown')}\n"
                    report += f"- **Status:** {vuln.get('status', 'Unknown')}\n"
                    report += f"- **Location:** {vuln.get('file_path', 'Unknown')}:{vuln.get('line_number', 'N/A')}\n"
                    if vuln.get('http_endpoint'):
                        report += f"- **Endpoint:** {vuln.get('http_method', '')} {vuln.get('http_endpoint', '')}\n"
                    report += f"- **First Seen:** {vuln.get('first_time_seen', 'Unknown')}\n"
                    report += f"- **Last Seen:** {vuln.get('last_time_seen', 'Unknown')}\n"
                    report += "\n"
                if len(by_severity[severity]) > 10:
                    report += f"*... and {len(by_severity[severity]) - 10} more {severity} vulnerabilities*\n\n"
    else:
        report += "No vulnerabilities found.\n\n"

    report += "\n---\n\n## Libraries\n\n"
    libraries = app_data.get('libraries', [])
    if libraries:
        report += f"Total Libraries: {len(libraries)}\n\n"
        for lib in libraries[:20]:  # Limit to 20
            report += f"- **{lib.get('name', 'Unknown')}** {lib.get('version', 'Unknown')}\n"
            if lib.get('class_usage_count', 0) == 0:
                report += "  - ⚠️  Unused (class usage count = 0)\n"
        if len(libraries) > 20:
            report += f"\n*... and {len(libraries) - 20} more libraries*\n"
    else:
        report += "No library data available.\n"

    report += "\n---\n\n## Route Coverage\n\n"
    routes = app_data.get('route_coverage', [])
    if routes:
        discovered = len([r for r in routes if r.get('status') == 'DISCOVERED'])
        exercised = len([r for r in routes if r.get('status') == 'EXERCISED'])
        report += f"- **Discovered:** {discovered} routes\n"
        report += f"- **Exercised:** {exercised} routes\n"
        report += f"- **Total:** {len(routes)} routes\n"
    else:
        report += "No route coverage data available.\n"

    report += "\n---\n\n## Protection Rules\n\n"
    rules = app_data.get('protection_rules', [])
    if rules:
        report += f"Total Protection Rules: {len(rules)}\n\n"
        for rule in rules[:10]:
            report += f"- **{rule.get('name', 'Unknown')}**\n"
            report += f"  - Type: {rule.get('type', 'Unknown')}\n"
    else:
        report += "No protection rules data available.\n"

    report += "\n---\n\n## Recommendations\n\n"
    report += "### Priority Actions\n\n"

    critical_high = len([v for v in vulns if v.get('severity') in ['CRITICAL', 'HIGH']])
    if critical_high > 0:
        report += f"1. **Immediate:** Address {critical_high} Critical/High severity vulnerabilities\n"

    unused_libs = len([l for l in libraries if l.get('class_usage_count', 0) == 0])
    if unused_libs > 0:
        report += f"2. **Cleanup:** Remove {unused_libs} unused libraries to reduce attack surface\n"

    if discovered > exercised if routes else False:
        report += f"3. **Testing:** Increase route coverage - {discovered - exercised} routes discovered but not exercised\n"

    report += "\n### Compliance\n\n"
    report += "- **NIST CSF 2.0:** PROTECT, DETECT, RESPOND functions\n"
    report += "- **FFIEC:** Security assessment and vulnerability management\n"

    report += "\n---\n\n"
    report += "*Report generated by JARVIS Framework using Contrast Security MCP Server*  \n"
    report += f"*Generated: {timestamp}*\n"

    return report


def main():
    parser = argparse.ArgumentParser(description="Generate Contrast Security Report for Application")
    parser.add_argument("app_name", help="Application name")
    parser.add_argument("app_id", help="Application ID (UUID)")
    parser.add_argument("--output-dir", default="Shared-Outputs/Contrast-Reports",
                       help="Output directory for reports")
    parser.add_argument("--formats", nargs="+",
                       choices=["markdown", "json", "excel", "word", "powerpoint"],
                       default=["markdown", "json"],
                       help="Output formats")

    args = parser.parse_args()

    # Create output directory
    output_dir = Path(JARVIS_ROOT) / args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"📊 Generating report for: {args.app_name}")
    print(f"   Application ID: {args.app_id}")
    print(f"   Output directory: {output_dir}")
    print()

    # Note: In actual execution, MCP tools would be called here
    # For now, we'll create a structure that shows what data would be collected
    print("⚠️  Note: This script requires MCP tool calls from within Cursor")
    print("   The report structure is prepared, but actual data collection")
    print("   should be done using Contrast MCP tools in Cursor environment")
    print()

    # Create basic app data structure
    app_data = get_application_data(args.app_name, args.app_id)

    # Generate markdown report
    if "markdown" in args.formats:
        markdown_content = generate_report_markdown(app_data, args.app_name)
        md_file = output_dir / f"{args.app_name.replace(' ', '_')}_Security_Report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        md_file.write_text(markdown_content, encoding='utf-8')
        print(f"✅ Markdown report: {md_file}")

    # Generate JSON report
    if "json" in args.formats:
        json_data = {
            "report_metadata": {
                "application_name": args.app_name,
                "application_id": args.app_id,
                "generated": datetime.now().isoformat(),
                "report_type": "Contrast Security Assessment"
            },
            "application_data": app_data
        }
        json_file = output_dir / f"{args.app_name.replace(' ', '_')}_Security_Report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        json_file.write_text(json.dumps(json_data, indent=2, default=str), encoding='utf-8')
        print(f"✅ JSON report: {json_file}")

    print()
    print("📋 Next Steps:")
    print("   1. Use Contrast MCP tools to populate actual data")
    print("   2. Call this script from within Cursor with MCP tool access")
    print("   3. Use JARVIS report generators for Excel/Word/PowerPoint formats")


if __name__ == "__main__":
    main()
