# Security Tools Comparison Table for MS Teams

**Copy and paste the tables below into MS Teams**

---

## Quick Comparison Matrix

| Tool | Vendor | SAST | DAST | IAST | RASP | SCA | Container | Primary Focus |
|------|--------|------|------|------|------|-----|-----------|---------------|
| **Black Duck Seeker** | Synopsys/Black Duck | ❌ | ✅ | ✅⭐ | ❌ | ✅* | ❌ | IAST (Active Verification) |
| **Contrast Security** | Contrast | ✅ | ❌ | ✅ | ✅⭐ | ✅ | ✅ | Unified Platform + RASP |
| **Snyk** | Snyk | ✅ | ✅ | ✅ | ❌ | ✅ | ✅ | Multi-Methodology |
| **Mend.io** | Mend | ✅ | ✅ | ❌ | ❌ | ✅⭐ | ✅ | SCA + SAST (AI-Native) |
| **Coverity** | Synopsys | ✅⭐ | ❌ | ❌ | ❌ | ❌ | ❌ | SAST Only |
| **JFrog Xray** | JFrog | ❌ | ❌ | ❌ | ❌ | ✅ | ✅⭐ | SCA + Container |
| **Polaris** | Synopsys | ✅ | ✅ | ✅ | ❌ | ✅⭐ | ✅ | Unified Platform |
| **Docker Scout** | Docker | ❌ | ❌ | ❌ | ❌ | ✅ | ✅⭐ | Container SCA |

⭐ = Primary/Strongest Capability | * = Integrated/Partial Capability

---

## Detailed Capability Matrix

| Tool | SAST | DAST | IAST | RASP | SCA | Container | SBOM | Latest 2025 Features |
|------|-----|------|------|------|-----|-----------|------|---------------------|
| **Black Duck Seeker** | ❌ | ✅ | ✅⭐ Active Verification | ❌ | ✅* Via Black Duck | ❌ | ✅ | Enterprise-scale IAST |
| **Contrast Security** | ✅ Scan | ❌ | ✅ Assess | ✅⭐ Protect | ✅ OSS | ✅ | ✅ | Northstar Platform, AI Auto-Remediation |
| **Snyk** | ✅ Code | ✅⭐ API & Web (AI-Driven) | ✅ | ❌ | ✅ Open Source | ✅ | ✅ | Container Registry Sync, Runtime Signals |
| **Mend.io** | ✅ 30+ Languages | ✅ | ❌ | ❌ | ✅⭐ Enterprise SCA | ✅ | ✅ | PCI DSS 4.0, Suppression Workflows |
| **Coverity** | ✅⭐ 22 Languages | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | Rapid Scan, Code Sight IDE |
| **JFrog Xray** | ❌ | ❌ | ❌ | ❌ | ✅ | ✅⭐ | ✅ | Runtime Scope, AI Code Validation |
| **Polaris** | ✅ fAST Static | ✅ fAST Dynamic | ✅ | ❌ | ✅⭐ Black Duck SCA | ✅ | ✅ | Lightning-Fast (<2 min), Triage Workflows |
| **Docker Scout** | ❌ | ❌ | ❌ | ❌ | ✅ | ✅⭐ | ✅ | VEX Support, Secret Scanning |

---

## Methodology Coverage Summary

### SAST (Static Analysis)
✅ **Coverity** - Industry-leading, 22 languages, compliance
✅ **Contrast Scan** - Security-focused, unified platform
✅ **Snyk Code** - AI-native, IDE integration
✅ **Mend SAST** - 30+ languages, 10x faster claim
✅ **Polaris fAST Static** - Lightning-fast (<2 min), IaC scanning

### DAST (Dynamic Testing)
✅ **Snyk API & Web** - AI-driven DAST for LLM apps (2025)
✅ **Polaris fAST Dynamic** - Cloud-based, TOTP MFA
✅ **Black Duck Seeker** - Active verification, API discovery
✅ **Mend** - DAST capabilities

### IAST (Interactive Testing)
✅ **Black Duck Seeker** - Active verification, near-zero false positives ⭐
✅ **Contrast Assess** - Runtime-aware prioritization ⭐
✅ **Snyk** - Runtime-to-source correlation
✅ **Polaris** - Integrated IAST

### RASP (Runtime Protection)
✅ **Contrast Protect** - Only RASP option ⭐

### SCA (Composition Analysis)
✅ **Contrast OSS** - Runtime-aware prioritization ⭐
✅ **Mend SCA** - Mature, enterprise-grade ⭐
✅ **Polaris/Black Duck** - Binary/snippet analysis ⭐
✅ **JFrog Xray** - Enterprise-grade, 4M+ packages
✅ **Snyk Open Source** - Developer-friendly
✅ **Docker Scout** - Docker-native

---

## Key Differentiators

| Feature | Tool | Description |
|---------|------|-------------|
| **Runtime-Aware Prioritization** | Contrast | Only tool prioritizing vulnerabilities by actual runtime usage |
| **Active Verification** | Black Duck Seeker | Patented technology, near-zero false positives |
| **RASP** | Contrast Protect | Only RASP option in comparison |
| **AI-Driven DAST** | Snyk | Next-gen DAST for LLM-integrated applications (2025) |
| **Lightning-Fast SAST** | Polaris | Under 2 minutes for feature branches (2025) |
| **Binary/Snippet Analysis** | Polaris/Black Duck | Advanced binary analysis, snippet detection |
| **AI Auto-Remediation** | Contrast | Agentic AI workflows (2025) |
| **Runtime Scope** | JFrog Xray | Automatic production coverage (2025) |

---

## JARVIS Framework Status

| Tool | Status | Notes |
|------|--------|-------|
| **Contrast Security** | ✅ **Primary/Standardized** | 115 apps, 28 MCP tools, Unified platform |
| **JFrog Xray** | ✅ **Retained** | Core infrastructure (artifact repository) |
| **Mend.io** | ⏳ **Migrating** | → Contrast OSS (application-level SCA) |
| **Black Duck/Polaris** | ⏳ **Migrating** | → Contrast OSS (conditional retention for binary/container) |

---

## Quick Selection Guide

**Need Unified Platform?**
→ **Contrast** (runtime-aware) or **Polaris** (binary analysis)

**Need IAST with Verification?**
→ **Black Duck Seeker** (active verification)

**Need SAST for Compliance?**
→ **Coverity** (22 languages, compliance alignment)

**Need Container Security?**
→ **Docker Scout** (Docker-native) or **JFrog Xray** (enterprise)

**Need Developer Experience?**
→ **Snyk** (IDE integration) or **Mend** (AI-native)

**Need RASP?**
→ **Contrast Protect** (only option)

---

**Last Updated:** 2026-01-18
**Framework:** JARVIS
**Full Documentation:** See `Documentation/Security-Tools-Comparison-SAST-DAST-IAST-RASP-SCA.md`
