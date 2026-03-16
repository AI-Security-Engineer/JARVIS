#!/usr/bin/env python3
"""
Standalone Excel Workbook Generator

This script creates the unified Excel workbook without import conflicts.
Uses a clean import strategy to avoid PIL/logging issues.

Created: 2026-01-09
Author: JARVIS Report Generation Agent
"""

import sys
import re
from pathlib import Path
from datetime import datetime

# Import openpyxl BEFORE any other imports that might conflict
try:
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    OPENPYXL_AVAILABLE = True
except ImportError as e:
    print(f"❌ openpyxl not available: {e}")
    print("   Install with: pip install openpyxl")
    OPENPYXL_AVAILABLE = False
    sys.exit(1)

JARVIS_ROOT = Path(__file__).parent.parent
REPORTS_DIR = JARVIS_ROOT / "Shared-Outputs" / "Contrast-Reports"

def parse_markdown_report(md_file: Path):
    """Parse markdown report to extract metrics"""
    content = md_file.read_text(encoding='utf-8')

    app_name = md_file.stem.replace('_Compliance_Report', '').replace('_', ' ')

    app_data = {
        'name': app_name,
        'vulnerabilities': {
            'total': 0,
            'critical': 0,
            'high': 0,
            'medium': 0,
            'low': 0,
            'note': 0
        },
        'libraries': {
            'total': 0,
            'vulnerable': 0,
            'unused': 0
        },
        'routes': {
            'total': 0,
            'exercised': 0,
            'discovered': 0
        },
        'status': 'Unknown',
        'last_seen': 'Unknown'
    }

    # Extract metrics using regex
    patterns = {
        'vuln_total': r'\*\*Total Vulnerabilities:\*\*\s*(\d+)',
        'vuln_critical': r'\*\*Critical Severity:\*\*\s*(\d+)',
        'vuln_high': r'\*\*High Severity:\*\*\s*(\d+)',
        'vuln_medium': r'\*\*Medium Severity:\*\*\s*(\d+)',
        'vuln_low': r'\*\*Low Severity:\*\*\s*(\d+)',
        'vuln_note': r'\*\*Note Severity:\*\*\s*(\d+)',
        'lib_total': r'\*\*Total Libraries:\*\*\s*(\d+)',
        'lib_vuln': r'\*\*Libraries with Vulnerabilities:\*\*\s*(\d+)',
        'lib_unused': r'\*\*Unused Libraries:\*\*\s*(\d+)',
        'route_total': r'\*\*Total Routes:\*\*\s*(\d+)',
        'route_exercised': r'\*\*Exercised Routes:\*\*\s*(\d+)',
        'route_discovered': r'\*\*Discovered Routes:\*\*\s*(\d+)',
        'status': r'\*\*Status:\*\*\s*([^\n]+)',
        'last_seen': r'\*\*Last Seen:\*\*\s*([^\n]+)',
    }

    # Map patterns to data structure
    mapping = {
        'vuln_total': ('vulnerabilities', 'total'),
        'vuln_critical': ('vulnerabilities', 'critical'),
        'vuln_high': ('vulnerabilities', 'high'),
        'vuln_medium': ('vulnerabilities', 'medium'),
        'vuln_low': ('vulnerabilities', 'low'),
        'vuln_note': ('vulnerabilities', 'note'),
        'lib_total': ('libraries', 'total'),
        'lib_vuln': ('libraries', 'vulnerable'),
        'lib_unused': ('libraries', 'unused'),
        'route_total': ('routes', 'total'),
        'route_exercised': ('routes', 'exercised'),
        'route_discovered': ('routes', 'discovered'),
    }

    for key, pattern in patterns.items():
        match = re.search(pattern, content)
        if match:
            if key in ['status', 'last_seen']:
                app_data[key] = match.group(1).strip()
            else:
                section, field = mapping[key]
                app_data[section][field] = int(match.group(1))

    return app_data

def create_excel_workbook(reports_data, output_file):
    """Create Excel workbook with summary and application sheets"""
    wb = Workbook()

    # Remove default sheet
    if 'Sheet' in wb.sheetnames:
        wb.remove(wb['Sheet'])

    # Colors
    colors = {
        'header_bg': '1F4E78',
        'header_text': 'FFFFFF',
        'critical': 'C00000',
        'high': 'FF6B6B',
        'medium': 'FFA500',
        'low': 'FFD700',
        'note': 'D3D3D3',
    }

    # Styles
    header_fill = PatternFill(start_color=colors['header_bg'], end_color=colors['header_bg'], fill_type='solid')
    header_font = Font(bold=True, color=colors['header_text'], size=11)
    title_font = Font(bold=True, size=16, color=colors['header_bg'])
    border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )

    # Create Summary sheet
    ws = wb.create_sheet("Summary", 0)

    # Title
    ws['A1'] = "Contrast Security Assessment - Summary Report"
    ws['A1'].font = title_font
    ws.merge_cells('A1:F1')
    ws['A1'].alignment = Alignment(horizontal='center', vertical='center')
    ws.row_dimensions[1].height = 30

    # Generation date
    ws['A2'] = f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    ws['A2'].font = Font(size=10, italic=True)
    ws.merge_cells('A2:F2')
    ws.row_dimensions[2].height = 20

    row = 4

    # Overall Statistics
    ws[f'A{row}'] = "Overall Statistics"
    ws[f'A{row}'].font = Font(bold=True, size=12, color=colors['header_bg'])
    ws.merge_cells(f'A{row}:F{row}')
    row += 1

    # Calculate totals
    total_apps = len(reports_data)
    total_vulns = sum(r['vulnerabilities']['total'] for r in reports_data)
    total_critical = sum(r['vulnerabilities']['critical'] for r in reports_data)
    total_high = sum(r['vulnerabilities']['high'] for r in reports_data)
    total_medium = sum(r['vulnerabilities']['medium'] for r in reports_data)
    total_libraries = sum(r['libraries']['total'] for r in reports_data)
    total_routes = sum(r['routes']['total'] for r in reports_data)

    stats = [
        ("Total Applications", total_apps),
        ("Total Vulnerabilities", total_vulns),
        ("Critical Vulnerabilities", total_critical),
        ("High Vulnerabilities", total_high),
        ("Medium Vulnerabilities", total_medium),
        ("Total Libraries", total_libraries),
        ("Total Routes", total_routes),
    ]

    for label, value in stats:
        ws[f'A{row}'] = label
        ws[f'A{row}'].font = Font(bold=True)
        ws[f'B{row}'] = value
        ws[f'B{row}'].font = Font(size=11)
        if 'Critical' in label and value > 0:
            ws[f'B{row}'].fill = PatternFill(start_color=colors['critical'], end_color=colors['critical'], fill_type='solid')
            ws[f'B{row}'].font = Font(size=11, bold=True, color='FFFFFF')
        elif 'High' in label and value > 0:
            ws[f'B{row}'].fill = PatternFill(start_color=colors['high'], end_color=colors['high'], fill_type='solid')
            ws[f'B{row}'].font = Font(size=11, bold=True, color='FFFFFF')
        row += 1

    row += 2

    # Application Summary Table
    ws[f'A{row}'] = "Application Summary"
    ws[f'A{row}'].font = Font(bold=True, size=12, color=colors['header_bg'])
    ws.merge_cells(f'A{row}:F{row}')
    row += 1

    # Headers
    headers = ['Application', 'Status', 'Total Vulns', 'Critical', 'High', 'Medium', 'Libraries', 'Routes']
    for col_idx, header in enumerate(headers, 1):
        cell = ws.cell(row=row, column=col_idx, value=header)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center', vertical='center')
        cell.border = border
    ws.row_dimensions[row].height = 25
    row += 1

    # Application rows
    for app_data in reports_data:
        vulns = app_data['vulnerabilities']
        libs = app_data['libraries']
        routes = app_data['routes']

        col = 1
        ws.cell(row=row, column=col, value=app_data['name']).border = border
        col += 1
        ws.cell(row=row, column=col, value=app_data.get('status', 'Unknown')).border = border
        col += 1
        ws.cell(row=row, column=col, value=vulns['total']).border = border
        col += 1
        ws.cell(row=row, column=col, value=vulns['critical']).border = border
        if vulns['critical'] > 0:
            ws.cell(row=row, column=col).fill = PatternFill(start_color=colors['critical'], end_color=colors['critical'], fill_type='solid')
            ws.cell(row=row, column=col).font = Font(bold=True, color='FFFFFF')
        col += 1
        ws.cell(row=row, column=col, value=vulns['high']).border = border
        if vulns['high'] > 0:
            ws.cell(row=row, column=col).fill = PatternFill(start_color=colors['high'], end_color=colors['high'], fill_type='solid')
            ws.cell(row=row, column=col).font = Font(bold=True, color='FFFFFF')
        col += 1
        ws.cell(row=row, column=col, value=vulns['medium']).border = border
        if vulns['medium'] > 0:
            ws.cell(row=row, column=col).fill = PatternFill(start_color=colors['medium'], end_color=colors['medium'], fill_type='solid')
        col += 1
        ws.cell(row=row, column=col, value=libs['total']).border = border
        col += 1
        ws.cell(row=row, column=col, value=routes['total']).border = border
        row += 1

    # Set column widths
    ws.column_dimensions['A'].width = 30
    ws.column_dimensions['B'].width = 15
    for col in ['C', 'D', 'E', 'F', 'G', 'H']:
        ws.column_dimensions[col].width = 15

    # Create application sheets
    for app_data in reports_data:
        app_name = app_data['name']
        # Sanitize sheet name (Excel has 31 char limit)
        sheet_name = app_name[:31] if len(app_name) <= 31 else app_name[:28] + "..."

        ws_app = wb.create_sheet(sheet_name)

        # Title
        ws_app['A1'] = f"{app_name} - Security Assessment"
        ws_app['A1'].font = title_font
        ws_app.merge_cells('A1:D1')
        ws_app['A1'].alignment = Alignment(horizontal='center')
        ws_app.row_dimensions[1].height = 30

        row = 3

        # Key Metrics
        ws_app[f'A{row}'] = "Key Metrics"
        ws_app[f'A{row}'].font = Font(bold=True, size=12, color=colors['header_bg'])
        ws_app.merge_cells(f'A{row}:D{row}')
        row += 1

        metrics = [
            ("Total Vulnerabilities", app_data['vulnerabilities']['total']),
            ("Critical", app_data['vulnerabilities']['critical']),
            ("High", app_data['vulnerabilities']['high']),
            ("Medium", app_data['vulnerabilities']['medium']),
            ("Low", app_data['vulnerabilities']['low']),
            ("Note", app_data['vulnerabilities']['note']),
            ("Total Libraries", app_data['libraries']['total']),
            ("Libraries with Vulnerabilities", app_data['libraries']['vulnerable']),
            ("Total Routes", app_data['routes']['total']),
        ]

        for label, value in metrics:
            ws_app[f'A{row}'] = label
            ws_app[f'A{row}'].font = Font(bold=True)
            ws_app[f'B{row}'] = value
            ws_app[f'B{row}'].border = border
            row += 1

        # Set column widths
        ws_app.column_dimensions['A'].width = 30
        ws_app.column_dimensions['B'].width = 15

    # Set summary as active
    wb.active = wb['Summary']

    # Save
    output_file.parent.mkdir(parents=True, exist_ok=True)
    wb.save(output_file)

    return str(output_file)

def main():
    print("=" * 70)
    print("CREATING UNIFIED EXCEL WORKBOOK (STANDALONE)")
    print("=" * 70)
    print()

    if not REPORTS_DIR.exists():
        print(f"❌ Reports directory not found: {REPORTS_DIR}")
        return

    # Find all Compliance Report files
    md_files = list(REPORTS_DIR.glob("*_Compliance_Report_*.md"))

    if not md_files:
        print(f"⚠️  No Compliance Report files found in {REPORTS_DIR}")
        return

    print(f"✅ Found {len(md_files)} report(s)")
    print()

    # Parse all reports
    print("Parsing reports...")
    reports_data = []
    for md_file in sorted(md_files):
        print(f"   ✓ {md_file.name}")
        try:
            app_data = parse_markdown_report(md_file)
            reports_data.append(app_data)
        except Exception as e:
            print(f"   ⚠️  Error parsing {md_file.name}: {e}")

    if not reports_data:
        print("❌ No reports could be parsed")
        return

    print()
    print(f"📊 Creating Excel workbook with {len(reports_data)} applications...")

    # Create output file
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    excel_file = REPORTS_DIR / f"Contrast_Security_Unified_Report_{timestamp}.xlsx"

    try:
        output_path = create_excel_workbook(reports_data, excel_file)
        print()
        print(f"✅ Excel workbook created: {output_path}")
        print("   Summary tab: Overall statistics")
        print(f"   Application tabs: {len(reports_data)} detailed reports")
        print()
    except Exception as e:
        print(f"❌ Error creating Excel workbook: {e}")
        import traceback
        traceback.print_exc()
        return

if __name__ == "__main__":
    main()
