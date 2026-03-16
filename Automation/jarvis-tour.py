#!/usr/bin/env python3
"""
JARVIS Framework Tour — TUI menu for learning JARVIS capabilities.

Runs from JARVIS root. Uses Documentation/Training/jarvis-tour-manifest.yaml.
Uses 'rich' for aligned tables, panels, and markdown when available; falls back
to plain text. Optional: --regen to run capability discovery; Quick path for
full tour in order; progress tracking.

Usage:
    python3 Automation/jarvis-tour.py
    python3 Automation/jarvis-tour.py --regen
    python3 Automation/jarvis-tour.py --no-rich   # force plain text
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

# JARVIS root: parent of Automation/
SCRIPT_DIR = Path(__file__).resolve().parent
JARVIS_ROOT = SCRIPT_DIR.parent

# Progress file under .cursor/
PROGRESS_FILE = JARVIS_ROOT / ".cursor" / "jarvis-tour-progress.json"
MANIFEST_PATH = JARVIS_ROOT / "Documentation" / "Training" / "jarvis-tour-manifest.yaml"
CAPABILITY_REPORT = JARVIS_ROOT / ".cursor" / "capability-report.json"

# Optional rich for tables, panels, markdown
try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich.markdown import Markdown
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False


def load_yaml():
    try:
        import yaml
    except ImportError:
        print("Error: PyYAML required. Install with: pip install PyYAML", file=sys.stderr)
        sys.exit(1)
    with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def read_file_excerpt(root: Path, path: str, section: str = None, lines_spec: str = None) -> str:
    """Read file under root; optionally extract a section or line range."""
    full = root / path.lstrip("/")
    if not full.is_file():
        return f"[File not found: {path}]\n"
    try:
        content = full.read_text(encoding="utf-8", errors="replace")
    except Exception as e:
        return f"[Error reading {path}: {e}]\n"
    if section:
        return _extract_section(content, section) or f"[Section not found: {section}]\n"
    if lines_spec:
        return _extract_lines(content, lines_spec)
    return "\n".join(content.splitlines()[:80]) + "\n\n[...]\n"


def _extract_section(content: str, section_title: str) -> str:
    """Extract markdown section by heading."""
    lines = content.splitlines()
    out = []
    in_section = False
    want = re.sub(r"^\d+\.\s*", "", section_title).strip()
    want_lower = want.lower()
    level = None
    for line in lines:
        m = re.match(r"^(#{2,6})\s+(.+)$", line.strip())
        if m:
            head_level = len(m.group(1))
            head_text = re.sub(r"^\d+\.\s*", "", m.group(2)).strip()
            head_lower = head_text.lower()
            if want_lower in head_lower or head_lower in want_lower:
                in_section = True
                level = head_level
                out.append(line)
                continue
            if in_section and head_level <= level:
                break
        if in_section:
            out.append(line)
    return "\n".join(out) + "\n" if out else ""


def _extract_lines(content: str, lines_spec: str) -> str:
    parts = lines_spec.strip().split("-")
    if len(parts) != 2:
        return "\n".join(content.splitlines()[:80]) + "\n"
    try:
        start = max(1, int(parts[0]))
        end = int(parts[1])
    except ValueError:
        return "\n".join(content.splitlines()[:80]) + "\n"
    line_list = content.splitlines()
    segment = line_list[start - 1 : end]
    return "\n".join(segment) + "\n"


def show_sources(root: Path, sources: list, label: str, *, use_rich: bool, console: "Console | None") -> None:
    """Print content from manifest sources (what_it_is or how_to_use)."""
    if not sources:
        if use_rich and console:
            console.print(Panel("[dim]No sources in manifest.[/dim]", title=label, border_style="dim"))
        else:
            print(f"\n{label}: No sources in manifest.\n")
        return
    if use_rich and console:
        for s in sources:
            path = s.get("path", "")
            section = s.get("section")
            lines = s.get("lines")
            text = read_file_excerpt(root, path, section=section, lines_spec=lines)
            content = Markdown(text + f"\n\n*Read more: {path}*")
            console.print(Panel(content, title=label, border_style="blue"))
        return
    print(f"\n{'='*60}\n{label}\n{'='*60}\n")
    for s in sources:
        path = s.get("path", "")
        section = s.get("section")
        lines = s.get("lines")
        text = read_file_excerpt(root, path, section=section, lines_spec=lines)
        print(text)
        print(f"  Read more: {path}\n")


def show_commands(commands: list, *, use_rich: bool, console: "Console | None") -> None:
    if not commands:
        return
    if use_rich and console:
        table = Table(show_header=True, header_style="bold cyan", box=None, padding=(0, 2))
        table.add_column("Commands / tools", style="green")
        for c in commands:
            table.add_row(c)
        console.print(table)
        return
    print("Commands / tools:\n")
    for c in commands:
        print(f"  • {c}\n")


def show_try_it(try_it: str, *, use_rich: bool, console: "Console | None") -> None:
    if not try_it:
        return
    if use_rich and console:
        console.print(Panel(try_it, title="Try it", border_style="green"))
        return
    print("Try it:\n")
    print(f"  {try_it}\n")


def module_submenu(manifest: dict, module: dict, root: Path, *, use_rich: bool, console: "Console | None") -> None:
    """Sub-menu for one module: What it is / How to use / Try it / Back."""
    while True:
        if use_rich and console:
            table = Table(show_header=False, box=None, padding=(0, 1))
            table.add_column("Key", style="cyan")
            table.add_column("Action", style="white")
            table.add_row("1", "What it is")
            table.add_row("2", "How to use it")
            table.add_row("3", "Try it")
            table.add_row("4", "Back to main menu")
            console.print(Panel(table, title=module["title"], border_style="yellow"))
        else:
            print(f"\n--- {module['title']} ---\n")
            print("  1) What it is")
            print("  2) How to use it")
            print("  3) Try it")
            print("  4) Back to main menu")
        try:
            choice = input("Choice [1-4]: ").strip() or "4"
        except (EOFError, KeyboardInterrupt):
            print("\nExiting.")
            sys.exit(0)
        if choice == "4":
            return
        if choice == "1":
            show_sources(root, module.get("what_it_is") or [], "What it is", use_rich=use_rich, console=console)
            show_commands(module.get("commands"), use_rich=use_rich, console=console)
        elif choice == "2":
            show_sources(root, module.get("how_to_use") or [], "How to use it", use_rich=use_rich, console=console)
            show_commands(module.get("commands"), use_rich=use_rich, console=console)
        elif choice == "3":
            if use_rich and console:
                console.print(Panel("Try it", title="Try it", border_style="green"))
            else:
                print("\n" + "=" * 60 + "\nTry it\n" + "=" * 60 + "\n")
            show_commands(module.get("commands"), use_rich=use_rich, console=console)
            show_try_it(module.get("try_it") or "", use_rich=use_rich, console=console)
        else:
            if use_rich and console:
                console.print("[red]Invalid choice.[/red]")
            else:
                print("Invalid choice.")
        input("Press Enter to continue...")


def quick_path(manifest: dict, root: Path, progress: dict, *, use_rich: bool, console: "Console | None") -> None:
    """Full tour in order: show 'What it is' for each module."""
    modules = manifest.get("modules") or []
    if use_rich and console:
        console.print(Panel(
            "Full tour in order (What it is only). Progress is saved after each module.",
            title="Quick path",
            border_style="cyan",
        ))
    else:
        print("\n" + "=" * 60)
        print("Quick path: Full tour in order (What it is only)")
        print("=" * 60)
    for i, mod in enumerate(modules, 1):
        if use_rich and console:
            console.print(Panel(f"[{i}/{len(modules)}] {mod['title']}", border_style="cyan"))
        else:
            print(f"\n[{i}/{len(modules)}] {mod['title']}")
            print("-" * 40)
        show_sources(root, mod.get("what_it_is") or [], "What it is", use_rich=use_rich, console=console)
        progress["visited"] = list(set(progress.get("visited", []) + [mod["id"]]))
        save_progress(progress)
        if i < len(modules):
            try:
                input("Press Enter for next module (or Ctrl+C to return to menu)...")
            except (EOFError, KeyboardInterrupt):
                print("\nReturning to main menu.")
                return
    if use_rich and console:
        console.print(Panel("Quick path complete. Returning to main menu.", border_style="green"))
    else:
        print("\nQuick path complete. Returning to main menu.")
    input("Press Enter to continue...")


def load_progress() -> dict:
    if not PROGRESS_FILE.is_file():
        return {"visited": [], "last_run": None}
    try:
        return json.loads(PROGRESS_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {"visited": [], "last_run": None}


def save_progress(progress: dict) -> None:
    import datetime
    progress["last_run"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    PROGRESS_FILE.parent.mkdir(parents=True, exist_ok=True)
    PROGRESS_FILE.write_text(json.dumps(progress, indent=2), encoding="utf-8")


def main_loop(manifest: dict, root: Path, *, use_rich: bool, console: "Console | None") -> None:
    modules = manifest.get("modules") or []
    progress = load_progress()
    while True:
        if use_rich and console:
            table = Table(title="JARVIS Framework Tour", show_header=True, header_style="bold magenta", box=None, padding=(0, 2))
            table.add_column("#", style="dim", width=4)
            table.add_column("Module", style="cyan")
            table.add_column("Description", style="dim")
            for i, mod in enumerate(modules, 1):
                table.add_row(str(i), mod["title"], mod.get("description", "")[:50] + "..." if len(mod.get("description", "")) > 50 else mod.get("description", ""))
            table.add_row(str(len(modules) + 1), "Quick path: Full tour in order", "", style="yellow")
            table.add_row(str(len(modules) + 2), "Quit", "", style="red")
            console.print(table)
            if progress.get("visited"):
                console.print(f"\n[dim]Progress: {len(progress['visited'])}/{len(modules)} modules visited[/dim]\n")
        else:
            print("\n" + "=" * 60)
            print("JARVIS Framework Tour")
            print("=" * 60)
            for i, mod in enumerate(modules, 1):
                print(f"  {i:2}) {mod['title']}")
            print(f"  {len(modules)+1:2}) Quick path: Full tour in order")
            print(f"  {len(modules)+2:2}) Quit")
            if progress.get("visited"):
                print(f"\n  Progress: {len(progress['visited'])}/{len(modules)} modules visited")
        try:
            raw = input("\nChoice: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye.")
            sys.exit(0)
        if not raw:
            continue
        try:
            choice = int(raw)
        except ValueError:
            if use_rich and console:
                console.print("[red]Enter a number.[/red]")
            else:
                print("Enter a number.")
            continue
        if choice == len(modules) + 2:
            print("Bye.")
            sys.exit(0)
        if choice == len(modules) + 1:
            quick_path(manifest, root, progress, use_rich=use_rich, console=console)
            continue
        if 1 <= choice <= len(modules):
            mod = modules[choice - 1]
            progress["visited"] = list(set(progress.get("visited", []) + [mod["id"]]))
            save_progress(progress)
            module_submenu(manifest, mod, root, use_rich=use_rich, console=console)
        else:
            if use_rich and console:
                console.print("[red]Invalid choice.[/red]")
            else:
                print("Invalid choice.")


def run_capability_discovery() -> bool:
    cmd = [
        sys.executable,
        str(JARVIS_ROOT / "Automation" / "capability-discovery.py"),
        "--format", "json",
        "--output", str(CAPABILITY_REPORT),
    ]
    print("Running capability discovery...")
    try:
        subprocess.run(cmd, cwd=str(JARVIS_ROOT), check=True, timeout=120)
        print("Capability discovery complete.")
        return True
    except subprocess.CalledProcessError as e:
        print(f"Capability discovery failed: {e}", file=sys.stderr)
        return False
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return False


def main() -> None:
    parser = argparse.ArgumentParser(description="JARVIS Framework Tour (TUI)")
    parser.add_argument("--regen", action="store_true", help="Run capability discovery before tour")
    parser.add_argument("--no-rich", action="store_true", help="Disable rich output (plain text only)")
    args = parser.parse_args()

    if not MANIFEST_PATH.is_file():
        print(f"Manifest not found: {MANIFEST_PATH}", file=sys.stderr)
        sys.exit(1)

    if args.regen or not CAPABILITY_REPORT.is_file():
        run_capability_discovery()

    manifest = load_yaml()
    if not manifest or "modules" not in manifest:
        print("Invalid or empty manifest.", file=sys.stderr)
        sys.exit(1)

    use_rich = RICH_AVAILABLE and not args.no_rich
    console = Console() if use_rich else None
    if use_rich:
        console.print("[dim]Using rich display. Use --no-rich for plain text.[/dim]\n")

    main_loop(manifest, JARVIS_ROOT, use_rich=use_rich, console=console)


if __name__ == "__main__":
    main()
