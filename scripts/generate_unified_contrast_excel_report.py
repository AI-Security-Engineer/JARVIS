#!/usr/bin/env python3
"""
Generate Unified Contrast Security Compliance Excel Report

Creates a professional M365-compatible Excel workbook with:
- Summary tab (rollup of all findings with compliance gaps)
- One tab per application (compliance-focused)

Extends existing compliance Excel generator patterns.
Uses JARVIS patterns for professional formatting and M365 compatibility.

All reports are compliance-focused with FFIEC, NIST CSF 2.0, OWASP, PCI DSS, SOC 2 mappings.

Created: 2026-01-09
Author: JARVIS
Compliance: NIST CSF 2.0, FFIEC, OWASP Top 10, PCI DSS, SOC 2
"""

import sys
import argparse
from pathlib import Path
from datetime import datetime
from typing import Dict, Any

try:
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
except ImportError:
    print("❌ Error: openpyxl not installed. Install with: pip install openpyxl")
    sys.exit(1)

# Add JARVIS root to path
JARVIS_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(JARVIS_ROOT))
sys.path.insert(0, str(JARVIS_ROOT / "Automation" / "report_generators"))

# Try to import existing compliance Excel generator for pattern reuse
try:
    EXISTING_GENERATOR_AVAILABLE = True
except ImportError:
    EXISTING_GENERATOR_AVAILABLE = False
    print("ℹ️  Existing compliance Excel generator not available, using standalone implementation")


class UnifiedContrastExcelGenerator:
    """Generate unified Excel workbook from Contrast application reports"""

    def __init__(self, output_file: str):
        self.output_file = Path(output_file)
        self.wb = Workbook()
        self.summary_data = []
        self.app_reports = []

        # Professional color scheme (M365 compatible)
        self.colors = {
            'header_bg': '1F4E78',  # Dark blue
            'header_text': 'FFFFFF',  # White
            'critical': 'C00000',  # Red
            'high': 'FF6B6B',  # Light red
            'medium': 'FFA500',  # Orange
            'low': 'FFD700',  # Gold
            'note': 'D3D3D3',  # Light gray
            'success': 'C6EFCE',  # Light green
            'warning': 'FFEB9C',  # Light yellow
            'info': 'D9E1F2',  # Light blue
            'border': '000000'  # Black
        }

        # Style definitions
        self.header_fill = PatternFill(
            start_color=self.colors['header_bg'],
            end_color=self.colors['header_bg'],
            fill_type='solid'
        )
        self.header_font = Font(bold=True, color=self.colors['header_text'], size=11)
        self.title_font = Font(bold=True, size=16, color=self.colors['header_bg'])
        self.subtitle_font = Font(bold=True, size=12, color=self.colors['header_bg'])
        self.border_style = Border(
            left=Side(style='thin', color=self.colors['border']),
            right=Side(style='thin', color=self.colors['border']),
            top=Side(style='thin', color=self.colors['border']),
            bottom=Side(style='thin', color=self.colors['border'])
        )

    def add_application_report(self, app_name: str, app_data: Dict[str, Any]):
        """Add application data for report generation"""
        self.app_reports.append({
            'name': app_name,
            'data': app_data
        })

    def load_from_markdown(self, md_file: Path):
        """Load application data from markdown report file"""
        # Parse markdown to extract key metrics
        content = md_file.read_text(encoding='utf-8')

        app_data = {
            'name': md_file.stem.replace('_Security_Report', '').replace('_', ' '),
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

        # Extract metrics from markdown using regex-like parsing
        import re

        # Extract metrics from new compliance report format
        # Key Metrics section format:
        # - **Total Vulnerabilities:** 7
        # - **Critical Severity:** 0
        # - **High Severity:** 0
        # - **Medium Severity:** 3
        # - **Low Severity:** 0
        # - **Note Severity:** 4
        # - **Total Libraries:** 15
        # - **Libraries with Vulnerabilities:** 5
        # - **Total Routes:** 12
        # - **Exercised Routes:** 10
        # - **Discovered Routes:** 2

        # Extract Total Vulnerabilities
        match = re.search(r'\*\*Total Vulnerabilities:\*\*\s*(\d+)', content)
        if match:
            app_data['vulnerabilities']['total'] = int(match.group(1))

        # Extract by severity (new format)
        match = re.search(r'\*\*Critical Severity:\*\*\s*(\d+)', content)
        if match:
            app_data['vulnerabilities']['critical'] = int(match.group(1))

        match = re.search(r'\*\*High Severity:\*\*\s*(\d+)', content)
        if match:
            app_data['vulnerabilities']['high'] = int(match.group(1))

        match = re.search(r'\*\*Medium Severity:\*\*\s*(\d+)', content)
        if match:
            app_data['vulnerabilities']['medium'] = int(match.group(1))

        match = re.search(r'\*\*Low Severity:\*\*\s*(\d+)', content)
        if match:
            app_data['vulnerabilities']['low'] = int(match.group(1))

        match = re.search(r'\*\*Note Severity:\*\*\s*(\d+)', content)
        if match:
            app_data['vulnerabilities']['note'] = int(match.group(1))

        # Extract Libraries (new format)
        match = re.search(r'\*\*Total Libraries:\*\*\s*(\d+)', content)
        if match:
            app_data['libraries']['total'] = int(match.group(1))

        match = re.search(r'\*\*Libraries with Vulnerabilities:\*\*\s*(\d+)', content)
        if match:
            app_data['libraries']['vulnerable'] = int(match.group(1))

        match = re.search(r'\*\*Unused Libraries:\*\*\s*(\d+)', content)
        if match:
            app_data['libraries']['unused'] = int(match.group(1))

        # Extract Routes (new format)
        match = re.search(r'\*\*Total Routes:\*\*\s*(\d+)', content)
        if match:
            app_data['routes']['total'] = int(match.group(1))

        match = re.search(r'\*\*Exercised Routes:\*\*\s*(\d+)', content)
        if match:
            app_data['routes']['exercised'] = int(match.group(1))

        match = re.search(r'\*\*Discovered Routes:\*\*\s*(\d+)', content)
        if match:
            app_data['routes']['discovered'] = int(match.group(1))

        # Extract Status
        match = re.search(r'\*\*Status:\*\*\s*([^\n]+)', content)
        if match:
            app_data['status'] = match.group(1).strip()

        # Extract Last Seen
        match = re.search(r'\*\*Last Seen:\*\*\s*([^\n]+)', content)
        if match:
            app_data['last_seen'] = match.group(1).strip()

        # Extract compliance gaps from Compliance Assessment section
        compliance_gaps = {
            'ffiec': 0,
            'nist_csf': 0,
            'owasp': 0,
            'pci_dss': 0,
            'soc2': 0,
            'nist_ai_rmf': False
        }

        # Extract gap counts from compliance tables
        ffiec_match = re.search(r'\*\*FFIEC.*?\*\*\s*\n.*?\*\*Gaps Identified:\*\*\s*(\d+)', content, re.DOTALL)
        if ffiec_match:
            compliance_gaps['ffiec'] = int(ffiec_match.group(1))

        nist_match = re.search(r'\*\*NIST CSF 2\.0.*?\*\*\s*\n.*?\*\*Gaps Identified:\*\*\s*(\d+)', content, re.DOTALL)
        if nist_match:
            compliance_gaps['nist_csf'] = int(nist_match.group(1))

        owasp_match = re.search(r'\*\*OWASP Top 10 2021.*?\*\*\s*\n.*?\*\*Gaps Identified:\*\*\s*(\d+)', content, re.DOTALL)
        if owasp_match:
            compliance_gaps['owasp'] = int(owasp_match.group(1))

        pci_match = re.search(r'\*\*PCI.*?\*\*\s*\n.*?\*\*Gaps Identified:\*\*\s*(\d+)', content, re.DOTALL)
        if pci_match:
            compliance_gaps['pci_dss'] = int(pci_match.group(1))

        soc2_match = re.search(r'\*\*SOC 2.*?\*\*\s*\n.*?\*\*Gaps Identified:\*\*\s*(\d+)', content, re.DOTALL)
        if soc2_match:
            compliance_gaps['soc2'] = int(soc2_match.group(1))

        # Check NIST AI RMF applicability
        ai_rmf_match = re.search(r'NIST AI RMF.*?\*\*Status:\*\*\s*([^\n]+)', content, re.DOTALL)
        if ai_rmf_match:
            status_text = ai_rmf_match.group(1).strip()
            compliance_gaps['nist_ai_rmf'] = "Not Applicable" not in status_text

        app_data['compliance_gaps'] = compliance_gaps

        self.app_reports.append({
            'name': app_data['name'],
            'data': app_data,
            'raw_content': content
        })

    def create_summary_sheet(self):
        """Create summary/rollup sheet"""
        # Remove default sheet if it exists
        if 'Sheet' in self.wb.sheetnames:
            self.wb.remove(self.wb['Sheet'])

        # Create Summary sheet
        ws = self.wb.create_sheet("Summary", 0)

        # Title
        ws['A1'] = "Contrast Security Assessment - Summary Report"
        ws['A1'].font = self.title_font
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
        ws[f'A{row}'].font = self.subtitle_font
        ws.merge_cells(f'A{row}:F{row}')
        row += 1

        # Calculate totals
        total_apps = len(self.app_reports)
        total_vulns = sum(r['data']['vulnerabilities']['total'] for r in self.app_reports)
        total_critical = sum(r['data']['vulnerabilities']['critical'] for r in self.app_reports)
        total_high = sum(r['data']['vulnerabilities']['high'] for r in self.app_reports)
        total_medium = sum(r['data']['vulnerabilities']['medium'] for r in self.app_reports)
        total_libraries = sum(r['data']['libraries']['total'] for r in self.app_reports)
        total_routes = sum(r['data']['routes']['total'] for r in self.app_reports)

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
                ws[f'B{row}'].fill = PatternFill(start_color=self.colors['critical'], end_color=self.colors['critical'], fill_type='solid')
                ws[f'B{row}'].font = Font(size=11, bold=True, color='FFFFFF')
            elif 'High' in label and value > 0:
                ws[f'B{row}'].fill = PatternFill(start_color=self.colors['high'], end_color=self.colors['high'], fill_type='solid')
                ws[f'B{row}'].font = Font(size=11, bold=True, color='FFFFFF')
            row += 1

        row += 2

        # Application Summary Table
        ws[f'A{row}'] = "Application Summary"
        ws[f'A{row}'].font = self.subtitle_font
        ws.merge_cells(f'A{row}:F{row}')
        row += 1

        # Table headers - include compliance gaps
        headers = [
            'Application', 'Status', 'Total Vulns', 'Critical', 'High', 'Medium',
            'Libraries', 'Vuln Libs', 'Routes', 'FFIEC Gaps', 'NIST CSF Gaps',
            'OWASP Gaps', 'PCI DSS Gaps', 'SOC 2 Gaps', 'AI RMF'
        ]
        for col_idx, header in enumerate(headers, 1):
            cell = ws.cell(row=row, column=col_idx, value=header)
            cell.fill = self.header_fill
            cell.font = self.header_font
            cell.alignment = Alignment(horizontal='center', vertical='center')
            cell.border = self.border_style
        ws.row_dimensions[row].height = 25
        row += 1

        # Application data rows
        for app in self.app_reports:
            data = app['data']
            vulns = data['vulnerabilities']
            libs = data['libraries']
            compliance = data.get('compliance_gaps', {})

            col = 1
            ws.cell(row=row, column=col, value=app['name']).border = self.border_style
            col += 1
            ws.cell(row=row, column=col, value=data.get('status', 'Unknown')).border = self.border_style
            col += 1
            ws.cell(row=row, column=col, value=vulns['total']).border = self.border_style
            col += 1
            critical_cell = ws.cell(row=row, column=col, value=vulns['critical'])
            critical_cell.border = self.border_style
            col += 1
            high_cell = ws.cell(row=row, column=col, value=vulns['high'])
            high_cell.border = self.border_style
            col += 1
            ws.cell(row=row, column=col, value=vulns['medium']).border = self.border_style
            col += 1
            ws.cell(row=row, column=col, value=libs['total']).border = self.border_style
            col += 1
            ws.cell(row=row, column=col, value=libs.get('vulnerable', 0)).border = self.border_style
            col += 1
            ws.cell(row=row, column=col, value=data['routes']['total']).border = self.border_style
            col += 1
            ws.cell(row=row, column=col, value=compliance.get('ffiec', 0)).border = self.border_style
            col += 1
            ws.cell(row=row, column=col, value=compliance.get('nist_csf', 0)).border = self.border_style
            col += 1
            ws.cell(row=row, column=col, value=compliance.get('owasp', 0)).border = self.border_style
            col += 1
            ws.cell(row=row, column=col, value=compliance.get('pci_dss', 0)).border = self.border_style
            col += 1
            ws.cell(row=row, column=col, value=compliance.get('soc2', 0)).border = self.border_style
            col += 1
            ai_rmf = "Yes" if compliance.get('nist_ai_rmf', False) else "No"
            ws.cell(row=row, column=col, value=ai_rmf).border = self.border_style

            # Apply alignment to all cells in row
            for c in range(1, col + 1):
                cell = ws.cell(row=row, column=c)
                cell.alignment = Alignment(horizontal='center' if c > 1 else 'left', vertical='center')

            # Color code critical/high vulnerabilities
            if vulns['critical'] > 0:
                critical_cell.fill = PatternFill(start_color=self.colors['critical'], end_color=self.colors['critical'], fill_type='solid')
                critical_cell.font = Font(bold=True, color='FFFFFF')
            if vulns['high'] > 0:
                high_cell.fill = PatternFill(start_color=self.colors['high'], end_color=self.colors['high'], fill_type='solid')
                high_cell.font = Font(bold=True, color='FFFFFF')

            row += 1

        # Adjust column widths
        column_widths = {'A': 25, 'B': 12, 'C': 12, 'D': 10, 'E': 10, 'F': 10, 'G': 12, 'H': 12}
        for col_letter, width in column_widths.items():
            ws.column_dimensions[col_letter].width = width

        # Freeze header row
        ws.freeze_panes = 'A5'

    def create_application_sheet(self, app_report: Dict[str, Any]):
        """Create detailed sheet for an application"""
        app_name = app_report['name']
        data = app_report['data']

        # Create sheet (Excel sheet names limited to 31 chars)
        sheet_name = app_name[:31] if len(app_name) <= 31 else app_name[:28] + "..."
        ws = self.wb.create_sheet(sheet_name)

        # Title
        ws['A1'] = f"Contrast Security Report: {app_name}"
        ws['A1'].font = self.title_font
        ws.merge_cells('A1:F1')
        ws['A1'].alignment = Alignment(horizontal='center', vertical='center')
        ws.row_dimensions[1].height = 30

        row = 3

        # Key Metrics
        ws[f'A{row}'] = "Key Metrics"
        ws[f'A{row}'].font = self.subtitle_font
        ws.merge_cells(f'A{row}:F{row}')
        row += 1

        metrics = [
            ("Total Vulnerabilities", data['vulnerabilities']['total']),
            ("Critical", data['vulnerabilities']['critical']),
            ("High", data['vulnerabilities']['high']),
            ("Medium", data['vulnerabilities']['medium']),
            ("Low", data['vulnerabilities']['low']),
            ("Note", data['vulnerabilities']['note']),
            ("Total Libraries", data['libraries']['total']),
            ("Routes Exercised", data['routes']['exercised']),
            ("Routes Discovered", data['routes']['discovered']),
        ]

        for label, value in metrics:
            ws[f'A{row}'] = label
            ws[f'A{row}'].font = Font(bold=True)
            ws[f'B{row}'] = value
            ws[f'B{row}'].font = Font(size=11)

            # Color code by severity
            if 'Critical' in label and value > 0:
                ws[f'B{row}'].fill = PatternFill(start_color=self.colors['critical'], end_color=self.colors['critical'], fill_type='solid')
                ws[f'B{row}'].font = Font(size=11, bold=True, color='FFFFFF')
            elif 'High' in label and value > 0:
                ws[f'B{row}'].fill = PatternFill(start_color=self.colors['high'], end_color=self.colors['high'], fill_type='solid')
                ws[f'B{row}'].font = Font(size=11, bold=True, color='FFFFFF')
            elif 'Medium' in label and value > 0:
                ws[f'B{row}'].fill = PatternFill(start_color=self.colors['medium'], end_color=self.colors['medium'], fill_type='solid')
                ws[f'B{row}'].font = Font(size=11, bold=True, color='FFFFFF')

            row += 1

        row += 1

        # Vulnerability Breakdown Table
        ws[f'A{row}'] = "Vulnerability Breakdown by Severity"
        ws[f'A{row}'].font = self.subtitle_font
        ws.merge_cells(f'A{row}:C{row}')
        row += 1

        headers = ['Severity', 'Count', 'Percentage']
        for col_idx, header in enumerate(headers, 1):
            cell = ws.cell(row=row, column=col_idx, value=header)
            cell.fill = self.header_fill
            cell.font = self.header_font
            cell.alignment = Alignment(horizontal='center', vertical='center')
            cell.border = self.border_style
        row += 1

        total_vulns = data['vulnerabilities']['total']
        severities = [
            ('Critical', data['vulnerabilities']['critical']),
            ('High', data['vulnerabilities']['high']),
            ('Medium', data['vulnerabilities']['medium']),
            ('Low', data['vulnerabilities']['low']),
            ('Note', data['vulnerabilities']['note'])
        ]

        for severity, count in severities:
            percentage = (count / total_vulns * 100) if total_vulns > 0 else 0

            ws.cell(row=row, column=1, value=severity).border = self.border_style
            ws.cell(row=row, column=2, value=count).border = self.border_style
            ws.cell(row=row, column=3, value=f"{percentage:.1f}%").border = self.border_style

            # Color code severity
            if severity == 'Critical' and count > 0:
                fill_color = self.colors['critical']
                text_color = 'FFFFFF'
            elif severity == 'High' and count > 0:
                fill_color = self.colors['high']
                text_color = 'FFFFFF'
            elif severity == 'Medium' and count > 0:
                fill_color = self.colors['medium']
                text_color = '000000'
            else:
                fill_color = self.colors['note']
                text_color = '000000'

            for col in [1, 2, 3]:
                cell = ws.cell(row=row, column=col)
                if count > 0:
                    cell.fill = PatternFill(start_color=fill_color, end_color=fill_color, fill_type='solid')
                    cell.font = Font(bold=True, color=text_color)
                cell.alignment = Alignment(horizontal='center', vertical='center')

            row += 1

        # Adjust column widths
        ws.column_dimensions['A'].width = 25
        ws.column_dimensions['B'].width = 15
        ws.column_dimensions['C'].width = 15

        # Freeze panes
        ws.freeze_panes = 'A4'

    def generate(self):
        """Generate the complete Excel workbook"""
        # Create summary sheet (will handle removing default sheet)
        self.create_summary_sheet()

        # Create application sheets
        for app_report in self.app_reports:
            self.create_application_sheet(app_report)

        # Set summary as active sheet
        self.wb.active = self.wb['Summary']

        # Save workbook
        self.output_file.parent.mkdir(parents=True, exist_ok=True)
        self.wb.save(self.output_file)

        return str(self.output_file)


def main():
    parser = argparse.ArgumentParser(description="Generate Unified Contrast Security Excel Report")
    parser.add_argument("--reports-dir", default="Shared-Outputs/Contrast-Reports",
                       help="Directory containing markdown reports")
    parser.add_argument("--output", default="Shared-Outputs/Contrast-Reports/Contrast_Security_Unified_Report.xlsx",
                       help="Output Excel file path")

    args = parser.parse_args()

    reports_dir = Path(JARVIS_ROOT) / args.reports_dir
    output_file = Path(JARVIS_ROOT) / args.output

    print("📊 Generating unified Excel report...")
    print(f"   Reports directory: {reports_dir}")
    print(f"   Output file: {output_file}")
    print()

    # Find all markdown reports
    md_files = list(reports_dir.glob("*_Security_Report_*.md"))

    if not md_files:
        print(f"⚠️  No markdown reports found in {reports_dir}")
        return

    print(f"✅ Found {len(md_files)} report(s)")

    # Create generator
    generator = UnifiedContrastExcelGenerator(str(output_file))

    # Load all reports
    for md_file in sorted(md_files):
        print(f"   Loading: {md_file.name}")
        generator.load_from_markdown(md_file)

    # Generate Excel workbook
    print()
    print("📝 Generating Excel workbook...")
    excel_file = generator.generate()

    print()
    print(f"✅ Excel report generated: {excel_file}")
    print("   Summary tab: Overall statistics and application summary")
    print(f"   Application tabs: {len(generator.app_reports)} detailed application reports")
    print()
    print("📋 The workbook includes:")
    print("   - Professional formatting with color-coded severity levels")
    print("   - Summary rollup of all findings")
    print("   - Individual application details")
    print("   - M365-compatible format")


if __name__ == "__main__":
    main()
