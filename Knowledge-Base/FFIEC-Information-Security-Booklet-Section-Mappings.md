# FFIEC Information Security Booklet - Section Mappings

**Source:** FFIEC Information Security Booklet (2024)
**Extracted:** 2026-01-09
**Status:** ✅ Verified
**Framework:** JARVIS Knowledge Base

---

## Overview

This document provides verified section/subsection mappings from the FFIEC Information Security Booklet for compliance mapping and security review purposes.

**Official Source:** https://www.ffiec.gov/press/pdf/ffiec_it_handbook_information_security_booklet.pdf

---

## Booklet Structure

### Section I: Governance of the Information Security Program
- **I.A:** Security Culture
- **I.B:** Responsibility and Accountability
- **I.C:** Resources

### Section II: Information Security Program Management
- **II.A:** Risk Identification
  - II.A.1: Threats
  - II.A.2: Vulnerabilities
  - II.A.3: Supervision of Cybersecurity Risk and Resources
    - II.A.3(a): Supervision of Cybersecurity Risk
    - II.A.3(b): Resources for Cybersecurity Preparedness
- **II.B:** Risk Measurement
- **II.C:** Risk Mitigation
  - II.C.1: Policies, Standards, and Procedures
  - II.C.2: Technology Design
  - II.C.3: Control Types
  - II.C.4: Control Implementation
  - II.C.5: Inventory and Classification of Assets
  - II.C.6: Mitigating Interconnectivity Risk
  - II.C.7: User Security Controls
    - II.C.7(a): Security Screening in Hiring Practices
    - II.C.7(b): User Access Program
    - II.C.7(c): Segregation of Duties
    - II.C.7(d): Confidentiality Agreements
    - II.C.7(e): Training
  - II.C.8: Physical Security
  - II.C.9: Network Controls
    - II.C.9(a): Wireless Network Considerations
  - II.C.10: Change Management Within the IT Environment
    - II.C.10(a): Configuration Management
    - II.C.10(b): Hardening
    - II.C.10(c): Standard Builds
    - II.C.10(d): Patch Management
  - II.C.11: End-of-Life Management
  - **II.C.12: Malware Mitigation** ⭐
  - **II.C.13: Control of Information** ⭐
    - II.C.13(a): Storage
    - II.C.13(b): Electronic Transmission of Information
    - II.C.13(c): Disposal of Information
    - II.C.13(d): Transit of Physical Media
    - II.C.13(e): Rogue or Shadow IT
  - II.C.14: Supply Chain
  - II.C.15: Logical Security
    - II.C.15(a): Operating System Access
    - II.C.15(b): Application Access
    - II.C.15(c): Remote Access
    - II.C.15(d): Use of Remote Devices
  - **II.C.16: Customer Remote Access to Financial Services** ⭐
    - II.C.16(a): Customer Awareness
  - **II.C.17: Application Security** ⭐
  - II.C.18: Database Security
  - II.C.19: Encryption
  - **II.C.20: Oversight of Third-Party Service Providers** ⭐
    - II.C.20(a): Outsourced Cloud Computing
    - II.C.20(b): Managed Security Service Providers
  - II.C.21: Business Continuity Considerations
  - II.C.22: Log Management
- **II.D:** Risk Monitoring and Reporting
  - II.D.1: Metrics

### Section III: Security Operations
- **III.A:** Threat Identification and Assessment
- **III.B:** Threat Monitoring
- **III.C:** Incident Identification and Assessment
- **III.D:** Incident Response

### Section IV: Information Security Program Effectiveness
- **IV.A:** Assurance and Testing
  - IV.A.1: Key Testing Factors
  - IV.A.2: Types of Tests and Evaluations
    - IV.A.2(a): Self-Assessments
    - IV.A.2(b): Penetration Tests
    - IV.A.2(c): Vulnerability Assessments
    - IV.A.2(d): Audits
  - IV.A.3: Independence of Tests and Audits
  - IV.A.4: Assurance Reporting

---

## Common Compliance Topic Mappings

### Third-Party Risk Management
**Section:** **II.C.20** Oversight of Third-Party Service Providers
- Includes vendor assessment, service provider oversight, and third-party risk management
- Subsection II.C.20(a): Outsourced Cloud Computing
- Subsection II.C.20(b): Managed Security Service Providers

**Use Cases:**
- Vendor security assessments
- Third-party script integrity (SRI)
- Service provider oversight
- Cloud computing security

### Secure Development Practices
**Section:** **II.C.17** Application Security
- Covers application security controls, secure coding practices, and development security

**Use Cases:**
- Input validation requirements
- Secure coding standards
- Application security controls
- Widget/component security

### Defense-in-Depth Security Architecture
**Sections:** **II.C.3** Control Types, **II.C.4** Control Implementation
- Represents layered security controls and defense-in-depth architecture
- Multiple control sections (II.C.7 through II.C.22) implement defense-in-depth

**Use Cases:**
- Content Security Policy (CSP)
- Layered security controls
- Compensating controls
- Multiple control layers

### Customer Information Protection
**Section:** **II.C.13** Control of Information
- Covers storage, transmission, disposal, and transit of customer information
- Subsection II.C.13(b): Electronic Transmission of Information (relevant for data-in-transit)

**Use Cases:**
- Data transmission security
- Customer data protection
- Information storage controls
- Data disposal requirements

### Malware Protection
**Section:** **II.C.12** Malware Mitigation
- Direct reference to malware protection and mitigation controls

**Use Cases:**
- Malware scanning
- Attachment controls
- Malicious code prevention
- Anti-malware controls

### Application Security Controls
**Section:** **II.C.17** Application Security
- Covers application-level security controls and secure application development

**Use Cases:**
- Application security requirements
- Widget security
- Component security
- Application-level controls

### Web Application Security
**Sections:** **II.C.17** Application Security, **II.C.16** Customer Remote Access to Financial Services
- Application security covers web applications
- Customer Remote Access covers web-based customer services

**Use Cases:**
- Web application security
- Customer-facing web services
- Remote access security
- Web-based financial services

### Technology Service Provider Oversight
**Section:** **II.C.20** Oversight of Third-Party Service Providers
- Same as third-party risk management
- Covers TSP oversight and management

**Use Cases:**
- Technology service provider assessments
- TSP security reviews
- Service provider oversight
- Third-party technology services

---

## Quick Reference Table

| Compliance Topic | Section Reference | Key Subsections |
|-----------------|-------------------|-----------------|
| Third-party risk management | II.C.20 | II.C.20(a), II.C.20(b) |
| Secure development practices | II.C.17 | - |
| Defense-in-depth | II.C.3, II.C.4 | Multiple II.C.x sections |
| Customer information protection | II.C.13 | II.C.13(a), II.C.13(b), II.C.13(c) |
| Malware protection | II.C.12 | - |
| Application security controls | II.C.17 | - |
| Web application security | II.C.17, II.C.16 | II.C.16(a) |
| Technology service provider oversight | II.C.20 | II.C.20(a), II.C.20(b) |

---

## Usage in JARVIS Framework

### For Compliance Mapping
When mapping security findings to FFIEC requirements:
1. Identify the security control or gap
2. Reference the appropriate section from this document
3. Include subsection numbers for specificity
4. Document in compliance gap analysis

### For Security Reviews
When conducting security reviews:
1. Use section numbers to reference specific FFIEC requirements
2. Map findings to appropriate sections
3. Include section references in executive summaries
4. Update compliance tracking with verified section numbers

### For Documentation
When creating compliance documentation:
- Use format: `FFIEC Information Security Booklet, Section II.C.20`
- Include subsection when relevant: `Section II.C.20(a)`
- Reference multiple sections when applicable: `Sections II.C.3, II.C.4`

---

## Related Resources

- **FFIEC IT Examination Handbook:** https://www.ffiec.gov/it/
- **Information Security Booklet PDF:** https://www.ffiec.gov/press/pdf/ffiec_it_handbook_information_security_booklet.pdf
- **JARVIS Compliance Mapping:** `jarvis-common/compliance_mapping.py`

---

## Verification Notes

- **Extraction Method:** Browser automation from official FFIEC website
- **Extraction Date:** 2026-01-09
- **Source Version:** 2024 FFIEC Information Security Booklet
- **Verification Status:** ✅ Verified against official TOC
- **Last Updated:** 2026-01-09

---

**This knowledge is part of the JARVIS framework and should be referenced for all FFIEC compliance mapping activities.**
