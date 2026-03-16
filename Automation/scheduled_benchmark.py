#!/usr/bin/env python3
"""
Scheduled Model Benchmark Runner
Runs monthly benchmarks and updates model preferences

Author: JARVIS MCP Framework
Date: 2025-12-04
Version: 1.0.0

Usage:
    # Run benchmark manually
    python3 Automation/scheduled_benchmark.py

    # Schedule with cron (first Monday of each month at 2 AM):
    # 0 2 1-7 * 1 cd ~/Cursor_Projects/JARVIS && python3 Automation/scheduled_benchmark.py

    # Or use systemd timer (see scheduled_benchmark.timer)
"""

import subprocess
import sys
import json
import logging
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(str(Path(tempfile.gettempdir()) / "jarvis_benchmark.log"))
    ]
)
logger = logging.getLogger(__name__)

# Configuration
JARVIS_ROOT = Path(__file__).parent.parent
MCP_SERVER_DIR = JARVIS_ROOT / "jarvis-mcp-server"
OUTPUT_DIR = JARVIS_ROOT / "Shared-Outputs"
ARCHIVE_DIR = OUTPUT_DIR / "benchmark-archive"
BENCHMARK_SCRIPT = MCP_SERVER_DIR / "dist" / "run-benchmark.js"


def ensure_directories():
    """Ensure required directories exist."""
    ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)
    logger.info(f"Archive directory: {ARCHIVE_DIR}")


def archive_previous_results():
    """Archive previous benchmark results before running new ones."""
    results_file = OUTPUT_DIR / "benchmark-results.json"
    report_file = OUTPUT_DIR / "model-benchmark-report.md"

    if results_file.exists():
        # Get timestamp from the results file
        try:
            with open(results_file) as f:
                data = json.load(f)
                run_date = data.get('run_date', datetime.now().isoformat())
        except Exception:
            run_date = datetime.now().isoformat()

        # Create archive filename with date
        date_str = run_date.split('T')[0]
        archive_json = ARCHIVE_DIR / f"benchmark-results-{date_str}.json"
        archive_md = ARCHIVE_DIR / f"model-benchmark-report-{date_str}.md"

        # Move files to archive
        if not archive_json.exists():
            results_file.rename(archive_json)
            logger.info(f"Archived: {archive_json}")

        if report_file.exists() and not archive_md.exists():
            report_file.rename(archive_md)
            logger.info(f"Archived: {archive_md}")


def build_mcp_server() -> bool:
    """Build the MCP server TypeScript code."""
    logger.info("Building MCP server...")

    try:
        result = subprocess.run(
            ["npm", "run", "build"],
            cwd=MCP_SERVER_DIR,
            capture_output=True,
            text=True,
            timeout=120
        )

        if result.returncode != 0:
            logger.error(f"Build failed: {result.stderr}")
            return False

        logger.info("Build successful")
        return True

    except subprocess.TimeoutExpired:
        logger.error("Build timed out")
        return False
    except Exception as e:
        logger.error(f"Build error: {e}")
        return False


def run_benchmark(update_prefs: bool = True) -> Optional[Dict[str, Any]]:
    """Run the benchmark and optionally update preferences."""
    logger.info("Starting benchmark run...")

    if not BENCHMARK_SCRIPT.exists():
        logger.error(f"Benchmark script not found: {BENCHMARK_SCRIPT}")
        return None

    cmd = ["node", str(BENCHMARK_SCRIPT), "--output", str(OUTPUT_DIR)]

    if update_prefs:
        cmd.append("--update-prefs")

    try:
        result = subprocess.run(
            cmd,
            cwd=MCP_SERVER_DIR,
            capture_output=True,
            text=True,
            timeout=600  # 10 minute timeout
        )

        logger.info(result.stdout)

        if result.returncode != 0:
            logger.error(f"Benchmark failed: {result.stderr}")
            return None

        # Read and return results
        results_file = OUTPUT_DIR / "benchmark-results.json"
        if results_file.exists():
            with open(results_file) as f:
                return json.load(f)

        return None

    except subprocess.TimeoutExpired:
        logger.error("Benchmark timed out after 10 minutes")
        return None
    except Exception as e:
        logger.error(f"Benchmark error: {e}")
        return None


def generate_summary_report(results: Dict[str, Any]) -> str:
    """Generate a summary report for notifications."""
    summary = []
    summary.append("=" * 60)
    summary.append("JARVIS Model Benchmark - Monthly Report")
    summary.append("=" * 60)
    summary.append(f"Run ID: {results.get('run_id', 'unknown')}")
    summary.append(f"Date: {results.get('run_date', 'unknown')}")
    summary.append(f"Total Tests: {results.get('total_tests', 0)}")
    summary.append(f"Execution Time: {results.get('execution_time_seconds', 0):.2f}s")
    summary.append("")
    summary.append("Recommendations:")
    summary.append("-" * 40)

    for rec in results.get('recommendations', []):
        summary.append(f"  {rec['category']}:")
        summary.append(f"    Recommended: {rec['recommended_model']}")
        summary.append(f"    Fallback: {rec['fallback_model']}")
        summary.append(f"    Confidence: {rec['confidence']}")

    summary.append("")
    summary.append("=" * 60)

    return "\n".join(summary)


def send_notification(summary: str, results: Dict[str, Any]):
    """Send notification about benchmark completion.

    This can be extended to send Slack messages, emails, etc.
    """
    # Log the summary
    logger.info("\n" + summary)

    # Write summary to a notification file
    notification_file = OUTPUT_DIR / "benchmark-notification.txt"
    with open(notification_file, 'w') as f:
        f.write(summary)

    logger.info(f"Notification written to: {notification_file}")

    # TODO: Add Slack notification using MCP Slack server
    # TODO: Add email notification


def cleanup_old_archives(keep_months: int = 12):
    """Remove benchmark archives older than specified months."""
    from datetime import timedelta

    cutoff_date = datetime.now() - timedelta(days=keep_months * 30)

    for archive_file in ARCHIVE_DIR.glob("benchmark-*"):
        try:
            # Extract date from filename
            date_str = archive_file.stem.split('-')[-1]
            file_date = datetime.strptime(date_str, "%Y-%m-%d")

            if file_date < cutoff_date:
                archive_file.unlink()
                logger.info(f"Removed old archive: {archive_file}")
        except Exception:
            pass  # Skip files that don't match expected format


def main():
    """Main entry point for scheduled benchmark."""
    logger.info("=" * 60)
    logger.info("JARVIS Scheduled Model Benchmark")
    logger.info(f"Started at: {datetime.now().isoformat()}")
    logger.info("=" * 60)

    # Ensure directories exist
    ensure_directories()

    # Archive previous results
    archive_previous_results()

    # Build the MCP server
    if not build_mcp_server():
        logger.error("Failed to build MCP server - aborting")
        sys.exit(1)

    # Run benchmark
    results = run_benchmark(update_prefs=True)

    if results:
        # Generate and send summary
        summary = generate_summary_report(results)
        send_notification(summary, results)

        # Cleanup old archives
        cleanup_old_archives(keep_months=12)

        logger.info("Benchmark completed successfully")
        sys.exit(0)
    else:
        logger.error("Benchmark failed")
        sys.exit(1)


if __name__ == "__main__":
    main()
