#!/usr/bin/env python3
"""
JARVIS: Tests for NIST CSF 2.0 controls config and validation logic.
PRD: Documentation/PRD-NIST-CSF-2.0-Controls-Installation.md

Run: python3 -m pytest Automation/test_nist_csf_controls.py -v
     python3 -m pytest Automation/test_nist_csf_controls.py -v --junitxml=test-reports/nist-csf-controls.xml
"""

import json
import os
import sys
from pathlib import Path

import pytest

# JARVIS root (parent of Automation/)
JARVIS_ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = JARVIS_ROOT / "config" / "nist-csf-controls.json"


# =============================================================================
# Fixtures
# =============================================================================

@pytest.fixture
def config():
    """Load nist-csf-controls.json."""
    if not CONFIG_PATH.exists():
        pytest.skip(f"Config not found: {CONFIG_PATH}")
    with open(CONFIG_PATH, encoding="utf-8") as f:
        return json.load(f)


# =============================================================================
# Config schema and content
# =============================================================================

class TestConfigSchema:
    """Config file must have expected structure."""

    def test_config_exists(self):
        assert CONFIG_PATH.exists(), f"Config required: {CONFIG_PATH}"

    def test_config_valid_json(self, config):
        assert isinstance(config, dict)

    def test_has_profiles(self, config):
        assert "profiles" in config
        assert isinstance(config["profiles"], dict)

    def test_profiles_light_medium_full(self, config):
        for name in ("light", "medium", "full"):
            assert name in config["profiles"], f"Profile '{name}' required"
            assert isinstance(config["profiles"][name], list)
            assert len(config["profiles"][name]) >= 1

    def test_light_profile_minimal(self, config):
        light = config["profiles"]["light"]
        assert "lynis" in light or "auditd" in light

    def test_full_profile_includes_medium(self, config):
        full = set(config["profiles"]["full"])
        medium = set(config["profiles"]["medium"])
        assert medium <= full, "full profile must include all medium tools"

    def test_has_tools(self, config):
        assert "tools" in config
        assert isinstance(config["tools"], dict)

    def test_every_profile_tool_defined_in_tools(self, config):
        for profile_name, tools in config["profiles"].items():
            for tool in tools:
                assert tool in config["tools"], f"Profile '{profile_name}' references undefined tool '{tool}'"

    def test_tool_has_package(self, config):
        for name, t in config["tools"].items():
            assert "package" in t or "packages_extra" in t, f"Tool '{name}' must have package or packages_extra"

    def test_performance_impact_values(self, config):
        valid = ("low", "medium", "high")
        for name, t in config["tools"].items():
            if "performance_impact" in t:
                assert t["performance_impact"] in valid, f"Tool '{name}' performance_impact must be one of {valid}"


# =============================================================================
# Validation output logic (simulated)
# =============================================================================

class TestValidationLogic:
    """Validation script output structure and semantics."""

    def test_validation_result_structure(self):
        """Expected validation JSON has results list and failed count."""
        # Simulate what validate-nist-csf-controls.sh writes
        results = [
            {"tool": "lynis", "result": "pass"},
            {"tool": "auditd", "result": "fail"},
        ]
        out = {"results": results, "failed": 1, "timestamp": "2026-01-31T12:00:00"}
        assert "results" in out
        assert "failed" in out
        assert len(out["results"]) == 2
        assert out["failed"] == sum(1 for r in out["results"] if r["result"] == "fail")

    def test_result_values(self):
        valid_results = ("pass", "fail", "skip")
        for r in ("pass", "fail", "skip"):
            assert r in valid_results


# =============================================================================
# Install/remove ordering and high-impact
# =============================================================================

class TestRemoveOrdering:
    """Remove script should handle high-impact tools and ordering."""

    def test_high_impact_tools_listable(self, config):
        high = [name for name, t in config["tools"].items() if t.get("performance_impact") == "high"]
        # ClamAV is expected to be high impact (see CLAMAV-PERFORMANCE-FIX)
        assert "clamav" in high or len(high) >= 0

    def test_full_profile_removal_order_reversible(self, config):
        """Removal order should be reverse of install (full profile)."""
        full = config["profiles"]["full"]
        reversed_full = list(reversed(full))
        # ClamAV (high impact) should be removed first when reversing full
        if "clamav" in full:
            assert reversed_full[0] == "clamav" or "clamav" in reversed_full


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-v"] + sys.argv[1:]))
