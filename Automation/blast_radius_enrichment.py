#!/usr/bin/env python3
"""
JARVIS Framework — Blast Radius Enrichment Module

Enriches SCA/SAST findings with exploitability intelligence:
  1. EPSS (Exploit Prediction Scoring System) — from Grype output or FIRST API
  2. CISA KEV (Known Exploited Vulnerabilities) — from CISA catalog
  3. CVSS exploitability/impact sub-scores — from Grype/Trivy
  4. Blast radius narrative — contextual impact description per finding
  5. Remediation priority — EPSS + KEV + severity composite ranking

Pipeline integration:
  Called after SCA tools complete. Reads scan artifacts, enriches, writes
  blast-radius-enrichment.json to the artifacts directory.

Usage:
  python3 Automation/blast_radius_enrichment.py --artifacts-dir /path/to/artifacts
  python3 Automation/blast_radius_enrichment.py --project-dir /path/to/project
"""

import argparse
import json
import sys
import urllib.request
import urllib.error
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

# Rule 12 severity normalization — must use normalize_semgrep() for SAST
from Automation.severity_mapping import normalize_semgrep as _normalize_semgrep

JARVIS_ROOT = Path(__file__).resolve().parent.parent
KEV_CATALOG_URL = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"
EPSS_API_URL = "https://api.first.org/data/v1/epss"
KEV_CACHE_PATH = JARVIS_ROOT / "Shared-Outputs" / "caches" / "cisa-kev-catalog.json"
KEV_CACHE_MAX_AGE_HOURS = 24

BLAST_RADIUS_TEMPLATES = {
    "rce": "Remote Code Execution — an attacker can execute arbitrary code on the server, "
           "potentially gaining full control of the application and underlying infrastructure. "
           "Blast radius: complete system compromise, lateral movement, data exfiltration.",
    "sqli": "SQL Injection — an attacker can read, modify, or delete database contents. "
            "Blast radius: full database compromise, authentication bypass, data breach.",
    "xss": "Cross-Site Scripting — an attacker can inject malicious scripts into pages viewed by other users. "
           "Blast radius: session hijacking, credential theft, phishing via trusted domain.",
    "ssrf": "Server-Side Request Forgery — an attacker can make the server send requests to internal services. "
            "Blast radius: internal network reconnaissance, cloud metadata theft, service-to-service abuse.",
    "path_traversal": "Path Traversal — an attacker can read arbitrary files from the server filesystem. "
                      "Blast radius: source code disclosure, credential file access, configuration exposure.",
    "deserialization": "Insecure Deserialization — an attacker can execute arbitrary code via crafted payloads. "
                       "Blast radius: remote code execution, denial of service, privilege escalation.",
    "auth_bypass": "Authentication Bypass — an attacker can access protected resources without credentials. "
                   "Blast radius: unauthorized data access, privilege escalation, account takeover.",
    "crypto_weak": "Weak Cryptography — sensitive data may be encrypted with broken or weak algorithms. "
                   "Blast radius: data decryption, credential exposure, compliance violations.",
    "secret_exposure": "Exposed Secret/Credential — API keys, passwords, or tokens committed to source code. "
                       "Blast radius: unauthorized API access, account compromise, supply chain attack.",
    "dependency_vuln": "Vulnerable Dependency — a third-party library has a known security vulnerability. "
                       "Blast radius depends on the specific CVE; check EPSS and KEV status for exploitation likelihood.",
    "iac_misconfig": "Infrastructure-as-Code Misconfiguration — deployment configuration has security weaknesses. "
                     "Blast radius: overly permissive access, exposed services, compliance drift.",
    "default": "Security finding detected. Review the specific CVE/CWE details for impact assessment.",
}

CWE_TO_BLAST_TYPE = {
    "CWE-78": "rce", "CWE-94": "rce", "CWE-502": "deserialization",
    "CWE-89": "sqli", "CWE-564": "sqli",
    "CWE-79": "xss", "CWE-80": "xss",
    "CWE-918": "ssrf",
    "CWE-22": "path_traversal", "CWE-23": "path_traversal",
    "CWE-287": "auth_bypass", "CWE-306": "auth_bypass",
    "CWE-327": "crypto_weak", "CWE-328": "crypto_weak", "CWE-330": "crypto_weak",
    "CWE-798": "secret_exposure", "CWE-200": "secret_exposure",
}

# Root cause category enum (for CISO dashboard dimension "Root Cause")
ROOT_CAUSE_CATEGORY = {
    "OBSOLETE_COMPONENT": "OBSOLETE_COMPONENT",   # EOL / no fix available
    "OUTDATED_LIBRARY": "OUTDATED_LIBRARY",        # Newer version available
    "MISSING_PATCH": "MISSING_PATCH",              # OS-level patch exists but not applied
    "MISCONFIGURATION": "MISCONFIGURATION",        # IaC / SAST / config issue
    "SECRET_EXPOSURE": "SECRET_EXPOSURE",          # Leaked credential / API key
}

# Trivy result classes that indicate OS-level packages
_TRIVY_OS_CLASSES = {"os-pkgs"}


def determine_root_cause_category(
    tool: str,
    category: str,
    blast_type: str,
    fix_available: bool,
    trivy_class: str = "",
) -> str:
    """Map tool + context → root cause category enum.

    Returns one of: OBSOLETE_COMPONENT | OUTDATED_LIBRARY | MISSING_PATCH |
                    MISCONFIGURATION | SECRET_EXPOSURE
    """
    tool_lower = tool.lower()

    if blast_type == "secret_exposure" or tool_lower == "gitleaks":
        return "SECRET_EXPOSURE"

    if tool_lower == "semgrep" or blast_type == "iac_misconfig" or category == "SAST":
        return "MISCONFIGURATION"

    # SCA tools: Grype, Trivy, OSV-Scanner
    if tool_lower in ("grype", "trivy", "osv-scanner"):
        if trivy_class in _TRIVY_OS_CLASSES:
            # OS-level package: patch available = MISSING_PATCH, else OBSOLETE_COMPONENT
            return "MISSING_PATCH" if fix_available else "OBSOLETE_COMPONENT"
        # Library-level: newer version = OUTDATED_LIBRARY, no fix = OBSOLETE_COMPONENT
        return "OUTDATED_LIBRARY" if fix_available else "OBSOLETE_COMPONENT"

    # Default for any other SCA-adjacent tool
    return "OUTDATED_LIBRARY" if fix_available else "OBSOLETE_COMPONENT"


def fetch_kev_catalog() -> dict:
    """Download or use cached CISA KEV catalog. Returns {cve_id: kev_entry}."""
    KEV_CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)

    if KEV_CACHE_PATH.exists():
        age_hours = (datetime.now(timezone.utc).timestamp() - KEV_CACHE_PATH.stat().st_mtime) / 3600
        if age_hours < KEV_CACHE_MAX_AGE_HOURS:
            try:
                data = json.loads(KEV_CACHE_PATH.read_text())
                return {v["cveID"]: v for v in data.get("vulnerabilities", [])}
            except (json.JSONDecodeError, KeyError):
                pass

    try:
        print("  Downloading CISA KEV catalog...")
        req = urllib.request.Request(KEV_CATALOG_URL, headers={"User-Agent": "JARVIS-Framework/2.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode())
        KEV_CACHE_PATH.write_text(json.dumps(data, indent=2))
        print(f"  KEV catalog: {len(data.get('vulnerabilities', []))} entries cached")
        return {v["cveID"]: v for v in data.get("vulnerabilities", [])}
    except (urllib.error.URLError, OSError, json.JSONDecodeError) as e:
        print(f"  Warning: Could not fetch KEV catalog: {e}", file=sys.stderr)
        return {}


def extract_grype_epss(grype_data: dict) -> dict:
    """Extract EPSS scores from Grype output. Returns {cve_id: {epss, percentile, risk}}."""
    epss_map = {}
    for m in grype_data.get("matches", []):
        v = m.get("vulnerability", {})
        epss_entries = v.get("epss", [])
        if epss_entries:
            e = epss_entries[0]
            cve = e.get("cve", v.get("id", ""))
            epss_map[cve] = {
                "epss": e.get("epss", 0),
                "percentile": e.get("percentile", 0),
                "date": e.get("date", ""),
                "grype_risk": v.get("risk", 0),
            }
        vid = v.get("id", "")
        if vid.startswith("CVE-") and vid not in epss_map:
            related = v.get("relatedVulnerabilities", [])
            for rv in related:
                for re_entry in rv.get("epss", []):
                    epss_map[vid] = {
                        "epss": re_entry.get("epss", 0),
                        "percentile": re_entry.get("percentile", 0),
                        "date": re_entry.get("date", ""),
                        "grype_risk": v.get("risk", 0),
                    }
                    break
    return epss_map


def extract_cvss_details(grype_data: dict, trivy_data: dict) -> dict:
    """Extract CVSS exploitability and impact sub-scores. Returns {cve_id: {...}}."""
    cvss_map = {}
    for m in grype_data.get("matches", []):
        v = m.get("vulnerability", {})
        for c in v.get("cvss", []):
            metrics = c.get("metrics", {})
            vid = v.get("id", "")
            if vid not in cvss_map or metrics.get("baseScore", 0) > cvss_map[vid].get("base_score", 0):
                cvss_map[vid] = {
                    "base_score": metrics.get("baseScore", 0),
                    "exploitability_score": metrics.get("exploitabilityScore", 0),
                    "impact_score": metrics.get("impactScore", 0),
                    "vector": c.get("vector", ""),
                    "version": c.get("version", ""),
                }
    for result in trivy_data.get("Results", []):
        for v in result.get("Vulnerabilities", []):
            vid = v.get("VulnerabilityID", "")
            if vid in cvss_map:
                continue
            cvss_v3 = v.get("CVSS", {})
            for source, scores in cvss_v3.items():
                if isinstance(scores, dict):
                    cvss_map[vid] = {
                        "base_score": scores.get("V3Score", 0),
                        "exploitability_score": 0,
                        "impact_score": 0,
                        "vector": scores.get("V3Vector", ""),
                        "version": "3.1",
                    }
                    break
    return cvss_map


def determine_blast_type(cwe_list: list, description: str = "") -> str:
    """Map CWE IDs to blast radius type."""
    for cwe in cwe_list:
        cwe_id = cwe if isinstance(cwe, str) else str(cwe)
        if not cwe_id.startswith("CWE-"):
            cwe_id = f"CWE-{cwe_id}"
        if cwe_id in CWE_TO_BLAST_TYPE:
            return CWE_TO_BLAST_TYPE[cwe_id]
    desc_lower = (description or "").lower()
    if any(w in desc_lower for w in ["remote code", "rce", "command injection"]):
        return "rce"
    if any(w in desc_lower for w in ["sql injection", "sqli"]):
        return "sqli"
    if any(w in desc_lower for w in ["cross-site scripting", "xss"]):
        return "xss"
    if "deserialization" in desc_lower:
        return "deserialization"
    if any(w in desc_lower for w in ["secret", "credential", "api key", "password"]):
        return "secret_exposure"
    return "default"


def compute_priority_score(epss: float, in_kev: bool, severity: str, cvss_base: float) -> float:
    """Composite priority score (0-100). Higher = more urgent.

    Weights: KEV (30), EPSS (30), CVSS (25), Severity (15).
    """
    sev_scores = {"critical": 15, "high": 11, "medium": 6, "low": 2, "info": 0}
    kev_score = 30 if in_kev else 0
    epss_score = min(epss * 30 / 0.5, 30)  # 0.5 EPSS = max 30 points
    cvss_score = min(cvss_base * 25 / 10, 25)
    sev_score = sev_scores.get(severity.lower(), 0)
    return round(min(kev_score + epss_score + cvss_score + sev_score, 100), 1)


def enrich_findings(artifacts_dir: Path) -> dict:
    """Main enrichment function. Reads scan artifacts, returns enrichment data.

    Consumes fp-validation.json (if present) to mark LIKELY_FP/FALSE_POSITIVE
    findings and reduce their priority scores so blast radius focuses on
    confirmed true positives.
    """
    artifacts_dir = Path(artifacts_dir)

    grype_path = artifacts_dir / "grype.json"
    trivy_path = artifacts_dir / "trivy.json"
    semgrep_path = artifacts_dir / "semgrep.json"
    gitleaks_path = artifacts_dir / "gitleaks.json"

    grype_data = json.loads(grype_path.read_text()) if grype_path.exists() else {}
    trivy_data = json.loads(trivy_path.read_text()) if trivy_path.exists() else {}
    semgrep_data = json.loads(semgrep_path.read_text()) if semgrep_path.exists() else {}
    gitleaks_data = []
    if gitleaks_path.exists():
        raw = json.loads(gitleaks_path.read_text())
        gitleaks_data = raw if isinstance(raw, list) else raw.get("results", [])

    # Load FP validation results for priority adjustment
    fp_lookup = {}
    fp_path = artifacts_dir / "fp-validation.json"
    if fp_path.exists():
        try:
            fp_data = json.loads(fp_path.read_text())
            for f in fp_data.get("findings", []):
                key = f"{f.get('tool', '')}:{f.get('id', '')}:{f.get('file', '')}"
                fp_lookup[key] = f.get("classification", "CONFIRMED")
        except (json.JSONDecodeError, KeyError):
            pass

    kev_catalog = fetch_kev_catalog()
    epss_map = extract_grype_epss(grype_data)
    cvss_map = extract_cvss_details(grype_data, trivy_data)

    enriched_findings = []
    kev_hits = []
    high_epss = []

    # Enrich Grype findings (SCA)
    for m in grype_data.get("matches", []):
        v = m.get("vulnerability", {})
        pkg = m.get("artifact", {})
        vid = v.get("id", "")
        cve_id = vid
        for rv in v.get("relatedVulnerabilities", []):
            if rv.get("id", "").startswith("CVE-"):
                cve_id = rv["id"]
                break
        epss_info = epss_map.get(cve_id, epss_map.get(vid, {}))
        cvss_info = cvss_map.get(cve_id, cvss_map.get(vid, {}))
        in_kev = cve_id in kev_catalog
        kev_entry = kev_catalog.get(cve_id, {})
        severity = v.get("severity", "Unknown").lower()
        fix_versions = v.get("fix", {}).get("versions", [])
        cwe_list = [c.get("id", "") if isinstance(c, dict) else str(c) for c in v.get("cwes", [])]
        blast_type = determine_blast_type(cwe_list, v.get("description", ""))
        priority = compute_priority_score(
            epss_info.get("epss", 0), in_kev, severity, cvss_info.get("base_score", 0)
        )

        _fix_avail = len(fix_versions) > 0
        entry = {
            "id": vid,
            "cve": cve_id,
            "tool": "Grype",
            "category": "SCA",
            "package": pkg.get("name", ""),
            "version": pkg.get("version", ""),
            "severity": severity,
            "cvss_base": cvss_info.get("base_score", 0),
            "cvss_exploitability": cvss_info.get("exploitability_score", 0),
            "cvss_impact": cvss_info.get("impact_score", 0),
            "cvss_vector": cvss_info.get("vector", ""),
            "epss": epss_info.get("epss", 0),
            "epss_percentile": epss_info.get("percentile", 0),
            "grype_risk": epss_info.get("grype_risk", v.get("risk", 0)),
            "in_kev": in_kev,
            "kev_date_added": kev_entry.get("dateAdded", ""),
            "kev_due_date": kev_entry.get("dueDate", ""),
            "kev_action": kev_entry.get("requiredAction", ""),
            "fix_available": _fix_avail,
            "fix_version": fix_versions[0] if fix_versions else "",
            "blast_type": blast_type,
            "blast_narrative": BLAST_RADIUS_TEMPLATES.get(blast_type, BLAST_RADIUS_TEMPLATES["default"]),
            "root_cause_category": determine_root_cause_category(
                "Grype", "SCA", blast_type, _fix_avail
            ),
            "description": v.get("description", "")[:300],
            "urls": v.get("urls", [])[:3],
            "priority_score": priority,
            "file": m.get("artifact", {}).get("locations", [{}])[0].get("path", "") if m.get("artifact", {}).get("locations") else "",
        }
        enriched_findings.append(entry)
        if in_kev:
            kev_hits.append(entry)
        if epss_info.get("epss", 0) >= 0.1:
            high_epss.append(entry)

    # Enrich Trivy findings (SCA — only those not already covered by Grype)
    grype_cves = {f["cve"] for f in enriched_findings}
    for result in trivy_data.get("Results", []):
        trivy_class = result.get("Class", "")
        for v in result.get("Vulnerabilities", []):
            vid = v.get("VulnerabilityID", "")
            if vid in grype_cves:
                continue
            cvss_info = cvss_map.get(vid, {})
            in_kev = vid in kev_catalog
            kev_entry = kev_catalog.get(vid, {})
            severity = v.get("Severity", "Unknown").lower()
            epss_info = epss_map.get(vid, {})
            _fix_avail = bool(v.get("FixedVersion"))
            priority = compute_priority_score(
                epss_info.get("epss", 0), in_kev, severity, cvss_info.get("base_score", 0)
            )
            entry = {
                "id": vid, "cve": vid, "tool": "Trivy", "category": "SCA",
                "package": v.get("PkgName", ""), "version": v.get("InstalledVersion", ""),
                "severity": severity,
                "cvss_base": cvss_info.get("base_score", 0),
                "cvss_exploitability": cvss_info.get("exploitability_score", 0),
                "cvss_impact": cvss_info.get("impact_score", 0),
                "cvss_vector": cvss_info.get("vector", ""),
                "epss": epss_info.get("epss", 0),
                "epss_percentile": epss_info.get("percentile", 0),
                "grype_risk": 0,
                "in_kev": in_kev,
                "kev_date_added": kev_entry.get("dateAdded", ""),
                "kev_due_date": kev_entry.get("dueDate", ""),
                "kev_action": kev_entry.get("requiredAction", ""),
                "fix_available": _fix_avail,
                "fix_version": v.get("FixedVersion", ""),
                "blast_type": "dependency_vuln",
                "blast_narrative": BLAST_RADIUS_TEMPLATES["dependency_vuln"],
                "root_cause_category": determine_root_cause_category(
                    "Trivy", "SCA", "dependency_vuln", _fix_avail, trivy_class
                ),
                "description": v.get("Title", "")[:300],
                "urls": v.get("References", [])[:3],
                "priority_score": priority,
                "file": result.get("Target", ""),
            }
            enriched_findings.append(entry)
            if in_kev:
                kev_hits.append(entry)
            if epss_info.get("epss", 0) >= 0.1:
                high_epss.append(entry)

    # Enrich Semgrep findings (SAST)
    for r in semgrep_data.get("results", []):
        meta = r.get("extra", {}).get("metadata", {})
        cwe_list = meta.get("cwe", [])
        if isinstance(cwe_list, str):
            cwe_list = [cwe_list]
        blast_type = determine_blast_type(cwe_list, r.get("extra", {}).get("message", ""))
        # Rule 12: use normalize_semgrep() so ERROR + injection/shell keywords → CRITICAL
        raw_sev = r.get("extra", {}).get("severity", "WARNING")
        check_id = r.get("check_id", "")
        severity = _normalize_semgrep(raw_sev, check_id).lower()
        entry = {
            "id": r.get("check_id", ""),
            "cve": "",
            "tool": "Semgrep",
            "category": "SAST",
            "package": "",
            "version": "",
            "severity": severity,
            "cvss_base": 0,
            "cvss_exploitability": 0,
            "cvss_impact": 0,
            "cvss_vector": "",
            "epss": 0,
            "epss_percentile": 0,
            "grype_risk": 0,
            "in_kev": False,
            "kev_date_added": "",
            "kev_due_date": "",
            "kev_action": "",
            "fix_available": bool(r.get("extra", {}).get("fix")),
            "fix_version": "",
            "blast_type": blast_type,
            "blast_narrative": BLAST_RADIUS_TEMPLATES.get(blast_type, BLAST_RADIUS_TEMPLATES["default"]),
            "root_cause_category": determine_root_cause_category(
                "Semgrep", "SAST", blast_type, bool(r.get("extra", {}).get("fix"))
            ),
            "description": r.get("extra", {}).get("message", "")[:300],
            "urls": meta.get("references", [])[:3],
            "priority_score": compute_priority_score(0, False, severity, 0),
            "file": r.get("path", ""),
            "line": r.get("start", {}).get("line", 0),
            "cwe": cwe_list,
            "owasp": meta.get("owasp", []),
            "likelihood": meta.get("likelihood", ""),
            "impact": meta.get("impact", ""),
            "confidence": meta.get("confidence", ""),
        }
        enriched_findings.append(entry)

    # Enrich Gitleaks findings (Secrets)
    for leak in gitleaks_data:
        entry = {
            "id": leak.get("RuleID", ""),
            "cve": "",
            "tool": "Gitleaks",
            "category": "Secret",
            "package": "",
            "version": "",
            "severity": "high",
            "cvss_base": 0,
            "cvss_exploitability": 0,
            "cvss_impact": 0,
            "cvss_vector": "",
            "epss": 0,
            "epss_percentile": 0,
            "grype_risk": 0,
            "in_kev": False,
            "kev_date_added": "",
            "kev_due_date": "",
            "kev_action": "",
            "fix_available": True,
            "fix_version": "Rotate and revoke",
            "blast_type": "secret_exposure",
            "blast_narrative": BLAST_RADIUS_TEMPLATES["secret_exposure"],
            "root_cause_category": "SECRET_EXPOSURE",
            "description": leak.get("Description", ""),
            "urls": [],
            "priority_score": compute_priority_score(0, False, "high", 7.5),
            "file": leak.get("File", ""),
            "line": leak.get("StartLine", 0),
        }
        enriched_findings.append(entry)

    # Apply FP classifications from fp-validation.json (Rule 15)
    # Reduce priority for LIKELY_FP/FALSE_POSITIVE so they sink to the bottom.
    fp_adjusted = 0
    for entry in enriched_findings:
        fp_key = f"{entry.get('tool', '')}:{entry.get('id', '')}:{entry.get('file', '')}"
        fp_cls = fp_lookup.get(fp_key, "")
        if fp_cls in ("LIKELY_FP", "FALSE_POSITIVE"):
            entry["fp_classification"] = fp_cls
            entry["priority_score"] = round(entry["priority_score"] * 0.1, 1)
            fp_adjusted += 1
        elif fp_cls == "NEEDS_REVIEW":
            entry["fp_classification"] = fp_cls
            entry["priority_score"] = round(entry["priority_score"] * 0.6, 1)
            fp_adjusted += 1
        elif fp_cls == "VERIFIED_LIVE":
            entry["fp_classification"] = fp_cls
            entry["priority_score"] = min(entry["priority_score"] + 20, 100)
        elif fp_cls:
            entry["fp_classification"] = fp_cls

    enriched_findings.sort(key=lambda x: x["priority_score"], reverse=True)

    # Build summary statistics
    epss_distribution = {"very_high": 0, "high": 0, "medium": 0, "low": 0, "none": 0}
    for f in enriched_findings:
        e = f.get("epss", 0)
        if e >= 0.5:
            epss_distribution["very_high"] += 1
        elif e >= 0.1:
            epss_distribution["high"] += 1
        elif e >= 0.01:
            epss_distribution["medium"] += 1
        elif e > 0:
            epss_distribution["low"] += 1
        else:
            epss_distribution["none"] += 1

    blast_type_counts = defaultdict(int)
    for f in enriched_findings:
        blast_type_counts[f["blast_type"]] += 1

    result = {
        "version": "1.0.0",
        "generated_at": datetime.now(timezone.utc).isoformat() + "Z",
        "generated_by": "blast_radius_enrichment.py",
        "summary": {
            "total_findings": len(enriched_findings),
            "kev_count": len(kev_hits),
            "high_epss_count": len(high_epss),
            "epss_distribution": epss_distribution,
            "blast_type_distribution": dict(blast_type_counts),
            "kev_findings": [{"cve": k["cve"], "package": k["package"], "severity": k["severity"],
                              "kev_due_date": k["kev_due_date"]} for k in kev_hits],
            "top_10_by_priority": [
                {"id": f["id"], "cve": f["cve"], "severity": f["severity"],
                 "epss": f["epss"], "in_kev": f["in_kev"], "priority_score": f["priority_score"],
                 "blast_type": f["blast_type"], "package": f["package"]}
                for f in enriched_findings[:10]
            ],
        },
        "findings": enriched_findings,
    }
    return result


def generate_blast_radius_markdown(enrichment: dict) -> str:
    """Generate Markdown section for blast radius analysis."""
    summary = enrichment.get("summary", {})
    findings = enrichment.get("findings", [])
    lines = []

    lines.append("## Blast Radius & Exploitability Analysis")
    lines.append("")
    lines.append("This section provides exploit intelligence for all findings, including EPSS ")
    lines.append("(probability of exploitation in the next 30 days), CISA KEV status (known ")
    lines.append("actively exploited vulnerabilities), and contextual blast radius narratives.")
    lines.append("")

    # KEV Alert
    kev_count = summary.get("kev_count", 0)
    if kev_count > 0:
        lines.append(f"> **CISA KEV ALERT**: {kev_count} finding(s) are in the CISA Known Exploited ")
        lines.append("> Vulnerabilities catalog — these have confirmed active exploitation in the wild ")
        lines.append("> and require immediate remediation per BOD 22-01.")
        lines.append("")
        lines.append("### CISA KEV Findings (Immediate Action Required)")
        lines.append("")
        lines.append("| CVE | Package | Severity | KEV Due Date | Required Action |")
        lines.append("|-----|---------|----------|--------------|-----------------|")
        for kf in summary.get("kev_findings", []):
            lines.append(f"| {kf['cve']} | {kf['package']} | {kf['severity'].upper()} | "
                         f"{kf['kev_due_date']} | Patch/mitigate immediately |")
        lines.append("")

    # EPSS Distribution Diagram
    epss_dist = summary.get("epss_distribution", {})
    has_epss = any(v > 0 for k, v in epss_dist.items() if k != "none")
    if has_epss:
        lines.append("### EPSS Exploitation Probability Distribution")
        lines.append("")
        lines.append("```mermaid")
        lines.append("flowchart LR")
        lines.append('    subgraph epss_dist["EPSS — Probability of Exploitation (30 days)"]')
        if epss_dist.get("very_high", 0) > 0:
            lines.append(f'        vh[">50% probability<br/>{epss_dist["very_high"]} findings"]')
        if epss_dist.get("high", 0) > 0:
            lines.append(f'        hi["10-50% probability<br/>{epss_dist["high"]} findings"]')
        if epss_dist.get("medium", 0) > 0:
            lines.append(f'        md["1-10% probability<br/>{epss_dist["medium"]} findings"]')
        if epss_dist.get("low", 0) > 0:
            lines.append(f'        lo["<1% probability<br/>{epss_dist["low"]} findings"]')
        lines.append("    end")
        if epss_dist.get("very_high", 0) > 0:
            lines.append("    style vh fill:#dc3545,color:#fff")
        if epss_dist.get("high", 0) > 0:
            lines.append("    style hi fill:#fd7e14,color:#fff")
        if epss_dist.get("medium", 0) > 0:
            lines.append("    style md fill:#ffc107,color:#000")
        if epss_dist.get("low", 0) > 0:
            lines.append("    style lo fill:#28a745,color:#fff")
        lines.append("```")
        lines.append("")

    # Blast Radius Type Diagram
    blast_types = summary.get("blast_type_distribution", {})
    meaningful_types = {k: v for k, v in blast_types.items() if k != "default" and v > 0}
    if meaningful_types:
        type_labels = {
            "rce": "Remote Code Execution",
            "sqli": "SQL Injection",
            "xss": "Cross-Site Scripting",
            "ssrf": "Server-Side Request Forgery",
            "path_traversal": "Path Traversal",
            "deserialization": "Insecure Deserialization",
            "auth_bypass": "Authentication Bypass",
            "crypto_weak": "Weak Cryptography",
            "secret_exposure": "Exposed Secrets",
            "dependency_vuln": "Vulnerable Dependencies",
            "iac_misconfig": "IaC Misconfiguration",
        }
        type_colors = {
            "rce": "#dc3545", "sqli": "#dc3545", "deserialization": "#dc3545",
            "auth_bypass": "#fd7e14", "ssrf": "#fd7e14", "path_traversal": "#fd7e14",
            "xss": "#ffc107", "crypto_weak": "#ffc107",
            "secret_exposure": "#fd7e14", "dependency_vuln": "#17a2b8",
            "iac_misconfig": "#6c757d",
        }
        lines.append("### Blast Radius by Attack Type")
        lines.append("")
        lines.append("```mermaid")
        lines.append("flowchart TD")
        lines.append('    subgraph blast["Blast Radius — Impact Categories"]')
        for bt, count in sorted(meaningful_types.items(), key=lambda x: -x[1]):
            label = type_labels.get(bt, bt.replace("_", " ").title())
            safe_id = bt.replace("_", "")
            lines.append(f'        {safe_id}["{label}<br/>{count} findings"]')
        lines.append("    end")
        lines.append('    subgraph impact["Potential Impact"]')
        lines.append('        sys["System Compromise"]')
        lines.append('        data["Data Breach"]')
        lines.append('        access["Unauthorized Access"]')
        lines.append("    end")
        for bt in meaningful_types:
            safe_id = bt.replace("_", "")
            if bt in ("rce", "deserialization"):
                lines.append(f"    {safe_id} --> sys")
            elif bt in ("sqli", "path_traversal", "secret_exposure"):
                lines.append(f"    {safe_id} --> data")
            elif bt in ("auth_bypass", "xss", "ssrf"):
                lines.append(f"    {safe_id} --> access")
            else:
                lines.append(f"    {safe_id} --> access")
        for bt in meaningful_types:
            safe_id = bt.replace("_", "")
            color = type_colors.get(bt, "#6c757d")
            lines.append(f"    style {safe_id} fill:{color},color:#fff")
        lines.append("    style sys fill:#dc3545,color:#fff")
        lines.append("    style data fill:#fd7e14,color:#fff")
        lines.append("    style access fill:#ffc107,color:#000")
        lines.append("```")
        lines.append("")

    # Priority-ranked findings table
    top_findings = [f for f in findings if f.get("priority_score", 0) > 0][:20]
    if top_findings:
        lines.append("### Priority-Ranked Findings (Top 20)")
        lines.append("")
        lines.append("Findings ranked by composite priority score (KEV 30% + EPSS 30% + CVSS 25% + Severity 15%).")
        lines.append("")
        lines.append("| # | ID | Severity | EPSS | KEV | CVSS | Priority | Blast Type | Package/File | Remediation |")
        lines.append("|---|-----|----------|------|-----|------|----------|------------|--------------|-------------|")
        for i, f in enumerate(top_findings, 1):
            eid = f.get("cve") or f.get("id", "")
            if len(eid) > 25:
                eid = eid[:22] + "..."
            sev = f["severity"].upper()
            epss_val = f"{f['epss']:.1%}" if f["epss"] > 0 else "N/A"
            kev_flag = "YES" if f["in_kev"] else "No"
            cvss_val = f"{f['cvss_base']:.1f}" if f["cvss_base"] > 0 else "N/A"
            pri = f"{f['priority_score']:.0f}"
            bt = f["blast_type"].replace("_", " ").title()
            pkg_file = f.get("package") or f.get("file", "")
            if len(pkg_file) > 25:
                pkg_file = pkg_file[:22] + "..."
            fix = f.get("fix_version", "")
            if not fix and f.get("fix_available"):
                fix = "Available"
            elif not fix:
                fix = "No fix"
            if len(fix) > 20:
                fix = fix[:17] + "..."
            lines.append(f"| {i} | {eid} | {sev} | {epss_val} | {kev_flag} | {cvss_val} | {pri} | {bt} | {pkg_file} | {fix} |")
        lines.append("")

    # Blast radius narratives for top critical/high findings
    critical_high = [f for f in findings if f["severity"] in ("critical", "high")][:5]
    if critical_high:
        lines.append("### Detailed Blast Radius Narratives")
        lines.append("")
        for f in critical_high:
            eid = f.get("cve") or f.get("id", "")
            lines.append(f"**{eid}** ({f['severity'].upper()}) — {f.get('package') or f.get('file', 'N/A')}")
            lines.append("")
            lines.append(f"- **Blast Radius**: {f['blast_narrative']}")
            if f["epss"] > 0:
                lines.append(f"- **EPSS**: {f['epss']:.1%} probability of exploitation in 30 days "
                             f"(percentile: {f['epss_percentile']:.1%})")
            if f["in_kev"]:
                lines.append(f"- **CISA KEV**: Actively exploited — remediation due by {f['kev_due_date']}")
            if f["cvss_base"] > 0:
                lines.append(f"- **CVSS {f.get('cvss_vector', '')[:8]}**: Base {f['cvss_base']:.1f}")
                if f["cvss_exploitability"] > 0:
                    lines.append(f"  - Exploitability: {f['cvss_exploitability']:.1f}/3.9 | "
                                 f"Impact: {f['cvss_impact']:.1f}/6.0")
            if f.get("fix_version"):
                lines.append(f"- **Remediation**: Upgrade to `{f['fix_version']}`")
            elif f.get("fix_available"):
                lines.append("- **Remediation**: Fix available — see advisory")
            else:
                lines.append("- **Remediation**: No fix available — apply compensating controls")
            lines.append("")

    # Remediation priority matrix diagram
    if top_findings:
        lines.append("### Remediation Priority Matrix")
        lines.append("")
        lines.append("```mermaid")
        lines.append("flowchart TD")
        lines.append('    subgraph matrix["Remediation Priority"]')
        kev_items = [f for f in top_findings if f["in_kev"]]
        high_epss_items = [f for f in top_findings if f["epss"] >= 0.1 and not f["in_kev"]]
        high_sev = [f for f in top_findings if f["severity"] in ("critical", "high")
                    and f["epss"] < 0.1 and not f["in_kev"]][:5]
        rest = [f for f in top_findings if f not in kev_items and f not in high_epss_items
                and f not in high_sev][:5]
        if kev_items:
            lines.append(f'        p1["P1: KEV — Patch Immediately<br/>{len(kev_items)} findings"]')
        if high_epss_items:
            lines.append(f'        p2["P2: High EPSS (>10%)<br/>{len(high_epss_items)} findings"]')
        if high_sev:
            lines.append(f'        p3["P3: Critical/High Severity<br/>{len(high_sev)} findings"]')
        if rest:
            lines.append(f'        p4["P4: Standard Priority<br/>{len(rest)} findings"]')
        lines.append("    end")
        if kev_items:
            lines.append("    style p1 fill:#dc3545,color:#fff")
        if high_epss_items:
            lines.append("    style p2 fill:#fd7e14,color:#fff")
        if high_sev:
            lines.append("    style p3 fill:#ffc107,color:#000")
        if rest:
            lines.append("    style p4 fill:#28a745,color:#fff")
        lines.append("```")
        lines.append("")

    if not findings:
        lines.append("No findings to enrich. Repository has a clean security posture.")
        lines.append("")

    return "\n".join(lines)


def generate_blast_radius_excel_sheet(wb, enrichment: dict, repo_info: dict = None):
    """Add Blast Radius sheet to an openpyxl workbook."""
    try:
        from openpyxl.styles import Font, PatternFill
        from openpyxl.utils import get_column_letter
    except ImportError:
        return

    short_repo = ""
    if repo_info:
        short_repo = repo_info.get("repo", "")[:10]
        sheet_name = f"Blast Radius-{short_repo}"
    else:
        sheet_name = "Blast Radius"
    if len(sheet_name) > 31:
        sheet_name = sheet_name[:31]

    ws = wb.create_sheet(sheet_name)
    hfont = Font(bold=True, color="FFFFFF", size=11)
    hfill = PatternFill(start_color="1a237e", fill_type="solid")

    headers = ["Priority", "CVE/ID", "Severity", "EPSS", "EPSS %ile", "KEV",
               "CVSS Base", "Grype Risk", "Blast Type", "Package/File",
               "Fix Version", "Priority Score", "Blast Narrative"]
    for ci, h in enumerate(headers, 1):
        cell = ws.cell(row=1, column=ci, value=h)
        cell.font = hfont
        cell.fill = hfill

    sev_colors = {
        "critical": ("FF1744", True), "high": ("FF6D00", True),
        "medium": ("FFD600", False), "low": ("00C853", True),
    }

    for ri, f in enumerate(enrichment.get("findings", [])[:100], 2):
        ws.cell(row=ri, column=1, value=f"P{ri-1}")
        ws.cell(row=ri, column=2, value=f.get("cve") or f.get("id", ""))
        sev_cell = ws.cell(row=ri, column=3, value=f["severity"].upper())
        sc = sev_colors.get(f["severity"], None)
        if sc:
            sev_cell.fill = PatternFill(start_color=sc[0], fill_type="solid")
            if sc[1]:
                sev_cell.font = Font(color="FFFFFF", bold=True)
        ws.cell(row=ri, column=4, value=f"{f['epss']:.4f}" if f["epss"] > 0 else "N/A")
        ws.cell(row=ri, column=5, value=f"{f['epss_percentile']:.1%}" if f["epss_percentile"] > 0 else "N/A")
        kev_cell = ws.cell(row=ri, column=6, value="YES" if f["in_kev"] else "No")
        if f["in_kev"]:
            kev_cell.fill = PatternFill(start_color="FF1744", fill_type="solid")
            kev_cell.font = Font(color="FFFFFF", bold=True)
        ws.cell(row=ri, column=7, value=f["cvss_base"] if f["cvss_base"] > 0 else "N/A")
        ws.cell(row=ri, column=8, value=f"{f['grype_risk']:.4f}" if f.get("grype_risk", 0) > 0 else "N/A")
        ws.cell(row=ri, column=9, value=f["blast_type"].replace("_", " ").title())
        ws.cell(row=ri, column=10, value=f.get("package") or f.get("file", ""))
        ws.cell(row=ri, column=11, value=f.get("fix_version", ""))
        ws.cell(row=ri, column=12, value=f["priority_score"])
        ws.cell(row=ri, column=13, value=f["blast_narrative"][:200])

    widths = [8, 22, 10, 10, 10, 6, 10, 10, 20, 30, 15, 12, 60]
    for ci, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(ci)].width = w


def main():
    parser = argparse.ArgumentParser(description="JARVIS Blast Radius Enrichment")
    parser.add_argument("--artifacts-dir", help="Path to scan artifacts directory")
    parser.add_argument("--project-dir", help="Path to project directory (auto-finds artifacts)")
    args = parser.parse_args()

    if args.project_dir:
        project_dir = Path(args.project_dir)
        artifacts_dirs = list(project_dir.glob("security-scan-repos/*/artifacts"))
        if not artifacts_dirs:
            print(f"No artifacts found in {project_dir}", file=sys.stderr)
            sys.exit(1)
        artifacts_dir = artifacts_dirs[0]
    elif args.artifacts_dir:
        artifacts_dir = Path(args.artifacts_dir)
    else:
        parser.print_help()
        sys.exit(1)

    print(f"  Enriching findings from: {artifacts_dir}")
    enrichment = enrich_findings(artifacts_dir)
    out_path = artifacts_dir / "blast-radius-enrichment.json"
    out_path.write_text(json.dumps(enrichment, indent=2, default=str))
    s = enrichment["summary"]
    print(f"  Blast radius enrichment: {s['total_findings']} findings, "
          f"{s['kev_count']} KEV, {s['high_epss_count']} high-EPSS")
    print(f"  Saved: {out_path}")
    return enrichment


if __name__ == "__main__":
    main()
