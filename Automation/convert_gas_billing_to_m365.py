#!/usr/bin/env python3
"""
JARVIS: List GAS billing output paths. Framework-first: use existing tools for M365.

- Word: Use jarvis_convert_to_word (JARVIS MCP) on Shared-Outputs/gas-billing-summary-{timestamp}.md
- Excel: Written by assess_github_members_contributors_gas.py to Shared-Outputs/gas-billing-assessment-{timestamp}.xlsx

This script only lists existing gas-billing-* paths; it does not perform conversion.
"""

from pathlib import Path
import sys

JARVIS_ROOT = Path(__file__).resolve().parent.parent
OUT = JARVIS_ROOT / "Shared-Outputs"

if __name__ == "__main__":
    if not OUT.exists():
        print(f"Shared-Outputs not found: {OUT}", file=sys.stderr)
        sys.exit(1)
    xlsx = sorted(OUT.glob("gas-billing-assessment-*.xlsx"), key=lambda p: p.stat().st_mtime, reverse=True)
    md = sorted(OUT.glob("gas-billing-summary-*.md"), key=lambda p: p.stat().st_mtime, reverse=True)
    print("Excel (from assess_github_members_contributors_gas.py):")
    for p in xlsx:
        print(f"  {p}")
    if not xlsx:
        print("  (none — run assess_github_members_contributors_gas.py first)")
    print("\nWord: use JARVIS jarvis_convert_to_word on the summary .md (framework tool).")
    if md:
        print(f"  Summary .md: {md[0]}")
