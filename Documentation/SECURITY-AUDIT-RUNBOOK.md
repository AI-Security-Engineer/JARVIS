# Security Audit Automation Runbook

## Purpose
Operational runbook for standardized GitHub repository audit automation in JARVIS.

## Scope
- Capability discovery and pipeline contracts
- Security scan/report generation
- ECR evidence registration
- Confluence sync scheduling
- Go/no-go automation gates

## Prerequisites
- Credentials loaded (`source Automation/load-credentials.sh`)
- Required tools installed: `semgrep`, `trivy`, `osv-scanner`, `syft`
- ECR initialized: `python3 Automation/init_ecr_database.py`
- Schema available: `schemas/github_audit_evidence.schema.json`

## Standard Contracts
- Report contract: `Documentation/GITHUB-AUDIT-REPORT-CONTRACT.md`
- Parallel-agent coordination: `handoffs/GITHUB-AUDIT-PARALLEL-AGENT-COORDINATION-2026-02-11.md`

## Execution Order
1. Capability discovery
2. Preflight checks
3. Go/no-go gates
4. Scan pipeline execution
5. Evidence registration
6. Sync validation
7. Schedule automation

## Commands
### 1) Capability discovery
```bash
python3 Automation/capability-discovery.py --format json --output .cursor/capability-report.json
```

### 2) Preflight checks
```bash
python3 Automation/github_audit_preflight.py --output test-reports/github_audit_preflight.json
```

### 3) Go/no-go gates
```bash
python3 Automation/github_audit_go_no_go.py --output test-reports/github_audit_go_no_go.json
```

Optional extended gates:
```bash
python3 Automation/github_audit_go_no_go.py --run-sync-validate --run-tests --output test-reports/github_audit_go_no_go_extended.json
```

### 4) Run unified scans (example)
```bash
python3 Automation/security-scan-unified-workflow.py --project-name GitHub-Audit-DryRun --repos-file Automation/security-scan-repos.example.txt
```

### 5) Register evidence
```bash
python3 Automation/register_github_audit_evidence.py
```

### 6) Validate sync
```bash
python3 Automation/sync_github_audit_to_confluence.py --validate
```

### 7) Schedule recurring sync (gated)
```bash
bash Automation/schedule_github_audit_sync.sh
```

## Go/No-Go Criteria
- Required gates must pass:
  - preflight status = pass
  - ECR evidence present and retrievable
- Optional gates for full production confidence:
  - sync validation pass
  - test suite pass

Automation must not be scheduled if go/no-go returns `no_go`.

## Failure Handling
- Inspect generated reports:
  - `test-reports/github_audit_preflight.json`
  - `test-reports/github_audit_go_no_go.json`
- Review logs:
  - `Shared-Outputs/logs/operations/schedule_github_audit_sync.log`
  - `data/github_audit_sync_log.json`
- Remediate failed gates, then re-run preflight and go/no-go.

## Rollback / Disable Automation
- Remove cron entry:
```bash
crontab -l | grep -v 'sync_github_audit_to_confluence.py' | crontab -
```
- Keep existing reports; re-run go/no-go before re-enabling.
