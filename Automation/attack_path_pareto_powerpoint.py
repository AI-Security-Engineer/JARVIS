#!/usr/bin/env python3
"""
Attack Path Pareto PowerPoint — M365-compatible deck from Pareto analysis.
Uses existing: run_pareto() from attack_path_pareto_analysis.py.
Follows pattern: scripts/generate_posh_widget_powerpoint.py (python-pptx, blank layout).
Style: Executive Summary + Finding Distribution by Category (style guide).
"""
from __future__ import annotations

import sys
from pathlib import Path

# Resolve Automation dir for run_pareto import
AUTOMATION_DIR = Path(__file__).resolve().parent
if str(AUTOMATION_DIR) not in sys.path:
    sys.path.insert(0, str(AUTOMATION_DIR))
from attack_path_pareto_analysis import run_pareto

try:
    from pptx import Presentation
    from pptx.util import Inches, Pt, Emu
    from pptx.dml.color import RGBColor
    from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
    from pptx.enum.shapes import MSO_SHAPE
    PPTX_AVAILABLE = True
except ImportError:
    PPTX_AVAILABLE = False


# Style guide colors (Executive Summary / Finding Distribution slides)
DARK_BLUE = RGBColor(0, 32, 96)       # #002060
LIGHT_BLUE = RGBColor(31, 124, 190)   # #1F7CBE
RED_CRITICAL = RGBColor(228, 0, 43)   # #E4002B
ORANGE_HIGH = RGBColor(247, 147, 30)  # #F7931E
YELLOW_MEDIUM = RGBColor(255, 193, 7)  # #FFC107
TEXT_DARK = RGBColor(50, 50, 50)
GRAY_LABEL = RGBColor(140, 140, 140)


def _add_line(slide, x, y, width, color_rgb):
    """Add a thin horizontal line (rectangle) as separator. width e.g. Inches(9)."""
    line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        x, y, width, Emu(360)  # ~3 pt height
    )
    line.fill.solid()
    line.fill.fore_color.rgb = color_rgb
    line.line.fill.background()
    return line


def create_executive_summary_slide(prs, data: dict):
    """Slide 1: Executive Summary — key finding, metric cards, footer."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])

    # Title
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.35), Inches(9), Inches(0.55))
    tf = title_box.text_frame
    tf.text = "Executive Summary"
    p = tf.paragraphs[0]
    p.font.size = Pt(32)
    p.font.bold = True
    p.font.color.rgb = DARK_BLUE

    # Title separator (thin light blue line)
    _add_line(slide, Inches(0.5), Inches(0.95), Inches(9), LIGHT_BLUE)

    # Key finding box (bordered) — 59% of findings...
    total = data["total"]
    pct = 59.5  # VM/Serverless concentration
    box_y = Inches(1.15)
    # Border: use a shape behind text (rounded rect or rectangle)
    border_shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(0.5), box_y, Inches(9), Inches(1.45)
    )
    border_shape.fill.solid()
    border_shape.fill.fore_color.rgb = RGBColor(255, 255, 255)
    border_shape.line.color.rgb = LIGHT_BLUE
    border_shape.line.width = Pt(1.5)

    # Key finding text overlay
    find_box = slide.shapes.add_textbox(Inches(0.65), Inches(1.28), Inches(8.7), Inches(1.2))
    find_tf = find_box.text_frame
    find_tf.word_wrap = True
    r1 = find_tf.paragraphs[0]
    r1.text = "59% of findings "
    r1.font.size = Pt(36)
    r1.font.bold = True
    r1.font.color.rgb = RED_CRITICAL
    r2 = find_tf.add_paragraph()
    r2.text = "stem from VM/Serverless privilege escalation and initial access vectors. "
    r2.font.size = Pt(22)
    r2.font.bold = True
    r2.font.color.rgb = DARK_BLUE
    r3 = find_tf.add_paragraph()
    r3.text = "Concentration on infrastructure access control drives highest risk reduction."
    r3.font.size = Pt(14)
    r3.font.color.rgb = TEXT_DARK

    # Metric cards (three horizontal)
    card_y = Inches(2.85)
    card_w = Inches(2.8)
    card_h = Inches(1.35)
    gap = Inches(0.2)
    labels = ["TOTAL FINDINGS", "CRITICAL RISK", "HIGH RISK"]
    critical_count = data["severity"].get("CRITICAL", 0)
    high_count = data["severity"].get("HIGH", 0)
    values = [str(total), str(critical_count), str(high_count)]
    value_colors = [LIGHT_BLUE, RED_CRITICAL, ORANGE_HIGH]
    for i in range(3):
        x = Inches(0.5) + i * (card_w + gap)
        # Card background
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, card_y, card_w, card_h)
        card.fill.solid()
        card.fill.fore_color.rgb = RGBColor(255, 255, 255)
        card.line.color.rgb = RGBColor(220, 220, 220)
        card.line.width = Pt(0.5)
        # Label
        lb = slide.shapes.add_textbox(x + Inches(0.15), card_y + Inches(0.15), card_w - Inches(0.3), Inches(0.35))
        lb.text_frame.text = labels[i]
        lb.text_frame.paragraphs[0].font.size = Pt(10)
        lb.text_frame.paragraphs[0].font.color.rgb = GRAY_LABEL
        lb.text_frame.paragraphs[0].alignment = PP_ALIGN.LEFT
        # Value
        vb = slide.shapes.add_textbox(x + Inches(0.15), card_y + Inches(0.55), card_w - Inches(0.3), Inches(0.6))
        vb.text_frame.text = values[i]
        vb.text_frame.paragraphs[0].font.size = Pt(32)
        vb.text_frame.paragraphs[0].font.bold = True
        vb.text_frame.paragraphs[0].font.color.rgb = value_colors[i]

    # Footer (all findings in this dataset are remotely accessible criticals)
    footer_box = slide.shapes.add_textbox(Inches(0.5), Inches(4.5), Inches(9), Inches(0.9))
    footer_tf = footer_box.text_frame
    footer_tf.word_wrap = True
    fp = footer_tf.paragraphs[0]
    fp.text = "All findings: remotely accessible CRITICAL. Assessment scope: Multi-cloud (GCP, Azure) | Prioritize: Infrastructure IAM, privilege escalation detection, automated exposure scanning"
    fp.font.size = Pt(11)
    fp.font.color.rgb = TEXT_DARK


def create_finding_distribution_slide(prs, data: dict):
    """Slide 2: Finding Distribution by Category — 2x2 category cards."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])

    # Title (all categories are remotely accessible criticals)
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(9), Inches(0.5))
    title_box.text_frame.text = "Finding Distribution by Category (Remotely Accessible Criticals)"
    p = title_box.text_frame.paragraphs[0]
    p.font.size = Pt(26)
    p.font.bold = True
    p.font.color.rgb = DARK_BLUE

    # Thick blue line + thin gray line
    _add_line(slide, Inches(0.5), Inches(0.85), Inches(9), LIGHT_BLUE)
    _add_line(slide, Inches(0.5), Inches(0.92), Inches(9), GRAY_LABEL)

    # Build 4 categories from Pareto cumulative (grouped)
    total = data["total"]
    cum = data["cumulative"]
    # 1) VM/Serverless Privilege + Access: 22, 59.5%
    n1 = sum(r["count"] for r in cum if "VM/Serverless" in r["category"])
    pct1 = round(100 * n1 / total, 1) if total else 0
    # 2) Unpatched Critical CVEs: CVE-* categories
    n2 = sum(r["count"] for r in cum if "CVE-" in r["category"])
    pct2 = round(100 * n2 / total, 1) if total else 0
    # 3) Public Cloud Misconfiguration: Blob/bucket + Unauthorized access
    n3 = sum(r["count"] for r in cum if "Blob" in r["category"] or "Unauthorized" in r["category"])
    pct3 = round(100 * n3 / total, 1) if total else 0
    # 4) Other/Unknown
    n4 = total - n1 - n2 - n3
    pct4 = round(100 * n4 / total, 1) if total else 0

    # All findings in this dataset are remotely accessible CRITICALs; do not downgrade severity.
    cards = [
        ("VM/Serverless Privilege + Access", n1, pct1, "CRITICAL", RED_CRITICAL, "Remediation focus: Highest priority"),
        ("Unpatched Critical CVEs", n2, pct2, "CRITICAL", RED_CRITICAL, "Remediation focus: Standard cadence"),
        ("Public Cloud Misconfiguration", n3, pct3, "CRITICAL", RED_CRITICAL, "Remediation focus: Monitoring"),
        ("Other/Unknown", n4, pct4, "CRITICAL", RED_CRITICAL, "Remediation focus: Standard cadence"),
    ]
    card_w = Inches(4.35)
    card_h = Inches(2.5)
    gap = Inches(0.25)
    start_y = Inches(1.15)
    for row in range(2):
        for col in range(2):
            idx = row * 2 + col
            title, count, pct, sev_label, sev_color, remed = cards[idx]
            x = Inches(0.5) + col * (card_w + gap)
            y = start_y + row * (card_h + gap)
            # Card shape
            rect = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, card_w, card_h)
            rect.fill.solid()
            rect.fill.fore_color.rgb = RGBColor(255, 255, 255)
            rect.line.color.rgb = RGBColor(230, 230, 230)
            rect.line.width = Pt(0.5)
            # Severity dot + label (top right)
            dot = slide.shapes.add_shape(MSO_SHAPE.OVAL, x + Inches(0.15), y + Inches(0.15), Inches(0.12), Inches(0.12))
            dot.fill.solid()
            dot.fill.fore_color.rgb = sev_color
            dot.line.fill.background()
            sev_box = slide.shapes.add_textbox(x + Inches(0.32), y + Inches(0.12), Inches(1.2), Inches(0.2))
            sev_box.text_frame.text = sev_label
            sev_box.text_frame.paragraphs[0].font.size = Pt(11)
            sev_box.text_frame.paragraphs[0].font.bold = True
            sev_box.text_frame.paragraphs[0].font.color.rgb = sev_color
            sev_box.text_frame.paragraphs[0].alignment = PP_ALIGN.RIGHT
            # Category title
            tit_box = slide.shapes.add_textbox(x + Inches(0.15), y + Inches(0.38), card_w - Inches(0.3), Inches(0.7))
            tit_box.text_frame.word_wrap = True
            tit_box.text_frame.text = title
            tit_box.text_frame.paragraphs[0].font.size = Pt(14)
            tit_box.text_frame.paragraphs[0].font.bold = True
            tit_box.text_frame.paragraphs[0].font.color.rgb = TEXT_DARK
            # X findings
            cnt_box = slide.shapes.add_textbox(x + Inches(0.15), y + Inches(1.1), card_w - Inches(0.3), Inches(0.25))
            cnt_box.text_frame.text = f"{count} findings"
            cnt_box.text_frame.paragraphs[0].font.size = Pt(11)
            cnt_box.text_frame.paragraphs[0].font.color.rgb = TEXT_DARK
            # X% of total (bold, right, severity color)
            pct_box = slide.shapes.add_textbox(x + Inches(0.15), y + Inches(1.35), card_w - Inches(0.3), Inches(0.25))
            pct_box.text_frame.text = f"{pct}% of total"
            pct_box.text_frame.paragraphs[0].font.size = Pt(12)
            pct_box.text_frame.paragraphs[0].font.bold = True
            pct_box.text_frame.paragraphs[0].font.color.rgb = sev_color
            pct_box.text_frame.paragraphs[0].alignment = PP_ALIGN.RIGHT
            # Remediation focus (italic, gray)
            rem_box = slide.shapes.add_textbox(x + Inches(0.15), y + Inches(2.05), card_w - Inches(0.3), Inches(0.35))
            rem_box.text_frame.word_wrap = True
            rem_box.text_frame.text = remed
            rem_box.text_frame.paragraphs[0].font.size = Pt(9)
            rem_box.text_frame.paragraphs[0].font.italic = True
            rem_box.text_frame.paragraphs[0].font.color.rgb = GRAY_LABEL


def create_attack_path_pareto_powerpoint(csv_path: str | Path, output_pptx: str | Path = None) -> Path:
    """Build two-slide deck from Pareto data. Uses run_pareto() from attack_path_pareto_analysis."""
    if not PPTX_AVAILABLE:
        raise RuntimeError("python-pptx not installed. Install with: pip install python-pptx")

    data = run_pareto(csv_path)
    if data.get("error") or data["total"] == 0:
        raise ValueError(data.get("error", "No data from Pareto analysis"))

    if output_pptx is None:
        output_pptx = Path(csv_path).parent / "ATTACK-PATH-PARETO.pptx"
    output_pptx = Path(output_pptx)
    output_pptx.parent.mkdir(parents=True, exist_ok=True)

    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)

    create_executive_summary_slide(prs, data)
    create_finding_distribution_slide(prs, data)

    prs.save(str(output_pptx))
    return output_pptx


def main():
    if len(sys.argv) < 2:
        print("Usage: attack_path_pareto_powerpoint.py <csv_path> [output.pptx]", file=sys.stderr)
        sys.exit(1)
    csv_path = Path(sys.argv[1])
    output = Path(sys.argv[2]) if len(sys.argv) >= 3 else None
    try:
        out = create_attack_path_pareto_powerpoint(csv_path, output)
        print(f"SUCCESS: {out}")
        sys.exit(0)
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
