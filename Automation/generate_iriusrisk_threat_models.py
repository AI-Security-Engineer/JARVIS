#!/usr/bin/env python3
"""
IriusRisk Threat Model Generator
JARVIS Framework - Security Assessment to OTM/XML/YAML Export

Generates Open Threat Model (OTM) JSON, IriusRisk-compatible XML, and YAML
threat models from JARVIS-Kali security assessment scan results.

OTM Spec: https://github.com/iriusrisk/OpenThreatModel
IriusRisk Import: Supports OTM JSON, XML, and YAML

Author: JARVIS Framework
"""

import argparse
import json
import os
import sys
import uuid
import xml.etree.ElementTree as ET
from xml.dom import minidom
from datetime import datetime
from pathlib import Path
from typing import Dict, List

JARVIS_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(JARVIS_ROOT))
from Automation.severity_mapping import normalize_semgrep, normalize_hadolint, normalize_sca

try:
    from Automation.normalized_finding_format import load_all_findings as _nff_load_all
    HAS_NFF = True
except ImportError:
    HAS_NFF = False

try:
    import yaml
    HAS_YAML = True
except ImportError:
    HAS_YAML = False
    print("WARNING: PyYAML not installed. YAML output will be skipped. Install: pip install pyyaml")


# STRIDE categories for threat classification
STRIDE = {
    "spoofing": "S",
    "tampering": "T",
    "repudiation": "R",
    "information_disclosure": "I",
    "denial_of_service": "D",
    "elevation_of_privilege": "E",
}

# Map finding categories to STRIDE
FINDING_TO_STRIDE = {
    # SAST / SCA / Secret / IaC (existing)
    "hardcoded_secret": ["information_disclosure", "spoofing"],
    "shell_injection": ["tampering", "elevation_of_privilege"],
    "xss": ["tampering", "spoofing"],
    "sca_high": ["elevation_of_privilege", "tampering"],
    "sca_critical": ["elevation_of_privilege", "tampering", "denial_of_service"],
    "container_root": ["elevation_of_privilege"],
    "missing_healthcheck": ["denial_of_service"],
    "outdated_dependency": ["elevation_of_privilege", "tampering"],
    "weak_crypto": ["information_disclosure", "spoofing"],
    "path_traversal": ["information_disclosure", "tampering"],
    "exported_activity": ["spoofing", "tampering"],
    "ssrf": ["information_disclosure", "tampering"],
    "xml_injection": ["tampering", "information_disclosure"],
    "insecure_config": ["information_disclosure", "elevation_of_privilege"],
    "ci_cd_vulnerability": ["tampering", "elevation_of_privilege"],
    "api_key_exposure": ["information_disclosure", "spoofing"],
    "gcp_credential_exposure": ["information_disclosure", "spoofing", "elevation_of_privilege"],
    "database_credential_exposure": ["information_disclosure", "spoofing"],
    "unpinned_action": ["tampering"],
    # DAST / webapp categories
    "missing_csp": ["information_disclosure", "tampering"],
    "missing_hsts": ["information_disclosure", "tampering"],
    "session_exposure": ["spoofing", "information_disclosure"],
    "session_mgmt": ["denial_of_service", "repudiation"],
    "info_disclosure": ["information_disclosure"],
    "env_separation": ["information_disclosure"],
    "monitoring_gap": ["denial_of_service", "repudiation"],
    "supply_chain_cdn": ["tampering", "spoofing"],
    "dast_header": ["information_disclosure", "tampering"],
    "dast_injection": ["tampering", "elevation_of_privilege"],
    "dast_info": ["information_disclosure"],
    "dast_config": ["information_disclosure", "elevation_of_privilege"],
    "port_exposure": ["information_disclosure", "elevation_of_privilege"],
}

SEVERITY_MAP = {
    "CRITICAL": {"likelihood": 100, "impact": 100, "risk": "very-high"},
    "HIGH": {"likelihood": 80, "impact": 80, "risk": "high"},
    "MEDIUM": {"likelihood": 50, "impact": 50, "risk": "medium"},
    "LOW": {"likelihood": 20, "impact": 20, "risk": "low"},
    "INFO": {"likelihood": 10, "impact": 10, "risk": "info"},
}


def gen_id(prefix=""):
    return f"{prefix}{uuid.uuid4().hex[:12]}"


def classify_finding(finding_text: str, rule_id: str = "") -> str:
    """Classify a finding into a threat category."""
    text = (finding_text + " " + rule_id).lower()
    if any(w in text for w in ["gcp", "service account", "private key", "workload identity"]):
        return "gcp_credential_exposure"
    if any(w in text for w in ["database", "password", "flyway", "postgres", "oracle", "jdbc"]):
        return "database_credential_exposure"
    if any(w in text for w in ["api.key", "api_key", "apikey", "token", "secret", "credential"]):
        return "api_key_exposure"
    if any(w in text for w in ["hardcoded", "hardcode"]):
        return "hardcoded_secret"
    if any(w in text for w in ["shell.injection", "run-shell-injection", "shell injection"]):
        return "shell_injection"
    if any(w in text for w in ["xss", "dangerouslysetinnerhtml", "insecure-document", "document.write"]):
        return "xss"
    if any(w in text for w in ["exported_activity", "exported activity"]):
        return "exported_activity"
    if any(w in text for w in ["ssrf", "server-side request"]):
        return "ssrf"
    if any(w in text for w in ["xml", "xxe"]):
        return "xml_injection"
    if any(w in text for w in ["path.traversal", "path traversal", "path-join"]):
        return "path_traversal"
    if any(w in text for w in ["missing-user", "root", "container root"]):
        return "container_root"
    if any(w in text for w in ["healthcheck"]):
        return "missing_healthcheck"
    if any(w in text for w in ["unpinned", "unpin"]):
        return "unpinned_action"
    if any(w in text for w in ["crypto", "forge", "tls"]):
        return "weak_crypto"
    if any(w in text for w in ["ci/cd", "cicd", "workflow"]):
        return "ci_cd_vulnerability"
    # DAST / webapp categories
    if any(w in text for w in ["csp", "content-security-policy", "content security policy"]):
        return "missing_csp"
    if any(w in text for w in ["hsts", "strict-transport"]):
        return "missing_hsts"
    if any(w in text for w in ["session", "cookie", "auth token"]):
        return "session_exposure"
    if any(w in text for w in ["anomaly", "monitoring", "detection disabled"]):
        return "monitoring_gap"
    if any(w in text for w in ["staging", "environment separation", "beta"]):
        return "env_separation"
    if any(w in text for w in ["supply chain", "cdn", "third-party widget"]):
        return "supply_chain_cdn"
    return "insecure_config"


def load_scan_results(project_dir: str) -> Dict:
    """Load all scan results from a project directory."""
    scan_dir = os.path.join(project_dir, "scan-results")
    artifacts_dir = None
    # Check for unified pipeline structure
    for root, dirs, files in os.walk(os.path.join(project_dir, "security-scan-repos")):
        if "artifacts" in dirs:
            artifacts_dir = os.path.join(root, "artifacts")
            break

    results = {"trufflehog": [], "gitleaks": [], "semgrep": [], "grype": [], "trivy": [], "osv": [], "hadolint": []}

    # Try scan-results dir first, then artifacts
    base = scan_dir if os.path.isdir(scan_dir) else artifacts_dir

    if not base:
        return results

    # Trufflehog
    tf_path = os.path.join(base, "trufflehog-results.json") if os.path.isdir(scan_dir) else os.path.join(base, "trufflehog.json")
    if os.path.isfile(tf_path):
        try:
            with open(tf_path) as f:
                for line in f:
                    try:
                        results["trufflehog"].append(json.loads(line))
                    except Exception:
                        pass
        except Exception:
            pass

    # Gitleaks
    gl_path = os.path.join(base, "gitleaks-results.json") if os.path.isdir(scan_dir) else os.path.join(base, "gitleaks.json")
    if os.path.isfile(gl_path):
        try:
            with open(gl_path) as f:
                data = json.load(f)
                results["gitleaks"] = data if isinstance(data, list) else []
        except Exception:
            pass

    # Semgrep
    sg_path = os.path.join(base, "semgrep-results.json") if os.path.isdir(scan_dir) else os.path.join(base, "semgrep.json")
    if os.path.isfile(sg_path):
        try:
            with open(sg_path) as f:
                data = json.load(f)
                results["semgrep"] = data.get("results", []) if isinstance(data, dict) else data
        except Exception:
            pass

    # Grype
    gp_path = os.path.join(base, "grype-results.json") if os.path.isdir(scan_dir) else os.path.join(base, "grype.json")
    if os.path.isfile(gp_path):
        try:
            with open(gp_path) as f:
                data = json.load(f)
                results["grype"] = data.get("matches", []) if isinstance(data, dict) else data
        except Exception:
            pass

    # Trivy (JARVIS pipeline: trivy fs vuln/secret/misconfig)
    tv_path = os.path.join(base, "trivy.json")
    if os.path.isfile(tv_path):
        try:
            with open(tv_path) as f:
                data = json.load(f)
                vulns = []
                for r in data.get("Results", []):
                    vulns.extend(r.get("Vulnerabilities") or [])
                results["trivy"] = vulns
        except Exception:
            pass

    # OSV-Scanner (JARVIS pipeline: osv-scanner scan --format json)
    osv_path = os.path.join(base, "osv-scanner.json")
    if os.path.isfile(osv_path):
        try:
            with open(osv_path) as f:
                data = json.load(f)
                packages_with_vulns = []
                for res in data.get("results", []):
                    for pkg in res.get("packages", []):
                        if pkg.get("vulnerabilities") or pkg.get("groups"):
                            pkg_info = pkg.get("package", {})
                            packages_with_vulns.append({
                                "package": pkg_info,
                                "vulnerabilities": pkg.get("vulnerabilities", []),
                                "groups": pkg.get("groups", []),
                            })
                results["osv"] = packages_with_vulns
        except Exception:
            pass

    # Hadolint
    hl_path = os.path.join(base, "hadolint-results.json") if os.path.isdir(scan_dir) else os.path.join(base, "hadolint.json")
    if os.path.isfile(hl_path):
        try:
            with open(hl_path) as f:
                data = json.load(f)
                results["hadolint"] = data if isinstance(data, list) else []
        except Exception:
            pass

    return results


def build_threats_from_scans(scan_results: Dict, project_name: str) -> List[Dict]:
    """Build threat objects from scan results."""
    threats = []
    seen = set()

    # Process Trufflehog
    for finding in scan_results.get("trufflehog", []):
        detector = finding.get("DetectorName", "Unknown")
        source = finding.get("SourceMetadata", {}).get("Data", {}).get("Filesystem", {}).get("file", "?")
        if ".git/config" in source or ".git/packed-refs" in source:
            continue  # Skip git metadata
        key = f"trufflehog-{detector}-{source}"
        if key in seen:
            continue
        seen.add(key)
        category = classify_finding(f"secret {detector}", detector)
        threats.append({
            "id": gen_id("th-"),
            "name": f"Exposed {detector} Secret in {os.path.basename(source)}",
            "description": f"Trufflehog detected a {detector} secret in {source}",
            "severity": "HIGH",
            "category": category,
            "stride": FINDING_TO_STRIDE.get(category, ["information_disclosure"]),
            "source_tool": "trufflehog",
            "source_file": source,
            "cwe": "CWE-798",
        })

    # Process Gitleaks
    gl_rules = {}
    for finding in scan_results.get("gitleaks", []):
        rule = finding.get("RuleID", "unknown")
        gl_rules[rule] = gl_rules.get(rule, 0) + 1

    for rule, count in gl_rules.items():
        category = classify_finding(rule, rule)
        threats.append({
            "id": gen_id("th-"),
            "name": f"Gitleaks: {count}x {rule}",
            "description": f"Gitleaks detected {count} instances of {rule}",
            "severity": "HIGH" if "api-key" in rule.lower() or "aws" in rule.lower() else "MEDIUM",
            "category": category,
            "stride": FINDING_TO_STRIDE.get(category, ["information_disclosure"]),
            "source_tool": "gitleaks",
            "source_file": "multiple",
            "cwe": "CWE-798",
        })

    # Process Semgrep
    for finding in scan_results.get("semgrep", []):
        rule_id = finding.get("check_id", "unknown")
        rule_short = rule_id.split(".")[-1]
        severity = finding.get("extra", {}).get("severity", "WARNING")
        path = finding.get("path", "?")
        line = finding.get("start", {}).get("line", "?")
        msg = finding.get("extra", {}).get("message", rule_short)
        category = classify_finding(rule_short, rule_id)

        key = f"semgrep-{rule_short}-{path}:{line}"
        if key in seen:
            continue
        seen.add(key)

        sev = normalize_semgrep(severity, rule_short)
        threats.append({
            "id": gen_id("th-"),
            "name": f"Semgrep: {rule_short} ({path}:{line})",
            "description": msg[:200] if len(msg) > 200 else msg,
            "severity": sev,
            "category": category,
            "stride": FINDING_TO_STRIDE.get(category, ["tampering"]),
            "source_tool": "semgrep",
            "source_file": f"{path}:{line}",
            "cwe": finding.get("extra", {}).get("metadata", {}).get("cwe", ["CWE-1035"])[0] if isinstance(finding.get("extra", {}).get("metadata", {}).get("cwe"), list) else "CWE-1035",
        })

    # Process Grype (aggregate by severity)
    grype_sev = {}
    grype_details = []
    for match in scan_results.get("grype", []):
        vuln = match.get("vulnerability", {})
        sev = vuln.get("severity", "Unknown")
        vid = vuln.get("id", "?")
        pkg = match.get("artifact", {}).get("name", "?")
        ver = match.get("artifact", {}).get("version", "?")
        grype_sev[sev] = grype_sev.get(sev, 0) + 1
        if sev in ("Critical", "High"):
            grype_details.append({"id": vid, "pkg": pkg, "ver": ver, "sev": sev})

    for sev, count in grype_sev.items():
        if sev in ("Critical", "High"):
            category = "sca_critical" if sev == "Critical" else "sca_high"
            threats.append({
                "id": gen_id("th-"),
                "name": f"SCA: {count} {sev}-severity vulnerabilities",
                "description": f"Grype found {count} {sev}-severity CVEs in dependencies. " + "; ".join([f"{d['id']}:{d['pkg']}@{d['ver']}" for d in grype_details[:5] if d['sev'] == sev]),
                "severity": normalize_sca(sev),
                "category": category,
                "stride": FINDING_TO_STRIDE.get(category, ["tampering"]),
                "source_tool": "grype",
                "source_file": "dependencies",
                "cwe": "CWE-1035",
            })

    # Process Trivy (JARVIS pipeline SCA)
    trivy_sev = {}
    trivy_details = []
    for v in scan_results.get("trivy", []):
        sev = v.get("Severity", "Unknown")
        vid = v.get("VulnerabilityID", "?")
        pkg = v.get("PkgName", "?")
        ver = v.get("InstalledVersion", "?")
        trivy_sev[sev] = trivy_sev.get(sev, 0) + 1
        if sev in ("CRITICAL", "HIGH"):
            trivy_details.append({"id": vid, "pkg": pkg, "ver": ver, "sev": sev})
    for sev, count in trivy_sev.items():
        if sev in ("CRITICAL", "HIGH"):
            category = "sca_critical" if sev == "CRITICAL" else "sca_high"
            threats.append({
                "id": gen_id("th-"),
                "name": f"SCA (Trivy): {count} {sev}-severity vulnerabilities",
                "description": f"Trivy found {count} {sev}-severity CVEs. " + "; ".join([f"{d['id']}:{d['pkg']}@{d['ver']}" for d in trivy_details[:5] if d['sev'] == sev]),
                "severity": normalize_sca(sev),
                "category": category,
                "stride": FINDING_TO_STRIDE.get(category, ["tampering"]),
                "source_tool": "trivy",
                "source_file": "dependencies",
                "cwe": "CWE-1035",
            })

    # Process OSV-Scanner (JARVIS pipeline SCA cross-check)
    osv_total = sum(len(p.get("groups", [])) or len(p.get("vulnerabilities", [])) for p in scan_results.get("osv", []))
    if osv_total > 0:
        sample = []
        for p in scan_results.get("osv", [])[:5]:
            pkg = p.get("package", {})
            name = pkg.get("name", "?")
            ver = pkg.get("version", "?")
            n = len(p.get("groups", [])) or len(p.get("vulnerabilities", []))
            sample.append(f"{name}@{ver} ({n})")
        threats.append({
            "id": gen_id("th-"),
            "name": f"SCA (OSV-Scanner): {osv_total} dependency vulnerabilities",
            "description": "OSV-Scanner found vulnerabilities in dependencies (OSV database). " + "; ".join(sample),
            "severity": "HIGH",
            "category": "sca_high",
            "stride": FINDING_TO_STRIDE.get("sca_high", ["tampering"]),
            "source_tool": "osv-scanner",
            "source_file": "dependencies",
            "cwe": "CWE-1035",
        })

    # Process Hadolint
    for finding in scan_results.get("hadolint", []):
        code = finding.get("code", "?")
        msg = finding.get("message", "?")
        level = finding.get("level", "info")
        sev = normalize_hadolint(level)
        category = classify_finding(msg, code)

        key = f"hadolint-{code}"
        if key in seen:
            continue
        seen.add(key)

        threats.append({
            "id": gen_id("th-"),
            "name": f"Hadolint {code}: {msg[:60]}",
            "description": msg,
            "severity": sev,
            "category": category,
            "stride": FINDING_TO_STRIDE.get(category, ["elevation_of_privilege"]),
            "source_tool": "hadolint",
            "source_file": "Dockerfile",
            "cwe": "CWE-250",
        })

    return threats


def build_otm(project_name: str, repo_name: str, threats: List[Dict], risk_rating: str) -> Dict:
    """Build an OTM (Open Threat Model) JSON document."""
    project_id = gen_id("proj-")

    # Build trust zones
    trust_zones = [
        {"id": gen_id("tz-"), "name": "Source Code Repository", "type": "internet", "risk": {"trustRating": 10}},
        {"id": gen_id("tz-"), "name": "CI/CD Pipeline", "type": "internet", "risk": {"trustRating": 20}},
        {"id": gen_id("tz-"), "name": "Container Runtime", "type": "private", "risk": {"trustRating": 50}},
        {"id": gen_id("tz-"), "name": "Application Runtime", "type": "private", "risk": {"trustRating": 60}},
        {"id": gen_id("tz-"), "name": "Data Store", "type": "private", "risk": {"trustRating": 80}},
    ]

    # Build components from findings
    components = [
        {
            "id": gen_id("comp-"),
            "name": repo_name,
            "type": "service",
            "description": f"Application service: {repo_name}",
            "parent": {"trustZone": trust_zones[3]["id"]},
            "tags": ["application", "assessed"],
        },
        {
            "id": gen_id("comp-"),
            "name": f"{repo_name}-source",
            "type": "datastore",
            "description": "Source code repository (GitHub)",
            "parent": {"trustZone": trust_zones[0]["id"]},
            "tags": ["source-code", "github"],
        },
        {
            "id": gen_id("comp-"),
            "name": f"{repo_name}-cicd",
            "type": "process",
            "description": "CI/CD pipeline (GitHub Actions)",
            "parent": {"trustZone": trust_zones[1]["id"]},
            "tags": ["cicd", "github-actions"],
        },
    ]

    # Build dataflows
    dataflows = [
        {
            "id": gen_id("df-"),
            "name": "Source to CI/CD",
            "source": components[1]["id"],
            "destination": components[2]["id"],
            "description": "Code pushed to GitHub triggers CI/CD pipeline",
            "tags": ["git-push"],
        },
        {
            "id": gen_id("df-"),
            "name": "CI/CD to Runtime",
            "source": components[2]["id"],
            "destination": components[0]["id"],
            "description": "CI/CD builds and deploys to runtime environment",
            "tags": ["deployment"],
        },
    ]

    # Build OTM threats
    otm_threats = []
    mitigations = []
    for threat in threats:
        stride_cats = threat.get("stride", [])
        sev_info = SEVERITY_MAP.get(threat["severity"], SEVERITY_MAP["MEDIUM"])

        mitigation_id = gen_id("mit-")
        mitigations.append({
            "id": mitigation_id,
            "name": f"Remediate: {threat['name'][:80]}",
            "description": f"Address {threat['source_tool']} finding: {threat['name']}",
            "riskReduction": sev_info["impact"],
        })

        otm_threats.append({
            "id": threat["id"],
            "name": threat["name"],
            "description": threat["description"],
            "categories": [STRIDE.get(s, "?") for s in stride_cats],
            "cwes": [threat.get("cwe", "CWE-1035")],
            "risk": {
                "likelihood": sev_info["likelihood"],
                "likelihoodComment": f"Based on {threat['source_tool']} scan results",
                "impact": sev_info["impact"],
                "impactComment": f"Severity: {threat['severity']}",
            },
            "tags": [threat["source_tool"], threat["category"], threat["severity"].lower()],
            "mitigations": [{"mitigation": mitigation_id, "state": "required"}],
        })

    otm = {
        "otmVersion": "0.2.0",
        "project": {
            "name": project_name,
            "id": project_id,
            "description": f"Security threat model for {repo_name} - Generated by JARVIS Framework",
            "owner": "JARVIS Security Assessment",
            "ownerContact": "security@candescent.com",
            "tags": ["jarvis", "security-assessment", risk_rating.lower().replace(" ", "-")],
            "attributes": {
                "riskRating": risk_rating,
                "assessmentDate": datetime.now().strftime("%Y-%m-%d"),
                "framework": "JARVIS-Kali",
                "compliance": ["NIST CSF 2.0", "OWASP ASVS"],
            },
        },
        "representations": [
            {
                "name": "Architecture Diagram",
                "id": gen_id("rep-"),
                "type": "threat-model",
                "description": f"Threat model for {repo_name}",
            }
        ],
        "trustZones": trust_zones,
        "components": components,
        "dataflows": dataflows,
        "threats": otm_threats,
        "mitigations": mitigations,
    }

    return otm


def otm_to_xml(otm: Dict) -> str:
    """Convert OTM to IriusRisk-compatible XML format."""
    root = ET.Element("ThreatModel")
    root.set("xmlns", "urn:iriusrisk:threat-model:1.0")
    root.set("version", "1.0")

    # Project
    proj = ET.SubElement(root, "Project")
    ET.SubElement(proj, "Name").text = otm["project"]["name"]
    ET.SubElement(proj, "Id").text = otm["project"]["id"]
    ET.SubElement(proj, "Description").text = otm["project"].get("description", "")
    ET.SubElement(proj, "RiskRating").text = otm["project"]["attributes"]["riskRating"]
    ET.SubElement(proj, "AssessmentDate").text = otm["project"]["attributes"]["assessmentDate"]

    # Trust Zones
    tzs = ET.SubElement(root, "TrustZones")
    for tz in otm.get("trustZones", []):
        tz_el = ET.SubElement(tzs, "TrustZone")
        ET.SubElement(tz_el, "Id").text = tz["id"]
        ET.SubElement(tz_el, "Name").text = tz["name"]
        ET.SubElement(tz_el, "Type").text = tz.get("type", "unknown")

    # Components
    comps = ET.SubElement(root, "Components")
    for comp in otm.get("components", []):
        comp_el = ET.SubElement(comps, "Component")
        ET.SubElement(comp_el, "Id").text = comp["id"]
        ET.SubElement(comp_el, "Name").text = comp["name"]
        ET.SubElement(comp_el, "Type").text = comp.get("type", "service")
        ET.SubElement(comp_el, "Description").text = comp.get("description", "")

    # Dataflows
    dfs = ET.SubElement(root, "Dataflows")
    for df in otm.get("dataflows", []):
        df_el = ET.SubElement(dfs, "Dataflow")
        ET.SubElement(df_el, "Id").text = df["id"]
        ET.SubElement(df_el, "Name").text = df["name"]
        ET.SubElement(df_el, "Source").text = df["source"]
        ET.SubElement(df_el, "Destination").text = df["destination"]

    # Threats
    threats_el = ET.SubElement(root, "Threats")
    for threat in otm.get("threats", []):
        th_el = ET.SubElement(threats_el, "Threat")
        ET.SubElement(th_el, "Id").text = threat["id"]
        ET.SubElement(th_el, "Name").text = threat["name"]
        ET.SubElement(th_el, "Description").text = threat.get("description", "")
        ET.SubElement(th_el, "Likelihood").text = str(threat.get("risk", {}).get("likelihood", 50))
        ET.SubElement(th_el, "Impact").text = str(threat.get("risk", {}).get("impact", 50))
        cats = ET.SubElement(th_el, "Categories")
        for cat in threat.get("categories", []):
            ET.SubElement(cats, "Category").text = cat
        cwes = ET.SubElement(th_el, "CWEs")
        for cwe in threat.get("cwes", []):
            ET.SubElement(cwes, "CWE").text = cwe

    # Mitigations
    mits_el = ET.SubElement(root, "Mitigations")
    for mit in otm.get("mitigations", []):
        mit_el = ET.SubElement(mits_el, "Mitigation")
        ET.SubElement(mit_el, "Id").text = mit["id"]
        ET.SubElement(mit_el, "Name").text = mit["name"]
        ET.SubElement(mit_el, "Description").text = mit.get("description", "")
        ET.SubElement(mit_el, "RiskReduction").text = str(mit.get("riskReduction", 50))

    rough = ET.tostring(root, encoding="unicode")
    return minidom.parseString(rough).toprettyxml(indent="  ", encoding=None)


def otm_to_yaml(otm: Dict) -> str:
    """Convert OTM to YAML format."""
    if HAS_YAML:
        return yaml.dump(otm, default_flow_style=False, sort_keys=False, allow_unicode=True, width=120)
    return ""


def _load_via_nff(project_dir: str, project_name: str) -> List[Dict]:
    """Try to load findings via NFF (normalized-findings.json or auto-detected
    tool artifacts).  Returns an empty list if NFF is unavailable or finds nothing."""
    if not HAS_NFF:
        return []

    from Automation.normalized_finding_format import to_threats_json

    nff_candidates = [
        Path(project_dir) / "reports" / "artifacts" / "normalized-findings.json",
        Path(project_dir) / "reports" / "artifacts" / "authenticated" / "normalized-findings.json",
        Path(project_dir) / "artifacts" / "normalized-findings.json",
        Path(project_dir) / "normalized-findings.json",
    ]
    for nff_path in nff_candidates:
        if nff_path.is_file():
            from Automation.normalized_finding_format import parse_manual
            findings = parse_manual(nff_path)
            if findings:
                print(f"    NFF: loaded {len(findings)} findings from {nff_path.name}")
                tj = to_threats_json(findings, project_name)
                return tj.get("threats", [])

    # Auto-detect tool artifacts via NFF parsers
    for arts_dir in [
        Path(project_dir) / "reports" / "artifacts" / "authenticated",
        Path(project_dir) / "reports" / "artifacts",
    ]:
        if arts_dir.is_dir():
            findings = _nff_load_all(arts_dir)
            if findings:
                print(f"    NFF: auto-detected {len(findings)} findings from {arts_dir}")
                tj = to_threats_json(findings, project_name)
                return tj.get("threats", [])

    return []


def process_project(project_dir: str, project_name: str, repo_name: str, risk_rating: str):
    """Process a single project and generate all threat model formats."""
    print(f"  Processing: {project_name}")

    # Try NFF first (tool-agnostic), fall back to raw tool artifacts
    threats = _load_via_nff(project_dir, project_name)

    if not threats:
        scan_results = load_scan_results(project_dir)
        total = sum(len(v) for v in scan_results.values())
        print(f"    Loaded {total} scan findings (legacy path)")
        threats = build_threats_from_scans(scan_results, project_name)

    print(f"    Generated {len(threats)} threat entries")

    if len(threats) == 0:
        print("    WARNING: No threats generated - check scan results directory")

    # Build OTM
    otm = build_otm(project_name, repo_name, threats, risk_rating)

    # Output directory
    out_dir = os.path.join(project_dir, "threat-models")
    os.makedirs(out_dir, exist_ok=True)

    # Save OTM JSON
    otm_path = os.path.join(out_dir, f"{repo_name}-threat-model.otm.json")
    with open(otm_path, "w") as f:
        json.dump(otm, f, indent=2)
    print(f"    Saved: {os.path.basename(otm_path)} (OTM JSON)")

    # Save XML
    xml_path = os.path.join(out_dir, f"{repo_name}-threat-model.xml")
    xml_str = otm_to_xml(otm)
    with open(xml_path, "w") as f:
        f.write(xml_str)
    print(f"    Saved: {os.path.basename(xml_path)} (IriusRisk XML)")

    # Save YAML
    if HAS_YAML:
        yaml_path = os.path.join(out_dir, f"{repo_name}-threat-model.yaml")
        yaml_str = otm_to_yaml(otm)
        with open(yaml_path, "w") as f:
            f.write(yaml_str)
        print(f"    Saved: {os.path.basename(yaml_path)} (YAML)")

    # Save standalone JSON (non-OTM, simpler for programmatic access)
    simple_path = os.path.join(out_dir, f"{repo_name}-threats.json")
    with open(simple_path, "w") as f:
        json.dump({
            "project": project_name,
            "repo": repo_name,
            "riskRating": risk_rating,
            "date": datetime.now().strftime("%Y-%m-%d"),
            "totalThreats": len(threats),
            "strideSummary": {
                "S": len([t for t in threats if "spoofing" in t.get("stride", [])]),
                "T": len([t for t in threats if "tampering" in t.get("stride", [])]),
                "R": len([t for t in threats if "repudiation" in t.get("stride", [])]),
                "I": len([t for t in threats if "information_disclosure" in t.get("stride", [])]),
                "D": len([t for t in threats if "denial_of_service" in t.get("stride", [])]),
                "E": len([t for t in threats if "elevation_of_privilege" in t.get("stride", [])]),
            },
            "threats": threats,
        }, f, indent=2)
    print(f"    Saved: {os.path.basename(simple_path)} (Threats JSON)")

    return len(threats)


def _auto_discover_projects(projects_dir: str):
    """Auto-discover all *-Security-Assessment project folders."""
    projects = []
    for entry in sorted(os.listdir(projects_dir)):
        if not entry.endswith("-Security-Assessment"):
            continue
        proj_path = os.path.join(projects_dir, entry)
        if not os.path.isdir(proj_path):
            continue
        # Check for scan-results/, security-scan-repos/*/artifacts/, or NFF files
        has_scans = os.path.isdir(os.path.join(proj_path, "scan-results"))
        if not has_scans:
            import glob as _g
            has_scans = bool(
                _g.glob(os.path.join(proj_path, "security-scan-repos", "*", "artifacts"))
            )
        if not has_scans:
            has_scans = any(
                os.path.isfile(os.path.join(proj_path, *segs))
                for segs in [
                    ("reports", "artifacts", "normalized-findings.json"),
                    ("reports", "artifacts", "authenticated", "normalized-findings.json"),
                    ("artifacts", "normalized-findings.json"),
                    ("normalized-findings.json",),
                ]
            )
        if not has_scans:
            continue
        # Derive short name: strip prefix and -Security-Assessment suffix
        short = entry.replace("-Security-Assessment", "")
        # Remove common org prefixes
        for prefix in ("DFH-", "NCR-", "DBK-", "LodoSoftware-"):
            if short.startswith(prefix):
                short = short[len(prefix):]
                break
        # Default risk rating (will be overridden by scan data)
        projects.append((entry, short, "MEDIUM"))
    return projects


def main():
    projects_dir = "/home/jarvis/Cursor_Projects/Projects"
    parser = argparse.ArgumentParser(
        description="JARVIS IriusRisk/OTM threat model generator. By default processes all assessment projects; use --project-dir to process a single project."
    )
    parser.add_argument(
        "--project-dir",
        type=str,
        metavar="PATH",
        help="Process only this project directory (e.g. ~/Cursor_Projects/Projects/DFH-accounts-Security-Assessment). OTM, XML, YAML, threats JSON written to project/threat-models/.",
    )
    args = parser.parse_args()

    if args.project_dir:
        proj_dir = Path(args.project_dir).expanduser().resolve()
        if not proj_dir.is_dir():
            print(f"Error: Not a directory: {proj_dir}", file=sys.stderr)
            sys.exit(1)
        proj_folder = proj_dir.name
        if not proj_folder.endswith("-Security-Assessment"):
            print(f"Warning: Folder name does not end with -Security-Assessment: {proj_folder}", file=sys.stderr)
        short = proj_folder.replace("-Security-Assessment", "")
        for prefix in ("DFH-", "NCR-", "DBK-", "LodoSoftware-"):
            if short.startswith(prefix):
                short = short[len(prefix) :]
                break
        PROJECTS = [(proj_folder, short, "MEDIUM")]
        projects_dir = str(proj_dir.parent)
    else:
        # Auto-discover all Security Assessment projects
        PROJECTS = _auto_discover_projects(projects_dir)

    print("=" * 70)
    print("  IriusRisk Threat Model Generator - JARVIS Framework")
    print("  Formats: OTM JSON, IriusRisk XML, YAML, Threats JSON")
    print("=" * 70)
    print(f"  Projects: {len(PROJECTS)}")
    print(f"  Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()

    total_threats = 0
    results = []

    for proj_folder, repo_name, risk_rating in PROJECTS:
        proj_dir = os.path.join(projects_dir, proj_folder)
        if not os.path.isdir(proj_dir):
            print(f"  SKIP: {proj_folder} (directory not found)")
            continue
        count = process_project(proj_dir, proj_folder, repo_name, risk_rating)
        total_threats += count
        results.append((repo_name, risk_rating, count))
        print()

    print("=" * 70)
    print(f"  COMPLETE: Generated threat models for {len(results)} projects")
    print(f"  Total threats: {total_threats}")
    print("  Formats: OTM JSON, XML, YAML, Threats JSON")
    print("=" * 70)

    for repo, rating, count in results:
        print(f"  {repo:50s} {rating:15s} {count} threats")


if __name__ == "__main__":
    main()
