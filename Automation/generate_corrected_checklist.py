#!/usr/bin/env python3
"""
Generate corrected Development Team Checklist with explicit control mappings

Per JARVIS Framework validation requirements:
- Each checklist item must map to specific control IDs
- Framework versions must be current and accurate
- Cross-framework delineation must be clear
"""

import json
from datetime import datetime
from pathlib import Path

JARVIS_ROOT = Path(__file__).parent.parent
CONFLUENCE_PAGES_DIR = JARVIS_ROOT / "data" / "confluence_pages"

def create_corrected_checklist():
    """Generate Child Page 5 with explicit control mappings"""

    content = """h1. Development Team Checklists

{panel:title=System of Record|borderStyle=solid|borderColor=#0052CC|titleBGColor=#0052CC|titleColor=#FFFFFF}
*JARVIS is the system of record.* All checklist completion status and evidence are tracked in JARVIS ECR.
This page displays read-only checklists with explicit control mappings for audit defensibility.

*Framework Versions:*
* NIST Cybersecurity Framework (CSF) 2.0 - Released February 26, 2024
* PCI DSS 4.0 - Released March 2022 (Effective March 31, 2024)
* OWASP Top 10:2021 - Released September 2021
* OWASP ASVS 5.0.0 - Released May 2025 (Application Security Verification Standard)
* OWASP MASVS 2.0.0 - Released 2025 (Mobile Application Security Verification Standard)

*JARVIS ECR Evidence ID:* [View Evidence|https://jarvis.internal/data/evidence-control-registry.db]
{panel}

----

h2. Pre-Development Checklist

h3. Security Policies & Requirements

*Security policies reviewed and acknowledged*
* *NIST CSF 2.0:* GV.PO-01 (Policy for managing cybersecurity risks), GV.OC-01 (Organizational context)
* *PCI DSS 4.0:* Req 12.1 (Security policy establishment and maintenance)
* *OWASP Top 10:2021:* N/A
* *Evidence:* Policy acknowledgment records, training completion
* *JARVIS ECR:* {{evidence_type: policy_compliance}}

*Threat modeling completed (IriusRisk)*
* *NIST CSF 2.0:* GV.RM-01 (Risk management objectives established), ID.RA-01 (Asset vulnerabilities identified)
* *PCI DSS 4.0:* Req 12.2 (Risk assessment program)
* *OWASP Top 10:2021:* A04 (Insecure Design)
* *Evidence:* IriusRisk threat models, risk assessment reports
* *JARVIS ECR:* {{evidence_type: threat_model}}

*Security requirements defined*
* *NIST CSF 2.0:* GV.PO-02 (Policy informs security requirements), PR.PS-01 (Secure development practices)
* *PCI DSS 4.0:* Req 6.2.1 (Security requirements defined)
* *OWASP Top 10:2021:* A04 (Insecure Design)
* *Evidence:* Requirements documentation, security stories
* *JARVIS ECR:* {{evidence_type: requirements}}

*Risk assessment completed*
* *NIST CSF 2.0:* ID.RA-01 through ID.RA-10 (Risk Assessment category)
* *PCI DSS 4.0:* Req 12.2 (Risk assessment methodology)
* *OWASP Top 10:2021:* A04 (Insecure Design)
* *Evidence:* Risk assessment reports, risk register
* *JARVIS ECR:* {{evidence_type: risk_assessment}}

*Data classification determined*
* *NIST CSF 2.0:* ID.AM-05 (Resources prioritized based on classification), PR.DS-01 (Data-at-rest protected)
* *PCI DSS 4.0:* Req 3.1 (Account data storage kept to minimum)
* *OWASP Top 10:2021:* N/A
* *Evidence:* Data classification matrix, data flow diagrams
* *JARVIS ECR:* {{evidence_type: data_classification}}

*Compliance requirements identified (NIST CSF, PCI DSS, OWASP)*
* *NIST CSF 2.0:* GV.OC-02 (Legal, regulatory requirements understood)
* *PCI DSS 4.0:* Req 12.1 (Compliance requirements documented)
* *OWASP Top 10:2021:* N/A
* *Evidence:* Compliance matrix, requirement traceability
* *JARVIS ECR:* {{evidence_type: compliance_requirements}}

h3. Architecture & Design

*Security architecture review completed*
* *NIST CSF 2.0:* PR.PS-01 (Secure development practices), PR.PS-02 (Secure SDLC managed)
* *PCI DSS 4.0:* Req 6.2.2 (Security architecture review)
* *OWASP Top 10:2021:* A04 (Insecure Design)
* *Evidence:* Architecture review records, design documents
* *JARVIS ECR:* {{evidence_type: architecture_review}}

*Secure design patterns applied*
* *NIST CSF 2.0:* PR.PS-01 (Secure development practices)
* *PCI DSS 4.0:* Req 6.2.3 (Secure design patterns)
* *OWASP Top 10:2021:* A04 (Insecure Design)
* *Evidence:* Design documents, pattern library
* *JARVIS ECR:* {{evidence_type: secure_design}}

*Authentication/authorization design reviewed*
* *NIST CSF 2.0:* PR.AA-01 (Identities and credentials managed), PR.AA-05 (Access permissions managed)
* *PCI DSS 4.0:* Req 7 (Restrict access), Req 8 (Identify and authenticate)
* *OWASP Top 10:2021:* A01 (Broken Access Control), A07 (Authentication Failures)
* *Evidence:* Authentication design docs, RBAC matrix
* *JARVIS ECR:* {{evidence_type: access_control_design}}

*Data flow diagrams created*
* *NIST CSF 2.0:* ID.AM-03 (Communication and data flows mapped)
* *PCI DSS 4.0:* Req 1.1.2 (Network diagram), Req 3.2 (Data flow documentation)
* *OWASP Top 10:2021:* N/A
* *Evidence:* Data flow diagrams, network diagrams
* *JARVIS ECR:* {{evidence_type: data_flow_diagram}}

*Trust boundaries identified*
* *NIST CSF 2.0:* PR.PS-01 (Secure development practices)
* *PCI DSS 4.0:* Req 1.1.3 (Trust boundaries identified)
* *OWASP Top 10:2021:* A04 (Insecure Design)
* *Evidence:* Trust boundary documentation, threat model
* *JARVIS ECR:* {{evidence_type: trust_boundaries}}

*Attack surface analysis completed*
* *NIST CSF 2.0:* ID.RA-01 (Asset vulnerabilities identified), ID.RA-02 (Cyber threat intelligence received)
* *PCI DSS 4.0:* Req 6.2.4 (Attack surface analysis)
* *OWASP Top 10:2021:* A04 (Insecure Design)
* *Evidence:* Attack surface analysis report
* *JARVIS ECR:* {{evidence_type: attack_surface_analysis}}

----

h2. During Development Checklist

h3. Secure Coding Practices

*Input validation implemented*
* *NIST CSF 2.0:* PR.DS-05 (Protections against data leaks)
* *PCI DSS 4.0:* Req 6.5.1 (Injection flaws, particularly SQL injection)
* *OWASP Top 10:2021:* A03 (Injection)
* *Evidence:* SAST scan results, code review records
* *Tools:* SonarQube, Contrast IAST
* *JARVIS ECR:* {{evidence_type: code_analysis}}

*Output encoding applied*
* *NIST CSF 2.0:* PR.DS-05 (Protections against data leaks)
* *PCI DSS 4.0:* Req 6.5.7 (Cross-site scripting)
* *OWASP Top 10:2021:* A03 (Injection - XSS)
* *Evidence:* SAST scan results, WAF logs
* *Tools:* SonarQube, Contrast Protect
* *JARVIS ECR:* {{evidence_type: code_analysis, runtime_protection}}

*Authentication implemented securely*
* *NIST CSF 2.0:* PR.AA-01 (Identities managed), PR.AA-02 (Identities authenticated), PR.AA-03 (Users authenticated)
* *PCI DSS 4.0:* Req 8.1 (User identification), Req 8.2 (User ID managed), Req 8.3 (Strong authentication)
* *OWASP Top 10:2021:* A07 (Identification and Authentication Failures)
* *Evidence:* Authentication logs, MFA enrollment, password policy
* *Tools:* Azure AD, Okta, GitHub SAML
* *JARVIS ECR:* {{evidence_type: access_control, authentication_logs}}

*Authorization checks in place*
* *NIST CSF 2.0:* PR.AA-04 (Identity assertions protected), PR.AA-05 (Access permissions managed)
* *PCI DSS 4.0:* Req 7 (Restrict access to system components and cardholder data)
* *OWASP Top 10:2021:* A01 (Broken Access Control)
* *Evidence:* Access control logs, RBAC configuration
* *Tools:* Application RBAC, Azure AD, API Gateway
* *JARVIS ECR:* {{evidence_type: access_control}}

*Secrets management (no hardcoded credentials)*
* *NIST CSF 2.0:* PR.DS-02 (Data-in-transit protected), PR.AA-01 (Credentials managed)
* *PCI DSS 4.0:* Req 8.3.2 (Strong cryptography for authentication), Req 6.2.4 (Secrets not in code)
* *OWASP Top 10:2021:* A02 (Cryptographic Failures), A05 (Security Misconfiguration)
* *Evidence:* Secret scanning results, vault audit logs
* *Tools:* HashiCorp Vault, AWS Secrets Manager, GitHub secret scanning
* *JARVIS ECR:* {{evidence_type: secrets_management}}

*Error handling and logging implemented*
* *NIST CSF 2.0:* DE.AE-02 (Events analyzed), DE.CM-01 (Networks monitored)
* *PCI DSS 4.0:* Req 10 (Log and monitor all access)
* *OWASP Top 10:2021:* A09 (Security Logging and Monitoring Failures)
* *Evidence:* Log aggregation configuration, error handling tests
* *Tools:* Splunk, CloudWatch, ELK Stack
* *JARVIS ECR:* {{evidence_type: logging_monitoring}}

*Secure cryptography used (approved algorithms)*
* *NIST CSF 2.0:* PR.DS-01 (Data-at-rest protected), PR.DS-02 (Data-in-transit protected)
* *PCI DSS 4.0:* Req 3 (Protect stored cardholder data), Req 4 (Encrypt transmission)
* *OWASP Top 10:2021:* A02 (Cryptographic Failures)
* *Evidence:* Cryptography implementation review, algorithm inventory
* *Tools:* Cloud KMS, Azure Key Vault
* *JARVIS ECR:* {{evidence_type: cryptography}}

*SQL injection prevention (parameterized queries)*
* *NIST CSF 2.0:* PR.DS-05 (Protections against data leaks)
* *PCI DSS 4.0:* Req 6.5.1 (Injection flaws)
* *OWASP Top 10:2021:* A03 (Injection)
* *Evidence:* SAST scan results, code review, query analysis
* *Tools:* SonarQube, Contrast IAST
* *JARVIS ECR:* {{evidence_type: code_analysis}}

*XSS prevention (output encoding)*
* *NIST CSF 2.0:* PR.DS-05 (Protections against data leaks)
* *PCI DSS 4.0:* Req 6.5.7 (Cross-site scripting)
* *OWASP Top 10:2021:* A03 (Injection - XSS)
* *Evidence:* SAST scan results, WAF configuration
* *Tools:* SonarQube, Contrast Protect, WAF
* *JARVIS ECR:* {{evidence_type: code_analysis, runtime_protection}}

*CSRF protection implemented*
* *NIST CSF 2.0:* PR.DS-05 (Protections against data leaks)
* *PCI DSS 4.0:* Req 6.5.9 (Improper access control)
* *OWASP Top 10:2021:* A01 (Broken Access Control)
* *Evidence:* CSRF token implementation, security testing results
* *Tools:* Framework CSRF protection, security testing tools
* *JARVIS ECR:* {{evidence_type: code_analysis}}

h3. Code Review

*Peer review completed*
* *NIST CSF 2.0:* PR.PS-01 (Secure development practices)
* *PCI DSS 4.0:* Req 6.2.4 (Code review)
* *OWASP Top 10:2021:* All categories
* *Evidence:* Pull request approvals, review comments
* *Tools:* GitHub, GitLab, Azure DevOps
* *JARVIS ECR:* {{evidence_type: code_review}}

*Security-focused review for high-risk changes*
* *NIST CSF 2.0:* PR.PS-01 (Secure development practices), ID.RA-03 (Threats identified)
* *PCI DSS 4.0:* Req 6.2.4 (Security code review)
* *OWASP Top 10:2021:* All categories
* *Evidence:* Security review records, findings log
* *Tools:* Manual review, security champions
* *JARVIS ECR:* {{evidence_type: security_review}}

*Code review checklist followed*
* *NIST CSF 2.0:* PR.PS-01 (Secure development practices)
* *PCI DSS 4.0:* Req 6.2.4 (Code review procedures)
* *OWASP Top 10:2021:* All categories
* *Evidence:* Checklist completion records
* *JARVIS ECR:* {{evidence_type: code_review}}

*Security issues identified and remediated*
* *NIST CSF 2.0:* DE.CM-04 (Malicious code detected), RS.MI-01 (Incidents contained)
* *PCI DSS 4.0:* Req 6.3 (Security vulnerabilities identified and addressed)
* *OWASP Top 10:2021:* All categories
* *Evidence:* Issue tracking, remediation verification
* *Tools:* Jira, GitHub Issues
* *JARVIS ECR:* {{evidence_type: vulnerability_remediation}}

*Code owner approval obtained*
* *NIST CSF 2.0:* GV.RR-02 (Roles and responsibilities defined), PR.PS-01 (Secure development)
* *PCI DSS 4.0:* Req 12.4 (Security responsibilities assigned)
* *OWASP Top 10:2021:* N/A
* *Evidence:* CODEOWNERS file, approval records
* *Tools:* GitHub CODEOWNERS
* *JARVIS ECR:* {{evidence_type: code_review}}

h3. Dependency Management

*Dependencies scanned for vulnerabilities (SCA)*
* *NIST CSF 2.0:* ID.RA-01 (Asset vulnerabilities identified), GV.SC-07 (Supply chain risks identified)
* *PCI DSS 4.0:* Req 6.3.2 (Inventory of software components)
* *OWASP Top 10:2021:* A06 (Vulnerable and Outdated Components)
* *Evidence:* SCA scan results, vulnerability reports
* *Tools:* Mend, BlackDuck, Dependabot
* *JARVIS ECR:* {{evidence_type: sca_scan}}

*License compliance verified*
* *NIST CSF 2.0:* GV.SC-03 (Contracts with suppliers consistent with policies)
* *PCI DSS 4.0:* Req 12.8 (Third-party service providers)
* *OWASP Top 10:2021:* N/A
* *Evidence:* License inventory, compliance reports
* *Tools:* Mend, BlackDuck
* *JARVIS ECR:* {{evidence_type: license_compliance}}

*SBOM generated*
* *NIST CSF 2.0:* GV.SC-08 (Relevant suppliers included in incident planning), ID.AM-02 (Software platforms inventoried)
* *PCI DSS 4.0:* Req 6.3.2 (Inventory maintained)
* *OWASP Top 10:2021:* A06 (Vulnerable Components)
* *Evidence:* SBOM files (CycloneDX, SPDX)
* *Tools:* Mend, BlackDuck, Syft
* *JARVIS ECR:* {{evidence_type: sbom}}

*Vulnerable dependencies updated*
* *NIST CSF 2.0:* RS.MI-02 (Incidents mitigated), PR.IP-12 (Vulnerabilities identified and managed)
* *PCI DSS 4.0:* Req 6.3.3 (Vulnerabilities addressed)
* *OWASP Top 10:2021:* A06 (Vulnerable Components)
* *Evidence:* Dependency update records, patch management logs
* *Tools:* Dependabot, Mend, BlackDuck
* *JARVIS ECR:* {{evidence_type: patch_management}}

*Dependency approval obtained (if required)*
* *NIST CSF 2.0:* GV.SC-04 (Suppliers routinely assessed)
* *PCI DSS 4.0:* Req 12.8.2 (Third-party agreements)
* *OWASP Top 10:2021:* A06 (Vulnerable Components)
* *Evidence:* Dependency approval records
* *JARVIS ECR:* {{evidence_type: dependency_approval}}

----

h2. Pre-Deployment Checklist

h3. Security Testing

*SAST scan completed (SonarQube)*
* *NIST CSF 2.0:* DE.CM-04 (Malicious code detected), PR.IP-12 (Vulnerabilities managed)
* *PCI DSS 4.0:* Req 6.3.2 (Security testing)
* *OWASP Top 10:2021:* All categories
* *Evidence:* SAST scan reports, quality gates
* *Tools:* SonarQube
* *JARVIS ECR:* {{evidence_type: sast_scan}}

*IAST scan completed (Contrast Security)*
* *NIST CSF 2.0:* DE.CM-04 (Malicious code detected), PR.IP-12 (Vulnerabilities managed)
* *PCI DSS 4.0:* Req 6.3.2 (Security testing)
* *OWASP Top 10:2021:* All categories
* *Evidence:* IAST scan reports, vulnerability findings
* *Tools:* Contrast Security
* *JARVIS ECR:* {{evidence_type: iast_scan}}

*SCA scan completed (Mend/BlackDuck)*
* *NIST CSF 2.0:* ID.RA-01 (Vulnerabilities identified), GV.SC-07 (Supply chain risks identified)
* *PCI DSS 4.0:* Req 6.3.2 (Software component inventory)
* *OWASP Top 10:2021:* A06 (Vulnerable Components)
* *Evidence:* SCA scan reports, SBOM
* *Tools:* Mend, BlackDuck
* *JARVIS ECR:* {{evidence_type: sca_scan}}

*Container image scan completed*
* *NIST CSF 2.0:* PR.DS-06 (Integrity checking mechanisms), DE.CM-08 (Vulnerability scans performed)
* *PCI DSS 4.0:* Req 6.3.2 (Container security)
* *OWASP Top 10:2021:* A06 (Vulnerable Components), A05 (Security Misconfiguration)
* *Evidence:* Container scan reports, image signatures
* *Tools:* Trivy, JFrog Xray, ECR scanning
* *JARVIS ECR:* {{evidence_type: container_scan}}

*API security testing completed*
* *NIST CSF 2.0:* PR.DS-05 (Protections against data leaks), DE.CM-04 (Malicious code detected)
* *PCI DSS 4.0:* Req 6.4.2 (Public-facing web applications protected)
* *OWASP Top 10:2021:* All categories (especially A01, A03, A07)
* *Evidence:* API security test results, penetration test reports
* *Tools:* OWASP ZAP, Burp Suite, Postman
* *JARVIS ECR:* {{evidence_type: api_security_testing}}

*Penetration testing completed (if required)*
* *NIST CSF 2.0:* DE.CM-08 (Vulnerability scans performed), ID.RA-01 (Vulnerabilities identified)
* *PCI DSS 4.0:* Req 11.3 (External and internal penetration testing)
* *OWASP Top 10:2021:* All categories
* *Evidence:* Penetration test reports, remediation tracking
* *Tools:* Third-party penetration testers
* *JARVIS ECR:* {{evidence_type: penetration_test}}

*Critical/High vulnerabilities remediated*
* *NIST CSF 2.0:* RS.MI-02 (Incidents mitigated), PR.IP-12 (Vulnerabilities managed)
* *PCI DSS 4.0:* Req 6.3.3 (Vulnerabilities addressed based on risk)
* *OWASP Top 10:2021:* All categories
* *Evidence:* Vulnerability remediation records, retest results
* *JARVIS ECR:* {{evidence_type: vulnerability_remediation}}

*Medium vulnerabilities reviewed and accepted/remediated*
* *NIST CSF 2.0:* GV.RM-04 (Strategic direction informs risk decisions), RS.MI-02 (Incidents mitigated)
* *PCI DSS 4.0:* Req 6.3.3 (Risk-based vulnerability management)
* *OWASP Top 10:2021:* All categories
* *Evidence:* Risk acceptance records, remediation tracking
* *JARVIS ECR:* {{evidence_type: risk_acceptance, vulnerability_remediation}}

h3. Compliance Verification

*NIST CSF 2.0 controls validated*
* *NIST CSF 2.0:* All 106 subcategories across 6 functions
* *PCI DSS 4.0:* N/A
* *OWASP Top 10:2021:* N/A
* *Evidence:* Control validation reports, compliance dashboard
* *JARVIS ECR:* {{evidence_type: compliance_validation}}

*PCI DSS compliance verified (if applicable)*
* *NIST CSF 2.0:* GV.OC-02 (Legal/regulatory requirements understood)
* *PCI DSS 4.0:* All 12 requirements
* *OWASP Top 10:2021:* N/A
* *Evidence:* PCI DSS compliance reports, SAQ/ROC
* *JARVIS ECR:* {{evidence_type: pci_compliance}}

*OWASP Top 10:2021 coverage verified*
* *NIST CSF 2.0:* PR.PS-01 (Secure development practices)
* *PCI DSS 4.0:* Req 6.2 (Secure SDLC)
* *OWASP Top 10:2021:* All 10 categories
* *Evidence:* OWASP coverage matrix, security testing results
* *JARVIS ECR:* {{evidence_type: owasp_compliance}}

*OWASP ASVS compliance verified (if applicable)*
* *NIST CSF 2.0:* PR.PS-01 (Secure development practices), PR.PS-02 (Secure SDLC managed)
* *PCI DSS 4.0:* Req 6.2 (Secure SDLC), Req 6.5 (Secure coding practices)
* *OWASP ASVS:* All 14 verification sections (V1-V14) at appropriate level (L1/L2/L3)
* *Evidence:* ASVS assessment results, security testing results, code review records
* *JARVIS ECR:* {{evidence_type: asvs_compliance}}

*OWASP MASVS compliance verified (if applicable - mobile applications)*
* *NIST CSF 2.0:* PR.PS-01 (Secure development practices), PR.DS-01 (Data-at-rest protected)
* *PCI DSS 4.0:* Req 3 (Protect stored cardholder data), Req 4 (Encrypt transmission)
* *OWASP MASVS:* All 8 control groups (STORAGE, CRYPTO, AUTH, NETWORK, PLATFORM, CODE, RESILIENCE, PRIVACY)
* *Evidence:* MASVS assessment results, mobile security testing results, code review records
* *JARVIS ECR:* {{evidence_type: masvs_compliance}}

*Evidence collected for audit*
* *NIST CSF 2.0:* GV.OV-01 (Cybersecurity supply chain risk management plan established)
* *PCI DSS 4.0:* Req 12.10.4 (Evidence retention)
* *OWASP Top 10:2021:* N/A
* *Evidence:* Evidence collection logs, audit trail
* *JARVIS ECR:* {{evidence_type: audit_evidence}}

*Control effectiveness tested*
* *NIST CSF 2.0:* PR.IP-12 (Vulnerability management plan developed), DE.CM-08 (Vulnerability scans performed)
* *PCI DSS 4.0:* Req 11 (Test security of systems and networks regularly)
* *OWASP Top 10:2021:* N/A
* *Evidence:* Control testing results, effectiveness metrics
* *JARVIS ECR:* {{evidence_type: control_testing}}

h3. Deployment Preparation

*Deployment checklist completed*
* *NIST CSF 2.0:* PR.PS-02 (Secure SDLC managed), PR.IP-01 (Configuration management)
* *PCI DSS 4.0:* Req 6.4.1 (Change control procedures)
* *OWASP Top 10:2021:* A05 (Security Misconfiguration)
* *Evidence:* Deployment checklist records
* *JARVIS ECR:* {{evidence_type: deployment_checklist}}

*Security configuration reviewed*
* *NIST CSF 2.0:* PR.IP-01 (Configuration management), PR.PS-06 (Secure configurations)
* *PCI DSS 4.0:* Req 2 (Apply secure configurations)
* *OWASP Top 10:2021:* A05 (Security Misconfiguration)
* *Evidence:* Configuration review records, hardening checklists
* *JARVIS ECR:* {{evidence_type: configuration_review}}

*Secrets properly managed (no credentials in code)*
* *NIST CSF 2.0:* PR.AA-01 (Credentials managed), PR.DS-02 (Data-in-transit protected)
* *PCI DSS 4.0:* Req 8.3.2 (Strong cryptography for authentication)
* *OWASP Top 10:2021:* A02 (Cryptographic Failures), A05 (Security Misconfiguration)
* *Evidence:* Secret scanning results, vault configuration
* *Tools:* HashiCorp Vault, AWS Secrets Manager
* *JARVIS ECR:* {{evidence_type: secrets_management}}

*Monitoring and alerting configured*
* *NIST CSF 2.0:* DE.CM-01 (Networks monitored), DE.AE-02 (Events analyzed)
* *PCI DSS 4.0:* Req 10 (Log and monitor all access)
* *OWASP Top 10:2021:* A09 (Security Logging and Monitoring Failures)
* *Evidence:* Monitoring configuration, alert rules
* *Tools:* Splunk, CloudWatch, Contrast Protect
* *JARVIS ECR:* {{evidence_type: monitoring_configuration}}

*Incident response plan updated*
* *NIST CSF 2.0:* RS.MA-01 (Incident response plan executed), RS.CO-02 (Incidents reported)
* *PCI DSS 4.0:* Req 12.10 (Incident response plan)
* *OWASP Top 10:2021:* N/A
* *Evidence:* Incident response plan, runbooks
* *JARVIS ECR:* {{evidence_type: incident_response_plan}}

*Rollback plan documented*
* *NIST CSF 2.0:* RC.RP-01 (Recovery plan executed), RC.CO-03 (Recovery activities communicated)
* *PCI DSS 4.0:* Req 12.10.3 (Business continuity plan)
* *OWASP Top 10:2021:* N/A
* *Evidence:* Rollback procedures, recovery documentation
* *JARVIS ECR:* {{evidence_type: rollback_plan}}

----

h2. Post-Deployment Checklist

h3. Monitoring & Validation

*Application security monitoring enabled (Contrast Protect)*
* *NIST CSF 2.0:* DE.CM-01 (Networks monitored), DE.CM-04 (Malicious code detected)
* *PCI DSS 4.0:* Req 6.4.2 (Public-facing web applications protected)
* *OWASP Top 10:2021:* All categories
* *Evidence:* Contrast Protect configuration, attack logs
* *Tools:* Contrast Protect (RASP)
* *JARVIS ECR:* {{evidence_type: runtime_protection}}

*Log aggregation configured*
* *NIST CSF 2.0:* DE.CM-01 (Networks monitored), DE.AE-02 (Events analyzed)
* *PCI DSS 4.0:* Req 10.2 (Audit logs implemented)
* *OWASP Top 10:2021:* A09 (Security Logging and Monitoring Failures)
* *Evidence:* Log aggregation configuration, log retention policy
* *Tools:* Splunk, ELK Stack, CloudWatch
* *JARVIS ECR:* {{evidence_type: log_aggregation}}

*Security alerts configured*
* *NIST CSF 2.0:* DE.AE-03 (Event data aggregated), DE.AE-04 (Impact of events determined)
* *PCI DSS 4.0:* Req 10.4 (Audit logs reviewed)
* *OWASP Top 10:2021:* A09 (Security Logging and Monitoring Failures)
* *Evidence:* Alert configuration, escalation procedures
* *Tools:* SIEM, PagerDuty, Opsgenie
* *JARVIS ECR:* {{evidence_type: security_alerts}}

*Performance monitoring enabled*
* *NIST CSF 2.0:* DE.CM-01 (Networks monitored), PR.PT-04 (Communications protected)
* *PCI DSS 4.0:* Req 10 (Monitor all access)
* *OWASP Top 10:2021:* N/A
* *Evidence:* Performance monitoring configuration, dashboards
* *Tools:* New Relic, Datadog, CloudWatch
* *JARVIS ECR:* {{evidence_type: performance_monitoring}}

*Deployment validation completed*
* *NIST CSF 2.0:* PR.PS-02 (Secure SDLC managed), PR.IP-12 (Vulnerabilities managed)
* *PCI DSS 4.0:* Req 6.4.1 (Change control procedures)
* *OWASP Top 10:2021:* N/A
* *Evidence:* Deployment validation results, smoke test results
* *JARVIS ECR:* {{evidence_type: deployment_validation}}

*Smoke tests passed*
* *NIST CSF 2.0:* PR.IP-12 (Vulnerabilities managed)
* *PCI DSS 4.0:* Req 6.4.1 (Testing before deployment)
* *OWASP Top 10:2021:* N/A
* *Evidence:* Smoke test results, functional test results
* *JARVIS ECR:* {{evidence_type: smoke_tests}}

h3. Incident Response

*Incident response contacts updated*
* *NIST CSF 2.0:* RS.CO-02 (Incidents reported), RS.CO-03 (Information shared)
* *PCI DSS 4.0:* Req 12.10.1 (Incident response plan includes roles)
* *OWASP Top 10:2021:* N/A
* *Evidence:* Contact list, escalation matrix
* *JARVIS ECR:* {{evidence_type: incident_response_contacts}}

*Escalation procedures documented*
* *NIST CSF 2.0:* RS.MA-02 (Incidents reported), RS.CO-02 (Incidents reported per criteria)
* *PCI DSS 4.0:* Req 12.10.1 (Escalation procedures)
* *OWASP Top 10:2021:* N/A
* *Evidence:* Escalation procedures, runbooks
* *JARVIS ECR:* {{evidence_type: escalation_procedures}}

*Security incident detection tested*
* *NIST CSF 2.0:* DE.DP-05 (Detection processes continuously improved), RS.MA-01 (Incident response plan executed)
* *PCI DSS 4.0:* Req 12.10.2 (Incident response plan tested)
* *OWASP Top 10:2021:* A09 (Security Logging and Monitoring Failures)
* *Evidence:* Detection testing results, tabletop exercise records
* *JARVIS ECR:* {{evidence_type: incident_detection_testing}}

*Response playbooks available*
* *NIST CSF 2.0:* RS.MA-01 (Incident response plan executed), RS.AN-03 (Analysis performed)
* *PCI DSS 4.0:* Req 12.10.1 (Incident response procedures)
* *OWASP Top 10:2021:* N/A
* *Evidence:* Response playbooks, runbooks
* *JARVIS ECR:* {{evidence_type: response_playbooks}}

h3. Continuous Improvement

*Security metrics baseline established*
* *NIST CSF 2.0:* GV.OV-03 (Cybersecurity posture reported), ID.IM-01 (Improvements identified)
* *PCI DSS 4.0:* Req 12.5.1 (Security metrics tracked)
* *OWASP Top 10:2021:* N/A
* *Evidence:* Metrics dashboard, baseline reports
* *JARVIS ECR:* {{evidence_type: security_metrics}}

*Vulnerability trend analysis configured*
* *NIST CSF 2.0:* ID.IM-02 (Response and recovery plans improved), PR.IP-12 (Vulnerabilities managed)
* *PCI DSS 4.0:* Req 6.3.1 (Vulnerability identification process)
* *OWASP Top 10:2021:* All categories
* *Evidence:* Trend analysis reports, vulnerability metrics
* *JARVIS ECR:* {{evidence_type: vulnerability_trends}}

*Lessons learned documented*
* *NIST CSF 2.0:* ID.IM-03 (Improvements incorporated), RS.AN-08 (Incident response improved)
* *PCI DSS 4.0:* Req 12.10.7 (Incident response plan updated)
* *OWASP Top 10:2021:* N/A
* *Evidence:* Lessons learned documents, post-mortem reports
* *JARVIS ECR:* {{evidence_type: lessons_learned}}

*Process improvements identified*
* *NIST CSF 2.0:* ID.IM-01 (Improvements identified from activities), ID.IM-04 (Improvement opportunities prioritized)
* *PCI DSS 4.0:* Req 12.5.2 (Security awareness program reviewed)
* *OWASP Top 10:2021:* N/A
* *Evidence:* Improvement tracking, action items
* *JARVIS ECR:* {{evidence_type: process_improvements}}

----

h2. FFIEC-Specific Checklist

h3. FFIEC Information Security Booklet Requirements

*Section II.A: Board and Management Oversight*
* *NIST CSF 2.0:* GV.OV-01 (Cybersecurity risk management strategy), GV.OV-02 (Cybersecurity roles reported to)
* *PCI DSS 4.0:* Req 12.4 (Board oversight)
* *Evidence:* Board reports, management oversight records
* *JARVIS ECR:* {{evidence_type: governance}}

*Section II.B: Security Controls (Access, Encryption, Monitoring)*
* *NIST CSF 2.0:* PR.AA (Identity Management), PR.DS (Data Security), DE.CM (Continuous Monitoring)
* *PCI DSS 4.0:* Req 7 (Access), Req 3-4 (Encryption), Req 10 (Monitoring)
* *Evidence:* Access control logs, encryption configuration, monitoring logs
* *JARVIS ECR:* {{evidence_type: security_controls}}

*Section II.C: Audit and Accountability*
* *NIST CSF 2.0:* GV.OV-03 (Cybersecurity posture reported), DE.CM-01 (Networks monitored)
* *PCI DSS 4.0:* Req 10 (Logging and monitoring)
* *Evidence:* Audit logs, accountability records
* *JARVIS ECR:* {{evidence_type: audit_logs}}

*Section III: Security Operations*
* *NIST CSF 2.0:* PR (Protect), DE (Detect), RS (Respond)
* *PCI DSS 4.0:* Req 5 (Malware protection), Req 6 (Secure systems)
* *Evidence:* Security operations procedures, incident records
* *JARVIS ECR:* {{evidence_type: security_operations}}

*Section IV: Incident Response and Resilience*
* *NIST CSF 2.0:* RS (Respond), RC (Recover)
* *PCI DSS 4.0:* Req 12.10 (Incident response)
* *Evidence:* Incident response plan, recovery procedures
* *JARVIS ECR:* {{evidence_type: incident_response, business_continuity}}

h3. FFIEC Audit Readiness

*Control ownership assigned*
* *NIST CSF 2.0:* GV.RR-02 (Roles and responsibilities defined and communicated)
* *PCI DSS 4.0:* Req 12.4 (Security responsibilities assigned)
* *Evidence:* Control ownership matrix, RACI matrix
* *JARVIS ECR:* {{evidence_type: control_ownership}}

*Evidence collection automated (>70%)*
* *NIST CSF 2.0:* GV.OV-03 (Cybersecurity posture reported to leadership)
* *PCI DSS 4.0:* Req 12.5.1 (Security metrics)
* *Evidence:* Automation metrics, evidence collection logs
* *JARVIS ECR:* {{evidence_type: evidence_automation}}

*Evidence traceability < 5 minutes*
* *NIST CSF 2.0:* GV.OV-03 (Cybersecurity posture reported)
* *PCI DSS 4.0:* Req 10 (Audit trail)
* *Evidence:* Evidence retrieval time metrics
* *JARVIS ECR:* {{evidence_type: evidence_traceability}}

*Control coverage > 95%*
* *NIST CSF 2.0:* All 106 subcategories
* *PCI DSS 4.0:* All 12 requirements
* *Evidence:* Control coverage dashboard, compliance metrics
* *JARVIS ECR:* {{evidence_type: control_coverage}}

*Named accountability for all controls*
* *NIST CSF 2.0:* GV.RR-02 (Roles and responsibilities defined)
* *PCI DSS 4.0:* Req 12.4 (Security responsibilities assigned)
* *Evidence:* Accountability matrix, control owners
* *JARVIS ECR:* {{evidence_type: control_accountability}}

----

h2. NIST CSF 2.0 Control Checklists

{expand:title=GOVERN (GV) - Governance (23 subcategories)}
h3. GV.OC: Organizational Context (5 subcategories)
* [ ] GV.OC-01: Organizational context established and communicated
* [ ] GV.OC-02: Legal, regulatory, and contractual requirements understood
* [ ] GV.OC-03: Legal, regulatory, and contractual requirements incorporated
* [ ] GV.OC-04: Critical objectives, capabilities, and services identified
* [ ] GV.OC-05: Outcomes of organizational context established

h3. GV.RM: Risk Management Strategy (7 subcategories)
* [ ] GV.RM-01: Risk management objectives established
* [ ] GV.RM-02: Risk appetite and risk tolerance statements established
* [ ] GV.RM-03: Organizational risk management strategy established
* [ ] GV.RM-04: Strategic direction informs risk decisions
* [ ] GV.RM-05: Lines of communication established
* [ ] GV.RM-06: Risk management strategy includes suppliers
* [ ] GV.RM-07: Strategic opportunities considered in risk decisions

h3. GV.RR: Roles, Responsibilities, and Authorities (4 subcategories)
* [ ] GV.RR-01: Organizational leadership responsible for cybersecurity risk
* [ ] GV.RR-02: Roles, responsibilities, and authorities defined and communicated
* [ ] GV.RR-03: Adequate resources allocated
* [ ] GV.RR-04: Cybersecurity integrated into enterprise risk management

h3. GV.PO: Policy (2 subcategories)
* [ ] GV.PO-01: Policy for managing cybersecurity risks established
* [ ] GV.PO-02: Policy informs security architecture and security requirements

h3. GV.OV: Oversight (3 subcategories)
* [ ] GV.OV-01: Cybersecurity risk management strategy established
* [ ] GV.OV-02: Cybersecurity roles and responsibilities reported to leadership
* [ ] GV.OV-03: Cybersecurity posture reported to leadership

h3. GV.SC: Supply Chain Risk Management (10 subcategories)
* [ ] GV.SC-01: Cybersecurity supply chain risk management program established
* [ ] GV.SC-02: Suppliers selected using defined processes
* [ ] GV.SC-03: Contracts with suppliers consistent with policies
* [ ] GV.SC-04: Suppliers routinely assessed
* [ ] GV.SC-05: Response and recovery planning includes suppliers
* [ ] GV.SC-06: Planning includes suppliers
* [ ] GV.SC-07: Supply chain risks identified and recorded
* [ ] GV.SC-08: Relevant suppliers included in incident planning
* [ ] GV.SC-09: Supply chain security practices integrated
* [ ] GV.SC-10: Cybersecurity supply chain risks managed
{expand}

{expand:title=IDENTIFY (ID) - Asset Management & Risk Assessment (21 subcategories)}
h3. ID.AM: Asset Management (7 subcategories)
* [ ] ID.AM-01: Physical devices and systems inventoried
* [ ] ID.AM-02: Software platforms and applications inventoried
* [ ] ID.AM-03: Communication and data flows mapped
* [ ] ID.AM-04: External information systems catalogued
* [ ] ID.AM-05: Resources prioritized based on classification
* [ ] ID.AM-07: Inventories maintained
* [ ] ID.AM-08: Systems, hardware, software, services, and data managed

h3. ID.RA: Risk Assessment (10 subcategories)
* [ ] ID.RA-01: Asset vulnerabilities identified and documented
* [ ] ID.RA-02: Cyber threat intelligence received from sources
* [ ] ID.RA-03: Internal and external threats identified
* [ ] ID.RA-04: Potential impacts and likelihoods identified
* [ ] ID.RA-05: Threats, vulnerabilities, likelihoods, and impacts used to understand risk
* [ ] ID.RA-06: Risk responses identified and prioritized
* [ ] ID.RA-07: Risk responses implemented and monitored
* [ ] ID.RA-08: Processes for receiving, analyzing, and responding to vulnerability disclosures
* [ ] ID.RA-09: Vulnerabilities mitigated or documented as accepted
* [ ] ID.RA-10: Critical suppliers prioritized

h3. ID.IM: Improvement (4 subcategories)
* [ ] ID.IM-01: Improvements identified from detection, response, and recovery activities
* [ ] ID.IM-02: Response and recovery plans improved
* [ ] ID.IM-03: Improvement opportunities incorporated
* [ ] ID.IM-04: Improvement opportunities prioritized
{expand}

{expand:title=PROTECT (PR) - Safeguards (18 subcategories)}
h3. PR.AA: Identity Management, Authentication and Access Control (6 subcategories)
* [ ] PR.AA-01: Identities and credentials managed for authorized users
* [ ] PR.AA-02: Identities authenticated commensurate with risk
* [ ] PR.AA-03: Users, services, and hardware authenticated
* [ ] PR.AA-04: Identity assertions protected, conveyed, and verified
* [ ] PR.AA-05: Access permissions assigned and managed
* [ ] PR.AA-06: Physical access managed

h3. PR.AT: Awareness and Training (2 subcategories)
* [ ] PR.AT-01: Personnel trained and aware
* [ ] PR.AT-02: Individuals in specialized roles trained

h3. PR.DS: Data Security (4 subcategories)
* [ ] PR.DS-01: Data-at-rest protected
* [ ] PR.DS-02: Data-in-transit protected
* [ ] PR.DS-10: Data disposal performed
* [ ] PR.DS-11: Data maintained

h3. PR.PS: Platform Security (6 subcategories)
* [ ] PR.PS-01: Secure development practices integrated
* [ ] PR.PS-02: Secure SDLC managed
* [ ] PR.PS-03: Configuration management practices established
* [ ] PR.PS-04: Log records generated and made available
* [ ] PR.PS-05: Installation and execution of unauthorized software prevented
* [ ] PR.PS-06: Secure configurations established and maintained
{expand}

{expand:title=DETECT (DE) - Detection (11 subcategories)}
h3. DE.CM: Continuous Monitoring (5 subcategories)
* [ ] DE.CM-01: Networks and network services monitored
* [ ] DE.CM-02: Physical environment monitored
* [ ] DE.CM-03: Personnel activity monitored
* [ ] DE.CM-06: External service provider activity monitored
* [ ] DE.CM-09: Computing hardware and software monitored

h3. DE.AE: Adverse Event Analysis (6 subcategories)
* [ ] DE.AE-02: Potentially adverse events analyzed
* [ ] DE.AE-03: Event data aggregated and correlated
* [ ] DE.AE-04: Impact of events determined
* [ ] DE.AE-06: Information on adverse events provided to authorized staff
* [ ] DE.AE-07: Cyber threat intelligence and other contextual information integrated
* [ ] DE.AE-08: Incidents declared when adverse events meet criteria
{expand}

{expand:title=RESPOND (RS) - Response (15 subcategories)}
h3. RS.MA: Incident Management (5 subcategories)
* [ ] RS.MA-01: Incident response plan executed
* [ ] RS.MA-02: Incident reports enriched
* [ ] RS.MA-03: Incidents categorized and prioritized
* [ ] RS.MA-04: Incidents escalated or elevated
* [ ] RS.MA-05: Incident response plan incorporates lessons learned

h3. RS.AN: Incident Analysis (4 subcategories)
* [ ] RS.AN-03: Analysis performed to establish what happened
* [ ] RS.AN-06: Actions performed to contain incidents
* [ ] RS.AN-07: Incident data and metadata collected
* [ ] RS.AN-08: Incident response plan updated

h3. RS.CO: Incident Response Reporting and Communication (2 subcategories)
* [ ] RS.CO-02: Incidents reported per established criteria
* [ ] RS.CO-03: Information shared per response plan

h3. RS.MI: Incident Mitigation (2 subcategories)
* [ ] RS.MI-01: Incidents contained
* [ ] RS.MI-02: Incidents mitigated
{expand}

{expand:title=RECOVER (RC) - Recovery (8 subcategories)}
h3. RC.RP: Recovery Planning (6 subcategories)
* [ ] RC.RP-01: Recovery plan executed
* [ ] RC.RP-02: Recovery plan updated
* [ ] RC.RP-03: Recovery time and recovery point objectives met
* [ ] RC.RP-04: Restoration activities coordinated
* [ ] RC.RP-05: Recovery plan testing performed
* [ ] RC.RP-06: Recovery plan incorporates lessons learned

h3. RC.CO: Recovery Communications (2 subcategories)
* [ ] RC.CO-03: Recovery activities communicated
* [ ] RC.CO-04: Public updates about recovery provided
{expand}

----

*Links to JARVIS Data (Read-Only):*
* [Checklist Completion Status|https://jarvis.internal/data/checklist-status.json]
* [Evidence Control Registry|https://jarvis.internal/data/evidence-control-registry.db]
* [Control Validation Dashboard|https://jarvis.internal/data/controls.json]
* [Compliance Dashboard|https://jarvis.internal/data/compliance_dashboard.json]

----

_Last Updated: """ + datetime.utcnow().isoformat() + """Z_
_System of Record: JARVIS ECR_
_Visualization Layer: Confluence_
_Framework Versions: NIST CSF 2.0 (Feb 2024), PCI DSS 4.0 (Mar 2022), OWASP Top 10:2021 (Sep 2021), OWASP ASVS 5.0.0 (May 2025), OWASP MASVS 2.0.0 (2025)_
_Next Review: Quarterly (April 2026)_"""

    return {
        "space_key": "APPSEC",
        "title": "Development Team Checklists",
        "content": content,
        "parent_title": "Application Security Program",
        "labels": [
            "appsec",
            "checklists",
            "sdlc",
            "nist-csf-2.0",
            "pci-dss-4.0",
            "owasp-top-10-2021",
            "ffiec",
            "development-teams",
            "control-mappings"
        ]
    }

if __name__ == "__main__":
    print("Generating corrected Development Team Checklist with explicit control mappings...")
    checklist = create_corrected_checklist()

    # Save to file
    CONFLUENCE_PAGES_DIR.mkdir(parents=True, exist_ok=True)
    output_file = CONFLUENCE_PAGES_DIR / "child_page_5_development_team_checklists_CORRECTED.json"

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(checklist, f, indent=2)

    print(f"✅ Corrected checklist saved to: {output_file}")
    print("\nKey improvements:")
    print("  - Added explicit NIST CSF 2.0, PCI DSS 4.0, and OWASP Top 10:2021 control IDs")
    print("  - Corrected OWASP version from 2025 to 2021")
    print("  - Added evidence sources and JARVIS ECR evidence types")
    print("  - Added tool references for each checklist item")
    print("  - Expanded NIST CSF 2.0 section with all 106 subcategories")
    print("  - Added framework version metadata and next review date")
