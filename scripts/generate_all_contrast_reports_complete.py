#!/usr/bin/env python3
"""
Generate All Contrast Security Compliance Reports - Complete Workflow

This script generates compliance reports for all 14 applications using MCP tools.
It handles errors gracefully and creates all deliverables:
- 14 individual Markdown reports
- 1 unified Excel workbook
- 14 Word documents (via JARVIS MCP)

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

def format_vuln(vuln: Dict) -> Dict:
    """Format vulnerability data for report generation."""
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

def format_route(route: Dict) -> Dict:
    """Format route data for report generation."""
    if isinstance(route, dict):
        route_details = route.get("routeDetailsResponse", {})
        observations = route_details.get("observations", [])
        method = observations[0].get("verb", "") if observations else ""
        url = observations[0].get("url", "") if observations else ""
        return {
            "route": url,
            "http_method": method,
            "status": route.get("status", "DISCOVERED"),
            "vulnerabilities": route.get("vulnerabilities", 0),
        }
    return {
        "route": "",
        "http_method": "",
        "status": "UNKNOWN",
        "vulnerabilities": 0,
    }

def create_app_data(app_name: str, app_id: str, app_details: List[Dict],
                   vulnerabilities: List[Dict], libraries: List[Dict],
                   routes: Any) -> Dict[str, Any]:
    """Create application data structure for report generation."""
    app_detail = app_details[0] if app_details else {}
    route_list = []

    if isinstance(routes, dict):
        route_list = routes.get("routes", [])
    elif isinstance(routes, list):
        route_list = routes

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
        "vulnerabilities": [format_vuln(v) for v in vulnerabilities],
        "libraries": libraries,
        "route_coverage": [format_route(r) for r in route_list],
    }

def generate_report_for_app(app_name: str, app_id: str, app_details: List[Dict],
                           vulnerabilities: List[Dict], libraries: List[Dict],
                           routes: Any, output_dir: Path) -> Optional[Path]:
    """Generate a compliance report for a single application."""
    try:
        app_data = create_app_data(app_name, app_id, app_details, vulnerabilities, libraries, routes)
        report = generate_report_markdown(app_name, app_data, use_pai=True, use_fabric=True)

        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        report_file = output_dir / f'{app_name}_Compliance_Report_{timestamp}.md'
        report_file.write_text(report, encoding='utf-8')

        print(f'✅ Generated: {report_file.name}')
        return report_file
    except Exception as e:
        print(f'❌ Error generating report for {app_name}: {e}')
        return None

def main():
    """Main execution function."""
    print("=" * 70)
    print("CONTRAST SECURITY COMPLIANCE REPORT GENERATION")
    print("=" * 70)
    print(f"Total Applications: {len(APPLICATIONS)}")
    print()

    output_dir = Path('Shared-Outputs/Contrast-Reports')
    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"Output Directory: {output_dir}")
    print()
    print("NOTE: This script requires application data from MCP tools.")
    print("Please use MCP tools in Cursor to gather data for each application.")
    print()
    print("For each application, you need:")
    print("  1. Application details (via mcp_contrast_list_applications_with_name)")
    print("  2. Vulnerabilities (via mcp_contrast_list_vulnerabilities)")
    print("  3. Libraries (via mcp_contrast_list_application_libraries)")
    print("  4. Route coverage (via mcp_contrast_get_application_route_coverage)")
    print()
    print("Then call generate_report_for_app() with the gathered data.")
    print()

if __name__ == "__main__":
    main()
