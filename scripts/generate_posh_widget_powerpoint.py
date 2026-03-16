#!/usr/bin/env python3
"""
Generate Posh Development Chat Widget Executive PowerPoint Presentation
Creates M365-compatible PowerPoint presentation for executive review

Created: 2026-01-10
Author: JARVIS
Compliance: NIST CSF 2.0, FFIEC, OWASP Top 10, PCI DSS
"""

import sys
import os
from pathlib import Path
from datetime import datetime

try:
    from pptx import Presentation
    from pptx.util import Inches, Pt
    from pptx.dml.color import RGBColor
    from pptx.enum.text import PP_ALIGN
    PPTX_AVAILABLE = True
except ImportError:
    print("❌ Error: python-pptx not installed. Install with: pip install python-pptx")
    sys.exit(1)

# Add JARVIS root to path
JARVIS_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(JARVIS_ROOT))

# Projects directory
PROJECTS_DIR = Path(os.environ.get('JARVIS_PROJECTS_DIR', Path.home() / 'Cursor_Projects' / 'Projects'))

def create_posh_widget_powerpoint(output_file: str = None):
    """Create PowerPoint presentation for Posh Development widget security assessment"""

    if output_file is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = PROJECTS_DIR / "Posh-Development-Widget-Security-Review" / "reports" / f"Posh-Widget-Executive-Presentation-{timestamp}.pptx"

    # Ensure output directory exists
    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)

    # Color scheme (matching Excel report)
    header_color = RGBColor(31, 78, 120)  # 1F4E78
    critical_color = RGBColor(255, 107, 107)  # FF6B6B
    RGBColor(255, 217, 61)  # FFD93D
    pass_color = RGBColor(107, 207, 127)  # 6BCF7F
    text_color = RGBColor(0, 0, 0)
    RGBColor(100, 100, 100)

    # Slide 1: Title Slide
    create_title_slide(prs, header_color, text_color)

    # Slide 2: Executive Summary
    create_executive_summary_slide(prs, header_color, critical_color, text_color)

    # Slide 3: Current Status
    create_current_status_slide(prs, header_color, critical_color, text_color)

    # Slide 4: Critical Requirements
    create_critical_requirements_slide(prs, header_color, critical_color, text_color)

    # Slide 5: Pass Requirements Overview
    create_pass_requirements_slide(prs, header_color, pass_color, critical_color, text_color)

    # Slide 6: Compliance Status
    create_compliance_status_slide(prs, header_color, critical_color, text_color)

    # Slide 7: Next Steps
    create_next_steps_slide(prs, header_color, text_color)

    # Save presentation
    prs.save(output_file)
    print(f"✅ PowerPoint presentation generated: {output_file}")
    return output_file


def create_title_slide(prs, header_color, text_color):
    """Create title slide"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # Blank layout

    # Title
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(1.5), Inches(9), Inches(1.2))
    title_frame = title_box.text_frame
    title_frame.text = "Posh Development Chat Widget"
    title_para = title_frame.paragraphs[0]
    title_para.font.size = Pt(44)
    title_para.font.bold = True
    title_para.font.color.rgb = header_color
    title_para.alignment = PP_ALIGN.CENTER

    # Subtitle
    subtitle_box = slide.shapes.add_textbox(Inches(0.5), Inches(2.8), Inches(9), Inches(0.8))
    subtitle_frame = subtitle_box.text_frame
    subtitle_frame.text = "Executive Security Assessment"
    subtitle_para = subtitle_frame.paragraphs[0]
    subtitle_para.font.size = Pt(32)
    subtitle_para.font.bold = True
    subtitle_para.font.color.rgb = text_color
    subtitle_para.alignment = PP_ALIGN.CENTER

    # Date
    date_box = slide.shapes.add_textbox(Inches(0.5), Inches(4), Inches(9), Inches(0.5))
    date_frame = date_box.text_frame
    date_frame.text = f"Assessment Date: {datetime.now().strftime('%B %d, %Y')}"
    date_para = date_frame.paragraphs[0]
    date_para.font.size = Pt(18)
    date_para.font.color.rgb = RGBColor(100, 100, 100)
    date_para.alignment = PP_ALIGN.CENTER

    # Footer
    footer_box = slide.shapes.add_textbox(Inches(0.5), Inches(6.5), Inches(9), Inches(0.5))
    footer_frame = footer_box.text_frame
    footer_frame.text = "NIST CSF 2.0 | FFIEC | OWASP Top 10 | PCI DSS"
    footer_para = footer_frame.paragraphs[0]
    footer_para.font.size = Pt(14)
    footer_para.font.color.rgb = RGBColor(100, 100, 100)
    footer_para.alignment = PP_ALIGN.CENTER


def create_executive_summary_slide(prs, header_color, critical_color, text_color):
    """Create executive summary slide"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])

    # Title
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(9), Inches(0.6))
    title_frame = title_box.text_frame
    title_frame.text = "Executive Summary"
    title_para = title_frame.paragraphs[0]
    title_para.font.size = Pt(36)
    title_para.font.bold = True
    title_para.font.color.rgb = header_color

    # Risk Assessment Box
    risk_box = slide.shapes.add_textbox(Inches(0.5), Inches(1.2), Inches(9), Inches(1))
    risk_frame = risk_box.text_frame
    risk_frame.text = "OVERALL RISK ASSESSMENT: HIGH - DEPLOYMENT NOT RECOMMENDED"
    risk_para = risk_frame.paragraphs[0]
    risk_para.font.size = Pt(24)
    risk_para.font.bold = True
    risk_para.font.color.rgb = critical_color
    risk_para.alignment = PP_ALIGN.CENTER

    # Key Findings
    findings_box = slide.shapes.add_textbox(Inches(0.5), Inches(2.5), Inches(9), Inches(2))
    findings_frame = findings_box.text_frame
    findings_frame.text = "Key Findings:"
    findings_para = findings_frame.paragraphs[0]
    findings_para.font.size = Pt(20)
    findings_para.font.bold = True
    findings_para.font.color.rgb = text_color

    findings_text = "• 5 Critical Security Vulnerabilities Identified\n"
    findings_text += "• 0 of 6 Pass Requirements Met\n"
    findings_text += "• Multiple Compliance Framework Violations\n"
    findings_text += "• Vendor Security Assessment Incomplete"

    p = findings_frame.add_paragraph()
    p.text = findings_text
    p.font.size = Pt(16)
    p.space_after = Pt(6)

    # Status
    status_box = slide.shapes.add_textbox(Inches(0.5), Inches(5), Inches(9), Inches(1))
    status_frame = status_box.text_frame
    status_frame.text = "Current Status: ❌ FAIL - DO NOT DEPLOY"
    status_para = status_frame.paragraphs[0]
    status_para.font.size = Pt(20)
    status_para.font.bold = True
    status_para.font.color.rgb = critical_color
    status_para.alignment = PP_ALIGN.CENTER


def create_current_status_slide(prs, header_color, critical_color, text_color):
    """Create current status slide"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])

    # Title
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(9), Inches(0.6))
    title_frame = title_box.text_frame
    title_frame.text = "Current Security Status"
    title_para = title_frame.paragraphs[0]
    title_para.font.size = Pt(36)
    title_para.font.bold = True
    title_para.font.color.rgb = header_color

    # Critical Issues
    issues_box = slide.shapes.add_textbox(Inches(0.5), Inches(1.2), Inches(4.5), Inches(4))
    issues_frame = issues_box.text_frame
    issues_frame.text = "Critical Security Issues:"
    issues_para = issues_frame.paragraphs[0]
    issues_para.font.size = Pt(20)
    issues_para.font.bold = True
    issues_para.font.color.rgb = text_color

    issues_text = "1. Missing SRI (Subresource Integrity)\n"
    issues_text += "2. No Content Security Policy (CSP)\n"
    issues_text += "3. Third-Party Data Transmission\n"
    issues_text += "4. No Integrity Verification\n"
    issues_text += "5. Unrestricted Script Execution"

    p = issues_frame.add_paragraph()
    p.text = issues_text
    p.font.size = Pt(14)
    p.space_after = Pt(4)

    # Compliance Status
    compliance_box = slide.shapes.add_textbox(Inches(5.5), Inches(1.2), Inches(4), Inches(4))
    compliance_frame = compliance_box.text_frame
    compliance_frame.text = "Compliance Status:"
    compliance_para = compliance_frame.paragraphs[0]
    compliance_para.font.size = Pt(20)
    compliance_para.font.bold = True
    compliance_para.font.color.rgb = text_color

    compliance_text = "❌ NIST CSF 2.0: FAIL\n"
    compliance_text += "❌ FFIEC: FAIL\n"
    compliance_text += "❌ OWASP Top 10: FAIL\n"
    compliance_text += "❌ PCI DSS: FAIL\n"
    compliance_text += "❌ SOC 2: FAIL"

    p = compliance_frame.add_paragraph()
    p.text = compliance_text
    p.font.size = Pt(14)
    p.space_after = Pt(4)


def create_critical_requirements_slide(prs, header_color, critical_color, text_color):
    """Create critical requirements slide"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])

    # Title
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(9), Inches(0.6))
    title_frame = title_box.text_frame
    title_frame.text = "Critical Pass Requirements (P1)"
    title_para = title_frame.paragraphs[0]
    title_para.font.size = Pt(36)
    title_para.font.bold = True
    title_para.font.color.rgb = header_color

    # Requirements
    req_box = slide.shapes.add_textbox(Inches(0.5), Inches(1.2), Inches(9), Inches(5))
    req_frame = req_box.text_frame
    req_frame.text = "Must Complete Before Deployment:"
    req_para = req_frame.paragraphs[0]
    req_para.font.size = Pt(20)
    req_para.font.bold = True
    req_para.font.color.rgb = text_color

    req_text = "1. ✅ SRI Hash - Script tag must include integrity=\"sha256-[HASH]\"\n"
    req_text += "2. ✅ CSP Headers - Restrict script execution and data transmission\n"
    req_text += "3. ✅ Vendor Security Assessment - SOC 2, pen test, DPA\n"
    req_text += "4. ✅ Data Encryption Documentation - TLS 1.2+ confirmation\n\n"
    req_text += "Current Status: 0 of 4 Critical Requirements Met"

    p = req_frame.add_paragraph()
    p.text = req_text
    p.font.size = Pt(16)
    p.space_after = Pt(6)


def create_pass_requirements_slide(prs, header_color, pass_color, critical_color, text_color):
    """Create pass requirements overview slide"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])

    # Title
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(9), Inches(0.6))
    title_frame = title_box.text_frame
    title_frame.text = "Pass Requirements Summary"
    title_para = title_frame.paragraphs[0]
    title_para.font.size = Pt(36)
    title_para.font.bold = True
    title_para.font.color.rgb = header_color

    # Requirements Table
    req_box = slide.shapes.add_textbox(Inches(0.5), Inches(1.2), Inches(9), Inches(5))
    req_frame = req_box.text_frame

    req_text = "Requirement                    Current    Required for Pass    Priority\n"
    req_text += "─────────────────────────────────────────────────────────────────────\n"
    req_text += "SRI Hash                       ❌ Missing  ✅ Required          P1\n"
    req_text += "Content Security Policy        ❌ Missing  ✅ Required          P1\n"
    req_text += "Vendor Security Assessment     ❌ Incomplete ✅ Required          P1\n"
    req_text += "Data Encryption Documentation ⚠️ Unknown   ✅ Required          P1\n"
    req_text += "Integrity Monitoring           ❌ Missing  ✅ Required          P2\n"
    req_text += "Incident Response Plan         ❌ Missing  ✅ Required          P2\n\n"
    req_text += "Overall Status: ❌ FAIL - 0 of 6 requirements met"

    req_para = req_frame.paragraphs[0]
    req_para.text = req_text
    req_para.font.size = Pt(14)
    req_para.font.name = 'Courier New'


def create_compliance_status_slide(prs, header_color, critical_color, text_color):
    """Create compliance status slide"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])

    # Title
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(9), Inches(0.6))
    title_frame = title_box.text_frame
    title_frame.text = "Compliance Framework Status"
    title_para = title_frame.paragraphs[0]
    title_para.font.size = Pt(36)
    title_para.font.bold = True
    title_para.font.color.rgb = header_color

    # Left Column
    left_box = slide.shapes.add_textbox(Inches(0.5), Inches(1.2), Inches(4.5), Inches(5))
    left_frame = left_box.text_frame
    left_frame.text = "NIST CSF 2.0:"
    left_para = left_frame.paragraphs[0]
    left_para.font.size = Pt(18)
    left_para.font.bold = True

    left_text = "❌ GV.SC-01 (Supply chain risk)\n"
    left_text += "❌ PR.DS-6 (Integrity checking)\n"
    left_text += "❌ PR.PS-04 (Defense-in-depth)\n"
    left_text += "❌ PR.DS-2 (Data-in-transit)\n\n"
    left_text += "FFIEC:\n"
    left_text += "❌ Third-party risk management\n"
    left_text += "❌ Data protection\n"
    left_text += "❌ Defense-in-depth"

    p = left_frame.add_paragraph()
    p.text = left_text
    p.font.size = Pt(14)

    # Right Column
    right_box = slide.shapes.add_textbox(Inches(5.5), Inches(1.2), Inches(4), Inches(5))
    right_frame = right_box.text_frame
    right_frame.text = "OWASP Top 10:"
    right_para = right_frame.paragraphs[0]
    right_para.font.size = Pt(18)
    right_para.font.bold = True

    right_text = "❌ A03:2021 (Injection)\n"
    right_text += "❌ A05:2021 (Security Misconfig)\n\n"
    right_text += "PCI DSS:\n"
    right_text += "❌ 4.1 (Encrypt transmission)\n"
    right_text += "❌ 4.2 (Secure transmission)\n"
    right_text += "❌ 6.5.7 (XSS prevention)\n\n"
    right_text += "SOC 2:\n"
    right_text += "❌ CC6.1 (Access controls)\n"
    right_text += "❌ CC7.2 (Monitoring)"

    p = right_frame.add_paragraph()
    p.text = right_text
    p.font.size = Pt(14)


def create_next_steps_slide(prs, header_color, text_color):
    """Create next steps slide"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])

    # Title
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(9), Inches(0.6))
    title_frame = title_box.text_frame
    title_frame.text = "Next Steps & Timeline"
    title_para = title_frame.paragraphs[0]
    title_para.font.size = Pt(36)
    title_para.font.bold = True
    title_para.font.color.rgb = header_color

    # Steps
    steps_box = slide.shapes.add_textbox(Inches(0.5), Inches(1.2), Inches(9), Inches(5))
    steps_frame = steps_box.text_frame
    steps_frame.text = "Immediate Actions (Week 1):"
    steps_para = steps_frame.paragraphs[0]
    steps_para.font.size = Pt(20)
    steps_para.font.bold = True

    steps_text = "• Contact Posh Development for SRI hash\n"
    steps_text += "• Request vendor security documentation\n"
    steps_text += "• Begin CSP configuration planning\n\n"
    steps_text += "Short-term (Weeks 2-4):\n"
    steps_text += "• Implement SRI hash\n"
    steps_text += "• Configure and test CSP\n"
    steps_text += "• Review vendor security documentation\n"
    steps_text += "• Complete vendor risk assessment\n\n"
    steps_text += "Medium-term (Weeks 5-8):\n"
    steps_text += "• Implement integrity monitoring\n"
    steps_text += "• Create incident response plan\n"
    steps_text += "• Conduct tabletop exercise\n"
    steps_text += "• Obtain final approvals"

    p = steps_frame.add_paragraph()
    p.text = steps_text
    p.font.size = Pt(16)
    p.space_after = Pt(4)


if __name__ == '__main__':
    output_file = create_posh_widget_powerpoint()
    print(f"✅ PowerPoint presentation created: {output_file}")
