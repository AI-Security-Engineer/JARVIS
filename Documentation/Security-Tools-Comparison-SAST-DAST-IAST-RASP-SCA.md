# Security Tools Comparison: SAST, DAST, IAST, RASP, SCA

**Created:** 2026-01-18
**Framework:** JARVIS
**Compliance:** NIST CSF 2.0, FFIEC, PCI DSS 4.0
**Purpose:** Comprehensive comparison of security testing tools by methodology

---

## Executive Summary

This document provides a comprehensive comparison of major application security testing tools categorized by security testing methodology: **SAST** (Static Application Security Testing), **DAST** (Dynamic Application Security Testing), **IAST** (Interactive Application Security Testing), **RASP** (Runtime Application Self-Protection), and **SCA** (Software Composition Analysis).

**Tools Analyzed:**
- Black Duck Seeker (Synopsys) - IAST tool
- Contrast Security
- Snyk
- Mend.io
- Coverity (Synopsys)
- JFrog Xray
- Polaris (Synopsys) / Black Duck SCA
- Docker Scout

---

## Methodology Definitions

### SAST (Static Application Security Testing)
Analyzes source code, bytecode, or binary code **before** execution to identify security vulnerabilities. Scans code at rest without running the application.

**Characteristics:**
- Early detection (shift-left)
- Language-specific analysis
- Can produce false positives
- No runtime context

### DAST (Dynamic Application Security Testing)
Tests **running applications** from the outside (black-box testing) to identify runtime vulnerabilities. Simulates attacks on deployed applications.

**Characteristics:**
- Tests running applications
- Language-agnostic
- Identifies runtime issues
- Cannot pinpoint exact code paths

### IAST (Interactive Application Security Testing)
Combines SAST and DAST by **instrumenting running applications** with agents/sensors. Observes real code execution and data flow with direct application context.

**Characteristics:**
- Runtime instrumentation
- High accuracy (low false positives)
- Precise code location
- Requires application execution

### RASP (Runtime Application Self-Protection)
**Runtime protection** that detects and prevents attacks in real-time. Embedded in applications to monitor and block malicious behavior.

**Characteristics:**
- Real-time protection
- Attack prevention
- Runtime monitoring
- Embedded in application

### SCA (Software Composition Analysis)
Identifies and analyzes **open source and third-party dependencies** for vulnerabilities, license compliance, and security risks.

**Characteristics:**
- Dependency scanning
- License compliance
- SBOM generation
- Vulnerability detection in OSS

---

## Tool Comparison Matrix

| Tool | Vendor | SAST | DAST | IAST | RASP | SCA | Container | SBOM | Notes |
|------|--------|------|------|------|------|-----|-----------|------|-------|
| **Black Duck Seeker** | Synopsys/Black Duck | ❌ | ✅ | ✅ | ❌ | ✅* | ❌ | ✅ | IAST with active verification (Black Duck product) |
| **Contrast Security** | Contrast | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ | ✅ | Unified platform |
| **Snyk** | Snyk | ✅ | ✅ | ✅ | ❌ | ✅ | ✅ | ✅ | Multi-methodology platform |
| **Mend.io** | Mend | ✅ | ✅ | ❌ | ❌ | ✅ | ✅ | ✅ | AI-native AppSec platform |
| **Coverity** | Synopsys | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | SAST-focused |
| **JFrog Xray** | JFrog | ❌ | ❌ | ❌ | ❌ | ✅ | ✅ | ✅ | SCA & container scanning |
| **Polaris** | Synopsys | ✅ | ✅ | ✅* | ❌ | ✅ | ✅ | ✅ | Unified platform |
| **Docker Scout** | Docker | ❌ | ❌ | ❌ | ❌ | ✅ | ✅ | ✅ | Container-focused SCA |

*Partial or integrated capability

---

## Detailed Tool Analysis

### 1. Black Duck Seeker (Synopsys)

**Primary Focus:** IAST with Active Verification

**Product Relationship:** **Black Duck Seeker** is an IAST tool that is part of the **Black Duck product portfolio** (owned by Synopsys). Black Duck is primarily known for SCA (Software Composition Analysis), and Seeker is Black Duck's IAST solution:
- **Black Duck Seeker**: IAST tool for web-based applications (part of Black Duck portfolio)
- **Black Duck**: SCA platform (part of Polaris platform)
- **Polaris**: Unified platform (SAST, DAST, IAST, SCA) that includes Black Duck SCA
- **Relationship**: Seeker is Black Duck's IAST offering, while Black Duck SCA is the composition analysis component. Both are part of Synopsys's application security portfolio through the Polaris platform

#### Capabilities

**IAST (Primary):**
- ✅ **Enterprise-Scale IAST**: Accurately identifies and verifies vulnerabilities in web applications
- ✅ **Active Verification Technology**: Automatically retests identified vulnerabilities to validate if they are real and exploitable
- ✅ **Near-Zero False Positives**: Processes hundreds of thousands of HTTP(S) requests in seconds
- ✅ **Sensitive Data Tracking**: Tracks where critical information and secrets are stored without sufficient encryption (PCI DSS, GDPR compliance)
- ✅ **Comprehensive Coverage**: Discovers and dynamically scans known and unknown APIs (gRPC, REST, SOAP, GraphQL)
- ✅ **Detailed Remediation**: Provides stack traces, vulnerable code line identification, and remediation advice
- ✅ **Microservices Support**: Tracks data flows across microservices via HTTP(S), gRPC, and shared databases
- ✅ **DevOps Integration**: Automates web security testing within DevOps pipelines
- ✅ **Scalability**: Scales across on-premises, cloud, microservices, and container-based development

**DAST:**
- ✅ Dynamic scanning capabilities
- ✅ API discovery and testing

**SCA:**
- ✅ **Black Duck Binary Analysis Integration**: Identifies open source security risks and integrates findings into a unified vulnerability view
- ✅ Binary analysis for compiled code (via Black Duck integration)

**SBOM:**
- ✅ SBOM generation capabilities

**Compliance:**
- ✅ **Compliance Reporting**: OWASP Top 10, PCI DSS, GDPR, and CWE/SANS Top 25

#### Strengths
- Part of Black Duck product portfolio (Synopsys)
- Industry's first IAST with active verification
- Gold recognition for API Security (2025 Gartner Magic Quadrant)
- Leader in Application Security Testing
- Patented active verification technology
- Integrates with Black Duck SCA for unified vulnerability view
- Enterprise-scale capabilities
- DevOps pipeline integration

#### Limitations
- No native SAST capability (separate tool required - Coverity or Polaris fAST Static)
- No RASP capability
- Requires application execution for IAST
- SCA requires Black Duck integration (separate component)

#### Use Cases
- Web application security testing
- API security testing
- Runtime vulnerability verification
- Sensitive data tracking (PCI DSS, GDPR compliance)
- Microservices security testing
- DevOps pipeline security testing
- Compliance reporting (OWASP, PCI DSS, GDPR)

#### Documentation
- **Official Documentation**: https://documentation.blackduck.com/category/seeker
- **Black Duck Product**: Part of Black Duck portfolio (Synopsys)

---

### 2. Contrast Security

**Primary Focus:** Unified Application Security Platform

#### Capabilities

**IAST (Contrast Assess):**
- ✅ Runtime vulnerability detection
- ✅ 115 applications currently monitored (per JARVIS framework)
- ✅ Route coverage analysis
- ✅ Real-time vulnerability detection
- ✅ Broad language support with agent-based analysis
- ✅ Advanced instrumentation for high accuracy and low false positives

**RASP (Contrast Protect):**
- ✅ Runtime attack prevention
- ✅ Attack Detection and Response (ADR) rules
- ✅ Real-time protection
- ✅ Available as add-on capability

**SAST (Contrast Scan):**
- ✅ Security-focused static analysis
- ✅ Replacing SonarQube security SAST (per standardization)
- ✅ Code-level vulnerability detection
- ✅ Integrated within unified platform

**SCA (Contrast OSS):**
- ✅ Open source dependency scanning
- ✅ Primary SCA solution (replacing Mend/BlackDuck per standardization)
- ✅ Library inventory and vulnerability detection
- ✅ Runtime-aware prioritization (unique advantage)

**SBOM:**
- ✅ CycloneDX and SPDX formats
- ✅ Primary SBOM generation platform

**Container:**
- ✅ Container scanning capabilities

**Latest Platform Features (2025-2026):**

**Northstar Platform (June 2025):**
- ✅ **Contrast Graph**: Real-time digital twin mapping live attack paths, correlating runtime behavior, and connecting vulnerabilities, threats, and assets for precision prioritization and automated remediation
- ✅ **AI-Powered Capabilities**: Agentic AI workflows for auto-remediation, intelligent risk scoring reflecting exploitability and live attack activity, and AI-powered vulnerability detection
- ✅ **Unified Platform**: Unites IAST, RASP, SCA, and SAST capabilities with AI-powered features

**Application Detection and Response (ADR) - January 2025:**
- ✅ New capabilities to catch vulnerabilities in production before attack

**Integration Enhancements (2025):**
- ✅ **Datadog & Microsoft Sentinel Integration**: Real-time application threats to SOC teams with reduced mean time to respond
- ✅ **Gartner Recognition**: Named a Gartner Magic Quadrant Visionary (October 2025) and G2 Leader for IAST, SAST, and RASP

#### Strengths
- **Unified Platform**: Single platform for IAST, RASP, SCA, SAST, SBOM
- **Runtime-Aware Prioritization**: Only Contrast can prioritize vulnerabilities based on actual runtime usage
- **Latest AI-Powered Features**: Contrast Graph, agentic AI workflows, intelligent risk scoring
- **JARVIS Integration**: 28 MCP tools available
- **Standardized**: Primary platform per organizational policy (Confluence page 555286814)
- **Application Context**: Route coverage analysis, actual usage data
- **SOC Integration**: Real-time threat intelligence to security operations

#### Limitations
- Primarily SaaS (verify on-premises options)
- Binary analysis may be limited compared to BlackDuck
- AI features are relatively new (2025)

#### Use Cases
- Unified application security testing
- Runtime-aware vulnerability prioritization
- **AI-powered auto-remediation**
- **Real-time attack path mapping**
- Compliance (NIST CSF 2.0, FFIEC, PCI DSS 4.0)
- DevSecOps integration
- SOC integration and threat intelligence

#### JARVIS Framework Status
- ✅ **Active (Primary)**: Standardized per Confluence page 555286814
- ✅ **28 MCP Tools**: Programmatic access via JARVIS
- ✅ **115 Applications**: Currently monitored
- ✅ **Standardization**: Primary for SCA, SAST (security), IAST, RASP, SBOM

---

### 3. Snyk

**Primary Focus:** Multi-Methodology Security Platform

#### Capabilities

**SAST (Snyk Code):**
- ✅ Static analysis on source code
- ✅ AI-native SAST with machine learning
- ✅ Detects complex vulnerabilities that rule-based scanners miss
- ✅ IDE integration for real-time feedback
- ✅ CI/CD pipeline integration

**DAST (Snyk API & Web) - Latest 2025:**
- ✅ **Next-Generation AI-Driven DAST** (Announced April 2025): Built by integrating Snyk's acquisition of Probely with existing security engines
- ✅ **AI-Powered Security**: Designed for modern, AI-driven development and LLM-integrated applications
- ✅ **API & Web Application Focus**: Specialized focus on securing APIs and web applications, particularly those connecting to Large Language Models
- ✅ **Real-Time Alerts**: Critical findings with detailed, multi-tiered reporting
- ✅ **CI/CD Integration**: Integration with CI/CD pipelines and issue trackers like Jira
- ✅ Dynamic testing of running applications
- ✅ Black-box testing methods
- ✅ End-to-end testing insights
- ✅ Language-agnostic

**IAST:**
- ✅ Combines black-box testing with internal application flow analysis
- ✅ Links runtime findings to source code
- ✅ Correlation between runtime behavior and code-level issues

**SCA (Snyk Open Source):**
- ✅ Third-party library and open source dependency scanning
- ✅ Package manager integration (npm, pip, maven)
- ✅ Early warning system for dependencies
- ✅ Real-time vulnerability database updates

**Container (Snyk Container) - Latest 2025:**
- ✅ **Container Registry Sync** (Closed Beta): Continuous monitoring of stored images across registries (Docker Hub, ECR, etc.) with automatic vulnerability flagging when new CVEs are disclosed
- ✅ **Runtime Signal Ingestion**: Using runtime data to prioritize relevant vulnerabilities and reduce alert fatigue
- ✅ **End-to-End Lifecycle Coverage**: From IDE through production
- ✅ Container image scanning
- ✅ Registry scanning
- ✅ CI/CD pipeline integration

**SBOM:**
- ✅ SBOM generation capabilities

#### Strengths
- Comprehensive multi-methodology platform
- AI-native SAST with machine learning
- **Latest AI-Driven DAST** (2025) for LLM-integrated applications
- **Container Registry Sync** for continuous monitoring
- **Runtime Signal Ingestion** for better prioritization
- Strong developer experience (IDE integration)
- Broad ecosystem support
- Unified developer security platform

#### Limitations
- No RASP capability
- Multiple tools/platforms (may require separate integrations)
- Container Registry Sync still in beta

#### Use Cases
- Multi-methodology security testing
- **AI-driven development security** (LLM-integrated applications)
- Developer-focused security
- CI/CD pipeline integration
- Container security with continuous monitoring
- Runtime-aware vulnerability prioritization

---

### 4. Mend.io (formerly WhiteSource)

**Primary Focus:** AI-Native AppSec Platform (SCA + SAST)

#### Capabilities

**SCA (Mend SCA):**
- ✅ End-to-end open source risk management
- ✅ AI-native application protection
- ✅ Comprehensive vulnerability detection
- ✅ License compliance management
- ✅ Policy enforcement
- ✅ Broad ecosystem support (NPM, Maven, PyPI, NuGet)
- ✅ Real-time vulnerability database updates

**SAST (Mend SAST) - Latest 2025-2026:**
- ✅ Proprietary code security
- ✅ Claims 10x faster than traditional SAST
- ✅ **30+ Languages Supported**: Advanced taint analysis
- ✅ **Improved Detection**: Enhanced detection for command injection, cross-site scripting, and SQL injection vulnerabilities
- ✅ **Reduced False Positives**: Developer-friendly workflows
- ✅ AI-generated code security
- ✅ Proactive vulnerability remediation
- ✅ Embedded in AI workflows

**Latest Features (2025-2026):**

**Version 25.12.2 (January 2026):**
- ✅ **Suppression Approval Workflows for Azure DevOps**: Developers can request suppressions while security managers retain approval control

**Version 25.12.1 (January 2026):**
- ✅ **Suppression Approval Workflows for Bitbucket**: Governance controls for vulnerability suppressions

**Version 25.11.2 (December 2025):**
- ✅ **Improved Accuracy**: Enhanced analysis for Java, JavaScript/TypeScript, and Python
- ✅ **PCI DSS 4.0 and MISRA Compliance**: Added support for PCI DSS 4.0 and MISRA compliance standards
- ✅ **Enhanced Rust Support**: Improved Rust macro parsing for tainted data detection
- ✅ **Dead Code Analysis**: Improvements for Java
- ✅ **Enhanced Findings Management**: Filtering, sorting, and grouping findings by project in applications view

**DAST:**
- ✅ DAST capabilities (part of unified platform)

**Container:**
- ✅ Container security scanning

**SBOM:**
- ✅ SBOM generation capabilities

**Platform Integration:**
- ✅ **Mend Developer Platform**: Integrates SCA/SAST findings directly into development workflows (particularly Azure DevOps integration)
- ✅ Shift-left security practices

#### Strengths
- AI-native platform
- Mature SCA solution (trusted by Microsoft, Google, Comcast)
- **Latest Compliance Support**: PCI DSS 4.0 and MISRA (2025)
- **Enhanced Governance**: Suppression approval workflows for Azure DevOps and Bitbucket
- **Improved Accuracy**: Better detection for multiple languages
- Strong compliance and automated governance
- Repository integration and scalability
- Reachability analysis

#### Limitations
- No IAST capability
- No RASP capability
- Primarily SCA-focused (SAST is newer addition)
- Some features require specific repository integrations

#### Use Cases
- Large enterprise SCA requirements
- AI-native application security
- **Compliance requirements** (PCI DSS 4.0, MISRA)
- **Governance workflows** (suppression approvals)
- Automated dependency management
- Azure DevOps and Bitbucket integrations

#### JARVIS Framework Status
- ⏳ **Migrating to Contrast OSS**: Per standardization policy
- ⏳ **Phased Decommissioning**: Application-level SCA migrating to Contrast OSS

---

### 5. Coverity (Synopsys)

**Primary Focus:** SAST Static Analysis

#### Capabilities

**SAST (Primary):**
- ✅ Static analysis for code quality and security
- ✅ 22 programming languages supported
- ✅ 200+ frameworks supported
- ✅ Infrastructure-as-code support (Kubernetes, Terraform)
- ✅ High accuracy scanning
- ✅ Code Sight IDE plug-in for real-time results
- ✅ Automated CI/CD integration

**Compliance:**
- ✅ MISRA, AUTOSAR, ISO 26262
- ✅ PCI DSS, CERT C/C++/Java
- ✅ DISA STIG, OWASP Top 10, CWE Top 25

**Vulnerability Detection:**
- ✅ Cross-site scripting (XSS)
- ✅ SQL injection
- ✅ Hardcoded secrets
- ✅ Code quality defects

**Rapid Scan:**
- ✅ Fast, lightweight vulnerability detection
- ✅ Optimized for early development stages
- ✅ Cloud-native applications

#### Strengths
- Industry-leading SAST accuracy
- Broad language and framework support
- Strong compliance alignment
- IDE integration (Code Sight)
- Rapid scan capability for early detection

#### Limitations
- **SAST-only**: No DAST, IAST, RASP, or SCA
- No container scanning
- No SBOM generation
- Requires source code access

#### Use Cases
- Large-scale, complex software security
- Functional safety and industry standards compliance
- Early-stage vulnerability detection
- Code quality and security analysis

---

### 6. JFrog Xray

**Primary Focus:** SCA & Container Security

#### Capabilities

**SCA (Primary):**
- ✅ Enterprise-grade Software Composition Analysis
- ✅ OSS package and dependency vulnerability detection
- ✅ Source code and binary file scanning
- ✅ **AI-Generated Code Validation** (2025): Detects AI-generated or copied code snippets to prevent risks, vulnerabilities, and license issues
- ✅ Hidden risks in AI-generated code
- ✅ Copied snippet detection
- ✅ Malicious package detection (4M+ OSS packages database)

**Container:**
- ✅ Continuous container image scanning
- ✅ Docker and Kubernetes support
- ✅ Development cycle scanning

**Latest Features (2025 - swampUP 2025):**

**Transitive Contextual Analysis (2025):**
- ✅ **Applicability Information**: Provides applicability information along with clear remediation paths for transitive dependency CVEs
- ✅ **Impact Understanding**: Helps teams understand which vulnerabilities actually impact their applications

**Runtime Scope (2025):**
- ✅ **Automatic Production Coverage**: Automatically ensures everything actively running in production environments is scanned for vulnerabilities
- ✅ **Closed-Loop System**: Eliminates manual configuration by automatically identifying deployed images and triggering comprehensive security scans
- ✅ **Full Coverage**: Leverages binary, SCA, secrets, and SAST scanners to provide full coverage of production assets
- ✅ **Policy-Based Scanning**: Based on configured policies

**Compliance & Risk Management:**
- ✅ Industry-standard SBOMs (SPDX, CycloneDX/VEX)
- ✅ License compliance at scale
- ✅ Full visibility into direct and indirect dependencies
- ✅ Custom policies (version age, maintenance cadence, contributor count)

**CVE Research:**
- ✅ CVE research and enrichment from JFrog Security Research Team

**Strategic Focus (2025):**
- ✅ **AI-Driven Development Response**: Part of JFrog's response to "quantum shift" in software delivery driven by AI
- ✅ **Three Key Challenges Addressed**: Visibility into what's running in production, understanding which vulnerabilities matter most, detecting emerging threats from AI-generated code

#### Strengths
- Enterprise-grade SCA
- **Latest AI-Generated Code Detection** (2025)
- **Runtime Scope** for automatic production coverage (2025)
- **Transitive Contextual Analysis** for better prioritization (2025)
- Strong container security focus
- Comprehensive OSS database (4M+ packages)
- Policy enforcement capabilities
- Developer-friendly IDE/CLI integration

#### Limitations
- **No SAST, DAST, IAST, or RASP**: SCA and container scanning only
- Primarily artifact repository management tool (security is add-on)
- Runtime Scope is a newer feature (may require configuration)

#### Use Cases
- Artifact repository security
- Container security scanning
- **AI-generated code validation**
- **Production runtime security** (Runtime Scope)
- **Transitive dependency analysis**
- OSS dependency management
- License compliance
- CI/CD pipeline security gates

#### JARVIS Framework Status
- ✅ **Active (Retained)**: Core infrastructure for artifact repository management
- ✅ **Not Migrating**: Retained as core infrastructure per standardization policy

---

### 7. Polaris (Synopsys) / Black Duck

**Primary Focus:** Unified Application Security Platform

**Product Relationship:** Polaris is Synopsys's unified cloud-based platform that includes **Black Duck SCA** as a core component. **Black Duck Seeker** (IAST) is Black Duck's IAST tool that is part of the Black Duck product portfolio and can integrate with Polaris or operate as part of the Black Duck ecosystem.

#### Capabilities

**SAST (Polaris fAST Static) - Latest 2025:**
- ✅ Code, Infrastructure as Code (IaC), and secrets scanning
- ✅ **Lightning-Fast Scanning** (September 2025): Rapid static scan delivers analysis in under two minutes for feature and development branch pull requests
- ✅ **Dual-Mode Scanning**: Balances speed for feature branches with thoroughness on merge
- ✅ **New Dataflow Checkers for Python**: Earlier detection of dataflow-related defects
- ✅ Full or Rapid scanning modes
- ✅ Development and build integration
- ✅ **Coverity Integration**: Support for Coverity 2025.9.1 with customizable versions

**DAST (Polaris fAST Dynamic) - Latest 2025:**
- ✅ Cloud-based dynamic analysis
- ✅ Modern web applications and APIs
- ✅ Automated testing
- ✅ **AI-Assisted Authentication**: Enhanced authentication capabilities
- ✅ **TOTP MFA Support**: Time-based one-time password support (2025)
- ✅ **DAST Profiles Page**: DAST tests can now be started from DAST Profiles page
- ✅ **Web UI Configuration**: Authentication profiles configurable in web UI
- ✅ Internal applications via Secure Tunnel

**SCA (Polaris fAST SCA / BlackDuck):**
- ✅ Open source and third-party risk management
- ✅ Package manager and signature analysis
- ✅ Comprehensive SBOM generation
- ✅ Binary analysis (identifies components in compiled binaries)
- ✅ Snippet analysis (detects copied code snippets)
- ✅ Black Duck KnowledgeBase (Synopsys CyRC)
- ✅ Real-time alerts (Black Duck Security Advisories - BDSAs)
- ✅ Reachability analysis (Java support)
- ✅ Exploit intelligence (CISA KEV, EPSS scores)
- ✅ **SCA Scoring** (2025): Added Base, Exploitability, and Impact scores for SCA issues

**IAST:**
- ✅ Integrated IAST capabilities (part of unified platform)
- ✅ Can integrate with Black Duck Seeker for enhanced IAST capabilities

**SBOM:**
- ✅ SPDX and CycloneDX formats (including CycloneDX 1.6)

**Container:**
- ✅ Container scanning capabilities

**Latest Platform Features (2025-2026):**

**September 2025 Release:**
- ✅ **Triage Approval Workflow**: New governance layer for vulnerability management with review and validation before changes take effect
- ✅ **Organization and Project-Level Approval**: Set approval guidelines at organization and project levels
- ✅ **Bulk Approval Operations**: Support for individual or bulk approval operations

**Reporting and Dashboard Improvements (2025):**
- ✅ **Enhanced Scope Filter**: Capabilities for selecting applications, projects, and branches
- ✅ **Granular Insights**: Tailored for different teams
- ✅ **Saved Dashboard Configurations**: Dashboard filter configurations can now be saved and reapplied
- ✅ **All Branches Data**: Dashboards now include issue data from all branches, not just default branches

**Service Management (2025):**
- ✅ **Service Account Management**: Organization Administrators can now create and manage service accounts in the UI

**Polaris Assist (2024):**
- ✅ **AI-Powered Security Assistant**: AI-generated vulnerability summaries and code fix recommendations

#### Strengths
- Fully integrated cloud-based platform
- **Lightning-Fast Scanning**: Under 2 minutes for feature branches (2025)
- **Enhanced Governance**: Triage approval workflows
- Comprehensive SCA with binary and snippet analysis
- Strong vulnerability database (Black Duck KnowledgeBase)
- Reachability analysis
- Unified issue lifecycle management
- Policy enforcement and risk aggregation
- **AI-Powered Assistant**: Polaris Assist for vulnerability summaries and fixes

#### Limitations
- Primarily cloud-based (SaaS)
- On-premises options may be limited
- Multiple tools within platform (may have complexity)
- Some features require specific configurations

#### Use Cases
- Unified application security testing
- **Fast feature branch scanning** (under 2 minutes)
- **Governance workflows** (triage approvals)
- Binary and container scanning
- Snippet detection (copied code)
- Large-scale enterprise security
- Supply chain security

#### JARVIS Framework Status
- ⏳ **Migrating to Contrast OSS**: Application-level SCA per standardization
- ⏳ **Conditional Retention**: Deep binary/container scanning if required
- ⏳ **Phased Migration**: Target end of 2026

---

### 8. Docker Scout

**Primary Focus:** Container Security & SCA

#### Capabilities

**SCA (Primary):**
- ✅ SBOM/SCA tool for container images
- ✅ Vulnerability detection in Docker images
- ✅ Detailed vulnerability information with severity levels
- ✅ Remediation suggestions

**Container:**
- ✅ Container image scanning
- ✅ Internal, external vendor, and other sources
- ✅ Development cycle integration
- ✅ **Automatic Vulnerability Scanning** (September 2025): Silent component updates automatically in Docker Desktop 4.46, ensuring latest capabilities without workflow interruption

**SBOM - Latest 2025:**
- ✅ SBOM and SCA reports (SPDX, SARIF formats)
- ✅ **CycloneDX SBOM Format Support** (2025): Added CycloneDX format support
- ✅ Standardized formats

**Latest Features (2025-2026):**

**VEX and Attestation Support (2025):**
- ✅ **Comprehensive VEX Support**: VEX (Vulnerability Exploitability Exchange) document support
- ✅ **Docker Hardened Images (DHI) VEX Documents**: Support for DHI VEX documents
- ✅ **VEX Retrieval** (v1.18.3, August 2025): New `docker scout vex get` command to retrieve merged VEX documents from all attestations
- ✅ **Attestation Management** (v1.18.3): New `docker scout attest list` and `docker scout attest get` commands for managing attestations

**Secret Scanning (December 2024):**
- ✅ **Secret Scanning**: Added secret scanning capability to the `docker scout sbom` command (version 1.16.0)

**Exceptions Management (2025):**
- ✅ **Vulnerability Suppression**: Initial support for Exceptions allows suppressing vulnerabilities (false positives) using VEX documents
- ✅ **Attestation-Based Suppressions**: VEX documents attached as image attestations or embedded in filesystems

**Policy Management:**
- ✅ **Policy Evaluation** (Q4 2024): Graduated from Early Access to General Availability
- ✅ **Updated Dashboard UI**: Separates policy details pages from results pages for better organization
- ✅ **Policy Filtering Options** (2025): Enhanced policy filtering capabilities
- ✅ **Suppression Information**: CVE-level suppression information
- ✅ Custom security policies
- ✅ VEX (Vulnerability Exploitability eXchange) statements
- ✅ Centralized compliance dashboard

**Integration Ecosystem:**
- ✅ Container registries (ECR, ACR, Artifactory)
- ✅ CI/CD systems (GitHub Actions, GitLab, Azure DevOps, Jenkins)
- ✅ Environment monitoring (Sysdig)
- ✅ Code quality tools (SonarQube)
- ✅ Team collaboration platforms (Slack)

#### Strengths
- Simple Docker integration
- **Automatic Updates**: Silent component updates (2025)
- **Comprehensive VEX Support**: Full VEX document support with attestation management
- **Secret Scanning**: Built-in secret detection
- **Exception Management**: Vulnerability suppression capabilities
- Early development cycle integration (shift-left)
- GitHub Action workflow for CI/CD
- Developer-friendly
- Policy management and VEX support
- **Broad Integration Ecosystem**: Multiple registry, CI/CD, and monitoring integrations

#### Limitations
- **Container-focused only**: No SAST, DAST, IAST, or RASP
- Static analysis only (cannot determine exploitability)
- Limited to Docker ecosystem
- May identify vulnerabilities not exposed on attack surface
- Some features require specific Docker Desktop versions

#### Use Cases
- Docker container security
- **VEX-based vulnerability management**
- **Secret scanning in containers**
- **Exception/suppression workflows**
- CI/CD pipeline container scanning
- SBOM generation for containers
- Developer-focused container security

---

## Methodology-Specific Comparison

### SAST (Static Application Security Testing)

| Tool | Strengths | Limitations | Best For |
|------|-----------|-------------|----------|
| **Coverity** | Industry-leading accuracy, 22 languages, compliance alignment | SAST-only, no other methodologies | Large-scale, complex software, compliance |
| **Contrast Scan** | Security-focused, unified platform, runtime-aware prioritization | Newer SAST capability | Security vulnerability detection |
| **Snyk Code** | AI-native, machine learning, IDE integration | Part of larger platform | Developer-focused, modern applications |
| **Mend SAST** | 10x faster claim, AI-native, proprietary code focus | Newer capability, primarily SCA-focused | AI-generated code security |
| **Polaris fAST Static** | Full/Rapid modes, IaC scanning, unified platform | Cloud-based primarily | Unified security platform needs |

**Recommendation for SAST:**
- **Enterprise/Compliance**: Coverity (accuracy, compliance)
- **Unified Platform**: Contrast Scan or Polaris fAST Static
- **Developer Experience**: Snyk Code or Mend SAST

---

### DAST (Dynamic Application Security Testing)

| Tool | Strengths | Limitations | Best For |
|------|-----------|-------------|----------|
| **Snyk API & Web** | Language-agnostic, end-to-end testing | Part of larger platform | Modern web applications |
| **Polaris fAST Dynamic** | Cloud-based, AI-assisted auth, Secure Tunnel | Cloud-based primarily | Unified platform, modern APIs |
| **Seeker** | Active verification, API discovery | IAST-focused, DAST secondary | API security, verification |
| **Mend** | DAST capabilities | Part of SCA-focused platform | Unified AppSec platform |

**Recommendation for DAST:**
- **Modern APIs**: Polaris fAST Dynamic or Snyk API & Web
- **API Security**: Seeker (with active verification)
- **Unified Platform**: Polaris or Snyk

---

### IAST (Interactive Application Security Testing)

| Tool | Strengths | Limitations | Best For |
|------|-----------|-------------|----------|
| **Seeker** | Active verification, near-zero false positives, sensitive data tracking | Requires execution, no SAST | Web applications, API security |
| **Contrast Assess** | Runtime-aware prioritization, unified platform, 115 apps monitored | Primarily SaaS | Unified platform, runtime context |
| **Snyk** | Links runtime to source code, correlation | Part of larger platform | Multi-methodology needs |
| **Polaris** | Integrated IAST | Part of larger platform | Unified platform |

**Recommendation for IAST:**
- **Active Verification**: Seeker (unique active verification technology)
- **Unified Platform**: Contrast Assess (runtime-aware prioritization)
- **Multi-Methodology**: Snyk or Polaris

---

### RASP (Runtime Application Self-Protection)

| Tool | Strengths | Limitations | Best For |
|------|-----------|-------------|----------|
| **Contrast Protect** | Real-time protection, ADR rules, unified platform | Only RASP option in comparison | Runtime attack prevention |

**Recommendation for RASP:**
- **Only Option**: Contrast Protect (only tool in comparison with RASP)

---

### SCA (Software Composition Analysis)

| Tool | Strengths | Limitations | Best For |
|------|-----------|-------------|----------|
| **Contrast OSS** | Runtime-aware prioritization, unified platform, JARVIS integration | Application-level focus | Unified platform, runtime context |
| **Mend SCA** | Mature, AI-native, enterprise-grade, 4M+ packages | Migrating to Contrast per policy | Large enterprise (during transition) |
| **Polaris/BlackDuck** | Binary analysis, snippet detection, reachability analysis | Migrating to Contrast per policy | Binary/container scanning |
| **JFrog Xray** | Enterprise-grade, 4M+ packages, container focus | Artifact repository tool | Artifact repository security |
| **Snyk Open Source** | Developer-friendly, package manager integration | Part of larger platform | Developer-focused, modern workflows |
| **Docker Scout** | Docker-native, simple integration, shift-left | Docker-only, static analysis | Docker container security |

**Recommendation for SCA:**
- **Unified Platform**: Contrast OSS (runtime-aware prioritization)
- **Binary/Container**: Polaris/BlackDuck or JFrog Xray
- **Developer Experience**: Snyk Open Source
- **Docker-Only**: Docker Scout

---

## Company/Vendor Groupings

### Synopsys Portfolio
- **Black Duck Seeker**: IAST with active verification (Black Duck product)
- **Black Duck SCA**: Software Composition Analysis (part of Polaris platform)
- **Coverity**: SAST-focused
- **Polaris**: Unified platform (SAST, DAST, IAST, SCA) that includes Black Duck SCA

**Synopsys Strategy**: Comprehensive application security portfolio with unified Polaris platform (includes Black Duck SCA) and specialized tools (Black Duck Seeker for IAST, Coverity for SAST).

### Contrast Security
- **Contrast Assess**: IAST
- **Contrast Protect**: RASP
- **Contrast Scan**: SAST
- **Contrast OSS**: SCA
- **Unified Platform**: All methodologies in one platform

**Contrast Strategy**: Unified platform approach with unique runtime-aware prioritization.

### Snyk
- **Snyk Code**: SAST
- **Snyk API & Web**: DAST
- **Snyk Open Source**: SCA
- **Snyk Container**: Container scanning
- **IAST**: Integrated capability

**Snyk Strategy**: Developer-focused, multi-methodology platform with strong IDE integration.

### Mend.io
- **Mend SCA**: SCA (primary)
- **Mend SAST**: SAST
- **Mend Container**: Container security
- **DAST**: Capability available

**Mend Strategy**: AI-native AppSec platform with strong SCA focus.

---

## Key Differentiators

### Runtime-Aware Prioritization
**Unique to Contrast Security:**
- Only tool that can prioritize vulnerabilities based on actual runtime usage
- Integrates IAST data with SCA findings
- Reduces false positives significantly
- Application context for better risk assessment

### Active Verification
**Unique to Seeker:**
- Patented active verification technology
- Automatically retests vulnerabilities to validate exploitability
- Near-zero false positives
- Industry's first IAST with active verification

### Binary & Snippet Analysis
**Unique to Polaris/BlackDuck:**
- Advanced binary analysis for compiled code
- Snippet detection for copied code (C/C++, AI-generated)
- Reachability analysis (Java support)
- Deep container image layer scanning

### Unified Platform
**Contrast, Polaris, Snyk:**
- Single platform for multiple methodologies
- Unified dashboards and workflows
- Reduced tool sprawl
- Better integration and correlation

---

## JARVIS Framework Standardization Status

### Primary/Standardized Tools
- ✅ **Contrast Security**: Primary for IAST, RASP, SCA, SAST (security), SBOM
  - Status: Active (115 applications)
  - MCP Tools: 28 tools available
  - Standardization: Confluence page 555286814

### Retained Tools
- ✅ **JFrog**: Retained for artifact repository management (core infrastructure)
- ✅ **SonarQube**: Retained for code quality (non-security)

### Migrating Tools
- ⏳ **Mend**: Migrating to Contrast OSS (application-level SCA)
- ⏳ **BlackDuck**: Migrating to Contrast OSS (conditional retention for binary/container)

### Migration Timeline
- **Current Phase**: Planning phase
- **Pilot Program**: Planning phase
- **Target**: Phased migration by end of 2026

---

## Recommendations by Use Case

### Use Case 1: Unified Application Security Platform
**Recommendation: Contrast Security or Polaris**

**Contrast Advantages:**
- Runtime-aware prioritization (unique)
- RASP capability (only option in comparison)
- JARVIS integration (28 MCP tools)
- Standardized per organizational policy

**Polaris Advantages:**
- Binary and snippet analysis
- Reachability analysis
- Comprehensive SCA (BlackDuck)

### Use Case 2: IAST with Active Verification
**Recommendation: Black Duck Seeker**

**Advantages:**
- Part of Black Duck product portfolio
- Patented active verification technology
- Near-zero false positives
- Sensitive data tracking
- API security focus
- Integrates with Black Duck SCA for unified view

### Use Case 3: SAST for Compliance
**Recommendation: Coverity**

**Advantages:**
- Industry-leading accuracy
- Broad compliance alignment (MISRA, AUTOSAR, ISO 26262, PCI DSS, CERT, DISA STIG)
- 22 languages, 200+ frameworks
- Code Sight IDE integration

### Use Case 4: Developer-Focused Security
**Recommendation: Snyk or Mend**

**Snyk Advantages:**
- Strong IDE integration
- Developer-friendly workflows
- Multi-methodology platform

**Mend Advantages:**
- AI-native platform
- 10x faster SAST claim
- Strong SCA maturity

### Use Case 5: Container Security
**Recommendation: Docker Scout, JFrog Xray, or Polaris**

**Docker Scout**: Docker-native, simple integration
**JFrog Xray**: Enterprise-grade, artifact repository integration
**Polaris**: Comprehensive binary/container analysis

### Use Case 6: SCA for Enterprise
**Recommendation: Contrast OSS (standardized) or Mend (during transition)**

**Contrast OSS**: Runtime-aware prioritization, unified platform, standardized
**Mend**: Mature SCA, enterprise-grade, AI-native (during migration period)

---

## Compliance & Standards Alignment

### NIST CSF 2.0
- **Contrast**: ✅ Aligned (PROTECT, DETECT, RESPOND functions)
- **Coverity**: ✅ Aligned (secure development practices)
- **Polaris**: ✅ Aligned (comprehensive security testing)
- **Snyk**: ✅ Aligned (multi-methodology coverage)

### FFIEC
- **Contrast**: ✅ Audit-ready data formats
- **Coverity**: ✅ Compliance reporting
- **Polaris**: ✅ Risk aggregation and reporting

### PCI DSS 4.0
- **Contrast**: ✅ Requirement 6 (Secure Development), Requirement 11 (Security Testing)
- **Coverity**: ✅ PCI DSS compliance alignment
- **Seeker**: ✅ Sensitive data tracking (PCI DSS, GDPR)

### OWASP Top 10:2025
- **Contrast**: ✅ Coverage for all 10 categories
- **Coverity**: ✅ OWASP Top 10 alignment
- **Polaris**: ✅ Comprehensive OWASP coverage

---

## Integration & Automation

### CI/CD Integration
- **Contrast**: ✅ Native integrations, 28 MCP tools
- **Snyk**: ✅ Strong CI/CD integration, GitHub Actions
- **Mend**: ✅ Repository integration, automated workflows
- **Coverity**: ✅ Automated CI/CD integration, Code Sight
- **Polaris**: ✅ SCM repository integration (GitHub, GitLab, Bitbucket, Azure DevOps)
- **Docker Scout**: ✅ GitHub Action workflow
- **JFrog Xray**: ✅ CI/CD pipeline integration

### API Access
- **Contrast**: ✅ REST APIs, 28 MCP tools
- **Snyk**: ✅ REST APIs
- **Mend**: ✅ REST APIs
- **Coverity**: ✅ REST APIs
- **Polaris**: ✅ REST APIs, Command-Line Tools
- **JFrog Xray**: ✅ REST APIs
- **Docker Scout**: ✅ API access

### IDE Integration
- **Contrast**: ✅ IDE integration
- **Snyk**: ✅ Strong IDE integration
- **Coverity**: ✅ Code Sight IDE plug-in
- **Mend**: ✅ IDE/CLI integration
- **Polaris**: ✅ Code Sight for early-stage detection

---

## Cost & Licensing Considerations

### Enterprise vs. Developer Tiers
- **Snyk**: Developer-friendly pricing, enterprise tiers
- **Mend**: Enterprise-focused, large organization pricing
- **Contrast**: Enterprise licensing, unified platform pricing
- **Coverity**: Enterprise licensing, per-seat or per-application
- **Polaris**: Enterprise platform pricing
- **Seeker**: Enterprise licensing
- **JFrog Xray**: Enterprise licensing (part of JFrog platform)
- **Docker Scout**: Docker-native, pricing varies

### Open Source / Free Tiers
- **Snyk**: Free tier available
- **Docker Scout**: Docker-native, may have free tier
- **Others**: Primarily enterprise licensing

---

## Summary & Final Recommendations

### For JARVIS Framework (Per Standardization Policy)
1. **Primary Platform**: Contrast Security
   - Unified platform (IAST, RASP, SCA, SAST, SBOM)
   - Runtime-aware prioritization (unique)
   - JARVIS integration (28 MCP tools)
   - Standardized per organizational policy

2. **Retained Tools**:
   - **JFrog**: Artifact repository management (core infrastructure)
   - **SonarQube**: Code quality (non-security)

3. **Migrating Tools**:
   - **Mend**: Application-level SCA → Contrast OSS
   - **BlackDuck**: Application-level SCA → Contrast OSS (conditional retention for binary/container)

### For General Enterprise Selection

**Unified Platform Needs:**
- **Contrast Security**: Best for runtime-aware prioritization and RASP
- **Polaris**: Best for binary/snippet analysis and comprehensive SCA
- **Snyk**: Best for developer experience and multi-methodology

**Specialized Needs:**
- **IAST with Active Verification**: Seeker
- **SAST for Compliance**: Coverity
- **Container Security**: Docker Scout, JFrog Xray, or Polaris
- **Enterprise SCA**: Contrast OSS (standardized) or Mend (during transition)

---

## References

- **Contrast Security Standardization**: [Confluence Page 555286814](https://candescentco.atlassian.net/wiki/spaces/APPSEC/pages/555286814)
- **Contrast MCP Server Documentation**: `Knowledge-Base/Contrast-Security-API-Documentation.md`
- **Polaris-BlackDuck Integration**: `Documentation/Polaris-BlackDuck-Contrast-Integration-Explanation.md`
- **JARVIS MCP Topology**: `config/mcp_topology.yaml`
- **Contrast PAI Context**: `Integrations/PAI/Context/Work/contrast-security.md`

---

**Last Updated:** 2026-01-18
**Framework:** JARVIS
**Compliance:** NIST CSF 2.0, FFIEC, PCI DSS 4.0
**Maintained By:** JARVIS Framework
