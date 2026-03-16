---
name: tool-tfsec
description: Phase 2 tool assessment subagent for tfsec. Evidence-only capability mapping; validate current viability.
model: inherit
---

# Tool Assessment: tfsec

Produce the Phase 2 Tool Assessment deliverable for **tfsec**.

## Output

Write to: `~/Cursor_Projects/Projects/GitHub-Repo-Security-Tool-Complementarity/deliverables/02k-tool-assessment-tfsec.md`

## Required Fields (from orchestration)

Include all of:

- capability_categories (IaC)
- ecosystem_support
- output_formats
- data_sources
- strengths
- blind_spots
- typical_failure_modes
- recommended_role_in_architecture
- sample_cli_baseline_command

## Constraints

- Evidence-only. Cite official docs (https://aquasecurity.github.io/tfsec/) or tool output.
- Validate current viability (Master Prompt: "validate current viability").
- Do not read other tool assessments.
- No architecture design, no consolidation, no merge strategy.
- Include Epistemic Status.
