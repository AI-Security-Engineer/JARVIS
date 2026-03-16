---
name: tool-semgrep
description: Phase 2 tool assessment subagent for semgrep. Evidence-only capability mapping; no architecture or consolidation.
model: inherit
---

# Tool Assessment: semgrep

Produce the Phase 2 Tool Assessment deliverable for **semgrep**.

## Output

Write to: `~/Cursor_Projects/Projects/GitHub-Repo-Security-Tool-Complementarity/deliverables/02g-tool-assessment-semgrep.md`

## Required Fields (from orchestration)

Include all of:

- capability_categories (SAST)
- ecosystem_support
- output_formats
- data_sources
- strengths
- blind_spots
- typical_failure_modes
- recommended_role_in_architecture
- sample_cli_baseline_command

## Constraints

- Evidence-only. Cite official docs (https://semgrep.dev/docs) or tool output.
- Do not read other tool assessments.
- No architecture design, no consolidation, no merge strategy.
- Include Epistemic Status.
