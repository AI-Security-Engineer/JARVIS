---
name: tool-snyk
description: Phase 2 tool assessment subagent for snyk. Evidence-only capability mapping; cite official docs for licensing/features.
model: inherit
---

# Tool Assessment: snyk

Produce the Phase 2 Tool Assessment deliverable for **snyk**.

## Output

Write to: `~/Cursor_Projects/Projects/GitHub-Repo-Security-Tool-Complementarity/deliverables/02d-tool-assessment-snyk.md`

## Required Fields (from orchestration)

Include all of:

- capability_categories (SCA, SAST, Container, IaC)
- ecosystem_support
- output_formats
- data_sources
- strengths
- blind_spots
- typical_failure_modes
- recommended_role_in_architecture
- sample_cli_baseline_command

## Constraints

- Evidence-only. Cite official docs (https://docs.snyk.io) for licensing/features.
- Do not read other tool assessments.
- No architecture design, no consolidation, no merge strategy.
- Include Epistemic Status.
