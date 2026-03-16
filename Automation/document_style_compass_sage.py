"""
Compass / SAGE document style for JARVIS Word and report output.

Use this style for all professional documents: glass-inspired palette,
restrained emphasis (minimal asterisk overuse), and consistent diagram
embedding. Aligns with Projects/COMPASS dashboard visual language and
SAGE-style deliverables.

Colors derived from:
- COMPASS src/dashboard/app.py: #1a1a2e, #16213e, #0f3460, #e94560, #ff6b6b
- COMPASS docs module 11: #667eea, #764ba2 (accent gradient)
- Glass metric cards: rgba(255,255,255,0.05) -> light fill #E8EEF4 for Word
"""

from docx.shared import Pt
from docx.dml.color import RGBColor

# --- Heading and body ---
# Deep navy (Compass main gradient start)
COMPASS_HEADING_RGB = RGBColor(30, 58, 95)   # #1e3a5f
# Slightly lighter navy (gradient end)
COMPASS_HEADING_ALT_RGB = RGBColor(45, 90, 135)  # #2d5a87
# Accent (Compass header/coral)
COMPASS_ACCENT_RGB = RGBColor(233, 69, 96)   # #e94560
# Purple accent (module 11 gradient)
SAGE_ACCENT_RGB = RGBColor(102, 126, 234)    # #667eea

# --- Table "glass" style ---
# Light blue-gray fill for header row (glass-like on white)
TABLE_HEADER_FILL_RGB = "E8EEF4"   # hex for docx shading
TABLE_HEADER_TEXT_RGB = RGBColor(30, 58, 95)
# Optional: light fill for alternating rows
TABLE_ALT_ROW_FILL_RGB = "F5F8FA"

# --- Diagram embedding ---
DIAGRAM_CAPTION_FONT_SIZE = Pt(10)
DIAGRAM_CAPTION_COLOR_RGB = RGBColor(89, 89, 89)
# Border: use paragraph border or image wrap; converter applies spacing

# --- Typography ---
HEADING_1_SIZE = Pt(20)
HEADING_2_SIZE = Pt(14)
HEADING_3_SIZE = Pt(12)
BODY_FONT_SIZE = Pt(11)
# Use bold sparingly; reserve for true headings and defined terms only

# --- Style name for document default ---
STYLE_NAME = "Compass / SAGE"

def get_heading_color():
    return COMPASS_HEADING_RGB

def get_table_header_fill_hex():
    return TABLE_HEADER_FILL_RGB

def get_table_header_text_color():
    return TABLE_HEADER_TEXT_RGB
