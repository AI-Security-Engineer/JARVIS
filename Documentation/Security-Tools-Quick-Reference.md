# Security Tools Quick Reference

**Created:** 2026-01-18
**Updated:** 2026-01-18 (Latest 2025-2026 Features)
**Framework:** JARVIS
**Quick Reference Guide for Security Testing Tools**

---

## Product Relationship Clarification

### Synopsys Portfolio Structure

**Black Duck Seeker** is an **IAST tool that is part of the Black Duck product portfolio** (owned by Synopsys):
- **Black Duck Seeker**: IAST tool for web-based applications (part of Black Duck portfolio)
- **Black Duck SCA**: Software Composition Analysis (part of Polaris platform)
- **Polaris**: Unified platform (SAST, DAST, IAST, SCA) that includes Black Duck SCA as a core component
- **Coverity**: Standalone SAST tool from Synopsys

**Relationship**: Black Duck Seeker is Black Duck's IAST offering, while Black Duck SCA is the composition analysis component. Both are part of Synopsys's application security portfolio through the Polaris platform.

**Documentation**: https://documentation.blackduck.com/category/seeker

---

## Quick Comparison Matrix

| Tool | SAST | DAST | IAST | RASP | SCA | Container | Primary Focus |
|------|------|------|------|------|-----|-----------|--------------|
| **Black Duck Seeker** | ❌ | ✅ | ✅⭐ | ❌ | ✅* | ❌ | IAST (Active Verification - Black Duck product) |
| **Contrast** | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ | Unified Platform |
| **Snyk** | ✅ | ✅ | ✅ | ❌ | ✅ | ✅ | Multi-Methodology |
| **Mend** | ✅ | ✅ | ❌ | ❌ | ✅⭐ | ✅ | SCA + SAST |
| **Coverity** | ✅⭐ | ❌ | ❌ | ❌ | ❌ | ❌ | SAST Only |
| **JFrog Xray** | ❌ | ❌ | ❌ | ❌ | ✅ | ✅ | SCA + Container |
| **Polaris** | ✅ | ✅ | ✅ | ❌ | ✅⭐ | ✅ | Unified Platform |
| **Docker Scout** | ❌ | ❌ | ❌ | ❌ | ✅ | ✅⭐ | Container SCA |

⭐ = Primary/Strongest Capability
* = Integrated/Partial Capability

---

## Latest 2025-2026 Features Summary

### Contrast Security (2025)
- **Northstar Platform**: Unified platform with AI-powered features
- **Contrast Graph**: Real-time digital twin mapping attack paths
- **AI-Powered Auto-Remediation**: Agentic AI workflows
- **Application Detection and Response (ADR)**: Production vulnerability detection
- **SOC Integration**: Datadog & Microsoft Sentinel integration

### Snyk (2025)
- **Snyk API & Web**: Next-generation AI-driven DAST (April 2025)
- **Container Registry Sync**: Continuous monitoring (closed beta)
- **Runtime Signal Ingestion**: Prioritization based on runtime data

### Mend.io (2025-2026)
- **PCI DSS 4.0 & MISRA Compliance**: Added support (December 2025)
- **Suppression Approval Workflows**: Azure DevOps & Bitbucket (January 2026)
- **Enhanced Accuracy**: Improved detection for Java, JavaScript/TypeScript, Python
- **Rust Support**: Enhanced macro parsing for tainted data detection

### Polaris (2025)
- **Lightning-Fast Scanning**: Under 2 minutes for feature branches (September 2025)
- **Triage Approval Workflow**: Governance layer for vulnerability management
- **TOTP MFA Support**: Time-based one-time password for DAST
- **Enhanced Dashboards**: All branches data, saved configurations

### JFrog Xray (2025)
- **Transitive Contextual Analysis**: Applicability information for transitive CVEs
- **AI-Generated Code Validation**: Detects AI-generated/copied code snippets
- **Runtime Scope**: Automatic production coverage scanning

### Docker Scout (2025)
- **VEX Support**: Comprehensive VEX document support with attestation management
- **Secret Scanning**: Built-in secret detection (December 2024)
- **Exception Management**: Vulnerability suppression capabilities
- **Automatic Updates**: Silent component updates in Docker Desktop

---

---

## Methodology Coverage

### SAST (Static Analysis)
- ✅ **Coverity** - Industry-leading accuracy, 22 languages
- ✅ **Contrast Scan** - Security-focused, unified platform
- ✅ **Snyk Code** - AI-native, IDE integration
- ✅ **Mend SAST** - 10x faster claim, AI-native
- ✅ **Polaris fAST Static** - Full/Rapid modes, IaC scanning

### DAST (Dynamic Testing)
- ✅ **Snyk API & Web** - Language-agnostic
- ✅ **Polaris fAST Dynamic** - Cloud-based, AI-assisted
- ✅ **Seeker** - Active verification, API discovery
- ✅ **Mend** - DAST capabilities

### IAST (Interactive Testing)
- ✅ **Black Duck Seeker** - Active verification, near-zero false positives, Black Duck product ⭐
- ✅ **Contrast Assess** - Runtime-aware prioritization ⭐
- ✅ **Snyk** - Runtime-to-source correlation
- ✅ **Polaris** - Integrated IAST

### RASP (Runtime Protection)
- ✅ **Contrast Protect** - Only RASP option ⭐

### SCA (Composition Analysis)
- ✅ **Contrast OSS** - Runtime-aware prioritization ⭐
- ✅ **Mend SCA** - Mature, enterprise-grade ⭐
- ✅ **Polaris/BlackDuck** - Binary/snippet analysis ⭐
- ✅ **JFrog Xray** - Enterprise-grade, 4M+ packages
- ✅ **Snyk Open Source** - Developer-friendly
- ✅ **Docker Scout** - Docker-native

---

## Vendor Groupings

### Synopsys Portfolio
- **Seeker**: IAST (Active Verification)
- **Coverity**: SAST
- **Polaris**: Unified Platform (SAST, DAST, IAST, SCA)
- **BlackDuck**: SCA (part of Polaris)

### Unified Platforms
- **Contrast**: IAST, RASP, SCA, SAST, SBOM
- **Polaris**: SAST, DAST, IAST, SCA
- **Snyk**: SAST, DAST, IAST, SCA, Container

### Specialized Tools
- **Coverity**: SAST-only
- **Mend**: SCA + SAST (AI-native)
- **JFrog Xray**: SCA + Container
- **Docker Scout**: Container SCA

---

## JARVIS Framework Status

### ✅ Standardized (Primary)
- **Contrast Security**: IAST, RASP, SCA, SAST, SBOM
  - 115 applications active
  - 28 MCP tools available

### ✅ Retained
- **JFrog**: Artifact repository (core infrastructure)
- **SonarQube**: Code quality (non-security)

### ⏳ Migrating
- **Mend**: → Contrast OSS (application-level SCA)
- **BlackDuck**: → Contrast OSS (conditional retention for binary/container)

---

## Key Differentiators

| Feature | Tool | Description |
|---------|------|-------------|
| **Runtime-Aware Prioritization** | Contrast | Only tool prioritizing vulnerabilities by actual runtime usage |
| **Active Verification** | Seeker | Patented technology, near-zero false positives |
| **Binary/Snippet Analysis** | Polaris/BlackDuck | Advanced binary analysis, snippet detection |
| **RASP** | Contrast Protect | Only RASP option in comparison |
| **AI-Native SAST** | Snyk, Mend | Machine learning for complex vulnerabilities |

---

## Quick Selection Guide

**Need Unified Platform?**
→ Contrast (runtime-aware) or Polaris (binary analysis)

**Need IAST with Verification?**
→ Black Duck Seeker (active verification, Black Duck product)

**Need SAST for Compliance?**
→ Coverity (22 languages, compliance alignment)

**Need Container Security?**
→ Docker Scout (Docker-native) or JFrog Xray (enterprise)

**Need Developer Experience?**
→ Snyk (IDE integration) or Mend (AI-native)

**Need RASP?**
→ Contrast Protect (only option)

---

**Full Documentation**: `Documentation/Security-Tools-Comparison-SAST-DAST-IAST-RASP-SCA.md`
