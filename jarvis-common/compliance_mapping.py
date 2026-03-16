#!/usr/bin/env python3
"""
Compliance Mapping Module for Security Vulnerabilities

Maps vulnerabilities to compliance frameworks:
- FFIEC
- NIST CSF 2.0
- NIST AI RMF (if applicable)
- OWASP Top 10
- PCI DSS
- SOC 2

Created: 2026-01-09
Author: JARVIS
Compliance: NIST CSF 2.0, FFIEC
"""

from typing import Dict, List
from enum import Enum


class VulnerabilityType(Enum):
    """Common vulnerability types"""
    SQL_INJECTION = "sql-injection"
    XSS = "xss"
    XSS_REFLECTED = "xss-reflected"
    XSS_STORED = "xss-stored"
    PATH_TRAVERSAL = "path-traversal"
    CMD_INJECTION = "cmd-injection"
    CRYPTO_BAD_MAC = "crypto-bad-mac"
    WEAK_RANDOMNESS = "weak-randomness"
    UNTRUSTED_DESERIALIZATION = "untrusted-deserialization"
    LOG_INJECTION = "log-injection"
    CACHE_CONTROLS_MISSING = "cache-controls-missing"
    CLICKJACKING_CONTROL_MISSING = "clickjacking-control-missing"
    INSECURE_COOKIE = "insecure-cookie"
    WEAK_CRYPTO = "weak-crypto"
    SSRF = "ssrf"
    XXE = "xxe"
    BROKEN_AUTH = "broken-authentication"
    SENSITIVE_DATA_EXPOSURE = "sensitive-data-exposure"
    XML_EXTERNAL_ENTITY = "xml-external-entity"


class ComplianceFramework:
    """Compliance framework mappings"""

    # OWASP Top 10 2021 mappings
    OWASP_TOP_10_2021 = {
        "A01:2021-Broken Access Control": [
            VulnerabilityType.PATH_TRAVERSAL,
            VulnerabilityType.SSRF,
            VulnerabilityType.BROKEN_AUTH,
        ],
        "A02:2021-Cryptographic Failures": [
            VulnerabilityType.CRYPTO_BAD_MAC,
            VulnerabilityType.WEAK_CRYPTO,
            VulnerabilityType.WEAK_RANDOMNESS,
            VulnerabilityType.INSECURE_COOKIE,
            VulnerabilityType.SENSITIVE_DATA_EXPOSURE,
        ],
        "A03:2021-Injection": [
            VulnerabilityType.SQL_INJECTION,
            VulnerabilityType.CMD_INJECTION,
            VulnerabilityType.LOG_INJECTION,
            VulnerabilityType.XXE,
            VulnerabilityType.XML_EXTERNAL_ENTITY,
        ],
        "A04:2021-Insecure Design": [
            VulnerabilityType.CACHE_CONTROLS_MISSING,
            VulnerabilityType.CLICKJACKING_CONTROL_MISSING,
        ],
        "A05:2021-Security Misconfiguration": [
            VulnerabilityType.CACHE_CONTROLS_MISSING,
            VulnerabilityType.INSECURE_COOKIE,
        ],
        "A07:2021-Identification and Authentication Failures": [
            VulnerabilityType.BROKEN_AUTH,
        ],
        "A08:2021-Software and Data Integrity Failures": [
            VulnerabilityType.UNTRUSTED_DESERIALIZATION,
        ],
    }

    # NIST CSF 2.0 mappings
    NIST_CSF_2_0 = {
        "PR.DS-01": "Data-at-rest protection",  # Cryptographic failures
        "PR.DS-02": "Data-in-transit protection",  # Cryptographic failures
        "PR.DS-03": "Data-in-use protection",
        "PR.AC-01": "Identity and access management",  # Broken access control
        "PR.AC-02": "Access enforcement",  # Broken access control
        "PR.AC-03": "Remote access management",
        "PR.IP-01": "Configuration management",  # Security misconfiguration
        "PR.IP-02": "System change management",
        "PR.IP-03": "System component inventory",
        "DE.CM-01": "Network monitoring",  # Detection
        "DE.CM-02": "Physical monitoring",
        "DE.CM-03": "Personnel activity monitoring",
        "DE.AE-01": "Event logging",  # Log injection
        "DE.AE-02": "Event analysis",
        "RS.MI-01": "Incident mitigation",  # Response
        "RS.CO-01": "Response coordination",
    }

    # FFIEC Information Security Booklet mappings (verified 2026-01-09)
    # Source: FFIEC Information Security Booklet (2024)
    # Full reference: Knowledge-Base/FFIEC-Information-Security-Booklet-Section-Mappings.md
    FFIEC = {
        # Legacy generic mappings (for backward compatibility)
        "IT-1": "Information Security Program",
        "IT-2": "Access Controls",
        "IT-3": "Network Security",
        "IT-4": "Vulnerability Management",
        "IT-5": "Patch Management",
        "IT-6": "Encryption",
        "IT-7": "Incident Response",
        "IT-8": "Business Continuity",

        # Verified section mappings from Information Security Booklet
        "II.C.20": "Oversight of Third-Party Service Providers",
        "II.C.20(a)": "Outsourced Cloud Computing",
        "II.C.20(b)": "Managed Security Service Providers",
        "II.C.17": "Application Security",
        "II.C.16": "Customer Remote Access to Financial Services",
        "II.C.16(a)": "Customer Awareness",
        "II.C.13": "Control of Information",
        "II.C.13(a)": "Storage",
        "II.C.13(b)": "Electronic Transmission of Information",
        "II.C.13(c)": "Disposal of Information",
        "II.C.12": "Malware Mitigation",
        "II.C.3": "Control Types",
        "II.C.4": "Control Implementation",
        "II.C.9": "Network Controls",
        "II.C.19": "Encryption",
        "II.C.10": "Change Management Within the IT Environment",
        "II.C.10(d)": "Patch Management",
        "III.D": "Incident Response",
        "II.C.21": "Business Continuity Considerations",
    }

    # PCI DSS mappings
    PCI_DSS = {
        "Req 1": "Install and maintain network security controls",
        "Req 2": "Apply secure configurations",
        "Req 3": "Protect stored cardholder data",
        "Req 4": "Protect cardholder data with strong cryptography during transmission",
        "Req 5": "Protect all systems and networks from malicious software",
        "Req 6": "Develop and maintain secure systems and software",
        "Req 7": "Restrict access to cardholder data by business need to know",
        "Req 8": "Identify users and authenticate access to system components",
        "Req 9": "Restrict physical access to cardholder data",
        "Req 10": "Log and monitor all access to system components and cardholder data",
        "Req 11": "Test security of systems and networks regularly",
        "Req 12": "Support information security with organizational policies and programs",
    }

    # SOC 2 mappings
    SOC_2 = {
        "CC1.1": "Control Environment",
        "CC2.1": "Communication and Information",
        "CC3.1": "Risk Assessment",
        "CC4.1": "Monitoring Activities",
        "CC5.1": "Control Activities",
        "CC6.1": "Logical and Physical Access Controls",
        "CC6.2": "System Operations",
        "CC6.3": "Change Management",
        "CC6.4": "Risk Mitigation",
        "CC7.1": "System Security",
        "CC7.2": "Transmission Security",
        "CC7.3": "System Boundaries",
        "CC7.4": "Encryption",
    }

    # NIST AI RMF mappings (if AI/ML technologies detected)
    NIST_AI_RMF = {
        "MAP-1": "Inventory AI systems",
        "MAP-2": "Document AI system characteristics",
        "MEASURE-1": "Measure AI system performance",
        "MEASURE-2": "Measure AI system risks",
        "MANAGE-1": "Manage AI system risks",
        "GOVERN-1": "Govern AI systems",
    }


def map_vulnerability_to_owasp(vuln_type: str) -> List[str]:
    """Map vulnerability type to OWASP Top 10 2021"""
    mappings = []
    vuln_enum = None

    # Normalize vulnerability type
    vuln_lower = vuln_type.lower().replace("_", "-")

    try:
        vuln_enum = VulnerabilityType(vuln_lower)
    except ValueError:
        # Try partial matches
        for vtype in VulnerabilityType:
            if vtype.value in vuln_lower or vuln_lower in vtype.value:
                vuln_enum = vtype
                break

    if vuln_enum:
        for category, types in ComplianceFramework.OWASP_TOP_10_2021.items():
            if vuln_enum in types:
                mappings.append(category)

    return mappings if mappings else ["A03:2021-Injection"]  # Default


def map_vulnerability_to_nist_csf(vuln_type: str, severity: str) -> List[str]:
    """Map vulnerability to NIST CSF 2.0 controls"""
    mappings = []
    vuln_lower = vuln_type.lower()

    # Cryptographic failures
    if "crypto" in vuln_lower or "weak" in vuln_lower or "hash" in vuln_lower:
        mappings.extend(["PR.DS-01", "PR.DS-02"])

    # Access control
    if "path" in vuln_lower or "traversal" in vuln_lower or "access" in vuln_lower:
        mappings.extend(["PR.AC-01", "PR.AC-02"])

    # Injection
    if "injection" in vuln_lower or "sql" in vuln_lower or "xss" in vuln_lower:
        mappings.extend(["PR.IP-01", "DE.AE-01"])

    # Log injection
    if "log" in vuln_lower:
        mappings.extend(["DE.AE-01", "DE.AE-02"])

    # Security misconfiguration
    if "missing" in vuln_lower or "control" in vuln_lower:
        mappings.extend(["PR.IP-01", "PR.IP-02"])

    # Always include detection for high/critical
    if severity in ["HIGH", "CRITICAL"]:
        mappings.extend(["DE.CM-01", "DE.AE-01"])

    return list(set(mappings)) if mappings else ["PR.IP-01"]  # Default


def map_vulnerability_to_ffiec(vuln_type: str, severity: str) -> List[str]:
    """
    Map vulnerability to FFIEC Information Security Booklet controls

    Uses verified section numbers from FFIEC Information Security Booklet (2024).
    See Knowledge-Base/FFIEC-Information-Security-Booklet-Section-Mappings.md for full reference.
    """
    mappings = []
    vuln_lower = vuln_type.lower()

    # Always include vulnerability management (legacy IT-4 for backward compatibility)
    mappings.append("IT-4")

    # Third-party/service provider issues (verified section II.C.20)
    if "third-party" in vuln_lower or "service provider" in vuln_lower or "vendor" in vuln_lower or "sri" in vuln_lower:
        mappings.extend(["II.C.20", "IT-4"])  # Include legacy for compatibility

    # Application security issues (verified section II.C.17)
    if "injection" in vuln_lower or "xss" in vuln_lower or "application" in vuln_lower or "widget" in vuln_lower:
        mappings.extend(["II.C.17", "IT-3"])  # Application Security + legacy Network Security

    # Cryptographic issues (verified section II.C.19)
    if "crypto" in vuln_lower or "weak" in vuln_lower or "hash" in vuln_lower or "encryption" in vuln_lower:
        mappings.extend(["II.C.19", "IT-6"])  # Encryption + legacy

    # Customer information/data protection (verified section II.C.13)
    if "data" in vuln_lower or "customer" in vuln_lower or "information" in vuln_lower or "transmission" in vuln_lower:
        mappings.extend(["II.C.13", "II.C.13(b)"])  # Control of Information, Electronic Transmission

    # Malware issues (verified section II.C.12)
    if "malware" in vuln_lower or "malicious" in vuln_lower or "attachment" in vuln_lower:
        mappings.extend(["II.C.12", "IT-5"])  # Malware Mitigation + legacy

    # Access control (verified sections II.C.7, II.C.15)
    if "path" in vuln_lower or "traversal" in vuln_lower or "access" in vuln_lower:
        mappings.extend(["II.C.7", "II.C.15", "IT-2"])  # User Security Controls, Logical Security + legacy

    # Defense-in-depth/control implementation (verified sections II.C.3, II.C.4)
    if "csp" in vuln_lower or "security policy" in vuln_lower or "defense" in vuln_lower or "layered" in vuln_lower:
        mappings.extend(["II.C.3", "II.C.4"])  # Control Types, Control Implementation

    # Network security (verified section II.C.9)
    if "network" in vuln_lower or "wireless" in vuln_lower:
        mappings.extend(["II.C.9", "IT-3"])  # Network Controls + legacy

    # Patch management for library vulnerabilities (verified section II.C.10(d))
    if "library" in vuln_lower or "cve" in vuln_lower or "patch" in vuln_lower:
        mappings.extend(["II.C.10(d)", "IT-5"])  # Patch Management + legacy

    # Incident response for high/critical (verified section III.D)
    if severity in ["HIGH", "CRITICAL"]:
        mappings.extend(["III.D", "IT-7"])  # Incident Response + legacy

    return list(set(mappings))


def map_vulnerability_to_pci_dss(vuln_type: str) -> List[str]:
    """Map vulnerability to PCI DSS requirements"""
    mappings = []
    vuln_lower = vuln_type.lower()

    # Always include secure development
    mappings.append("Req 6")

    # Cryptographic failures
    if "crypto" in vuln_lower or "weak" in vuln_lower:
        mappings.extend(["Req 3", "Req 4"])

    # Access control
    if "path" in vuln_lower or "traversal" in vuln_lower:
        mappings.extend(["Req 7", "Req 8"])

    # Injection attacks
    if "injection" in vuln_lower or "xss" in vuln_lower:
        mappings.extend(["Req 6", "Req 11"])

    # Logging
    if "log" in vuln_lower:
        mappings.append("Req 10")

    # Network security
    mappings.append("Req 1")

    return list(set(mappings))


def map_vulnerability_to_soc2(vuln_type: str) -> List[str]:
    """Map vulnerability to SOC 2 controls"""
    mappings = []
    vuln_lower = vuln_type.lower()

    # Always include system security
    mappings.append("CC7.1")

    # Cryptographic failures
    if "crypto" in vuln_lower or "weak" in vuln_lower:
        mappings.extend(["CC7.2", "CC7.4"])

    # Access control
    if "path" in vuln_lower or "traversal" in vuln_lower:
        mappings.append("CC6.1")

    # System operations
    if "injection" in vuln_lower:
        mappings.append("CC6.2")

    # Change management
    mappings.append("CC6.3")

    return list(set(mappings))


def map_vulnerability_to_nist_ai_rmf(vuln_type: str, technologies: List[str]) -> List[str]:
    """Map vulnerability to NIST AI RMF (if AI/ML technologies present)"""
    mappings = []

    # Check if AI/ML technologies are present
    # Be more specific - exclude false positives like "netty", "main", etc.
    ai_keywords = ["tensorflow", "pytorch", "scikit-learn", "scikit", "keras",
                   "neural network", "deep learning", "machine learning model",
                   "artificial intelligence", "ai model", "ml model", "opencv",
                   "numpy", "pandas", "jupyter", "huggingface", "transformers"]

    # Exclude false positives
    exclude_keywords = ["netty", "main", "spring", "java", "html", "j2ee", "mvc"]

    tech_string = " ".join(technologies).lower()

    # Check for AI keywords but exclude false positives
    has_ai = any(keyword in tech_string for keyword in ai_keywords)
    has_false_positive = any(exclude in tech_string for exclude in exclude_keywords)

    # Only return AI RMF mappings if we have actual AI keywords and no false positives
    # OR if we have explicit AI/ML indicators
    if not has_ai or (has_false_positive and not any(explicit_ai in tech_string for explicit_ai in ["tensorflow", "pytorch", "scikit", "keras", "neural network", "deep learning"])):
        return []  # Not applicable

    # Map to AI RMF
    vuln_lower = vuln_type.lower()

    # Always include inventory and measurement
    mappings.extend(["MAP-1", "MEASURE-1", "MEASURE-2"])

    # Security issues in AI systems
    if "injection" in vuln_lower or "xss" in vuln_lower:
        mappings.append("MANAGE-1")

    # Governance
    mappings.append("GOVERN-1")

    return mappings


def get_compliance_mapping(vuln_type: str, severity: str, technologies: List[str] = None) -> Dict[str, List[str]]:
    """
    Get comprehensive compliance mapping for a vulnerability

    Returns:
        Dictionary with framework names as keys and list of control IDs as values
    """
    if technologies is None:
        technologies = []

    return {
        "OWASP Top 10 2021": map_vulnerability_to_owasp(vuln_type),
        "NIST CSF 2.0": map_vulnerability_to_nist_csf(vuln_type, severity),
        "FFIEC": map_vulnerability_to_ffiec(vuln_type, severity),
        "PCI DSS": map_vulnerability_to_pci_dss(vuln_type),
        "SOC 2": map_vulnerability_to_soc2(vuln_type),
        "NIST AI RMF": map_vulnerability_to_nist_ai_rmf(vuln_type, technologies),
    }


def format_compliance_mapping(mapping: Dict[str, List[str]]) -> str:
    """Format compliance mapping for report display"""
    lines = []
    for framework, controls in mapping.items():
        if controls:  # Only show if applicable
            controls_str = ", ".join(controls)
            lines.append(f"- **{framework}:** {controls_str}")
    return "\n".join(lines) if lines else "No compliance mappings available"


def get_compliance_status_summary(vulnerabilities: List[Dict], libraries: List[Dict]) -> Dict[str, Dict]:
    """
    Generate compliance status summary across all frameworks

    Returns:
        Dictionary with framework names and compliance status
    """
    frameworks = {
        "FFIEC": {"compliant": True, "gaps": [], "evidence": []},
        "NIST CSF 2.0": {"compliant": True, "gaps": [], "evidence": []},
        "OWASP Top 10 2021": {"compliant": True, "gaps": [], "evidence": []},
        "PCI DSS": {"compliant": True, "gaps": [], "evidence": []},
        "SOC 2": {"compliant": True, "gaps": [], "evidence": []},
    }

    # Analyze vulnerabilities
    for vuln in vulnerabilities:
        vuln_type = vuln.get("rule_name", vuln.get("vulnerability_type", ""))
        severity = vuln.get("severity", "UNKNOWN")
        tech = vuln.get("technologies", [])

        mapping = get_compliance_mapping(vuln_type, severity, tech)

        for framework, controls in mapping.items():
            if framework in frameworks and controls:
                # Add gap for each control
                # For OWASP, controls are already category names like "A02:2021-Cryptographic Failures"
                # For others, they're control IDs
                for control in controls:
                    if control not in frameworks[framework]["gaps"]:
                        frameworks[framework]["gaps"].append(control)
                        frameworks[framework]["compliant"] = False

    # Analyze library vulnerabilities
    for lib in libraries:
        if lib.get("totalVulnerabilities", 0) > 0:
            # Library vulnerabilities affect patch management
            for framework in ["FFIEC", "NIST CSF 2.0", "PCI DSS", "SOC 2"]:
                if framework in frameworks:
                    frameworks[framework]["compliant"] = False
                    if "IT-5" not in frameworks[framework].get("gaps", []):
                        frameworks[framework]["gaps"].append("IT-5")

    return frameworks
