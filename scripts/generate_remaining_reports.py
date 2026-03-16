#!/usr/bin/env python3
"""
Generate Remaining Contrast Security Compliance Reports

Generates reports for all remaining applications using collected data.
"""

import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any

JARVIS_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(JARVIS_ROOT))
sys.path.insert(0, str(JARVIS_ROOT / "jarvis-common"))

from scripts.generate_contrast_compliance_report import generate_report_markdown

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
                           routes: Any = None) -> Path:
    """Generate a compliance report for a single application."""
    output_dir = Path('Shared-Outputs/Contrast-Reports')
    output_dir.mkdir(parents=True, exist_ok=True)

    app_data = create_app_data_from_mcp(app_name, app_id, app_details, vulnerabilities, libraries, routes)
    report = generate_report_markdown(app_name, app_data, use_pai=True, use_fabric=True)

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    report_file = output_dir / f'{app_name}_Compliance_Report_{timestamp}.md'
    report_file.write_text(report, encoding='utf-8')

    print(f'✅ Generated: {report_file.name}')
    return report_file

if __name__ == "__main__":
    print("=" * 70)
    print("GENERATE REMAINING CONTRAST SECURITY COMPLIANCE REPORTS")
    print("=" * 70)
    print()
    print("This script provides helper functions to generate reports.")
    print("Use generate_report_for_app() with MCP-collected data.")
    print()
