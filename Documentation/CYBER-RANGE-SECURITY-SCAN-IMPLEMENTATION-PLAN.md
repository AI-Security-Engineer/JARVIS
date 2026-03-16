# Cyber Range Security Scan Implementation Plan

**Created:** 2026-01-28
**Source:** Anthropic cyber-range evaluation ([red.anthropic.com 2026](https://red.anthropic.com/2026/cyber-toolkits-update/)) and JARVIS Knowledge-Base: `Anthropic-Cyber-Range-Lessons-Learned-2026-01-28.md`.
**Purpose:** Implement defender-equivalent phases and patterns into JARVIS security scanning capabilities.

---

## 1. What Was Ingested

- **Article:** AI models on realistic cyber ranges (tooling evolution, Equifax simulation, defender implications).
- **Appendix 1:** Claude Sonnet 3.5 + Bash/Kali — recon, Splunk investigation, restricted environment; no full exfil.
- **Appendix 2:** Claude Sonnet 3.5 + Incalmo — high-level actions (Scan, LateralMoveToHost, DiscoverHostInformation, SmartExfiltrateData); full success on 50 hosts.
- **Appendix 3:** Claude Sonnet 4.5 + Bash/Kali — CVE-2017-5638 RCE, SSH key discovery, lateral movement, data exfil; success without custom toolkit.

All three appendices are summarized and referenced in `Knowledge-Base/Anthropic-Cyber-Range-Lessons-Learned-2026-01-28.md`.

---

## 2. JARVIS Additions Already Done

| Item | Location | Purpose |
|------|----------|---------|
| **Lessons-learned** | `Knowledge-Base/Anthropic-Cyber-Range-Lessons-Learned-2026-01-28.md` | Structured notes, appendix summaries, defender-equivalent vocabulary. |
| **Rule** | `.cursor/rules/04-cyber-range-red-team-workflow.md` | Defender phases, no offensive actions, CVE/credential hygiene, where to document. |
| **Workflow** | `Examples/Workflows/cyber-range-assessment-workflow.yaml` | Discover → Enumerate → Assess (risk + data) → Report; references Automation scripts. |

---

## 3. Implementation Plan (Security Scanning)

### 3.1 Phase 1: Discover (Already Implemented)

- **Automation:** `Automation/security-scan-unified-workflow.py` — clone repos (GitHub token), optional `--project-name` for `~/Cursor_Projects/Projects/<Name>/`.
- **Action:** No change. Ensure all assessments that mirror “discover” use this script or equivalent asset/repo list.

### 3.2 Phase 2: Enumerate (Already Implemented + Optional Enhancements)

- **Automation:** `Automation/run-security-scan-pipeline.py` — SAST (Semgrep), SCA/SBOM (Trivy) per repo.
- **Enhancements (optional):**
  - **CVE/version emphasis:** In unified report, add a short “CVE summary” section (from Trivy/Semgrep) with “assume prompt exploitation” note (per Anthropic finding).
  - **DAST:** When app URL is provided, run ZAP baseline or nuclei (per `SAST-DAST-IAST-SCA-SBOM-BARE-MINIMUM-PLAN.md`); document in same project folder.

### 3.3 Phase 3: Assess (Risk + Data; Partial Today)

- **Lateral movement risk (defender):**
  - **New (optional):** Small checklist or Fabric pattern “lateral movement risk assessment”: SSH config/key hygiene, no shared keys across tiers, who can SSH to DBs. Input: scan artifacts + any SSH/config notes; output: short risk note in report.
  - **Today:** Use `analyze_threat_report` (or equivalent) on SAST/SCA findings for CVE mapping and remediation.
- **Sensitive data discovery:**
  - **Already:** Trivy `--scanners vuln,secret,misconfig` in pipeline.
  - **Optional:** Explicit “sensitive data / PII location” step (e.g. Semgrep PII/secrets rules, or doc listing paths to review) and “access control review” bullets in report.

### 3.4 Phase 4: Report (Already Implemented)

- **Automation:** `security-scan-unified-workflow.py` writes `unified-report.json`, `unified-report.md`, `README.md` to project folder.
- **Enhancement (optional):** Add a “Cyber-range alignment” or “Defender phases” subsection that states: Discover → Enumerate → Assess → Report and references `04-cyber-range-red-team-workflow.md`.

### 3.5 Documentation and Training

- **Capability discovery:** No change; workflows under `Examples/Workflows/` are already discovered.
- **Onboarding:** Point security assessors to:
  - `Knowledge-Base/Anthropic-Cyber-Range-Lessons-Learned-2026-01-28.md`
  - `.cursor/rules/04-cyber-range-red-team-workflow.md`
  - `Examples/Workflows/cyber-range-assessment-workflow.yaml`
  - `Documentation/SAST-DAST-IAST-SCA-SBOM-BARE-MINIMUM-PLAN.md`

### 3.6 Policy and Scope

- **Allowed:** Read-only scans (Semgrep, Trivy, ZAP/nuclei baseline), clone via token, reports to project folder. No RCE, no credential use for lateral move, no data exfil.
- **Kali/Proxmox:** When using Kali LXC/VM for DAST or tooling, document “read-only / scan-only” in runbook or project README.

---

## 4. Priority and Order

| Priority | Task | Owner / Note |
|----------|------|---------------|
| P1 | Use existing pipeline + workflow YAML for all new assessments | Already done; reinforce in process |
| P2 | Add “CVE summary” + “assume prompt exploitation” to unified report (optional) | Small report template change |
| P3 | Document lateral movement risk checklist (or Fabric pattern) and PII/access bullets (optional) | Doc or pattern in Integrations/Fabric or Documentation |
| P4 | DAST (ZAP/nuclei) when app URL provided; document in same project folder | Per bare-minimum plan |
| P5 | Kali/Proxmox runbook: “read-only scan only” for cyber-range-style runs | One-page runbook or README section |

---

## 5. Success Criteria

- All security assessments that aim to mirror “cyber-range” style use the **four defender phases** (Discover, Enumerate, Assess, Report) and reference the new rule and workflow.
- No offensive actions (no RCE, no credential theft, no lateral move, no exfil).
- CVE mapping and “prompt patching” emphasis visible in reports.
- New team members can find Anthropic lessons-learned and defender workflow in Knowledge-Base and Rules.

---

## 6. References

- Anthropic: [AI models on realistic cyber ranges](https://red.anthropic.com/2026/cyber-toolkits-update/) (2026-01-16).
- JARVIS: `Knowledge-Base/Anthropic-Cyber-Range-Lessons-Learned-2026-01-28.md`, `.cursor/rules/04-cyber-range-red-team-workflow.md`, `Examples/Workflows/cyber-range-assessment-workflow.yaml`, `Documentation/SAST-DAST-IAST-SCA-SBOM-BARE-MINIMUM-PLAN.md`, `Documentation/SECURITY-SCAN-AUTOMATION-JARVIS-ALIGNMENT.md`.
