# AppSec Pipeline, DAST/IAST, Risk Acceptance & Developer Analytics

**Priority**: HIGH
**Execution**: MANDATORY for all security assessments
**Compliance**: PCI DSS 4.0, NIST CSF 2.0, OWASP ASVS, FFIEC

---

## Purpose

Establishes standards for:
1. Automated application security testing (SAST, SCA, DAST, IAST, Container, Secrets)
2. Risk acceptance workflow for vulnerabilities that cannot be immediately remediated
3. Developer and repository risk analytics
4. CVE version mapping accuracy standards

**Comprehensive tool documentation:** `Documentation/KALI-SECURITY-TOOLING.md` — full inventory of all 25 installed tools, CLI usage, pipeline scripts, complete assessment workflow, and framework integration points.
**Machine-readable inventory:** `.cursor/jarvis-kali-capabilities.json`

---

## Rule 1: JARVIS AppSec Pipeline

### Tool Inventory (Mandatory)

| Category | Tool | Purpose | Mode | Sudo |
|---|---|---|---|---|
| **SAST** | Semgrep | Static code analysis | Static | No |
| **SCA** | Trivy | Dependency vulnerability scanning | Static | No |
| **SCA** | Grype | SCA cross-validation | Static | No |
| **SCA** | OSV-Scanner | Google OSV database cross-check | Static | No |
| **SCA** | Snyk | Commercial SCA + license analysis | Static | No |
| **SCA** | Dependency-Check | OWASP SCA (NVD-backed) | Static | No |
| **SBOM** | Syft, Trivy CycloneDX | Software Bill of Materials | Static | No |
| **DAST** | OWASP ZAP | Dynamic web application scanning | Requires running app | Yes |
| **DAST** | Nikto | Web server scanner | Requires running app | Yes |
| **DAST** | Nuclei | Template-based vulnerability scanner | Requires running app | No |
| **Container** | Docker | Container runtime (image pull/build) | Static | Yes |
| **Container** | Docker Scout | Container image analysis | Static | Yes |
| **Container** | Hadolint | Dockerfile linting | Static | No |
| **Container** | Trivy (config) | Dockerfile misconfiguration | Static | No |
| **IaC** | Checkov | IaC policy scanning (Terraform/K8s/Dockerfile) | Static | No |
| **IaC** | tfsec | Terraform-specific security scanning | Static | No |
| **Secrets** | Gitleaks | Git history secret detection | Static | No |
| **Secrets** | TruffleHog | Multi-source secret detection | Static | No |
| **Posture** | GitHub CLI (gh) | Repository governance via GitHub API | Static | No |
| **Version Map** | OSV API | Framework-level CVE cross-check | Static | No |
| **RECON** | nmap | Network/port scanning | Active | Yes |
| **RECON** | masscan | High-speed port scanning | Active | Yes |
| **RECON** | naabu | Port discovery | Active | Yes |
| **RECON** | subfinder | Subdomain enumeration | Active | No |

**Total: 25 tools** (24 binaries + 1 API endpoint). Full machine-readable inventory: `.cursor/jarvis-kali-capabilities.json`

### Pipeline Execution

```bash
# Static analysis - base pipeline (SAST, SCA, SBOM)
python3 Automation/run-security-scan-pipeline.py --repo org/repo

# Extended tools (Grype, Gitleaks, Checkov, Hadolint)
python3 Automation/extended_scan_tools.py --repo-path /path/to/repo --out-dir /path/to/artifacts

# Multi-tool correlation
python3 Automation/correlation_engine.py --artifacts-dir /path/to/artifacts

# Risk scoring
python3 Automation/repo_risk_scorer.py --artifacts-dir /path/to/artifacts
```

### SCA Cross-Validation Protocol

**MANDATORY**: Run at least TWO SCA tools for cross-validation:
- Trivy (primary) + Grype (secondary) + OSV-Scanner (tertiary)
- Compare results for missed CVEs
- Document discrepancies in findings

---

## Rule 2: CVE Version Mapping Accuracy

### "CLEAN" Semantics

When reporting library version status, use precise language:

| Label | Meaning | When to Use |
|---|---|---|
| **NO DIRECT CVEs** | No CVEs filed against this exact artifact coordinate | For framework artifacts (e.g., Spring Boot) |
| **CLEAN** | No published CVEs list this version as affected | Only when ALL modules/transitive deps are verified |
| **AFFECTED** | At least one CVE lists this version in affected range | Even if exploitability is low |
| **NOT EXPLOITABLE** | CVE exists but conditions are not met in this deployment | When vulnerable module is not in dependency tree |

### Managed Dependency Stack Rule

When a framework manages dependencies (e.g., Spring Boot BOM):
1. Check the **framework artifact itself** for direct CVEs
2. Check **ALL managed transitive dependencies** for inherited CVEs
3. If ANY managed dependency has a CVE, the framework version **inherits that status**
4. Document both the direct and inherited CVE status separately

### Conditional CVE Reporting

For CVEs with limited exploitability conditions:
- **Always report the CVE** regardless of exploitability
- Note the conditions required for exploitation
- Assess whether those conditions exist in the current deployment
- Use "NOT EXPLOITABLE in this deployment" only when SBOM confirms the vulnerable module is absent

---

## Rule 3: Risk Acceptance Workflow

### When Risk Acceptance is Required

A formal risk acceptance form is **MANDATORY** when:
- A CRITICAL or HIGH severity CVE cannot be remediated within 30 days
- A MEDIUM severity CVE cannot be remediated within 90 days
- A dependency lock prevents upgrading to a patched version
- A breaking change makes remediation require significant engineering effort

### Risk Acceptance Process

1. **Security Engineer** generates pre-filled risk acceptance form:
   ```bash
   python3 Automation/generate_risk_acceptance.py --findings FINDINGS.xlsx --severity HIGH --docx
   ```

2. **Engineering Manager** reviews and provides remediation timeline

3. **Product Owner** acknowledges business impact

4. **CISO/Security Director** approves acceptance (CRITICAL/HIGH requires VP Engineering)

5. **All signatures** collected on the Word document

6. **Tracking**: Risk acceptance expires after 90 days and MUST be re-evaluated

### Indemnification Clause

Risk acceptance forms include the following indemnification:
> The security team is indemnified from liability for exploitation of this known vulnerability during the acceptance period, provided this document was delivered and signed before any incident.

### Risk Acceptance Outputs

- `RA-{REPO}-{FINDING_ID}-{DATE}.md` — Markdown for review
- `RA-{REPO}-{FINDING_ID}-{DATE}.docx` — Word document for signatures
- Tracked in `~/Cursor_Projects/Projects/{Project-Name}/risk-acceptances/`

---

## Rule 4: Developer & Repository Risk Analytics

### Risk Scoring Factors

| Factor | Weight | Description |
|---|---|---|
| CRITICAL CVEs | 10/CVE | Known critical vulnerabilities |
| HIGH CVEs | 7/CVE | Known high vulnerabilities |
| No branch protection | 6 | No required reviews or status checks |
| Secrets detected | 9 | Active or historical secrets in repo |
| Single contributor (bus factor) | 7 | Only 1-2 contributors on critical paths |
| No code review enforcement | 7 | No PR review requirements |
| Stale dependencies | 5 | Dependencies >6 months behind latest |
| No SECURITY.md | 3 | No vulnerability disclosure policy |
| No CODEOWNERS | 4 | No mandatory code review paths |
| No Dependabot | 4 | No automated dependency updates |

### Risk Ratings

| Score | Rating | Action Required |
|---|---|---|
| 70-100 | CRITICAL | Immediate remediation, escalate to CISO |
| 50-69 | HIGH | Remediation within 30 days |
| 30-49 | MEDIUM | Remediation within 90 days |
| 10-29 | LOW | Track and remediate in next sprint |
| 0-9 | MINIMAL | Monitor only |

### Execution

```bash
# Single repo (from artifacts)
python3 Automation/repo_risk_scorer.py --artifacts-dir Shared-Outputs/security-scan-repos/org-repo/artifacts/

# With assessment data
python3 Automation/repo_risk_scorer.py --artifacts-dir ./artifacts/ --assessment assessment.json
```

---

## Rule 5: DAST Integration

### When DAST is Required

- **Always** for internet-facing applications
- **Before production deployment** of new services
- **Quarterly** for existing production services
- **On demand** when architecture changes affect attack surface

### DAST Execution Protocol

1. **Deploy to staging/test environment** (never scan production)
2. **Run OWASP ZAP baseline** scan first (fast, low-risk)
3. **Run Nikto** for web server configuration issues
4. **Run Nuclei** with curated template set for known CVE checks
5. **Combine results** into unified findings report
6. **DAST requires running application** — document if not possible and why

---

## Rule 6: Execution Environment & Sudo Requirements

### JARVIS_SUDO_MODE

Many security tools (nmap, masscan, nikto, docker, ZAP) require elevated privileges. JARVIS uses `Automation/tool_runner.py` for sudo-aware execution.

| Mode | Behavior |
|---|---|
| `auto` (default) | Try without sudo first; retry with sudo on permission error |
| `always` | Prefix every tool invocation with sudo |
| `never` | Never use sudo; fail on permission errors |

```bash
# Set via environment variable
export JARVIS_SUDO_MODE=auto   # Default -- intelligent retry
export JARVIS_SUDO_MODE=never  # CI/CD or restricted environments
```

### Tool Runner Usage

```python
from Automation.tool_runner import run_tool, find_tool

# Auto-detect sudo need
result = run_tool("nmap", ["-sV", "10.0.0.1"])

# Force sudo
result = run_tool("masscan", ["-p1-65535", "10.0.0.0/24"], sudo=True)

# Check tool availability
info = find_tool("docker-scout")  # Returns path, needs_sudo, version
```

### Tool Bootstrap (Self-Healing)

JARVIS can auto-detect and install missing Rule 08 tools:

```bash
# Audit only (check what's installed)
python3 Automation/jarvis-tool-bootstrap.py

# Auto-install missing tools
python3 Automation/jarvis-tool-bootstrap.py --fix

# Dry run (show what would be installed)
python3 Automation/jarvis-tool-bootstrap.py --fix --dry-run

# Regenerate capabilities JSON after install
python3 Automation/jarvis-tool-bootstrap.py --fix --regen
```

### Tools Requiring Sudo

Per current audit, these tools require sudo on Kali Linux:
- **Network scanning**: nmap, masscan, naabu
- **DAST**: nikto, zap-baseline.py (ZAP)
- **Container**: docker, docker-scout

All other tools (semgrep, trivy, grype, checkov, etc.) run as the current user.

---

## Enforcement

- Pipeline script (base): `Automation/run-security-scan-pipeline.py`
- Pipeline script (extended): `Automation/extended_scan_tools.py`
- Correlation engine: `Automation/correlation_engine.py`
- Risk acceptance generator: `Automation/generate_risk_acceptance.py`
- Risk scorer: `Automation/repo_risk_scorer.py`
- Preflight checks: `Automation/github_audit_preflight.py`
- Go/No-Go gates: `Automation/github_audit_go_no_go.py`
- Severity mapping: `Automation/severity_mapping.py`
- **Tool runner (sudo-aware)**: `Automation/tool_runner.py`
- **Tool bootstrap (self-healing)**: `Automation/jarvis-tool-bootstrap.py`
- **Local tool audit**: `Automation/audit_local_tool_coverage.py`
- All outputs stored in JARVIS project structure: `~/Cursor_Projects/Projects/{Project-Name}/`

---

_Last Updated: 2026-02-12_
_JARVIS Framework Version: 2.2_
