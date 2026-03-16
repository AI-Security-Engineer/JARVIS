#!/usr/bin/env python3
"""
Comprehensive Markdown to Word Converter with Mermaid Diagram Rendering
JARVIS Universal Conversion Pipeline v2.0

Converts all MD files in the repository to Word documents with rendered Mermaid diagrams

Features:
- High-resolution mermaid diagram rendering (1920x1080)
- Auto-detection of process flows requiring diagrams
- Comprehensive markdown parsing (tables, code blocks, lists, headers)
- Intelligent error handling and retry logic
- Audit trail generation
- Progress reporting with ETA
- Repository-wide or single-file conversion

Requirements:
    pip install python-docx markdown markdown2
    npm install -g @mermaid-js/mermaid-cli  # For mermaid diagram rendering

Author: Augustine Jolliffe, AI Security Engineer
Organization: Candescent Financial Services
Framework: NIST CSF 2.0
"""

import argparse
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import List, Dict, Tuple
from datetime import datetime
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from PIL import Image as PILImage, ImageChops

def extract_repo_info_from_md_content(md_content, file_path):
    """
    Extract repository information from markdown content.
    Implements Rule 13: Repository Identification in M365 Documents
    """
    # Check if content already has repository information
    if 'Repository Information' in md_content:
        # Extract from existing repo info table
        repo_pattern = r'\|\s*\*\*Repository\*\*\s*\|\s*([^|]+)\s*\|'
        url_pattern = r'\|\s*\*\*GitHub URL\*\*\s*\|\s*\[([^\]]+)\]\([^)]+\)\s*\|'
        
        repo_match = re.search(repo_pattern, md_content)
        url_match = re.search(url_pattern, md_content)
        
        if repo_match and url_match:
            full_name = repo_match.group(1).strip()
            url = url_match.group(1).strip()
            parts = full_name.split('/')
            if len(parts) == 2:
                return {
                    'owner': parts[0],
                    'repo': parts[1],
                    'full_name': full_name,
                    'url': url,
                    'assessment_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')
                }
    
    # Try to extract from file path
    path_parts = Path(file_path).parts
    for part in path_parts:
        if 'Security-Assessment' in part:
            # Pattern: DFH-{repo-name}-Security-Assessment
            if '-Security-Assessment' in part:
                parts = part.replace('-Security-Assessment', '').split('-')
                if len(parts) >= 2:
                    owner_prefix = parts[0]
                    repo_name = '-'.join(parts[1:])
                    
                    # Map common prefixes to GitHub organizations
                    org_mapping = {
                        'DFH': 'dfh-digital-insight',
                        'NCR': 'dfh-digital-insight',
                        'DBK': 'dfh-digital-insight'
                    }
                    
                    owner = org_mapping.get(owner_prefix, 'dfh-digital-insight')
                    
                    return {
                        'owner': owner,
                        'repo': repo_name,
                        'full_name': f"{owner}/{repo_name}",
                        'url': f"https://github.com/{owner}/{repo_name}",
                        'assessment_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')
                    }
    
    return None

# ============================================================================
# CONFIGURATION
# ============================================================================

ROOT_DIR = Path(__file__).parent.parent  # JARVIS root directory
EXCLUDE_DIRS = {
    '.git', 'node_modules', '.venv', '__pycache__',
    'Generated-Artifacts', 'word_documents',
    'mermaid_images', 'onedrive', '.cursor', '.vscode'
}

# Mermaid rendering configuration
MERMAID_WIDTH = 2400   # wider for better resolution
MERMAID_HEIGHT = 6000  # tall viewport to prevent ANY clipping; trimmed after render
MERMAID_TIMEOUT = 120  # seconds
MERMAID_BACKGROUND = 'white'  # Changed from 'transparent' for better Word compatibility

# Word document configuration
WORD_IMAGE_MAX_WIDTH = 6.0  # inches - max width for any diagram
WORD_IMAGE_MAX_HEIGHT = 4.5  # inches - max height to prevent page overflow
WORD_IMAGE_WIDTH = 6.0  # inches - legacy compatibility
WORD_HEADING_COLOR = RGBColor(0, 51, 102)  # Candescent blue

# Audit trail
AUDIT_LOG = []

# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def log_audit(action: str, file_path: str, status: str, details: str = ""):
    """Log action to audit trail."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    AUDIT_LOG.append({
        'timestamp': timestamp,
        'action': action,
        'file': str(file_path),
        'status': status,
        'details': details
    })

def save_audit_log():
    """Save audit log to file."""
    audit_file = ROOT_DIR / "Automation" / "conversion_audit_log.txt"
    audit_file.parent.mkdir(parents=True, exist_ok=True)

    with open(audit_file, 'a', encoding='utf-8') as f:
        f.write(f"\n{'='*80}\n")
        f.write(f"Conversion Run: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"{'='*80}\n\n")
        for entry in AUDIT_LOG:
            f.write(f"[{entry['timestamp']}] {entry['action']} - {entry['file']}\n")
            f.write(f"  Status: {entry['status']}\n")
            if entry['details']:
                f.write(f"  Details: {entry['details']}\n")
            f.write("\n")

def find_markdown_files(root_dir: Path) -> List[Path]:
    """Find all Markdown files in the repository."""
    md_files = []
    # When scanning from JARVIS root, skip Automation/ so we don't convert HOW-TO/docs by mistake
    skip_automation = (root_dir.resolve() == ROOT_DIR.resolve())
    for path in root_dir.rglob('*.md'):
        # Skip excluded directories
        should_exclude = False
        for excluded in EXCLUDE_DIRS:
            if excluded in str(path):
                path_str = str(path)
                if f'/{excluded}/' in path_str or path_str.endswith(f'/{excluded}') or path_str.startswith(f'{excluded}/'):
                    should_exclude = True
                    break
        if should_exclude:
            continue
        if skip_automation and 'Automation' in path.parts:
            continue
        md_files.append(path)
    return sorted(md_files)

def detect_process_flow_keywords(content: str) -> bool:
    """Detect if document describes a process flow."""
    keywords = [
        'workflow', 'process', 'procedure', 'step-by-step', 'steps:',
        'remediation', 'incident response', 'playbook', 'runbook',
        'architecture', 'flow diagram', 'data flow', 'sequence'
    ]
    content_lower = content.lower()
    return any(keyword in content_lower for keyword in keywords)

# ============================================================================
# MERMAID DIAGRAM HANDLING
# ============================================================================

def extract_mermaid_diagrams(md_content: str) -> List[Dict]:
    """Extract all Mermaid diagrams from Markdown content."""
    diagrams = []
    pattern = r'```mermaid\n(.*?)```'
    matches = re.finditer(pattern, md_content, re.DOTALL)

    for i, match in enumerate(matches):
        diagram_code = match.group(1).strip()
        diagrams.append({
            'index': i,
            'code': diagram_code,
            'start_pos': match.start(),
            'end_pos': match.end()
        })

    return diagrams


def trim_whitespace_from_png(img_path: Path, padding: int = 30) -> bool:
    """Trim excess whitespace from a rendered PNG, keeping *padding* px border.

    After rendering with a very tall Mermaid viewport the resulting PNG has a
    lot of blank space beneath the actual diagram.  Trimming ensures the
    embedded Word image uses the real content area only.
    """
    try:
        with PILImage.open(str(img_path)) as img:
            if img.mode != "RGB":
                img = img.convert("RGB")
            bg = PILImage.new("RGB", img.size, (255, 255, 255))
            diff = ImageChops.difference(img, bg)
            bbox = diff.getbbox()
            if bbox:
                # Expand by padding, clamp to image bounds
                left   = max(0, bbox[0] - padding)
                upper  = max(0, bbox[1] - padding)
                right  = min(img.width,  bbox[2] + padding)
                lower  = min(img.height, bbox[3] + padding)
                cropped = img.crop((left, upper, right, lower))
                cropped.save(str(img_path))
                return True
        return False
    except Exception:
        return False


def get_smart_image_width(img_path: Path) -> float:
    """Calculate appropriate image width based on actual PNG dimensions.

    Constrains images to fit within WORD_IMAGE_MAX_WIDTH x WORD_IMAGE_MAX_HEIGHT
    while preserving aspect ratio.  After trim_whitespace_from_png the image
    dimensions match the real content, so aspect-ratio math is reliable.
    """
    try:
        with PILImage.open(str(img_path)) as img:
            px_w, px_h = img.size
            aspect = px_w / px_h if px_h > 0 else 1.0

            # Start with max width, calculate resulting height
            width = WORD_IMAGE_MAX_WIDTH
            height = width / aspect

            # STRICT height enforcement: if too tall, scale down by height
            if height > WORD_IMAGE_MAX_HEIGHT:
                height = WORD_IMAGE_MAX_HEIGHT
                width = height * aspect

            # Pie charts are roughly square – keep them moderate
            if 0.7 < aspect < 1.4 and px_h > 400:
                width = min(width, 4.0)  # slightly bigger than before (3.5)
                height = width / aspect
                if height > WORD_IMAGE_MAX_HEIGHT:
                    height = WORD_IMAGE_MAX_HEIGHT
                    width = height * aspect

            # Ensure minimum reasonable width
            width = max(width, 1.5)

            # Final height check – absolute cap
            final_height = width / aspect
            if final_height > WORD_IMAGE_MAX_HEIGHT:
                width = WORD_IMAGE_MAX_HEIGHT * aspect

            return min(width, WORD_IMAGE_MAX_WIDTH)
    except Exception:
        return WORD_IMAGE_MAX_WIDTH


def extract_mermaid_title(diagram_code: str) -> str:
    """Extract a human-readable title from Mermaid diagram code."""
    # Try explicit title directives:  pie title Foo, title Foo, etc.
    m = re.search(r'\btitle\s+(.+)', diagram_code, re.IGNORECASE)
    if m:
        return m.group(1).strip()
    # Fall back to diagram type
    first_line = diagram_code.strip().split('\n')[0].strip().lower()
    if first_line.startswith('pie'):
        return "Pie Chart"
    if first_line.startswith('flowchart') or first_line.startswith('graph'):
        return "Architecture Diagram"
    if first_line.startswith('sequencediagram'):
        return "Sequence Diagram"
    if first_line.startswith('xychart'):
        return "Chart"
    return "Diagram"


def render_mermaid_diagram(diagram_code: str, output_path: Path, retry_count: int = 2) -> bool:
    """Render Mermaid diagram to PNG using mermaid-cli with retry logic.

    After a successful render the PNG is trimmed of whitespace so the
    resulting image tightly wraps the actual diagram content.
    """
    for attempt in range(retry_count + 1):
        try:
            # Try npx first (preferred)
            result = subprocess.run(
                ['npx', '--yes', '@mermaid-js/mermaid-cli', '-i', '-', '-o', str(output_path),
                 '-w', str(MERMAID_WIDTH), '-H', str(MERMAID_HEIGHT), '-b', MERMAID_BACKGROUND,
                 '-s', '2'],  # scale factor for high-DPI
                input=diagram_code,
                text=True,
                capture_output=True,
                timeout=MERMAID_TIMEOUT
            )
            if result.returncode == 0 and output_path.exists():
                trim_whitespace_from_png(output_path)
                return True

            # Try global mmdc
            result = subprocess.run(
                ['mmdc', '-i', '-', '-o', str(output_path),
                 '-w', str(MERMAID_WIDTH), '-H', str(MERMAID_HEIGHT), '-b', MERMAID_BACKGROUND,
                 '-s', '2'],
                input=diagram_code,
                text=True,
                capture_output=True,
                timeout=MERMAID_TIMEOUT
            )
            if result.returncode == 0 and output_path.exists():
                trim_whitespace_from_png(output_path)
                return True

        except subprocess.TimeoutExpired:
            if attempt < retry_count:
                print(f"    Timeout on attempt {attempt + 1}/{retry_count + 1}, retrying...", file=sys.stderr)
                time.sleep(2)
                continue
            else:
                print(f"    ERROR: Timeout rendering mermaid diagram after {retry_count + 1} attempts: {output_path}", file=sys.stderr)
                log_audit("RENDER_MERMAID", output_path, "FAILED", f"Timeout after {retry_count + 1} attempts")
                return False
        except FileNotFoundError:
            print("    ERROR: mermaid-cli not found. Install: npm install -g @mermaid-js/mermaid-cli", file=sys.stderr)
            log_audit("RENDER_MERMAID", output_path, "FAILED", "mermaid-cli not found")
            return False
        except Exception as e:
            print(f"    ERROR: Failed to render diagram: {e}", file=sys.stderr)
            log_audit("RENDER_MERMAID", output_path, "FAILED", str(e))
            return False

    return False

# ============================================================================
# MARKDOWN PARSING
# ============================================================================

def parse_markdown_table(lines: List[str], start_idx: int) -> Tuple[List[List[str]], int]:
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

def sanitize_text(text: str) -> str:
    """Sanitize text: convert literal \\n to actual newlines, clean up formatting."""
    if not text:
        return text
    # Replace literal \n (two-char sequence backslash + n) with actual newline
    text = text.replace('\\n', '\n')
    # Replace literal \t with actual tab
    text = text.replace('\\t', '\t')
    # Replace literal \r with nothing
    text = text.replace('\\r', '')
    return text

def add_text_with_linebreaks(paragraph, text: str, bold: bool = False, italic: bool = False,
                              font_name: str = None, font_size=None, font_color=None):
    """Add text to a paragraph, converting \\n to Word line breaks."""
    text = sanitize_text(text)
    parts = text.split('\n')
    for idx, part in enumerate(parts):
        run = paragraph.add_run(part)
        if bold:
            run.bold = True
        if italic:
            run.italic = True
        if font_name:
            run.font.name = font_name
        if font_size:
            run.font.size = font_size
        if font_color:
            run.font.color.rgb = font_color
        if idx < len(parts) - 1:
            run.add_break()

def add_table_to_doc(doc: Document, rows: List[List[str]]):
    """Add a table to Word document from parsed rows."""
    if not rows or len(rows) < 2:
        return
    if not rows[0]:
        return  # avoid list index out of range on malformed tables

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
                cell_text = sanitize_text(cell_text.strip())

                # Clear default text and use our linebreak-aware method
                table.rows[i].cells[j].text = ''
                para = table.rows[i].cells[j].paragraphs[0]
                add_text_with_linebreaks(para, cell_text,
                                         bold=(i == 0),
                                         font_color=WORD_HEADING_COLOR if i == 0 else None)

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

# ============================================================================
# MARKDOWN TO WORD CONVERSION
# ============================================================================

def markdown_to_word(md_file: Path, output_file: Path, mermaid_images: Dict[int, Path] = None,
                     diagram_titles: Dict[int, str] = None) -> bool:
    """Convert Markdown file to Word document."""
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

        # Rule 13: Extract repository information
        repo_info = extract_repo_info_from_md_content(md_content, md_file)

        # Add title from first heading or filename
        lines = md_content.split('\n')
        title = md_file.stem.replace('_', ' ').replace('-', ' ').title()
        for line in lines[:10]:
            if line.startswith('# '):
                title = line[2:].strip()
                break

        # Rule 13: Set core document properties with repository information
        if repo_info:
            doc.core_properties.title = f"{repo_info['repo']} Security Assessment"
            doc.core_properties.subject = f"Repository: {repo_info['full_name']}"
            doc.core_properties.keywords = f"{repo_info['url']}, JARVIS, Security Assessment, NIST CSF 2.0"
            doc.core_properties.comments = f"GitHub: {repo_info['url']} | Assessment: {repo_info['assessment_date']} | Generated from {md_file.name}"
        else:
            doc.core_properties.title = title
            doc.core_properties.subject = f"Documentation - {title}"
            doc.core_properties.keywords = "JARVIS, Documentation, NIST CSF 2.0"
            doc.core_properties.comments = f"Generated from {md_file.name}"
        
        doc.core_properties.author = "JARVIS (J.A.R.V.I.S.)"
        doc.core_properties.category = "Security Assessment" if repo_info else "Documentation"
        doc.core_properties.created = datetime.now()
        doc.core_properties.modified = datetime.now()
        doc.core_properties.last_modified_by = "JARVIS (J.A.R.V.I.S.)"
        doc.core_properties.revision = 1

        heading = doc.add_heading(title, 0)
        heading.alignment = WD_ALIGN_PARAGRAPH.CENTER

        # Rule 13: Add repository information header if available
        if repo_info:
            repo_section = doc.add_heading('Repository Information', level=1)
            repo_table = doc.add_table(rows=4, cols=2)
            repo_table.style = 'Light Grid Accent 1'
            
            cells = repo_table.rows[0].cells
            cells[0].text = 'Repository'
            cells[1].text = repo_info['full_name']
            
            cells = repo_table.rows[1].cells
            cells[0].text = 'GitHub URL'
            cells[1].text = repo_info['url']
            
            cells = repo_table.rows[2].cells
            cells[0].text = 'Assessment Date'
            cells[1].text = repo_info['assessment_date']
            
            cells = repo_table.rows[3].cells
            cells[0].text = 'JARVIS Project'
            cells[1].text = md_file.parent.name
            
            doc.add_paragraph()  # Add spacing

        # Add metadata footer
        if repo_info:
            doc.add_paragraph(f"Repository: {repo_info['full_name']} | Assessment: {repo_info['assessment_date'][:10]} | JARVIS Framework")
        else:
            doc.add_paragraph(f"Source: {md_file.name}")
            doc.add_paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            doc.add_paragraph("Framework: NIST CSF 2.0")
        doc.add_paragraph()

        # Process content line by line
        in_code_block = False
        code_block_lines = []
        in_mermaid_block = False
        mermaid_index = 0
        lines = md_content.split('\n')
        i = 0

        while i < len(lines):
            line = lines[i]

            # Handle mermaid diagrams
            if line.strip() == '```mermaid':
                in_mermaid_block = True
                i += 1
                continue
            elif in_mermaid_block and line.strip() == '```':
                in_mermaid_block = False
                # Insert rendered image if available
                if mermaid_images and mermaid_index in mermaid_images:
                    img_path = mermaid_images[mermaid_index]
                    if img_path.exists():
                        # Add diagram caption (use extracted title when available)
                        fig_title = (diagram_titles or {}).get(mermaid_index, "Diagram")
                        caption = doc.add_paragraph(f"Figure {mermaid_index + 1}: {fig_title}")
                        caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
                        if caption.runs:
                            caption.runs[0].font.italic = True
                            caption.runs[0].font.size = Pt(10)

                        # Add image with smart sizing
                        img_width = get_smart_image_width(img_path)
                        paragraph = doc.add_paragraph()
                        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
                        run = paragraph.add_run()
                        run.add_picture(str(img_path), width=Inches(img_width))

                        doc.add_paragraph()  # Spacing after diagram
                mermaid_index += 1
                i += 1
                continue
            elif in_mermaid_block:
                i += 1
                continue

            # Handle code blocks
            if line.strip().startswith('```'):
                if in_code_block:
                    # End code block
                    code_text = '\n'.join(code_block_lines)
                    para = doc.add_paragraph(style='Intense Quote')
                    add_text_with_linebreaks(para, code_text, font_name='Courier New', font_size=Pt(9))
                    in_code_block = False
                    code_block_lines = []
                else:
                    # Start code block
                    in_code_block = True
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
                doc.add_heading(sanitize_text(line[2:].strip()), level=1)
            elif line.startswith('## '):
                doc.add_heading(sanitize_text(line[3:].strip()), level=2)
            elif line.startswith('### '):
                doc.add_heading(sanitize_text(line[4:].strip()), level=3)
            elif line.startswith('#### '):
                doc.add_heading(sanitize_text(line[5:].strip()), level=4)
            elif line.startswith('##### '):
                doc.add_heading(sanitize_text(line[6:].strip()), level=5)
            elif line.startswith('###### '):
                doc.add_heading(sanitize_text(line[7:].strip()), level=6)
            # Handle lists
            elif line.strip().startswith('- ') or line.strip().startswith('* '):
                list_text = sanitize_text(line.strip()[2:])
                para = doc.add_paragraph(style='List Bullet')
                add_text_with_linebreaks(para, list_text)
            elif re.match(r'^\d+\.\s', line):
                list_text = sanitize_text(re.sub(r'^\d+\.\s', '', line))
                para = doc.add_paragraph(style='List Number')
                add_text_with_linebreaks(para, list_text)
            # Handle horizontal rules
            elif line.strip() == '---' or line.strip() == '***':
                paragraph = doc.add_paragraph()
                paragraph.add_run('_' * 80)
            # Handle markdown images ![alt](path) — embed Figma/FigJam or other PNGs
            elif line.strip().startswith('!['):
                img_match = re.match(r'!\[([^\]]*)\]\(([^)]+)\)', line.strip())
                if img_match:
                    alt_text, img_path_str = img_match.group(1), img_match.group(2)
                    img_path = (md_file.parent / img_path_str).resolve()
                    if img_path.exists() and img_path.suffix.lower() in ('.png', '.jpg', '.jpeg', '.gif'):
                        caption = doc.add_paragraph(alt_text or "Figure")
                        caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
                        if caption.runs:
                            caption.runs[0].font.italic = True
                            caption.runs[0].font.size = Pt(10)
                        img_width = get_smart_image_width(img_path)
                        paragraph = doc.add_paragraph()
                        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
                        run = paragraph.add_run()
                        run.add_picture(str(img_path), width=Inches(img_width))
                        doc.add_paragraph()
                    # If image missing, skip (user can add PNG later and re-run)
            # Handle regular paragraphs
            elif line.strip():
                para = doc.add_paragraph()
                add_text_with_linebreaks(para, sanitize_text(line.strip()))

            i += 1

        # Save document
        doc.save(output_file)
        log_audit("CONVERT_TO_WORD", md_file, "SUCCESS", f"Output: {output_file}")
        return True
    except Exception as e:
        print(f"    ERROR: Failed to convert {md_file} to Word: {e}", file=sys.stderr)
        log_audit("CONVERT_TO_WORD", md_file, "FAILED", str(e))
        return False

# ============================================================================
# MAIN PROCESSING
# ============================================================================

def process_markdown_file(md_file: Path) -> Tuple[bool, str]:
    """Process a single Markdown file: extract mermaid, render, convert to Word."""
    print(f"  Processing: {md_file.name}")

    # Read markdown content
    with open(md_file, 'r', encoding='utf-8') as f:
        md_content = f.read()

    # Detect if document describes a process flow
    has_process_flow = detect_process_flow_keywords(md_content)

    # Extract mermaid diagrams and their titles
    diagrams = extract_mermaid_diagrams(md_content)

    # Warn if process flow but no mermaid diagram
    if has_process_flow and not diagrams:
        print("    ⚠️  WARNING: Process flow detected but no mermaid diagram found")
        log_audit("PROCESS_FLOW_CHECK", md_file, "WARNING", "Process flow detected but no mermaid diagram")

    # Build title map for captions
    diagram_titles: Dict[int, str] = {}
    for d in diagrams:
        diagram_titles[d['index']] = extract_mermaid_title(d['code'])

    # Render mermaid diagrams - place in same directory as source MD file
    mermaid_images = {}
    if diagrams:
        md_dir = md_file.parent
        diagram_dir = md_dir / "mermaid_images"
        diagram_dir.mkdir(parents=True, exist_ok=True)

        for diagram in diagrams:
            diagram_path = diagram_dir / f"{md_file.stem}_diagram_{diagram['index']}.png"
            print(f"    Rendering mermaid diagram {diagram['index'] + 1}/{len(diagrams)}...", end=' ')
            if render_mermaid_diagram(diagram['code'], diagram_path):
                mermaid_images[diagram['index']] = diagram_path
                print("✓")
                log_audit("RENDER_MERMAID", diagram_path, "SUCCESS", f"Diagram {diagram['index']} for {md_file.name}")
            else:
                print("✗")

    # Convert to Word - place in same directory as source MD file
    md_dir = md_file.parent
    
    # Rule 13: Extract repository info for filename
    with open(md_file, 'r', encoding='utf-8') as f:
        md_content = f.read()
    repo_info = extract_repo_info_from_md_content(md_content, md_file)
    
    if repo_info and ('Security-Assessment' in md_file.stem or 'Comprehensive' in md_file.stem):
        # Rule 13: Use repository-aware naming for assessment documents
        date_str = datetime.now().strftime('%Y%m%d')
        word_filename = f"{repo_info['owner'].upper()}-{repo_info['repo']}-Security-Assessment-{date_str}.docx"
    else:
        word_filename = f"{md_file.stem}.docx"
    
    word_file = md_dir / word_filename

    if markdown_to_word(md_file, word_file, mermaid_images, diagram_titles):
        print(f"    ✓ Converted to Word: {word_file.name}")
        return True, str(word_file)
    else:
        print("    ✗ Failed to convert")
        return False, f"Failed to convert {md_file}"

def main():
    """Main function to process all Markdown files."""
    parser = argparse.ArgumentParser(
        description="JARVIS Universal Markdown to Word with high-resolution Mermaid (1920x1080) embedding."
    )
    parser.add_argument(
        "--path",
        type=str,
        default=None,
        help="Root directory to scan for Markdown files (default: JARVIS root). Use for project folders, e.g. ~/Cursor_Projects/Projects/MS_Purview_Project",
    )
    args = parser.parse_args()

    root_dir = Path(args.path).resolve() if args.path else ROOT_DIR

    print("=" * 80)
    print("JARVIS Universal Markdown to Word Converter v2.0")
    print("With High-Resolution Mermaid Diagram Rendering (1920x1080)")
    print("=" * 80)
    print("Author: Augustine Jolliffe, AI Security Engineer")
    print("Organization: Candescent Financial Services")
    print("Framework: NIST CSF 2.0")
    print("=" * 80)
    print(f"Root directory: {root_dir}")
    print()

    start_time = time.time()

    # Find all markdown files
    print("Scanning for Markdown files...")
    md_files = find_markdown_files(root_dir)
    print(f"Found {len(md_files)} Markdown files to process\n")

    # Process each file with progress reporting
    success_count = 0
    fail_count = 0
    total_files = len(md_files)

    for idx, md_file in enumerate(md_files, 1):
        # Progress indicator
        progress_pct = (idx * 100) // total_files
        print(f"\n[{idx}/{total_files}] ({progress_pct}%)")

        try:
            success, message = process_markdown_file(md_file)
            if success:
                success_count += 1
            else:
                fail_count += 1
        except KeyboardInterrupt:
            print("\n\n⚠️  Conversion interrupted by user")
            break
        except Exception as e:
            fail_count += 1
            print(f"    ✗ ERROR: {e}", file=sys.stderr)
            log_audit("PROCESS_FILE", md_file, "FAILED", str(e))

    # Summary
    elapsed_time = time.time() - start_time
    print("\n" + "=" * 80)
    print("Conversion Summary")
    print("=" * 80)
    print(f"Total files:     {total_files}")
    print(f"✓ Successful:    {success_count}")
    print(f"✗ Failed:        {fail_count}")
    print(f"Time elapsed:    {elapsed_time:.2f} seconds")
    print("\nWord documents and Mermaid images saved alongside their source MD files")
    print("=" * 80)

    # Save audit log (always to JARVIS Automation for compliance)
    save_audit_log()
    print(f"\n✓ Audit log saved to: {ROOT_DIR / 'Automation' / 'conversion_audit_log.txt'}")

if __name__ == '__main__':
    main()
