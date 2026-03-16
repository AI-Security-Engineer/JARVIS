#!/usr/bin/env python3
"""
Shared severity normalization for JARVIS security tooling.
Maps raw tool labels to: CRITICAL, HIGH, MEDIUM, LOW.
"""

from typing import Optional

SEVERITY_ORDER = {
    "CRITICAL": 4,
    "HIGH": 3,
    "MEDIUM": 2,
    "LOW": 1,
}


def normalize_semgrep(raw: Optional[str], rule_hint: str = "") -> str:
    """Map Semgrep severities to standardized labels."""
    sev = (raw or "").upper()
    hint = (rule_hint or "").lower()
    if sev == "ERROR":
        if any(
            k in hint
            for k in ("injection", "rce", "deserialization", "command-injection", "shell-injection")
        ):
            return "CRITICAL"
        return "HIGH"
    if sev == "WARNING":
        return "MEDIUM"
    return "LOW"


def normalize_hadolint(raw: Optional[str]) -> str:
    """Map Hadolint levels to standardized labels."""
    level = (raw or "").lower()
    if level == "error":
        return "HIGH"
    if level == "warning":
        return "MEDIUM"
    return "LOW"


def normalize_sca(raw: Optional[str]) -> str:
    """Map SCA tool severities (Trivy/Grype/OSV) to standardized labels."""
    sev = (raw or "").upper()
    if sev in ("CRITICAL", "HIGH", "MEDIUM", "LOW"):
        return sev
    if sev in ("NEGLIGIBLE", "UNKNOWN"):
        return "LOW"
    return "LOW"


def max_severity(*values: str) -> str:
    """Return highest normalized severity from provided values."""
    normalized = [normalize_sca(v) for v in values if v]
    if not normalized:
        return "LOW"
    return max(normalized, key=lambda s: SEVERITY_ORDER.get(s, 0))
