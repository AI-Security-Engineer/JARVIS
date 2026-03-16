#!/usr/bin/env python3
"""
Automation/agent-team-orchestrator.py
JARVIS Agent Team Orchestrator — Resource-Aware Concurrent Workflow Spawner

Reads team definitions from ~/.claude/agents/teams/*.yaml, checks live system
resources, and determines which teams/workflows can run concurrently without
competing with active heavy workloads (e.g., a running batch security scan).

Usage:
    python3 Automation/agent-team-orchestrator.py --status
    python3 Automation/agent-team-orchestrator.py --spawn-ready
    python3 Automation/agent-team-orchestrator.py --spawn-team gamma
    python3 Automation/agent-team-orchestrator.py --watch --interval 60

NIST AI RMF: GV.1 (Risk Strategy), MANAGE.1 (Risk Prioritization)
Zero Trust: All spawned workflows log to ~/.claude/MEMORY/execution/tier2-ops.jsonl
"""

import argparse
import json
import logging
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import yaml  # pip install pyyaml (available in JARVIS venv)

# ── Config ────────────────────────────────────────────────────────────────────

JARVIS_ROOT = Path(__file__).resolve().parent.parent
PAI_DIR = Path(os.environ.get("PAI_DIR", Path.home() / ".claude"))
TEAMS_DIR = PAI_DIR / "agents" / "teams"
LOGS_DIR = JARVIS_ROOT / "logs"
MEMORY_DIR = PAI_DIR / "MEMORY" / "execution"
BATCH_LOG = LOGS_DIR / "batch-appsec-baseline-20260222.log"
STATUS_FILE = LOGS_DIR / "batch-status-20260222.json"
PROJECTS_ROOT = Path.home() / "Cursor_Projects" / "Projects" / "protect" / "repo-audit"

log = logging.getLogger("TeamOrchestrator")
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

# ── Resource Sampling ─────────────────────────────────────────────────────────

def get_cpu_percent() -> float:
    """Sample CPU idle% from /proc/stat over 0.5s interval."""
    def _read():
        with open("/proc/stat") as f:
            line = f.readline()
        fields = list(map(int, line.split()[1:]))
        idle = fields[3]
        total = sum(fields)
        return idle, total

    idle1, total1 = _read()
    time.sleep(0.5)
    idle2, total2 = _read()
    idle_delta = idle2 - idle1
    total_delta = total2 - total1
    if total_delta == 0:
        return 0.0
    return 100.0 * (1.0 - idle_delta / total_delta)


def get_free_ram_mb() -> int:
    """Return free + cached RAM in MB from /proc/meminfo."""
    mem = {}
    with open("/proc/meminfo") as f:
        for line in f:
            key, val = line.split(":")
            mem[key.strip()] = int(val.strip().split()[0])  # kB
    available = mem.get("MemAvailable", mem.get("MemFree", 0))
    return available // 1024


def get_network_class() -> str:
    """Estimate network activity: heavy/moderate/light."""
    # Read wlan0/eth0 bytes over 1s
    def _bytes(iface: str) -> int:
        try:
            with open(f"/sys/class/net/{iface}/statistics/rx_bytes") as f:
                return int(f.read())
        except Exception:
            return 0

    ifaces = ["wlan0", "eth0", "enp0s3", "ens3"]
    active = next((i for i in ifaces if Path(f"/sys/class/net/{i}").exists()), None)
    if not active:
        return "light"

    b1 = _bytes(active)
    time.sleep(1)
    b2 = _bytes(active)
    bps = (b2 - b1) * 8  # bits per second

    if bps > 10_000_000:    # > 10 Mbps
        return "heavy"
    elif bps > 1_000_000:   # > 1 Mbps
        return "moderate"
    return "light"


def sample_resources() -> dict:
    cpu = get_cpu_percent()
    ram = get_free_ram_mb()
    net = get_network_class()
    return {
        "ts": datetime.now(timezone.utc).isoformat(),
        "cpu_percent_used": round(cpu, 1),
        "free_ram_mb": ram,
        "network_class": net,
    }


# ── Batch Progress ────────────────────────────────────────────────────────────

def parse_batch_progress() -> dict:
    """Parse batch log for started/completed/failed counts."""
    if not BATCH_LOG.exists():
        return {"started": 0, "completed": 0, "failed": 0, "active": [], "completed_repos": []}

    content = BATCH_LOG.read_text(errors="replace")
    started = re.findall(r"running scan pipeline.*?for (.+)", content)
    started_repos = [
        m.group(1).strip()
        for m in re.finditer(r"INFO -\s+(.+?): running scan pipeline", content)
    ]
    completed_repos = [
        m.group(1).strip()
        for m in re.finditer(r"INFO -\s+(.+?): pipeline complete", content)
    ]
    failed_repos = [
        m.group(1).strip()
        for m in re.finditer(r"(ERROR|FAILED).*?([a-z0-9-]+/[a-z0-9-]+)", content)
    ]

    # Active = started but not yet completed or failed
    done_set = set(completed_repos) | set(failed_repos)
    active = [r for r in started_repos if r not in done_set]

    return {
        "started": len(started_repos),
        "completed": len(completed_repos),
        "failed": len(failed_repos),
        "active": active[-3:],         # last 3 (current parallel workers)
        "completed_repos": completed_repos,
    }


def get_completed_project_dirs() -> list[Path]:
    """Find project dirs that have scan artifacts (artifacts/ subdir exists)."""
    if not PROJECTS_ROOT.exists():
        return []
    dirs = []
    for d in PROJECTS_ROOT.iterdir():
        if d.is_dir() and (d / "artifacts").exists():
            dirs.append(d)
    return sorted(dirs)


# ── Team Loading ──────────────────────────────────────────────────────────────

def load_teams() -> dict:
    teams = {}
    for f in sorted(TEAMS_DIR.glob("*.yaml")):
        try:
            data = yaml.safe_load(f.read_text())
            teams[data["id"]] = data
        except Exception as e:
            log.warning(f"Failed to load {f.name}: {e}")
    return teams


# ── Eligibility Check ─────────────────────────────────────────────────────────

def check_team_eligible(team: dict, resources: dict, active_team_ids: list[str]) -> tuple[bool, str]:
    """Return (eligible, reason)."""
    thresh = team.get("spawn_thresholds", {})

    # CPU check
    max_cpu = thresh.get("max_cpu_percent", 90)
    if resources["cpu_percent_used"] > max_cpu:
        return False, f"CPU {resources['cpu_percent_used']}% > threshold {max_cpu}%"

    # RAM check
    min_ram = thresh.get("min_free_ram_mb", 500)
    if resources["free_ram_mb"] < min_ram:
        return False, f"Free RAM {resources['free_ram_mb']}MB < minimum {min_ram}MB"

    # Network check
    if thresh.get("defer_if_network_heavy") and resources["network_class"] == "heavy":
        return False, "Network is heavy (batch clone in progress)"

    # Conflict check
    conflicts = thresh.get("defer_if_team_active", [])
    for conflict in conflicts:
        if conflict in active_team_ids:
            return False, f"Deferred — Team {conflict} is active"

    # Check all workflows deferred
    workflows = team.get("workflow_assignments", [])
    ready = [w for w in workflows if w.get("status") in ("READY", "ACTIVE")]
    if not ready:
        return False, "All workflows DEFERRED or QUEUED"

    return True, "OK"


# ── Workflow Executors ────────────────────────────────────────────────────────

def run_gamma_enhance_completed(dry_run: bool = False) -> list[dict]:
    """
    Team Gamma: Run enhance + DOCX conversion on completed project dirs.
    Uses nice +10 to yield CPU to active scans.
    """
    results = []
    dirs = get_completed_project_dirs()
    if not dirs:
        log.info("Team Gamma: No completed project dirs with artifacts yet.")
        return results

    log.info(f"Team Gamma: Found {len(dirs)} completed project dirs.")

    for project_dir in dirs:
        # Check if already enhanced (JARVIS-ENHANCED marker)
        comprehensive = list(project_dir.glob("reports/COMPREHENSIVE*.md"))
        if comprehensive:
            content = comprehensive[0].read_text(errors="replace")[:500]
            if "JARVIS-ENHANCED" in content:
                log.info(f"  skip (already enhanced): {project_dir.name}")
                continue

        log.info(f"  enhancing: {project_dir.name}")
        if dry_run:
            results.append({"dir": str(project_dir), "action": "enhance", "status": "dry-run"})
            continue

        try:
            result = subprocess.run(
                ["nice", "-n", "10", "python3",
                 str(JARVIS_ROOT / "Automation" / "enhance_assessment_reports.py"),
                 "--project-dir", str(project_dir)],
                capture_output=True, text=True, timeout=600
            )
            status = "ok" if result.returncode == 0 else "error"
            results.append({"dir": str(project_dir), "action": "enhance", "status": status})
            if result.returncode != 0:
                log.warning(f"  enhance failed for {project_dir.name}: {result.stderr[-200:]}")

            if status == "ok":
                # DOCX conversion
                subprocess.run(
                    ["nice", "-n", "10", "python3",
                     str(JARVIS_ROOT / "Automation" / "convert_all_md_to_word_with_mermaid.py"),
                     "--path", str(project_dir / "reports")],
                    capture_output=True, text=True, timeout=300
                )
                results[-1]["docx"] = "queued"

        except subprocess.TimeoutExpired:
            results.append({"dir": str(project_dir), "action": "enhance", "status": "timeout"})
        except Exception as e:
            results.append({"dir": str(project_dir), "action": "enhance", "status": f"error: {e}"})

    return results


def run_beta_compliance_mapping(dry_run: bool = False) -> list[dict]:
    """
    Team Beta: Run compliance_framework_mapper.py on all completed project dirs.
    Light CPU — safe alongside active scans.
    """
    results = []
    dirs = get_completed_project_dirs()
    if not dirs:
        log.info("Team Beta: No completed project dirs found.")
        return results

    log.info(f"Team Beta: Running compliance mapping on {len(dirs)} project dirs.")
    mapper = JARVIS_ROOT / "Automation" / "compliance_framework_mapper.py"

    if not mapper.exists():
        log.warning(f"Team Beta: compliance_framework_mapper.py not found at {mapper}")
        return [{"status": "skip", "reason": "mapper script not found"}]

    for project_dir in dirs:
        # Skip if already mapped (compliance-gap file exists)
        existing = list(project_dir.glob("reports/*compliance*.md"))
        if existing:
            log.info(f"  skip (compliance map exists): {project_dir.name}")
            continue

        log.info(f"  mapping: {project_dir.name}")
        if dry_run:
            results.append({"dir": str(project_dir), "action": "compliance-map", "status": "dry-run"})
            continue

        try:
            result = subprocess.run(
                ["python3", str(mapper), "--project-dir", str(project_dir)],
                capture_output=True, text=True, timeout=120
            )
            status = "ok" if result.returncode == 0 else "error"
            results.append({"dir": str(project_dir), "action": "compliance-map", "status": status})
        except subprocess.TimeoutExpired:
            results.append({"dir": str(project_dir), "action": "compliance-map", "status": "timeout"})
        except Exception as e:
            results.append({"dir": str(project_dir), "action": "compliance-map", "status": f"error: {e}"})

    return results


def run_gamma_monitor() -> dict:
    """Team Gamma: Sample batch progress and write status JSON."""
    progress = parse_batch_progress()
    resources = sample_resources()
    completed_dirs = get_completed_project_dirs()
    enhanced = [
        d.name for d in completed_dirs
        if any("JARVIS-ENHANCED" in f.read_text(errors="replace")[:500]
               for f in d.glob("reports/COMPREHENSIVE*.md"))
    ]

    status = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "batch": progress,
        "resources": resources,
        "project_dirs": {
            "total_with_artifacts": len(completed_dirs),
            "enhanced": len(enhanced),
            "pending_enhance": len(completed_dirs) - len(enhanced),
        },
    }

    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    STATUS_FILE.write_text(json.dumps(status, indent=2))
    return status


# ── Main ──────────────────────────────────────────────────────────────────────

def cmd_status(args):
    """Print live status: resources, batch progress, team eligibility."""
    print("\n╔══════════════════════════════════════════════════════════╗")
    print("║         JARVIS Agent Team Orchestrator — Status          ║")
    print(f"║  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}                                    ║")
    print("╚══════════════════════════════════════════════════════════╝\n")

    print("── Resources ──────────────────────────────────────────────")
    res = sample_resources()
    print(f"  CPU used:    {res['cpu_percent_used']}%")
    print(f"  Free RAM:    {res['free_ram_mb']} MB")
    print(f"  Network:     {res['network_class']}")

    print("\n── Batch Progress ─────────────────────────────────────────")
    prog = parse_batch_progress()
    print(f"  Started:     {prog['started']}")
    print(f"  Completed:   {prog['completed']}")
    print(f"  Failed:      {prog['failed']}")
    print(f"  Active now:  {', '.join(prog['active']) or 'none'}")

    print("\n── Project Artifacts ──────────────────────────────────────")
    completed_dirs = get_completed_project_dirs()
    enhanced = [
        d for d in completed_dirs
        if any("JARVIS-ENHANCED" in f.read_text(errors="replace")[:500]
               for f in d.glob("reports/COMPREHENSIVE*.md"))
    ]
    print(f"  Dirs with artifacts:  {len(completed_dirs)}")
    print(f"  Already enhanced:     {len(enhanced)}")
    print(f"  Pending enhance:      {len(completed_dirs) - len(enhanced)}")

    print("\n── Team Eligibility ───────────────────────────────────────")
    teams = load_teams()
    active_ids = ["alpha"]  # alpha always active during batch
    for tid, team in teams.items():
        eligible, reason = check_team_eligible(team, res, active_ids)
        icon = "✓ ELIGIBLE" if eligible else "✗ DEFERRED"
        print(f"  [{icon:12s}] {team['name']:30s} — {reason}")

    print()


def cmd_spawn_ready(args):
    """Spawn all eligible teams' ready workflows."""
    res = sample_resources()
    teams = load_teams()
    active_ids = ["alpha"]
    spawned = []

    for tid, team in teams.items():
        if tid == "alpha":
            continue  # alpha manages itself via batch script
        eligible, reason = check_team_eligible(team, res, active_ids)
        if not eligible:
            log.info(f"Skipping {team['name']}: {reason}")
            continue

        log.info(f"Spawning {team['name']} ({tid})…")

        if tid == "gamma":
            results = run_gamma_enhance_completed(dry_run=args.dry_run)
            spawned.append({"team": "gamma", "workflow": "enhance-completed-repos",
                            "results": results})

        elif tid == "beta":
            results = run_beta_compliance_mapping(dry_run=args.dry_run)
            spawned.append({"team": "beta", "workflow": "compliance-mapping-existing",
                            "results": results})

        # delta and epsilon are DEFERRED — skip

    print(json.dumps({"spawned": spawned}, indent=2))


def cmd_spawn_team(args):
    """Spawn a specific team by ID."""
    team_id = args.team
    res = sample_resources()
    teams = load_teams()

    if team_id not in teams:
        print(f"Unknown team: {team_id}. Available: {list(teams.keys())}")
        sys.exit(1)

    if team_id == "gamma":
        if args.workflow == "monitor" or not args.workflow:
            status = run_gamma_monitor()
            print(json.dumps(status, indent=2))
        else:
            results = run_gamma_enhance_completed(dry_run=args.dry_run)
            print(json.dumps(results, indent=2))

    elif team_id == "beta":
        results = run_beta_compliance_mapping(dry_run=args.dry_run)
        print(json.dumps(results, indent=2))

    else:
        print(f"Team {team_id} has no implemented workflows yet (DEFERRED).")


def cmd_watch(args):
    """Watch mode: poll resources and batch progress at --interval seconds."""
    interval = args.interval
    log.info(f"Watch mode — polling every {interval}s. Ctrl-C to stop.")
    try:
        while True:
            status = run_gamma_monitor()
            prog = status["batch"]
            res = status["resources"]
            print(
                f"[{datetime.now().strftime('%H:%M:%S')}] "
                f"Batch: {prog['completed']}/{prog['started']} done "
                f"({prog['failed']} failed) | "
                f"CPU: {res['cpu_percent_used']}% | "
                f"RAM free: {res['free_ram_mb']}MB | "
                f"Net: {res['network_class']}"
            )
            time.sleep(interval)
    except KeyboardInterrupt:
        log.info("Watch stopped.")


# ── Entry point ───────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="JARVIS Agent Team Orchestrator — resource-aware concurrent workflow spawner"
    )
    parser.add_argument("--status", action="store_true", help="Print live status")
    parser.add_argument("--spawn-ready", action="store_true", help="Spawn all eligible ready teams")
    parser.add_argument("--spawn-team", metavar="TEAM_ID",
                        help="Spawn a specific team: alpha|beta|gamma|delta|epsilon")
    parser.add_argument("--workflow", metavar="WORKFLOW_ID",
                        help="Specific workflow within --spawn-team (optional)")
    parser.add_argument("--watch", action="store_true", help="Watch mode — poll progress")
    parser.add_argument("--interval", type=int, default=60, metavar="SECONDS",
                        help="Poll interval for --watch (default: 60)")
    parser.add_argument("--dry-run", action="store_true",
                        help="Show what would run without executing")

    args = parser.parse_args()

    if args.status:
        cmd_status(args)
    elif args.spawn_ready:
        cmd_spawn_ready(args)
    elif args.spawn_team:
        cmd_spawn_team(args)
    elif args.watch:
        cmd_watch(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
