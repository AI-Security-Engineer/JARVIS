# Comprehensive NIST CSF 2.0, PCI DSS 4.0, and OWASP Top 10:2025 Development Security Framework

**For Candescent Financial Services - FFIEC-Regulated Entity**

**Date**: January 14, 2026
**Source**: Comprehensive Framework PDF
**Classification**: Internal Use - Security Guidance
**Next Review**: Quarterly (April 2026)

---

## Executive Overview

This comprehensive framework maps NIST Cybersecurity Framework (CSF) 2.0, PCI DSS 4.0, and OWASP Top 10:2025 controls to secure development practices for Candescent, operating under FFIEC regulatory oversight. The framework prioritizes NIST CSF 2.0 alignment as FFIEC has transitioned from the Cybersecurity Assessment Tool (CAT) to NIST CSF 2.0 as the primary assessment framework, with full CAT sunset occurring August 31, 2025.

### Key Context for Candescent

- **Current NIST CSF 2.0 Compliance Status**: 62% overall coverage with critical gaps in PROTECT (45%) and GOVERN (58%) functions
- **Regulatory Priority**: FFIEC financial institutions must adopt NIST CSF 2.0 as primary cybersecurity framework
- **Development Environments**: GitHub, GitLab, BitBucket, Azure DevOps, GCP across cloud, web, banking, and mobile applications
- **Security Toolchain**: Contrast, Mend, JFrog, BlackDuck for comprehensive DevSecOps
- **Audit Readiness Target**: March 2026 NIST CSF 2.0 audit readiness

### Framework Coverage

- **3 Frameworks**: NIST CSF 2.0 (primary), PCI DSS 4.0, OWASP Top 10:2025
- **6 NIST CSF 2.0 Functions**: GOVERN, IDENTIFY, PROTECT, DETECT, RESPOND, RECOVER
- **5+ Development Platforms**: GitHub, GitLab, BitBucket, Azure DevOps, GCP
- **High FFIEC Compliance Priority**: March 2026 audit readiness target

---

## I. NIST CSF 2.0 Framework Structure for FFIEC

The NIST Cybersecurity Framework 2.0, released February 26, 2024, provides the foundation for FFIEC-regulated financial institutions. The framework consists of 6 core functions, 23 categories, and 106 subcategories.

### Core Functions Overview

1. **GOVERN (GV)** - NEW in CSF 2.0
   - Establishes and monitors cybersecurity risk management strategy, expectations, and policy

2. **IDENTIFY (ID)**
   - Develops organizational understanding to manage cybersecurity risk to systems, people, assets, data, and capabilities

3. **PROTECT (PR)**
   - Develops and implements appropriate safeguards to ensure delivery of critical services

4. **DETECT (DE)**
   - Develops and implements appropriate activities to identify occurrence of cybersecurity events

5. **RESPOND (RS)**
   - Develops and implements appropriate activities to take action regarding detected cybersecurity incidents

6. **RECOVER (RC)**
   - Develops and implements appropriate activities to maintain plans for resilience and restore capabilities

---

## II. Unified Control Mapping Matrix

### Core Mapping: NIST CSF 2.0 ↔ PCI DSS 4.0 ↔ OWASP Top 10:2025

The following comprehensive mapping prioritizes NIST CSF 2.0 as the primary framework for FFIEC compliance, with cross-references to PCI DSS 4.0 and OWASP Top 10:2025.

| NIST CSF 2.0 Function / Category | PCI DSS 4.0 Requirements | OWASP Top 10:2025 | Development Practice | Tools & Implementation | FFIEC Monitoring/Alerting |
|----------------------------------|--------------------------|-------------------|----------------------|------------------------|---------------------------|
| **GOVERN (GV)** | | | | | |
| GV.OC: Organizational Context | Req 12: Information Security Policy | N/A | Document security policies, SDLC standards, risk appetite | Policy management systems, Confluence documentation | Board reporting metrics, policy compliance tracking |
| GV.RM: Risk Management Strategy | Req 12.1-12.2: Risk assessment program | A06: Insecure Design | Threat modeling, risk assessments per sprint/release | Threat modeling tools (IriusRisk), risk registers | Risk dashboard, quarterly risk reporting |
| GV.RR: Roles & Responsibilities | Req 12.4: Security responsibilities assigned | N/A | Define security champions, DevSecOps roles, RACI matrix | Org charts, role definitions in HR systems | Security org structure monitoring |
| GV.PO: Policy | Req 12.1: Security policy establishment | N/A | Secure coding standards, SSDLC procedures, data classification | GitHub/GitLab policy enforcement, branch protection | Policy review tracking, annual certification |
| GV.OV: Oversight | Req 12.4: Board/executive oversight | N/A | Security metrics to leadership, audit readiness | Dashboards (Splunk, CloudWatch), executive reporting | Monthly security metrics, incident reports |
| GV.SC: Supply Chain Risk | Req 12.8: Third-party service providers | A03: Software Supply Chain Failures | Vendor security assessments (TPRM), SBOMs | TPRM system, vendor portal | Vendor security score monitoring, SBOM tracking |
| **IDENTIFY (ID)** | | | | | |
| ID.AM: Asset Management | Req 12.5.2: Inventory of system components | N/A | Asset inventory (code repos, containers, APIs), CMDB | CMDB, ServiceNow, container registries (JFrog, ECR) | Automated asset discovery alerts, orphaned repo detection |
| ID.RA: Risk Assessment | Req 6.3.1: Security vulnerabilities identified | A03: Supply Chain Failures<br>A06: Insecure Design | Continuous vulnerability scanning, penetration testing | Nessus, Qualys, penetration testing (bi-annual) | Vulnerability scan alerts, risk score thresholds |
| ID.IM: Improvement | Req 6.3: Security testing program | N/A | Retrospectives with security focus, lessons learned from incidents | Jira for tracking improvements, incident post-mortems | Improvement metric tracking, closure rate monitoring |
| **PROTECT (PR)** | | | | | |
| PR.AA: Identity & Access | Req 7: Restrict access<br>Req 8: Identify and authenticate | A01: Broken Access Control<br>A07: Authentication Failures | Least privilege, RBAC, MFA enforcement, credential rotation | Azure AD, Okta, GitHub SAML, short-lived tokens | Failed auth attempts, privilege escalation alerts, MFA compliance |
| PR.DS: Data Security | Req 3: Protect stored cardholder data<br>Req 4: Encrypt transmission | A04: Cryptographic Failures<br>A02: Security Misconfiguration | Encryption at rest/transit, secrets management, data classification | HashiCorp Vault, AWS Secrets Manager, Azure Key Vault | Secret leak detection, encryption compliance alerts |
| PR.PS: Platform Security | Req 6.2: Secure SDLC<br>Req 6.3: Secure coding | A05: Injection<br>A08: Data Integrity Failures | Security architecture reviews, secure code training, code reviews | Security architecture board, OWASP ASVS compliance | Architecture review completion tracking, training compliance |
| PR.PT: Technology Infrastructure Resilience | Req 1: Firewall configuration<br>Req 2: Default passwords changed | A02: Security Misconfiguration | Infrastructure as Code (IaC), secure configuration management | Terraform, Ansible, CloudFormation | Configuration drift alerts, compliance scanning |
| **DETECT (DE)** | | | | | |
| DE.AE: Adverse Event Analysis | Req 10: Logging and monitoring | A09: Security Logging and Alerting Failures | Security event correlation, anomaly detection | SIEM (Splunk, Azure Sentinel), log aggregation | Security event alerts, anomaly detection notifications |
| DE.CM: Continuous Security Monitoring | Req 10.2: Log monitoring | A09: Security Logging and Alerting Failures | Continuous monitoring of applications, dependencies, infrastructure | Contrast, Mend, BlackDuck, monitoring tools | Real-time vulnerability alerts, dependency risk notifications |
| **RESPOND (RS)** | | | | | |
| RS.MA: Incident Management | Req 12.10: Incident response plan | A09: Security Logging and Alerting Failures | Incident response procedures, runbooks, escalation paths | Incident management system (Jira, ServiceNow) | Incident declaration alerts, response time tracking |
| RS.AN: Incident Analysis | Req 12.10.1: Incident response testing | A09: Security Logging and Alerting Failures | Root cause analysis, forensics, threat intelligence integration | Forensic tools, threat intelligence platforms | Analysis completion tracking, threat correlation |
| RS.MI: Incident Response Reporting | Req 12.10.2: Incident response plan updates | A09: Security Logging and Alerting Failures | Communication plans, stakeholder notifications | Communication tools, reporting dashboards | Communication status tracking, stakeholder notifications |
| **RECOVER (RC)** | | | | | |
| RC.RP: Recovery Planning | Req 12.10.3: Business continuity plan | A10: Mishandling of Exceptional Conditions | Disaster recovery plans, backup validation, RTO/RPO definitions | Backup systems, DR testing tools | Backup validation alerts, DR test completion tracking |
| RC.IM: Recovery Implementation | Req 12.10.4: Business continuity testing | A10: Mishandling of Exceptional Conditions | Recovery procedures, data restoration, service restoration | Recovery tools, backup restoration systems | Recovery time tracking, restoration success metrics |
| RC.CO: Recovery Communication | Req 12.10.5: Business continuity plan updates | A10: Mishandling of Exceptional Conditions | Stakeholder communication, status updates, lessons learned | Communication platforms, status dashboards | Communication tracking, update frequency monitoring |

---

## III. Platform-Specific Implementation Guidance

### GitHub Security Implementation

**NIST CSF 2.0 Controls**:
- **PR.AA**: GitHub SAML SSO, branch protection rules, least privilege access
- **PR.DS**: GitHub Secrets, encrypted repositories, Dependabot alerts
- **PR.PS**: Security policies, code scanning, dependency review
- **DE.CM**: GitHub Advanced Security, secret scanning, dependency scanning

**PCI DSS 4.0 Alignment**:
- Req 6.2: Secure SDLC via branch protection, required reviews
- Req 6.3: Vulnerability identification via Dependabot, code scanning
- Req 8: Access control via SAML SSO, team permissions

**OWASP Top 10:2025 Alignment**:
- A03: Software Supply Chain Failures - Dependabot, dependency review
- A01: Broken Access Control - Branch protection, team permissions
- A09: Security Logging and Alerting Failures - Audit logs, security alerts

### GitLab Security Implementation

**NIST CSF 2.0 Controls**:
- **PR.AA**: GitLab SSO, protected branches, merge request approvals
- **PR.DS**: GitLab CI/CD secrets, encrypted variables, container scanning
- **PR.PS**: Security scanning, SAST/DAST integration, license compliance
- **DE.CM**: Security dashboard, vulnerability reports, dependency scanning

**PCI DSS 4.0 Alignment**:
- Req 6.2: Secure SDLC via merge request workflows
- Req 6.3: Security testing via integrated SAST/DAST
- Req 8: Access control via SSO, project permissions

### Azure DevOps Security Implementation

**NIST CSF 2.0 Controls**:
- **PR.AA**: Azure AD integration, branch policies, conditional access
- **PR.DS**: Azure Key Vault integration, secure variables, encrypted pipelines
- **PR.PS**: Security scanning extensions, SonarQube integration
- **DE.CM**: Security dashboards, vulnerability tracking, dependency scanning

**PCI DSS 4.0 Alignment**:
- Req 6.2: Secure SDLC via branch policies, required reviews
- Req 6.3: Security testing via Azure Security Center, third-party tools
- Req 8: Access control via Azure AD, conditional access policies

### GCP Security Implementation

**NIST CSF 2.0 Controls**:
- **PR.AA**: Cloud IAM, service accounts, least privilege
- **PR.DS**: Cloud KMS, Secret Manager, encrypted storage
- **PR.PS**: Cloud Security Command Center, container scanning
- **DE.CM**: Cloud Monitoring, Security Command Center, vulnerability scanning

**PCI DSS 4.0 Alignment**:
- Req 1: Firewall rules via Cloud Armor, VPC firewall rules
- Req 3: Encryption via Cloud KMS, encrypted storage
- Req 8: Access control via Cloud IAM, service account management

---

## IV. Tool-Specific Implementation Guidance

### Contrast Security Integration

**Purpose**: Runtime Application Self-Protection (RASP) and Interactive Application Security Testing (IAST)

**NIST CSF 2.0 Controls**:
- **PR.PS**: Secure development practices, real-time vulnerability detection
- **DE.CM**: Continuous security monitoring, application behavior analysis
- **RS.AN**: Incident analysis via attack detection and blocking

**PCI DSS 4.0 Alignment**:
- Req 6.3: Security vulnerabilities identified via IAST
- Req 6.4: Public-facing web applications protected via RASP

**Implementation**:
- Integrate Contrast agent into application runtime
- Configure attack detection and blocking rules
- Set up alerts for security events
- Generate compliance reports for audit

### Mend (formerly WhiteSource) Integration

**Purpose**: Software Composition Analysis (SCA) and open source license compliance

**NIST CSF 2.0 Controls**:
- **ID.RA**: Vulnerability identification in dependencies
- **GV.SC**: Supply chain risk management via dependency scanning
- **DE.CM**: Continuous monitoring of dependency vulnerabilities

**PCI DSS 4.0 Alignment**:
- Req 6.3: Security vulnerabilities identified in dependencies
- Req 6.3.2: Inventory of bespoke and custom software

**OWASP Top 10:2025 Alignment**:
- A03: Software Supply Chain Failures - Dependency vulnerability detection

**Implementation**:
- Integrate Mend into CI/CD pipelines
- Configure vulnerability policies and thresholds
- Set up automated remediation workflows
- Generate SBOMs for compliance

### JFrog Integration

**Purpose**: Artifact repository management and security scanning

**NIST CSF 2.0 Controls**:
- **ID.AM**: Asset management via artifact inventory
- **PR.PS**: Platform security via artifact scanning
- **DE.CM**: Continuous monitoring of artifact vulnerabilities

**PCI DSS 4.0 Alignment**:
- Req 6.3: Security vulnerabilities identified in artifacts
- Req 12.5.2: Inventory of system components via artifact registry

**Implementation**:
- Configure JFrog Artifactory for artifact storage
- Enable Xray security scanning
- Set up vulnerability policies
- Integrate with CI/CD pipelines

### BlackDuck Integration

**Purpose**: Open source security and license compliance management

**NIST CSF 2.0 Controls**:
- **GV.SC**: Supply chain risk management
- **ID.RA**: Risk assessment of open source components
- **DE.CM**: Continuous monitoring of open source vulnerabilities

**PCI DSS 4.0 Alignment**:
- Req 6.3: Security vulnerabilities identified in open source
- Req 12.8: Third-party service provider oversight

**OWASP Top 10:2025 Alignment**:
- A03: Software Supply Chain Failures - Open source vulnerability detection

**Implementation**:
- Integrate BlackDuck into build processes
- Configure vulnerability policies
- Set up automated scanning
- Generate compliance reports

---

## V. OWASP Top 10:2025 Full Descriptions

### A01: Broken Access Control
- **Prevalence**: 94% of applications tested have broken access control issues
- **Includes**: IDOR, privilege escalation, CORS misconfigurations, SSRF
- **Development Practice**: Implement proper authorization checks, use RBAC, validate access permissions

### A02: Security Misconfiguration
- **Prevalence**: Jumped from #5 to #2, affecting 3% of tested applications
- **Includes**: Cloud misconfigurations, default credentials, unnecessary features enabled
- **Development Practice**: Secure defaults, configuration reviews, automated scanning

### A03: Software Supply Chain Failures (NEW)
- **Prevalence**: Lowest occurrence but highest exploit/impact scores
- **Includes**: Compromised dependencies, build systems, distribution infrastructure
- **Development Practice**: SBOMs, dependency scanning, vendor assessments, signed artifacts

### A04: Cryptographic Failures
- **Prevalence**: Down from #2 to #4
- **Includes**: Weak algorithms, improper key management, missing encryption
- **Development Practice**: Use strong encryption, proper key management, encrypt sensitive data

### A05: Injection
- **Prevalence**: Down from #3 to #5
- **Includes**: SQL injection, NoSQL injection, LDAP injection, expression language injection
- **Development Practice**: Parameterized queries, input validation, use of frameworks

### A06: Insecure Design
- **Prevalence**: Down from #4 to #6
- **Includes**: Security by design, threat modeling, secure design patterns
- **Development Practice**: Threat modeling, security architecture reviews, design reviews

### A07: Authentication Failures
- **Prevalence**: Renamed from "Identification and Authentication Failures"
- **Includes**: Credential stuffing, weak passwords, session management flaws
- **Development Practice**: MFA, strong password policies, secure session management

### A08: Software or Data Integrity Failures
- **Prevalence**: Stable
- **Includes**: Insecure deserialization, unsigned code, unverified updates
- **Development Practice**: Code signing, integrity checks, secure update mechanisms

### A09: Security Logging and Alerting Failures
- **Prevalence**: Stable
- **Includes**: Insufficient logging, monitoring, or incident response
- **Development Practice**: Comprehensive logging, security monitoring, alerting systems

### A10: Mishandling of Exceptional Conditions (NEW)
- **Prevalence**: 24 CWEs covering improper error handling
- **Includes**: Improper error handling, fail-open scenarios, uncaught exceptions
- **Development Practice**: Proper exception handling, fail-secure defaults, error logging

---

## VI. PCI DSS 4.0 Requirement 6 Details

### Req 6.2: Secure SDLC
- **6.2.1**: Training in secure coding
- **6.2.2**: SSDLC processes and procedures
- **6.2.3**: Code reviews
- **6.2.4**: Public-facing web apps (WAF/DAST)

### Req 6.3: Security Vulnerabilities Identified
- **6.3.1**: Security vulnerabilities identified and addressed
- **6.3.2**: Inventory of bespoke and custom software
- **6.3.3**: Security testing methods (SAST, DAST, SCA)

### Req 6.4: Public-Facing Web Applications Protected
- **6.4.1**: Public-facing web apps protected from attacks
- **6.4.2**: Payment page scripts inventory
- **6.4.3**: Script integrity controls (NEW - mandatory March 2025)

### Req 6.5: Change Control
- **6.5.1**: Changes to production environments controlled
- **6.5.2**: Vulnerabilities addressed
- **6.5.3**: Production data not used in pre-production
- **6.5.4**: Test data removed before production
- **6.5.5**: Live PANs not used in testing
- **6.5.6**: Pre-production environments secured

---

## VII. FFIEC Monitoring and Alerting Requirements

### Governance Metrics
- Board reporting metrics
- Policy compliance tracking
- Risk dashboard updates
- Quarterly risk reporting

### Operational Metrics
- Security event alerts
- Vulnerability scan alerts
- Failed authentication attempts
- Privilege escalation alerts
- MFA compliance monitoring
- Secret leak detection
- Encryption compliance alerts
- Architecture review completion tracking
- Training compliance monitoring

### Incident Response Metrics
- Incident declaration alerts
- Response time tracking
- Analysis completion tracking
- Communication status tracking

### Recovery Metrics
- Backup validation alerts
- DR test completion tracking
- Recovery time tracking
- Restoration success metrics

---

## VIII. Compliance Gap Analysis and Audit Readiness

### Current Coverage Status

| NIST CSF 2.0 Function | Current Coverage | Target (March 2026) | Gap | Priority Actions |
|------------------------|------------------|---------------------|-----|------------------|
| GOVERN | 58% | 95% | 37% gap | Address organizational context, risk management strategy, oversight |
| IDENTIFY | 75% | 95% | 20% gap | Improve asset management, risk assessment processes |
| PROTECT | 45% | 95% | 50% gap | **CRITICAL** - Address data security, secrets management, access control |
| DETECT | 70% | 95% | 25% gap | Enhance monitoring, event analysis |
| RESPOND | 80% | 95% | 15% gap | Improve incident management, analysis capabilities |
| RECOVER | 85% | 95% | 10% gap | Test disaster recovery annually, improve backup validation |

### Critical Path to March 2026 Audit Readiness

1. **Wave 1 (Months 1-3)**: Address PROTECT function gaps (data security, secrets management, access control)
2. **Wave 2 (Months 4-6)**: Complete GOVERN and IDENTIFY improvements
3. **Wave 3 (Months 7-9)**: Enhance DETECT and RESPOND capabilities
4. **Wave 4 (Months 10-12)**: Mock audit, evidence collection, continuous improvement

---

## IX. Appendices

### Appendix A: NIST CSF 2.0 Complete Subcategories (106 Total)

**GOVERN Function (31 subcategories)**:
- GV.OC-01 through GV.OC-05: Organizational Context
- GV.RM-01 through GV.RM-07: Risk Management Strategy
- GV.RR-01 through GV.RR-04: Roles, Responsibilities, and Authorities
- GV.PO-01 through GV.PO-04: Policy
- GV.OV-01 through GV.OV-03: Oversight
- GV.SC-01 through GV.SC-10: Cybersecurity Supply Chain Risk Management

**IDENTIFY Function (22 subcategories)**:
- ID.AM-01 through ID.AM-08: Asset Management
- ID.RA-01 through ID.RA-10: Risk Assessment
- ID.IM-01 through ID.IM-04: Improvement

**PROTECT Function (27 subcategories)**:
- PR.AA-01 through PR.AA-06: Identity Management, Authentication, and Access Control
- PR.DS-01 through PR.DS-11: Data Security
- PR.PS-01 through PR.PS-05: Platform Security
- PR.PT-01 through PR.PT-05: Technology Infrastructure Resilience

**DETECT Function (13 subcategories)**:
- DE.AE-01 through DE.AE-06: Adverse Event Analysis
- DE.CM-01 through DE.CM-09: Continuous Security Monitoring

**RESPOND Function (15 subcategories)**:
- RS.MA-01 through RS.MA-05: Incident Management
- RS.AN-01 through RS.AN-06: Incident Analysis
- RS.MI-01 through RS.MI-03: Incident Response Reporting and Communication
- RS.RP-01: Response Planning

**RECOVER Function (10 subcategories)**:
- RC.RP-01 through RC.RP-05: Recovery Planning
- RC.IM-01 through RC.IM-03: Recovery Implementation
- RC.CO-01 through RC.CO-03: Recovery Communication

### Appendix B: Candescent Internal References

**Key Documents**:
- Information Security Policy V1.0 (IS-POL 101)
- NIST CSF 2.0 Framework Coverage Analysis
- NIST Frameworks Comprehensive Mapping
- Project Plan: CISO Gap Assessment & Remediation
- Secure SDLC Process Documentation
- Compliance Documentation Verification Report

**Security Contacts**:
- Security Point of Contact: Vaishali Mittal (Vaishali.Mittal@candescent.com)
- Acting CISO: JT McFarlin
- Application Security Program Director and AI Lead: Augustine Jolliffe

---

## Document Control

**Version**: 1.0
**Date**: January 14, 2026
**Classification**: Internal Use - Security Guidance
**Next Review**: Quarterly (April 2026)
**Owner**: Application Security Program
**Approvers**: CISO, CTO, Compliance Officer

### Change History
- v1.0 (2026-01-14): Initial comprehensive framework release incorporating NIST CSF 2.0, PCI DSS 4.0, OWASP Top 10:2025

### Related Documents
- Candescent Information Security Policy (IS-POL 101)
- NIST CSF 2.0 Compliance Report
- FFIEC Cybersecurity Resource Guide
- PCI DSS v4.0 Requirements and Testing Procedures
- OWASP Top 10:2025 Release

---

## Summary & Next Steps

This comprehensive framework provides Candescent with unified guidance for secure development practices aligned with NIST CSF 2.0 (primary), PCI DSS 4.0, and OWASP Top 10:2025. The framework is tailored for FFIEC-regulated financial institutions and addresses all development environments (GitHub, GitLab, BitBucket, Azure DevOps, GCP) with specific guidance for Candescent's security toolchain (Contrast, Mend, JFrog, BlackDuck).

### Immediate Actions for Development Teams

1. Review and adopt the Comprehensive Development Team Checklist (Section VII)
2. Configure security scanning in CI/CD pipelines per platform-specific guidance (Section IV)
3. Implement monitoring and alerting per FFIEC requirements (Section VI)
4. Establish security metrics tracking (Section X)
5. Schedule security champion training and OWASP Top 10:2025 awareness

### For Leadership

1. Review March 2026 NIST CSF 2.0 Audit Readiness status (Section XI)
2. Prioritize PROTECT function remediation (50% gap - critical)
3. Approve security toolchain integration budget
4. Establish monthly security metrics reporting to Board

---

**Questions or Support**: Contact the Application Security Program team for implementation guidance, tool integration support, or clarification on specific controls.
