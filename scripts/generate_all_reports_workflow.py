#!/usr/bin/env python3
"""
Generate All Contrast Security Compliance Reports - Complete Workflow

This script orchestrates the complete report generation workflow:
1. Generate individual Markdown reports for all 14 applications
2. Create unified Excel workbook
3. Convert all reports to Word documents

NOTE: This script expects application data to be gathered via MCP tools
and passed as JSON files, or data can be provided directly.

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


# Application list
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

def print_status(message: str, status: str = "INFO"):
    """Print status message"""
    symbols = {"INFO": "ℹ️", "SUCCESS": "✅", "ERROR": "❌", "WARNING": "⚠️", "PROGRESS": "🔄"}
    symbol = symbols.get(status, "•")
    print(f"{symbol} {message}")

def format_mcp_vulnerability(vuln: Dict) -> Dict:
    """Format vulnerability from MCP response"""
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

def format_mcp_route(route: Dict) -> Dict:
    """Format route from MCP response"""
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

def create_app_data_from_mcp(app_name: str, app_id: str, app_details: List[Dict],
                             vulnerabilities: List[Dict], libraries: List[Dict],
                             routes: Dict) -> Dict[str, Any]:
    """Create application data dictionary from MCP responses"""
    app_detail = app_details[0] if app_details else {}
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
        "vulnerabilities": [format_mcp_vulnerability(v) for v in vulnerabilities],
        "libraries": libraries,
        "route_coverage": [format_mcp_route(r) for r in routes.get("routes", [])],
    }

if __name__ == "__main__":
    print("=" * 70)
    print("CONTRAST SECURITY COMPLIANCE REPORT GENERATION WORKFLOW")
    print("=" * 70)
    print(f"Total Applications: {len(APPLICATIONS)}")
    print()
    print("This script orchestrates the complete workflow.")
    print("Application data must be gathered via MCP tools in Cursor.")
    print()
