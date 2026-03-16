#!/usr/bin/env python3
"""
Extract FFIEC Booklet Section Numbers from PDFs
Extracts table of contents and section/subsection numbers from FFIEC PDF booklets

Usage:
    python3 extract_ffiec_sections.py <pdf_path> [--output <output_file>]

Requirements:
    pip install pypdf2 pdfplumber

Created: 2026-01-09
Author: JARVIS
"""

import sys
import re
import argparse
from pathlib import Path
from typing import List, Dict

def extract_with_pypdf2(pdf_path: str) -> List[str]:
    """Extract text using PyPDF2"""
    try:
        from PyPDF2 import PdfReader
        reader = PdfReader(pdf_path)
        pages = []
        for page in reader.pages:
            pages.append(page.extract_text())
        return pages
    except ImportError:
        print("PyPDF2 not installed. Install with: pip install pypdf2")
        return []
    except Exception as e:
        print(f"Error extracting with PyPDF2: {e}")
        return []

def extract_with_pdfplumber(pdf_path: str) -> List[str]:
    """Extract text using pdfplumber (better for tables)"""
    try:
        import pdfplumber
        pages = []
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                pages.append(page.extract_text())
        return pages
    except ImportError:
        print("pdfplumber not installed. Install with: pip install pdfplumber")
        return []
    except Exception as e:
        print(f"Error extracting with pdfplumber: {e}")
        return []

def find_table_of_contents(pages: List[str]) -> List[str]:
    """Find table of contents section"""
    toc_pages = []
    in_toc = False

    for i, page in enumerate(pages):
        page_lower = page.lower()
        # Look for TOC indicators
        if any(indicator in page_lower for indicator in ['table of contents', 'contents', 'section a', 'section b', 'section c']):
            in_toc = True
            toc_pages.append(f"=== Page {i+1} ===\n{page}")
        elif in_toc and re.search(r'section [a-z]', page_lower, re.IGNORECASE):
            toc_pages.append(f"=== Page {i+1} ===\n{page}")
        elif in_toc and not re.search(r'section|subsection|chapter', page_lower, re.IGNORECASE):
            # End of TOC
            break

    return toc_pages

def extract_section_numbers(text: str) -> List[Dict[str, str]]:
    """Extract section and subsection numbers from text"""
    sections = []

    # Pattern for Section A, Section B, etc.
    section_pattern = r'Section\s+([A-Z])\s*[:\-]?\s*(.+?)(?=Section\s+[A-Z]|$)'
    matches = re.finditer(section_pattern, text, re.IGNORECASE | re.DOTALL)

    for match in matches:
        section_letter = match.group(1)
        section_text = match.group(2).strip()

        # Extract subsection numbers (e.g., B.2.1, B.2.2)
        subsection_pattern = r'([A-Z]\.\d+(?:\.\d+)?)\s*[:\-]?\s*(.+?)(?=[A-Z]\.\d+|$)'
        subsections = re.finditer(subsection_pattern, section_text, re.IGNORECASE)

        section_data = {
            'section': f'Section {section_letter}',
            'title': section_text.split('\n')[0][:100],  # First line, truncated
            'subsections': []
        }

        for sub_match in subsections:
            section_data['subsections'].append({
                'number': sub_match.group(1),
                'title': sub_match.group(2).strip()[:200]
            })

        sections.append(section_data)

    return sections

def find_specific_topics(sections: List[Dict], topics: List[str]) -> List[Dict]:
    """Find sections matching specific topics"""
    matches = []

    for section in sections:
        section_text = f"{section['section']} {section['title']}".lower()

        for topic in topics:
            if topic.lower() in section_text:
                matches.append({
                    'topic': topic,
                    'section': section['section'],
                    'title': section['title'],
                    'subsections': section['subsections']
                })
                break

        # Check subsections
        for sub in section['subsections']:
            sub_text = f"{sub['number']} {sub['title']}".lower()
            for topic in topics:
                if topic.lower() in sub_text and not any(m['topic'] == topic for m in matches):
                    matches.append({
                        'topic': topic,
                        'section': section['section'],
                        'subsection': sub['number'],
                        'title': sub['title']
                    })
                    break

    return matches

def main():
    parser = argparse.ArgumentParser(description='Extract FFIEC section numbers from PDF')
    parser.add_argument('pdf_path', help='Path to FFIEC PDF file')
    parser.add_argument('--output', '-o', help='Output file (default: stdout)')
    parser.add_argument('--toc-only', action='store_true', help='Extract only table of contents')
    parser.add_argument('--topics', nargs='+', help='Search for specific topics (e.g., "third-party" "service provider")')

    args = parser.parse_args()

    pdf_path = Path(args.pdf_path)
    if not pdf_path.exists():
        print(f"Error: PDF file not found: {pdf_path}")
        sys.exit(1)

    print(f"Extracting text from: {pdf_path}")

    # Try pdfplumber first (better for tables), fallback to PyPDF2
    pages = extract_with_pdfplumber(str(pdf_path))
    if not pages:
        print("Trying PyPDF2...")
        pages = extract_with_pypdf2(str(pdf_path))

    if not pages:
        print("Error: Could not extract text from PDF. Please install pdfplumber or pypdf2.")
        sys.exit(1)

    print(f"Extracted {len(pages)} pages")

    # Find table of contents
    toc_pages = find_table_of_contents(pages)

    if args.toc_only:
        output = '\n\n'.join(toc_pages)
    else:
        # Extract all text
        full_text = '\n\n'.join(pages)

        # Extract section numbers
        sections = extract_section_numbers(full_text)

        if args.topics:
            # Search for specific topics
            matches = find_specific_topics(sections, args.topics)
            output = "=== Topic Matches ===\n\n"
            for match in matches:
                output += f"Topic: {match['topic']}\n"
                output += f"Section: {match.get('section', 'N/A')}\n"
                if 'subsection' in match:
                    output += f"Subsection: {match['subsection']}\n"
                output += f"Title: {match.get('title', 'N/A')}\n\n"
        else:
            # Output all sections
            output = "=== Extracted Sections ===\n\n"
            for section in sections:
                output += f"{section['section']}: {section['title']}\n"
                for sub in section['subsections']:
                    output += f"  {sub['number']}: {sub['title'][:80]}...\n"
                output += "\n"

        # Add TOC pages
        output += "\n\n=== Table of Contents Pages ===\n\n"
        output += '\n\n'.join(toc_pages[:5])  # First 5 TOC pages

    # Write output
    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(output, encoding='utf-8')
        print(f"Output written to: {output_path}")
    else:
        print("\n" + "="*80)
        print(output)
        print("="*80)

if __name__ == '__main__':
    main()
