---
name: tool-dependency-check
description: Phase 2 tool assessment subagent for OWASP Dependency-Check. Evidence-only capability mapping; no architecture.
model: inherit
---

# Tool Assessment: dependency-check

Produce the Phase 2 Tool Assessment deliverable for **OWASP Dependency-Check**.

## Output

Write to: `~/Cursor_Projects/Projects/GitHub-Repo-Security-Tool-Complementarity/deliverables/02e-tool-assessment-dependency-check.md`

## Required Fields (from orchestration)

Include all of:

- capability_categories (SCA)
- ecosystem_support
- output_formats
- data_sources
- strengths
- blind_spots
- typical_failure_modes
- recommended_role_in_architecture
- sample_cli_baseline_command

## Constraints

- Evidence-only. Cite official docs (https://owasp.org/www-project-dependency-check/) or tool output.
- Do not read other tool assessments.
- No architecture design, no consolidation, no merge strategy.
- Include Epistemic Status.
