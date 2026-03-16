#!/usr/bin/env python3
"""
Fast Single-File Markdown to Word Converter
Optimized for quick conversion without repository scanning or Mermaid rendering

Usage:
    python3 convert_single_md_to_word.py <input.md> [output.docx]

Author: Augustine Jolliffe, AI Security Engineer
Organization: Candescent Financial Services
Framework: NIST CSF 2.0
"""

import re
import sys
from pathlib import Path
from datetime import datetime
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

# Configuration
WORD_IMAGE_WIDTH = 6.5  # inches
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
    """Convert a single Markdown file to Word document (fast, no Mermaid rendering)."""
    try:
        # Read markdown content
        with open(md_file, 'r', encoding='utf-8') as f:
            md_content = f.read()

        # Create Word document
        doc = Document()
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

            # Handle mermaid diagrams - skip rendering, just note them
            if line.strip() == '```mermaid':
                doc.add_paragraph("[Mermaid diagram - not rendered in fast mode]")
                doc.add_paragraph("Note: Use convert_all_md_to_word_with_mermaid.py for diagram rendering")
                # Skip until closing ```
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
        return False

def main():
    """Main function for single-file conversion."""
    if len(sys.argv) < 2:
        print("Usage: python3 convert_single_md_to_word.py <input.md> [output.docx]", file=sys.stderr)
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
        print(f"SUCCESS: Converted {input_file.name} to {output_file.name}")
        sys.exit(0)
    else:
        print("ERROR: Conversion failed", file=sys.stderr)
        sys.exit(1)

if __name__ == '__main__':
    main()
