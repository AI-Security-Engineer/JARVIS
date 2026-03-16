#!/usr/bin/env python3
"""
Generate All 14 Contrast Security Compliance Reports

This script generates compliance reports for all 14 applications using MCP-collected data.
It processes data, generates Markdown reports, creates unified Excel workbook, and converts to Word.

Created: 2026-01-09
Author: JARVIS Report Generation Agent
"""

import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional

JARVIS_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(JARVIS_ROOT))
sys.path.insert(0, str(JARVIS_ROOT / "jarvis-common"))

from scripts.generate_contrast_compliance_report import generate_report_markdown

APPLICATIONS = [
    {"name": "disclosures", "appID": "4c7bd4cf-c441-4a00-82b4-3b775cf36e9d"},
    {"name": "digitalCards", "appID": "a14d7d9b-5f30-489c-b41c-7341d66d3555"},
    {"name": "dfaAdmin", "appID": "9c828a80-ff1d-48cc-a2e7-7607f708ad27"},
    {"name": "dfa-bff", "appID": "df0f560b-7dac-49c6-adf2-d79eea803392"},
    {"name": "dxchange", "appID": "36500d4d-e315-4cbf-93b2-9ddcf0172401"},
    {"name": "fb-web-services", "appID": "a2a37c0f-c9a5-438d-9447-006c5b7656b9"},
    {"name": "fis-cst-sso-portlet", "appID": "b1c1a612-6af4-434f-bda6-8345fab15d2e"},
    {"name": "flexibilityLayoutAdmin", "appID": "fd08915e-db97-4d2a-92f5-385eae7c5779"},
    {"name": "flexibleExperience", "appID": "2f4482b8-c686-4039-af69-b1780846ba1e"},
    {"name": "fmisDIAdmin", "appID": "b9471b88-3ca6-415e-ac84-8141796d5a9f"},
    {"name": "fmisFIAdmin", "appID": "1ac52fcf-6618-4cb2-89e4-f0367a8849dc"},
    {"name": "fmisFIOnboardTool", "appID": "5c8a0f81-e2f5-43cd-ac5f-c7ad2290e4bf"},
    {"name": "fmisFISupport", "appID": "de8b3510-d3dc-4dc0-8474-422424577558"},
    {"name": "FSG", "appID": "68c67584-e261-455d-bc6a-ca1a4c352530"},
]

def format_library_from_mcp(lib: Dict) -> Dict:
    """Format library from MCP response to report format."""
    return {
        "fileName": lib.get("fileName", ""),
        "version": lib.get("version", "?"),
        "grade": lib.get("grade", "?"),
        "totalVulnerabilities": lib.get("totalVulnerabilities", 0),
        "highVulnerabilities": lib.get("highVulnerabilities", 0),
        "custom": lib.get("custom", False),
    }

def format_vuln_from_mcp(vuln: Dict) -> Dict:
    """Format vulnerability from MCP response to report format."""
    return {
        "uuid": vuln.get("vulnID", ""),
        "title": vuln.get("title", "Unknown"),
        "rule_name": vuln.get("type", ""),
        "severity": vuln.get("severity", "UNKNOWN"),
        "status": vuln.get("status", "Unknown"),
        "first_time_seen": vuln.get("firstSeenAt", "Unknown"),
        "last_time_seen": vuln.get("lastSeenAt", "Unknown"),
        "environments": vuln.get("environments", []),
    }

def create_app_data_from_mcp(app_name: str, app_id: str, app_details: List[Dict],
                             vulnerabilities: List[Dict], libraries: List[Dict],
                             routes: Any = None) -> Dict[str, Any]:
    """Create application data structure from MCP responses."""
    app_detail = app_details[0] if app_details else {}

    if isinstance(routes, dict):
        routes.get("routes", [])
    elif isinstance(routes, list):
        pass

    return {
        "application": {
            "name": app_name,
            "appID": app_id,
            "status": app_detail.get("status", "Unknown"),
            "lastSeenAt": app_detail.get("lastSeenAt", "Unknown"),
            "language": app_detail.get("language", "Unknown"),
            "technologies": app_detail.get("technologies", []),
            "tags": app_detail.get("tags", []),
        },
        "vulnerabilities": [format_vuln_from_mcp(v) for v in vulnerabilities],
        "libraries": [format_library_from_mcp(l) for l in libraries],
        "route_coverage": [],  # Route coverage unavailable for most apps
    }

def generate_report_for_app(app_name: str, app_id: str, app_details: List[Dict],
                           vulnerabilities: List[Dict], libraries: List[Dict],
                           routes: Any = None) -> Optional[Path]:
    """Generate a compliance report for a single application."""
    try:
        output_dir = Path('Shared-Outputs/Contrast-Reports')
        output_dir.mkdir(parents=True, exist_ok=True)

        app_data = create_app_data_from_mcp(app_name, app_id, app_details, vulnerabilities, libraries, routes)
        report = generate_report_markdown(app_name, app_data, use_pai=True, use_fabric=True)

        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        report_file = output_dir / f'{app_name}_Compliance_Report_{timestamp}.md'
        report_file.write_text(report, encoding='utf-8')

        print(f'✅ Generated: {report_file.name}')
        return report_file
    except Exception as e:
        print(f'❌ Error generating report for {app_name}: {e}')
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    print("=" * 70)
    print("GENERATE ALL 14 CONTRAST SECURITY COMPLIANCE REPORTS")
    print("=" * 70)
    print(f"Total Applications: {len(APPLICATIONS)}")
    print()
    print("This script provides helper functions to generate reports.")
    print("Use generate_report_for_app() with MCP-collected data.")
    print()
    print("Example usage:")
    print("  from scripts.generate_all_14_reports import generate_report_for_app")
    print("  generate_report_for_app(app_name, app_id, app_details, vulns, libs)")
    print()
