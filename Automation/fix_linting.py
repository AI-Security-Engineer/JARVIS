#!/usr/bin/env python3
"""
Fix linting issues in markdown file
"""
import re

def fix_linting(content):
    """Fix common markdown linting issues"""

    # Fix: Add blank lines before headings (but preserve document structure)
    # Don't add before first heading
    lines = content.split('\n')
    fixed_lines = []

    for i, line in enumerate(lines):
        # Add blank line before headings (except first line)
        if re.match(r'^##+ ', line) and i > 0:
            # Check if previous line is not blank and not a heading
            if i > 0 and lines[i-1].strip() and not re.match(r'^##+ ', lines[i-1]):
                fixed_lines.append('')

        fixed_lines.append(line)

        # Add blank line after headings if next line is not blank and not a heading
        if re.match(r'^##+ ', line) and i < len(lines) - 1:
            next_line = lines[i+1] if i+1 < len(lines) else ''
            if next_line.strip() and not re.match(r'^(##+ |[-*] |\d+\. |-{3,})', next_line):
                fixed_lines.append('')

    content = '\n'.join(fixed_lines)

    # Fix: Remove trailing punctuation from headings
    content = re.sub(r'^(##+ .+):$', r'\1', content, flags=re.MULTILINE)

    # Fix: Add blank lines around lists
    content = re.sub(r'([^\n])\n([-*] |\d+\. )', r'\1\n\n\2', content)
    content = re.sub(r'([-*] .+|\d+\. .+)\n([^\n\s\-*])', r'\1\n\n\2', content)

    # Fix: Add blank lines around code blocks
    content = re.sub(r'([^\n`])\n(```)', r'\1\n\n\2', content)
    content = re.sub(r'(```)\n([^\n`])', r'\1\n\n\2', content)

    # Fix: Add language to code blocks without language
    content = re.sub(r'```\n([^`]+)\n```', r'```text\n\1\n```', content)

    # Fix: Fix bare URLs (wrap in angle brackets)
    content = re.sub(r'https://([^\s\)]+)(?![\)])', r'<https://\1>', content)

    # Fix: Remove multiple consecutive blank lines (max 2)
    content = re.sub(r'\n{3,}', r'\n\n', content)

    # Fix: Fix ordered list numbering (reset to 1, 2, 3...)
    lines = content.split('\n')
    fixed_lines = []
    list_counter = 0
    in_list = False

    for line in lines:
        if re.match(r'^\d+\. ', line):
            if not in_list:
                list_counter = 1
                in_list = True
            line = re.sub(r'^\d+\. ', f'{list_counter}. ', line)
            list_counter += 1
        else:
            if in_list and not re.match(r'^(\s+[-*] |\s+\d+\. |\s*$)', line):
                in_list = False
                list_counter = 0

        fixed_lines.append(line)

    content = '\n'.join(fixed_lines)

    return content

if __name__ == '__main__':
    file_path = 'Shared-Outputs/jarvis-cursor-rules-mcp-analysis.md'

    with open(file_path, 'r') as f:
        content = f.read()

    fixed_content = fix_linting(content)

    with open(file_path, 'w') as f:
        f.write(fixed_content)

    print(f'Fixed linting issues in {file_path}')
