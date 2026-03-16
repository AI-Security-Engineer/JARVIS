#!/usr/bin/env python3
"""
Validate LightCLI documentation against Compass/SAGE glass schema.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PLAYBOOK = ROOT / "Projects" / "AI-Micro-Courses" / "cli-tmux-multi-agent-training-playbook.md"
FACILITATOR = ROOT / "Projects" / "AI-Micro-Courses" / "cli-tmux-cursor-agent-1h-facilitator-guide.md"
RUNBOOK = ROOT / "Projects" / "AI-Micro-Courses" / "reports" / "confluence" / "cli-tmux-confluence-publish-runbook.md"
PAYLOAD = ROOT / "data" / "confluence_pages_enhanced" / "training_cli_multi_agent_tmux_glass.json"
WEBSITE = ROOT / "Projects" / "AI-Micro-Courses" / "web" / "lightcli-training-follow-along.html"
WEB_DIAGRAM_DIR = ROOT / "Projects" / "AI-Micro-Courses" / "web" / "assets" / "diagrams"
WEB_DIAGRAM_PNGS = [
    WEB_DIAGRAM_DIR / "process-flow.png",
    WEB_DIAGRAM_DIR / "data-flow.png",
    WEB_DIAGRAM_DIR / "flame-profile.png",
]

EXPECTED_TITLE = "LightCLI: Fast, Friendly, Frictionless"
EXPECTED_COLORS = ["#1e3a5f", "#2d5a87", "#E8EEF4", "#F5F8FA"]
EXPECTED_SECTIONS = [
    "h2. Capability Discovery Snapshot",
    "h2. CLI-First Operating Standard",
    "h2. Website Follow-Along Workflow",
    "h2. Process Flow Diagram",
    "h2. Data Flow Diagram",
    "h2. Flame Diagram (Friction Profile)",
    "h2. Role-Based Fast Lanes",
    "h2. JARVIS Framework Assets Used",
]


def check(condition: bool, ok_msg: str, fail_msg: str, failures: list[str]) -> None:
    if condition:
        print(f"[PASS] {ok_msg}")
    else:
        print(f"[FAIL] {fail_msg}")
        failures.append(fail_msg)


def main() -> int:
    failures: list[str] = []

    # File existence checks
    check(PLAYBOOK.exists(), "Playbook exists", f"Missing file: {PLAYBOOK}", failures)
    check(FACILITATOR.exists(), "Facilitator guide exists", f"Missing file: {FACILITATOR}", failures)
    check(RUNBOOK.exists(), "Confluence runbook exists", f"Missing file: {RUNBOOK}", failures)
    check(PAYLOAD.exists(), "Confluence payload exists", f"Missing file: {PAYLOAD}", failures)
    check(WEBSITE.exists(), "Website follow-along page exists", f"Missing file: {WEBSITE}", failures)
    for diagram_png in WEB_DIAGRAM_PNGS:
        check(diagram_png.exists(), f"Website fallback diagram exists: {diagram_png.name}", f"Missing website fallback diagram: {diagram_png}", failures)

    if failures:
        return 1

    playbook_text = PLAYBOOK.read_text(encoding="utf-8")
    facilitator_text = FACILITATOR.read_text(encoding="utf-8")
    runbook_text = RUNBOOK.read_text(encoding="utf-8")
    website_text = WEBSITE.read_text(encoding="utf-8")
    payload = json.loads(PAYLOAD.read_text(encoding="utf-8"))

    # Title consistency
    check(playbook_text.startswith(f"# {EXPECTED_TITLE}"), "Playbook title matches LightCLI branding", "Playbook title does not match LightCLI branding", failures)
    check(facilitator_text.startswith("# How-To: Run the 1-Hour LightCLI Team Training"), "Facilitator guide title matches LightCLI branding", "Facilitator guide title does not match LightCLI branding", failures)
    check(runbook_text.startswith("# LightCLI Confluence Publish Runbook"), "Confluence runbook title matches LightCLI branding", "Confluence runbook title does not match LightCLI branding", failures)

    playbook_mermaid_blocks = re.findall(r"```mermaid\n(.*?)```", playbook_text, re.DOTALL)
    check(len(playbook_mermaid_blocks) >= 3, "Playbook has required Mermaid diagrams", "Playbook is missing expected Mermaid diagrams", failures)
    has_literal_newline_escape = any("\\n" in block for block in playbook_mermaid_blocks)
    check(not has_literal_newline_escape, "Playbook Mermaid avoids literal \\\\n escapes", "Playbook Mermaid contains forbidden literal \\\\n escapes; use <br/>", failures)
    check("class=\"mermaid" in website_text, "Website follow-along includes Mermaid render blocks", "Website follow-along is missing Mermaid render blocks", failures)
    check("Role Focus:" in website_text, "Website includes role filter controls", "Website is missing role filter controls", failures)
    check("copy-btn" in website_text, "Website includes code copy button support", "Website is missing code copy button support", failures)

    # Confluence payload checks
    payload_title = payload.get("title", "")
    payload_content = payload.get("content", "")

    check(payload_title.startswith(EXPECTED_TITLE), "Confluence payload title matches LightCLI branding", "Confluence payload title does not match LightCLI branding", failures)

    for color in EXPECTED_COLORS:
        check(color in payload_content, f"Confluence payload includes color {color}", f"Confluence payload missing color {color}", failures)

    for section in EXPECTED_SECTIONS:
        check(section in payload_content, f"Confluence payload includes section: {section}", f"Confluence payload missing section: {section}", failures)

    if failures:
        print("\nValidation failed.")
        return 1

    print("\nValidation passed: LightCLI docs comply with glass schema checks.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
