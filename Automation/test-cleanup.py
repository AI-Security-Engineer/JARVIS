#!/usr/bin/env python3
"""
JARVIS Framework Test Cleanup Script

Automated cleanup of test artifacts, test projects, and test data
after test execution.

Usage:
    python3 Automation/test-cleanup.py [--dry-run] [--keep-artifacts] [--projects] [--reports]

Author: JARVIS Framework Team
Date: January 08, 2026
"""

import argparse
import shutil
import sys
from pathlib import Path
from typing import List, Optional
from datetime import datetime, timedelta

# Add jarvis-common to path
sys.path.insert(0, str(Path(__file__).parent.parent / "jarvis-common"))

try:
    from jarvis_common.logging.logger import JarvisLogger
except ImportError:
    class JarvisLogger:
        def __init__(self, context_name: str):
            self.context_name = context_name
        def info(self, action: str, message: str, context: dict = None):
            print(f"[INFO] {action}: {message}")
        def warning(self, action: str, message: str, context: dict = None):
            print(f"[WARNING] {action}: {message}")


class TestCleanup:
    """Test cleanup manager for JARVIS framework."""

    # Test project prefixes
    TEST_PROJECT_PREFIXES = ["test-", "Test-", "TEST-"]

    # Test artifact patterns
    TEST_ARTIFACT_PATTERNS = [
        "test-*.md",
        "test-*.docx",
        "test-*.json",
        "test-*.png",
        "test-*.jpg",
        "test-execution-*.json",
        "test-report-*.md",
        "test-results-*.json"
    ]

    def __init__(self, workspace_root: Optional[str] = None, dry_run: bool = False):
        """Initialize test cleanup.

        Args:
            workspace_root: JARVIS workspace root directory (default: current directory)
            dry_run: If True, only show what would be cleaned (default: False)
        """
        self.workspace_root = Path(workspace_root) if workspace_root else Path.cwd()
        self.dry_run = dry_run
        self.logger = JarvisLogger(context_name="TestCleanup")

        # Directories to clean
        self.test_directories = [
            self.workspace_root / "Projects",
            self.workspace_root / "test-reports",
            self.workspace_root / "mermaid_images",
            self.workspace_root / "Shared-Outputs" / "assessment",
            self.workspace_root / "Shared-Outputs" / "handoffs"
        ]

        # Statistics
        self.stats = {
            "projects_removed": 0,
            "artifacts_removed": 0,
            "reports_removed": 0,
            "directories_removed": 0,
            "errors": 0
        }

    def find_test_projects(self) -> List[Path]:
        """Find all test projects in Projects directory.

        Returns:
            List of test project paths
        """
        projects_dir = self.workspace_root / "Projects"
        if not projects_dir.exists():
            return []

        test_projects = []
        for item in projects_dir.iterdir():
            if item.is_dir():
                # Check if project name starts with test prefix
                if any(item.name.startswith(prefix) for prefix in self.TEST_PROJECT_PREFIXES):
                    test_projects.append(item)

        return test_projects

    def find_test_artifacts(self, directory: Path, patterns: List[str]) -> List[Path]:
        """Find test artifacts matching patterns.

        Args:
            directory: Directory to search
            patterns: List of glob patterns

        Returns:
            List of matching file paths
        """
        artifacts = []

        if not directory.exists():
            return artifacts

        for pattern in patterns:
            artifacts.extend(directory.glob(pattern))

        return artifacts

    def cleanup_test_projects(self, keep_recent: bool = True, days: int = 7) -> None:
        """Clean up test projects.

        Args:
            keep_recent: If True, keep projects created within last N days
            days: Number of days to keep recent projects (default: 7)
        """
        test_projects = self.find_test_projects()

        if not test_projects:
            self.logger.info("cleanup_test_projects", "No test projects found")
            return

        cutoff_date = datetime.now() - timedelta(days=days) if keep_recent else None

        for project in test_projects:
            # Check if project is recent
            if keep_recent and cutoff_date:
                try:
                    # Get project modification time
                    mtime = datetime.fromtimestamp(project.stat().st_mtime)
                    if mtime > cutoff_date:
                        self.logger.info("cleanup_test_projects", f"Keeping recent project: {project.name}")
                        continue
                except Exception as e:
                    self.logger.warning("cleanup_test_projects", f"Error checking project age: {e}")

            # Remove project
            if self.dry_run:
                self.logger.info("cleanup_test_projects", f"[DRY RUN] Would remove: {project}")
            else:
                try:
                    shutil.rmtree(project)
                    self.stats["projects_removed"] += 1
                    self.logger.info("cleanup_test_projects", f"Removed test project: {project.name}")
                except Exception as e:
                    self.stats["errors"] += 1
                    self.logger.warning("cleanup_test_projects", f"Error removing {project.name}: {e}")

    def cleanup_test_artifacts(self, keep_reports: bool = False) -> None:
        """Clean up test artifacts.

        Args:
            keep_reports: If True, keep test reports (default: False)
        """
        artifacts_removed = 0

        # Clean artifacts in various directories
        for directory in self.test_directories:
            if not directory.exists():
                continue

            artifacts = self.find_test_artifacts(directory, self.TEST_ARTIFACT_PATTERNS)

            for artifact in artifacts:
                # Skip reports if keep_reports is True
                if keep_reports and "report" in artifact.name.lower():
                    continue

                if self.dry_run:
                    self.logger.info("cleanup_test_artifacts", f"[DRY RUN] Would remove: {artifact}")
                else:
                    try:
                        artifact.unlink()
                        artifacts_removed += 1
                        self.logger.info("cleanup_test_artifacts", f"Removed artifact: {artifact.name}")
                    except Exception as e:
                        self.stats["errors"] += 1
                        self.logger.warning("cleanup_test_artifacts", f"Error removing {artifact.name}: {e}")

        self.stats["artifacts_removed"] = artifacts_removed

    def cleanup_test_reports(self, keep_recent: bool = True, days: int = 30) -> None:
        """Clean up old test reports.

        Args:
            keep_recent: If True, keep reports from last N days
            days: Number of days to keep recent reports (default: 30)
        """
        reports_dir = self.workspace_root / "test-reports"
        if not reports_dir.exists():
            return

        cutoff_date = datetime.now() - timedelta(days=days) if keep_recent else None

        for report_file in reports_dir.glob("test-*.json"):
            if keep_recent and cutoff_date:
                try:
                    mtime = datetime.fromtimestamp(report_file.stat().st_mtime)
                    if mtime > cutoff_date:
                        continue
                except Exception:
                    pass

            if self.dry_run:
                self.logger.info("cleanup_test_reports", f"[DRY RUN] Would remove: {report_file}")
            else:
                try:
                    report_file.unlink()
                    self.stats["reports_removed"] += 1
                    self.logger.info("cleanup_test_reports", f"Removed report: {report_file.name}")
                except Exception as e:
                    self.stats["errors"] += 1
                    self.logger.warning("cleanup_test_reports", f"Error removing {report_file.name}: {e}")

    def cleanup_empty_directories(self) -> None:
        """Remove empty test-related directories."""
        for directory in self.test_directories:
            if not directory.exists():
                continue

            try:
                # Check if directory is empty
                if not any(directory.iterdir()):
                    if self.dry_run:
                        self.logger.info("cleanup_empty_directories", f"[DRY RUN] Would remove empty directory: {directory}")
                    else:
                        directory.rmdir()
                        self.stats["directories_removed"] += 1
                        self.logger.info("cleanup_empty_directories", f"Removed empty directory: {directory.name}")
            except Exception as e:
                self.stats["errors"] += 1
                self.logger.warning("cleanup_empty_directories", f"Error checking {directory.name}: {e}")

    def run_cleanup(self,
                    projects: bool = True,
                    artifacts: bool = True,
                    reports: bool = False,
                    keep_recent_projects: bool = True,
                    keep_recent_reports: bool = True,
                    keep_artifacts: bool = False) -> None:
        """Run complete cleanup process.

        Args:
            projects: Clean up test projects
            artifacts: Clean up test artifacts
            reports: Clean up test reports
            keep_recent_projects: Keep recent test projects
            keep_recent_reports: Keep recent test reports
            keep_artifacts: Keep test artifacts (reports)
        """
        self.logger.info("run_cleanup", f"Starting cleanup (dry_run={self.dry_run})")

        if projects:
            self.cleanup_test_projects(keep_recent=keep_recent_projects)

        if artifacts:
            self.cleanup_test_artifacts(keep_reports=keep_artifacts)

        if reports:
            self.cleanup_test_reports(keep_recent=keep_recent_reports)

        self.cleanup_empty_directories()

        # Print summary
        self.print_summary()

    def print_summary(self) -> None:
        """Print cleanup summary."""
        print(f"\n{'='*60}")
        print("Test Cleanup Summary")
        print(f"{'='*60}")
        print(f"Projects Removed: {self.stats['projects_removed']}")
        print(f"Artifacts Removed: {self.stats['artifacts_removed']}")
        print(f"Reports Removed: {self.stats['reports_removed']}")
        print(f"Directories Removed: {self.stats['directories_removed']}")
        print(f"Errors: {self.stats['errors']}")
        print(f"{'='*60}\n")


def main():
    """Main entry point for test cleanup."""
    parser = argparse.ArgumentParser(
        description="JARVIS Framework Test Cleanup Script",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Dry run (show what would be cleaned)
  python3 Automation/test-cleanup.py --dry-run

  # Clean everything except recent projects
  python3 Automation/test-cleanup.py

  # Clean only test projects
  python3 Automation/test-cleanup.py --projects-only

  # Clean everything including recent items
  python3 Automation/test-cleanup.py --no-keep-recent
        """
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be cleaned without actually cleaning"
    )

    parser.add_argument(
        "--keep-artifacts",
        action="store_true",
        help="Keep test artifacts (reports)"
    )

    parser.add_argument(
        "--projects-only",
        action="store_true",
        help="Clean only test projects"
    )

    parser.add_argument(
        "--reports-only",
        action="store_true",
        help="Clean only test reports"
    )

    parser.add_argument(
        "--no-keep-recent",
        action="store_true",
        help="Remove all items regardless of age"
    )

    parser.add_argument(
        "--workspace",
        type=str,
        help="JARVIS workspace root directory (default: current directory)"
    )

    args = parser.parse_args()

    # Initialize cleanup
    cleanup = TestCleanup(workspace_root=args.workspace, dry_run=args.dry_run)

    # Determine what to clean
    clean_projects = args.projects_only or not args.reports_only
    clean_artifacts = not args.projects_only and not args.reports_only
    clean_reports = args.reports_only or (not args.projects_only and not args.keep_artifacts)

    # Run cleanup
    cleanup.run_cleanup(
        projects=clean_projects,
        artifacts=clean_artifacts,
        reports=clean_reports,
        keep_recent_projects=not args.no_keep_recent,
        keep_recent_reports=not args.no_keep_recent,
        keep_artifacts=args.keep_artifacts
    )


if __name__ == "__main__":
    main()
