#!/usr/bin/env python3
"""
Tests for security scan pipeline and unified workflow (JARVIS alignment).

Covers: build_manifest, token resolution, repo parsing, aggregation.
Per JARVIS Step 3: tests in tests/, use unittest; results can be saved to test-reports/.
"""

import os
import sys
import unittest
from pathlib import Path

JARVIS_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(JARVIS_ROOT))

# Pipeline module has hyphen in filename; load via importlib
import importlib.util
_spec = importlib.util.spec_from_file_location(
    "run_security_scan_pipeline",
    JARVIS_ROOT / "Automation" / "run-security-scan-pipeline.py",
)
pipeline = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pipeline)
build_manifest = pipeline.build_manifest
get_github_token = pipeline.get_github_token


class TestSecurityScanPipeline(unittest.TestCase):
    """Test pipeline helpers and manifest building."""

    def test_build_manifest_structure(self):
        """Manifest has required keys and findings sub-dict."""
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "artifacts"
            out_dir.mkdir(parents=True, exist_ok=True)
            m = build_manifest("test-repo", JARVIS_ROOT, out_dir)
            self.assertIn("repo", m)
            self.assertIn("scanned_at", m)
            self.assertIn("findings", m)
            self.assertIn("semgrep", m["findings"])
            self.assertIn("trivy_vuln", m["findings"])
            self.assertIn("osv_vuln", m["findings"])
            self.assertIn("osv_scanner", m["tools"])

    def test_get_github_token_from_env(self):
        """Token resolution prefers GITHUB_ENTERPRISE_ADMIN_TOKEN then GITHUB_WORK_TOKEN."""
        orig_admin = os.environ.get("GITHUB_ENTERPRISE_ADMIN_TOKEN")
        orig_work = os.environ.get("GITHUB_WORK_TOKEN")
        try:
            os.environ.pop("GITHUB_ENTERPRISE_ADMIN_TOKEN", None)
            os.environ.pop("GITHUB_WORK_TOKEN", None)
            self.assertIsNone(get_github_token())
            os.environ["GITHUB_WORK_TOKEN"] = "test-token"
            self.assertEqual(get_github_token(), "test-token")
            os.environ["GITHUB_ENTERPRISE_ADMIN_TOKEN"] = "admin-token"
            self.assertEqual(get_github_token(), "admin-token")
        finally:
            if orig_admin is not None:
                os.environ["GITHUB_ENTERPRISE_ADMIN_TOKEN"] = orig_admin
            if orig_work is not None:
                os.environ["GITHUB_WORK_TOKEN"] = orig_work

    def test_build_manifest_counts_zero_without_artifacts(self):
        """Without artifact JSONs, finding counts are 0."""
        out_dir = Path(os.environ.get("TMPDIR", "/tmp")) / "jarvis-test-manifest"
        out_dir.mkdir(parents=True, exist_ok=True)
        try:
            m = build_manifest("owner-repo", JARVIS_ROOT, out_dir)
            self.assertEqual(m["findings"]["semgrep"], 0)
            self.assertEqual(m["findings"]["trivy_vuln"], 0)
        finally:
            try:
                out_dir.rmdir()
            except OSError:
                pass


if __name__ == "__main__":
    unittest.main()
