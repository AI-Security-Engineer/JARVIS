# Product Requirements Document: Candescent JARVIS on GoodAI (macOS)

**Version:** 1.0  
**Created:** 2026-03-14  
**Companion TRD:** Documentation/TRD-Candescent-JARVIS-GoodAI-Mac.md  
**Companion ADR:** Documentation/adr/ADR-001-candescent-jarvis-goodai-macos.md  

---

## 1. Overview

Candescent JARVIS (IT-Infrastructure-and-InfoSec/JARVIS) is deployed on GoodAI (macOS) so that corporate GitHub security reviews can be run natively on the Mac using the user's configured GitHub CLI and work identity. Artifacts are written under `~/Cursor_Projects/Projects/protect/repo-audit/` per JARVIS Framework Rule 03.

---

## 2. Objectives

- Enable Candescent security engineers to run repository security assessments from GoodAI (Mac) without requiring Kali or personal JARVIS for work repos.
- Use a single work identity (GitHub CLI and tokens) on the Mac; no personal credentials in the Candescent JARVIS clone.
- Produce scan artifacts (SBOM, SAST/SCA findings, COMPREHENSIVE stub, etc.) in the standard JARVIS project folder layout for downstream reporting and compliance.

---

## 3. Target Audience

- **Primary:** Security engineer using GoodAI (Mac) with work GitHub account (e.g. github-work) for IT-Infrastructure-and-InfoSec and dfh-digital-insight repos.
- **Secondary:** Operators who trigger scans from RoguePurple (192.168.1.250, Kali) via SSH or who maintain the GoodAI deployment.

---

## 4. Functional Requirements

| ID | Requirement | Acceptance |
|----|--------------|------------|
| FR1 | Clone IT-Infrastructure-and-InfoSec/JARVIS on GoodAI at `~/Cursor_Projects/JARVIS`. | Repo present; git remote points to work org. |
| FR2 | Install dependencies on GoodAI using install-jarvis-macos.sh (Homebrew, Brewfile, pipx, tool bootstrap). | Capability discovery reports expected Rule 08 tools (Mac subset). |
| FR3 | Configure jarvis-credentials/credentials.env on GoodAI with work GitHub token(s) (GITHUB_WORK_TOKEN or GITHUB_ENTERPRISE_ADMIN_TOKEN). | source load-credentials.sh exports GITHUB_*; no personal tokens. |
| FR4 | Configure GitHub CLI on GoodAI for work host (e.g. github-work). | gh auth status --hostname github-work shows authenticated. |
| FR5 | Run at least one full assessment scan: run-assessment-scan.sh owner/repo. | Project folder created under ~/Cursor_Projects/Projects/protect/repo-audit/ with scan artifacts. |
| FR6 | Candescent personal-content audit passes on the cloned JARVIS repo. | audit_candescent_repos_for_personal_content.py reports no findings (or only allowed patterns). |

---

## 5. Non-Functional Requirements

| ID | Requirement |
|----|-------------|
| NFR1 | Install is idempotent: re-running install-jarvis-macos.sh does not break existing setup. |
| NFR2 | No personal content in work repo: Candescent audit patterns (config/candescent-audit-patterns.yaml) are enforced before treating the tree as the deployment source. |
| NFR3 | Access from Kali to GoodAI is SSH key–only; no password in credentials.env. |
| NFR4 | Documentation (ADR, PRD, TRD, runbook, test cases) is maintained and cross-linked. |

---

## 6. User Stories

- **US1:** As a security engineer on GoodAI, I run `./Automation/run-assessment-scan.sh IT-Infrastructure-and-InfoSec/some-repo` so that I get a full security assessment with artifacts under my Projects folder.
- **US2:** As an operator on Kali, I run a test script that SSHs to GoodAI and verifies clone, install, and capability report so that I can confirm the deployment without logging into the Mac.
- **US3:** As a security engineer, I use Cursor on GoodAI with the cloned JARVIS workspace so that MCP and automation use the same paths and credentials as the CLI.

---

## 7. Success Criteria

- **SC1:** SSH key–only auth from Kali to GoodAI (no password prompt).  
- **SC2:** Candescent JARVIS clone present on GoodAI at ~/Cursor_Projects/JARVIS.  
- **SC3:** Capability report shows expected Rule 08 tools (Mac subset); no critical missing tools for repo scans.  
- **SC4:** One successful run-assessment-scan.sh with artifacts under ~/Cursor_Projects/Projects/protect/repo-audit/.  
- **SC5:** Candescent personal-content audit passes on the cloned repo.

---

## 8. Out of Scope

- Migrating personal JARVIS to GoodAI.  
- Running DAST/Kali-specific tools on GoodAI (only Mac-supported tools are in scope).  
- Automating credential creation (operator configures credentials.env and gh auth manually or via secure process).

---

## 9. References

- TRD: Documentation/TRD-Candescent-JARVIS-GoodAI-Mac.md  
- ADR: Documentation/adr/ADR-001-candescent-jarvis-goodai-macos.md  
- Runbook: Documentation/Candescent-JARVIS-GoodAI-Mac-Runbook.md  
- Test cases: Documentation/Testing/Candescent-JARVIS-GoodAI-Mac-Test-Cases.md  
- Candescent audit: Documentation/CANDESCENT-REPOS-AUDIT.md  
- Install: Documentation/INSTALL-MACOS.md, Automation/install-jarvis-macos.sh
