#!/usr/bin/env python3
"""
Generate Posh Technologies Security Review Excel Report
Creates M365-compatible Excel workbook with security findings, compliance gaps, and remediation checklist

Created: 2026-01-08
Author: JARVIS
Compliance: NIST CSF 2.0, FFIEC, OWASP Top 10, PCI DSS, SOC 2
"""

import sys
from pathlib import Path
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

# Add JARVIS root to path
JARVIS_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(JARVIS_ROOT))

def create_posh_security_excel(output_file: str = None):
    """Create Excel workbook for Posh Technologies security review"""

    if output_file is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        project_dir = Path.home() / "Cursor_Projects" / "Projects" / "FIID-3323-Posh-Technologies-Security-Review" / "reports"
        project_dir.mkdir(parents=True, exist_ok=True)
        output_file = str(project_dir / f"FIID-3323-Posh-Security-Review-{timestamp}.xlsx")

    wb = Workbook()

    # Remove default sheet
    if 'Sheet' in wb.sheetnames:
        wb.remove(wb['Sheet'])

    # Style definitions
    header_fill = PatternFill(start_color='1F4E78', end_color='1F4E78', fill_type='solid')
    header_font = Font(bold=True, color='FFFFFF', size=11)
    critical_fill = PatternFill(start_color='FF6B6B', end_color='FF6B6B', fill_type='solid')
    high_fill = PatternFill(start_color='FFD93D', end_color='FFD93D', fill_type='solid')
    medium_fill = PatternFill(start_color='FFA500', end_color='FFA500', fill_type='solid')
    pass_fill = PatternFill(start_color='6BCF7F', end_color='6BCF7F', fill_type='solid')
    border_style = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )

    # Create Summary sheet
    create_summary_sheet(wb, header_fill, header_font, border_style)

    # Create Critical Vulnerabilities sheet
    create_vulnerabilities_sheet(wb, header_fill, header_font, critical_fill, high_fill, medium_fill, border_style)

    # Create Compliance Gaps sheet
    create_compliance_gaps_sheet(wb, header_fill, header_font, border_style)

    # Create Remediation Checklist sheet
    create_remediation_checklist_sheet(wb, header_fill, header_font, pass_fill, border_style)

    # Create Risk Assessment sheet
    create_risk_assessment_sheet(wb, header_fill, header_font, critical_fill, high_fill, medium_fill, border_style)

    # Set Summary as active sheet
    wb.active = wb['Summary']

    # Save workbook
    wb.save(output_file)
    print(f"✅ Excel report generated: {output_file}")
    return output_file


def create_summary_sheet(wb, header_fill, header_font, border_style):
    """Create summary sheet with key information"""
    ws = wb.create_sheet('Summary', 0)

    row = 1

    # Title
    ws.merge_cells(f'A{row}:D{row}')
    title_cell = ws.cell(row=row, column=1, value='Posh Technologies Security Review - FIID 3323')
    title_cell.font = Font(bold=True, size=16)
    title_cell.alignment = Alignment(horizontal='center', vertical='center')
    row += 2

    # Key Information
    ws.cell(row=row, column=1, value='Review Date:').font = Font(bold=True)
    ws.cell(row=row, column=2, value='2026-01-08')
    row += 1

    ws.cell(row=row, column=1, value='Vendor:').font = Font(bold=True)
    ws.cell(row=row, column=2, value='Posh Technologies (posh.ai)')
    row += 1

    ws.cell(row=row, column=1, value='Integration Target:').font = Font(bold=True)
    ws.cell(row=row, column=2, value='Online Banking Platform (Aspect)')
    row += 1

    ws.cell(row=row, column=1, value='Deployment ID:').font = Font(bold=True)
    ws.cell(row=row, column=2, value='9cb522cc-f94f-41eb-acaf-3d994d46e61e')
    row += 1

    ws.cell(row=row, column=1, value='Script URL:').font = Font(bold=True)
    ws.cell(row=row, column=2, value='https://js.poshdevelopment.com/widget/entry.js')
    row += 1

    ws.cell(row=row, column=1, value='SRI Hash:').font = Font(bold=True)
    ws.cell(row=row, column=2, value='sha256-muWw19fyPkAQJdb1y3urLLRpl+iIyThZJmDZrQU4xjA=')
    row += 2

    # Overall Risk Assessment
    ws.merge_cells(f'A{row}:D{row}')
    risk_cell = ws.cell(row=row, column=1, value='OVERALL RISK ASSESSMENT: HIGH - DEPLOYMENT NOT RECOMMENDED')
    risk_cell.font = Font(bold=True, size=14, color='FF0000')
    risk_cell.fill = PatternFill(start_color='FFE6E6', end_color='FFE6E6', fill_type='solid')
    risk_cell.alignment = Alignment(horizontal='center', vertical='center')
    row += 2

    # Critical Issues Summary
    ws.merge_cells(f'A{row}:D{row}')
    ws.cell(row=row, column=1, value='Critical Security Issues (5)').font = Font(bold=True, size=12)
    row += 1

    issues = [
        'Missing Subresource Integrity (SRI) - Script vulnerable to CDN compromise',
        'No Content Security Policy - Unrestricted access to payment forms and customer data',
        'Third-Party Data Transmission - Customer data sent to external domain without documented controls',
        'No Integrity Verification - Cannot detect script tampering or supply chain attacks',
        'Unrestricted Execution - Full JavaScript access to sensitive page elements'
    ]

    for issue in issues:
        ws.cell(row=row, column=1, value=f'• {issue}')
        row += 1

    row += 1

    # Compliance Failures Summary
    ws.merge_cells(f'A{row}:D{row}')
    ws.cell(row=row, column=1, value='Compliance Framework Failures').font = Font(bold=True, size=12)
    row += 1

    compliance_failures = [
        'FFIEC: ❌ FAIL',
        'NIST CSF 2.0: ❌ FAIL',
        'OWASP Top 10: ❌ FAIL',
        'PCI DSS: ❌ FAIL / ⚠️ UNKNOWN',
        'SOC 2: ❌ FAIL'
    ]

    for failure in compliance_failures:
        ws.cell(row=row, column=1, value=f'• {failure}')
        row += 1

    # Auto-adjust column widths
    ws.column_dimensions['A'].width = 30
    ws.column_dimensions['B'].width = 60
    ws.column_dimensions['C'].width = 20
    ws.column_dimensions['D'].width = 20


def create_vulnerabilities_sheet(wb, header_fill, header_font, critical_fill, high_fill, medium_fill, border_style):
    """Create critical vulnerabilities sheet"""
    ws = wb.create_sheet('Critical Vulnerabilities', 1)

    headers = ['#', 'Vulnerability', 'Severity', 'Risk', 'Impact', 'Compliance Violations']
    row = 1

    # Headers
    for col_idx, header in enumerate(headers, 1):
        cell = ws.cell(row=row, column=col_idx, value=header)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center', vertical='center')
        cell.border = border_style
    ws.row_dimensions[row].height = 25
    row += 1

    # Vulnerability data
    vulnerabilities = [
        {
            'num': 1,
            'name': 'Missing Subresource Integrity (SRI)',
            'severity': 'CRITICAL',
            'risk': 'Script can be modified by attackers if CDN is compromised',
            'impact': 'Code injection, data exfiltration, XSS attacks, session hijacking',
            'compliance': 'OWASP A03:2021, NIST PR.DS-6, PCI DSS 6.5.7'
        },
        {
            'num': 2,
            'name': 'No Content Security Policy (CSP)',
            'severity': 'CRITICAL',
            'risk': 'Script executes with unrestricted access to page context',
            'impact': 'Access to payment forms, session tokens, customer PII',
            'compliance': 'OWASP A03:2021, PCI DSS 4.2, FFIEC'
        },
        {
            'num': 3,
            'name': 'Third-Party Data Transmission',
            'severity': 'HIGH',
            'risk': 'Chat data transmitted to external domain without documented controls',
            'impact': 'Customer PII exposure, financial data exposure, regulatory violations',
            'compliance': 'FFIEC, PCI DSS 4.1, SOC 2, GLBA'
        },
        {
            'num': 4,
            'name': 'No Integrity Verification',
            'severity': 'HIGH',
            'risk': 'Cannot verify script authenticity or detect tampering',
            'impact': 'Supply chain attacks, man-in-the-middle modifications',
            'compliance': 'NIST PR.DS-6, SOC 2 CC7.2'
        },
        {
            'num': 5,
            'name': 'Unrestricted Script Execution',
            'severity': 'HIGH',
            'risk': 'Script has full JavaScript execution context',
            'impact': 'Payment fraud, account compromise, data theft',
            'compliance': 'PCI DSS 6.5.7, OWASP A03:2021, FFIEC'
        }
    ]

    for vuln in vulnerabilities:
        col = 1
        ws.cell(row=row, column=col, value=vuln['num']).border = border_style
        col += 1
        ws.cell(row=row, column=col, value=vuln['name']).border = border_style
        col += 1

        severity_cell = ws.cell(row=row, column=col, value=vuln['severity'])
        severity_cell.border = border_style
        if vuln['severity'] == 'CRITICAL':
            severity_cell.fill = critical_fill
        elif vuln['severity'] == 'HIGH':
            severity_cell.fill = high_fill
        else:
            severity_cell.fill = medium_fill
        col += 1

        ws.cell(row=row, column=col, value=vuln['risk']).border = border_style
        col += 1
        ws.cell(row=row, column=col, value=vuln['impact']).border = border_style
        col += 1
        ws.cell(row=row, column=col, value=vuln['compliance']).border = border_style
        row += 1

    # Auto-adjust column widths
    ws.column_dimensions['A'].width = 5
    ws.column_dimensions['B'].width = 40
    ws.column_dimensions['C'].width = 15
    ws.column_dimensions['D'].width = 50
    ws.column_dimensions['E'].width = 50
    ws.column_dimensions['F'].width = 40


def create_compliance_gaps_sheet(wb, header_fill, header_font, border_style):
    """Create compliance gaps sheet"""
    ws = wb.create_sheet('Compliance Gaps', 2)

    headers = ['Framework', 'Requirement', 'Status', 'Gap Details']
    row = 1

    # Headers
    for col_idx, header in enumerate(headers, 1):
        cell = ws.cell(row=row, column=col_idx, value=header)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center', vertical='center')
        cell.border = border_style
    ws.row_dimensions[row].height = 25
    row += 1

    # Compliance gaps data
    gaps = [
        {'framework': 'FFIEC', 'requirement': 'Third-party risk management', 'status': '❌ FAIL', 'details': 'No vendor security assessment, no data flow documentation, no risk assessment'},
        {'framework': 'FFIEC', 'requirement': 'Data protection', 'status': '❌ FAIL', 'details': 'No documented encryption, unknown data handling procedures'},
        {'framework': 'NIST CSF 2.0', 'requirement': 'PR.DS-1 (Data-at-rest protection)', 'status': '❌ FAIL', 'details': 'No SRI, no integrity checks'},
        {'framework': 'NIST CSF 2.0', 'requirement': 'PR.DS-6 (Integrity checking)', 'status': '❌ FAIL', 'details': 'No script integrity verification mechanism'},
        {'framework': 'OWASP Top 10', 'requirement': 'A03:2021 (Injection)', 'status': '❌ FAIL', 'details': 'No CSP, no SRI protection'},
        {'framework': 'OWASP Top 10', 'requirement': 'A05:2021 (Security Misconfiguration)', 'status': '❌ FAIL', 'details': 'Missing security headers, no script restrictions'},
        {'framework': 'PCI DSS', 'requirement': '4.1 (Encrypt transmission)', 'status': '⚠️ UNKNOWN', 'details': 'Requires vendor attestation and verification'},
        {'framework': 'PCI DSS', 'requirement': '6.5.7 (XSS prevention)', 'status': '❌ FAIL', 'details': 'No SRI, no CSP restrictions'},
        {'framework': 'SOC 2', 'requirement': 'CC6.1 (Logical access controls)', 'status': '❌ FAIL', 'details': 'No script execution controls'},
        {'framework': 'SOC 2', 'requirement': 'CC7.2 (System monitoring)', 'status': '❌ FAIL', 'details': 'No integrity monitoring, no change detection'}
    ]

    for gap in gaps:
        col = 1
        ws.cell(row=row, column=col, value=gap['framework']).border = border_style
        col += 1
        ws.cell(row=row, column=col, value=gap['requirement']).border = border_style
        col += 1

        status_cell = ws.cell(row=row, column=col, value=gap['status'])
        status_cell.border = border_style
        if 'FAIL' in gap['status']:
            status_cell.fill = PatternFill(start_color='FF6B6B', end_color='FF6B6B', fill_type='solid')
        elif 'UNKNOWN' in gap['status']:
            status_cell.fill = PatternFill(start_color='FFD93D', end_color='FFD93D', fill_type='solid')
        col += 1

        ws.cell(row=row, column=col, value=gap['details']).border = border_style
        row += 1

    # Auto-adjust column widths
    ws.column_dimensions['A'].width = 20
    ws.column_dimensions['B'].width = 40
    ws.column_dimensions['C'].width = 15
    ws.column_dimensions['D'].width = 70


def create_remediation_checklist_sheet(wb, header_fill, header_font, pass_fill, border_style):
    """Create remediation checklist sheet"""
    ws = wb.create_sheet('Remediation Checklist', 3)

    headers = ['Priority', 'Remediation', 'Status', 'Notes']
    row = 1

    # Headers
    for col_idx, header in enumerate(headers, 1):
        cell = ws.cell(row=row, column=col_idx, value=header)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center', vertical='center')
        cell.border = border_style
    ws.row_dimensions[row].height = 25
    row += 1

    # Remediation items
    remediations = [
        {'priority': 'P1 - Critical', 'item': 'Implement Subresource Integrity (SRI) - Request hash from vendor', 'status': '✅ COMPLETE', 'notes': 'SRI hash received: sha256-muWw19fyPkAQJdb1y3urLLRpl+iIyThZJmDZrQU4xjA='},
        {'priority': 'P1 - Critical', 'item': 'Deploy Content Security Policy (CSP) - Restrict script access', 'status': '⏳ PENDING', 'notes': 'Requires vendor confirmation of CSP compatibility'},
        {'priority': 'P1 - Critical', 'item': 'Complete Vendor Security Assessment - SOC 2, penetration testing, DPA', 'status': '⏳ PENDING', 'notes': 'Vendor communication template sent'},
        {'priority': 'P2 - High', 'item': 'Document data flow and encryption verification', 'status': '⏳ PENDING', 'notes': 'Awaiting vendor documentation'},
        {'priority': 'P2 - High', 'item': 'Implement iframe sandboxing for widget isolation', 'status': '⏳ PENDING', 'notes': 'Requires vendor testing'},
        {'priority': 'P2 - High', 'item': 'Deploy script integrity monitoring', 'status': '⏳ PENDING', 'notes': 'Requires infrastructure setup'}
    ]

    for rem in remediations:
        col = 1
        ws.cell(row=row, column=col, value=rem['priority']).border = border_style
        col += 1
        ws.cell(row=row, column=col, value=rem['item']).border = border_style
        col += 1

        status_cell = ws.cell(row=row, column=col, value=rem['status'])
        status_cell.border = border_style
        if 'COMPLETE' in rem['status']:
            status_cell.fill = pass_fill
        col += 1

        ws.cell(row=row, column=col, value=rem['notes']).border = border_style
        row += 1

    # Auto-adjust column widths
    ws.column_dimensions['A'].width = 20
    ws.column_dimensions['B'].width = 60
    ws.column_dimensions['C'].width = 20
    ws.column_dimensions['D'].width = 50


def create_risk_assessment_sheet(wb, header_fill, header_font, critical_fill, high_fill, medium_fill, border_style):
    """Create risk assessment matrix sheet"""
    ws = wb.create_sheet('Risk Assessment', 4)

    headers = ['Category', 'Risk Level', 'Justification']
    row = 1

    # Headers
    for col_idx, header in enumerate(headers, 1):
        cell = ws.cell(row=row, column=col_idx, value=header)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center', vertical='center')
        cell.border = border_style
    ws.row_dimensions[row].height = 25
    row += 1

    # Risk assessment data
    risks = [
        {'category': 'Data Exposure', 'level': 'HIGH', 'justification': 'Third-party script has unrestricted access to page context, including payment forms'},
        {'category': 'Code Integrity', 'level': 'HIGH', 'justification': 'No SRI or integrity verification - vulnerable to supply chain attacks'},
        {'category': 'Compliance', 'level': 'HIGH', 'justification': 'Multiple framework violations (FFIEC, NIST, OWASP, PCI DSS, SOC 2)'},
        {'category': 'Vendor Risk', 'level': 'MEDIUM-HIGH', 'justification': 'Unknown security posture - requires comprehensive assessment'},
        {'category': 'Overall Risk', 'level': 'HIGH', 'justification': 'Multiple critical vulnerabilities, compliance failures, unknown vendor security'}
    ]

    for risk in risks:
        col = 1
        ws.cell(row=row, column=col, value=risk['category']).border = border_style
        col += 1

        level_cell = ws.cell(row=row, column=col, value=risk['level'])
        level_cell.border = border_style
        if risk['level'] == 'HIGH':
            level_cell.fill = critical_fill
        elif risk['level'] == 'MEDIUM-HIGH':
            level_cell.fill = high_fill
        else:
            level_cell.fill = medium_fill
        col += 1

        ws.cell(row=row, column=col, value=risk['justification']).border = border_style
        row += 1

    # Auto-adjust column widths
    ws.column_dimensions['A'].width = 20
    ws.column_dimensions['B'].width = 15
    ws.column_dimensions['C'].width = 80


if __name__ == '__main__':
    output_file = create_posh_security_excel()
    print(f"✅ Excel report created: {output_file}")
