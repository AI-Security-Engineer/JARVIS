#!/usr/bin/env python3
"""
JARVIS Session Rules — Programmatic rule checklist for every session.

Run at the START of every Cursor/Claude session so the model sees the same
critical rules every time and is less likely to forget or neglect them.
Output can be pasted into chat or written to a file and @-mentioned.

Usage:
    python3 Automation/jarvis-session-rules.py
    python3 Automation/jarvis-session-rules.py --output .cursor/SESSION-START-RULES.md
    python3 Automation/jarvis-session-rules.py --no-rich   # plain text
"""

import argparse
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
JARVIS_ROOT = SCRIPT_DIR.parent
RULES_DIR = JARVIS_ROOT / ".cursor" / "rules"

try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False

# Critical rules to enforce every session (order matters).
# id = rule file stem (e.g. 00-pre-session-protocol -> "00")
# one_liner = mandatory checklist item derived from the rule.
SESSION_RULES = [
    ("00", "Pre-Session Protocol", "Load .cursor/session-context.md and handoff if set. Run tool bootstrap and capability discovery. STATE discovery results explicitly. Check existing capabilities before creating anything."),
    ("01", "Framework-First", "Use jarvis_* tools, existing Automation/ scripts, and MCP Harness profiles before writing new code. Never recreate what exists."),
    ("02", "Backup Before Changes", "Run jarvis-backup-manager.py --backup-personal before modifying Automation/, jarvis-mcp-server/, Integrations/, or .cursorrules."),
    ("03", "Project File Organization", "Save project files to ~/Cursor_Projects/Projects/{Project-Name}/. Never use JARVIS/Projects/ or root. Verify path before saving."),
    ("06", "Validation Before Claim", "Do NOT present findings, approval status, severity counts, or recommendations without a validation receipt or inline source+observed. Run validation workflow before any claim."),
    ("20", "Scope Completion", "User defines 'done'. Do not reduce scope, declare partial completion as success, or abandon work without asking. When blocked: report gap, propose path to 100%, ask."),
    ("11", "Redact Tokens", "Never log or commit credentials, API keys, or secrets. Redact in logs. Use jarvis-credentials/credentials.env only."),
]

# Optional rules (shown after critical)
OPTIONAL_RULES = [
    ("04", "Security Scan Pipeline", "Use run-assessment-scan.sh or run-security-scan-pipeline.py with --project-folder. Prefer scripted entry point."),
    ("12", "Report Standards", "Compliance mapping mandatory. Minimum diagrams per report. Use jarvis_convert_to_word, jarvis_create_compliant_documentation."),
]


def get_rule_path(rule_id: str) -> Path | None:
    """Resolve .cursor/rules/<nn>-*.md by numeric id."""
    if not RULES_DIR.is_dir():
        return None
    for f in RULES_DIR.glob("*.md"):
        if f.stem.startswith(f"{rule_id}-") or f.stem == rule_id:
            return f
    return None


def build_checklist_text() -> str:
    """Build plain-text checklist for pasting or file output."""
    lines = [
        "JARVIS Session Rules — Ensure these are satisfied before responding.",
        "Run at session start: python3 Automation/jarvis-session-rules.py",
        "",
        "CRITICAL (every response):",
    ]
    for i, (rid, name, one_liner) in enumerate(SESSION_RULES, 1):
        path = get_rule_path(rid)
        path_str = path.relative_to(JARVIS_ROOT) if path and path.is_file() else f".cursor/rules/{rid}-*.md"
        lines.append(f"  {i}. [{rid}] {name}: {one_liner}")
        lines.append(f"     Full rule: {path_str}")
        lines.append("")
    lines.append("Optional (when relevant):")
    for rid, name, one_liner in OPTIONAL_RULES:
        path = get_rule_path(rid)
        path_str = path.relative_to(JARVIS_ROOT) if path and path.is_file() else f".cursor/rules/{rid}-*.md"
        lines.append(f"  - [{rid}] {name}: {one_liner}")
        lines.append(f"    Full rule: {path_str}")
    lines.append("")
    lines.append("Do not present findings/approval/severity without Rule 6 validation. Do not reduce scope without user approval (Rule 20).")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="JARVIS Session Rules checklist (run at session start)")
    parser.add_argument("--output", "-o", type=Path, help="Write checklist to this file (e.g. .cursor/SESSION-START-RULES.md)")
    parser.add_argument("--no-rich", action="store_true", help="Plain text output only")
    args = parser.parse_args()

    text = build_checklist_text()

    if args.output:
        out_path = args.output if args.output.is_absolute() else JARVIS_ROOT / args.output
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(text, encoding="utf-8")
        print(f"Wrote {out_path}", file=sys.stderr)
        # Also print to stdout so it can be piped
        print(text)
        return

    use_rich = RICH_AVAILABLE and not args.no_rich
    if use_rich:
        console = Console()
        table = Table(show_header=True, header_style="bold magenta", title="JARVIS Session Rules — Run at session start")
        table.add_column("#", style="dim", width=3)
        table.add_column("Rule", style="cyan", width=6)
        table.add_column("Name", style="white", width=22)
        table.add_column("Checklist item", style="green")
        for i, (rid, name, one_liner) in enumerate(SESSION_RULES, 1):
            table.add_row(str(i), rid, name, one_liner)
        console.print(Panel(table, border_style="yellow", title="CRITICAL — ensure before each response"))
        console.print("\n[dim]Optional when relevant:[/dim]")
        for rid, name, one_liner in OPTIONAL_RULES:
            console.print(f"  [cyan][{rid}][/cyan] {name}: [green]{one_liner}[/green]")
        console.print("\n[bold]Full rules:[/bold] .cursor/rules/<nn>-*.md")
        console.print("[dim]To save for @-mention: python3 Automation/jarvis-session-rules.py -o .cursor/SESSION-START-RULES.md[/dim]")
    else:
        print(text)


if __name__ == "__main__":
    main()
