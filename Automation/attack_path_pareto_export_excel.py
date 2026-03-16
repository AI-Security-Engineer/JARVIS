#!/usr/bin/env python3
"""
Export Attack Path Pareto analysis to M365-compatible Excel.
Uses openpyxl per JARVIS report_generators pattern.
"""
from pathlib import Path
import sys

# Add Automation to path for import
sys.path.insert(0, str(Path(__file__).resolve().parent))
from attack_path_pareto_analysis import run_pareto

try:
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
except ImportError:
    print("pip install openpyxl required", file=sys.stderr)
    sys.exit(1)


def export_pareto_to_excel(csv_path: str | Path, output_xlsx: str | Path) -> bool:
    """Write Pareto summary and category table to Excel. Returns True on success."""
    result = run_pareto(csv_path)
    if result.get("error") or result["total"] == 0:
        return False

    wb = Workbook()
    if "Sheet" in wb.sheetnames:
        del wb["Sheet"]

    header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF", size=11)
    border = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin"),
    )

    # Summary sheet
    ws_sum = wb.create_sheet("Summary", 0)
    ws_sum.column_dimensions["A"].width = 22
    ws_sum.column_dimensions["B"].width = 18
    row = 1
    for key, val in [
        ("Total issues", result["total"]),
        ("Severity (CRITICAL)", result["severity"].get("CRITICAL", 0)),
        ("Platform (GCP)", result["platform"].get("GCP", 0)),
        ("Platform (Azure)", result["platform"].get("Azure", 0)),
    ]:
        ws_sum.cell(row=row, column=1, value=key)
        ws_sum.cell(row=row, column=2, value=val)
        ws_sum.cell(row=row, column=1).fill = header_fill
        ws_sum.cell(row=row, column=1).font = header_font
        ws_sum.cell(row=row, column=1).border = border
        ws_sum.cell(row=row, column=2).border = border
        row += 1

    # Category Counts sheet
    ws_cat = wb.create_sheet("Category Counts", 1)
    headers = ["Category", "Count", "%", "Cumulative %"]
    for c, h in enumerate(headers, 1):
        cell = ws_cat.cell(row=1, column=c, value=h)
        cell.fill = header_fill
        cell.font = header_font
        cell.border = border
        cell.alignment = Alignment(horizontal="center", wrap_text=True)
    ws_cat.column_dimensions["A"].width = 42
    ws_cat.column_dimensions["B"].width = 10
    ws_cat.column_dimensions["C"].width = 8
    ws_cat.column_dimensions["D"].width = 14
    for r, rec in enumerate(result["cumulative"], 2):
        ws_cat.cell(row=r, column=1, value=rec["category"])
        ws_cat.cell(row=r, column=2, value=rec["count"])
        ws_cat.cell(row=r, column=3, value=f"{rec['pct']}%")
        ws_cat.cell(row=r, column=4, value=f"{rec['cum_pct']}%")
        for c in range(1, 5):
            ws_cat.cell(row=r, column=c).border = border

    Path(output_xlsx).parent.mkdir(parents=True, exist_ok=True)
    wb.save(output_xlsx)
    return True


def main():
    if len(sys.argv) < 2:
        print("Usage: attack_path_pareto_export_excel.py <csv_path> [output.xlsx]", file=sys.stderr)
        sys.exit(1)
    csv_path = Path(sys.argv[1])
    output_xlsx = Path(sys.argv[2]) if len(sys.argv) >= 3 else csv_path.parent / "ATTACK-PATH-PARETO.xlsx"
    if export_pareto_to_excel(csv_path, output_xlsx):
        print(f"SUCCESS: {output_xlsx}")
        sys.exit(0)
    print("ERROR: Export failed", file=sys.stderr)
    sys.exit(1)


if __name__ == "__main__":
    main()
