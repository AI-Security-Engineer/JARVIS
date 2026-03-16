#!/usr/bin/env python3
"""
JARVIS Memory Consolidation Pipeline CLI

Implements the Memory_Weekly-Consolidation Pipeline:
  Step 1: Consolidate learnings into weekly synthesis
  Step 2: Update preferences from session insights
  Step 3: Prune completed projects from active-work.json

Usage:
  python3 Automation/consolidate-memory.py --weekly
  python3 Automation/consolidate-memory.py --step learnings
  python3 Automation/consolidate-memory.py --step prune-state
  python3 Automation/consolidate-memory.py --status
"""

import argparse
import json
import os
import shutil
import sys
from datetime import datetime, timedelta
from pathlib import Path

MEMORY_DIR = Path.home() / ".claude" / "MEMORY"
LEARNINGS_DIR = MEMORY_DIR / "learnings"
PREFERENCES_DIR = MEMORY_DIR / "preferences"
STATE_FILE = MEMORY_DIR / "State" / "active-work.json"
SIGNALS_DIR = MEMORY_DIR / "Signals"


def get_current_yearmonth():
    return datetime.now().strftime("%Y-%m")


def get_current_week():
    now = datetime.now()
    return now.strftime("%Y-W%V")


def step_consolidate_learnings():
    """Step 1: Read raw learnings, group by category, write weekly synthesis."""
    yearmonth = get_current_yearmonth()
    learnings_month_dir = LEARNINGS_DIR / yearmonth

    if not learnings_month_dir.exists():
        print(f"No learnings directory for {yearmonth}. Nothing to consolidate.")
        return False

    learning_files = sorted(learnings_month_dir.glob("*_LEARNING_*.md"))
    if not learning_files:
        print(f"No learning files found in {learnings_month_dir}. Nothing to consolidate.")
        return False

    print(f"Found {len(learning_files)} learning files to consolidate.")

    categories = {
        "technical": [],
        "workflow": [],
        "security": [],
        "process": [],
        "tool-quirk": [],
        "uncategorized": [],
    }

    for lf in learning_files:
        content = lf.read_text(encoding="utf-8")
        category = "uncategorized"
        key_insight = ""

        for line in content.split("\n"):
            if line.startswith("category:"):
                category = line.split(":", 1)[1].strip()
            if line.startswith("key_insight:"):
                key_insight = line.split(":", 1)[1].strip().strip('"')

        if category not in categories:
            category = "uncategorized"

        summary = key_insight if key_insight else content.split("\n")[0][:120]
        categories[category].append({
            "file": lf.name,
            "summary": summary,
        })

    week = get_current_week()
    synthesis_file = LEARNINGS_DIR / f"{week}-synthesis.md"

    lines = [
        "---",
        f"week: {week}",
        f"synthesized: {datetime.now().isoformat()}",
        f"source_files: {len(learning_files)}",
        f"categories: {[k for k, v in categories.items() if v]}",
        "---",
        "",
        f"# Weekly Learning Synthesis: {week}",
        "",
    ]

    for cat_name, cat_label in [
        ("technical", "Key Technical Learnings"),
        ("workflow", "Workflow Notes"),
        ("security", "Security Observations"),
        ("process", "Process Improvements"),
        ("tool-quirk", "Tool Quirks"),
        ("uncategorized", "Other"),
    ]:
        items = categories[cat_name]
        lines.append(f"## {cat_label}")
        lines.append("")
        if items:
            for item in items:
                lines.append(f"- {item['summary']} _(from {item['file']})_")
        else:
            lines.append("- _(none this week)_")
        lines.append("")

    # Recurring issues: items appearing 2+ times
    all_summaries = []
    for items in categories.values():
        all_summaries.extend(i["summary"].lower()[:50] for i in items)

    seen = {}
    for s in all_summaries:
        seen[s] = seen.get(s, 0) + 1
    recurring = {k: v for k, v in seen.items() if v >= 2}

    lines.append("## Recurring Issues (Fix These)")
    lines.append("")
    if recurring:
        for issue, count in recurring.items():
            lines.append(f"- {issue} — seen {count} times")
    else:
        lines.append("- _(no recurring issues detected)_")
    lines.append("")

    synthesis_file.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote synthesis to {synthesis_file}")

    # Archive source files
    archive_dir = LEARNINGS_DIR / "archived" / yearmonth
    archive_dir.mkdir(parents=True, exist_ok=True)
    for lf in learning_files:
        shutil.move(str(lf), str(archive_dir / lf.name))
    print(f"Archived {len(learning_files)} files to {archive_dir}")

    return True


def step_prune_state():
    """Step 3: Archive completed projects and trim decisions."""
    if not STATE_FILE.exists():
        print("No active-work.json found. Nothing to prune.")
        return False

    state = json.loads(STATE_FILE.read_text(encoding="utf-8"))
    cutoff = (datetime.now() - timedelta(days=7)).isoformat()

    active = []
    archived = state.get("completed_projects", [])

    for proj in state.get("active_projects", []):
        if proj.get("status") == "complete" and proj.get("last_session", "") < cutoff:
            archived.append(proj)
            print(f"  Archived completed project: {proj['name']}")
        else:
            active.append(proj)

    state["active_projects"] = active
    state["completed_projects"] = archived

    # Remove resolved pending items (no blocked_by)
    pending = state.get("pending_items", [])
    original_count = len(pending)
    pending = [p for p in pending if p.get("blocked_by")]
    if len(pending) < original_count:
        print(f"  Removed {original_count - len(pending)} resolved pending items")
    state["pending_items"] = pending

    # Trim decisions to 20
    decisions = state.get("recent_decisions", [])
    if len(decisions) > 20:
        print(f"  Trimmed decisions from {len(decisions)} to 20")
        state["recent_decisions"] = decisions[:20]

    state["last_updated"] = datetime.now().isoformat()
    STATE_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")
    print(f"State pruned and saved to {STATE_FILE}")
    return True


def _timestamp_in_current_week(ts_str: str) -> bool:
    """Return True if ISO timestamp falls in the current week (local time)."""
    try:
        ts = datetime.fromisoformat(ts_str.replace("Z", "+00:00"))
        if ts.tzinfo:
            ts = ts.astimezone().replace(tzinfo=None)
        now = datetime.now()
        return (ts.year, ts.isocalendar()[1]) == (now.year, now.isocalendar()[1])
    except (ValueError, TypeError):
        return False


def step_aggregate_signals():
    """Aggregate failures and loopbacks from current week into patterns.jsonl."""
    if not SIGNALS_DIR.exists():
        print(f"Signals directory not found: {SIGNALS_DIR}. Nothing to aggregate.")
        return False

    week = get_current_week()
    failures_path = SIGNALS_DIR / "failures.jsonl"
    loopbacks_path = SIGNALS_DIR / "loopbacks.jsonl"
    patterns_path = SIGNALS_DIR / "patterns.jsonl"

    pattern_counts = {}  # pattern -> {"frequency": int, "source_items": set}
    entries_processed = 0

    # Process failures.jsonl
    if failures_path.exists():
        for line in failures_path.read_text(encoding="utf-8").strip().split("\n"):
            if not line.strip():
                continue
            try:
                entry = json.loads(line)
                ts = entry.get("timestamp", "")
                if not _timestamp_in_current_week(ts):
                    continue
                root_cause = entry.get("root_cause", "unknown")
                work_item = entry.get("work_item", "")
                pattern_counts.setdefault(root_cause, {"frequency": 0, "source_items": set()})
                pattern_counts[root_cause]["frequency"] += 1
                if work_item:
                    pattern_counts[root_cause]["source_items"].add(work_item[:80])
                entries_processed += 1
            except json.JSONDecodeError:
                continue

    # Process loopbacks.jsonl
    if loopbacks_path.exists():
        for line in loopbacks_path.read_text(encoding="utf-8").strip().split("\n"):
            if not line.strip():
                continue
            try:
                entry = json.loads(line)
                ts = entry.get("timestamp", "")
                if not _timestamp_in_current_week(ts):
                    continue
                from_phase = entry.get("from_phase", "?")
                to_phase = entry.get("to_phase", "?")
                reason = entry.get("reason", "")
                pattern = f"{from_phase} -> {to_phase}" + (f": {reason[:60]}" if reason else "")
                work_item = entry.get("work_item", "")
                pattern_counts.setdefault(pattern, {"frequency": 0, "source_items": set()})
                pattern_counts[pattern]["frequency"] += 1
                if work_item:
                    pattern_counts[pattern]["source_items"].add(work_item[:80])
                entries_processed += 1
            except json.JSONDecodeError:
                continue

    if not pattern_counts:
        print(f"No signals from current week ({week}) to aggregate.")
        return False

    # Build new pattern entries for current week
    new_pattern_lines = []
    for pattern, data in pattern_counts.items():
        freq = data["frequency"]
        sources = sorted(data["source_items"])[:10]
        recommendation = (
            f"Address recurring pattern (seen {freq}x this week)"
            if freq >= 2
            else "Monitor for recurrence"
        )
        new_pattern_lines.append(
            json.dumps(
                {
                    "week": week,
                    "pattern": pattern[:200],
                    "frequency": freq,
                    "recommendation": recommendation,
                    "source_items": sources,
                }
            )
        )

    # Keep entries from other weeks, replace current week's with fresh aggregation
    existing_lines = []
    if patterns_path.exists():
        for line in patterns_path.read_text(encoding="utf-8").strip().split("\n"):
            if not line.strip():
                continue
            try:
                entry = json.loads(line)
                if entry.get("week") != week:
                    existing_lines.append(line)
            except json.JSONDecodeError:
                continue

    pattern_content = "\n".join(existing_lines + new_pattern_lines) + "\n"
    patterns_path.parent.mkdir(parents=True, exist_ok=True)
    patterns_path.write_text(pattern_content, encoding="utf-8")
    print(f"Aggregated {entries_processed} signals into {len(pattern_counts)} patterns for {week}")
    print(f"Wrote patterns to {patterns_path}")
    return True


def show_status():
    """Show current memory system status."""
    print("=== JARVIS Memory System Status ===\n")

    # Learnings
    yearmonth = get_current_yearmonth()
    learnings_dir = LEARNINGS_DIR / yearmonth
    if learnings_dir.exists():
        count = len(list(learnings_dir.glob("*_LEARNING_*.md")))
        print(f"Learnings ({yearmonth}): {count} unprocessed files")
    else:
        print(f"Learnings ({yearmonth}): no directory")

    syntheses = list(LEARNINGS_DIR.glob("*-synthesis.md"))
    print(f"Syntheses: {len(syntheses)} total")

    # Preferences
    if PREFERENCES_DIR.exists():
        prefs = list(PREFERENCES_DIR.glob("*.md"))
        print(f"Preference files: {len(prefs)}")
    else:
        print("Preference files: directory missing")

    # State
    if STATE_FILE.exists():
        state = json.loads(STATE_FILE.read_text(encoding="utf-8"))
        active = [p for p in state.get("active_projects", []) if p.get("status") == "in_progress"]
        pending = state.get("pending_items", [])
        print(f"Active projects: {len(active)}")
        print(f"Pending items: {len(pending)}")
        print(f"Active program: {state.get('active_program', 'None')}")
        print(f"Last updated: {state.get('last_updated', 'unknown')}")
    else:
        print("State: active-work.json not found")

    # Sessions
    sessions_dir = MEMORY_DIR / "sessions" / yearmonth
    if sessions_dir.exists():
        count = len(list(sessions_dir.glob("*.md")))
        print(f"Sessions ({yearmonth}): {count} summaries")
    else:
        print(f"Sessions ({yearmonth}): no directory")

    # Signals
    if SIGNALS_DIR.exists():
        def _count_jsonl_lines(path):
            if not path.exists():
                return 0
            return len([l for l in path.read_text(encoding="utf-8").split("\n") if l.strip()])

        failures = SIGNALS_DIR / "failures.jsonl"
        loopbacks = SIGNALS_DIR / "loopbacks.jsonl"
        patterns = SIGNALS_DIR / "patterns.jsonl"
        routing = SIGNALS_DIR / "agent-routing.jsonl"
        print(f"Signals: failures={_count_jsonl_lines(failures)}, loopbacks={_count_jsonl_lines(loopbacks)}, patterns={_count_jsonl_lines(patterns)}, agent-routing={_count_jsonl_lines(routing)}")
    else:
        print("Signals: directory missing")

    print()


def main():
    parser = argparse.ArgumentParser(description="JARVIS Memory Consolidation Pipeline")
    parser.add_argument("--weekly", action="store_true", help="Run full weekly consolidation pipeline")
    parser.add_argument("--step", choices=["learnings", "prune-state", "signals"], help="Run a specific step")
    parser.add_argument("--status", action="store_true", help="Show memory system status")
    args = parser.parse_args()

    if args.status:
        show_status()
        return

    if args.step == "learnings":
        step_consolidate_learnings()
        return

    if args.step == "prune-state":
        step_prune_state()
        return

    if args.step == "signals":
        step_aggregate_signals()
        return

    if args.weekly:
        print("=== JARVIS Weekly Memory Consolidation ===\n")

        print("--- Step 1: Consolidate Learnings ---")
        step_consolidate_learnings()
        print()

        print("--- Step 2: Update Preferences ---")
        print("  (Preferences are updated manually or via jarvis_remember MCP tool)")
        print("  Skipping automated preference update.")
        print()

        print("--- Step 3: Prune State ---")
        step_prune_state()
        print()

        print("--- Step 4: Aggregate Signals ---")
        step_aggregate_signals()
        print()

        print("=== Weekly consolidation complete ===")
        return

    parser.print_help()


if __name__ == "__main__":
    main()
