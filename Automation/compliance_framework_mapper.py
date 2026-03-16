#!/usr/bin/env python3
"""
JARVIS Framework - Compliance Framework Mapper

Maps CWEs, finding categories, and threat types to controls across:
- NIST CSF 2.0
- PCI DSS 4.0
- OWASP Top 10 (2021)
- OWASP ASVS 4.0
- OWASP MASVS 2.0
- MITRE ATT&CK (Enterprise)

Usage:
    from compliance_framework_mapper import map_findings_to_frameworks
    result = map_findings_to_frameworks(findings, threat_entries)
"""

from typing import List, Dict, Any

# ── CWE to OWASP Top 10 (2021) ────────────────────────────────────────
# Maps CWE IDs to OWASP Top 10 categories
CWE_TO_OWASP_TOP10 = {
    # A01:2021 - Broken Access Control
    "CWE-22": "A01", "CWE-23": "A01", "CWE-35": "A01", "CWE-59": "A01",
    "CWE-200": "A01", "CWE-201": "A01", "CWE-219": "A01", "CWE-264": "A01",
    "CWE-275": "A01", "CWE-276": "A01", "CWE-284": "A01", "CWE-285": "A01",
    "CWE-352": "A01", "CWE-359": "A01", "CWE-377": "A01", "CWE-402": "A01",
    "CWE-425": "A01", "CWE-441": "A01", "CWE-497": "A01", "CWE-538": "A01",
    "CWE-540": "A01", "CWE-548": "A01", "CWE-552": "A01", "CWE-566": "A01",
    "CWE-601": "A01", "CWE-639": "A01", "CWE-651": "A01", "CWE-668": "A01",
    "CWE-706": "A01", "CWE-862": "A01", "CWE-863": "A01", "CWE-913": "A01",
    "CWE-922": "A01", "CWE-1275": "A01",
    # A02:2021 - Cryptographic Failures
    "CWE-261": "A02", "CWE-296": "A02", "CWE-310": "A02", "CWE-319": "A02",
    "CWE-321": "A02", "CWE-322": "A02", "CWE-323": "A02", "CWE-324": "A02",
    "CWE-325": "A02", "CWE-326": "A02", "CWE-327": "A02", "CWE-328": "A02",
    "CWE-329": "A02", "CWE-330": "A02", "CWE-331": "A02", "CWE-335": "A02",
    "CWE-336": "A02", "CWE-337": "A02", "CWE-338": "A02", "CWE-340": "A02",
    "CWE-347": "A02", "CWE-523": "A02", "CWE-720": "A02", "CWE-757": "A02",
    "CWE-759": "A02", "CWE-760": "A02", "CWE-780": "A02", "CWE-818": "A02",
    "CWE-916": "A02",
    # A03:2021 - Injection
    "CWE-20": "A03", "CWE-74": "A03", "CWE-75": "A03", "CWE-77": "A03",
    "CWE-78": "A03", "CWE-79": "A03", "CWE-80": "A03", "CWE-83": "A03",
    "CWE-87": "A03", "CWE-88": "A03", "CWE-89": "A03", "CWE-90": "A03",
    "CWE-91": "A03", "CWE-93": "A03", "CWE-94": "A03", "CWE-95": "A03",
    "CWE-96": "A03", "CWE-97": "A03", "CWE-98": "A03", "CWE-99": "A03",
    "CWE-100": "A03", "CWE-113": "A03", "CWE-116": "A03", "CWE-138": "A03",
    "CWE-184": "A03", "CWE-470": "A03", "CWE-471": "A03", "CWE-564": "A03",
    "CWE-610": "A03", "CWE-643": "A03", "CWE-644": "A03", "CWE-652": "A03",
    "CWE-917": "A03",
    # A04:2021 - Insecure Design
    "CWE-73": "A04", "CWE-183": "A04", "CWE-209": "A04", "CWE-213": "A04",
    "CWE-235": "A04", "CWE-256": "A04", "CWE-257": "A04", "CWE-266": "A04",
    "CWE-269": "A04", "CWE-280": "A04", "CWE-311": "A04", "CWE-312": "A04",
    "CWE-313": "A04", "CWE-316": "A04", "CWE-419": "A04", "CWE-430": "A04",
    "CWE-434": "A04", "CWE-444": "A04", "CWE-451": "A04", "CWE-472": "A04",
    "CWE-501": "A04", "CWE-522": "A04", "CWE-525": "A04", "CWE-539": "A04",
    "CWE-579": "A04", "CWE-598": "A04", "CWE-602": "A04", "CWE-642": "A04",
    "CWE-646": "A04", "CWE-650": "A04", "CWE-653": "A04", "CWE-656": "A04",
    "CWE-657": "A04", "CWE-799": "A04", "CWE-840": "A04", "CWE-841": "A04",
    "CWE-927": "A04", "CWE-1021": "A04", "CWE-1173": "A04",
    # A05:2021 - Security Misconfiguration
    "CWE-2": "A05", "CWE-11": "A05", "CWE-13": "A05", "CWE-15": "A05",
    "CWE-16": "A05", "CWE-260": "A05", "CWE-315": "A05", "CWE-520": "A05",
    "CWE-526": "A05", "CWE-537": "A05", "CWE-541": "A05", "CWE-547": "A05",
    "CWE-611": "A05", "CWE-614": "A05", "CWE-756": "A05", "CWE-776": "A05",
    "CWE-942": "A05", "CWE-1004": "A05", "CWE-1032": "A05",
    # A06:2021 - Vulnerable and Outdated Components
    "CWE-1035": "A06", "CWE-1104": "A06",
    # A07:2021 - Identification and Authentication Failures
    "CWE-255": "A07", "CWE-259": "A07", "CWE-287": "A07", "CWE-288": "A07",
    "CWE-290": "A07", "CWE-294": "A07", "CWE-295": "A07", "CWE-297": "A07",
    "CWE-300": "A07", "CWE-302": "A07", "CWE-304": "A07", "CWE-306": "A07",
    "CWE-307": "A07", "CWE-346": "A07", "CWE-384": "A07", "CWE-521": "A07",
    "CWE-613": "A07", "CWE-620": "A07", "CWE-640": "A07", "CWE-798": "A07",
    # A08:2021 - Software and Data Integrity Failures
    "CWE-345": "A08", "CWE-353": "A08", "CWE-426": "A08", "CWE-494": "A08",
    "CWE-502": "A08", "CWE-565": "A08", "CWE-784": "A08", "CWE-829": "A08",
    "CWE-830": "A08", "CWE-915": "A08",
    # A09:2021 - Security Logging and Monitoring Failures
    "CWE-117": "A09", "CWE-223": "A09", "CWE-532": "A09", "CWE-778": "A09",
    # A10:2021 - Server-Side Request Forgery (SSRF)
    "CWE-918": "A10",
}

OWASP_TOP10_NAMES = {
    "A01": "A01:2021 - Broken Access Control",
    "A02": "A02:2021 - Cryptographic Failures",
    "A03": "A03:2021 - Injection",
    "A04": "A04:2021 - Insecure Design",
    "A05": "A05:2021 - Security Misconfiguration",
    "A06": "A06:2021 - Vulnerable and Outdated Components",
    "A07": "A07:2021 - Identification and Authentication Failures",
    "A08": "A08:2021 - Software and Data Integrity Failures",
    "A09": "A09:2021 - Security Logging and Monitoring Failures",
    "A10": "A10:2021 - Server-Side Request Forgery (SSRF)",
}

# ── Finding Category to OWASP Top 10 (fallback when no CWE) ───────────
CATEGORY_TO_OWASP = {
    "sca_critical": "A06", "sca_high": "A06", "sca_medium": "A06", "sca_low": "A06",
    "sast_injection": "A03", "sast_xss": "A03", "sast_sqli": "A03",
    "sast_auth": "A07", "sast_crypto": "A02", "sast_config": "A05",
    "sast_csrf": "A01", "sast_idor": "A01", "sast_path_traversal": "A01",
    "sast_xxe": "A05", "sast_deserialization": "A08", "sast_ssrf": "A10",
    "secret_detected": "A07", "secret_api_key": "A07", "secret_password": "A07",
    "iac_misconfig": "A05", "container_misconfig": "A05",
    "dockerfile_root": "A05", "dockerfile_no_user": "A05",
    "github_actions": "A08",
    # DAST / webapp categories
    "missing_csp": "A05", "missing_hsts": "A05",
    "session_exposure": "A07", "session_mgmt": "A07",
    "info_disclosure": "A01", "env_separation": "A05",
    "monitoring_gap": "A09", "supply_chain_cdn": "A08",
    "dast_header": "A05", "dast_injection": "A03",
    "dast_info": "A01", "dast_config": "A05",
    "port_exposure": "A05",
}

# ── OWASP Top 10 to PCI DSS 4.0 ──────────────────────────────────────
OWASP_TO_PCI = {
    "A01": ["6.2.4.a", "6.2.4.b", "7.2.1", "7.2.2"],
    "A02": ["3.5.1", "4.2.1", "6.2.4.a"],
    "A03": ["6.2.4.a", "6.2.4.b", "6.5.1"],
    "A04": ["6.2.1", "6.2.2", "6.3.1"],
    "A05": ["2.2.1", "6.2.4.a", "6.3.2", "11.3.1"],
    "A06": ["6.3.2", "6.2.4.a", "11.3.1"],
    "A07": ["6.2.4.a", "8.2.1", "8.3.1", "8.6.1"],
    "A08": ["6.2.4.a", "6.2.4.b", "6.3.2"],
    "A09": ["10.2.1", "10.2.2", "10.4.1"],
    "A10": ["6.2.4.a", "6.2.4.b"],
}

PCI_NAMES = {
    "2.2.1": "Req 2.2.1 - Secure system configuration",
    "3.5.1": "Req 3.5.1 - Protect stored cryptographic keys",
    "4.2.1": "Req 4.2.1 - Strong cryptography for transmission",
    "6.2.1": "Req 6.2.1 - Secure development lifecycle",
    "6.2.2": "Req 6.2.2 - Software development training",
    "6.2.4.a": "Req 6.2.4 - Secure coding techniques",
    "6.2.4.b": "Req 6.2.4 - Code review for vulnerabilities",
    "6.3.1": "Req 6.3.1 - Security vulnerabilities identified and managed",
    "6.3.2": "Req 6.3.2 - Software inventory maintained",
    "6.5.1": "Req 6.5.1 - Address common coding vulnerabilities",
    "7.2.1": "Req 7.2.1 - Access control system defined",
    "7.2.2": "Req 7.2.2 - Access based on job function",
    "8.2.1": "Req 8.2.1 - Unique ID for all users",
    "8.3.1": "Req 8.3.1 - MFA for admin access",
    "8.6.1": "Req 8.6.1 - System/service account management",
    "10.2.1": "Req 10.2.1 - Audit trail for user access",
    "10.2.2": "Req 10.2.2 - Audit trail for privileged actions",
    "10.4.1": "Req 10.4.1 - Audit logs reviewed daily",
    "11.3.1": "Req 11.3.1 - Internal vulnerability scans",
}

# ── OWASP Top 10 to NIST CSF 2.0 ─────────────────────────────────────
OWASP_TO_NIST = {
    "A01": ["PR.AC-1", "PR.AC-4", "PR.AC-7", "PR.PT-3"],
    "A02": ["PR.DS-1", "PR.DS-2", "PR.DS-5"],
    "A03": ["PR.DS-5", "PR.IP-1", "DE.CM-4"],
    "A04": ["ID.RA-1", "PR.IP-1", "PR.IP-2"],
    "A05": ["PR.IP-1", "PR.IP-3", "DE.CM-8"],
    "A06": ["ID.AM-2", "PR.IP-12", "DE.CM-8"],
    "A07": ["PR.AC-1", "PR.AC-7", "DE.CM-1"],
    "A08": ["PR.DS-6", "PR.DS-8", "PR.IP-1"],
    "A09": ["DE.AE-3", "DE.CM-1", "DE.CM-7"],
    "A10": ["PR.DS-5", "PR.PT-4", "DE.CM-4"],
}

NIST_NAMES = {
    "ID.AM-2": "ID.AM-2 - Software platforms and applications inventoried",
    "ID.RA-1": "ID.RA-1 - Asset vulnerabilities identified and documented",
    "PR.AC-1": "PR.AC-1 - Identities and credentials managed",
    "PR.AC-4": "PR.AC-4 - Access permissions managed (least privilege)",
    "PR.AC-7": "PR.AC-7 - Users, devices, assets authenticated",
    "PR.DS-1": "PR.DS-1 - Data-at-rest protected",
    "PR.DS-2": "PR.DS-2 - Data-in-transit protected",
    "PR.DS-5": "PR.DS-5 - Protections against data leaks",
    "PR.DS-6": "PR.DS-6 - Integrity checking for software/information",
    "PR.DS-8": "PR.DS-8 - Integrity checking for hardware",
    "PR.IP-1": "PR.IP-1 - Baseline configuration maintained",
    "PR.IP-2": "PR.IP-2 - System development lifecycle managed",
    "PR.IP-3": "PR.IP-3 - Configuration change control in place",
    "PR.IP-12": "PR.IP-12 - Vulnerability management plan developed",
    "PR.PT-3": "PR.PT-3 - Least functionality principle applied",
    "PR.PT-4": "PR.PT-4 - Communications networks protected",
    "DE.AE-3": "DE.AE-3 - Event data aggregated and correlated",
    "DE.CM-1": "DE.CM-1 - Network monitored for security events",
    "DE.CM-4": "DE.CM-4 - Malicious code detected",
    "DE.CM-7": "DE.CM-7 - Monitoring for unauthorized activity",
    "DE.CM-8": "DE.CM-8 - Vulnerability scans performed",
}

# ── OWASP Top 10 to ASVS 4.0 ─────────────────────────────────────────
OWASP_TO_ASVS = {
    "A01": ["V4.1.1", "V4.1.2", "V4.1.3", "V4.2.1", "V13.1.4"],
    "A02": ["V2.8.1", "V6.1.1", "V6.2.1", "V6.2.2", "V9.1.1"],
    "A03": ["V5.1.1", "V5.2.1", "V5.3.1", "V5.3.3", "V5.3.4"],
    "A04": ["V1.1.1", "V1.1.2", "V1.2.1", "V1.5.1", "V1.14.1"],
    "A05": ["V14.1.1", "V14.2.1", "V14.3.1", "V14.4.1"],
    "A06": ["V14.2.1", "V14.2.2", "V14.2.3"],
    "A07": ["V2.1.1", "V2.2.1", "V2.5.1", "V3.1.1", "V3.7.1"],
    "A08": ["V1.10.1", "V10.1.1", "V10.2.1", "V10.3.1"],
    "A09": ["V7.1.1", "V7.1.2", "V7.2.1", "V7.3.1"],
    "A10": ["V12.6.1", "V13.1.1"],
}

ASVS_NAMES = {
    "V1.1.1": "V1.1.1 - SDLC addresses security in all stages",
    "V1.1.2": "V1.1.2 - Threat modeling for design changes",
    "V1.2.1": "V1.2.1 - Unique service accounts used",
    "V1.5.1": "V1.5.1 - Input/output requirements defined",
    "V1.10.1": "V1.10.1 - Source code control system in use",
    "V1.14.1": "V1.14.1 - Component isolation boundaries",
    "V2.1.1": "V2.1.1 - User passwords >= 12 characters",
    "V2.2.1": "V2.2.1 - Anti-automation controls",
    "V2.5.1": "V2.5.1 - Password reset secret changes",
    "V2.8.1": "V2.8.1 - Time-based OTP for MFA",
    "V3.1.1": "V3.1.1 - Session token generation secure",
    "V3.7.1": "V3.7.1 - Session destroyed after inactivity",
    "V4.1.1": "V4.1.1 - Access control at trusted service layer",
    "V4.1.2": "V4.1.2 - User/data attributes for access control",
    "V4.1.3": "V4.1.3 - Least privilege enforced",
    "V4.2.1": "V4.2.1 - Sensitive data access controlled",
    "V5.1.1": "V5.1.1 - Input validation at server side",
    "V5.2.1": "V5.2.1 - All untrusted HTML input sanitized",
    "V5.3.1": "V5.3.1 - Output encoding for context",
    "V5.3.3": "V5.3.3 - Context-aware output escaping",
    "V5.3.4": "V5.3.4 - Data selection/queries parameterized",
    "V6.1.1": "V6.1.1 - Regulated data encrypted at rest",
    "V6.2.1": "V6.2.1 - Approved crypto algorithms used",
    "V6.2.2": "V6.2.2 - Industry-proven crypto implementations",
    "V7.1.1": "V7.1.1 - Application does not log credentials",
    "V7.1.2": "V7.1.2 - Application does not log PII",
    "V7.2.1": "V7.2.1 - Security-relevant events logged",
    "V7.3.1": "V7.3.1 - Logging protected from injection",
    "V9.1.1": "V9.1.1 - TLS used for all connections",
    "V10.1.1": "V10.1.1 - Code integrity verification",
    "V10.2.1": "V10.2.1 - No backdoor code",
    "V10.3.1": "V10.3.1 - Application has update mechanism",
    "V12.6.1": "V12.6.1 - Server does not process external entity refs",
    "V13.1.1": "V13.1.1 - All API endpoints require authentication",
    "V13.1.4": "V13.1.4 - Authorization enforcement on all endpoints",
    "V14.1.1": "V14.1.1 - Build process addresses security",
    "V14.2.1": "V14.2.1 - Component dependencies managed",
    "V14.2.2": "V14.2.2 - Unnecessary features disabled",
    "V14.2.3": "V14.2.3 - Third-party components reviewed",
    "V14.3.1": "V14.3.1 - Web/app server hardened",
    "V14.4.1": "V14.4.1 - Security headers configured",
}

# ── OWASP Top 10 to MITRE ATT&CK ─────────────────────────────────────
OWASP_TO_MITRE = {
    "A01": [("T1078", "Valid Accounts"), ("T1548", "Abuse Elevation Control")],
    "A02": [("T1557", "Adversary-in-the-Middle"), ("T1040", "Network Sniffing")],
    "A03": [("T1190", "Exploit Public-Facing App"), ("T1059", "Command/Scripting Interpreter")],
    "A04": [("T1190", "Exploit Public-Facing App"), ("T1211", "Exploitation for Defense Evasion")],
    "A05": [("T1574", "Hijack Execution Flow"), ("T1068", "Exploitation for Privilege Escalation")],
    "A06": [("T1195", "Supply Chain Compromise"), ("T1190", "Exploit Public-Facing App")],
    "A07": [("T1078", "Valid Accounts"), ("T1110", "Brute Force"), ("T1556", "Modify Authentication Process")],
    "A08": [("T1195", "Supply Chain Compromise"), ("T1072", "Software Deployment Tools")],
    "A09": [("T1070", "Indicator Removal"), ("T1562", "Impair Defenses")],
    "A10": [("T1090", "Proxy"), ("T1071", "Application Layer Protocol")],
}

# ── Tool-based category inference (when CWE is missing) ────────────────
TOOL_TO_CATEGORY = {
    # SAST / SCA / Secret / IaC (existing)
    "Semgrep": "sast_injection",
    "Grype": "sca_high",
    "Trivy": "sca_high",
    "OSV-Scanner": "sca_high",
    "Gitleaks": "secret_detected",
    "TruffleHog": "secret_detected",
    "Checkov": "iac_misconfig",
    "Hadolint": "container_misconfig",
    # DAST / Recon tools
    "ZAP": "dast_config",
    "Nikto": "dast_config",
    "Nuclei": "dast_config",
    "httpx": "dast_header",
    "ffuf": "dast_config",
    "sqlmap": "dast_injection",
    "rustscan": "port_exposure",
    "Burp": "dast_config",
    "WhatWeb": "dast_info",
    "Manual": "dast_config",
    "Browser": "dast_config",
}

# Rule-based Semgrep categorization
SEMGREP_CATEGORY_KEYWORDS = {
    "injection": "sast_injection", "sqli": "sast_sqli", "xss": "sast_xss",
    "csrf": "sast_csrf", "ssrf": "sast_ssrf", "xxe": "sast_xxe",
    "auth": "sast_auth", "crypto": "sast_crypto", "password": "sast_auth",
    "deserialization": "sast_deserialization", "path-traversal": "sast_path_traversal",
    "open-redirect": "sast_injection", "cookie": "sast_config",
    "hardcoded": "secret_detected", "secret": "secret_detected",
}


def _infer_category(finding):
    """Infer finding category from tool + rule ID."""
    tool = finding.get("tool", "")
    rule_id = finding.get("id", "").lower()

    # Check Semgrep rules by keyword
    if tool == "Semgrep":
        for keyword, cat in SEMGREP_CATEGORY_KEYWORDS.items():
            if keyword in rule_id:
                return cat
        return "sast_injection"

    return TOOL_TO_CATEGORY.get(tool, "sast_config")


def _extract_cwes(finding):
    """Extract CWE IDs from a finding."""
    cwes = []
    cwe_raw = finding.get("cwe", [])
    if isinstance(cwe_raw, str):
        cwe_raw = [cwe_raw]
    for c in cwe_raw:
        if isinstance(c, str):
            # Extract CWE-XXX from strings like "CWE-79: Cross-site Scripting"
            parts = c.split(":")
            cwes.append(parts[0].strip())
    return cwes


def map_finding_to_frameworks(finding):
    """Map a single finding to all compliance frameworks."""
    cwes = _extract_cwes(finding)
    category = _infer_category(finding)

    # Determine OWASP Top 10
    owasp_top10 = set()
    for cwe in cwes:
        if cwe in CWE_TO_OWASP_TOP10:
            owasp_top10.add(CWE_TO_OWASP_TOP10[cwe])
    if not owasp_top10 and category in CATEGORY_TO_OWASP:
        owasp_top10.add(CATEGORY_TO_OWASP[category])
    if not owasp_top10:
        owasp_top10.add("A05")  # Default: misconfiguration

    # Build framework mappings from OWASP Top 10
    nist = set()
    pci = set()
    asvs = set()
    mitre = set()

    for ot in owasp_top10:
        nist.update(OWASP_TO_NIST.get(ot, []))
        pci.update(OWASP_TO_PCI.get(ot, []))
        asvs.update(OWASP_TO_ASVS.get(ot, []))
        for tid, tname in OWASP_TO_MITRE.get(ot, []):
            mitre.add((tid, tname))

    return {
        "owasp_top10": sorted(owasp_top10),
        "nist_csf": sorted(nist),
        "pci_dss": sorted(pci),
        "asvs": sorted(asvs),
        "mitre_attack": sorted(mitre),
    }


def map_findings_to_frameworks(findings_by_severity):
    """Map all findings to frameworks and produce aggregate mapping.

    Args:
        findings_by_severity: dict of {severity: [finding_dicts]}

    Returns:
        dict with per-framework aggregated mappings and per-finding detail
    """
    all_owasp = {}  # owasp_id -> {name, count, severities, findings}
    all_nist = {}
    all_pci = {}
    all_asvs = {}
    all_mitre = {}

    for sev, items in findings_by_severity.items():
        for item in items:
            mapping = map_finding_to_frameworks(item)

            for ot in mapping["owasp_top10"]:
                if ot not in all_owasp:
                    all_owasp[ot] = {
                        "id": ot, "name": OWASP_TOP10_NAMES.get(ot, ot),
                        "count": 0, "severities": set(), "findings": []
                    }
                all_owasp[ot]["count"] += 1
                all_owasp[ot]["severities"].add(sev)
                all_owasp[ot]["findings"].append(item.get("id", ""))

            for n in mapping["nist_csf"]:
                if n not in all_nist:
                    all_nist[n] = {
                        "id": n, "name": NIST_NAMES.get(n, n),
                        "count": 0, "severities": set()
                    }
                all_nist[n]["count"] += 1
                all_nist[n]["severities"].add(sev)

            for p in mapping["pci_dss"]:
                if p not in all_pci:
                    all_pci[p] = {
                        "id": p, "name": PCI_NAMES.get(p, p),
                        "count": 0, "severities": set()
                    }
                all_pci[p]["count"] += 1
                all_pci[p]["severities"].add(sev)

            for a in mapping["asvs"]:
                if a not in all_asvs:
                    all_asvs[a] = {
                        "id": a, "name": ASVS_NAMES.get(a, a),
                        "count": 0, "severities": set()
                    }
                all_asvs[a]["count"] += 1
                all_asvs[a]["severities"].add(sev)

            for tid, tname in mapping["mitre_attack"]:
                if tid not in all_mitre:
                    all_mitre[tid] = {
                        "id": tid, "name": tname,
                        "count": 0, "severities": set()
                    }
                all_mitre[tid]["count"] += 1
                all_mitre[tid]["severities"].add(sev)

    # Convert sets to sorted lists for JSON serialization
    for d in [all_owasp, all_nist, all_pci, all_asvs, all_mitre]:
        for v in d.values():
            v["severities"] = sorted(v["severities"], key=lambda s: {
                "critical": 0, "high": 1, "medium": 2, "low": 3, "info": 4
            }.get(s, 5))

    return {
        "owasp_top10": dict(sorted(all_owasp.items())),
        "nist_csf": dict(sorted(all_nist.items())),
        "pci_dss": dict(sorted(all_pci.items())),
        "asvs": dict(sorted(all_asvs.items())),
        "mitre_attack": dict(sorted(all_mitre.items())),
    }


def generate_compliance_markdown(framework_map):
    """Generate comprehensive compliance mapping Markdown."""
    lines = ["## Compliance Framework Mapping", ""]

    # OWASP Top 10
    lines.extend([
        "### OWASP Top 10 (2021)", "",
        "| Category | Findings | Max Severity | Status |",
        "|---|---|---|---|",
    ])
    for ot_id, data in framework_map["owasp_top10"].items():
        max_sev = data["severities"][0] if data["severities"] else "info"
        status = "Findings Detected" if data["count"] > 0 else "Clean"
        lines.append(
            f"| **{data['name']}** | {data['count']} | "
            f"{max_sev.upper()} | {status} |"
        )

    # PCI DSS 4.0
    lines.extend(["", "### PCI DSS 4.0", "",
                   "| Requirement | Description | Findings | Max Severity |",
                   "|---|---|---|---|"])
    for p_id, data in framework_map["pci_dss"].items():
        max_sev = data["severities"][0] if data["severities"] else "info"
        lines.append(
            f"| **{p_id}** | {data['name']} | "
            f"{data['count']} | {max_sev.upper()} |"
        )

    # NIST CSF 2.0
    lines.extend(["", "### NIST CSF 2.0", "",
                   "| Control | Description | Findings | Max Severity |",
                   "|---|---|---|---|"])
    for n_id, data in framework_map["nist_csf"].items():
        max_sev = data["severities"][0] if data["severities"] else "info"
        lines.append(
            f"| **{n_id}** | {data['name']} | "
            f"{data['count']} | {max_sev.upper()} |"
        )

    # OWASP ASVS 4.0
    lines.extend(["", "### OWASP ASVS 4.0", "",
                   "| Control | Description | Findings | Max Severity |",
                   "|---|---|---|---|"])
    for a_id, data in framework_map["asvs"].items():
        max_sev = data["severities"][0] if data["severities"] else "info"
        lines.append(
            f"| **{a_id}** | {data['name']} | "
            f"{data['count']} | {max_sev.upper()} |"
        )

    # MITRE ATT&CK
    lines.extend(["", "### MITRE ATT&CK (Enterprise)", "",
                   "| Technique ID | Technique Name | Findings | Max Severity |",
                   "|---|---|---|---|"])
    for m_id, data in framework_map["mitre_attack"].items():
        max_sev = data["severities"][0] if data["severities"] else "info"
        lines.append(
            f"| **{m_id}** | {data['name']} | "
            f"{data['count']} | {max_sev.upper()} |"
        )

    # Framework coverage Mermaid diagram
    lines.extend(["", "### Framework Coverage Visualization", "",
                   "```mermaid", "flowchart LR"])
    lines.append('    subgraph findings["Scan Findings"]')
    lines.append('        sast["SAST"]')
    lines.append('        sca["SCA"]')
    lines.append('        secrets["Secrets"]')
    lines.append('        iac["IaC/Container"]')
    lines.append('    end')
    lines.append('    subgraph frameworks["Compliance Frameworks"]')
    ot_count = len(framework_map["owasp_top10"])
    pci_count = len(framework_map["pci_dss"])
    nist_count = len(framework_map["nist_csf"])
    asvs_count = len(framework_map["asvs"])
    mitre_count = len(framework_map["mitre_attack"])
    lines.append(f'        owasp["OWASP Top 10<br/>{ot_count} categories"]')
    lines.append(f'        pci["PCI DSS 4.0<br/>{pci_count} requirements"]')
    lines.append(f'        nist["NIST CSF 2.0<br/>{nist_count} controls"]')
    lines.append(f'        asvs["OWASP ASVS 4.0<br/>{asvs_count} controls"]')
    lines.append(f'        mitre["MITRE ATT&CK<br/>{mitre_count} techniques"]')
    lines.append('    end')
    lines.append('    sast --> owasp')
    lines.append('    sca --> owasp')
    lines.append('    secrets --> owasp')
    lines.append('    iac --> owasp')
    lines.append('    owasp --> pci')
    lines.append('    owasp --> nist')
    lines.append('    owasp --> asvs')
    lines.append('    owasp --> mitre')
    lines.append("```")

    return "\n".join(lines)


# ── FFIEC Domain Mapping (aligned with NIST CSF 2.0) ─────────────────
# FFIEC CAT domains mapped to existing NIST CSF controls
# This allows FFIEC compliance calculation from NIST CSF coverage
FFIEC_TO_NIST_CSF = {
    # D1 - Development & Acquisition (Risk Management)
    "D1.RM": ["ID.RA-1", "ID.RA-2", "ID.RA-3", "ID.RM-1", "ID.RM-2", "ID.RM-3"],
    "D1.G": ["ID.GV-1", "ID.GV-2", "ID.GV-3", "ID.GV-4"],
    "D1.RA": ["ID.RA-1", "ID.RA-2", "ID.RA-3", "ID.RA-4", "ID.RA-5", "ID.RA-6"],

    # D2 - Development Controls & Testing/Security
    "D2.DC": ["PR.DS-1", "PR.DS-2", "PR.DS-6", "PR.DS-7", "PR.IP-1", "PR.IP-2"],
    "D2.TS": ["DE.DP-1", "DE.DP-2", "DE.DP-3", "DE.CM-1", "DE.CM-4", "DE.CM-8"],
    "D2.AC": ["PR.AC-1", "PR.AC-3", "PR.AC-4", "PR.AC-5", "PR.AC-6", "PR.AC-7"],
    "D2.AT": ["PR.AT-1", "PR.AT-2", "PR.AT-3", "PR.AT-4", "PR.AT-5"],

    # D3 - Change Management
    "D3.CM": ["PR.IP-3", "PR.IP-6", "PR.IP-9", "PR.IP-12", "PR.MA-1", "PR.MA-2"],
    "D3.PC": ["PR.IP-1", "PR.IP-3", "PR.IP-4", "PR.IP-5"],

    # D4 - Incident Response
    "D4.IR": ["RS.RP-1", "RS.CO-1", "RS.CO-2", "RS.CO-3", "RS.CO-4", "RS.CO-5"],
    "D4.AN": ["RS.AN-1", "RS.AN-2", "RS.AN-3", "RS.AN-4", "RS.AN-5"],
    "D4.MI": ["RS.MI-1", "RS.MI-2", "RS.MI-3"],

    # D5 - Continuous Improvement
    "D5.CI": ["RC.RP-1", "RC.IM-1", "RC.IM-2", "RC.CO-1", "RC.CO-2", "RC.CO-3"],
    "D5.IM": ["RC.IM-1", "RC.IM-2"],
}

FFIEC_DOMAIN_NAMES = {
    "D1.RM": "D1 - Risk Management",
    "D1.G": "D1 - Governance",
    "D1.RA": "D1 - Risk Assessment",
    "D2.DC": "D2 - Development Controls",
    "D2.TS": "D2 - Testing & Security",
    "D2.AC": "D2 - Access Control",
    "D2.AT": "D2 - Awareness & Training",
    "D3.CM": "D3 - Change Management",
    "D3.PC": "D3 - Production Controls",
    "D4.IR": "D4 - Incident Response",
    "D4.AN": "D4 - Analysis",
    "D4.MI": "D4 - Mitigation",
    "D5.CI": "D5 - Continuous Improvement",
    "D5.IM": "D5 - Improvement",
}

# ── DORA Metrics to GRC Control Mapping ──────────────────────────────
# Maps DORA metrics to compliance framework controls
DORA_TO_CONTROLS = {
    "deployment_frequency": {
        "nist_csf": ["PR.DS-6", "PR.IP-2", "PR.IP-6"],
        "ffiec": ["D2.DC", "D3.CM", "D3.PC"],
        "pci_dss": ["6.3.2", "6.4.3"],
        "description": "Security gate pass rate in deployment pipeline"
    },
    "lead_time_for_changes": {
        "nist_csf": ["RS.RP-1", "RS.AN-3", "RS.MI-3"],
        "ffiec": ["D4.IR", "D4.MI", "D5.CI"],
        "pci_dss": ["12.10.1", "6.3.1"],
        "description": "Mean time to remediate security findings"
    },
    "change_failure_rate": {
        "nist_csf": ["DE.CM-4", "DE.CM-8", "PR.IP-6"],
        "ffiec": ["D2.TS", "D3.CM", "D5.CI"],
        "pci_dss": ["6.2.4.a", "6.2.4.b", "11.3.1"],
        "description": "Security regression rate (new vulnerabilities introduced)"
    },
    "mean_time_to_restore": {
        "nist_csf": ["RS.MI-1", "RS.MI-2", "RS.MI-3", "RC.RP-1"],
        "ffiec": ["D4.IR", "D4.MI", "D5.IM"],
        "pci_dss": ["10.6.2", "12.10.1"],
        "description": "Incident response and security patching time"
    },
}

# DORA Maturity Levels
DORA_MATURITY_LEVELS = {
    "elite": {
        "description": "Top performers",
        "deployment_frequency": "Multiple deploys per day",
        "lead_time": "Less than 1 day",
        "change_failure_rate": "0-5%",
        "mttr": "Less than 1 hour",
        "security_gate_pass_rate": ">95%",
        "security_regression_rate": "<3%",
        "critical_mttr_days": "<7"
    },
    "performing": {
        "description": "Above average",
        "deployment_frequency": "Weekly to monthly",
        "lead_time": "1 day to 1 week",
        "change_failure_rate": "5-15%",
        "mttr": "Less than 1 day",
        "security_gate_pass_rate": "80-95%",
        "security_regression_rate": "3-10%",
        "critical_mttr_days": "7-14"
    },
    "developing": {
        "description": "Average",
        "deployment_frequency": "Monthly to quarterly",
        "lead_time": "1 week to 1 month",
        "change_failure_rate": "15-30%",
        "mttr": "1 day to 1 week",
        "security_gate_pass_rate": "60-80%",
        "security_regression_rate": "10-20%",
        "critical_mttr_days": "14-30"
    },
    "emerging": {
        "description": "Below average",
        "deployment_frequency": "Quarterly or less",
        "lead_time": "More than 1 month",
        "change_failure_rate": ">30%",
        "mttr": "More than 1 week",
        "security_gate_pass_rate": "<60%",
        "security_regression_rate": ">20%",
        "critical_mttr_days": ">30"
    }
}


def map_nist_csf_to_ffiec(nist_controls: List[str]) -> Dict[str, List[str]]:
    """
    Map NIST CSF controls to FFIEC domains.

    Args:
        nist_controls: List of NIST CSF control IDs (e.g., ["PR.DS-6", "RS.RP-1"])

    Returns:
        Dictionary mapping FFIEC domains to applicable controls
    """
    ffiec_mapping = {}

    for ffiec_domain, nist_list in FFIEC_TO_NIST_CSF.items():
        mapped_controls = [ctrl for ctrl in nist_controls if ctrl in nist_list]
        if mapped_controls:
            ffiec_mapping[ffiec_domain] = mapped_controls

    return ffiec_mapping


def map_dora_to_compliance(dora_metric: str) -> Dict[str, Any]:
    """
    Map DORA metric to compliance framework controls.

    Args:
        dora_metric: DORA metric name (e.g., "deployment_frequency")

    Returns:
        Dictionary with framework control mappings and description
    """
    return DORA_TO_CONTROLS.get(dora_metric, {})


def calculate_ffiec_compliance_from_nist(nist_compliance_pct: float) -> Dict[str, Any]:
    """
    Calculate FFIEC compliance percentage from NIST CSF coverage.

    Since FFIEC maps directly to NIST CSF, we can derive FFIEC compliance.

    Args:
        nist_compliance_pct: NIST CSF compliance percentage (0-100)

    Returns:
        Dictionary with FFIEC compliance details
    """
    # FFIEC compliance is directly proportional to NIST CSF coverage
    # Apply slight adjustment for FFIEC-specific requirements
    ffiec_compliance_pct = nist_compliance_pct * 0.95  # 5% adjustment for domain-specific items

    # Determine FFIEC maturity level
    if ffiec_compliance_pct >= 85:
        maturity = "advanced"
    elif ffiec_compliance_pct >= 70:
        maturity = "intermediate"
    elif ffiec_compliance_pct >= 50:
        maturity = "evolving"
    else:
        maturity = "baseline"

    return {
        "compliance_pct": round(ffiec_compliance_pct, 2),
        "maturity_level": maturity,
        "based_on_nist_csf": True,
        "nist_csf_coverage": nist_compliance_pct,
        "domains_covered": len([d for d in FFIEC_TO_NIST_CSF.keys() if ffiec_compliance_pct > 50])
    }


def get_dora_maturity_level(metrics: Dict[str, float]) -> str:
    """
    Determine DORA maturity level from metrics.

    Args:
        metrics: Dictionary with DORA metric values
            - deployment_pass_rate: percentage
            - critical_mttr_days: days
            - security_regression_rate: percentage

    Returns:
        Maturity level: elite, performing, developing, or emerging
    """
    pass_rate = metrics.get("deployment_pass_rate", 0)
    mttr_days = metrics.get("critical_mttr_days", 999)
    regression = metrics.get("security_regression_rate", 100)

    # Elite criteria
    if pass_rate >= 95 and mttr_days < 7 and regression < 3:
        return "elite"
    # Performing criteria
    elif pass_rate >= 80 and mttr_days < 14 and regression < 10:
        return "performing"
    # Developing criteria
    elif pass_rate >= 60 and mttr_days < 30 and regression < 20:
        return "developing"
    # Emerging
    else:
        return "emerging"


if __name__ == "__main__":
    # Self-test
    test_findings = {
        "critical": [{"tool": "Semgrep", "id": "java.lang.security.audit.sqli", "message": "SQL injection", "file": "test.java", "line": 1}],
        "high": [
            {"tool": "Grype", "id": "CVE-2024-1234", "message": "Spring vuln", "file": "spring@5.3", "line": 0},
            {"tool": "Gitleaks", "id": "generic-api-key", "message": "Secret: API key", "file": ".env", "line": 3},
        ],
        "medium": [{"tool": "Checkov", "id": "CKV_DOCKER_2", "message": "Healthcheck missing", "file": "Dockerfile", "line": 1}],
        "low": [],
        "info": [],
    }
    result = map_findings_to_frameworks(test_findings)
    md = generate_compliance_markdown(result)
    print(md)
    print("\nFramework coverage:")
    for fw, data in result.items():
        print(f"  {fw}: {len(data)} controls/categories mapped")

    # Test FFIEC mapping
    print("\n=== FFIEC Mapping Test ===")
    nist_controls = ["PR.DS-6", "RS.RP-1", "DE.CM-4"]
    ffiec_map = map_nist_csf_to_ffiec(nist_controls)
    print(f"NIST controls {nist_controls} map to FFIEC:")
    for domain, controls in ffiec_map.items():
        print(f"  {FFIEC_DOMAIN_NAMES.get(domain, domain)}: {controls}")

    # Test DORA maturity
    print("\n=== DORA Maturity Test ===")
    test_metrics = {
        "deployment_pass_rate": 85,
        "critical_mttr_days": 10,
        "security_regression_rate": 8
    }
    maturity = get_dora_maturity_level(test_metrics)
    print(f"Metrics {test_metrics} → Maturity: {maturity}")
    print(f"Maturity description: {DORA_MATURITY_LEVELS[maturity]['description']}")
