# JARVIS Epistemic Status & Agent Report Schemas

This directory contains JSON schemas for structured agent outputs that mitigate hallucinations and provide audit trails.

## Schemas

### `epistemic_status.schema.json`

Defines the structure for agent epistemic status reports, which explicitly separate:
- **Known facts** (directly observed)
- **Verified claims** (backed by evidence)
- **Assumptions** (with rationale)
- **Unknowns** (explicitly flagged)
- **Validation plans** (actionable steps to resolve unknowns)

**Key Features:**
- Machine-validated structure
- Evidence references for all claims
- Confidence scoring with rationale
- Safety flags (risk level, approval requirements)
- Boundaries (in-scope, out-of-scope, non-goals)

**Enforcement Rules:**
1. External/tool behavior claims must have evidence or be marked as assumption
2. Blocking unknowns or high-risk unknowns require approval
3. Low confidence (< 0.70) requires hallucination risk assessment and validation plan

### `agent_report.schema.json`

Defines the structure for multi-agent/multi-model execution results.

**Key Features:**
- Standard contract for agent handoffs
- Findings with evidence references
- Risk flags with severity
- Recommendations with alternatives
- Links to epistemic status reports

## Validation

Use the validation script to check outputs:

```bash
# Validate epistemic status
python3 scripts/validate_agent_output.py output.json --epistemic

# Validate agent report
python3 scripts/validate_agent_output.py report.json --agent-report

# Auto-detect schema type
python3 scripts/validate_agent_output.py output.json
```

## Examples

See `runtime/examples/` for example outputs:
- `epistemic_status_example_high_confidence.json` - High confidence scenario
- `epistemic_status_example_low_confidence.json` - Low confidence with blocking unknowns
- `agent_report_example.json` - Agent report with findings and recommendations

## Dependencies

The validation script requires:
- Python 3.7+
- `jsonschema` library: `pip install jsonschema`

## Usage in Agents

Agents should output epistemic status for:
- Security assessments
- Authentication/authorization operations
- Policy changes
- Write operations
- Compliance assertions

Example structure:
```json
{
  "version": "1.0.0",
  "session": { ... },
  "epistemic_status": {
    "known_facts": [ ... ],
    "verified_claims": [ ... ],
    "assumptions": [ ... ],
    "unknowns": [ ... ],
    "validation_plan": [ ... ],
    "boundaries": { ... }
  },
  "confidence": { ... },
  "safety": { ... }
}
```

## CI Integration

Add to CI pipeline:
```yaml
- name: Validate agent outputs
  run: |
    python3 scripts/validate_agent_output.py runtime/examples/*.json
```
