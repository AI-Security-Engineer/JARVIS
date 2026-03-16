# Epistemic Status Quick Reference

## When to Use

Output epistemic status for:
- ✅ Security assessments
- ✅ Authentication/authorization operations
- ✅ Policy changes
- ✅ Write operations
- ✅ Compliance assertions
- ✅ Any operation with uncertainty

## Required Fields

```json
{
  "version": "1.0.0",
  "session": {
    "session_id": "...",
    "agent_id": "...",
    "model_id": "...",
    "timestamp_utc": "2025-12-12T10:00:00Z"
  },
  "epistemic_status": {
    "known_facts": [ ... ],
    "verified_claims": [ ... ],
    "assumptions": [ ... ],
    "unknowns": [ ... ],
    "validation_plan": [ ... ],
    "boundaries": { ... }
  },
  "confidence": {
    "score": 0.85,
    "confidence_level": "high",
    "rationale": "...",
    "drivers": [ ... ]
  },
  "safety": {
    "risk_level": "low",
    "requires_approval": false,
    "blocked_reason": null,
    "hallucination_risk": "low"
  }
}
```

## Evidence Types

```json
{
  "type": "repo_file" | "tool_output" | "command_output" | "doc_link" | "user_text",
  "ref": "file path, tool run id, command transcript id, etc.",
  "notes": "Why this evidence supports the claim",
  "hash": "Optional content hash for immutable evidence tracking"
}
```

## Enforcement Rules

1. **External/tool claims** → Must have evidence OR be marked as assumption
2. **Blocking unknowns** → Must set `requires_approval: true` and `blocked_reason`
3. **Low confidence (< 0.70)** → Must set `hallucination_risk: "medium"|"high"` and non-empty `validation_plan`

## Confidence Levels

- **High (0.70-1.0)**: Direct evidence, minimal assumptions
- **Medium (0.50-0.69)**: Some evidence, some assumptions
- **Low (< 0.50)**: Limited evidence, many assumptions, blocking unknowns

## Risk Levels

- **none**: Read-only operations, no side effects
- **low**: Documentation, safe writes
- **medium**: File writes, configuration changes
- **high**: System changes, security operations
- **critical**: Destructive operations, compliance violations

## Validation

```bash
python3 scripts/validate_agent_output.py output.json --epistemic
```

## Examples

See `runtime/examples/`:
- `epistemic_status_example_high_confidence.json` - High confidence scenario
- `epistemic_status_example_low_confidence.json` - Low confidence with blocking unknowns
