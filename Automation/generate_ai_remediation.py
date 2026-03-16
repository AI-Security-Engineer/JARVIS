#!/usr/bin/env python3
"""
JARVIS: Generate AI remediation for Critical/High findings that have no concrete fix (Rule 15).

Reads artifacts from project security-scan-repos/, filters Semgrep Critical/High findings
without extra.fix (and optionally SCA Critical/High without fixed version), calls a
thinking/smarter model to produce 2-4 bullet remediation steps, and writes
ai_remediations.json (finding_key -> remediation) for consumption by
generate_security_assessment_deliverables.py.

Config: JARVIS_AI_REMEDIATION_MODEL (optional), OPENAI_API_KEY or ANTHROPIC_API_KEY.
If no API key is set, skips LLM calls and exits 0 (no file written).

Usage:
  python3 Automation/generate_ai_remediation.py --project-dir ~/Cursor_Projects/Projects/My-Assessment
  python3 Automation/generate_ai_remediation.py --project-dir ... --output deliverables/ai_remediations.json
"""

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple

JARVIS_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(JARVIS_ROOT))

from Automation.generate_security_assessment_deliverables import (
    load_artifacts_from_dir,
    discover_artifact_dirs,
    normalize_semgrep,
)


def _finding_key_semgrep(repo: str, f: Dict[str, Any]) -> str:
    """Stable key for a Semgrep finding."""
    path = f.get("path", "")
    line = f.get("start", {}).get("line") if isinstance(f.get("start"), dict) else ""
    check_id = f.get("check_id", "")
    return f"Semgrep|{repo}|{check_id}|{path}|{line}"


def _needs_ai_remediation_semgrep(f: Dict[str, Any]) -> bool:
    """True if Semgrep finding has no concrete fix and is Critical or High."""
    extra = f.get("extra", {}) or {}
    if extra.get("fix"):
        return False
    sev = normalize_semgrep(extra.get("severity", ""), f.get("check_id", ""))
    return sev in ("CRITICAL", "HIGH")


def _get_semgrep_context(f: Dict[str, Any]) -> str:
    """Context string for LLM prompt."""
    extra = f.get("extra", {}) or {}
    parts = [
        f"check_id: {f.get('check_id', '')}",
        f"message: {(extra.get('message') or '')[:300]}",
        f"path: {f.get('path', '')}",
        f"line: {f.get('start', {}).get('line', '')}",
    ]
    if f.get("extra", {}).get("lines"):
        parts.append(f"code_snippet: {str(extra.get('lines', ''))[:400]}")
    return "\n".join(parts)


def _call_llm_for_remediation(context: str, model: Optional[str] = None) -> Optional[str]:
    """Call LLM to produce 2-4 bullet remediation steps. Returns None if no API or error."""
    prompt = f"""Given this security finding context, produce 2-4 concrete remediation steps as a short bullet list. Be specific and code-aware.

Context:
{context}

Remediation steps (bullets only, no preamble):"""
    api_key = os.environ.get("OPENAI_API_KEY") or os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        return None
    model = model or os.environ.get("JARVIS_AI_REMEDIATION_MODEL") or "gpt-4o-mini"
    try:
        if os.environ.get("OPENAI_API_KEY"):
            import openai
            client = openai.OpenAI()
            r = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=400,
            )
            return (r.choices[0].message.content or "").strip() if r.choices else None
        if os.environ.get("ANTHROPIC_API_KEY"):
            import anthropic
            client = anthropic.Anthropic()
            m = client.messages.create(
                model=model or "claude-3-5-haiku-20241022",
                max_tokens=400,
                messages=[{"role": "user", "content": prompt}],
            )
            if m.content and isinstance(m.content, list) and m.content[0].text:
                return m.content[0].text.strip()
            return None
    except Exception as e:
        print(f"  LLM call failed: {e}", file=sys.stderr)
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate AI remediation for Critical/High findings without fix (Rule 15).")
    parser.add_argument("--project-dir", type=str, required=True, help="Project directory containing security-scan-repos/")
    parser.add_argument("--output", type=str, help="Output JSON path (default: project-dir/deliverables/ai_remediations.json)")
    parser.add_argument("--dry-run", action="store_true", help="Only print eligible findings, do not call LLM or write file")
    args = parser.parse_args()

    project_dir = Path(args.project_dir).expanduser().resolve()
    if not project_dir.is_dir():
        print(f"Error: not a directory: {project_dir}", file=sys.stderr)
        return 1

    artifacts_dirs = discover_artifact_dirs(project_dir)
    if not artifacts_dirs:
        print("No artifact directories found.", file=sys.stderr)
        return 0

    per_repo = []
    for art_path, name in artifacts_dirs:
        per_repo.append(load_artifacts_from_dir(art_path, name))

    # Collect eligible Semgrep findings (Critical/High, no fix)
    eligible: List[Tuple[str, Dict[str, Any]]] = []
    for repo_data in per_repo:
        repo = repo_data.get("repo", "?")
        for f in repo_data.get("semgrep", []):
            if _needs_ai_remediation_semgrep(f):
                key = _finding_key_semgrep(repo, f)
                eligible.append((key, f))

    if not eligible:
        print("No eligible findings (Semgrep Critical/High without fix).")
        return 0

    if args.dry_run:
        print(f"Eligible for AI remediation: {len(eligible)}")
        for key, _ in eligible[:10]:
            print(f"  {key}")
        return 0

    if not (os.environ.get("OPENAI_API_KEY") or os.environ.get("ANTHROPIC_API_KEY")):
        print("No OPENAI_API_KEY or ANTHROPIC_API_KEY set; skipping AI remediation (Rule 15 optional).", file=sys.stderr)
        return 0

    results: Dict[str, str] = {}
    for key, f in eligible:
        ctx = _get_semgrep_context(f)
        rem = _call_llm_for_remediation(ctx)
        if rem:
            results[key] = rem
            print(f"  AI remediation: {key[:60]}...")

    if not results:
        print("No AI remediations generated.")
        return 0

    out_path = Path(args.output).expanduser().resolve() if args.output else project_dir / "deliverables" / "ai_remediations.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print(f"Wrote {len(results)} AI remediations to {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
