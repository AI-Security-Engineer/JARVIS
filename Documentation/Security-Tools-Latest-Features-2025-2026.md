# Security Tools Latest Features (2025-2026)

**Created:** 2026-01-18
**Framework:** JARVIS
**Purpose:** Summary of latest features and capabilities for major security testing tools

---

## Executive Summary

This document provides a summary of the latest features, capabilities, and updates for major application security testing tools as of 2025-2026. This complements the comprehensive comparison document with current information.

---

## Contrast Security - Latest Features (2025-2026)

### Northstar Platform (June 2025)

**Major Platform Release:**
- **Contrast Graph**: Real-time digital twin mapping live attack paths, correlating runtime behavior, and connecting vulnerabilities, threats, and assets for precision prioritization and automated remediation
- **AI-Powered Capabilities**: Agentic AI workflows for auto-remediation, intelligent risk scoring reflecting exploitability and live attack activity, and AI-powered vulnerability detection
- **Unified Platform**: Unites IAST, RASP, SCA, and SAST capabilities with AI-powered features

### Application Detection and Response (ADR) - January 2025
- New capabilities to catch vulnerabilities in production before attack

### Integration Enhancements (2025)
- **Datadog & Microsoft Sentinel Integration**: Real-time application threats to SOC teams with reduced mean time to respond
- **Gartner Recognition**: Named a Gartner Magic Quadrant Visionary (October 2025) and G2 Leader for IAST, SAST, and RASP

### Key Benefits
- Real-time attack path mapping
- AI-powered auto-remediation
- SOC integration for threat intelligence
- Unified platform with AI capabilities

---

## Snyk - Latest Features (2025-2026)

### Snyk API & Web - Next-Generation DAST (April 2025)

**Major Release:**
- **AI-Driven DAST**: Built by integrating Snyk's acquisition of Probely with existing security engines
- **AI-Powered Security**: Designed for modern, AI-driven development and LLM-integrated applications
- **API & Web Application Focus**: Specialized focus on securing APIs and web applications, particularly those connecting to Large Language Models
- **Real-Time Alerts**: Critical findings with detailed, multi-tiered reporting
- **CI/CD Integration**: Integration with CI/CD pipelines and issue trackers like Jira

### Snyk Container - Beyond Basic Scanning (2025)

**Container Registry Sync (Closed Beta):**
- Continuous monitoring of stored images across registries (Docker Hub, ECR, etc.)
- Automatic vulnerability flagging when new CVEs are disclosed

**Runtime Signal Ingestion:**
- Using runtime data to prioritize relevant vulnerabilities
- Reduces alert fatigue

**End-to-End Lifecycle Coverage:**
- From IDE through production

### Key Benefits
- AI-driven DAST for LLM-integrated applications
- Continuous container monitoring
- Runtime-aware prioritization
- Unified developer security platform

---

## Mend.io - Latest Features (2025-2026)

### Version 25.12.2 (January 2026)

**Suppression Approval Workflows:**
- **Azure DevOps Integration**: Developers can request suppressions while security managers retain approval control

### Version 25.12.1 (January 2026)

**Suppression Approval Workflows:**
- **Bitbucket Integration**: Governance controls for vulnerability suppressions

### Version 25.11.2 (December 2025)

**Enhanced Accuracy:**
- Improved analysis for Java, JavaScript/TypeScript, and Python

**Compliance Support:**
- **PCI DSS 4.0**: Added support for PCI DSS 4.0 compliance standards
- **MISRA**: Added support for MISRA compliance standards

**Enhanced Language Support:**
- **Rust**: Improved Rust macro parsing for tainted data detection
- **Java**: Dead code analysis improvements

**Enhanced Findings Management:**
- Filtering, sorting, and grouping findings by project in applications view

### Platform Integration
- **Mend Developer Platform**: Integrates SCA/SAST findings directly into development workflows
- **Azure DevOps Integration**: Enhanced integration for shift-left security practices

### Key Benefits
- Enhanced governance workflows
- Latest compliance standards support
- Improved accuracy across multiple languages
- Better developer experience

---

## Polaris (Synopsys) - Latest Features (2025-2026)

### September 2025 Release Highlights

**Lightning-Fast Scanning:**
- Rapid static scan delivers analysis in under two minutes for feature and development branch pull requests
- New dataflow checkers for Python enable earlier detection of dataflow-related defects
- Dual-mode scanning balances speed for feature branches with thoroughness on merge

**Triage Approval Workflow:**
- New governance layer for vulnerability management with review and validation before changes take effect
- Organizations can set approval guidelines at organization and project levels
- Support for individual or bulk approval operations

**Reporting and Dashboard Improvements:**
- Enhanced scope filter capabilities for selecting applications, projects, and branches
- Granular insights tailored for different teams
- Dashboard filter configurations can now be saved and reapplied
- Dashboards now include issue data from all branches, not just default branches

### Recent Updates (October-December 2025)

**Coverity Integration:**
- Support for Coverity 2025.9.1 with customizable versions at organization, application, project, and branch levels

**Black Duck Bridge CLI:**
- Updated to 3.10.1

**DAST Enhancements:**
- DAST tests can now be started from DAST Profiles page
- Authentication profiles configurable in web UI

**MFA Support:**
- Polaris fAST Dynamic now supports TOTP (time-based one-time password)

**Service Accounts:**
- Organization Administrators can now create and manage service accounts in the UI

**SCA Scoring:**
- Added Base, Exploitability, and Impact scores for SCA issues

### Polaris Assist (2024)
- **AI-Powered Security Assistant**: AI-generated vulnerability summaries and code fix recommendations

### Key Benefits
- Lightning-fast scanning (under 2 minutes)
- Enhanced governance workflows
- Improved dashboards and reporting
- AI-powered assistant for vulnerability management

---

## JFrog Xray - Latest Features (2025)

### swampUP 2025 Announcements

**Transitive Contextual Analysis:**
- Provides applicability information along with clear remediation paths for transitive dependency CVEs
- Helps teams understand which vulnerabilities actually impact their applications

**AI-Generated Code Validation:**
- New capability detects AI-generated or copied code snippets to prevent risks, vulnerabilities, and license issues
- Addresses emerging security concerns in the AI-driven development era

**Runtime Scope:**
- Automatically ensures everything actively running in production environments is scanned for vulnerabilities
- Closed-loop system eliminates manual configuration by automatically identifying deployed images
- Triggers comprehensive security scans based on configured policies
- Leverages binary, SCA, secrets, and SAST scanners to provide full coverage of production assets

### Strategic Context
- Part of JFrog's broader response to "quantum shift" in software delivery driven by AI
- Focuses on three key challenges:
  1. Visibility into what's actually running in production
  2. Understanding which vulnerabilities matter most
  3. Detecting emerging threats from AI-generated code

### Key Benefits
- Better understanding of transitive dependency impact
- AI-generated code detection
- Automatic production coverage
- Full asset visibility

---

## Docker Scout - Latest Features (2025-2026)

### Automatic Vulnerability Scanning (September 2025)
- Docker Scout now receives silent component updates automatically in Docker Desktop 4.46
- Ensures latest vulnerability scanning capabilities without workflow interruption

### VEX and Attestation Support (2025)

**Comprehensive VEX Support:**
- Support for Docker Hardened Images (DHI) VEX documents
- New `docker scout vex get` command to retrieve merged VEX documents from all attestations (v1.18.3, August 2025)
- New `docker scout attest list` and `docker scout attest get` commands for managing attestations

### Secret Scanning (December 2024)
- Added secret scanning capability to the `docker scout sbom` command (version 1.16.0)

### Exceptions Management (2025)
- Initial support for Exceptions allows suppressing vulnerabilities (false positives) using VEX documents
- VEX documents attached as image attestations or embedded in filesystems

### Policy Management
- **Policy Evaluation** (Q4 2024): Graduated from Early Access to General Availability
- **Updated Dashboard UI**: Separates policy details pages from results pages for better organization
- **Policy Filtering Options** (2025): Enhanced policy filtering capabilities
- **Suppression Information**: CVE-level suppression information

### CLI Capabilities (Latest Version 1.18.4)
- CycloneDX SBOM format support
- Policy filtering options
- Suppression information at the CVE level

### Integration Ecosystem
- Container registries (ECR, ACR, Artifactory)
- CI/CD systems (GitHub Actions, GitLab, Azure DevOps, Jenkins)
- Environment monitoring (Sysdig)
- Code quality tools (SonarQube)
- Team collaboration platforms (Slack)

### Key Benefits
- Automatic updates without workflow interruption
- Comprehensive VEX support
- Secret scanning capabilities
- Exception management
- Broad integration ecosystem

---

## Black Duck Seeker (Synopsys) - Product Relationship

### Clarification
**Black Duck Seeker** is an **IAST tool that is part of the Black Duck product portfolio** (owned by Synopsys):
- **Black Duck Seeker**: IAST tool for web-based applications (part of Black Duck portfolio)
- **Black Duck SCA**: Software Composition Analysis (part of Polaris platform)
- **Polaris**: Unified platform (SAST, DAST, IAST, SCA) that includes Black Duck SCA as a core component
- **Relationship**: Black Duck Seeker is Black Duck's IAST offering, while Black Duck SCA is the composition analysis component. Both are part of Synopsys's application security portfolio through the Polaris platform.

### Key Capabilities
- Enterprise-scale IAST for web applications
- Active verification technology (patented)
- Near-zero false positives
- Sensitive data tracking (PCI DSS, GDPR compliance)
- Comprehensive API coverage (gRPC, REST, SOAP, GraphQL)
- Microservices support
- DevOps pipeline integration
- Integrates with Black Duck SCA for unified vulnerability view
- Compliance reporting (OWASP Top 10, PCI DSS, GDPR, CWE/SANS Top 25)

### Documentation
- **Official Documentation**: https://documentation.blackduck.com/category/seeker

---

## Coverity (Synopsys) - Status

### Current Status
- Coverity 2025.6.0 release available
- Coverity on Polaris 2025.3.0 release notes available
- Integration with Polaris platform for unified security testing

### Key Capabilities
- 22 programming languages supported
- 200+ frameworks supported
- Infrastructure-as-code support (Kubernetes, Terraform)
- Code Sight IDE plug-in for real-time results
- Rapid scan capability

---

## Key Trends (2025-2026)

### AI-Powered Security
- **Contrast**: AI-powered auto-remediation, Contrast Graph
- **Snyk**: AI-driven DAST for LLM-integrated applications
- **JFrog**: AI-generated code validation
- **Polaris**: AI-powered security assistant (Polaris Assist)

### Runtime-Aware Prioritization
- **Snyk**: Runtime signal ingestion for container security
- **JFrog**: Runtime Scope for automatic production coverage
- **Contrast**: Runtime-aware prioritization (existing capability)

### Governance and Workflows
- **Mend**: Suppression approval workflows
- **Polaris**: Triage approval workflows
- **Docker Scout**: Exception management with VEX

### Speed and Performance
- **Polaris**: Lightning-fast scanning (under 2 minutes)
- **Contrast**: Real-time attack path mapping
- **Docker Scout**: Automatic silent updates

### Compliance and Standards
- **Mend**: PCI DSS 4.0 and MISRA support
- **Docker Scout**: Comprehensive VEX support
- **All Tools**: Enhanced SBOM generation and management

---

## References

- **Full Comparison Document**: `Documentation/Security-Tools-Comparison-SAST-DAST-IAST-RASP-SCA.md`
- **Quick Reference Guide**: `Documentation/Security-Tools-Quick-Reference.md`
- **Contrast Security Standardization**: [Confluence Page 555286814](https://candescentco.atlassian.net/wiki/spaces/APPSEC/pages/555286814)

---

**Last Updated:** 2026-01-18
**Framework:** JARVIS
**Compliance:** NIST CSF 2.0, FFIEC, PCI DSS 4.0
**Maintained By:** JARVIS Framework
