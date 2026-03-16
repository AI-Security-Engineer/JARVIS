# JARVIS-Kali Security Tooling Reference

**Created:** 2026-02-11
**Last Updated:** 2026-02-11
**Purpose:** Authoritative reference for all security tools installed on JARVIS-Kali and how the JARVIS Framework uses them for GitHub repository assessments and application security pipelines.
**Machine-readable source:** `.cursor/jarvis-kali-capabilities.json`

---

## Quick Reference: Tool Inventory

| # | Tool | Category | Version | Path | Installed Via |
|---|------|----------|---------|------|---------------|
| 1 | Semgrep | SAST | 1.151.0 | `/home/jarvis/.local/bin/semgrep` | pipx |
| 2 | Checkov | SAST | 3.2.501 | `/home/jarvis/.local/bin/checkov` | pipx |
| 3 | Hadolint | SAST | 2.14.0 | `/usr/local/bin/hadolint` | binary |
| 4 | Grype | SCA | 0.107.1 | `/usr/local/bin/grype` | binary |
| 5 | Trivy | SCA | dev | `/home/jarvis/bin/trivy` | binary |
| 6 | OSV-Scanner | SCA | 1.9.2 | `/usr/local/bin/osv-scanner` | binary |
| 7 | Syft | SCA/SBOM | latest | `/usr/bin/syft` | apt |
| 8 | Gitleaks | SECRETS | latest | `/usr/bin/gitleaks` | apt |
| 9 | GitXray | SECRETS | 1.0.20 | `/usr/bin/gitxray` | apt |
| 10 | OWASP ZAP | DAST | latest | `/usr/bin/zaproxy` | apt |
| 11 | Nikto | DAST | 2.5.0 | `/usr/bin/nikto` | apt |
| 12 | Nuclei | DAST | 3.7.0 | `/usr/bin/nuclei` | apt |
| 13 | SQLMap | DAST | 1.10 | `/usr/bin/sqlmap` | apt |
| 14 | ffuf | DAST | latest | `/usr/bin/ffuf` | apt |
| 15 | Gobuster | DAST | 3.8.2 | `/usr/bin/gobuster` | apt |
| 16 | WhatWeb | DAST | 0.6.3 | `/usr/bin/whatweb` | apt |
| 17 | WPScan | DAST | latest | `/usr/bin/wpscan` | apt |
| 18 | httpx | DAST | latest | `/usr/bin/httpx` | apt |
| 19 | Nmap | RECON | 7.98 | `/usr/bin/nmap` | apt |
| 20 | Masscan | RECON | 1.3.2 | `/usr/bin/masscan` | apt |
| 21 | Subfinder | RECON | 2.12.0 | `/usr/bin/subfinder` | apt |
| 22 | Naabu | RECON | latest | `/usr/bin/naabu` | apt |
| 23 | zap-baseline.py | DAST | wrapper | `/home/jarvis/bin/zap-baseline.py` | custom |

**Totals:** 23 unique tools, 25 entries (zaproxy + zap-baseline.py counted separately), 5 categories.

---

## GitHub Repository Assessment: Which Tools to Use

When assessing a GitHub repository, the JARVIS Framework runs tools in two phases. Phase 1 is static analysis (no running application needed). Phase 2 is dynamic analysis (requires a running application or URL).

### Phase 1: Static Analysis (Always Run)

These tools operate on cloned source code. They are the core of every GitHub repo assessment.

#### SAST (Static Application Security Testing)

| Tool | What It Does | CLI Usage | Output |
|------|-------------|-----------|--------|
| **Semgrep** | Finds bugs, security issues, and anti-patterns in source code across 30+ languages | `semgrep scan --config auto . --json -o semgrep.json` | `semgrep.json` |
| **Checkov** | Scans IaC files (Terraform, CloudFormation, K8s manifests, Dockerfiles, Helm) for misconfigurations | `checkov -d . -o json > checkov.json` | `checkov.json` |
| **Hadolint** | Lints Dockerfiles against best-practice rules (DL/SC warnings) | `hadolint Dockerfile --format json` | stdout JSON |

**When to use which:**
- **Semgrep**: Always. Every repo gets a Semgrep scan. Use `--config auto` for broad coverage or `--config p/owasp-top-ten` for focused OWASP rules.
- **Checkov**: When the repo contains IaC files (Terraform, CloudFormation, Kubernetes YAML, Dockerfiles, Helm charts).
- **Hadolint**: When the repo contains a `Dockerfile`. Complements Checkov's Dockerfile checks with more specific Docker best-practice rules.

#### SCA (Software Composition Analysis)

| Tool | What It Does | CLI Usage | Output |
|------|-------------|-----------|--------|
| **Trivy** | Scans dependencies for CVEs, secrets, and misconfigurations | `trivy fs . --scanners vuln,secret,misconfig -f json -o trivy.json` | `trivy.json` |
| **Grype** | Cross-validates SCA findings against Anchore's vulnerability database | `grype dir:. -o json --file grype.json` | `grype.json` |
| **OSV-Scanner** | Cross-checks lockfiles against Google's OSV.dev database | `osv-scanner scan . --format json > osv-scanner.json` | `osv-scanner.json` |

**SCA Cross-Validation Protocol (MANDATORY per Rule 08):**
Run at least TWO SCA tools. The standard combination is:
1. **Trivy** (primary) - broadest coverage
2. **Grype** (secondary) - cross-validates Trivy findings
3. **OSV-Scanner** (tertiary) - additional cross-check via OSV.dev

Compare results across tools. Document any discrepancies.

#### SBOM (Software Bill of Materials)

| Tool | What It Does | CLI Usage | Output |
|------|-------------|-----------|--------|
| **Syft** | Generates CycloneDX or SPDX SBOMs from source or container images | `syft . -o cyclonedx-json=sbom.cyclonedx.json` | `sbom.cyclonedx.json` |
| **Trivy** | Fallback SBOM generation (CycloneDX format) | `trivy fs . -o sbom.cyclonedx.json --format cyclonedx` | `sbom.cyclonedx.json` |

**Preference:** Use Syft (faster and more reliable, especially for Java/Maven repos where Trivy can hang). Trivy CycloneDX is the fallback.

#### Secrets Detection

| Tool | What It Does | CLI Usage | Output |
|------|-------------|-----------|--------|
| **Gitleaks** | Scans git history and working tree for secrets, API keys, tokens | `gitleaks detect -s . -r gitleaks.json -f json` | `gitleaks.json` |
| **GitXray** | Analyzes GitHub repo metadata for contributor keys, exposed secrets, suspicious patterns | `gitxray -r https://github.com/org/repo -o gitxray.json` | `gitxray.json` |

**When to use which:**
- **Gitleaks**: Always. Every repo gets a Gitleaks scan. Scans both current files and git history.
- **GitXray**: When you need deeper GitHub-level analysis (contributor SSH keys, deploy keys, workflow secrets exposure). Requires the GitHub repo URL (not just local clone).

### Phase 2: Dynamic Analysis (When Application URL Available)

These tools require a running instance of the application (staging/test environment).

#### DAST (Dynamic Application Security Testing)

| Tool | What It Does | CLI Usage | Output |
|------|-------------|-----------|--------|
| **OWASP ZAP** | Full web application security scanner (baseline + active) | `zap-baseline.py -t <URL> -r zap-report.html` | `zap-report.html` |
| **Nikto** | Web server configuration and vulnerability scanner | `nikto -h <URL> -o nikto.txt` | `nikto.txt` |
| **Nuclei** | Template-based scanner for known CVEs and misconfigurations | `nuclei -u <URL> -o nuclei.txt -jsonl` | `nuclei.txt` |

**DAST Execution Order (per Rule 08):**
1. OWASP ZAP baseline scan (fast, low-risk)
2. Nikto for web server issues
3. Nuclei with curated templates for known CVE checks
4. Combine results into unified findings

**When DAST is not possible:** Document why (e.g., no staging URL available, internal-only app) in the assessment. Static tools still provide substantial coverage.

---

## JARVIS Pipeline Scripts

### Base Pipeline: `Automation/run-security-scan-pipeline.py`

Runs the core static analysis tools on a GitHub repo:

```bash
source Automation/load-credentials.sh

# By repo name (clones automatically)
python3 Automation/run-security-scan-pipeline.py --repo org/repo-name

# By local path (already cloned)
python3 Automation/run-security-scan-pipeline.py --path /path/to/repo

# Custom output location
python3 Automation/run-security-scan-pipeline.py --repo org/repo --output-base ~/Cursor_Projects/Projects/Assessment-Name/security-scan-repos
```

**Tools used:** Semgrep, Trivy, OSV-Scanner, Syft (SBOM)

**Output structure:**
```
<output-base>/<owner>-<repo>/artifacts/
├── semgrep.json          # SAST findings
├── trivy.json            # SCA findings (JSON)
├── trivy.txt             # SCA findings (table)
├── osv-scanner.json      # SCA cross-check
├── sbom.syft.cyclonedx.json  # SBOM (Syft)
└── scan-manifest.json    # Pipeline metadata
```

### Extended Tools: `Automation/extended_scan_tools.py`

Runs additional Rule 08-mandated tools not in the base pipeline:

```bash
python3 Automation/extended_scan_tools.py --repo-path /path/to/repo --out-dir /path/to/artifacts
```

**Tools used:** Grype, Gitleaks, Checkov, Hadolint

**Output:**
```
<out-dir>/
├── grype.json            # SCA cross-validation
├── gitleaks.json         # Secrets detection
├── checkov.json          # IaC security
└── hadolint-*.json       # Dockerfile linting (per Dockerfile)
```

### GitHub Repo Assessment: `Automation/assess-github-repo.py`

Assesses a GitHub repo's security posture via the GitHub API (branch protection, CODEOWNERS, Dependabot, etc.):

```bash
source Automation/load-credentials.sh
python3 Automation/assess-github-repo.py org/repo-name
```

**This is API-based (no tools needed).** It checks governance, not code. Combine with the pipeline scripts above for a complete assessment.

### DAST via Kali: `Automation/run-dast-via-kali.py`

Runs DAST tools (ZAP or Nuclei) against a live URL:

```bash
source Automation/load-credentials.sh

# ZAP baseline
python3 Automation/run-dast-via-kali.py --url https://app.example.com --tool zap --output-dir ~/Cursor_Projects/Projects/Assessment/dast

# Nuclei
python3 Automation/run-dast-via-kali.py --url https://app.example.com --tool nuclei --output-dir ~/Cursor_Projects/Projects/Assessment/dast
```

### Correlation and Risk Scoring

```bash
# Multi-tool correlation
python3 Automation/correlation_engine.py --artifacts-dir /path/to/artifacts

# Risk scoring
python3 Automation/repo_risk_scorer.py --artifacts-dir /path/to/artifacts
```

---

## Complete GitHub Repo Assessment Workflow

For a full security assessment of a GitHub repository, run these steps in order:

```bash
# 1. Load credentials
source Automation/load-credentials.sh

# 2. GitHub API assessment (governance, branch protection, etc.)
python3 Automation/assess-github-repo.py org/repo-name

# 3. Base pipeline (SAST + SCA + SBOM)
python3 Automation/run-security-scan-pipeline.py --repo org/repo-name \
  --output-base ~/Cursor_Projects/Projects/Assessment-Name/security-scan-repos

# 4. Extended tools (Grype, Gitleaks, Checkov, Hadolint)
python3 Automation/extended_scan_tools.py \
  --repo-path /tmp/jarvis-scan-*/repo-name \
  --out-dir ~/Cursor_Projects/Projects/Assessment-Name/security-scan-repos/org-repo-name/artifacts

# 5. DAST (if staging URL available)
python3 Automation/run-dast-via-kali.py --url https://staging.example.com --tool zap \
  --output-dir ~/Cursor_Projects/Projects/Assessment-Name/dast

# 6. Correlation + risk scoring
python3 Automation/correlation_engine.py \
  --artifacts-dir ~/Cursor_Projects/Projects/Assessment-Name/security-scan-repos/org-repo-name/artifacts
python3 Automation/repo_risk_scorer.py \
  --artifacts-dir ~/Cursor_Projects/Projects/Assessment-Name/security-scan-repos/org-repo-name/artifacts
```

**Artifacts produced per repo:**

| File | Source Tool | Category |
|------|-----------|----------|
| `semgrep.json` | Semgrep | SAST |
| `trivy.json` / `trivy.txt` | Trivy | SCA |
| `osv-scanner.json` | OSV-Scanner | SCA cross-check |
| `grype.json` | Grype | SCA cross-validation |
| `sbom.syft.cyclonedx.json` | Syft | SBOM |
| `gitleaks.json` | Gitleaks | Secrets |
| `checkov.json` | Checkov | IaC (if applicable) |
| `hadolint-*.json` | Hadolint | Dockerfile (if applicable) |
| `zap-report.html` | OWASP ZAP | DAST (if URL available) |
| `nuclei.txt` | Nuclei | DAST (if URL available) |
| `nikto.txt` | Nikto | DAST (if URL available) |
| `scan-manifest.json` | Pipeline | Metadata |

---

## Severity Mapping (MANDATORY)

Raw tool output labels MUST be mapped to standard severity before inclusion in any deliverable:

| Tool | Raw Label | Maps To |
|------|-----------|---------|
| Semgrep | ERROR (injection/RCE) | **Critical** |
| Semgrep | ERROR (other) | **High** |
| Semgrep | WARNING | **Medium** |
| Semgrep | INFO | **Low** |
| Hadolint | DL (error) | **High** |
| Hadolint | DL (warning) | **Medium** |
| Hadolint | SC (info/style) | **Low** |
| Trivy | CRITICAL | **Critical** |
| Trivy | HIGH | **High** |
| Trivy | MEDIUM | **Medium** |
| Trivy | LOW | **Low** |

See `Automation/severity_mapping.py` for the normalization implementation.

---

## Updating the Tool Inventory

When adding or upgrading tools:

1. **Install the tool** and verify it's accessible to the `jarvis` user
2. **Update** `.cursor/jarvis-kali-capabilities.json` (machine-readable inventory)
3. **Update** `Integrations/mcp-orchestration-engine/tool-registry.yaml` (tool registry)
4. **Update this document** (`Documentation/KALI-SECURITY-TOOLING.md`)
5. **Re-run capability discovery:**
   ```bash
   python3 Automation/capability-discovery.py --format json --output .cursor/capability-report.json
   ```

---

## Framework Integration Points

| Component | File | What It Provides |
|-----------|------|-----------------|
| **Capability Discovery** | `Automation/capability-discovery.py` | Reads `jarvis-kali-capabilities.json`, reports all 5 categories |
| **Machine-readable inventory** | `.cursor/jarvis-kali-capabilities.json` | Tool names, paths, versions, categories, CLI usage |
| **Tool registry** | `Integrations/mcp-orchestration-engine/tool-registry.yaml` | `kali_security_tools` section with NIST compliance tags |
| **Capability report** | `.cursor/capability-report.json` | Generated output from capability discovery |
| **AppSec pipeline rule** | `.cursor/rules/08-appsec-pipeline-and-risk-acceptance.md` | Mandatory execution rules, risk acceptance workflow |
| **DAST credentials rule** | `.cursor/rules/10-dast-and-multirepo-credentials.md` | Credential handling for DAST scans |
| **Base pipeline script** | `Automation/run-security-scan-pipeline.py` | Semgrep + Trivy + OSV-Scanner + Syft |
| **Extended tools script** | `Automation/extended_scan_tools.py` | Grype + Gitleaks + Checkov + Hadolint |
| **GitHub assessment script** | `Automation/assess-github-repo.py` | GitHub API-based governance assessment |
| **DAST runner** | `Automation/run-dast-via-kali.py` | ZAP + Nuclei via SSH |
| **Correlation engine** | `Automation/correlation_engine.py` | Multi-tool finding correlation |
| **Risk scorer** | `Automation/repo_risk_scorer.py` | Repository risk scoring |
| **Severity mapper** | `Automation/severity_mapping.py` | Raw label to Critical/High/Medium/Low |

---

## References

- `.cursor/rules/08-appsec-pipeline-and-risk-acceptance.md` — Mandatory pipeline rules
- `.cursor/rules/09-threat-model-generation.md` — Threat model and severity mapping rules
- `.cursor/rules/10-dast-and-multirepo-credentials.md` — DAST credential handling
- `.cursor/rules/04-cyber-range-red-team-workflow.md` — Defender-only scan policy
- `Documentation/SAST-DAST-IAST-SCA-SBOM-BARE-MINIMUM-PLAN.md` — Bare minimum plan
- `Documentation/KALI-VM-DAST-INTEGRATION.md` — Legacy DAST-only integration doc (superseded by this document)
