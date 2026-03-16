# Polaris BlackDuck and Contrast Security Integration Explanation

**Created:** 2026-01-18
**Framework:** JARVIS
**Compliance:** NIST CSF 2.0, FFIEC, PCI DSS 4.0
**Standardization Reference:** [Contrast Security Standardization - Confluence Page 555286814](https://candescentco.atlassian.net/wiki/spaces/APPSEC/pages/555286814)

---

## Executive Summary

**Polaris BlackDuck** is a comprehensive Software Composition Analysis (SCA) platform that provides open source dependency scanning, vulnerability detection, license compliance, and Software Bill of Materials (SBOM) generation. **Contrast Security** can facilitate and replace many of these services through its unified platform, particularly through **Contrast OSS** (Open Source Security), which is being standardized as the primary SCA solution per organizational policy.

---

## What Polaris BlackDuck Does

### Core Capabilities

Polaris BlackDuck (part of the Synopsys Polaris platform) provides comprehensive Software Composition Analysis (SCA) capabilities:

#### 1. **Dependency & Component Detection**
- **Package Manager Analysis**: Scans declared dependencies in package.json, pom.xml, requirements.txt, etc.
- **Binary Analysis**: Identifies components in compiled binaries when source code isn't available
- **Snippet Analysis**: Detects copied code snippets, even in languages without standard package managers (C/C++, AI-generated code)

#### 2. **Vulnerability Detection & Prioritization**
- **Black Duck KnowledgeBase**: Comprehensive vulnerability database curated by Synopsys Cybersecurity Research Center (CyRC)
- **Real-time Alerts**: Black Duck Security Advisories (BDSAs) often provide faster warnings than NVD alone
- **Reachability Analysis**: Determines if vulnerable components are actually used/executable (Java support currently)
- **Exploit Intelligence**: Mappings to CISA KEV (Known Exploited Vulnerabilities) and EPSS scores

#### 3. **License & Legal Risk Management**
- **License Identification**: Detects open source licenses (declared or embedded)
- **Policy Enforcement**: Custom rules, blocking high-risk components, automatic policy gates
- **Compliance Tracking**: License obligation tracking and compliance reporting

#### 4. **Software Bill of Materials (SBOM)**
- **SBOM Generation**: Creates SBOMs per project/version
- **Standard Formats**: Supports SPDX and CycloneDX (including CycloneDX 1.6)
- **Export/Import**: Standard SBOM formats for supply chain security

#### 5. **Integration & Automation**
- **CI/CD Integration**: Plugins for Jenkins, GitHub, GitLab, Azure DevOps
- **IDE Integration**: Code Sight for early-stage issue detection
- **REST APIs**: Programmatic access for automation and scripting
- **Command-Line Tools**: Detect, Bridge CLI for embedded scanning

#### 6. **Policy, Reporting & Governance**
- **Risk Dashboards**: View risk posture across projects and organizations
- **Policy Enforcement**: Fail builds, block merges based on custom thresholds
- **Compliance Reports**: License notices, vulnerability trend reports

#### 7. **Deployment Options**
- **SaaS (Polaris Platform)**: Multi-tenant cloud platform
- **On-Premises**: Self-hosted or air-gapped environments
- **Scalability**: Supports large-scale scanning across many applications and teams

---

## How Contrast Security Can Facilitate BlackDuck Services

### Contrast Security Platform Overview

Contrast Security provides a unified application security platform with multiple capabilities:

- **IAST (Interactive Application Security Testing)**: Contrast Assess - Runtime vulnerability detection
- **RASP (Runtime Application Self-Protection)**: Contrast Protect - Runtime attack prevention
- **SCA (Software Composition Analysis)**: Contrast OSS - Open source dependency scanning
- **SAST (Static Application Security Testing)**: Contrast Scan - Security-focused static analysis
- **SBOM (Software Bill of Materials)**: Contrast OSS - SBOM generation (CycloneDX, SPDX)

### Contrast OSS as BlackDuck Replacement

**Contrast OSS** can facilitate and replace most BlackDuck SCA services:

#### 1. **Dependency & Component Detection**
- ✅ **Package Manager Analysis**: Contrast OSS scans declared dependencies across all major package managers
- ✅ **Library Inventory**: `list_application_libraries_by_app_id` MCP tool provides comprehensive library detection
- ⚠️ **Binary Analysis**: Contrast OSS focuses on application-level scanning; BlackDuck may be retained conditionally for deep binary/container scanning
- ⚠️ **Snippet Analysis**: BlackDuck's snippet detection may be more comprehensive for copied code

#### 2. **Vulnerability Detection & Prioritization**
- ✅ **Vulnerability Database**: Contrast maintains comprehensive vulnerability intelligence
- ✅ **Real-time Detection**: Runtime-aware prioritization through IAST integration
- ✅ **Application Context**: Contrast's unique advantage - prioritizes vulnerabilities based on actual runtime usage
- ✅ **Vulnerability Management**: `list_all_vulnerabilities`, `list_vulnerabilities` MCP tools provide programmatic access

#### 3. **License & Legal Risk Management**
- ✅ **License Detection**: Contrast OSS identifies open source licenses
- ✅ **Policy Enforcement**: Integration with CI/CD pipelines for automated policy gates
- ⚠️ **Advanced License Management**: BlackDuck may have more sophisticated license compliance workflows

#### 4. **Software Bill of Materials (SBOM)**
- ✅ **SBOM Generation**: Contrast OSS generates SBOMs in standard formats
- ✅ **Standard Formats**: Supports CycloneDX and SPDX formats (same as BlackDuck)
- ✅ **Integration**: SBOM data accessible via MCP tools and APIs

#### 5. **Integration & Automation**
- ✅ **MCP Server Integration**: 28 Contrast MCP tools available for programmatic access
- ✅ **CI/CD Integration**: Contrast integrates with major CI/CD platforms
- ✅ **API Access**: REST APIs for automation and scripting
- ✅ **JARVIS Integration**: Unified security review via `jarvis_unified_security_review` tool

#### 6. **Policy, Reporting & Governance**
- ✅ **Unified Dashboard**: Single platform for IAST, RASP, SCA, SAST, SBOM
- ✅ **Executive Reporting**: M365-compatible formats (Excel, Word, PowerPoint)
- ✅ **Compliance**: NIST CSF 2.0, FFIEC, PCI DSS 4.0 alignment
- ✅ **Audit-Ready**: Evidence generation for compliance audits

#### 7. **Unique Advantages of Contrast**
- ✅ **Runtime-Aware Prioritization**: Only Contrast can prioritize vulnerabilities based on actual runtime usage (via IAST)
- ✅ **Unified Platform**: Single platform for IAST, RASP, SCA, SAST, SBOM reduces tool sprawl
- ✅ **Application Context**: 115 applications already monitored with runtime data
- ✅ **Route Coverage Analysis**: `get_application_route_coverage_by_app_id` provides unique application coverage insights

---

## Current Standardization Status (Per JARVIS Framework)

### Migration Strategy

**Status:** ⏳ **Migrating to Contrast OSS (Conditional Retention)**

**Standardization Decision:** Per [Contrast Security Standardization - Confluence Page 555286814](https://candescentco.atlassian.net/wiki/spaces/APPSEC/pages/555286814):

- ✅ **Application-level SCA**: Migrating to Contrast OSS
- ✅ **Component Inventory Management**: Migrating to Contrast OSS
- ✅ **Policy Enforcement**: Migrating to Contrast OSS
- ✅ **Risk Assessment**: Migrating to Contrast OSS
- ✅ **SBOM Generation**: Migrating to Contrast OSS

**Conditional Retention of BlackDuck:**
- **Retain if**: Deep binary/container image layer scanning is specifically required
- **Retain if**: Binary scanning beyond application code is needed
- **Replace if**: Only application-level SCA is needed

**Migration Timeline:**
- **Current Phase**: Planning phase
- **Pilot Program**: Planning phase
- **Target**: Phased migration by end of 2026

### Tool Standardization Matrix

| Capability | BlackDuck | Contrast OSS | Status |
|------------|-----------|---------------|--------|
| Application-level SCA | ✅ | ✅ | ⏳ Migrating to Contrast |
| Binary/Container Scanning | ✅ | ⚠️ Limited | ⏳ Conditional retention |
| SBOM Generation | ✅ (SPDX, CycloneDX) | ✅ (SPDX, CycloneDX) | ⏳ Migrating to Contrast |
| License Compliance | ✅ | ✅ | ⏳ Migrating to Contrast |
| Vulnerability Detection | ✅ | ✅ | ⏳ Migrating to Contrast |
| Runtime-Aware Prioritization | ❌ | ✅ | ✅ Contrast advantage |
| Unified Platform (IAST/RASP/SCA/SAST) | ❌ | ✅ | ✅ Contrast advantage |

---

## How Contrast Facilitates BlackDuck Services

### 1. **Unified Security Platform**

**BlackDuck Approach:**
- Separate SCA tool
- Requires integration with other security tools (SAST, IAST, RASP)
- Multiple dashboards and workflows

**Contrast Approach:**
- Single unified platform for IAST, RASP, SCA, SAST, SBOM
- Unified dashboard and workflow
- Reduced tool sprawl and complexity

**Facilitation:**
- Contrast provides the same SCA capabilities as BlackDuck
- Plus additional capabilities (IAST, RASP) that BlackDuck doesn't provide
- Single integration point instead of multiple tools

### 2. **Runtime-Aware Prioritization**

**BlackDuck Approach:**
- Static analysis only
- Cannot determine if vulnerable components are actually used at runtime
- May generate false positives for unused dependencies

**Contrast Approach:**
- Runtime-aware prioritization through IAST integration
- Knows which libraries are actually used at runtime
- Prioritizes vulnerabilities based on actual application behavior

**Facilitation:**
- More accurate vulnerability prioritization
- Reduced false positives
- Better risk assessment based on actual usage

### 3. **Application Context Integration**

**BlackDuck Approach:**
- Scans dependencies in isolation
- No visibility into application runtime behavior
- Generic vulnerability reporting

**Contrast Approach:**
- Integrates SCA with application runtime data
- Route coverage analysis (`get_application_route_coverage_by_app_id`)
- Application-specific vulnerability context

**Facilitation:**
- More contextual vulnerability reporting
- Better understanding of actual risk
- Application-specific remediation guidance

### 4. **JARVIS Framework Integration**

**BlackDuck Approach:**
- Direct API integration (during transition)
- Separate integration guide
- Manual correlation with other security tools

**Contrast Approach:**
- 28 MCP tools available via JARVIS framework
- Unified security review via `jarvis_unified_security_review`
- Automatic correlation with GitHub, JIRA, and other tools
- M365-compatible reporting

**Facilitation:**
- Automated security workflows
- Unified reporting across tools
- Compliance-ready evidence generation
- Executive reporting in M365 formats

### 5. **Compliance & Audit Readiness**

**BlackDuck Approach:**
- Generates compliance reports
- License compliance tracking
- Vulnerability reports

**Contrast Approach:**
- NIST CSF 2.0 compatible
- FFIEC audit-ready data formats
- PCI DSS 4.0 alignment
- Evidence Control Registry (ECR) integration
- Executive reporting capabilities

**Facilitation:**
- Better compliance integration with JARVIS framework
- Automated evidence collection and validation
- Audit-ready reporting
- Framework-aligned controls

---

## Use Cases: How Contrast Facilitates BlackDuck Services

### Use Case 1: Dependency Vulnerability Scanning

**BlackDuck Workflow:**
1. Scan application dependencies
2. Identify vulnerabilities
3. Generate report
4. Manually prioritize based on severity

**Contrast Workflow:**
1. Scan application dependencies (Contrast OSS)
2. Identify vulnerabilities
3. **Runtime-aware prioritization** (IAST integration)
4. Generate prioritized report with actual usage context
5. Automated JIRA ticket creation via JARVIS

**Facilitation:** Contrast provides the same scanning capability plus runtime context for better prioritization.

### Use Case 2: SBOM Generation

**BlackDuck Workflow:**
1. Generate SBOM (SPDX or CycloneDX)
2. Export SBOM file
3. Manual distribution to stakeholders

**Contrast Workflow:**
1. Generate SBOM (Contrast OSS - SPDX or CycloneDX)
2. Access via MCP tools or API
3. **Automated SBOM distribution** via JARVIS workflows
4. **Evidence registration** in JARVIS ECR for compliance

**Facilitation:** Contrast provides the same SBOM generation plus automated workflow integration.

### Use Case 3: License Compliance

**BlackDuck Workflow:**
1. Scan for open source licenses
2. Identify license conflicts
3. Generate compliance report
4. Manual policy enforcement

**Contrast Workflow:**
1. Scan for open source licenses (Contrast OSS)
2. Identify license conflicts
3. **Automated policy enforcement** via CI/CD integration
4. **Compliance reporting** via JARVIS with framework alignment

**Facilitation:** Contrast provides the same license scanning plus automated enforcement and compliance integration.

### Use Case 4: Unified Security Review

**BlackDuck Workflow:**
1. Run BlackDuck SCA scan
2. Run separate SAST tool
3. Run separate IAST tool
4. Manually correlate results
5. Generate unified report

**Contrast Workflow:**
1. Run Contrast unified security review (`jarvis_unified_security_review`)
2. **Automatic correlation** of SCA, SAST, IAST, RASP findings
3. **Cross-tool analysis** via `jarvis_correlate_security_findings`
4. **Automated unified report** generation (M365 formats)

**Facilitation:** Contrast provides unified platform eliminating need for manual correlation.

---

## Key Differences & Considerations

### Where BlackDuck May Still Be Needed

1. **Deep Binary/Container Scanning**
   - BlackDuck: Advanced binary analysis and container image layer scanning
   - Contrast: Focuses on application-level scanning
   - **Decision**: Conditional retention for binary/container scanning if required

2. **Snippet Detection**
   - BlackDuck: Advanced snippet analysis for copied code
   - Contrast: May have limitations for snippet detection
   - **Decision**: Evaluate based on specific use cases

3. **On-Premises Deployment**
   - BlackDuck: Full on-premises support
   - Contrast: Primarily SaaS (verify on-premises options)
   - **Decision**: Verify Contrast deployment options for air-gapped environments

### Where Contrast Provides Advantages

1. **Runtime-Aware Prioritization**
   - Only Contrast can prioritize based on actual runtime usage
   - Reduces false positives significantly

2. **Unified Platform**
   - Single platform for IAST, RASP, SCA, SAST, SBOM
   - Reduces tool sprawl and complexity

3. **JARVIS Integration**
   - 28 MCP tools available
   - Automated workflows and reporting
   - Compliance-ready evidence generation

4. **Application Context**
   - Route coverage analysis
   - Application-specific vulnerability context
   - Better remediation guidance

---

## Recommendations

### For Application-Level SCA
✅ **Migrate to Contrast OSS** - Provides equivalent capabilities plus runtime-aware prioritization

### For Binary/Container Scanning
⚠️ **Conditional Retention of BlackDuck** - Retain if deep binary/container scanning is specifically required

### For Unified Security Platform
✅ **Standardize on Contrast** - Single platform reduces complexity and provides better integration

### For Compliance & Audit
✅ **Use Contrast with JARVIS** - Better compliance integration and automated evidence generation

---

## Conclusion

**Polaris BlackDuck** provides comprehensive SCA capabilities including dependency scanning, vulnerability detection, license compliance, and SBOM generation. **Contrast Security** can facilitate and replace most of these services through **Contrast OSS**, with the added advantages of:

1. **Runtime-aware prioritization** (unique to Contrast)
2. **Unified platform** (IAST, RASP, SCA, SAST, SBOM)
3. **JARVIS framework integration** (28 MCP tools, automated workflows)
4. **Application context** (route coverage, actual usage data)
5. **Compliance integration** (NIST CSF 2.0, FFIEC, PCI DSS 4.0)

**Conditional retention of BlackDuck** is recommended only for deep binary/container scanning scenarios where Contrast OSS may have limitations.

The standardization strategy aligns with reducing tool sprawl while maintaining comprehensive security coverage, with Contrast providing a unified platform that facilitates all BlackDuck SCA services plus additional capabilities (IAST, RASP) that BlackDuck doesn't provide.

---

## References

- **Contrast Security Standardization**: [Confluence Page 555286814](https://candescentco.atlassian.net/wiki/spaces/APPSEC/pages/555286814)
- **Contrast MCP Server**: `contrast-mcp-server/mcp-contrast.jar`
- **Contrast PAI Context**: `Integrations/PAI/Context/Work/contrast-security.md`
- **MCP Topology**: `config/mcp_topology.yaml`
- **JARVIS Unified Security Review**: `jarvis_unified_security_review` tool
- **JARVIS Correlate Security Findings**: `jarvis_correlate_security_findings` tool

---

**Last Updated:** 2026-01-18
**Framework:** JARVIS
**Compliance:** NIST CSF 2.0, FFIEC, PCI DSS 4.0
