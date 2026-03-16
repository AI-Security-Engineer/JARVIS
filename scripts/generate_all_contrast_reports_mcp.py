#!/usr/bin/env python3
"""
Generate All Contrast Security Compliance Reports via MCP

This script generates compliance reports for all 14 applications (5 D + 9 F)
by calling Contrast MCP tools and using the report generator.

NOTE: This script must be run in Cursor where MCP tools are available.
The MCP tool calls need to be made separately and data passed to this script.

Usage:
    # In Cursor, call MCP tools for each app, then:
    python3 scripts/generate_all_contrast_reports_mcp.py

Created: 2026-01-09
Author: JARVIS
Compliance: NIST CSF 2.0, FFIEC, OWASP Top 10, PCI DSS, SOC 2
"""

import sys
from pathlib import Path
from typing import Dict, List, Any

JARVIS_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(JARVIS_ROOT))
sys.path.insert(0, str(JARVIS_ROOT / "jarvis-common"))

# Import report generator

# Application list with all IDs
APPLICATIONS = [
    # D Applications
    {"name": "disclosures", "appID": "4c7bd4cf-c441-4a00-82b4-3b775cf36e9d"},
    {"name": "digitalCards", "appID": "a14d7d9b-5f30-489c-b41c-7341d66d3555"},
    {"name": "dfaAdmin", "appID": "9c828a80-ff1d-48cc-a2e7-7607f708ad27"},
    {"name": "dfa-bff", "appID": "df0f560b-7dac-49c6-adf2-d79eea803392"},
    {"name": "dxchange", "appID": "36500d4d-e315-4cbf-93b2-9ddcf0172401"},
    # F Applications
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

def print_status(message: str, status: str = "INFO"):
    """Print status message with formatting"""
    symbols = {
        "INFO": "ℹ️",
        "SUCCESS": "✅",
        "ERROR": "❌",
        "WARNING": "⚠️",
        "PROGRESS": "🔄"
    }
    symbol = symbols.get(status, "•")
    print(f"{symbol} {message}")

def format_vulnerability_for_report(vuln: Dict) -> Dict:
    """Format vulnerability data from MCP response to report format"""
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

def format_route_for_report(route: Dict) -> Dict:
    """Format route data from MCP response to report format"""
    route_details = route.get("routeDetailsResponse", {})
    observations = route_details.get("observations", [])

    # Get first observation for method and URL
    method = ""
    url = ""
    if observations:
        first_obs = observations[0]
        method = first_obs.get("verb", "")
        url = first_obs.get("url", "")

    return {
        "route": url,
        "http_method": method,
        "status": route.get("status", "DISCOVERED"),
        "vulnerabilities": route.get("vulnerabilities", 0),
    }

def create_app_data(app_info: Dict, app_details: List[Dict],
                   vulnerabilities: List[Dict], libraries: List[Dict],
                   routes: Dict) -> Dict[str, Any]:
    """Create application data dictionary for report generation"""
    # Get first app detail (should only be one)
    app_detail = app_details[0] if app_details else {}

    # Format vulnerabilities
    formatted_vulns = [format_vulnerability_for_report(v) for v in vulnerabilities]

    # Format routes
    route_list = routes.get("routes", [])
    formatted_routes = [format_route_for_report(r) for r in route_list]

    return {
        "application": {
            "name": app_info["name"],
            "appID": app_info["appID"],
            "status": app_detail.get("status", "Unknown"),
            "lastSeenAt": app_detail.get("lastSeenAt", "Unknown"),
            "language": app_detail.get("language", "Unknown"),
            "technologies": app_detail.get("technologies", []),
            "tags": app_detail.get("tags", []),
        },
        "vulnerabilities": formatted_vulns,
        "libraries": libraries,
        "route_coverage": formatted_routes,
    }

if __name__ == "__main__":
    print("=" * 70)
    print("CONTRAST SECURITY COMPLIANCE REPORT GENERATION")
    print("=" * 70)
    print(f"Total Applications: {len(APPLICATIONS)}")
    print()
    print("⚠️  This script requires MCP tools to be called from Cursor.")
    print("    Please use the MCP tools directly in Cursor to generate reports.")
    print()
    print("Applications to process:")
    for i, app in enumerate(APPLICATIONS, 1):
        print(f"  {i:2d}. {app['name']:30s} (ID: {app['appID']})")
    print()
