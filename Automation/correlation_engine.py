#!/usr/bin/env python3
"""
Multi-tool correlation engine for JARVIS security scan pipeline.

Correlates findings across multiple tools to provide:
- SCA cross-validation (Trivy + OSV-Scanner + Grype)
- Secrets cross-check (Trivy secrets + Gitleaks)
- IaC cross-check (Trivy misconfig + Checkov)
- Discrepancy reporting (tool X found it, tool Y did not)
- Confidence scoring (tools_agreeing / tools_checked)

Uses severity_mapping.py for normalization (preserves API signatures).
Reads artifact JSONs from the standard layout:
  <base>/<owner>-<repo>/artifacts/{tool}.json

Contract compliance:
- Severity output: CRITICAL|HIGH|MEDIUM|LOW (per report contract)
- Does not modify source artifacts
- Output: correlation-report.json

Author: JARVIS Framework (vqi worktree)
Date: 2026-02-11
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

JARVIS_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(JARVIS_ROOT))

try:
    from Automation.severity_mapping import normalize_sca, max_severity
except ImportError:
    # Fallback if severity_mapping not yet available in this worktree
    def normalize_sca(raw: Optional[str]) -> str:
        sev = (raw or "").upper()
        return sev if sev in ("CRITICAL", "HIGH", "MEDIUM", "LOW") else "LOW"

    def max_severity(*values: str) -> str:
        order = {"CRITICAL": 4, "HIGH": 3, "MEDIUM": 2, "LOW": 1}
        normalized = [normalize_sca(v) for v in values if v]
        return max(normalized, key=lambda s: order.get(s, 0)) if normalized else "LOW"


# ── SCA correlation ─────────────────────────────────────────────────────────


def _normalize_vuln_id(vid: str) -> str:
    """Normalize vulnerability ID for cross-tool matching."""
    return (vid or "").strip().upper()


def _pkg_key(name: str, version: str) -> str:
    """Normalized package key for matching."""
    return f"{(name or '').strip().lower()}@{(version or '').strip()}"


def _load_trivy_vulns(artifacts_dir: Path) -> List[Dict[str, Any]]:
    """Load Trivy vulnerability findings."""
    trivy_json = artifacts_dir / "trivy.json"
    if not trivy_json.exists():
        return []
    try:
        data = json.loads(trivy_json.read_text())
        results = []
        for r in data.get("Results", []):
            for v in r.get("Vulnerabilities") or []:
                results.append(
                    {
                        "tool": "trivy",
                        "vuln_id": v.get("VulnerabilityID", ""),
                        "package": v.get("PkgName", ""),
                        "version": v.get("InstalledVersion", ""),
                        "severity": normalize_sca(v.get("Severity")),
                        "title": v.get("Title", ""),
                    }
                )
        return results
    except Exception:
        return []


def _load_osv_vulns(artifacts_dir: Path) -> List[Dict[str, Any]]:
    """Load OSV-Scanner vulnerability findings."""
    osv_json = artifacts_dir / "osv-scanner.json"
    if not osv_json.exists():
        return []
    try:
        data = json.loads(osv_json.read_text())
        results = []
        for res in data.get("results", []):
            for pkg in res.get("packages", []):
                pkg_info = pkg.get("package", {})
                pkg_name = pkg_info.get("name", "")
                pkg_version = pkg_info.get("version", "")
                for group in pkg.get("groups", []):
                    for vid in group.get("ids", []):
                        sev = group.get("max_severity", "")
                        results.append(
                            {
                                "tool": "osv-scanner",
                                "vuln_id": vid,
                                "package": pkg_name,
                                "version": pkg_version,
                                "severity": normalize_sca(sev) if sev else "LOW",
                                "title": "",
                            }
                        )
                # Also check aliases
                for vuln in pkg.get("vulnerabilities", []):
                    primary_id = vuln.get("id", "")
                    for alias in vuln.get("aliases", []):
                        if alias != primary_id:
                            results.append(
                                {
                                    "tool": "osv-scanner",
                                    "vuln_id": alias,
                                    "package": pkg_name,
                                    "version": pkg_version,
                                    "severity": "LOW",
                                    "title": "",
                                }
                            )
        return results
    except Exception:
        return []


def _load_grype_vulns(artifacts_dir: Path) -> List[Dict[str, Any]]:
    """Load Grype vulnerability findings."""
    grype_json = artifacts_dir / "grype.json"
    if not grype_json.exists():
        return []
    try:
        data = json.loads(grype_json.read_text())
        results = []
        for match in data.get("matches", []):
            vuln = match.get("vulnerability", {})
            artifact = match.get("artifact", {})
            results.append(
                {
                    "tool": "grype",
                    "vuln_id": vuln.get("id", ""),
                    "package": artifact.get("name", ""),
                    "version": artifact.get("version", ""),
                    "severity": normalize_sca(vuln.get("severity")),
                    "title": vuln.get("description", "")[:200],
                }
            )
        return results
    except Exception:
        return []


def correlate_sca(artifacts_dir: Path) -> Dict[str, Any]:
    """Correlate SCA findings across Trivy, OSV-Scanner, and Grype."""
    trivy = _load_trivy_vulns(artifacts_dir)
    osv = _load_osv_vulns(artifacts_dir)
    grype = _load_grype_vulns(artifacts_dir)

    tools_checked = []
    if trivy:
        tools_checked.append("trivy")
    if osv:
        tools_checked.append("osv-scanner")
    if grype:
        tools_checked.append("grype")

    # Build correlation map: key = (normalized_vuln_id, pkg_key)
    correlation_map: Dict[Tuple[str, str], Dict[str, Any]] = {}

    all_findings = trivy + osv + grype
    for f in all_findings:
        vid = _normalize_vuln_id(f["vuln_id"])
        pkey = _pkg_key(f["package"], f["version"])
        key = (vid, pkey)

        if key not in correlation_map:
            correlation_map[key] = {
                "vuln_id": vid,
                "package": f["package"],
                "version": f["version"],
                "tools": set(),
                "severities": [],
                "title": f.get("title", ""),
            }
        correlation_map[key]["tools"].add(f["tool"])
        correlation_map[key]["severities"].append(f["severity"])

    # Build results
    correlated = []  # 2+ tools agree
    single_tool = []  # Only 1 tool found it
    for key, info in correlation_map.items():
        entry = {
            "vuln_id": info["vuln_id"],
            "package": info["package"],
            "version": info["version"],
            "tools": sorted(info["tools"]),
            "tool_count": len(info["tools"]),
            "severity": max_severity(*info["severities"]),
            "confidence": round(len(info["tools"]) / max(len(tools_checked), 1), 2),
            "title": info["title"],
        }
        if len(info["tools"]) >= 2:
            correlated.append(entry)
        else:
            single_tool.append(entry)

    # Discrepancies: findings in one tool that other tools should have found
    discrepancies = []
    for entry in single_tool:
        if entry["severity"] in ("CRITICAL", "HIGH"):
            missing_tools = [t for t in tools_checked if t not in entry["tools"]]
            if missing_tools:
                discrepancies.append(
                    {
                        "vuln_id": entry["vuln_id"],
                        "package": entry["package"],
                        "version": entry["version"],
                        "found_by": entry["tools"],
                        "not_found_by": missing_tools,
                        "severity": entry["severity"],
                        "action": "REVIEW - high severity finding from single tool",
                    }
                )

    return {
        "category": "SCA",
        "tools_checked": tools_checked,
        "total_unique_findings": len(correlation_map),
        "correlated_count": len(correlated),
        "single_tool_count": len(single_tool),
        "discrepancy_count": len(discrepancies),
        "correlation_rate": round(len(correlated) / max(len(correlation_map), 1) * 100, 1),
        "correlated": sorted(correlated, key=lambda x: (-x["tool_count"], x["vuln_id"])),
        "single_tool_findings": sorted(single_tool, key=lambda x: x["vuln_id"]),
        "discrepancies": discrepancies,
    }


# ── Secrets correlation ─────────────────────────────────────────────────────


def _load_trivy_secrets(artifacts_dir: Path) -> List[Dict[str, Any]]:
    """Load Trivy secret findings."""
    trivy_json = artifacts_dir / "trivy.json"
    if not trivy_json.exists():
        return []
    try:
        data = json.loads(trivy_json.read_text())
        results = []
        for r in data.get("Results", []):
            target = r.get("Target", "")
            for s in r.get("Secrets") or []:
                results.append(
                    {
                        "tool": "trivy",
                        "file": target,
                        "rule_id": s.get("RuleID", ""),
                        "category": s.get("Category", ""),
                        "title": s.get("Title", ""),
                        "start_line": s.get("StartLine", 0),
                        "end_line": s.get("EndLine", 0),
                        "severity": normalize_sca(s.get("Severity", "MEDIUM")),
                    }
                )
        return results
    except Exception:
        return []


def _load_gitleaks_secrets(artifacts_dir: Path) -> List[Dict[str, Any]]:
    """Load Gitleaks findings."""
    gitleaks_json = artifacts_dir / "gitleaks.json"
    if not gitleaks_json.exists():
        return []
    try:
        data = json.loads(gitleaks_json.read_text())
        if not isinstance(data, list):
            return []
        results = []
        for item in data:
            results.append(
                {
                    "tool": "gitleaks",
                    "file": item.get("File", ""),
                    "rule_id": item.get("RuleID", ""),
                    "category": item.get("Description", ""),
                    "title": item.get("Match", "")[:100],
                    "start_line": item.get("StartLine", 0),
                    "end_line": item.get("EndLine", 0),
                    "severity": "HIGH",  # Gitleaks doesn't have severity levels
                }
            )
        return results
    except Exception:
        return []


def correlate_secrets(artifacts_dir: Path) -> Dict[str, Any]:
    """Correlate secret findings across Trivy and Gitleaks."""
    trivy_secrets = _load_trivy_secrets(artifacts_dir)
    gitleaks_secrets = _load_gitleaks_secrets(artifacts_dir)

    tools_checked = []
    if trivy_secrets is not None:
        tools_checked.append("trivy-secrets")
    if gitleaks_secrets is not None:
        tools_checked.append("gitleaks")

    # Match by file + approximate line range
    correlation_map: Dict[str, Dict[str, Any]] = {}

    for s in trivy_secrets + gitleaks_secrets:
        # Normalize key: file + line range bucket (within 5 lines)
        file_key = s["file"].strip().lower()
        line_bucket = s["start_line"] // 5
        key = f"{file_key}:{line_bucket}:{s['rule_id']}"

        if key not in correlation_map:
            correlation_map[key] = {
                "file": s["file"],
                "rule_id": s["rule_id"],
                "category": s["category"],
                "start_line": s["start_line"],
                "tools": set(),
                "severities": [],
            }
        correlation_map[key]["tools"].add(s["tool"])
        correlation_map[key]["severities"].append(s["severity"])

    correlated = []
    single_tool = []
    for key, info in correlation_map.items():
        entry = {
            "file": info["file"],
            "rule_id": info["rule_id"],
            "category": info["category"],
            "start_line": info["start_line"],
            "tools": sorted(info["tools"]),
            "tool_count": len(info["tools"]),
            "severity": max_severity(*info["severities"]),
            "confidence": round(len(info["tools"]) / max(len(tools_checked), 1), 2),
        }
        if len(info["tools"]) >= 2:
            correlated.append(entry)
        else:
            single_tool.append(entry)

    return {
        "category": "Secrets",
        "tools_checked": tools_checked,
        "total_unique_findings": len(correlation_map),
        "correlated_count": len(correlated),
        "single_tool_count": len(single_tool),
        "correlation_rate": round(len(correlated) / max(len(correlation_map), 1) * 100, 1),
        "correlated": correlated,
        "single_tool_findings": single_tool,
    }


# ── IaC correlation ─────────────────────────────────────────────────────────


def _load_trivy_misconfig(artifacts_dir: Path) -> List[Dict[str, Any]]:
    """Load Trivy misconfiguration findings."""
    trivy_json = artifacts_dir / "trivy.json"
    if not trivy_json.exists():
        return []
    try:
        data = json.loads(trivy_json.read_text())
        results = []
        for r in data.get("Results", []):
            target = r.get("Target", "")
            for m in r.get("Misconfigurations") or []:
                results.append(
                    {
                        "tool": "trivy-misconfig",
                        "file": target,
                        "rule_id": m.get("ID", ""),
                        "title": m.get("Title", ""),
                        "severity": normalize_sca(m.get("Severity")),
                        "type": m.get("Type", ""),
                    }
                )
        return results
    except Exception:
        return []


def _load_checkov_findings(artifacts_dir: Path) -> List[Dict[str, Any]]:
    """Load Checkov failed checks."""
    checkov_json = artifacts_dir / "checkov.json"
    if not checkov_json.exists():
        return []
    try:
        data = json.loads(checkov_json.read_text())
        results = []
        items = data if isinstance(data, list) else [data]
        for item in items:
            if not isinstance(item, dict):
                continue
            for check in item.get("results", {}).get("failed_checks", []):
                results.append(
                    {
                        "tool": "checkov",
                        "file": check.get("file_path", ""),
                        "rule_id": check.get("check_id", ""),
                        "title": check.get("check_name", ""),
                        "severity": normalize_sca(check.get("severity", "MEDIUM")),
                        "type": check.get("check_type", ""),
                    }
                )
        return results
    except Exception:
        return []


def correlate_iac(artifacts_dir: Path) -> Dict[str, Any]:
    """Correlate IaC findings across Trivy misconfig and Checkov."""
    trivy_misconfig = _load_trivy_misconfig(artifacts_dir)
    checkov_findings = _load_checkov_findings(artifacts_dir)

    tools_checked = []
    if trivy_misconfig is not None:
        tools_checked.append("trivy-misconfig")
    if checkov_findings is not None:
        tools_checked.append("checkov")

    # Match by file + rule category
    correlation_map: Dict[str, Dict[str, Any]] = {}

    for f in trivy_misconfig + checkov_findings:
        file_key = f["file"].strip().lower()
        key = f"{file_key}:{f['rule_id']}"

        if key not in correlation_map:
            correlation_map[key] = {
                "file": f["file"],
                "rule_id": f["rule_id"],
                "title": f["title"],
                "tools": set(),
                "severities": [],
            }
        correlation_map[key]["tools"].add(f["tool"])
        correlation_map[key]["severities"].append(f["severity"])

    correlated = []
    single_tool = []
    for key, info in correlation_map.items():
        entry = {
            "file": info["file"],
            "rule_id": info["rule_id"],
            "title": info["title"],
            "tools": sorted(info["tools"]),
            "tool_count": len(info["tools"]),
            "severity": max_severity(*info["severities"]),
            "confidence": round(len(info["tools"]) / max(len(tools_checked), 1), 2),
        }
        if len(info["tools"]) >= 2:
            correlated.append(entry)
        else:
            single_tool.append(entry)

    return {
        "category": "IaC",
        "tools_checked": tools_checked,
        "total_unique_findings": len(correlation_map),
        "correlated_count": len(correlated),
        "single_tool_count": len(single_tool),
        "correlation_rate": round(len(correlated) / max(len(correlation_map), 1) * 100, 1),
        "correlated": correlated,
        "single_tool_findings": single_tool,
    }


# ── Full correlation report ─────────────────────────────────────────────────


def build_correlation_report(artifacts_dir: Path) -> Dict[str, Any]:
    """Build complete multi-tool correlation report."""
    sca = correlate_sca(artifacts_dir)
    secrets = correlate_secrets(artifacts_dir)
    iac = correlate_iac(artifacts_dir)

    total_findings = (
        sca["total_unique_findings"]
        + secrets["total_unique_findings"]
        + iac["total_unique_findings"]
    )
    total_correlated = (
        sca["correlated_count"] + secrets["correlated_count"] + iac["correlated_count"]
    )

    return {
        "correlation_report_version": "1.0.0",
        "artifacts_dir": str(artifacts_dir),
        "summary": {
            "total_unique_findings": total_findings,
            "total_correlated": total_correlated,
            "overall_correlation_rate": round(total_correlated / max(total_findings, 1) * 100, 1),
            "sca_tools": len(sca["tools_checked"]),
            "secret_tools": len(secrets["tools_checked"]),
            "iac_tools": len(iac["tools_checked"]),
            "sca_discrepancies": sca.get("discrepancy_count", 0),
        },
        "sca": sca,
        "secrets": secrets,
        "iac": iac,
    }


# ── CLI ─────────────────────────────────────────────────────────────────────


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Multi-tool correlation engine for security scan artifacts"
    )
    parser.add_argument("--artifacts-dir", required=True, help="Path to artifacts directory")
    parser.add_argument("--output", default=None, help="Output path for correlation-report.json")
    parser.add_argument("--quiet", action="store_true")
    args = parser.parse_args()

    artifacts_dir = Path(args.artifacts_dir).resolve()
    if not artifacts_dir.is_dir():
        print(f"Error: Not a directory: {artifacts_dir}", file=sys.stderr)
        return 1

    report = build_correlation_report(artifacts_dir)

    if not args.quiet:
        s = report["summary"]
        print(f"Correlation Report: {artifacts_dir}")
        print(f"  Total findings: {s['total_unique_findings']}")
        print(f"  Correlated (2+ tools): {s['total_correlated']}")
        print(f"  Correlation rate: {s['overall_correlation_rate']}%")
        print(
            f"  SCA tools: {s['sca_tools']} | Secret tools: {s['secret_tools']} | IaC tools: {s['iac_tools']}"
        )
        if s["sca_discrepancies"] > 0:
            print(f"  SCA discrepancies (HIGH/CRIT single-tool): {s['sca_discrepancies']}")

    output_path = Path(args.output) if args.output else artifacts_dir / "correlation-report.json"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2, default=str))
    if not args.quiet:
        print(f"  Output: {output_path}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
