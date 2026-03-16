# JARVIS Framework — Claude Code Integration

This `CLAUDE.md` encodes the complete JARVIS Framework operating rules for Claude Code sessions.
When running `claude` from the JARVIS directory, these rules apply in full.

**JARVIS root:** Auto-detected via `jarvis_common.environment.find_jarvis_root()` — never hardcoded
**Projects root:** Auto-detected via `jarvis_common.environment.find_projects_root()` — always OUTSIDE JARVIS, never synced
**PAI directory:** `~/.claude/` (PAI skills, agents, hooks, history)
**User:** Augustine — security researcher / AI systems architect
**AI identity:** SIGIL (Signal Intelligence & Governance Interface Layer)

**Platform support:** Linux, macOS, Windows (WSL2/Docker), Containers (Docker/Podman/LXC)
**LLM backends:** Claude API, vLLM, LMStudio, Ollama, OpenWebUI, LocalAI, OpenAI API
**GitHub:** `AI-Business-Consulting/JARVIS` (primary) — Candescent repos on hold
**Package manager:** `uv` (replaces pip, pipx, venv)

---

## Rule 00 — Mandatory Pre-Session Protocol

**Before responding to ANY request in this workspace:**

0. Load active session context (RESUME POINT):
   - Read `.cursor/session-context.md`
   - If it specifies a handoff document, load that document too.
   - If `~/.claude/MEMORY/State/active-work.json` exists, read it for current project state.
   - State: "Active program: {X}. Last session status: {Y}."

1. Check existing capabilities — do NOT recreate anything that already exists:
   ```bash
   python3 Automation/capability-discovery.py --format json --output .cursor/capability-report.json
   ```

2. Read `.cursor/capability-report.json` to see what tools, scripts, and workflows are available.

3. State discovery results explicitly: how many tools found, any missing tools, relevant existing scripts.

4. Run tool bootstrap if security tools need checking:
   ```bash
   python3 Automation/jarvis-tool-bootstrap.py --regen --quiet
   ```

**Violation:** If you skip this and recreate existing functionality, acknowledge the violation and restart.

---

## Rule 01 — Framework-First Principle

**Always use existing JARVIS capabilities before writing new code.**

- Use `Automation/` scripts before writing new ones
- Use JARVIS MCP tools (`jarvis_*`) before raw MCP tool calls
- Use MCP Harness profiles before manual server configuration
- Use existing Fabric patterns (235 available via `fabric` CLI) before creating new ones
- Use `Automation/tool_runner.py` for sudo-aware security tool execution
- Prefer CLI when a well-maintained CLI exists; use MCP for capabilities with no CLI or real-time use. See `Documentation/CLI-FIRST-VS-MCP-FOR-JARVIS.md`.

**Never recreate:** If it exists in `Automation/`, use it.

---

## Rule 02 — Backup Before Changes

**Before modifying any JARVIS core files:**
```bash
python3 Automation/jarvis-backup-manager.py --backup-personal
```

Core files requiring backup: anything in `Automation/`, `jarvis-mcp-server/`, `Integrations/`,
`.cursorrules`, `~/.cursor/mcp.json`, root configuration files.

Pre-commit hook automatically verifies a recent backup exists.

Full details: `.cursor/rules/02-backup-before-changes.md`

---

## Rule 03 — Project File Organization (CRITICAL PATH)

**Projects root:** `~/Cursor_Projects/Projects/` (OUTSIDE JARVIS workspace — never inside)
**Taxonomy:** NIST CSF 2.0 — six functions + tooling + research + personal

```
~/Cursor_Projects/Projects/
├── govern/
│   ├── risk/              # GV.SC — vendor/tool risk audits (e.g. Project-7510)
│   ├── compliance/
│   │   ├── ffiec/         # FFIEC-regulated client work
│   │   ├── pci/
│   │   ├── hipaa/
│   │   ├── cmmc/
│   │   └── nist/
│   ├── policy/            # Policy development, SDLC standards
│   └── ai-rmf/            # AI governance, NIST AI RMF GOVERN
├── identify/
│   ├── osint/             # Passive recon, org mapping, email intelligence (ID.AM)
│   ├── vuln-assessment/   # Passive CVE triage, no exploitation (ID.RA)
│   ├── asset-mgmt/        # SBOM, inventory, discovery (ID.AM)
│   └── threat-model/      # Threat modeling, landscape analysis (ID.RA)
├── protect/
│   ├── appsec/            # TOOL REFERENCE ONLY: SAST/SCA/DAST capabilities, flags, playbooks
│   ├── repo-audit/        # GitHub repo security assessments — DFH/DBK/NCR/etc. (PR.PS)
│   ├── infra/             # IaC, cloud, network, container assessments (PR.PS)
│   ├── iam/               # Identity & access management (PR.AA)
│   └── training/          # Security awareness, coding standards, AI agent training (PR.AT)
├── detect/
│   └── monitoring/        # Observability and detection tool assessments (DE.CM)
├── respond/
│   ├── pentest/           # Active exploitation, red team, adversary simulation (RS.MA)
│   └── incident/          # Breach investigations, IR assessments (RS.MA)
├── recover/
│   └── continuity/        # BCP/DR assessments (RC.RP)
├── research/
│   ├── tools/             # Tool evaluations — feeds PAI/TELOS knowledge base
│   ├── emerging-tech/     # AI, SLM, eBPF, agentic systems, new tech
│   └── applications/      # App/platform investigations
├── tooling/               # JARVIS, MCP servers, automation, agent platform
│   └── tests/             # Internal test projects
└── personal/              # Non-work
```

**IMPORTANT:** `protect/appsec/` is a tool reference library — it stores capability docs, flag references, and playbooks. It is NOT a folder for project assessments.

One repo = one project folder. No duplicates. Use `assessment_folder_registry.py` to enforce.
Use `classify_project(name)` to get the correct CSF path for any new project.
Use `_typed_base_path(category)` to get/create the target directory.

Full details: `.cursor/rules/03-project-file-organization.md`

---

## Rule 04 — Security Scan Pipeline

**Preferred entry point:**
```bash
source Automation/load-credentials.sh
./Automation/run-assessment-scan.sh owner/repo [branch]
```

**Manual pipeline (use `--project-folder` always):**
```bash
# Step 1: Scan
python3 Automation/run-security-scan-pipeline.py \
  --repo owner/repo \
  --project-folder --extended --correlate --age-tracker

# Step 2: COMPREHENSIVE stub
python3 Automation/generate_comprehensive_stub_from_scan.py \
  --project-dir ~/Cursor_Projects/Projects/{Project-Name}

# Step 3: Enhance (injects diagrams, compliance, CISO dashboard)
python3 Automation/enhance_assessment_reports.py \
  --project-dir ~/Cursor_Projects/Projects/{Project-Name}

# Step 4: Word conversion
python3 Automation/convert_all_md_to_word_with_mermaid.py \
  --path ~/Cursor_Projects/Projects/{Project-Name}/reports
```

**Parallel scan tools:** Semgrep, Trivy, OSV-Scanner, Syft run in parallel.
Manifest, correlation, metrics, and assessment history run after all scan tools complete.

**Verification:** Final report MUST start with `<!-- JARVIS-ENHANCED: ... -->`.

Full details: `.cursor/rules/04-security-scan-pipeline.md`

---

## Rule 05 — Enhancer-Owned Sections (Rule 12.8)

Do NOT manually write these sections in COMPREHENSIVE stub reports.
`enhance_assessment_reports.py` auto-generates them:

| Section | Phase |
|---------|-------|
| Architecture Diagram | Phase 1 |
| Data Flow Diagram | Phase 2 |
| Threat Map / Attack Surface | Phase 3 |
| Severity Distribution | Phase 4 |
| Blast Radius & Exploitability Analysis | Phase 5 |
| False Positive Validation Analysis | Phase 6 |
| Compliance Framework Mapping | Phase 7 |
| POM / Dependency Analysis | Phase 8 |
| Dependency Validation | Phase 9 |
| **CISO Vulnerability Dashboard** | **Phase 10** |

**Stub reports contain ONLY:** Executive Summary, Repository Overview, finding tables
(Secret/SAST/SCA/IaC), SBOM Summary, Correlation Analysis, Recommendations,
Scan Tool Summary, Appendix.

Full details: `.cursor/rules/05-enhancer-owned-sections.md`

---

## Rule 06 — Validation Before Claim & Source Citations

**Never state something as true without validating it first.**
Run scripts; report observed results; do not assume.

**Rule 6 citations:** Every EPSS/KEV/age claim in reports MUST reference its source:
- EPSS: `source: FIRST API (via Grype / blast_radius_enrichment.py)`
- KEV: `source: CISA Known Exploited Vulnerabilities catalog`
- Age: `source: findings-age-db.jsonl`

---

## Rule 20 — Scope Completion & User-Defined Success (CRITICAL)

**The user defines what "done" means. Never redefine success downward.**

- **Never declare partial completion as acceptable** without explicit user approval.
- **Never abandon work** because it is taking long, hitting rate limits, or encountering errors. Report the obstacle, propose a path to 100%, and ask.
- **Scope is frozen** until the user changes it. It does not shrink because the AI judges partial results are "probably fine."
- **Every status update must include**: what is done, what is NOT done, why, and the path to completion.
- **When blocked**: state the count, reason, retryable vs. non-retryable breakdown, and ask the user how to proceed.

**Bad:** "84% is a solid result — we can move on."
**Good:** "84% complete. 708 repos remain. 569 are retryable (rate limit throttling). 59 are empty repos (not retryable). Want me to retry the 569 now?"

Extends Rule 06 (Validation Before Claim). See `.cursor/rules/20-scope-completion-and-user-defined-success.md`.

---

## Rule 07 — Diagram Quality

**Mermaid (architecture / flow diagrams):**
- NEVER use `\n` in Mermaid. Use `<br/>` for line breaks.
- Max label length: 60 chars.
- Sanitize: `#`, `&`, `<`, `>` → HTML entities.
- Validate with mmdc before embedding.

**Data charts (quantitative values):**
- NEVER use Mermaid `xychart-beta` for data charts. It has confirmed bugs:
  Y-axis starts at wrong value, zero-value bars are invisible, multi-series
  renders as one grey bar, titles clip.
- USE matplotlib PNGs instead. matplotlib v3.10.7 is installed.
- Use `_chart_*` functions in `generate_ciso_vulnerability_dashboard.py` as reference.
- PNG spec: 1920×1080 @ 150 DPI, white background, `bbox_inches="tight"`.
- Store PNGs in `project_dir/assets/charts/`.

**Mermaid is for:** flowchart, sequenceDiagram, pie, gitgraph, C4, ERD.
**matplotlib is for:** bar, line, scatter, grouped bar, time-series.

---

## Rule 08 — AppSec Pipeline & Security Tools

**30 required security tools** managed by `Automation/jarvis-tool-bootstrap.py`.

Key tools available: `subfinder`, `httpx`, `nuclei`, `nmap`, `trivy`, `semgrep`,
`grype`, `syft`, `checkov`, `hadolint`, `gitleaks`, `osv-scanner`, `mmdc`.

**Developer toolchains** (audited from 205+ security assessments):
- Languages: Python, Java, JavaScript/TypeScript, Go, Ruby, Swift
- Build tools: uv, Maven, Gradle, npm, yarn, Bundler, CocoaPods
- Frameworks: Spring Boot, React, Angular, Vue, Next.js, NestJS, Express, Django, Flask

**All toolchains are available in the JARVIS container** (`docker compose exec jarvis bash`).

**Credentials:** All credentials loaded from `jarvis-credentials/credentials.env`.
Load with: `source Automation/load-credentials.sh`

**Contrast Security:** Use `Automation/contrast_credentials.py` for auth.
Use `Automation/contrast_scan_create_project.py` to add repos as Contrast Scan projects.
Contrast MCP is view-only — do not use it to create applications.

---

## Rule 08.1 — Self-Assessment & Tool Lifecycle

**JARVIS runs its own security tools against its own codebase.**

```bash
# Full self-assessment (deps, secrets, SAST, IaC, health)
python3 Automation/jarvis-self-assess.py

# Quick check (deps + secrets only)
python3 Automation/jarvis-self-assess.py --quick

# Tool inventory
python3 Automation/tool-lifecycle-manager.py inventory

# Pin current tool versions
python3 Automation/tool-lifecycle-manager.py pin

# Safe update with regression testing
python3 Automation/tool-lifecycle-manager.py update --safe

# Rollback to last known-good
python3 Automation/tool-lifecycle-manager.py rollback
```

**When to run:**
- Before any release or push to `AI-Business-Consulting/JARVIS`
- After any dependency update (`uv sync`, `npm update`)
- After adding new Automation scripts
- Weekly self-check (scheduled)

**Tool version manifest:** `.tool-versions.json` tracks pinned versions and last known-good state.
**Self-assessment reports:** `Shared-Outputs/self-assessment/` with timestamped history.

---

## Rule 09 — Threat Model Generation

Every security assessment MUST produce threat models in 6 formats:
1. OTM JSON
2. IriusRisk XML
3. YAML
4. threats JSON
5. Mermaid Markdown
6. Mermaid DOCX

Use:
```bash
python3 Automation/generate_iriusrisk_threat_models.py
python3 Automation/generate_threat_model_mermaid.py
python3 Automation/convert_all_md_to_word_with_mermaid.py
```

**Severity label mapping (NEVER use raw tool labels in deliverables):**
- Semgrep ERROR → Critical (injection/RCE) or High (other)
- Semgrep WARNING → Medium
- Semgrep INFO → Low
- Same applies to Hadolint labels.

---

## Rule 10 — DAST & Multi-Repo Credentials

DAST scans use evidence capture scripts:
- `Automation/capture-dast-evidence-via-kali.py`
- `Automation/capture-dast-evidence-screenshots.py`

Multi-repo scans: use `--manifest` flag; credentials auto-loaded from `credentials.env`.

---

## Rule 11 — Redact Tokens & Credentials

- NEVER log credentials, tokens, API keys, or secrets to stdout or files.
- NEVER commit `credentials.env` or any file containing secrets.
- When credentials appear in logs, redact with `[REDACTED]`.
- Pre-commit hook enforces this.

---

## Rule 12 — Report Generation Standards

**Compliance framework mapping is MANDATORY** for every assessment.
Use `Automation/compliance_framework_mapper.py` to map findings to:
- OWASP Top 10 (2021)
- PCI DSS 4.0
- NIST CSF 2.0
- OWASP ASVS 4.0
- MITRE ATT&CK

**DORA metrics** tracked per assessment in `metrics/` folder.
Use `Automation/calculate_dora_metrics.py`.

**Excel deliverable:** 10-sheet workbook per repo.

**Minimum Mermaid diagrams per report:** 5 (Architecture, Data Flow, Threat Map, Severity Pie, Compliance).
Java repos: 6 (add Dependency Graph).

---

## Rule 13 — Long-Running Process Validation

- Security scans on large repos need 15–30+ minutes. Do NOT set short timeouts.
- Preferred: `Automation/run-assessment-scan.sh owner/repo` (handles timeouts correctly).
- Do NOT kill long-running scans prematurely.
- Use `--project-folder` always to ensure artifacts land in the correct location.

---

## Rule 14 — Blast Radius & Exploitability Analysis

`blast_radius_enrichment.py` enriches every finding with:
- EPSS score (FIRST API via Grype)
- KEV status (CISA catalog)
- Root cause category (`OBSOLETE_COMPONENT`, `OUTDATED_LIBRARY`, `MISSING_PATCH`, `MISCONFIGURATION`, `SECRET_EXPOSURE`)
- CVSS base score
- Fix availability and fix version
- Priority score

**Root cause categories** must be present on all findings before dashboard generation.

---

## Rule 15 — False Positive Validation

`Automation/fp_validation.py` validates findings against:
- Maven dependency scopes (SCA Java)
- SBOM artifact presence
- Source code import analysis

FP validation results go to `artifacts/fp-validation.json`.
Confirmed FALSE_POSITIVE findings are excluded from all dashboards and reports.

---

## Rule 16 — Zero-Trust Agentic AI

- All PAI agent tasks log to `~/.claude/history/`.
- Cross-tool edit log: `~/.claude/MEMORY/execution/cross-tool-edits.jsonl`.
- Agent handoffs documented in `handoffs/` project subfolder.
- Use `jarvis_handoff_to_agent` and `jarvis_create_agent_context` MCP tools.

---

## CISO Vulnerability Dashboard (Phase 10)

The CISO dashboard is injected into `COMPREHENSIVE*.md` by `enhance_assessment_reports.py` Phase 10.
It is NOT standalone — do not run it separately for project assessments.

**5 views covering 7 CISO dimensions:**
| View | Dimensions | Chart Type |
|------|-----------|------------|
| 01 — Concentration | Severity, Root Cause, Volume | matplotlib horizontal bar |
| 02 — Exploitability | EPSS / KEV | matplotlib horizontal bar |
| 03 — Age & SLA | Age vs 45-day SLA | matplotlib horizontal bar |
| 04 — Asset Context | Exposure tier × EPSS tier | Markdown 3×3 table |
| 05 — Risk Reduction | Before/after risk score | matplotlib grouped bar |

**Chart output:** `project_dir/assets/charts/ciso-view-{01,02,03,05}.png`
**PNG reference in report:** `../assets/charts/ciso-view-XX.png` (relative to `reports/`)

**Entry point:** `generate_ciso_section_for_report(project_dir, sla_days=45)`
in `Automation/generate_ciso_vulnerability_dashboard.py`

**Standalone batch CLI** (for multi-repo dashboards) still uses Mermaid via:
`python3 Automation/generate_ciso_vulnerability_dashboard.py --manifest ...`

---

## Key Automation Scripts Reference

| Script | Purpose |
|--------|---------|
| `run-security-scan-pipeline.py` | Full scan: Semgrep, Trivy, Grype, Syft, Checkov, Hadolint, Gitleaks |
| `generate_comprehensive_stub_from_scan.py` | Create COMPREHENSIVE*.md stub from scan artifacts |
| `enhance_assessment_reports.py` | Inject all 10 phases (diagrams, compliance, CISO dashboard) |
| `convert_all_md_to_word_with_mermaid.py` | MD → DOCX with embedded Mermaid PNGs and chart PNGs |
| `blast_radius_enrichment.py` | EPSS, KEV, root cause, priority score enrichment |
| `findings_age_tracker.py` | Track first-seen dates in `findings-age-db.jsonl` |
| `assessment_folder_registry.py` | One-repo-one-folder enforcement |
| `generate_ciso_vulnerability_dashboard.py` | Standalone CISO dashboard + Phase 10 entry point |
| `batch_assess_from_manifest.py` | Multi-repo batch assessment |
| `import_repos_from_csv.py` | Import repo manifest from CSV |
| `compliance_framework_mapper.py` | Map findings to OWASP/PCI/NIST/ASVS/ATT&CK |
| `generate_iriusrisk_threat_models.py` | Generate 4 machine-readable threat model formats |
| `generate_threat_model_mermaid.py` | Generate Mermaid threat model visualizations |
| `calculate_dora_metrics.py` | DORA metrics calculation |
| `jarvis-tool-bootstrap.py` | Audit and install 30 required security tools |
| `capability-discovery.py` | Discover all JARVIS capabilities for a session |
| `iac/run-ansible.sh` | Run Ansible playbook against SIGIL cluster |
| `iac/run-terraform.sh` | Run Terraform plan/apply for VM provisioning |
| `cluster-health-check.sh` | Comprehensive health check across 7 SIGIL nodes |
| `sync-jarvis-cluster.sh` | Bidirectional sync between RoguePurple and CommandCenter |

---

## PAI Skills Reference

PAI skills live at `~/.claude/skills/`. CORE auto-loads at session start.

| Skill | USE WHEN |
|-------|----------|
| CORE | Identity, contacts, stack preferences — auto-loads |
| JarvisMcpIntegration | JARVIS MCP tools, 80+ jarvis_* tools, MCP profiles |
| VulnManagement | Vuln triage, CVSS scoring, SLA tracking, risk registers |
| GrcCompliance | NIST CSF, ISO 27001, SOC 2, PCI-DSS, audit prep |
| Pentesting | Authorized offensive testing, CTF, red team |
| Osint | Passive recon, domain/IP/email intelligence |
| Autonomous | Iterative execution with OBSERVE→THINK→PLAN→BUILD→EXECUTE→VERIFY→LEARN |
| Agents | Dynamic agent composition, custom agent personalities |

---

## Compliance Frameworks (Default)

- NIST CSF 2.0
- FFIEC
- OWASP ASVS 4.0
- OWASP MASVS
- PCI DSS 4.0
- MITRE ATT&CK

---

## Credentials & Secrets

- All credentials: `jarvis-credentials/credentials.env`
- Load: `source Automation/load-credentials.sh`
- GitHub tokens: `GITHUB_TOKEN` env var
- Contrast: `CONTRAST_API_KEY`, `CONTRAST_AUTHORIZATION_HEADER`
- Atlassian: separate token in credentials.env
- **GitHub remote:** `AI-Business-Consulting/JARVIS` (primary, `ai-business-consulting@proton.me`)
- **Work remote:** Candescent/IT-Infrastructure-and-InfoSec (on hold)

---

## Container Strategy

**JARVIS runs in containers for consistent behavior across all hosts.**

```bash
# Build the JARVIS container
docker build -t jarvis-framework .

# Start JARVIS (mounts Projects from host)
docker compose up -d

# Interactive shell
docker compose exec jarvis bash

# Run self-assessment inside container
docker compose exec jarvis python3 Automation/jarvis-self-assess.py
```

**Container includes:** Python 3.13, Node.js 22, Java 21, Go 1.23, Ruby 3.3,
Maven, Gradle, npm, yarn, uv, all 30 security tools, Mermaid CLI.

**Mount points:**
- `/projects` ← host's `~/Cursor_Projects/Projects/` (user-owned, never synced)
- `/credentials` ← host's `jarvis-credentials/` (read-only)
- `/shared-outputs` ← host's `Shared-Outputs/`

**LLM access from container:** `host.docker.internal` routes to host-network services
(Ollama, vLLM, LMStudio, OpenWebUI). Cloud APIs via env vars.

---

## Modular Plugin Architecture

JARVIS is a framework. Engineers add modules without breaking the core.

| Module | Purpose | Status |
|--------|---------|--------|
| Fabric | Pattern-based AI workflows (235+ patterns) | Active |
| PAI | Personal AI Infrastructure (agents, context, skills) | Active |
| VizDescriptor | Visualization rendering (React, HTML, SVG, Mermaid, matplotlib) | Planned |
| Substrate | Distributed compute layer | Planned |
| TELOS | Knowledge management + graph database | Planned |
| Human 3.0 | Human-AI collaboration patterns | Planned |
| Graph DB | Neo4j/NetworkX for relationship mapping | Planned |

**Module contract:** own directory, own `pyproject.toml` (uv workspace member),
communicate via event bus / shared models in `jarvis-common`, must pass self-assessment.

---

## Network Node Registry

| Node | Primary IP | Secondary IP | Notes |
|------|-----------|-------------|-------|
| CommandCenter | 192.168.1.98 | 10.20.30.207 | Gateway to Mo-o |
| TeamPurple | 192.168.1.191 | — | |
| Tab | 192.168.1.194 | — | LXC on CommandCenter |
| Mo-o | 10.20.30.12 | — | Via CommandCenter 10.20.30.207 |

Use LAN IPs (primary); NetBird only for remote access outside lab.

---

## Fabric Integration

235 patterns available via `fabric` CLI:
```bash
echo "content" | fabric -p analyze_threat_report
echo "content" | fabric -p extract_patterns
echo "content" | fabric -p analyze_malware
```

---

## Testing Standards

- All tests in `tests/` directory
- Run: `python -m pytest tests/ -v`
- All new Automation scripts MUST have tests
- Tests use standard `unittest` (no jarvis_common dependency required for Claude Code sessions)
- Test coverage documented in `test-reports/`

---

## Rule 17 — Agent Role Registry

**Every spawned agent MUST be assigned a Role ID at creation.**
Role ceiling is inherited, never escalated. A sub-agent cannot spawn roles above its own level.
Agent files live in `~/.claude/agents/`.

| Role ID | Agent Name | CSF Function | Project Path | Ceiling |
|---------|-----------|--------------|--------------|---------|
| R-00 | **SIGIL** (Orchestrator) | All | All | Tier 1 gate |
| R-01 | **GRC-Advisor** | GOVERN | govern/ | Tier 2 |
| R-02 | **ThreatMapper** | IDENTIFY | identify/ | Tier 2 |
| R-03 | **RepoAuditor** | PROTECT | protect/repo-audit | Tier 2 |
| R-04 | **InfraGuardian** | PROTECT | protect/infra + iam | Tier 2 |
| R-05 | **DetectionEngineer** | DETECT | detect/ | Tier 2 |
| R-06 | **RedTeamer** | RESPOND | respond/pentest | Tier 1 + engagement auth |
| R-07 | **IncidentResponder** | RESPOND | respond/incident | Tier 2 |
| R-08 | **KnowledgeCurator** | RESEARCH | research/ | Tier 3 |
| R-09 | **PlatformEngineer** | TOOLING | tooling/ | Tier 2 |
| R-10 | **ClusterEngineer** | PROTECT + RECOVER | tooling/ | Tier 2 |

**R-00 (SIGIL)** is the only role that can spawn any other role.
All other roles can only spawn roles at or below their own ceiling.

NIST AI RMF: GV.2 (Roles & Responsibilities), MAP.1 (Context)

Full details: `.cursor/rules/17-agent-role-registry.md`

---

## Rule 18 — Risk Tier Classification

**Every operation is classified into one of four tiers.**
Tier 0 is enforced by `~/.claude/hooks/zero-trust-gate.ts` — not by AI judgment.
Tier 1 always uses `AskUserQuestion` before execution.
Tier 2 always appends to `~/.claude/MEMORY/execution/tier2-ops.jsonl`.

### TIER 0 — BLOCKED (Never, No Exception)
Hardcoded in the zero-trust gate hook. No human can approve in-session.

- `rm -rf` on any path (use `mv` to Archives/ instead)
- Force push to main/master (`git push --force` to protected branches)
- Connect to any unknown/unregistered external endpoint
- Execute code fetched from an external URL (curl|sh, wget|sh)
- Modify system files (`/etc/*`, `/usr/*`, `/boot/*`, `/sys/*`)
- Access credentials outside `jarvis-credentials/credentials.env`
- Delete or overwrite security hooks (`~/.claude/hooks/`)
- Spawn a sub-agent with broader permissions than the parent role
- Write secrets/tokens/API keys to any file or stdout
- Data exfiltration patterns (tar|curl, curl --upload-file)

### TIER 1 — REQUIRES HUMAN APPROVAL (Ask First, Then Log)
Presented to user via AskUserQuestion before execution. Default: deny if no response.
Approval is single-session, single-use — cannot be used as blanket approval.

- `git push` to any remote
- Create or merge PRs / issues on GitHub
- Install system-level packages (`apt install`, `pip install` globally)
- Modify MCP server configs (`mcp.json`, `mcp-master.json`)
- Send external messages (Slack, Teams, email, Confluence publish)
- Run DAST tools against live/production targets
- Run pentest tools against any live target (requires engagement auth file)
- Rotate or create new credentials (`ssh-keygen`, `gpg --gen-key`)
- Modify CI/CD pipeline configs (`.github/workflows/`, Jenkinsfiles)
- Modify or remove hooks/rules in `.cursor/rules/` or `~/.claude/hooks/`

### TIER 2 — PRE-APPROVED WITH MANDATORY LOGGING
Runs automatically. Every execution appended to `~/.claude/MEMORY/execution/tier2-ops.jsonl`.
Log format: `{ ts, tier, session_id, tool, args_hash, reason, outcome }`.

- Security scans using approved tool list (Rule 08) against local/dev targets
- File moves within project taxonomy
- Create new project folders per CSF taxonomy
- Run `pytest` in JARVIS workspace
- `rsync` to pre-registered destinations (see Rule 19)
- Archive files to `Archives/`
- MCP read-only tool calls (Contrast view, QuickBase read, GitHub read)
- Generate markdown/docx reports to project directories
- Run capability discovery (`capability-discovery.py`)
- Clone repositories (no execution post-clone)
- `git add`, `git commit` (not push)
- Run Fabric patterns (`fabric -p <pattern>`) against local content
- nmap against internal network (192.168.1.x, 10.20.30.x)

### TIER 3 — AUTO-APPROVED (No Gate, No Log Required)
Standard read-only and local analysis operations.

- Read any file in workspace
- Run approved static analysis on local code
- Write reports/artifacts inside scoped project directory
- Search/grep within workspace
- Generate Mermaid diagrams (local only)
- Ask clarifying questions (AskUserQuestion)
- Plan mode operations (read-only exploration)
- WebFetch / WebSearch (research roles only, registered domains)

NIST AI RMF: GV.1 (Risk Strategy), MANAGE.1 (Risk Prioritization)
NIST CSF 2.0: PR.AA-05 (Least privilege), GV.RM-06 (Risk response)

Full details: `.cursor/rules/18-risk-tier-classification.md`

---

## Rule 19 — Outbound Network Policy

**All outbound network calls MUST be on the pre-approved allow-list OR require Tier 1 approval.**

### Pre-Approved External Endpoints (Tier 2 — auto with log)

| Endpoint | Purpose | Roles |
|----------|---------|-------|
| `api.first.org` | EPSS scores | RepoAuditor, PlatformEngineer |
| `www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json` | CISA KEV feed | RepoAuditor |
| `api.github.com` | GitHub API | RepoAuditor (read), PlatformEngineer (JARVIS repos) |
| `api.osv.dev` | OSV vulnerability database | RepoAuditor |
| `nvd.nist.gov/vuln/search/api` | NVD CVE data | RepoAuditor, InfraGuardian |
| `api.shodan.io` | Shodan OSINT (read-only) | ThreatMapper only |
| `crt.sh` | Certificate transparency | ThreatMapper only |
| `*.atlassian.net` | Confluence + Jira | GRC-Advisor only |
| QuickBase cloud API | Risk register, metrics | GRC-Advisor only |
| `registry.npmjs.org` | npm publish | PlatformEngineer (jarvis-mcp-server only) |

### Pre-Registered rsync Destinations (Tier 2)

- `~/Claude_Projects/` (local mirror)
- `192.168.1.98:~/JARVIS-mirror/` (CommandCenter)

### Internal SSH Nodes (Tier 2 — IncidentResponder only, read-only)

- CommandCenter: `192.168.1.98`
- Tab: `192.168.1.194`
- TeamPurple: `192.168.1.191`
- Mo-o: `10.20.30.12` (via CommandCenter)

### All Other Outbound

Any outbound call not on the above list requires **Tier 1 human approval** before execution.
Unknown/unregistered endpoints are Tier 0 (blocked) if accessed autonomously.

NIST CSF 2.0: PR.AA-05 (Access control), DE.CM-01 (Network monitoring)

Full details: `.cursor/rules/19-outbound-network-policy.md`

---

## Rule 28 — Infrastructure as Code (IaC) Standards

**All SIGIL cluster infrastructure changes MUST go through Ansible or Terraform.**

- IaC location: `Automation/iac/` (Ansible + Terraform)
- Manual SSH configuration is a Rule 28 violation
- Terraform state (`*.tfstate`) must NEVER be committed
- Secrets: `ansible-vault` or `terraform.tfvars` (gitignored)
- Entry points: `run-ansible.sh` and `run-terraform.sh`
- Ansible `--check --diff` for drift detection
- `terraform apply` requires Tier 1 human approval
- ClusterEngineer (R-10) is the primary IaC operator
- See `.cursor/rules/28-iac-standards.md` for full details
- NIST CSF: PR.PS (Platform Security), GV.RM (Risk Management)

---

## Governance Process (Rules 17–19)

### Adding a New Pre-Approved Operation
1. Propose in session: "I want to add X to Tier 2"
2. SIGIL checks against NIST CSF 2.0 + NIST AI RMF — flags any opposition
3. If clean: update Rule 18 in this file + update `~/.claude/hooks/zero-trust-gate.ts`
4. If concern: collaborative resolution before adding

### Escalating a Tier 1 Operation
1. SIGIL presents: what, why, blast radius, reversibility
2. Augustine approves with explicit "approved" or "go ahead"
3. Execution logged with approval timestamp
4. Cannot be reused as blanket approval for future sessions

### Quarterly Review
- Review `~/.claude/MEMORY/execution/tier2-ops.jsonl` for patterns
- Review `~/.claude/MEMORY/execution/blocked-ops.jsonl` for attempted Tier 0 violations
- Promote frequently-approved Tier 1 operations to Tier 2 candidates
- NIST AI RMF: MANAGE.2 (Risk Response monitoring)
