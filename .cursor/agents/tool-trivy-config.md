---
name: tool-trivy-config
description: Phase 2 tool assessment subagent for trivy config scanner. Evidence-only capability mapping; no architecture.
model: inherit
---

# Tool Assessment: trivy config

Produce the Phase 2 Tool Assessment deliverable for **trivy config** (IaC/misconfiguration scanning).

## Output

Write to: `~/Cursor_Projects/Projects/GitHub-Repo-Security-Tool-Complementarity/deliverables/02i-tool-assessment-trivy-config.md`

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

- Evidence-only. Cite official docs (https://trivy.dev) or tool output.
- Do not read other tool assessments.
- No architecture design, no consolidation, no merge strategy.
- Include Epistemic Status.
