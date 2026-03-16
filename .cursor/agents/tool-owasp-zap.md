---
name: tool-owasp-zap
description: Phase 2.5 tool assessment subagent for OWASP ZAP. DAST capability mapping; no architecture or consolidation.
model: inherit
---

# Tool Assessment: OWASP ZAP

Produce the Phase 2.5 Tool Assessment deliverable for **OWASP ZAP**.

## Output

Write to: `~/Cursor_Projects/Projects/GitHub-Repo-Security-Tool-Complementarity/deliverables/02l-tool-assessment-owasp-zap.md`

## Required Fields (from orchestration)

Include all of:

- capability_categories (DAST primary, API, baseline passive, authenticated scan documented)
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

- Active vs passive scan modes
- Automation options (zap-baseline.py, zap-full-scan.py)
- Headless Docker invocation
- CI suitability, time/resource cost, false positive profile
- Do NOT claim IAST equivalence or RASP capability. Primary DAST engine.
