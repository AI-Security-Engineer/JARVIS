# Epistemic Status JSON Schema + High-Token / Large-Context Operation Implementation

**Date:** 2025-12-12
**Status:** ✅ **IMPLEMENTATION COMPLETE**
**Version:** 1.0.0

---

## Executive Summary

Implemented a comprehensive control plane for JARVIS that includes:
1. ✅ **Epistemic Status JSON Schema** - Machine-validated output contract to mitigate hallucinations
2. ✅ **Agent Report Schema** - Multi-agent/multi-model execution contracts
3. ✅ **Policy Layer** - Per-tool permissions, scopes, approval gates
4. ✅ **Capability Aliases** - Abstract capability names mapped to MCP tools
5. ✅ **Validation Script** - Runtime schema validation with enforcement rules
6. ✅ **Example Outputs** - High and low confidence scenarios for CI validation

---

## What Was Created

### 1. Directory Structure

```
JARVIS/
├── schemas/
│   ├── epistemic_status.schema.json      # Main epistemic status schema
│   ├── agent_report.schema.json          # Agent report schema
│   └── README.md                          # Schema documentation
├── config/
│   ├── policy.yaml                        # Tool policy controls
│   ├── capability-aliases.yaml           # Capability → tool mappings
│   └── README.md                          # Policy documentation
├── scripts/
│   └── validate_agent_output.py          # Schema validation script
└── runtime/
    ├── approvals/                         # Approval artifacts
    ├── evidence/                          # Evidence artifacts
    ├── audit/                             # Audit logs
    ├── decisions/                         # Decision records
    └── examples/                          # Example outputs
        ├── epistemic_status_example_high_confidence.json
        ├── epistemic_status_example_low_confidence.json
        └── agent_report_example.json
```

### 2. Epistemic Status Schema (`schemas/epistemic_status.schema.json`)

**Purpose:** Strict, machine-validated output contract that separates:
- What is **known** (observed)
- What is **verified** (with evidence)
- What is **assumed** (with rationale)
- What is **unknown** (explicitly flagged)
- How to **validate** unknowns (actionable plan)

**Key Components:**
- `session`: Agent ID, model ID, timestamp, profile, capabilities used
- `epistemic_status`: Known facts, verified claims, assumptions, unknowns, validation plan, boundaries
- `confidence`: Score (0.0-1.0), level (low/medium/high), rationale, drivers
- `safety`: Risk level, requires approval, blocked reason, hallucination risk

**Enforcement Rules (Implemented in Validator):**
1. External/tool behavior claims must have evidence or be marked as assumption
2. Blocking unknowns or high-risk unknowns require approval
3. Low confidence (< 0.70) requires hallucination risk assessment and validation plan

### 3. Agent Report Schema (`schemas/agent_report.schema.json`)

**Purpose:** Standard contract for multi-agent/multi-model execution results.

**Key Components:**
- `findings`: Summary, details, evidence references
- `risk_flags`: Severity, description, mitigation
- `recommendation`: Action, rationale, alternatives
- `confidence_score`: 0.0-1.0
- `epistemic_status_ref`: Link to full epistemic status

### 4. Policy Configuration (`config/policy.yaml`)

**Purpose:** Per-tool permissions, scopes, approval gates, evidence requirements.

**Structure:**
```yaml
tools:
  jarvis_write_file:
    permission: "write"
    requires_approval: true
    requires_evidence: true
    scope_restrictions: [ ... ]
    approval_triggers: [ ... ]
    evidence_required: [ ... ]
    risk_level: "medium"
```

**Features:**
- Tool-specific policies (jarvis_*, github_*, slack_*, etc.)
- Capability-level policies (cap.git.read, cap.docs.write, etc.)
- Profile overrides (minimal, documentation, security)
- Protected file patterns
- Evidence retention policy

### 5. Capability Aliases (`config/capability-aliases.yaml`)

**Purpose:** Abstract capability names mapped to concrete MCP tools.

**Capabilities Defined:**
- `cap.git.read`, `cap.git.write`, `cap.git.security`
- `cap.docs.read`, `cap.docs.write`, `cap.docs.convert`
- `cap.files.read`, `cap.files.write`
- `cap.project.create`, `cap.project.manage`
- `cap.risk.read`, `cap.risk.write`
- `cap.security.analyze`, `cap.security.report`
- `cap.agent.create`, `cap.agent.context`, `cap.agent.handoff`
- `cap.comm.slack.read`, `cap.comm.slack.write`
- `cap.comm.atlassian.read`, `cap.comm.atlassian.write`
- `cap.browser.navigate`, `cap.browser.extract`, `cap.browser.interact`
- `cap.research.web`, `cap.research.docs`
- `cap.compliance.document`, `cap.compliance.analyze`

**Capability Groups:**
- `read_only`: Safe read operations
- `write_operations`: Write operations requiring approval
- `high_risk`: Operations with high risk
- `security_focused`: Security-related capabilities

### 6. Validation Script (`scripts/validate_agent_output.py`)

**Purpose:** Runtime schema validation with enforcement rules.

**Features:**
- JSON Schema 2020-12 validation
- Enforcement rule checking
- Auto-detection of schema type
- Verbose output mode
- Exit codes for CI integration

**Usage:**
```bash
# Validate epistemic status
python3 scripts/validate_agent_output.py output.json --epistemic

# Validate agent report
python3 scripts/validate_agent_output.py report.json --agent-report

# Auto-detect schema type
python3 scripts/validate_agent_output.py output.json
```

### 7. Example Outputs (`runtime/examples/`)

**Created:**
- `epistemic_status_example_high_confidence.json`: High confidence scenario with evidence
- `epistemic_status_example_low_confidence.json`: Low confidence with blocking unknowns
- `agent_report_example.json`: Agent report with findings and recommendations

---

## High-Token / Large-Context Operation Guidance

The implementation supports high-token budgets and large context windows:

✅ **Allowed:**
- Deep repository-wide reads
- Long reasoning traces
- Comprehensive analyses

✅ **Required:**
- Final output must be structured (epistemic status schema)
- All uncertain claims must be labeled
- Long reasoning captured in "rationale" and "drivers" fields
- Unknowns explicitly flagged with validation plans

✅ **Prohibited:**
- Turning long reasoning into uncited factual claims
- Hiding speculation in unstructured text
- Making claims without evidence or assumption labels

---

## Integration Points

### With MCP Harness

The policy system integrates with the MCP harness:
- Profiles in `tool-profiles.yaml` can reference capabilities
- Policy is applied when tools are loaded
- Evidence is captured in `runtime/evidence/`
- Approvals are stored in `runtime/approvals/`

### With Agent Workflows

Agents should output epistemic status for:
- Security assessments
- Authentication/authorization operations
- Policy changes
- Write operations
- Compliance assertions

### With CI/CD

Add validation to CI pipeline:
```yaml
- name: Validate agent outputs
  run: |
    python3 scripts/validate_agent_output.py runtime/examples/*.json
```

---

## Dependencies

**Required:**
- Python 3.7+
- `jsonschema` library: `pip install jsonschema`

**Installation:**
```bash
pip install jsonschema
```

---

## Next Steps (Recommended)

1. **Update JARVIS Control Plane:**
   - Require EpistemicStatus for security, authZ, policy changes, write ops, compliance assertions
   - Log confidence/unknowns in audit JSONL
   - Add sample outputs in `runtime/evidence/examples/` for CI validation

2. **Policy Enforcement Runtime:**
   - Implement policy checker that intercepts tool calls
   - Require approval for high-risk operations
   - Capture evidence automatically

3. **Capability Resolution:**
   - Implement capability → tool resolver
   - Update MCP harness to support capability requests
   - Add capability-level policy enforcement

4. **Audit Logging:**
   - Log all tool calls with policy decisions
   - Store evidence artifacts with hashes
   - Generate compliance reports from audit logs

---

## Validation

To validate the implementation:

```bash
# Install dependencies
pip install jsonschema

# Validate example outputs
python3 scripts/validate_agent_output.py runtime/examples/epistemic_status_example_high_confidence.json --epistemic
python3 scripts/validate_agent_output.py runtime/examples/epistemic_status_example_low_confidence.json --epistemic
python3 scripts/validate_agent_output.py runtime/examples/agent_report_example.json --agent-report
```

All examples should pass validation.

---

## Files Created

1. ✅ `schemas/epistemic_status.schema.json`
2. ✅ `schemas/agent_report.schema.json`
3. ✅ `schemas/README.md`
4. ✅ `config/policy.yaml`
5. ✅ `config/capability-aliases.yaml`
6. ✅ `config/README.md`
7. ✅ `scripts/validate_agent_output.py`
8. ✅ `runtime/examples/epistemic_status_example_high_confidence.json`
9. ✅ `runtime/examples/epistemic_status_example_low_confidence.json`
10. ✅ `runtime/examples/agent_report_example.json`
11. ✅ `EPISTEMIC-STATUS-IMPLEMENTATION.md` (this file)

---

## Compliance

This implementation aligns with:
- **NIST CSF 2.0**: Governance, risk management, audit trails
- **FFIEC**: Evidence requirements, approval gates, audit logging
- **JSON Schema 2020-12**: Standard schema validation

---

## Notes

- All schemas use JSON Schema 2020-12 dialect
- Validation script supports both epistemic status and agent report schemas
- Policy system is extensible (add new tools/capabilities easily)
- Capability aliases provide stable interface that survives tool changes
- Evidence retention policy supports compliance requirements (7 years for critical)

---

**Implementation Status:** ✅ **COMPLETE**
**Ready for:** Integration with JARVIS control plane, CI validation, agent workflow updates
