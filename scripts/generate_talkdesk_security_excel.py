#!/usr/bin/env python3
"""
Generate Talkdesk Chat Widget Security Review Excel Report
Creates M365-compatible Excel workbook with security findings, compliance gaps, and remediation checklist

Created: 2026-01-09
Author: JARVIS
Compliance: NIST CSF 2.0, FFIEC, GLBA
"""

import sys
import os
from pathlib import Path
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

# Add JARVIS root to path
JARVIS_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(JARVIS_ROOT))

# Projects directory is now outside JARVIS root to prevent overwrites during restore
# Uses JARVIS_PROJECTS_DIR environment variable if set, otherwise defaults to ~/Cursor_Projects/Projects
PROJECTS_DIR = Path(os.environ.get('JARVIS_PROJECTS_DIR', Path.home() / 'Cursor_Projects' / 'Projects'))

def create_talkdesk_security_excel(output_file: str = None):
    """Create Excel workbook for Talkdesk chat widget security review"""

    if output_file is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = PROJECTS_DIR / "Talkdesk-Chat-Widget-Security-Review-Rogue-CU-1665" / "reports" / f"Talkdesk-Security-Review-{timestamp}.xlsx"

    # Ensure output directory exists
    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)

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
    title_cell = ws.cell(row=row, column=1, value='Talkdesk Chat Widget Security Review - Rogue CU 1665')
    title_cell.font = Font(bold=True, size=16)
    title_cell.alignment = Alignment(horizontal='center', vertical='center')
    row += 2

    # Key Information
    ws.cell(row=row, column=1, value='Review Date:').font = Font(bold=True)
    ws.cell(row=row, column=2, value='2025-12-12')
    row += 1

    ws.cell(row=row, column=1, value='Institution:').font = Font(bold=True)
    ws.cell(row=row, column=2, value='Rogue CU 1665')
    row += 1

    ws.cell(row=row, column=1, value='Vendor:').font = Font(bold=True)
    ws.cell(row=row, column=2, value='Talkdesk (talkdeskapp.com)')
    row += 1

    ws.cell(row=row, column=1, value='Component:').font = Font(bold=True)
    ws.cell(row=row, column=2, value='Chat Widget Integration')
    row += 1

    ws.cell(row=row, column=1, value='Touchpoint ID:').font = Font(bold=True)
    ws.cell(row=row, column=2, value='02374dcbfe1a435e8706e784227b31ee')
    row += 1

    ws.cell(row=row, column=1, value='Script URL:').font = Font(bold=True)
    ws.cell(row=row, column=2, value='https://talkdeskchatsdk.talkdeskapp.com/v2/talkdeskchatsdk.js')
    row += 1

    ws.cell(row=row, column=1, value='SRI Hash:').font = Font(bold=True)
    ws.cell(row=row, column=2, value='[HASH_FROM_TALKDESK] - Request from vendor')
    row += 2

    # Overall Risk Assessment
    ws.merge_cells(f'A{row}:D{row}')
    risk_cell = ws.cell(row=row, column=1, value='OVERALL RISK ASSESSMENT: MEDIUM (with HIGH risk components) - DO NOT DEPLOY UNTIL REMEDIATED')
    risk_cell.font = Font(bold=True, size=14, color='FF6600')
    risk_cell.fill = PatternFill(start_color='FFF4E6', end_color='FFF4E6', fill_type='solid')
    risk_cell.alignment = Alignment(horizontal='center', vertical='center')
    row += 2

    # Critical Issues Summary
    ws.merge_cells(f'A{row}:D{row}')
    ws.cell(row=row, column=1, value='Critical Security Issues (5)').font = Font(bold=True, size=12)
    row += 1

    issues = [
        'Missing Subresource Integrity (SRI) - HIGH RISK - Script vulnerable to CDN compromise',
        'Input Validation Disabled - MEDIUM RISK - enableValidation: false increases XSS risk',
        'No Content Security Policy (CSP) - MEDIUM RISK - Unrestricted script execution',
        'Attachment Functionality Enabled - MEDIUM RISK - File uploads without controls',
        'Touchpoint ID Exposure - LOW RISK - Informational (acceptable risk)'
    ]

    for issue in issues:
        ws.cell(row=row, column=1, value=f'• {issue}')
        row += 1

    row += 1

    # Compliance Failures Summary
    ws.merge_cells(f'A{row}:D{row}')
    ws.cell(row=row, column=1, value='Compliance Framework Status').font = Font(bold=True, size=12)
    row += 1

    compliance_status = [
        'FFIEC Information Security Booklet: ❌ FAIL - Multiple gaps',
        'FFIEC IT Booklet: ❌ FAIL - Third-party risk management incomplete',
        'NIST CSF 2.0: ❌ FAIL - Multiple control gaps (GV.SC-01, PR.DS-01, PR.DS-08, etc.)',
        'GLBA Safeguards Rule: ⚠️ REVIEW REQUIRED - Data handling assessment needed'
    ]

    for status in compliance_status:
        ws.cell(row=row, column=1, value=f'• {status}')
        row += 1

    # Auto-adjust column widths
    ws.column_dimensions['A'].width = 30
    ws.column_dimensions['B'].width = 70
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
            'severity': 'HIGH',
            'risk': 'Script can be modified by attackers if CDN is compromised',
            'impact': 'Supply chain attacks, MITM attacks, code injection, data exfiltration',
            'compliance': 'FFIEC IT Booklet, NIST CSF 2.0 GV.SC-01, PR.DS-08'
        },
        {
            'num': 2,
            'name': 'Input Validation Disabled',
            'severity': 'MEDIUM',
            'risk': 'enableValidation: false increases XSS vulnerability risk',
            'impact': 'XSS attacks, data injection, data corruption',
            'compliance': 'FFIEC Information Security Booklet, NIST CSF 2.0 PR.AC-01, PR.DS-01'
        },
        {
            'num': 3,
            'name': 'No Content Security Policy (CSP)',
            'severity': 'MEDIUM',
            'risk': 'Unrestricted script execution and data transmission',
            'impact': 'XSS attacks, data exfiltration, reduced defense-in-depth',
            'compliance': 'FFIEC Information Security Booklet, NIST CSF 2.0 PR.AC-03, PR.DS-05'
        },
        {
            'num': 4,
            'name': 'Attachment Functionality Enabled',
            'severity': 'MEDIUM',
            'risk': 'File uploads without documented controls or restrictions',
            'impact': 'Malware distribution, data exfiltration, storage costs',
            'compliance': 'FFIEC Information Security Booklet, NIST CSF 2.0 PR.DS-01, PR.DS-05'
        },
        {
            'num': 5,
            'name': 'Touchpoint ID Exposure',
            'severity': 'LOW',
            'risk': 'Touchpoint ID exposed in client-side code (informational)',
            'impact': 'Reconnaissance (limited impact, standard practice)',
            'compliance': 'NIST CSF 2.0 PR.DS-05 (acceptable risk)'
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
        if vuln['severity'] == 'HIGH':
            severity_cell.fill = critical_fill
        elif vuln['severity'] == 'MEDIUM':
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
    ws.column_dimensions['F'].width = 50


def create_compliance_gaps_sheet(wb, header_fill, header_font, border_style):
    """Create compliance gaps sheet"""
    ws = wb.create_sheet('Compliance Gaps', 2)

    headers = ['Framework', 'Specific Reference', 'Section/Subsection', 'Status', 'Key Gaps']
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

    # Compliance gaps data (corrected mappings)
    gaps = [
        {'framework': 'FFIEC Information Security Booklet', 'reference': 'Third-party risk management', 'section': 'II.C.20', 'status': '❌ GAP', 'details': 'Third-party script integrity control not demonstrated; incomplete vendor assessment'},
        {'framework': 'FFIEC Information Security Booklet', 'reference': 'Secure development practices', 'section': 'II.C.17', 'status': '❌ GAP', 'details': 'Widget validation disabled; confirm server-side controls'},
        {'framework': 'FFIEC Information Security Booklet', 'reference': 'Defense-in-depth security architecture', 'section': 'II.C.3, II.C.4', 'status': '❌ GAP', 'details': 'No Content Security Policy; lacks layered defense without compensating controls'},
        {'framework': 'FFIEC Information Security Booklet', 'reference': 'Customer information protection', 'section': 'II.C.13', 'status': '⚠️ REVIEW', 'details': 'Data transmission assessment needed'},
        {'framework': 'FFIEC Information Security Booklet', 'reference': 'Malware protection', 'section': 'II.C.12', 'status': '⚠️ REVIEW', 'details': 'Attachment controls need validation'},
        {'framework': 'FFIEC Information Security Booklet', 'reference': 'Technology service provider oversight', 'section': 'II.C.20', 'status': '❌ GAP', 'details': 'Talkdesk security assessment incomplete'},
        {'framework': 'FFIEC Information Security Booklet', 'reference': 'Application security controls', 'section': 'II.C.17', 'status': '❌ GAP', 'details': 'Widget validation disabled; confirm server-side controls'},
        {'framework': 'FFIEC Information Security Booklet', 'reference': 'Web application security', 'section': 'II.C.17, II.C.16', 'status': '❌ GAP', 'details': 'CSP not implemented; lacks defense-in-depth'},
        {'framework': 'NIST CSF 2.0 - Govern (GV)', 'reference': 'GV.SC-01: Cybersecurity supply chain risk management', 'section': 'GV.SC-01', 'status': '❌ PARTIAL', 'details': 'Third-party script integrity control (SRI) not implemented'},
        {'framework': 'NIST CSF 2.0 - Govern (GV)', 'reference': 'GV.RM-01: Cybersecurity risk management', 'section': 'GV.RM-01', 'status': '✅ MET', 'details': 'Risk identified and documented'},
        {'framework': 'NIST CSF 2.0 - Protect (PR)', 'reference': 'PR.DS-08: Data integrity protection', 'section': 'PR.DS-08', 'status': '❌ PARTIAL', 'details': 'SRI not implemented for third-party scripts'},
        {'framework': 'NIST CSF 2.0 - Protect (PR)', 'reference': 'PR.DS-02: Data-in-transit protection', 'section': 'PR.DS-02', 'status': '⚠️ REVIEW', 'details': 'Verify Talkdesk encryption standards (TLS 1.2+)'},
        {'framework': 'NIST CSF 2.0 - Protect (PR)', 'reference': 'PR.DS-05: Protection against data leaks', 'section': 'PR.DS-05', 'status': '⚠️ REVIEW', 'details': 'Attachment controls need validation'},
        {'framework': 'NIST CSF 2.0 - Protect (PR)', 'reference': 'PR.PS-01: Platform security', 'section': 'PR.PS-01', 'status': '❌ PARTIAL', 'details': 'Third-party platform security assessment needed'},
        {'framework': 'NIST CSF 2.0 - Protect (PR)', 'reference': 'PR.PS-03: Secure development practices', 'section': 'PR.PS-03', 'status': '❌ PARTIAL', 'details': 'Widget validation disabled; confirm secure coding practices'},
        {'framework': 'NIST CSF 2.0 - Protect (PR)', 'reference': 'PR.PS-04: Defense-in-depth', 'section': 'PR.PS-04', 'status': '❌ PARTIAL', 'details': 'CSP not implemented; lacks layered security controls'},
        {'framework': 'NIST CSF 2.0 - Detect (DE)', 'reference': 'DE.CM-01: Network monitoring', 'section': 'DE.CM-01', 'status': '⚠️ RECOMMENDED', 'details': 'Monitor chat widget for anomalies'},
        {'framework': 'NIST CSF 2.0 - Respond (RS)', 'reference': 'RS.MA-01: Incident response', 'section': 'RS.MA-01', 'status': '⚠️ REVIEW', 'details': 'Incident response plan needed'},
        {'framework': 'GLBA Safeguards Rule', 'reference': 'Customer information safeguards', 'section': '16 CFR 314.4', 'status': '⚠️ REVIEW', 'details': 'Data transmission assessment needed'},
        {'framework': 'GLBA Safeguards Rule', 'reference': 'Service provider oversight', 'section': '16 CFR 314.4(d)', 'status': '⚠️ REVIEW', 'details': 'Talkdesk security review needed'}
    ]

    for gap in gaps:
        col = 1
        ws.cell(row=row, column=col, value=gap['framework']).border = border_style
        col += 1
        ws.cell(row=row, column=col, value=gap['reference']).border = border_style
        col += 1
        ws.cell(row=row, column=col, value=gap['section']).border = border_style
        col += 1

        status_cell = ws.cell(row=row, column=col, value=gap['status'])
        status_cell.border = border_style
        if 'FAIL' in gap['status'] or 'GAP' in gap['status']:
            status_cell.fill = PatternFill(start_color='FF6B6B', end_color='FF6B6B', fill_type='solid')
        elif 'PARTIAL' in gap['status']:
            status_cell.fill = PatternFill(start_color='FFD93D', end_color='FFD93D', fill_type='solid')
        elif 'REVIEW' in gap['status'] or 'RECOMMENDED' in gap['status']:
            status_cell.fill = PatternFill(start_color='FFA500', end_color='FFA500', fill_type='solid')
        elif 'MET' in gap['status']:
            status_cell.fill = PatternFill(start_color='6BCF7F', end_color='6BCF7F', fill_type='solid')
        col += 1

        ws.cell(row=row, column=col, value=gap['details']).border = border_style
        row += 1

    # Auto-adjust column widths
    ws.column_dimensions['A'].width = 35
    ws.column_dimensions['B'].width = 50
    ws.column_dimensions['C'].width = 25
    ws.column_dimensions['D'].width = 20
    ws.column_dimensions['E'].width = 70
    ws.column_dimensions['D'].width = 50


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
        {'priority': 'P1 - Critical', 'item': 'Implement Subresource Integrity (SRI) - Request hash from Talkdesk support', 'status': '⏳ PENDING', 'notes': 'Contact Talkdesk support to obtain SRI hash for talkdeskchatsdk.js'},
        {'priority': 'P1 - Critical', 'item': 'Enable Input Validation - Change enableValidation: false to true', 'status': '⏳ PENDING', 'notes': 'Update configuration object in script'},
        {'priority': 'P1 - Critical', 'item': 'Deploy Content Security Policy (CSP) - Configure server headers for Talkdesk domains', 'status': '⏳ PENDING', 'notes': 'Configure Nginx/Apache with CSP headers'},
        {'priority': 'P2 - High', 'item': 'Review Attachment Functionality - Disable or implement file type/size restrictions', 'status': '⏳ PENDING', 'notes': 'Business decision required - determine if attachments needed'},
        {'priority': 'P2 - High', 'item': 'Complete Talkdesk Security Assessment - Request SOC 2, penetration testing, DPA', 'status': '⏳ PENDING', 'notes': 'Vendor communication template needed'},
        {'priority': 'P2 - High', 'item': 'Verify Data Encryption Standards - Confirm TLS 1.2+ and encryption at rest', 'status': '⏳ PENDING', 'notes': 'Awaiting vendor documentation'},
        {'priority': 'P3 - Recommended', 'item': 'Implement monitoring for chat widget anomalies', 'status': '⏳ PENDING', 'notes': 'Requires infrastructure setup'},
        {'priority': 'P3 - Recommended', 'item': 'Document incident response procedures for Talkdesk integration', 'status': '⏳ PENDING', 'notes': 'Create incident response playbook'},
        {'priority': 'P3 - Recommended', 'item': 'Complete privacy impact assessment', 'status': '⏳ PENDING', 'notes': 'Assess data collection and transmission'}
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
    ws.column_dimensions['B'].width = 70
    ws.column_dimensions['C'].width = 20
    ws.column_dimensions['D'].width = 60


def create_risk_assessment_sheet(wb, header_fill, header_font, critical_fill, high_fill, medium_fill, border_style):
    """Create risk assessment matrix sheet"""
    ws = wb.create_sheet('Risk Assessment', 4)

    headers = ['Control', 'Current Status', 'Required Status', 'Risk Level']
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
        {'control': 'Subresource Integrity', 'current': '❌ Missing', 'required': '✅ Required', 'level': 'HIGH'},
        {'control': 'Input Validation', 'current': '❌ Disabled', 'required': '✅ Enabled', 'level': 'MEDIUM'},
        {'control': 'Content Security Policy', 'current': '❌ Not Configured', 'required': '✅ Required', 'level': 'MEDIUM'},
        {'control': 'Attachment Controls', 'current': '⚠️ Unrestricted', 'required': '✅ Restricted/Disabled', 'level': 'MEDIUM'},
        {'control': 'Vendor Assessment', 'current': '❌ Incomplete', 'required': '✅ Required', 'level': 'MEDIUM'},
        {'control': 'Overall Risk', 'current': 'MEDIUM (with HIGH components)', 'required': 'LOW', 'level': 'MEDIUM'}
    ]

    for risk in risks:
        col = 1
        ws.cell(row=row, column=col, value=risk['control']).border = border_style
        col += 1
        ws.cell(row=row, column=col, value=risk['current']).border = border_style
        col += 1
        ws.cell(row=row, column=col, value=risk['required']).border = border_style
        col += 1

        level_cell = ws.cell(row=row, column=col, value=risk['level'])
        level_cell.border = border_style
        if risk['level'] == 'HIGH':
            level_cell.fill = critical_fill
        elif risk['level'] == 'MEDIUM':
            level_cell.fill = high_fill
        else:
            level_cell.fill = medium_fill
        row += 1

    # Auto-adjust column widths
    ws.column_dimensions['A'].width = 30
    ws.column_dimensions['B'].width = 25
    ws.column_dimensions['C'].width = 25
    ws.column_dimensions['D'].width = 15


if __name__ == '__main__':
    output_file = create_talkdesk_security_excel()
    print(f"✅ Excel report created: {output_file}")
