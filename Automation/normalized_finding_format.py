#!/usr/bin/env python3
"""
JARVIS Framework — Normalized Finding Format (NFF)

Tool-agnostic abstraction layer for security findings. Any scanner output
(SAST, DAST, SCA, SBOM, manual) normalizes to a canonical dict so that
downstream consumers (threat models, compliance mapping, attack paths,
dashboards) work identically regardless of the source tool.

Usage:
    from normalized_finding_format import load_all_findings, group_by_severity

    findings = load_all_findings(Path("project/reports/artifacts"))
    by_sev   = group_by_severity(findings)
"""

from __future__ import annotations

import json
import os
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, TypedDict

JARVIS_ROOT = Path(__file__).resolve().parent.parent

from Automation.severity_mapping import (
    normalize_dast,
    normalize_manual,
    normalize_sca,
    normalize_semgrep,
)


# ---------------------------------------------------------------------------
# Canonical schema
# ---------------------------------------------------------------------------

class NormalizedFinding(TypedDict, total=False):
    id: str
    title: str
    severity: str           # CRITICAL | HIGH | MEDIUM | LOW
    tool: str               # human-readable tool name
    category: str           # normalized category for framework mapping
    cwe: List[str]          # e.g. ["CWE-693"]
    description: str
    location: str           # file path, URL, or endpoint
    evidence: str           # raw evidence snippet
    blast_type: str         # for attack-path generation
    stride: List[str]       # STRIDE categories
    remediation: str
    confidence: str         # confirmed | likely | possible


def _gen_id(prefix: str = "nff-") -> str:
    return f"{prefix}{uuid.uuid4().hex[:12]}"


# ---------------------------------------------------------------------------
# STRIDE + blast_type inference tables
# ---------------------------------------------------------------------------

_CATEGORY_STRIDE: Dict[str, List[str]] = {
    "missing_csp":        ["information_disclosure", "tampering"],
    "missing_hsts":       ["information_disclosure", "tampering"],
    "session_exposure":   ["spoofing", "information_disclosure"],
    "info_disclosure":    ["information_disclosure"],
    "env_separation":     ["information_disclosure"],
    "monitoring_gap":     ["denial_of_service", "repudiation"],
    "supply_chain_cdn":   ["tampering", "spoofing"],
    "session_mgmt":       ["denial_of_service", "repudiation"],
    "sast_injection":     ["tampering", "elevation_of_privilege"],
    "sast_xss":           ["tampering", "spoofing"],
    "sast_sqli":          ["tampering", "elevation_of_privilege"],
    "sast_ssrf":          ["information_disclosure", "tampering"],
    "sast_config":        ["information_disclosure", "elevation_of_privilege"],
    "sca_critical":       ["elevation_of_privilege", "tampering", "denial_of_service"],
    "sca_high":           ["elevation_of_privilege", "tampering"],
    "secret_detected":    ["information_disclosure", "spoofing"],
    "iac_misconfig":      ["information_disclosure", "elevation_of_privilege"],
    "container_misconfig": ["elevation_of_privilege"],
    "dast_header":        ["information_disclosure", "tampering"],
    "dast_injection":     ["tampering", "elevation_of_privilege"],
    "dast_info":          ["information_disclosure"],
    "dast_config":        ["information_disclosure", "elevation_of_privilege"],
    "port_exposure":      ["information_disclosure", "elevation_of_privilege"],
}

_CATEGORY_BLAST: Dict[str, str] = {
    "missing_csp":        "xss",
    "missing_hsts":       "iac_misconfig",
    "session_exposure":   "auth_bypass",
    "info_disclosure":    "default",
    "env_separation":     "iac_misconfig",
    "monitoring_gap":     "default",
    "supply_chain_cdn":   "dependency_vuln",
    "session_mgmt":       "auth_bypass",
    "sast_injection":     "rce",
    "sast_xss":           "xss",
    "sast_sqli":          "sqli",
    "sast_ssrf":          "ssrf",
    "sast_config":        "iac_misconfig",
    "sca_critical":       "dependency_vuln",
    "sca_high":           "dependency_vuln",
    "secret_detected":    "secret_exposure",
    "iac_misconfig":      "iac_misconfig",
    "container_misconfig": "iac_misconfig",
    "dast_header":        "iac_misconfig",
    "dast_injection":     "sqli",
    "dast_info":          "default",
    "dast_config":        "iac_misconfig",
    "port_exposure":      "default",
}


def _infer_stride(category: str, explicit: Optional[List[str]] = None) -> List[str]:
    if explicit:
        return explicit
    return _CATEGORY_STRIDE.get(category, ["information_disclosure"])


def _infer_blast_type(category: str, explicit: Optional[str] = None) -> str:
    if explicit:
        return explicit
    return _CATEGORY_BLAST.get(category, "default")


# ---------------------------------------------------------------------------
# Per-tool parsers
# ---------------------------------------------------------------------------

def parse_zap(json_path: Path) -> List[NormalizedFinding]:
    """Parse OWASP ZAP JSON report (API or traditional)."""
    data = json.loads(json_path.read_text())
    findings: List[NormalizedFinding] = []

    alerts = []
    if isinstance(data, dict):
        for site in data.get("site", [data] if "alerts" in data else []):
            alerts.extend(site.get("alerts", []))
        alerts.extend(data.get("alerts", []))
    elif isinstance(data, list):
        alerts = data

    for alert in alerts:
        risk = alert.get("riskcode", alert.get("risk", "0"))
        risk_int = int(risk) if str(risk).isdigit() else 0
        sev = normalize_dast(str(risk_int), "zap")

        cwe_raw = alert.get("cweid", "")
        cwes = [f"CWE-{cwe_raw}"] if cwe_raw and str(cwe_raw) != "0" else []

        name = alert.get("alert", alert.get("name", "ZAP Finding"))
        desc = alert.get("desc", alert.get("description", ""))
        solution = alert.get("solution", "")
        evidence_raw = alert.get("evidence", "")
        url = ""
        instances = alert.get("instances", [])
        if instances and isinstance(instances, list):
            url = instances[0].get("uri", instances[0].get("url", ""))
        if not url:
            url = alert.get("url", alert.get("uri", ""))

        cat = _zap_category(name, cwes)
        findings.append(NormalizedFinding(
            id=_gen_id("zap-"),
            title=name[:120],
            severity=sev,
            tool="ZAP",
            category=cat,
            cwe=cwes,
            description=desc[:500],
            location=url,
            evidence=evidence_raw[:300],
            blast_type=_infer_blast_type(cat),
            stride=_infer_stride(cat),
            remediation=solution[:300],
            confidence=_zap_confidence(alert.get("confidence", "2")),
        ))
    return findings


def _zap_category(name: str, cwes: List[str]) -> str:
    nl = name.lower()
    for kw, cat in [
        ("csp", "missing_csp"), ("content-security", "missing_csp"),
        ("hsts", "missing_hsts"), ("strict-transport", "missing_hsts"),
        ("sql", "dast_injection"), ("xss", "sast_xss"),
        ("cookie", "session_exposure"), ("session", "session_exposure"),
        ("clickjack", "dast_header"), ("x-frame", "dast_header"),
        ("server header", "dast_info"), ("x-powered", "dast_info"),
        ("information disclosure", "info_disclosure"),
    ]:
        if kw in nl:
            return cat
    return "dast_config"


def _zap_confidence(raw: Any) -> str:
    c = int(raw) if str(raw).isdigit() else 2
    return {0: "possible", 1: "possible", 2: "likely", 3: "confirmed"}.get(c, "likely")


def parse_nikto(json_path: Path) -> List[NormalizedFinding]:
    """Parse Nikto JSON output."""
    data = json.loads(json_path.read_text())
    findings: List[NormalizedFinding] = []

    vulns = []
    if isinstance(data, dict):
        vulns = data.get("vulnerabilities", [])
        if not vulns:
            for host_data in data.get("host", data.get("hosts", [])):
                if isinstance(host_data, dict):
                    vulns.extend(host_data.get("vulnerabilities", []))
    elif isinstance(data, list):
        vulns = data

    for vuln in vulns:
        vuln.get("OSVDB", vuln.get("id", "0"))
        msg = vuln.get("msg", vuln.get("message", "Nikto finding"))
        url = vuln.get("url", vuln.get("uri", ""))
        method = vuln.get("method", "GET")
        sev = normalize_dast(msg, "nikto")

        cat = "dast_config"
        ml = msg.lower()
        if any(k in ml for k in ("header", "x-frame", "x-content", "hsts")):
            cat = "dast_header"
        elif any(k in ml for k in ("server:", "version", "powered")):
            cat = "dast_info"

        findings.append(NormalizedFinding(
            id=_gen_id("nikto-"),
            title=f"Nikto: {msg[:100]}",
            severity=sev,
            tool="Nikto",
            category=cat,
            cwe=[],
            description=msg[:500],
            location=f"{method} {url}",
            evidence="",
            blast_type=_infer_blast_type(cat),
            stride=_infer_stride(cat),
            remediation="",
            confidence="likely",
        ))
    return findings


def parse_nuclei(jsonl_path: Path) -> List[NormalizedFinding]:
    """Parse Nuclei JSONL output (one JSON object per line)."""
    findings: List[NormalizedFinding] = []
    for line in jsonl_path.read_text().splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            continue

        info = obj.get("info", {})
        sev_raw = info.get("severity", "info")
        sev = normalize_dast(sev_raw, "nuclei")
        name = info.get("name", obj.get("template-id", "Nuclei finding"))
        desc = info.get("description", "")
        matched = obj.get("matched-at", obj.get("host", ""))

        cwe_list = []
        classification = info.get("classification", {})
        for c in classification.get("cwe-id", []):
            cwe_list.append(f"CWE-{c}" if not str(c).startswith("CWE") else str(c))

        cat = "dast_config"
        nl = name.lower()
        if any(k in nl for k in ("csp", "content-security")):
            cat = "missing_csp"
        elif any(k in nl for k in ("hsts", "strict-transport")):
            cat = "missing_hsts"
        elif any(k in nl for k in ("xss", "injection", "sqli")):
            cat = "dast_injection"

        findings.append(NormalizedFinding(
            id=_gen_id("nuclei-"),
            title=name[:120],
            severity=sev,
            tool="Nuclei",
            category=cat,
            cwe=cwe_list,
            description=desc[:500],
            location=matched,
            evidence=obj.get("extracted-results", [""])[0][:300] if obj.get("extracted-results") else "",
            blast_type=_infer_blast_type(cat),
            stride=_infer_stride(cat),
            remediation=info.get("remediation", ""),
            confidence="confirmed",
        ))
    return findings


def parse_httpx(json_path: Path) -> List[NormalizedFinding]:
    """Parse httpx JSON probe output — extracts header-based findings."""
    findings: List[NormalizedFinding] = []
    text = json_path.read_text()

    records = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            records.append(json.loads(line))
        except json.JSONDecodeError:
            pass
    if not records:
        try:
            data = json.loads(text)
            records = data if isinstance(data, list) else [data]
        except json.JSONDecodeError:
            return findings

    for rec in records:
        url = rec.get("url", rec.get("input", ""))
        headers = {k.lower(): v for k, v in rec.get("header", {}).items()}

        if "content-security-policy" not in headers:
            findings.append(NormalizedFinding(
                id=_gen_id("httpx-"),
                title="Missing Content-Security-Policy header",
                severity="MEDIUM",
                tool="httpx",
                category="missing_csp",
                cwe=["CWE-693"],
                description="No CSP header detected in HTTP response.",
                location=url,
                evidence="",
                blast_type="xss",
                stride=["information_disclosure", "tampering"],
                remediation="Add Content-Security-Policy header.",
                confidence="confirmed",
            ))
        if "strict-transport-security" not in headers:
            findings.append(NormalizedFinding(
                id=_gen_id("httpx-"),
                title="Missing Strict-Transport-Security header",
                severity="MEDIUM",
                tool="httpx",
                category="missing_hsts",
                cwe=["CWE-523"],
                description="No HSTS header detected.",
                location=url,
                evidence="",
                blast_type="iac_misconfig",
                stride=["information_disclosure", "tampering"],
                remediation="Add Strict-Transport-Security header with max-age >= 31536000.",
                confidence="confirmed",
            ))
    return findings


def parse_manual(json_path: Path) -> List[NormalizedFinding]:
    """Parse hand-written normalized-findings.json (already in NFF format)."""
    data = json.loads(json_path.read_text())
    items = data if isinstance(data, list) else data.get("findings", [])
    findings: List[NormalizedFinding] = []
    for item in items:
        cat = item.get("category", "dast_config")
        findings.append(NormalizedFinding(
            id=item.get("id", _gen_id("manual-")),
            title=item.get("title", "Manual finding"),
            severity=normalize_manual(item.get("severity", "MEDIUM")),
            tool=item.get("tool", "Manual"),
            category=cat,
            cwe=item.get("cwe", []),
            description=item.get("description", ""),
            location=item.get("location", ""),
            evidence=item.get("evidence", ""),
            blast_type=_infer_blast_type(cat, item.get("blast_type")),
            stride=_infer_stride(cat, item.get("stride")),
            remediation=item.get("remediation", ""),
            confidence=item.get("confidence", "confirmed"),
        ))
    return findings


# -- Wrappers for existing SAST/SCA tools (delegate to raw parsers) --------

def parse_semgrep(json_path: Path) -> List[NormalizedFinding]:
    """Parse Semgrep JSON results into NFF."""
    data = json.loads(json_path.read_text())
    results = data.get("results", []) if isinstance(data, dict) else data
    findings: List[NormalizedFinding] = []
    for r in results:
        rule_id = r.get("check_id", "unknown")
        rule_short = rule_id.split(".")[-1]
        sev_raw = r.get("extra", {}).get("severity", "WARNING")
        sev = normalize_semgrep(sev_raw, rule_short)
        path = r.get("path", "?")
        line = r.get("start", {}).get("line", "?")
        msg = r.get("extra", {}).get("message", rule_short)

        cwe_raw = r.get("extra", {}).get("metadata", {}).get("cwe", [])
        cwes = [cwe_raw[0]] if isinstance(cwe_raw, list) and cwe_raw else []

        cat = _semgrep_category(rule_short, rule_id)
        findings.append(NormalizedFinding(
            id=_gen_id("sg-"),
            title=f"Semgrep: {rule_short} ({path}:{line})",
            severity=sev,
            tool="Semgrep",
            category=cat,
            cwe=cwes,
            description=msg[:500],
            location=f"{path}:{line}",
            evidence="",
            blast_type=_infer_blast_type(cat),
            stride=_infer_stride(cat),
            remediation="",
            confidence="confirmed",
        ))
    return findings


def _semgrep_category(rule_short: str, rule_id: str) -> str:
    text = f"{rule_short} {rule_id}".lower()
    for kw, cat in [
        ("injection", "sast_injection"), ("sqli", "sast_sqli"),
        ("xss", "sast_xss"), ("ssrf", "sast_ssrf"),
        ("crypto", "sast_config"), ("secret", "secret_detected"),
        ("hardcoded", "secret_detected"),
    ]:
        if kw in text:
            return cat
    return "sast_injection"


def parse_grype(json_path: Path) -> List[NormalizedFinding]:
    """Parse Grype JSON results into NFF."""
    data = json.loads(json_path.read_text())
    matches = data.get("matches", []) if isinstance(data, dict) else data
    findings: List[NormalizedFinding] = []
    for m in matches:
        vuln = m.get("vulnerability", {})
        sev = normalize_sca(vuln.get("severity", "Unknown"))
        vid = vuln.get("id", "?")
        pkg = m.get("artifact", {}).get("name", "?")
        ver = m.get("artifact", {}).get("version", "?")
        cat = "sca_critical" if sev == "CRITICAL" else "sca_high"
        findings.append(NormalizedFinding(
            id=_gen_id("grype-"),
            title=f"{vid}: {pkg}@{ver}",
            severity=sev,
            tool="Grype",
            category=cat,
            cwe=["CWE-1035"],
            description=vuln.get("description", "")[:500],
            location=f"{pkg}@{ver}",
            evidence="",
            blast_type="dependency_vuln",
            stride=_infer_stride(cat),
            remediation=vuln.get("fix", {}).get("versions", [""])[0] if vuln.get("fix") else "",
            confidence="confirmed",
        ))
    return findings


def parse_trivy(json_path: Path) -> List[NormalizedFinding]:
    """Parse Trivy JSON results into NFF."""
    data = json.loads(json_path.read_text())
    findings: List[NormalizedFinding] = []
    for result in data.get("Results", []):
        for v in result.get("Vulnerabilities", []) or []:
            sev = normalize_sca(v.get("Severity", "Unknown"))
            vid = v.get("VulnerabilityID", "?")
            pkg = v.get("PkgName", "?")
            ver = v.get("InstalledVersion", "?")
            cat = "sca_critical" if sev == "CRITICAL" else "sca_high"
            findings.append(NormalizedFinding(
                id=_gen_id("trivy-"),
                title=f"{vid}: {pkg}@{ver}",
                severity=sev,
                tool="Trivy",
                category=cat,
                cwe=["CWE-1035"],
                description=v.get("Description", "")[:500],
                location=f"{pkg}@{ver}",
                evidence="",
                blast_type="dependency_vuln",
                stride=_infer_stride(cat),
                remediation=v.get("FixedVersion", ""),
                confidence="confirmed",
            ))
    return findings


def parse_gitleaks(json_path: Path) -> List[NormalizedFinding]:
    """Parse Gitleaks JSON results into NFF."""
    data = json.loads(json_path.read_text())
    items = data if isinstance(data, list) else []
    findings: List[NormalizedFinding] = []
    for item in items:
        rule = item.get("RuleID", "unknown")
        file_ = item.get("File", "?")
        line = item.get("StartLine", "?")
        findings.append(NormalizedFinding(
            id=_gen_id("gl-"),
            title=f"Gitleaks: {rule} in {os.path.basename(file_)}",
            severity="HIGH",
            tool="Gitleaks",
            category="secret_detected",
            cwe=["CWE-798"],
            description=f"Secret detected by rule {rule}",
            location=f"{file_}:{line}",
            evidence="",
            blast_type="secret_exposure",
            stride=["information_disclosure", "spoofing"],
            remediation="Rotate the credential and remove from source.",
            confidence="confirmed",
        ))
    return findings


# ---------------------------------------------------------------------------
# Auto-detection loader
# ---------------------------------------------------------------------------

_FILE_PARSERS = {
    "zap-*.json":                parse_zap,
    "zap_*.json":                parse_zap,
    "nikto-*.json":              parse_nikto,
    "nikto_*.json":              parse_nikto,
    "nuclei-*.jsonl":            parse_nuclei,
    "nuclei_*.jsonl":            parse_nuclei,
    "httpx-*.json":              parse_httpx,
    "httpx_*.json":              parse_httpx,
    "semgrep-results.json":      parse_semgrep,
    "semgrep.json":              parse_semgrep,
    "grype-results.json":        parse_grype,
    "grype.json":                parse_grype,
    "trivy.json":                parse_trivy,
    "gitleaks-results.json":     parse_gitleaks,
    "gitleaks.json":             parse_gitleaks,
    "normalized-findings.json":  parse_manual,
}


def load_all_findings(artifacts_dir: Path) -> List[NormalizedFinding]:
    """Auto-detect tool output files in *artifacts_dir* and parse them all."""
    import fnmatch
    findings: List[NormalizedFinding] = []
    if not artifacts_dir.is_dir():
        return findings

    files = sorted(artifacts_dir.iterdir())
    for f in files:
        if not f.is_file():
            continue
        for pattern, parser in _FILE_PARSERS.items():
            if fnmatch.fnmatch(f.name, pattern):
                try:
                    findings.extend(parser(f))
                except Exception as exc:
                    print(f"  NFF: skipped {f.name}: {exc}")
                break
    return findings


# ---------------------------------------------------------------------------
# Output converters (for downstream consumers)
# ---------------------------------------------------------------------------

def group_by_severity(findings: List[NormalizedFinding]) -> Dict[str, List[Dict]]:
    """Group findings by normalized severity for compliance_framework_mapper."""
    result: Dict[str, list] = {}
    for f in findings:
        sev = f.get("severity", "LOW").lower()
        result.setdefault(sev, []).append(dict(f))
    return result


def to_threats_json(findings: List[NormalizedFinding], project_name: str) -> Dict:
    """Convert NFF findings to the threats JSON format consumed by
    generate_threat_model_mermaid.py."""
    threats = []
    stride_summary = {"S": 0, "T": 0, "R": 0, "I": 0, "D": 0, "E": 0}
    _stride_key = {
        "spoofing": "S", "tampering": "T", "repudiation": "R",
        "information_disclosure": "I", "denial_of_service": "D",
        "elevation_of_privilege": "E",
    }

    for f in findings:
        stride_cats = f.get("stride", [])
        for s in stride_cats:
            k = _stride_key.get(s)
            if k:
                stride_summary[k] += 1

        threats.append({
            "id": f.get("id", _gen_id("th-")),
            "name": f.get("title", ""),
            "description": f.get("description", ""),
            "severity": f.get("severity", "MEDIUM"),
            "category": f.get("category", ""),
            "stride": stride_cats,
            "source_tool": f.get("tool", ""),
            "source_file": f.get("location", ""),
            "cwe": f["cwe"][0] if f.get("cwe") else "CWE-1035",
        })

    return {
        "project": project_name,
        "repo": project_name,
        "riskRating": _overall_risk(findings),
        "date": datetime.now().strftime("%Y-%m-%d"),
        "totalThreats": len(threats),
        "strideSummary": stride_summary,
        "threats": threats,
    }


def to_blast_radius_json(findings: List[NormalizedFinding]) -> Dict:
    """Convert NFF findings to blast-radius-enrichment.json format
    consumed by enhance_assessment_reports.py gen_attack_paths()."""
    enriched = []
    for f in findings:
        enriched.append({
            "id": f.get("id", ""),
            "title": f.get("title", ""),
            "severity": f.get("severity", "MEDIUM"),
            "tool": f.get("tool", ""),
            "blast_type": f.get("blast_type", "default"),
            "blast_narrative": f.get("description", ""),
            "priority_score": _priority_score(f),
            "cve": f["cwe"][0] if f.get("cwe") else "",
            "cvss_base": _sev_to_cvss(f.get("severity", "MEDIUM")),
            "epss_score": None,
            "kev": False,
            "root_cause": f.get("blast_type", "default").upper(),
            "fix_available": bool(f.get("remediation")),
            "fix_version": "",
            "file": f.get("location", ""),
        })
    return {"findings": enriched, "summary": {"total": len(enriched)}}


def _overall_risk(findings: List[NormalizedFinding]) -> str:
    sevs = [f.get("severity", "LOW") for f in findings]
    if "CRITICAL" in sevs:
        return "Critical"
    if "HIGH" in sevs:
        return "High"
    if "MEDIUM" in sevs:
        return "Medium"
    return "Low"


def _priority_score(f: NormalizedFinding) -> int:
    base = {"CRITICAL": 90, "HIGH": 70, "MEDIUM": 40, "LOW": 15}.get(
        f.get("severity", "LOW"), 15
    )
    if f.get("confidence") == "confirmed":
        base += 5
    return min(base, 100)


def _sev_to_cvss(sev: str) -> float:
    return {"CRITICAL": 9.5, "HIGH": 7.5, "MEDIUM": 5.0, "LOW": 2.5}.get(sev, 3.0)


# ---------------------------------------------------------------------------
# CLI for ad-hoc testing
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="JARVIS NFF — parse and normalize security findings")
    ap.add_argument("artifacts_dir", help="Directory containing tool output files")
    ap.add_argument("--output", "-o", help="Write normalized JSON to this path")
    ap.add_argument("--threats", action="store_true", help="Output in threats.json format")
    ap.add_argument("--blast", action="store_true", help="Output in blast-radius format")
    ap.add_argument("--project", default="Unknown", help="Project name for threats JSON")
    args = ap.parse_args()

    arts = Path(args.artifacts_dir)
    all_f = load_all_findings(arts)
    print(f"Loaded {len(all_f)} normalized findings from {arts}")

    if args.threats:
        out = to_threats_json(all_f, args.project)
    elif args.blast:
        out = to_blast_radius_json(all_f)
    else:
        out = [dict(f) for f in all_f]

    if args.output:
        Path(args.output).write_text(json.dumps(out, indent=2))
        print(f"Written to {args.output}")
    else:
        print(json.dumps(out, indent=2)[:2000])
