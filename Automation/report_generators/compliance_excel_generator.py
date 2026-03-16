#!/usr/bin/env python3
"""
Compliance Gap Analysis Excel Generator
Uses JARVIS framework pattern for M365-compatible Excel generation
"""

from typing import List
from datetime import datetime
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
import os

def generate_compliance_excel(csv_files: List[str], output_file: str) -> str:
    """
    Generate M365-compatible Excel workbook from compliance CSV files

    Args:
        csv_files: List of CSV file paths to merge
        output_file: Output Excel file path

    Returns:
        Path to generated Excel file
    """

    # Read and merge all CSV files
    all_data = []
    for csv_file in csv_files:
        if os.path.exists(csv_file):
            # Use quotechar to handle commas in quoted fields
            df = pd.read_csv(csv_file, quotechar='"', escapechar='\\')
            all_data.append(df)
        else:
            print(f"Warning: {csv_file} not found")

    # Combine all dataframes
    merged_df = pd.concat(all_data, ignore_index=True)

    # Remove duplicates based on Client Requirement
    merged_df = merged_df.drop_duplicates(subset=['Client Requirement'], keep='first')

    # Sort by SPSRD Domain and then by Client Requirement
    merged_df = merged_df.sort_values(['SPSRD Domain', 'Client Requirement'])

    # Create workbook
    wb = Workbook()

    # Remove default sheet
    if 'Sheet' in wb.sheetnames:
        wb.remove(wb['Sheet'])

    # Create Summary sheet first
    summary_ws = wb.create_sheet('Summary', 0)

    # Create main data sheet
    data_ws = wb.create_sheet('Compliance Analysis', 1)

    # Style definitions
    header_fill = PatternFill(start_color='1F4E78', end_color='1F4E78', fill_type='solid')
    header_font = Font(bold=True, color='FFFFFF', size=11)
    aligned_fill = PatternFill(start_color='C6EFCE', end_color='C6EFCE', fill_type='solid')
    partial_gap_fill = PatternFill(start_color='FFEB9C', end_color='FFEB9C', fill_type='solid')
    gap_fill = PatternFill(start_color='FFC7CE', end_color='FFC7CE', fill_type='solid')
    border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )

    # Write headers to data sheet
    headers = list(merged_df.columns)
    for col_num, header in enumerate(headers, 1):
        cell = data_ws.cell(row=1, column=col_num)
        cell.value = header
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        cell.border = border

    # Write data rows
    for row_idx, (_, row) in enumerate(merged_df.iterrows(), start=2):
        status_value = row['Status']

        for col_idx, value in enumerate(row, start=1):
            cell = data_ws.cell(row=row_idx, column=col_idx)
            cell.value = value
            cell.border = border
            cell.alignment = Alignment(vertical='top', wrap_text=True)

            # Apply status-based coloring to Status column (column 5)
            if col_idx == 5:  # Status column
                if status_value == 'Aligned':
                    cell.fill = aligned_fill
                    cell.font = Font(bold=True, color='006100')
                elif status_value == 'Partial Gap':
                    cell.fill = partial_gap_fill
                    cell.font = Font(bold=True, color='9C5700')
                elif status_value == 'Gap':
                    cell.fill = gap_fill
                    cell.font = Font(bold=True, color='9C0006')

            # Center align confidence scores (column 6)
            if col_idx == 6:
                cell.alignment = Alignment(horizontal='center', vertical='center')

    # Adjust column widths
    column_widths = {
        'A': 45,  # Client Requirement
        'B': 20,  # SPSRD Domain
        'C': 18,  # Internal Document
        'D': 35,  # Section
        'E': 15,  # Status
        'F': 12,  # Confidence Score
        'G': 60   # Suggested Remediation
    }

    for col_letter, width in column_widths.items():
        data_ws.column_dimensions[col_letter].width = width

    # Set row height for header
    data_ws.row_dimensions[1].height = 30

    # Freeze the header row
    data_ws.freeze_panes = 'A2'

    # Build Summary Sheet
    summary_ws['A1'] = 'Compliance Gap Analysis Summary'
    summary_ws['A1'].font = Font(bold=True, size=16, color='1F4E78')
    summary_ws.merge_cells('A1:B1')

    row = 3
    summary_ws[f'A{row}'] = 'Total Requirements'
    summary_ws[f'B{row}'] = len(merged_df)
    row += 2

    # Status breakdown
    summary_ws[f'A{row}'] = 'Status Breakdown'
    summary_ws[f'A{row}'].font = Font(bold=True, size=12, color='1F4E78')
    row += 1

    status_counts = merged_df['Status'].value_counts()
    for status in ['Aligned', 'Partial Gap', 'Gap']:
        count = status_counts.get(status, 0)
        summary_ws[f'A{row}'] = status
        summary_ws[f'B{row}'] = count

        # Apply color coding
        if status == 'Aligned':
            summary_ws[f'B{row}'].fill = aligned_fill
        elif status == 'Partial Gap':
            summary_ws[f'B{row}'].fill = partial_gap_fill
        elif status == 'Gap':
            summary_ws[f'B{row}'].fill = gap_fill
        row += 1

    row += 1

    # Domain breakdown
    summary_ws[f'A{row}'] = 'Domain Breakdown'
    summary_ws[f'A{row}'].font = Font(bold=True, size=12, color='1F4E78')
    row += 1

    domain_counts = merged_df['SPSRD Domain'].value_counts().sort_index()
    for domain, count in domain_counts.items():
        summary_ws[f'A{row}'] = domain
        summary_ws[f'B{row}'] = count
        row += 1

    row += 1

    # Additional metrics
    summary_ws[f'A{row}'] = 'Average Confidence Score'
    summary_ws[f'B{row}'] = f"{merged_df['Confidence Score'].mean():.2f}"
    row += 2

    summary_ws[f'A{row}'] = 'Items Requiring Remediation'
    summary_ws[f'B{row}'] = len(merged_df[merged_df['Status'] != 'Aligned'])
    row += 2

    summary_ws[f'A{row}'] = 'Generated'
    summary_ws[f'B{row}'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Adjust summary column widths
    summary_ws.column_dimensions['A'].width = 35
    summary_ws.column_dimensions['B'].width = 20

    # Set active sheet to Summary
    wb.active = wb['Summary']

    # Save workbook
    wb.save(output_file)

    return output_file


if __name__ == '__main__':
    import sys

    if len(sys.argv) < 3:
        print("Usage: python compliance_excel_generator.py <output_file> <csv_file1> [csv_file2] ...")
        sys.exit(1)

    output_file = sys.argv[1]
    csv_files = sys.argv[2:]

    result = generate_compliance_excel(csv_files, output_file)
    print(f"✓ Excel file created: {result}")
