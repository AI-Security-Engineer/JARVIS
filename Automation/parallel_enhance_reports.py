#!/usr/bin/env python3
"""
Parallel post-processor: stub → enhance → DOCX for all DFH repos.
Uses 3 workers by default (configurable via --workers).

Pipeline:
  Step 2: generate_comprehensive_stub_from_scan.py → reports/COMPREHENSIVE*.md
  Step 3: enhance_assessment_reports.py (10 phases)
  Step 4: convert_all_md_to_word_with_mermaid.py → DOCX

Usage:
  python3 Automation/parallel_enhance_reports.py
  python3 Automation/parallel_enhance_reports.py --workers 4 --manifest repo-manifest-appsec-baseline-20260222.json
"""
import argparse
import subprocess
import sys
import json
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

JARVIS   = Path("/home/tgg/Cursor_Projects/JARVIS")
PROJECTS = Path.home() / "Cursor_Projects/Projects"
LOG      = JARVIS / "logs/parallel-enhance.log"
WORKERS  = 3


def parse_args():
    p = argparse.ArgumentParser(description="Parallel stub→enhance→DOCX pipeline")
    p.add_argument("--workers", type=int, default=WORKERS)
    p.add_argument("--manifest", default="repo-manifest-appsec-baseline-20260222.json",
                   help="Manifest JSON used to get timestamp cutoff for dirs")
    p.add_argument("--glob", default="DFH-*-Security-Assessment",
                   help="Glob pattern for project dirs under PROJECTS root")
    return p.parse_args()


def log(msg, log_file=LOG):
    ts = datetime.now().strftime("%H:%M:%S")
    line = f"[{ts}] {msg}"
    print(line, flush=True)
    with open(log_file, "a") as f:
        f.write(line + "\n")


def run(cmd, cwd=JARVIS, timeout=900):
    r = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, timeout=timeout)
    return r.returncode, r.stdout[-500:] if r.stdout else "", r.stderr[-300:] if r.stderr else ""


def process(project_dir: Path) -> dict:
    name = project_dir.name

    artifacts = list((project_dir / "security-scan-repos").glob("*/artifacts/semgrep.json"))
    if not artifacts:
        return {"repo": name, "status": "skip", "reason": "no semgrep artifact"}

    # Step 2: Generate COMPREHENSIVE stub in reports/
    reports_dir = project_dir / "reports"
    existing = list(reports_dir.glob("COMPREHENSIVE*.md"))
    if not existing:
        log(f"  [stub] {name}")
        code, out, err = run([
            sys.executable, str(JARVIS / "Automation/generate_comprehensive_stub_from_scan.py"),
            "--project-dir", str(project_dir)
        ])
        if code != 0:
            return {"repo": name, "status": "stub_failed", "err": err}

    # Recheck
    report_files = (list(reports_dir.glob("COMPREHENSIVE*.md"))
                    or list(reports_dir.glob("[Cc]omprehensive*.md")))
    if not report_files:
        return {"repo": name, "status": "skip", "reason": "no COMPREHENSIVE*.md after stub"}

    # Step 3: Enhance (all 10 phases)
    latest = max(report_files, key=lambda p: p.stat().st_mtime)
    if "JARVIS-ENHANCED" in latest.read_text(errors="replace")[:600]:
        log(f"  [skip-enhanced] {name}")
        return {"repo": name, "status": "already_enhanced"}

    log(f"  [enhance] {name}")
    code, out, err = run([
        sys.executable, str(JARVIS / "Automation/enhance_assessment_reports.py"),
        "--project-dir", str(project_dir)
    ], timeout=600)
    if code != 0:
        log(f"  [enhance FAILED] {name}: {err[-150:]}")
        return {"repo": name, "status": "enhance_failed", "err": err}

    # Step 4: DOCX
    log(f"  [docx] {name}")
    run([
        sys.executable, str(JARVIS / "Automation/convert_all_md_to_word_with_mermaid.py"),
        "--path", str(reports_dir)
    ], timeout=300)

    log(f"  [✓ done] {name}")
    return {"repo": name, "status": "ok"}


def main():
    args = parse_args()

    manifest_path = JARVIS / args.manifest
    if not manifest_path.exists():
        print(f"ERROR: manifest not found: {manifest_path}", file=sys.stderr)
        sys.exit(1)

    manifest_ts = manifest_path.stat().st_mtime

    dirs = sorted([
        d for d in PROJECTS.glob(args.glob)
        if d.stat().st_mtime >= manifest_ts
    ])

    log(f"Starting parallel enhance — {len(dirs)} repos, {args.workers} workers")

    results = {"ok": 0, "skip": 0, "failed": 0, "already": 0}
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(process, d): d for d in dirs}
        for fut in as_completed(futures):
            r = fut.result()
            s = r.get("status", "?")
            if s == "ok":
                results["ok"] += 1
            elif s == "already_enhanced":
                results["already"] += 1
            elif s == "skip":
                results["skip"] += 1
            else:
                results["failed"] += 1
            log(f"  [{s}] {r['repo']}")

    log(f"COMPLETE — ok={results['ok']} already={results['already']} "
        f"skip={results['skip']} failed={results['failed']}")


if __name__ == "__main__":
    main()
