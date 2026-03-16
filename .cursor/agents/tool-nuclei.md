---
name: tool-nuclei
description: Phase 2.5 tool assessment subagent for nuclei. Lightweight DAST corroborator; no architecture or consolidation.
model: inherit
---

# Tool Assessment: nuclei

Produce the Phase 2.5 Tool Assessment deliverable for **nuclei**.

## Output

Write to: `~/Cursor_Projects/Projects/GitHub-Repo-Security-Tool-Complementarity/deliverables/02m-tool-assessment-nuclei.md`

## Required Fields (from orchestration)

Include all of:

- capability_categories
- ecosystem_support
- output_formats
- data_sources
- strengths
- blind_spots
- typical_failure_modes
- recommended_role_in_architecture
- sample_cli_baseline_command
- Logged metadata
- Epistemic Status

## Scoping Requirements

- Template ecosystem (projectdiscovery)
- Severity tagging, JSON output, CI integration
- False positive likelihood, coverage limitations
- Positioning: Secondary lightweight DAST corroborator.
