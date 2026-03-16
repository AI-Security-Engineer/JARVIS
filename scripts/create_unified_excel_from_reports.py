#!/usr/bin/env python3
"""
Create Unified Excel Workbook from Contrast Compliance Reports

This script generates a unified Excel workbook from all generated Compliance Reports.
It loads all *_Compliance_Report_*.md files and creates a summary + individual tabs.

Created: 2026-01-09
Author: JARVIS Report Generation Agent
"""

import sys
from pathlib import Path
from datetime import datetime

JARVIS_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(JARVIS_ROOT))
sys.path.insert(0, str(JARVIS_ROOT / "jarvis-common"))

from scripts.generate_unified_contrast_excel_report import UnifiedContrastExcelGenerator

def main():
    print("=" * 70)
    print("CREATING UNIFIED EXCEL WORKBOOK FROM COMPLIANCE REPORTS")
    print("=" * 70)
    print()

    reports_dir = Path('Shared-Outputs/Contrast-Reports')
    if not reports_dir.exists():
        print(f"❌ Reports directory not found: {reports_dir}")
        return

    # Find all Compliance Report markdown files
    md_files = list(reports_dir.glob("*_Compliance_Report_*.md"))

    if not md_files:
        print(f"⚠️  No Compliance Report files found in {reports_dir}")
        print("   Looking for pattern: *_Compliance_Report_*.md")
        return

    print(f"✅ Found {len(md_files)} report(s)")
    print()

    # Create output file
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    excel_file = reports_dir / f"Contrast_Security_Unified_Report_{timestamp}.xlsx"

    print("📊 Creating unified Excel workbook...")
    print(f"   Output: {excel_file.name}")
    print()

    # Create generator
    generator = UnifiedContrastExcelGenerator(str(excel_file))

    # Load all reports
    print("Loading reports:")
    for md_file in sorted(md_files):
        print(f"   ✓ {md_file.name}")
        generator.load_from_markdown(md_file)

    print()
    print("📝 Generating Excel workbook...")

    # Generate Excel workbook
    try:
        output_path = generator.generate()
        print()
        print(f"✅ Excel workbook created: {output_path}")
        print()
        print("📋 Workbook includes:")
        print("   - Summary tab: Overall statistics and application summary")
        print(f"   - Application tabs: {len(generator.app_reports)} detailed application reports")
        print("   - Professional formatting with color-coded severity levels")
        print("   - M365-compatible format")
        print()
    except Exception as e:
        print(f"❌ Error generating Excel workbook: {e}")
        import traceback
        traceback.print_exc()
        return

    print("=" * 70)
    print("NEXT STEPS")
    print("=" * 70)
    print("1. Review the Excel workbook for executive summary")
    print("2. Convert Markdown reports to Word using JARVIS jarvis_convert_to_word tool")
    print()

if __name__ == "__main__":
    main()
