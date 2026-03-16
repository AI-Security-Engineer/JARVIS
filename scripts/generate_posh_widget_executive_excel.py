#!/usr/bin/env python3
"""
Generate Posh Development Chat Widget Executive Security Assessment Excel Report
Creates M365-compatible Excel workbook with security findings, compliance gaps, and remediation checklist

Based on code snippet assessment:
<script src="https://js.poshdevelopment.com/widget/entry.js" id="__chat-entry__" deploymentid="9cb522cc-f94f-41eb-acaf-3d994d46e61e"></script>

Created: 2026-01-10
Author: JARVIS
Compliance: NIST CSF 2.0, FFIEC, OWASP Top 10, PCI DSS, SOC 2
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
PROJECTS_DIR = Path(os.environ.get('JARVIS_PROJECTS_DIR', Path.home() / 'Cursor_Projects' / 'Projects'))

def create_posh_widget_executive_excel(output_file: str = None):
    """Create Excel workbook for Posh Development chat widget security review"""

    if output_file is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = PROJECTS_DIR / "Posh-Development-Widget-Security-Review" / "reports" / f"Posh-Widget-Executive-Report-{timestamp}.xlsx"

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

    # Create Pass Requirements sheet
    create_pass_requirements_sheet(wb, header_fill, header_font, pass_fill, critical_fill, border_style)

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
    title_cell = ws.cell(row=row, column=1, value='Posh Development Chat Widget - Executive Security Assessment')
    title_cell.font = Font(bold=True, size=16)
    title_cell.alignment = Alignment(horizontal='center', vertical='center')
    row += 2

    # Key Information
    ws.cell(row=row, column=1, value='Assessment Date:').font = Font(bold=True)
    ws.cell(row=row, column=2, value=datetime.now().strftime('%Y-%m-%d'))
    row += 1

    ws.cell(row=row, column=1, value='Vendor:').font = Font(bold=True)
    ws.cell(row=row, column=2, value='Posh Development (poshdevelopment.com)')
    row += 1

    ws.cell(row=row, column=1, value='Component:').font = Font(bold=True)
    ws.cell(row=row, column=2, value='Chat Widget Integration')
    row += 1

    ws.cell(row=row, column=1, value='Deployment ID:').font = Font(bold=True)
    ws.cell(row=row, column=2, value='9cb522cc-f94f-41eb-acaf-3d994d46e61e')
    row += 1

    ws.cell(row=row, column=1, value='Script URL:').font = Font(bold=True)
    ws.cell(row=row, column=2, value='https://js.poshdevelopment.com/widget/entry.js')
    row += 1

    ws.cell(row=row, column=1, value='SRI Hash:').font = Font(bold=True)
    ws.cell(row=row, column=2, value='[NOT PROVIDED] - Request from vendor')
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
        'Missing Subresource Integrity (SRI) - CRITICAL - Script vulnerable to CDN compromise',
        'No Content Security Policy (CSP) - CRITICAL - Unrestricted access to payment forms and customer data',
        'Third-Party Data Transmission - HIGH - Customer data sent to external domain without documented controls',
        'No Integrity Verification - HIGH - Cannot detect script tampering or supply chain attacks',
        'Unrestricted Execution - HIGH - Full JavaScript access to sensitive page elements'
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
        'NIST CSF 2.0: ❌ FAIL - Multiple control gaps (GV.SC-01, PR.DS-6, PR.PS-04, etc.)',
        'FFIEC Information Security Booklet: ❌ FAIL - Multiple gaps',
        'FFIEC IT Booklet: ❌ FAIL - Third-party risk management incomplete',
        'OWASP Top 10 2021: ❌ FAIL - A03:2021 (Injection), A05:2021 (Security Misconfiguration)',
        'PCI DSS: ❌ FAIL / ⚠️ UNKNOWN - Requires vendor attestation',
        'SOC 2: ❌ FAIL - CC6.1, CC7.2 gaps'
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
            'severity': 'CRITICAL',
            'risk': 'Script can be modified by attackers if CDN is compromised',
            'impact': 'Code injection, data exfiltration, XSS attacks, session hijacking',
            'compliance': 'OWASP A03:2021, NIST PR.DS-6, PCI DSS 6.5.7, FFIEC IT Booklet'
        },
        {
            'num': 2,
            'name': 'No Content Security Policy (CSP)',
            'severity': 'CRITICAL',
            'risk': 'Script executes with unrestricted access to page context',
            'impact': 'Access to payment forms, session tokens, customer PII, DOM manipulation',
            'compliance': 'OWASP A03:2021, PCI DSS 4.2, FFIEC Information Security Booklet, NIST PR.PS-04'
        },
        {
            'num': 3,
            'name': 'Third-Party Data Transmission',
            'severity': 'HIGH',
            'risk': 'Chat data transmitted to external domain without documented controls',
            'impact': 'Customer PII exposure, financial data exposure, regulatory violations',
            'compliance': 'FFIEC, PCI DSS 4.1, SOC 2 CC6.1, GLBA Safeguards Rule'
        },
        {
            'num': 4,
            'name': 'No Integrity Verification',
            'severity': 'HIGH',
            'risk': 'Cannot verify script authenticity or detect tampering',
            'impact': 'Supply chain attacks, man-in-the-middle modifications',
            'compliance': 'NIST PR.DS-6, SOC 2 CC7.2, FFIEC IT Booklet'
        },
        {
            'num': 5,
            'name': 'Unrestricted Script Execution',
            'severity': 'HIGH',
            'risk': 'Script has full JavaScript execution context',
            'impact': 'Payment fraud, account compromise, data theft',
            'compliance': 'PCI DSS 6.5.7, OWASP A03:2021, FFIEC Information Security Booklet'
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
    ws.column_dimensions['F'].width = 50


def create_compliance_gaps_sheet(wb, header_fill, header_font, border_style):
    """Create compliance gaps sheet"""
    ws = wb.create_sheet('Compliance Gaps', 2)

    headers = ['Framework', 'Specific Reference', 'Section/Control', 'Status', 'Key Gaps']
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
        {'framework': 'NIST CSF 2.0 - Govern (GV)', 'reference': 'GV.SC-01: Cybersecurity supply chain risk management', 'section': 'GV.SC-01', 'status': '❌ FAIL', 'details': 'Third-party script integrity control (SRI) not implemented'},
        {'framework': 'NIST CSF 2.0 - Protect (PR)', 'reference': 'PR.DS-1: Data-at-rest protection', 'section': 'PR.DS-1', 'status': '❌ FAIL', 'details': 'No SRI, no integrity checks for third-party scripts'},
        {'framework': 'NIST CSF 2.0 - Protect (PR)', 'reference': 'PR.DS-2: Data-in-transit protection', 'section': 'PR.DS-2', 'status': '⚠️ UNKNOWN', 'details': 'Requires vendor attestation of TLS 1.2+ encryption'},
        {'framework': 'NIST CSF 2.0 - Protect (PR)', 'reference': 'PR.DS-5: Protection against data leaks', 'section': 'PR.DS-5', 'status': '❌ FAIL', 'details': 'No CSP restrictions on data transmission'},
        {'framework': 'NIST CSF 2.0 - Protect (PR)', 'reference': 'PR.DS-6: Integrity checking', 'section': 'PR.DS-6', 'status': '❌ FAIL', 'details': 'No script integrity verification mechanism'},
        {'framework': 'NIST CSF 2.0 - Protect (PR)', 'reference': 'PR.PS-01: Platform security', 'section': 'PR.PS-01', 'status': '❌ FAIL', 'details': 'Third-party platform security assessment needed'},
        {'framework': 'NIST CSF 2.0 - Protect (PR)', 'reference': 'PR.PS-04: Defense-in-depth', 'section': 'PR.PS-04', 'status': '❌ FAIL', 'details': 'CSP not implemented; lacks layered security controls'},
        {'framework': 'FFIEC Information Security Booklet', 'reference': 'Third-party risk management', 'section': 'II.C.20', 'status': '❌ FAIL', 'details': 'No vendor security assessment, no data flow documentation'},
        {'framework': 'FFIEC Information Security Booklet', 'reference': 'Data protection', 'section': 'II.C.13', 'status': '❌ FAIL', 'details': 'No documented encryption, unknown data handling procedures'},
        {'framework': 'FFIEC Information Security Booklet', 'reference': 'Defense-in-depth security architecture', 'section': 'II.C.3, II.C.4', 'status': '❌ FAIL', 'details': 'No CSP, lacks layered defense without compensating controls'},
        {'framework': 'FFIEC IT Booklet', 'reference': 'Technology service provider oversight', 'section': 'II.C.20', 'status': '❌ FAIL', 'details': 'Posh Development security assessment incomplete'},
        {'framework': 'OWASP Top 10 2021', 'reference': 'A03:2021 (Injection)', 'section': 'A03:2021', 'status': '❌ FAIL', 'details': 'No CSP, no SRI protection against code injection'},
        {'framework': 'OWASP Top 10 2021', 'reference': 'A05:2021 (Security Misconfiguration)', 'section': 'A05:2021', 'status': '❌ FAIL', 'details': 'Missing security headers, no script restrictions'},
        {'framework': 'PCI DSS', 'reference': '4.1 (Encrypt transmission)', 'section': '4.1', 'status': '⚠️ UNKNOWN', 'details': 'Requires vendor attestation and verification'},
        {'framework': 'PCI DSS', 'reference': '4.2 (Secure transmission)', 'section': '4.2', 'status': '❌ FAIL', 'details': 'No CSP restrictions on data transmission'},
        {'framework': 'PCI DSS', 'reference': '6.5.7 (XSS prevention)', 'section': '6.5.7', 'status': '❌ FAIL', 'details': 'No SRI, no CSP restrictions'},
        {'framework': 'SOC 2', 'reference': 'CC6.1 (Logical access controls)', 'section': 'CC6.1', 'status': '❌ FAIL', 'details': 'No script execution controls'},
        {'framework': 'SOC 2', 'reference': 'CC7.2 (System monitoring)', 'section': 'CC7.2', 'status': '❌ FAIL', 'details': 'No integrity monitoring, no change detection'}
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
        if 'FAIL' in gap['status']:
            status_cell.fill = PatternFill(start_color='FF6B6B', end_color='FF6B6B', fill_type='solid')
        elif 'UNKNOWN' in gap['status']:
            status_cell.fill = PatternFill(start_color='FFD93D', end_color='FFD93D', fill_type='solid')
        col += 1

        ws.cell(row=row, column=col, value=gap['details']).border = border_style
        row += 1

    # Auto-adjust column widths
    ws.column_dimensions['A'].width = 35
    ws.column_dimensions['B'].width = 50
    ws.column_dimensions['C'].width = 25
    ws.column_dimensions['D'].width = 20
    ws.column_dimensions['E'].width = 70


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

    # Remediation items - focused on what's needed to PASS
    remediations = [
        {
            'priority': 'P1 - Critical',
            'item': 'Implement Subresource Integrity (SRI)',
            'status': '⏳ PENDING',
            'notes': 'PASS REQUIREMENT: Script tag must include integrity="sha256-[HASH]" and crossorigin="anonymous". Action: Request SRI hash from vendor + advance notification process (7+ business days notice before script updates). Evidence: Vendor email with hash, notification process confirmation, updated script tag, browser test results, hash change mitigation process documented'
        },
        {
            'priority': 'P1 - Critical',
            'item': 'Deploy Content Security Policy (CSP)',
            'status': '⏳ PENDING',
            'notes': 'PASS REQUIREMENT: CSP headers must restrict script execution and data transmission. Action: Configure CSP headers (Nginx/Apache). Evidence: CSP config, DevTools screenshot, widget functionality test'
        },
        {
            'priority': 'P1 - Critical',
            'item': 'Complete Vendor Security Assessment',
            'status': '⏳ PENDING',
            'notes': 'PASS REQUIREMENT: SOC 2 Type II, penetration testing report, DPA signed. Action: Request all documentation from vendor. Evidence: SOC 2 report, pen test report, signed DPA, risk assessment'
        },
        {
            'priority': 'P1 - Critical',
            'item': 'Document Data Encryption Standards',
            'status': '⏳ PENDING',
            'notes': 'PASS REQUIREMENT: Vendor documentation confirms TLS 1.2+ encryption. Action: Request encryption documentation and data flow diagram. Evidence: Encryption docs, TLS test results, approval'
        },
        {
            'priority': 'P2 - High',
            'item': 'Implement Script Integrity Monitoring',
            'status': '⏳ PENDING',
            'notes': 'PASS REQUIREMENT: Automated monitoring detects script changes. Action: Deploy WAF or monitoring solution. Evidence: Monitoring implementation, alert config, test results'
        },
        {
            'priority': 'P2 - High',
            'item': 'Create Incident Response Plan',
            'status': '⏳ PENDING',
            'notes': 'PASS REQUIREMENT: Documented procedures for widget compromise. Action: Create IR plan, coordinate with vendor. Evidence: IR plan document, tabletop exercise results, approval'
        }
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


def create_pass_requirements_sheet(wb, header_fill, header_font, pass_fill, critical_fill, border_style):
    """Create pass requirements sheet with clear pass/fail criteria"""
    ws = wb.create_sheet('Pass Requirements', 5)

    headers = ['#', 'Requirement', 'Current Status', 'Required for Pass', 'Priority', 'Evidence Needed']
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

    # Pass requirements data
    requirements = [
        {
            'num': 1,
            'requirement': 'Subresource Integrity (SRI)',
            'current': '❌ Missing',
            'required': 'Script tag includes integrity="sha256-[HASH]" and crossorigin="anonymous" + vendor advance notification process (7+ days notice)',
            'priority': 'P1 - Critical',
            'evidence': 'SRI hash from vendor, advance notification process confirmed, updated script tag, browser test results, hash change mitigation documented'
        },
        {
            'num': 2,
            'requirement': 'Content Security Policy (CSP)',
            'current': '❌ Missing',
            'required': 'CSP headers configured restricting script execution and data transmission',
            'priority': 'P1 - Critical',
            'evidence': 'CSP header configuration, browser DevTools screenshot, widget functionality test'
        },
        {
            'num': 3,
            'requirement': 'Vendor Security Assessment',
            'current': '❌ Incomplete',
            'required': 'SOC 2 Type II, penetration testing report, DPA signed',
            'priority': 'P1 - Critical',
            'evidence': 'SOC 2 report, pen test report, signed DPA, security questionnaire, risk assessment'
        },
        {
            'num': 4,
            'requirement': 'Data Encryption Documentation',
            'current': '⚠️ Unknown',
            'required': 'Vendor documentation confirms TLS 1.2+ encryption in transit and at rest',
            'priority': 'P1 - Critical',
            'evidence': 'Encryption documentation, data flow diagram, TLS test results, approval'
        },
        {
            'num': 5,
            'requirement': 'Integrity Monitoring',
            'current': '❌ Missing',
            'required': 'Automated monitoring detects script changes and integrity violations',
            'priority': 'P2 - High',
            'evidence': 'Monitoring implementation docs, alert configuration, test results, procedures'
        },
        {
            'num': 6,
            'requirement': 'Incident Response Plan',
            'current': '❌ Missing',
            'required': 'Documented incident response procedures for widget compromise scenarios',
            'priority': 'P2 - High',
            'evidence': 'Incident response plan, vendor coordination procedures, tabletop exercise results'
        }
    ]

    for req in requirements:
        col = 1
        ws.cell(row=row, column=col, value=req['num']).border = border_style
        col += 1
        ws.cell(row=row, column=col, value=req['requirement']).border = border_style
        col += 1

        status_cell = ws.cell(row=row, column=col, value=req['current'])
        status_cell.border = border_style
        if '❌' in req['current']:
            status_cell.fill = critical_fill
        elif '⚠️' in req['current']:
            status_cell.fill = PatternFill(start_color='FFD93D', end_color='FFD93D', fill_type='solid')
        col += 1

        ws.cell(row=row, column=col, value=req['required']).border = border_style
        col += 1

        priority_cell = ws.cell(row=row, column=col, value=req['priority'])
        priority_cell.border = border_style
        if 'P1' in req['priority']:
            priority_cell.fill = critical_fill
        col += 1

        ws.cell(row=row, column=col, value=req['evidence']).border = border_style
        row += 1

    row += 1

    # Pass Criteria Summary
    ws.merge_cells(f'A{row}:F{row}')
    summary_cell = ws.cell(row=row, column=1, value='PASS CRITERIA: All P1 - Critical Requirements (1-4) must be completed and verified before deployment')
    summary_cell.font = Font(bold=True, size=12, color='FFFFFF')
    summary_cell.fill = PatternFill(start_color='1F4E78', end_color='1F4E78', fill_type='solid')
    summary_cell.alignment = Alignment(horizontal='center', vertical='center')
    row += 2

    # Current Status
    ws.merge_cells(f'A{row}:F{row}')
    ws.cell(row=row, column=1, value='CURRENT STATUS: ❌ FAIL - 0 of 6 requirements met').font = Font(bold=True, size=11, color='FF0000')
    row += 1

    # Auto-adjust column widths
    ws.column_dimensions['A'].width = 5
    ws.column_dimensions['B'].width = 35
    ws.column_dimensions['C'].width = 20
    ws.column_dimensions['D'].width = 60
    ws.column_dimensions['E'].width = 20
    ws.column_dimensions['F'].width = 50


if __name__ == '__main__':
    output_file = create_posh_widget_executive_excel()
    print(f"✅ Excel report created: {output_file}")
