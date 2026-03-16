# Candescent JARVIS on GoodAI (macOS) — Test Cases

**Companion to:** PRD-Candescent-JARVIS-GoodAI-Mac.md, TRD-Candescent-JARVIS-GoodAI-Mac.md  
**Created:** 2026-03-14  

---

## Test Cases

| ID | Description | Steps | Expected | Pass/Fail |
|----|--------------|-------|----------|-----------|
| **TC1** | SSH key-only from Kali to GoodAI | From Kali JARVIS root run: `./Automation/setup-goodai-ssh-key.sh` | Output: "SSH key-only auth succeeded." Exit 0. | |
| **TC2** | Clone IT-Infrastructure-and-InfoSec/JARVIS on GoodAI | Run: `./Automation/clone-candescent-jarvis-to-goodai.sh [url]` | No SSH password prompt. Repo at ~/Cursor_Projects/JARVIS on GoodAI with .git. | |
| **TC3** | Run install-jarvis-macos.sh and verify capability report | Run: `./Automation/run-install-jarvis-on-goodai.sh` | Install completes; ~/Cursor_Projects/JARVIS/.cursor/capability-report.json exists; tool count documented. | |
| **TC4** | Load credentials and gh auth (work) on GoodAI | On GoodAI: `source Automation/load-credentials.sh` then `gh auth status --hostname github-work` | GITHUB_* set (no echo of secrets); gh shows authenticated for work host. | |
| **TC5** | Run run-assessment-scan.sh and verify artifacts | On GoodAI or from Kali: `./Automation/run-assessment-scan-on-goodai.sh owner/repo` | Project folder under ~/Cursor_Projects/Projects/protect/repo-audit/; security-scan-repos and artifacts present. | |
| **TC6** | Candescent personal-content audit on cloned repo | On GoodAI: `cd ~/Cursor_Projects/JARVIS && python3 Automation/audit_candescent_repos_for_personal_content.py . --repo-name IT-Infrastructure-and-InfoSec/JARVIS` | No findings (or only allowlisted); report in Shared-Outputs/audits/. | |

---

## Success Criteria (from PRD)

- **SC1:** SSH key-only auth from Kali to GoodAI (no password).
- **SC2:** Candescent JARVIS clone present on GoodAI at ~/Cursor_Projects/JARVIS.
- **SC3:** Capability report shows expected Rule 08 tools (Mac subset); no critical missing tools.
- **SC4:** One successful run-assessment-scan.sh with artifacts under ~/Cursor_Projects/Projects/protect/repo-audit/.
- **SC5:** Candescent audit passes (no personal content in work repo).

---

## Orchestrator Script

Run from Kali (personal JARVIS root):

```bash
./Automation/test-candescent-jarvis-on-goodai.sh
```

Optional scan (from Kali):

```bash
./Automation/test-candescent-jarvis-on-goodai.sh --scan owner/repo
```

The orchestrator verifies: SSH, clone presence, install/capability; optionally runs a single assessment scan and reports pass/fail.
