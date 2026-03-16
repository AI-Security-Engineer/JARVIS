---
name: jarvis-compliance-validator
description: Validate code and systems against NIST CSF 2.0, FFIEC, ASVS, and MASVS frameworks using JARVIS Framework. Use when performing security assessments, compliance reviews, pre-deployment validation, or audit preparation.
---

# JARVIS Compliance Validator Skill

Validates code and systems against regulatory frameworks using the JARVIS Framework.

## When to Use

- Security assessments
- Compliance reviews
- Pre-deployment validation
- Audit preparation
- Control validation
- Evidence collection

## Instructions

### Step 1: Run Capability Discovery

Before starting validation, run capability discovery to check for existing JARVIS tools:

```bash
python3 Automation/capability-discovery.py --format json --output .cursor/capability-report.json
```

### Step 2: Use JARVIS MCP Tools

Use JARVIS MCP tools for compliance validation:

1. **Control Validation**: Use `jarvis_control_validate` to validate specific controls
2. **Evidence Collection**: Use `jarvis_ecr_register_evidence` to register evidence in ECR
3. **Compliance Scoring**: Use `jarvis_compliance_score` to calculate compliance metrics
4. **Drift Detection**: Use `jarvis_drift_detect` to detect compliance drift

### Step 3: Framework-Specific Validation

**NIST CSF 2.0**:
- Use `jarvis_control_validate` with control IDs like `NIST-CSF-2.0-GV.OC-01`
- Register evidence using `jarvis_ecr_register_evidence` with framework `NIST-CSF-2.0`

**FFIEC**:
- Validate against FFIEC Information Security Booklet requirements
- Register evidence with framework `FFIEC`

**OWASP ASVS**:
- Validate against ASVS requirements (V1-V14) at appropriate level (L1/L2/L3)
- Use control IDs like `OWASP-ASVS-V1.1.1`
- Register evidence with framework `OWASP-ASVS`

**OWASP MASVS**:
- Validate against MASVS control groups (STORAGE, CRYPTO, AUTH, NETWORK, PLATFORM, CODE, RESILIENCE, PRIVACY)
- Use control IDs like `OWASP-MASVS-STORAGE-1`
- Register evidence with framework `OWASP-MASVS`

### Step 4: Generate Compliance Report

Generate comprehensive compliance reports using JARVIS tools:

- Use `jarvis_compliance_score` for metrics
- Use `jarvis_evidence_trace` for evidence traceability
- Use `jarvis_create_compliant_documentation` for documentation

## Best Practices

1. **Framework-First**: Always check for existing JARVIS MCP tools before creating new functionality
2. **Evidence Collection**: Register all evidence in ECR for audit trail
3. **Project Organization**: Save project files to `~/Cursor_Projects/Projects/{Project-Name}/`
4. **Documentation**: Document validation results in project documentation

## Resources

- **JARVIS MCP Tools**: `jarvis-mcp-server/`
- **Compliance Checklists**: `Integrations/mcp-orchestration-engine/skills/compliance-validation/`
- **Capability Discovery**: `Automation/capability-discovery.py`
- **Documentation**: `Documentation/CURSOR-2.4-FEATURES.md`
