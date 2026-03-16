#!/usr/bin/env python3
"""
Batch Generate Contrast Security Compliance Reports

This script orchestrates the generation of all Contrast security reports
for D and F applications, then creates a unified Excel workbook.

Usage:
    python3 batch_generate_contrast_reports.py

Note: This script uses Contrast MCP tools which must be available in Cursor.
For standalone execution, you would need to implement MCP client calls.

Created: 2026-01-09
Author: JARVIS
Compliance: NIST CSF 2.0, FFIEC
"""

import sys
from pathlib import Path
from datetime import datetime

JARVIS_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(JARVIS_ROOT))
sys.path.insert(0, str(JARVIS_ROOT / "jarvis-common"))

# Import report generator
try:
    from scripts.generate_contrast_compliance_report import (
        get_application_data,
        generate_report_markdown
    )
    from scripts.generate_unified_contrast_excel_report import UnifiedContrastExcelGenerator
except ImportError as e:
    print(f"❌ Error importing modules: {e}")
    print("   Make sure you're running from the JARVIS root directory")
    sys.exit(1)

# Application list (D and F applications)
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
    # Note: Remaining F applications need actual app IDs
    # {"name": "fmisFIAdmin", "appID": "..."},
    # {"name": "fmisFIOnboardTool", "appID": "..."},
    # {"name": "fmisFISupport", "appID": "..."},
    # {"name": "FSG", "appID": "..."},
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

def main():
    print("=" * 70)
    print("CONTRAST SECURITY COMPLIANCE REPORT GENERATION")
    print("=" * 70)
    print(f"Total Applications: {len(APPLICATIONS)}")
    print()

    output_dir = JARVIS_ROOT / "Shared-Outputs" / "Contrast-Reports"
    output_dir.mkdir(parents=True, exist_ok=True)

    generated_reports = []
    failed_reports = []

    # Step 1: Generate individual reports
    print_status("Step 1: Generating individual compliance reports", "PROGRESS")
    print()

    for i, app in enumerate(APPLICATIONS, 1):
        app_name = app["name"]
        app_id = app["appID"]

        print_status(f"[{i}/{len(APPLICATIONS)}] Processing: {app_name}", "PROGRESS")

        try:
            # Get application data via MCP tools
            # Note: In Cursor, these would be actual MCP tool calls
            # For now, we'll use the mock data function
            print(f"   Retrieving data for {app_name}...")
            app_data = get_application_data(app_name, app_id)

            # Generate markdown report
            print("   Generating compliance report...")
            markdown_content = generate_report_markdown(app_name, app_data)

            # Save report
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            report_file = output_dir / f"{app_name}_Compliance_Report_{timestamp}.md"
            report_file.write_text(markdown_content, encoding='utf-8')

            generated_reports.append(str(report_file))
            print_status(f"   ✅ Report saved: {report_file.name}", "SUCCESS")

        except Exception as e:
            print_status(f"   ❌ Failed: {str(e)}", "ERROR")
            failed_reports.append({"name": app_name, "error": str(e)})

    print()
    print("=" * 70)
    print("Step 2: Creating Unified Excel Workbook")
    print("=" * 70)

    if not generated_reports:
        print_status("No reports generated. Cannot create Excel workbook.", "ERROR")
        return

    try:
        # Create Excel generator
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        excel_file = output_dir / f"Contrast_Security_Unified_Report_{timestamp}.xlsx"

        print_status(f"Creating unified Excel workbook: {excel_file.name}", "PROGRESS")

        generator = UnifiedContrastExcelGenerator(str(excel_file))

        # Load all markdown reports
        for report_path in generated_reports:
            print(f"   Loading: {Path(report_path).name}")
            generator.load_from_markdown(Path(report_path))

        # Generate Excel workbook
        print("   Generating Excel workbook...")
        output_path = generator.generate()

        print_status(f"✅ Excel workbook created: {output_path}", "SUCCESS")

    except Exception as e:
        print_status(f"❌ Failed to create Excel workbook: {str(e)}", "ERROR")
        import traceback
        traceback.print_exc()

    print()
    print("=" * 70)
    print("SUMMARY")
    print("=" * 70)
    print(f"✅ Generated: {len(generated_reports)} reports")
    print(f"❌ Failed: {len(failed_reports)} reports")

    if failed_reports:
        print("\nFailed Applications:")
        for failed in failed_reports:
            print(f"  - {failed['name']}: {failed['error']}")

    print()
    print("=" * 70)
    print("NEXT STEPS")
    print("=" * 70)
    print("1. Review generated reports in: Shared-Outputs/Contrast-Reports/")
    print("2. Convert MD reports to Word using JARVIS jarvis_convert_to_word tool")
    print("3. Review unified Excel workbook for executive summary")
    print()

if __name__ == "__main__":
    main()
