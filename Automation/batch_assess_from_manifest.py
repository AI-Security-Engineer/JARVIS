#!/usr/bin/env python3
"""
JARVIS Framework — Batch Assessment Orchestrator

Reads a repo-manifest JSON (produced by import_repos_from_csv.py) and runs the
full security scan pipeline for every repo listed. Repos run in parallel up to
--max-parallel workers; each repo's pipeline runs sequentially.

Usage:
  python3 Automation/batch_assess_from_manifest.py \\
    --manifest repo-manifest-20260221-1430.json

  python3 Automation/batch_assess_from_manifest.py \\
    --manifest repo-manifest-20260221-1430.json \\
    --external-only \\
    --max-parallel 3

  # Re-run dashboard only (skip scanning, use existing artifacts):
  python3 Automation/batch_assess_from_manifest.py \\
    --manifest repo-manifest-20260221-1430.json \\
    --skip-scan

Output:
  Shared-Outputs/batch-run-{YYYYMMDD-HHMM}-manifest.json
"""

import json
import logging
import shlex
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional

JARVIS_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(JARVIS_ROOT))

log = logging.getLogger("BatchAssess")


# ---------------------------------------------------------------------------
# Per-repo pipeline
# ---------------------------------------------------------------------------

def _run_pipeline_for_repo(
    repo_entry: Dict,
    skip_scan: bool,
    use_age_tracker: bool,
    output_base: Optional[Path],
    pipeline_extra_args: Optional[List[str]] = None,
) -> Dict:
    """Run the full security scan pipeline for one repo.

    Returns a result dict: {repo, status, artifacts_dir, scan_completed_at, error}
    """
    repo = repo_entry["repo"]
    asset_context = repo_entry.get("asset_context", "")
    start = datetime.now(timezone.utc)

    log.info(f"Starting pipeline for {repo}" + (f" ({asset_context})" if asset_context else ""))

    # Step 1: resolve project folder (ONE REPO = ONE FOLDER)
    artifacts_dir: Optional[Path] = None
    try:
        from Automation.assessment_folder_registry import get_or_create_assessment_folder
        owner, repo_name = repo.split("/", 1)
        project_path = get_or_create_assessment_folder(
            owner, repo_name, create_structure=True
        )
        scan_repos_dir = project_path / "security-scan-repos"
        artifacts_dir = scan_repos_dir / f"{owner}-{repo_name}" / "artifacts"
        log.info(f"  {repo}: project folder → {project_path.name}")
    except Exception as exc:
        log.warning(f"  {repo}: could not determine project folder: {exc}; using Shared-Outputs")
        owner_part, repo_part = (repo.split("/", 1) + ["unknown"])[:2]
        fallback_dir = JARVIS_ROOT / "Shared-Outputs" / "security-scan-repos" / f"{owner_part}-{repo_part}"
        artifacts_dir = fallback_dir / "artifacts"

    # Step 2: run scan (unless --skip-scan)
    if not skip_scan:
        pipeline_cmd = [
            sys.executable,
            str(JARVIS_ROOT / "Automation" / "run-security-scan-pipeline.py"),
            "--repo", repo,
            "--project-folder",
            "--extended",
        ]
        if use_age_tracker:
            pipeline_cmd.append("--age-tracker")
        if output_base:
            pipeline_cmd.extend(["--output-base", str(output_base)])
        if pipeline_extra_args:
            pipeline_cmd.extend(pipeline_extra_args)

        log.info(f"  {repo}: running scan pipeline")
        try:
            result = subprocess.run(
                pipeline_cmd,
                cwd=str(JARVIS_ROOT),
                capture_output=True,
                text=True,
                timeout=1800,  # 30 min per repo
            )
            if result.returncode != 0:
                log.error(f"  {repo}: pipeline exited {result.returncode}\n{result.stderr[:500]}")
                return {
                    "repo": repo,
                    "status": "failed",
                    "artifacts_dir": str(artifacts_dir) if artifacts_dir else None,
                    "scan_completed_at": datetime.now(timezone.utc).isoformat() + "Z",
                    "error": f"Pipeline exit {result.returncode}: {result.stderr[:200]}",
                    "external_facing": repo_entry.get("external_facing", False),
                    "asset_context": asset_context,
                }
            log.info(f"  {repo}: scan complete")
        except subprocess.TimeoutExpired:
            log.error(f"  {repo}: scan timed out after 30 minutes")
            return {
                "repo": repo,
                "status": "failed",
                "artifacts_dir": str(artifacts_dir) if artifacts_dir else None,
                "scan_completed_at": datetime.now(timezone.utc).isoformat() + "Z",
                "error": "Scan timed out (30 min)",
                "external_facing": repo_entry.get("external_facing", False),
                "asset_context": asset_context,
            }
        except Exception as exc:
            log.error(f"  {repo}: unexpected error: {exc}")
            return {
                "repo": repo,
                "status": "failed",
                "artifacts_dir": str(artifacts_dir) if artifacts_dir else None,
                "scan_completed_at": datetime.now(timezone.utc).isoformat() + "Z",
                "error": str(exc),
                "external_facing": repo_entry.get("external_facing", False),
                "asset_context": asset_context,
            }
    else:
        # --skip-scan: if no artifacts dir exists, mark as skipped
        if artifacts_dir and not artifacts_dir.exists():
            log.warning(f"  {repo}: --skip-scan but no artifacts found at {artifacts_dir}; skipping")
            return {
                "repo": repo,
                "status": "skipped",
                "artifacts_dir": str(artifacts_dir),
                "scan_completed_at": datetime.now(timezone.utc).isoformat() + "Z",
                "error": "No existing artifacts (use without --skip-scan first)",
                "external_facing": repo_entry.get("external_facing", False),
                "asset_context": asset_context,
            }
        log.info(f"  {repo}: --skip-scan; using existing artifacts at {artifacts_dir}")

        # Still update age tracker if requested and not done by pipeline
        if use_age_tracker and artifacts_dir and artifacts_dir.exists():
            try:
                from Automation.findings_age_tracker import update_age_db_from_artifacts
                age_result = update_age_db_from_artifacts(artifacts_dir, repo)
                log.info(
                    f"  {repo}: age tracker: {age_result['new']} new, "
                    f"{age_result['existing']} existing"
                )
            except Exception as exc:
                log.warning(f"  {repo}: age tracker update failed: {exc}")

    elapsed = (datetime.now(timezone.utc) - start).total_seconds()
    log.info(f"  {repo}: pipeline done in {elapsed:.0f}s")

    return {
        "repo": repo,
        "status": "success",
        "artifacts_dir": str(artifacts_dir) if artifacts_dir else None,
        "scan_completed_at": datetime.now(timezone.utc).isoformat() + "Z",
        "error": None,
        "external_facing": repo_entry.get("external_facing", False),
        "asset_context": asset_context,
        "team": repo_entry.get("team", ""),
        "environment": repo_entry.get("environment", ""),
        "elapsed_seconds": round(elapsed, 1),
    }


# ---------------------------------------------------------------------------
# Batch runner
# ---------------------------------------------------------------------------

def run_batch(
    manifest_path: Path,
    external_only: bool = False,
    skip_scan: bool = False,
    max_parallel: int = 3,
    output_base: Optional[Path] = None,
    use_age_tracker: bool = True,
    pipeline_extra_args: Optional[List[str]] = None,
) -> dict:
    """Run the full batch assessment for all repos in the manifest.

    Returns a batch-run manifest dict.
    """
    manifest_path = Path(manifest_path).resolve()
    if not manifest_path.exists():
        raise FileNotFoundError(f"Manifest not found: {manifest_path}")

    manifest = json.loads(manifest_path.read_text())
    repos: List[Dict] = manifest.get("repos", [])

    if external_only:
        repos = [r for r in repos if r.get("external_facing")]
        log.info(f"--external-only: {len(repos)} external-facing repos selected")
    else:
        log.info(f"Processing {len(repos)} repos from {manifest_path.name}")

    if not repos:
        log.warning("No repos to process")
        return _build_batch_manifest(manifest_path, [], 0, 0, 0)

    results: List[Dict] = []
    succeeded = 0
    failed = 0
    skipped = 0

    with ThreadPoolExecutor(max_workers=max_parallel) as executor:
        future_to_repo = {
            executor.submit(
                _run_pipeline_for_repo,
                repo_entry,
                skip_scan,
                use_age_tracker,
                output_base,
                pipeline_extra_args,
            ): repo_entry["repo"]
            for repo_entry in repos
        }
        for future in as_completed(future_to_repo):
            repo_name = future_to_repo[future]
            try:
                result = future.result()
            except Exception as exc:
                log.error(f"Unhandled error for {repo_name}: {exc}")
                result = {
                    "repo": repo_name,
                    "status": "failed",
                    "artifacts_dir": None,
                    "scan_completed_at": datetime.now(timezone.utc).isoformat() + "Z",
                    "error": str(exc),
                }
            results.append(result)
            status = result.get("status", "failed")
            if status == "success":
                succeeded += 1
            elif status == "skipped":
                skipped += 1
            else:
                failed += 1
            log.info(f"Completed [{status.upper()}]: {repo_name}")

    batch_manifest = _build_batch_manifest(
        manifest_path, results, succeeded, failed, skipped
    )

    # Write batch run manifest
    shared_outputs = JARVIS_ROOT / "Shared-Outputs"
    shared_outputs.mkdir(parents=True, exist_ok=True)
    date_str = datetime.now().strftime("%Y%m%d-%H%M")
    out_path = shared_outputs / f"batch-run-{date_str}-manifest.json"
    out_path.write_text(json.dumps(batch_manifest, indent=2))
    log.info(f"Batch run manifest: {out_path}")

    print(
        f"\n{'='*60}\n"
        f"Batch complete: {succeeded} succeeded, {failed} failed, {skipped} skipped\n"
        f"Batch manifest: {out_path}\n"
        f"{'='*60}"
    )
    return batch_manifest


def _build_batch_manifest(
    manifest_path: Path,
    results: List[Dict],
    succeeded: int,
    failed: int,
    skipped: int,
) -> dict:
    return {
        "generated": datetime.now(timezone.utc).isoformat() + "Z",
        "manifest_source": str(manifest_path),
        "summary": {
            "total": len(results),
            "succeeded": succeeded,
            "failed": failed,
            "skipped": skipped,
        },
        "repos": results,
    }


# ---------------------------------------------------------------------------
# Logging setup
# ---------------------------------------------------------------------------

def _setup_logging() -> None:
    logs_dir = JARVIS_ROOT / "logs" / "operations"
    logs_dir.mkdir(parents=True, exist_ok=True)
    date_str = datetime.now().strftime("%Y%m%d")
    log_file = logs_dir / f"batch-assess-{date_str}.log"
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - BatchAssess - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler(sys.stdout),
        ],
    )


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main() -> None:
    import argparse

    _setup_logging()

    parser = argparse.ArgumentParser(
        description="JARVIS Batch Assessment Orchestrator — run full pipeline for N repos"
    )
    parser.add_argument("--manifest", required=True, metavar="JSON",
                        help="Path to repo-manifest JSON (from import_repos_from_csv.py)")
    parser.add_argument("--external-only", action="store_true",
                        help="Only scan repos with external_facing=true")
    parser.add_argument("--skip-scan", action="store_true",
                        help="Skip scanning; use existing artifacts (re-run dashboard only)")
    parser.add_argument("--max-parallel", type=int, default=3, metavar="N",
                        help="Max parallel repo scans (default: 3)")
    parser.add_argument("--output-base", metavar="DIR",
                        help="Override base output directory for scan artifacts")
    parser.add_argument("--no-age-tracker", action="store_true",
                        help="Skip age tracker update (default: update age DB)")
    parser.add_argument("--pipeline-args", metavar="ARGS",
                        help="Extra args for run-security-scan-pipeline.py (e.g. \"--scan-categories sca,sbom --include-ownership\")")
    args = parser.parse_args()

    output_base = Path(args.output_base).expanduser().resolve() if args.output_base else None
    pipeline_extra = shlex.split(args.pipeline_args) if getattr(args, "pipeline_args", None) else None

    run_batch(
        manifest_path=Path(args.manifest),
        external_only=args.external_only,
        skip_scan=args.skip_scan,
        max_parallel=args.max_parallel,
        output_base=output_base,
        use_age_tracker=not args.no_age_tracker,
        pipeline_extra_args=pipeline_extra,
    )


if __name__ == "__main__":
    main()
