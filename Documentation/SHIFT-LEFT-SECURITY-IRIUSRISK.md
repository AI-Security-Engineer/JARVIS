# Shift Left Security & IriusRisk Integration

**Last Updated:** 2026-01-08
**Status:** Active Implementation

---

## What is "Shift Left"?

**"Shift Left"** is a security and development practice that moves security activities earlier in the Software Development Lifecycle (SDLC). Instead of finding and fixing security issues after code is written (or worse, after deployment), you identify and address them during design, planning, and development phases.

### Traditional Approach (Shift Right)
```
Design → Development → Testing → Security Review → Production
                                    ↑
                            Security finds issues here
                            (expensive to fix)
```

### Shift Left Approach
```
Design → Development → Testing → Production
 ↑              ↑         ↑
Security      Security  Security
(review)      (scan)    (test)
```

### Key Benefits

1. **Cost Reduction**: Fixing issues early is 10-100x cheaper than fixing in production
2. **Faster Delivery**: Fewer security blockers at the end of the cycle
3. **Better Quality**: Security is built-in, not bolted-on
4. **Reduced Risk**: Vulnerabilities are caught before they reach production
5. **Developer Education**: Developers learn secure coding practices as they code

---

## IriusRisk: Threat Modeling Platform

**IriusRisk** is a threat modeling and risk management platform that enables organizations to:

- **Create threat models** for applications and systems
- **Identify security risks** during design phase
- **Generate security requirements** automatically
- **Track remediation** of identified threats
- **Integrate with SDLC tools** (Jira, Confluence, CI/CD)

### Current Status in Your Organization

- **Status**: In Production (InfoSec)
- **Vendor**: IriusRisk
- **Purpose**: Threat modeling and risk management
- **Integration**: Working sessions scheduled with IriusRisk team

---

## How IriusRisk Enables Shift Left

### 1. **Design Phase Integration**

**Traditional**: Security review happens after architecture is finalized
**With IriusRisk**: Threat modeling happens during design phase

**Workflow:**
```
Architecture Design → IriusRisk Threat Model → Security Requirements → Development
                         ↑
                    Identify threats early
                    Generate countermeasures
                    Define security controls
```

### 2. **Automated Security Requirements**

IriusRisk can automatically generate:
- Security requirements based on threat models
- Security test cases
- Compliance mappings (NIST CSF 2.0, FFIEC, etc.)
- Risk assessments

### 3. **Integration with Development Tools**

IriusRisk integrates with:
- **Jira**: Create tickets for security requirements
- **Confluence**: Document threat models and security decisions
- **CI/CD**: Trigger security checks based on threat model findings
- **GitHub**: Link threat models to repositories

---

## IriusRisk + Your Existing Security Stack

### Complementary Tools

| Tool | Phase | Purpose | How IriusRisk Complements |
|------|-------|---------|---------------------------|
| **IriusRisk** | Design | Threat modeling | Identifies threats before code is written |
| **Contrast** | Development/Runtime | IAST/RASP | Validates that threats from IriusRisk are mitigated |
| **GitHub** | Development | Code repository | Links threat models to code |
| **Jira** | All phases | Issue tracking | Tracks security requirements from threat models |
| **Confluence** | All phases | Documentation | Documents threat models and security decisions |

### Integrated Workflow

```
1. DESIGN PHASE
   └─> IriusRisk: Create threat model
       └─> Identify threats (STRIDE, DREAD, etc.)
       └─> Generate security requirements
       └─> Export to Jira (security requirements)
       └─> Document in Confluence

2. DEVELOPMENT PHASE
   └─> Developers implement security requirements
       └─> Contrast IAST: Validates runtime security
       └─> GitHub: Code review with security context

3. TESTING PHASE
   └─> Security tests based on threat model
       └─> Contrast: Runtime vulnerability detection
       └─> Validate threat mitigations

4. PRODUCTION
   └─> Contrast RASP: Runtime protection
       └─> Monitor for threats identified in IriusRisk
```

---

## Shift Left Implementation Strategy

### Phase 1: Threat Modeling (IriusRisk)
**When**: Design phase, before development starts
**What**:
- Create threat models for new features/applications
- Identify security threats early
- Generate security requirements
- Document in Confluence

**Tools**: IriusRisk, Confluence, Jira

### Phase 2: Secure Development (Contrast IAST)
**When**: During development
**What**:
- Developers write code with security requirements from IriusRisk
- Contrast IAST validates security in real-time
- Catches vulnerabilities as code is written

**Tools**: Contrast, GitHub, IDE integrations

### Phase 3: CI/CD Integration (Shift Left Automation)
**When**: Every commit/PR
**What**:
- Automated security scans
- Threat model validation
- Security requirement checks

**Tools**: Contrast, GitHub Actions, CI/CD pipelines

### Phase 4: Runtime Protection (Contrast RASP)
**When**: Production
**What**:
- Runtime Application Self-Protection
- Monitor for threats identified in threat models
- Block attacks in real-time

**Tools**: Contrast RASP

---

## Integration with JARVIS Framework

### Current Capabilities

Your JARVIS framework already supports:

1. **Confluence Integration**:
   - `atlassian_get_confluence_page` - Retrieve threat model documentation
   - `atlassian_create_confluence_page` - Document threat models
   - `jarvis_extract_confluence_page` - Extract IriusRisk documentation

2. **Jira Integration**:
   - `atlassian_create_jira_issue` - Create security requirement tickets
   - `atlassian_update_jira_issue` - Track remediation

3. **Contrast Integration**:
   - 28 MCP tools for vulnerability management
   - Unified security review capabilities
   - Correlation with threat models

4. **GitHub Integration**:
   - Repository management
   - Security scanning
   - Link threat models to code

### Potential IriusRisk Integration

**Future Enhancement**: Create IriusRisk MCP server integration

**Benefits**:
- Programmatic threat model creation
- Automated security requirement generation
- Integration with JARVIS unified security review
- Threat model → Contrast vulnerability correlation

---

## Best Practices for Shift Left with IriusRisk

### 1. **Start Early**
- Create threat models during design phase
- Don't wait until development starts
- Include security team in architecture discussions

### 2. **Make It Part of the Process**
- Require threat models for all new features
- Integrate into sprint planning
- Make it a gate for development approval

### 3. **Link to Implementation**
- Connect threat models to code repositories
- Link security requirements to Jira tickets
- Track remediation in IriusRisk

### 4. **Validate Continuously**
- Use Contrast to validate threat mitigations
- Run security tests based on threat models
- Monitor runtime for identified threats

### 5. **Document Everything**
- Document threat models in Confluence
- Track decisions and rationale
- Maintain audit trail for compliance

---

## Compliance & Standards

### NIST CSF 2.0 Mapping

- **GV.OC-01**: Asset management (threat model inventory)
- **GV.RM-01**: Risk management (threat modeling)
- **PR.AC-01**: Access controls (threat model requirements)
- **PR.DS-01**: Data security (threat model controls)
- **DE.AE-01**: Security monitoring (threat model validation)

### FFIEC Compliance

- **Threat Modeling**: Required for secure SDLC
- **Risk Assessment**: IriusRisk provides structured risk analysis
- **Documentation**: Confluence integration for audit trails
- **Remediation Tracking**: Jira integration for compliance reporting

---

## Next Steps

### Immediate Actions

1. **IriusRisk Onboarding**: Complete working sessions with IriusRisk team
2. **Threat Model Creation**: Start creating threat models for new projects
3. **Integration Setup**: Configure IriusRisk → Jira → Confluence workflows
4. **Team Training**: Train development teams on threat modeling

### Future Enhancements

1. **IriusRisk MCP Integration**: Create MCP server for programmatic access
2. **Automated Correlation**: Link IriusRisk threat models to Contrast findings
3. **Unified Dashboard**: Combine IriusRisk, Contrast, and other tools in JARVIS
4. **CI/CD Integration**: Automate threat model validation in pipelines

---

## Resources

- **IriusRisk Documentation**: https://docs.iriusrisk.com
- **IriusRisk Academy**: Training and certification
- **Support**: enterprise-support@iriusrisk.com
- **Working Sessions**: Scheduled with Beth Hurt (bhurt@iriusrisk.com)

---

## Summary

**Shift Left** means finding and fixing security issues early in the SDLC, which is 10-100x cheaper and more effective than fixing in production.

**IriusRisk** enables shift left by:
- Identifying threats during design phase
- Generating security requirements automatically
- Integrating with your development tools (Jira, Confluence, GitHub)
- Providing structured threat modeling and risk management

**Integration with Your Stack**:
- IriusRisk (Design) → Contrast (Development/Runtime) → GitHub (Code) → Jira (Tracking) → Confluence (Documentation)

This creates a complete shift-left security workflow from design to production.

---

**Maintained By:** JARVIS Framework
**Related Tools:** IriusRisk, Contrast, Jira, Confluence, GitHub
**Compliance:** NIST CSF 2.0, FFIEC
