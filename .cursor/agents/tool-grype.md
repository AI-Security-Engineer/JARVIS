---
name: tool-grype
description: Phase 2 tool assessment subagent for grype. Evidence-only capability mapping; no architecture or consolidation.
model: inherit
---

# Tool Assessment: grype

Produce the Phase 2 Tool Assessment deliverable for **grype**.

## Output

Write to: `~/Cursor_Projects/Projects/GitHub-Repo-Security-Tool-Complementarity/deliverables/02b-tool-assessment-grype.md`

## Required Fields (from orchestration)

Include all of:

- capability_categories (SCA, Container)
- ecosystem_support
- output_formats
- data_sources
- strengths
- blind_spots
- typical_failure_modes
- recommended_role_in_architecture
- sample_cli_baseline_command

## Constraints

- Evidence-only. Cite official docs (https://github.com/anchore/grype) or tool output.
- Do not read other tool assessments.
- No architecture design, no consolidation, no merge strategy.
- Include Epistemic Status.
