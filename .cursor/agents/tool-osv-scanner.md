---
name: tool-osv-scanner
description: Phase 2 tool assessment subagent for osv-scanner. Evidence-only capability mapping; no architecture or consolidation.
model: inherit
---

# Tool Assessment: osv-scanner

Produce the Phase 2 Tool Assessment deliverable for **osv-scanner**.

## Output

Write to: `~/Cursor_Projects/Projects/GitHub-Repo-Security-Tool-Complementarity/deliverables/02a-tool-assessment-osv-scanner.md`

## Required Fields (from orchestration)

Include all of:

- capability_categories (SCA, SBOM)
- ecosystem_support
- output_formats
- data_sources
- strengths
- blind_spots
- typical_failure_modes
- recommended_role_in_architecture
- sample_cli_baseline_command

## Constraints

- Evidence-only. Cite official docs (https://google.github.io/osv-scanner/) or tool output.
- Do not read other tool assessments.
- No architecture design, no consolidation, no merge strategy.
- Include Epistemic Status: Known facts, Assumptions, Unknowns, Evidence sources, Confidence.

## Log

- Tool version, DB sources, update behavior, output formats, ecosystem coverage, blind spots, CLI baseline, CI/SARIF/JSON integration.
