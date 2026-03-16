#!/usr/bin/env python3
"""
Markdown to Word Converter with Image Embedding
Properly embeds ALL images (screenshots and Mermaid diagrams) into Word document

Usage:
    python3 convert_md_to_word_with_images.py <input.md> [output.docx]

Author: Augustine Jolliffe, AI Security Engineer
Organization: Candescent Financial Services
Framework: NIST CSF 2.0
"""

import os
import re
import sys
from pathlib import Path
from datetime import datetime
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from PIL import Image

# Configuration
# Standard 8.5x11 page with 1" margins = 6.5" x 9" printable area
# Use slightly smaller to ensure no cutoff
WORD_MAX_IMAGE_WIDTH = 6.0  # inches - maximum width (ensures fit with margins)
WORD_MAX_IMAGE_HEIGHT = 8.0  # inches - maximum height (ensures fit with margins)
WORD_HEADING_COLOR = RGBColor(0, 51, 102)  # Candescent blue

def setup_document_styles(doc: Document):
    """Set up consistent Candescent-branded styles for the document."""
    styles = doc.styles

    # Heading 1 style
    try:
        h1_style = styles['Heading 1']
        h1_style.font.size = Pt(18)
        h1_style.font.bold = True
        h1_style.font.color.rgb = WORD_HEADING_COLOR
    except:
        pass

    # Heading 2 style
    try:
        h2_style = styles['Heading 2']
        h2_style.font.size = Pt(14)
        h2_style.font.bold = True
        h2_style.font.color.rgb = WORD_HEADING_COLOR
    except:
        pass

def resolve_image_path(img_path: str, md_file: Path) -> Path:
    """Resolve image path relative to markdown file or workspace root."""
    # Remove markdown link formatting if present
    img_path = img_path.strip()

    # Try as absolute path first
    if os.path.isabs(img_path):
        return Path(img_path)

    # Try relative to markdown file
    img_file = md_file.parent / img_path
    if img_file.exists():
        return img_file

    # Try relative to workspace root (JARVIS)
    workspace_root = Path(__file__).parent.parent
    img_file = workspace_root / img_path
    if img_file.exists():
        return img_file

    # Try with Shared-Outputs prefix removed if present
    if img_path.startswith('Shared-Outputs/'):
        img_file = workspace_root / img_path
        if img_file.exists():
            return img_file

    return None

def parse_markdown_table(lines: list, start_idx: int) -> tuple:
    """Parse a markdown table and return rows and the index after the table."""
    rows = []
    i = start_idx

    # Read header row
    if i >= len(lines) or not lines[i].strip().startswith('|'):
        return [], start_idx
    header = [cell.strip() for cell in lines[i].strip().split('|')[1:-1]]
    rows.append(header)
    i += 1

    # Read separator row (must contain dashes)
    if i >= len(lines) or '---' not in lines[i]:
        return [], start_idx
    i += 1

    # Read data rows
    while i < len(lines):
        line = lines[i].strip()
        if not line.startswith('|'):
            break
        row = [cell.strip() for cell in line.split('|')[1:-1]]
        rows.append(row)
        i += 1

    return rows, i

def add_table_to_doc(doc: Document, rows: list):
    """Add a table to Word document from parsed rows."""
    if not rows or len(rows) < 2:
        return

    num_cols = len(rows[0])
    num_rows = len(rows)

    table = doc.add_table(rows=num_rows, cols=num_cols)
    table.style = 'Light Grid Accent 1'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    for i, row_data in enumerate(rows):
        for j, cell_data in enumerate(row_data):
            if j < len(table.rows[i].cells):
                # Clean cell data (remove markdown formatting)
                cell_text = re.sub(r'\*\*(.*?)\*\*', r'\1', cell_data)  # Bold
                cell_text = re.sub(r'\*(.*?)\*', r'\1', cell_text)  # Italic
                cell_text = re.sub(r'`(.*?)`', r'\1', cell_text)  # Code
                table.rows[i].cells[j].text = cell_text.strip()

                # Make header row bold
                if i == 0:
                    for paragraph in table.rows[i].cells[j].paragraphs:
                        for run in paragraph.runs:
                            run.bold = True
                            run.font.color.rgb = WORD_HEADING_COLOR

def convert_markdown_to_word(md_file: Path, output_file: Path) -> bool:
    """Convert Markdown file to Word document with embedded images."""
    try:
        # Read markdown content
        with open(md_file, 'r', encoding='utf-8') as f:
            md_content = f.read()

        # Create Word document
        doc = Document()

        # Set document margins to ensure images fit (1 inch all around for standard page)
        sections = doc.sections
        for section in sections:
            section.top_margin = Inches(1)
            section.bottom_margin = Inches(1)
            section.left_margin = Inches(1)
            section.right_margin = Inches(1)

        setup_document_styles(doc)

        # Extract frontmatter if present
        frontmatter_match = re.match(r'^---\n(.*?)\n---\n', md_content, re.DOTALL)
        if frontmatter_match:
            md_content = md_content[frontmatter_match.end():]

        # Add title from first heading or filename
        lines = md_content.split('\n')
        title = md_file.stem.replace('_', ' ').replace('-', ' ').title()
        for line in lines[:10]:
            if line.startswith('# '):
                title = line[2:].strip()
                break

        # Set core document properties
        doc.core_properties.title = title
        doc.core_properties.author = "JARVIS (J.A.R.V.I.S.)"
        doc.core_properties.subject = f"Documentation - {title}"
        doc.core_properties.category = "Documentation"
        doc.core_properties.comments = f"Generated from {md_file.name}"
        doc.core_properties.created = datetime.now()
        doc.core_properties.modified = datetime.now()
        doc.core_properties.last_modified_by = "JARVIS (J.A.R.V.I.S.)"
        doc.core_properties.keywords = "JARVIS, Documentation, NIST CSF 2.0"
        doc.core_properties.revision = 1

        heading = doc.add_heading(title, 0)
        heading.alignment = WD_ALIGN_PARAGRAPH.CENTER

        # Add metadata footer
        doc.add_paragraph(f"Source: {md_file.name}")
        doc.add_paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        doc.add_paragraph("Framework: NIST CSF 2.0")
        doc.add_paragraph()

        # Process content line by line
        in_code_block = False
        code_block_lines = []
        lines = md_content.split('\n')
        i = 0

        while i < len(lines):
            line = lines[i]

            # Handle markdown images: ![alt text](path)
            image_match = re.match(r'^!\[([^\]]*)\]\(([^\)]+)\)', line.strip())
            if image_match:
                alt_text = image_match.group(1)
                img_path = image_match.group(2)

                # Resolve image path
                resolved_path = resolve_image_path(img_path, md_file)

                if resolved_path and resolved_path.exists():
                    # Get image dimensions first to determine best approach
                    with Image.open(resolved_path) as img:
                        img_width_px, img_height_px = img.size
                        aspect_ratio = img_width_px / img_height_px
                        is_very_tall = img_height_px > img_width_px * 1.5  # Taller than 1.5:1 ratio

                    # Add page break before images to ensure they start on new page
                    doc.add_page_break()

                    # For very tall images, use smaller dimensions to ensure they fit on page
                    # Account for Word's header/footer space (typically 0.5" each)
                    # Available height = 11" - 1" top margin - 1" bottom margin - 1" header/footer = 8"
                    # But we'll use 7" to be safe and leave room for caption
                    if is_very_tall:
                        # For tall images (like Mermaid diagrams), use conservative sizing
                        max_width_inches = 5.0  # Narrower for tall images
                        max_height_inches = 7.0  # Conservative height to ensure fit
                    else:
                        # For regular images, use standard sizing
                        max_width_inches = WORD_MAX_IMAGE_WIDTH
                        max_height_inches = 7.5  # Slightly reduced to ensure fit

                    # Add caption if alt text provided (before image)
                    if alt_text:
                        caption = doc.add_paragraph(alt_text)
                        caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
                        caption.runs[0].italic = True
                        caption.runs[0].font.size = Pt(10)

                    # Add image with proper aspect ratio preservation
                    para = doc.add_paragraph()
                    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    run = para.add_run()
                    try:
                        # Calculate dimensions if we use max width
                        width_at_max_width = max_width_inches
                        height_at_max_width = max_width_inches / aspect_ratio

                        # Calculate dimensions if we use max height
                        height_at_max_height = max_height_inches
                        width_at_max_height = max_height_inches * aspect_ratio

                        # Choose the constraint that keeps both within limits
                        if height_at_max_width <= max_height_inches:
                            # Width constraint is limiting
                            final_width = Inches(width_at_max_width)
                            final_height = Inches(height_at_max_width)
                        else:
                            # Height constraint is limiting
                            final_width = Inches(width_at_max_height)
                            final_height = Inches(height_at_max_height)

                        # Add image with calculated dimensions (preserving aspect ratio)
                        # This ensures the FULL image is embedded, not cropped
                        run.add_picture(str(resolved_path), width=final_width, height=final_height)

                        # Add spacing after image
                        doc.add_paragraph()
                        doc.add_paragraph()

                        print(f"Embedded FULL image: {resolved_path} ({img_width_px}x{img_height_px} -> {final_width.inches:.2f}\"x{final_height.inches:.2f}\")", file=sys.stderr)
                    except Exception as e:
                        print(f"WARNING: Failed to embed image {resolved_path}: {e}", file=sys.stderr)
                        import traceback
                        traceback.print_exc()
                        para.add_run(f"[Image: {alt_text or img_path} - Failed to embed]")
                else:
                    # Image not found
                    para = doc.add_paragraph()
                    para.add_run(f"[Image not found: {img_path}]")
                    para.runs[0].font.color.rgb = RGBColor(255, 0, 0)  # Red

                i += 1
                continue

            # Handle mermaid diagrams - skip code, look for rendered images
            if line.strip() == '```mermaid':
                # Skip mermaid code block - images should be referenced separately
                i += 1
                while i < len(lines) and lines[i].strip() != '```':
                    i += 1
                if i < len(lines):
                    i += 1
                continue

            # Handle code blocks
            if line.strip().startswith('```'):
                if in_code_block:
                    # End code block
                    code_text = '\n'.join(code_block_lines)
                    para = doc.add_paragraph(code_text, style='Intense Quote')
                    para.runs[0].font.name = 'Courier New'
                    para.runs[0].font.size = Pt(9)
                    in_code_block = False
                    code_block_lines = []
                else:
                    # Start code block
                    in_code_block = True
                    line.strip()[3:].strip()  # Extract language
                i += 1
                continue
            elif in_code_block:
                code_block_lines.append(line)
                i += 1
                continue

            # Handle markdown tables
            if line.strip().startswith('|') and i + 1 < len(lines) and '---' in lines[i+1]:
                table_rows, next_idx = parse_markdown_table(lines, i)
                if table_rows:
                    add_table_to_doc(doc, table_rows)
                    i = next_idx
                    continue

            # Handle headings
            if line.startswith('# '):
                doc.add_heading(line[2:].strip(), level=1)
            elif line.startswith('## '):
                doc.add_heading(line[3:].strip(), level=2)
            elif line.startswith('### '):
                doc.add_heading(line[4:].strip(), level=3)
            elif line.startswith('#### '):
                doc.add_heading(line[5:].strip(), level=4)
            elif line.startswith('##### '):
                doc.add_heading(line[6:].strip(), level=5)
            elif line.startswith('###### '):
                doc.add_heading(line[7:].strip(), level=6)
            # Handle lists
            elif line.strip().startswith('- ') or line.strip().startswith('* '):
                doc.add_paragraph(line.strip()[2:], style='List Bullet')
            elif re.match(r'^\d+\.\s', line):
                doc.add_paragraph(re.sub(r'^\d+\.\s', '', line), style='List Number')
            # Handle horizontal rules
            elif line.strip() == '---' or line.strip() == '***':
                paragraph = doc.add_paragraph()
                paragraph.add_run('_' * 80)
            # Handle regular paragraphs
            elif line.strip():
                # Handle inline formatting
                para = doc.add_paragraph()
                # Simple markdown to text conversion (basic)
                text = line.strip()
                # Remove markdown links but keep text
                text = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', text)
                # Remove bold/italic markers for now (could enhance later)
                text = re.sub(r'\*\*([^\*]+)\*\*', r'\1', text)
                text = re.sub(r'\*([^\*]+)\*', r'\1', text)
                text = re.sub(r'`([^`]+)`', r'\1', text)
                para.add_run(text)

            i += 1

        # Save document
        doc.save(output_file)
        return True
    except Exception as e:
        print(f"ERROR: Failed to convert {md_file} to Word: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return False

def main():
    """Main function for single-file conversion."""
    if len(sys.argv) < 2:
        print("Usage: python3 convert_md_to_word_with_images.py <input.md> [output.docx]", file=sys.stderr)
        sys.exit(1)

    input_file = Path(sys.argv[1])
    if not input_file.exists():
        print(f"ERROR: File not found: {input_file}", file=sys.stderr)
        sys.exit(1)

    if len(sys.argv) >= 3:
        output_file = Path(sys.argv[2])
    else:
        output_file = input_file.parent / f"{input_file.stem}.docx"

    # Ensure output directory exists
    output_file.parent.mkdir(parents=True, exist_ok=True)

    if convert_markdown_to_word(input_file, output_file):
        print(f"SUCCESS: Converted {input_file.name} to {output_file.name} with embedded images")
        sys.exit(0)
    else:
        print("ERROR: Conversion failed", file=sys.stderr)
        sys.exit(1)

if __name__ == '__main__':
    main()
