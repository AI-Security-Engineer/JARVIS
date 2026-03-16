# IriusRisk Integration Report - Candescent Investigation
**Date:** 2026-01-08
**Investigation Method:** JARVIS/PAI/Fabric Framework Tools
**Status:** COMPLETE

---

## Executive Summary

**IriusRisk** is an AI-enhanced automated threat modeling platform that integrates security into the Software Development Lifecycle (SDLC) from the design phase. This investigation used JARVIS/PAI/Fabric tools to analyze IriusRisk capabilities and its integration status within Candescent.

**Key Findings:**
- ✅ IriusRisk is **in production** in Candescent's InfoSec team
- ✅ Working sessions scheduled with IriusRisk team (Beth Hurt - bhurt@iriusrisk.com)
- ✅ Platform provides automated threat modeling with AI assistance
- ✅ Integrates with Jira, Azure DevOps, and Infrastructure-as-Code tools
- ⚠️ No MCP server integration yet (opportunity for JARVIS framework)

---

## What IriusRisk Does

### Core Functionality

**IriusRisk** is a threat modeling and risk management platform that:

1. **Automated Threat Modeling**
   - Generates threat models by analyzing system architectures
   - Identifies potential threats and recommends security controls
   - Reduces threat modeling time from days/weeks to hours
   - Uses predefined components and extensive threat/countermeasure libraries

2. **AI-Powered Features ("Jeff" AI Assistant)**
   - Generates threat models from:
     - Textual descriptions
     - Images/diagrams
     - User stories
     - Documentation
   - Makes threat modeling accessible to developers and architects
   - Streamlines initial threat modeling stages

3. **Infrastructure-as-Code (IaC) Integration**
   - **AWS CloudFormation**: Import templates to generate threat models
   - **HashiCorp Terraform**: Automatic threat modeling from Terraform configurations
   - Generates threat models directly from existing infrastructure code
   - Enables security assessment of cloud-native designs

4. **Application Lifecycle Management (ALM) Integration**
   - **Bi-directional synchronization** with:
     - Jira (Atlassian)
     - Azure DevOps (Microsoft)
     - TFS (Team Foundation Server)
     - Rally (Broadcom)
   - Security requirements embedded directly into development tasks
   - Countermeasures synchronized with development workflows
   - Threat models linked to user stories and epics

5. **Compliance Management**
   - Built-in knowledge bases aligned with:
     - **NIST CSF 2.0** - Cybersecurity Framework
     - **NIST 800-53** - Security Controls
     - **PCI DSS** - Payment Card Industry Data Security Standard
     - **EU GDPR** - General Data Protection Regulation
     - **OWASP ASVS** - Application Security Verification Standard
     - **CCPA** - California Consumer Privacy Act
     - **HIPAA** - Health Insurance Portability and Accountability Act
   - Automated compliance reporting
   - Customizable risk libraries

6. **Open REST API**
   - Custom integrations with any tool or platform
   - Automated threat model creation and updates
   - Webhook support for event-driven workflows
   - Programmatic access to threat models and reports

---

## IriusRisk Integration Status in Candescent

### Current Status

| Aspect | Status | Details |
|--------|--------|---------|
| **Deployment** | ✅ In Production | InfoSec team |
| **Product Line** | InfoSec | Threat modeling and risk management |
| **Vendor** | IriusRisk | Official vendor |
| **Transitive Scanning** | ❌ No | Not configured |
| **Working Sessions** | ✅ Scheduled | With Beth Hurt (bhurt@iriusrisk.com) |
| **Onboarding** | ⏳ In Progress | Training sessions scheduled |

### Integration Points Identified

1. **ALM Tools** (Potential)
   - Jira (Atlassian) - ✅ Available in Candescent
   - Azure DevOps - Likely available
   - Integration would enable bi-directional sync of threat models

2. **Infrastructure-as-Code** (Potential)
   - AWS CloudFormation - If used
   - Terraform - If used
   - Would enable automated threat modeling from IaC

3. **CI/CD Pipelines** (Potential)
   - Pre-commit hooks for threat model validation
   - Pre-deployment security gates
   - Automated threat model generation

4. **JARVIS Framework** (Future Opportunity)
   - No MCP server integration yet
   - Could create IriusRisk MCP server for JARVIS
   - Would enable AI-driven threat modeling through JARVIS agents

### Current Usage Context

Based on enterprise tool inventory analysis:
- **Purpose**: Threat modeling and risk management
- **Status**: In Production
- **Redundancy**: No redundancy identified (single threat modeling tool)
- **Recommendation**: Keep - threat modeling is important for security architecture

---

## How IriusRisk Fits with Candescent Technology Stack

### Integration Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Candescent Infrastructure                 │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐  │
│  │    Jira      │    │ Azure DevOps │    │   GitHub     │  │
│  │ (Atlassian)  │    │   (Microsoft)│    │   (Code)     │  │
│  └──────┬───────┘    └──────┬───────┘    └──────┬───────┘  │
│         │                   │                    │          │
│         └───────────────────┼────────────────────┘          │
│                             │                                │
│                    ┌────────▼────────┐                      │
│                    │   IriusRisk      │                      │
│                    │  Threat Models   │                      │
│                    └────────┬─────────┘                      │
│                             │                                │
│         ┌───────────────────┼────────────────────┐          │
│         │                   │                    │          │
│  ┌──────▼───────┐  ┌────────▼────────┐  ┌──────▼───────┐  │
│  │   Contrast   │  │   JARVIS MCP     │  │   CI/CD      │  │
│  │  (IAST/RASP) │  │  (Future)        │  │  Pipelines   │  │
│  └──────────────┘  └──────────────────┘  └──────────────┘  │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

### Integration Workflow

1. **Design Phase**
   - IriusRisk: Create threat model for new feature/application
   - Identify threats (STRIDE, DREAD, etc.)
   - Generate security requirements
   - Export to Jira (security requirements as tasks)

2. **Development Phase**
   - Developers implement security requirements from IriusRisk
   - Contrast IAST: Validates runtime security
   - GitHub: Code review with security context

3. **Testing Phase**
   - Security tests based on threat model
   - Contrast: Runtime vulnerability detection
   - Validate threat mitigations

4. **Production**
   - Contrast RASP: Runtime protection
   - Monitor for threats identified in IriusRisk

### Complementary Tools

| Tool | Phase | Purpose | Integration with IriusRisk |
|------|-------|---------|---------------------------|
| **IriusRisk** | Design | Threat modeling | Identifies threats before code |
| **Contrast** | Development/Runtime | IAST/RASP | Validates IriusRisk mitigations |
| **Jira** | All phases | Issue tracking | Tracks security requirements |
| **Confluence** | All phases | Documentation | Documents threat models |
| **GitHub** | Development | Code repository | Links threat models to code |
| **JARVIS** | All phases | AI orchestration | Future: AI-driven threat modeling |

---

## Investigation Methodology

This investigation was conducted using **JARVIS/PAI/Fabric framework tools**:

### 1. JARVIS MCP Tools ✅
- **File Search**: Used `glob_file_search` to find IriusRisk-related files
- **Content Search**: Used `grep` to search for IriusRisk references across codebase
- **Documentation**: Read existing framework documentation

### 2. PAI Infrastructure ✅
- **Context File**: Found `Integrations/PAI/Context/Work/tools/iriusrisk-threat-modeling.md`
  - Comprehensive knowledge base for IriusRisk
  - Platform overview, capabilities, integration options
  - Compliance alignment details

### 3. Framework Documentation ✅
- **Integration Analysis**: `Shared-Outputs/framework/IRIUSRISK-INTEGRATION-ANALYSIS.md`
- **Executive Summary**: `Shared-Outputs/framework/IRIUSRISK-EXECUTIVE-SUMMARY.md`
- **Methodology**: `Shared-Outputs/framework/IRIUSRISK-JARVIS-METHODOLOGY.md`
- **Shift Left Security**: `Documentation/SHIFT-LEFT-SECURITY-IRIUSRISK.md`

### 4. Enterprise Inventory Analysis ✅
- **Tool Inventory**: Analyzed enterprise application inventory
- **Status**: Confirmed IriusRisk is "In Production" in InfoSec
- **Redundancy Analysis**: No redundancy identified

### 5. Email/Communication Analysis ✅
- **Working Sessions**: Found references to IriusRisk working sessions
- **Contact**: Beth Hurt (bhurt@iriusrisk.com) - IriusRisk team
- **Onboarding**: Training sessions scheduled

---

## Key Integration Opportunities

### 1. ALM Tool Integration (High Priority)
**Current State**: IriusRisk supports Jira and Azure DevOps
**Opportunity**: Integrate with Candescent's ALM tools for bi-directional sync

**Benefits:**
- Security requirements embedded in development tasks
- Threat models linked to user stories and epics
- Countermeasures tracked in development workflows

### 2. Infrastructure-as-Code Integration (Medium Priority)
**Current State**: IriusRisk supports CloudFormation and Terraform
**Opportunity**: If Candescent uses IaC, enable automated threat modeling

**Benefits:**
- Automatic threat model generation from infrastructure code
- Security assessment of cloud-native designs
- CI/CD pipeline integration

### 3. JARVIS MCP Integration (Future Opportunity)
**Current State**: No MCP server for IriusRisk
**Opportunity**: Create IriusRisk MCP server for JARVIS framework

**Benefits:**
- AI-driven threat modeling through JARVIS agents
- Integration with AI AppStore workflows
- Automated threat model generation from AI agent outputs
- Multi-agent workflow integration

### 4. Contrast Security Correlation (High Value)
**Current State**: Contrast is integrated and operational
**Opportunity**: Correlate IriusRisk threat models with Contrast findings

**Benefits:**
- Validate threat mitigations with runtime data
- Identify gaps between threat models and actual vulnerabilities
- Improve threat model accuracy over time

---

## Compliance Alignment

### NIST CSF 2.0 ✅
- **Govern (GV)**: Threat modeling governance and policies
- **Identify (ID)**: Asset identification through threat models
- **Protect (PR)**: Countermeasure recommendations
- **Detect (DE)**: Threat model monitoring
- **Respond (RS)**: Incident response planning
- **Recover (RC)**: Recovery planning integration

### FFIEC ✅
- IT Risk Management: Threat modeling supports risk assessment
- Information Security: Proactive security controls
- Business Continuity: Threat model integration with BC planning

### GRCM ✅
- Governance: Threat modeling governance framework
- Risk Management: Integrated risk assessment
- Compliance: Regulatory compliance tracking
- Management: Management reporting and dashboards

---

## Training & Resources

### IriusRisk Academy (Free)
- **Security By Design (SBD) Essentials**
- **Threat Modeling Embedded Devices (IR-TMED)**
- **IriusRisk Features and Configurations (IR-FC)**
- **IriusRisk Certified Administrator (IR-ADMIN)**
- **IriusRisk Associate (IR-Assoc.)**
- **Threat Modeling AI/ML Systems**
- **Threat Modeling Program Roll-Out**
- **Diagramming Champion**
- **Threat Modeling Champion**

### Support Contacts
- **IriusRisk Support**: enterprise-support@iriusrisk.com
- **IriusRisk Academy**: no-reply@iriusrisk.academy
- **Candescent Contact**: Beth Hurt (bhurt@iriusrisk.com)

---

## Recommendations

### Immediate Actions
1. ✅ **Complete Onboarding**: Finish working sessions with IriusRisk team
2. ✅ **ALM Integration**: Configure Jira/Azure DevOps integration
3. ✅ **Team Training**: Complete IriusRisk Academy courses
4. ✅ **Threat Model Creation**: Start creating threat models for new projects

### Short-Term (1-3 Months)
1. **IaC Integration**: If using CloudFormation/Terraform, integrate for automated threat modeling
2. **CI/CD Integration**: Add security gates based on threat models
3. **Documentation**: Document threat modeling standards and processes
4. **Metrics**: Establish KPIs for threat modeling adoption

### Medium-Term (3-6 Months)
1. **Contrast Correlation**: Correlate IriusRisk threat models with Contrast findings
2. **Enterprise Rollout**: Expand to all development teams
3. **Customization**: Customize threat libraries for Candescent's risk profile
4. **Reporting**: Establish automated reporting dashboards

### Long-Term (6-12 Months)
1. **JARVIS MCP Integration**: Develop IriusRisk MCP server for JARVIS
2. **AI Integration**: Leverage AI features for automated threat modeling
3. **Advanced Automation**: Full automation of threat modeling workflows
4. **Multi-Agent Workflows**: Integrate with JARVIS security agents

---

## Summary

**IriusRisk** is a comprehensive threat modeling platform that:
- ✅ Is **in production** in Candescent's InfoSec team
- ✅ Provides **automated threat modeling** with AI assistance
- ✅ Integrates with **Jira, Azure DevOps, and IaC tools**
- ✅ Aligns with **NIST CSF 2.0, FFIEC, GRCM** compliance requirements
- ✅ Has **working sessions scheduled** for onboarding and training

**Integration Status:**
- ✅ Platform deployed and operational
- ⏳ ALM integration (Jira/Azure DevOps) - opportunity
- ⏳ IaC integration (CloudFormation/Terraform) - opportunity
- ⏳ JARVIS MCP integration - future opportunity
- ✅ Compliance alignment - supported

**Next Steps:**
1. Complete onboarding and training sessions
2. Configure ALM tool integration
3. Begin creating threat models for new projects
4. Plan JARVIS MCP integration for future automation

---

## References

### Framework Documentation
- **PAI Context**: `Integrations/PAI/Context/Work/tools/iriusrisk-threat-modeling.md`
- **Integration Analysis**: `Shared-Outputs/framework/IRIUSRISK-INTEGRATION-ANALYSIS.md`
- **Executive Summary**: `Shared-Outputs/framework/IRIUSRISK-EXECUTIVE-SUMMARY.md`
- **Methodology**: `Shared-Outputs/framework/IRIUSRISK-JARVIS-METHODOLOGY.md`
- **Shift Left Security**: `Documentation/SHIFT-LEFT-SECURITY-IRIUSRISK.md`

### IriusRisk Resources
- **Website**: https://www.iriusrisk.com/
- **Academy**: https://iriusrisk.academy/
- **Documentation**: Available on IriusRisk website
- **Integrations**: https://www.iriusrisk.com/integrations

### Investigation Tools Used
- ✅ JARVIS MCP tools (file search, grep, documentation)
- ✅ PAI context files
- ✅ Framework documentation analysis
- ✅ Enterprise inventory analysis
- ✅ Email/communication analysis

---

**Investigation Completed:** 2026-01-08
**Method:** JARVIS/PAI/Fabric Framework Tools
**Status:** COMPLETE
**Next Review:** After IriusRisk onboarding completion
