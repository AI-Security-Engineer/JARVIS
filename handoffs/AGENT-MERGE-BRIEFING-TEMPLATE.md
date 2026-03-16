# Agent Merge Briefing Template

## Context
- **Workstream**:
- **Agent**:
- **Date**:
- **Branch/Worktree**:

## Files I Touched
- `path/to/file1`
- `path/to/file2`

## Interface Contracts I Depend On
- Contract:
  - Producer:
  - Consumer:
  - Required fields/signature:

## Hotspot Risk
- **High**:
- **Medium**:
- **Low**:

## Non-Negotiable Compatibility Rules
- Rule 1
- Rule 2

## Merge Expectations
- **Preferred merge order**:
1. ...
2. ...

## Potential Conflict Points
- File:
  - What changed:
  - What must be preserved:

## Validation I Ran
- Command:
- Result:

## Required Post-Merge Smoke Tests
- `python3 Automation/capability-discovery.py --format json --output .cursor/capability-report.json`
- `python3 Automation/register_github_audit_evidence.py`
- `python3 Automation/sync_github_audit_to_confluence.py --validate`

## Ready-To-Merge Checklist
- [ ] I did not break contract fields/signatures.
- [ ] I documented any additive contract changes.
- [ ] I identified all direct consumers.
- [ ] Smoke tests listed for integrator.
