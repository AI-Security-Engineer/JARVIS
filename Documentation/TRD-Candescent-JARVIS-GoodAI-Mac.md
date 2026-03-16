# TRD: Candescent JARVIS on GoodAI (macOS)

**Technical Requirements Document**  
**JARVIS Framework – Candescent JARVIS on GoodAI (Mac)**  
**Companion to:** PRD-Candescent-JARVIS-GoodAI-Mac.md  

---

## 1. Entry Points

| Entry Point | Purpose |
|-------------|---------|
| `Automation/install-jarvis-macos.sh` | Install dependencies on GoodAI (Homebrew, Brewfile, pipx, tool bootstrap). Darwin only. |
| `Automation/run-assessment-scan.sh` | Run full repo assessment; requires load-credentials.sh and --project-folder routing. |
| `Automation/capability-discovery.py` | Discover tools and write .cursor/capability-report.json. |
| `Automation/jarvis-tool-bootstrap.py` | Audit/install Rule 08 tools; --regen updates capability inventory. |
| `Automation/goodai_credentials.py` | Resolve GoodAI SSH host, user, key_path (used from Kali only). |
| `Automation/test-candescent-jarvis-on-goodai.sh` | Orchestrator: SSH from Kali to verify clone, install, capability, optional scan. |

---

## 2. Environment

| Variable / Location | Purpose |
|---------------------|---------|
| `JARVIS_ROOT` | JARVIS repo root; on GoodAI typically ~/Cursor_Projects/JARVIS. |
| `JARVIS_PROJECTS_DIR` | Optional; defaults to ~/Cursor_Projects/Projects. |
| `jarvis-credentials/credentials.env` | Work GitHub token(s): GITHUB_WORK_TOKEN or GITHUB_ENTERPRISE_ADMIN_TOKEN; optional GITHUB_API_URL for GHE. |
| `gh auth status --hostname github-work` | Work GitHub CLI identity; required for cloning private work repos and for pipeline clone. |

---

## 3. Data Flow

1. **RoguePurple (192.168.1.250, Kali):** Resolve GoodAI SSH via `goodai_credentials.py` (host, user, key_path).  
2. **RoguePurple → GoodAI (SSH):** Create ~/Cursor_Projects on GoodAI, clone IT-Infrastructure-and-InfoSec/JARVIS to ~/Cursor_Projects/JARVIS. Optionally use GoodAI’s Cursor CLI (`agent` / `cursor`) for agent-to-agent sync or command execution.  
3. **GoodAI (192.168.1.248, macOS):** Run install-jarvis-macos.sh (brew, Brewfile, uv/pipx, jarvis-tool-bootstrap.py --regen).  
4. **GoodAI:** Configure credentials.env and gh auth (work).  
5. **GoodAI:** Run run-assessment-scan.sh owner/repo; pipeline clones target repo to ~/Cursor_Projects/Projects/protect/repo-audit/<owner>-<repo>/security-scan-repos/, runs Semgrep, Trivy, OSV-Scanner, Syft, etc., writes artifacts.  
6. **Validation:** Project folder and artifacts present; logs under Shared-Outputs/logs/.

See Documentation/Candescent-JARVIS-GoodAI-Mac-Runbook.md for the Mermaid data flow diagram, runbook, and config checklist.

---

## 4. Validation and Success Criteria

- **Rule 08 (Mac subset):** Semgrep, Trivy, Grype, Syft, OSV-Scanner, Gitleaks, Checkov, Hadolint, tfsec, gh are expected on Mac via Brewfile/pipx. Java-based (e.g. dependency-check) may be optional on Mac; document gaps in capability report.  
- **Success criteria:** As in PRD (SC1–SC5). Enforced by test cases and Automation/test-candescent-jarvis-on-goodai.sh where applicable.

---

## 5. Platform Commands (GoodAI = macOS)

| Action | Command / note |
|--------|-----------------|
| Clone JARVIS | `cd ~/Cursor_Projects && git clone <work-jarvis-url> JARVIS` or `gh repo clone IT-Infrastructure-and-InfoSec/JARVIS JARVIS` |
| Install deps | `./Automation/install-jarvis-macos.sh` (from JARVIS root) |
| Brew bundle | `brew bundle --file=Brewfile --no-lock` |
| Tool bootstrap | `python3 Automation/jarvis-tool-bootstrap.py --regen --quiet` |
| Capability discovery | `python3 Automation/capability-discovery.py --format json --output .cursor/capability-report.json` |
| Load creds | `source Automation/load-credentials.sh` |
| Run scan | `./Automation/run-assessment-scan.sh owner/repo` |
| Projects path | `~/Cursor_Projects/Projects/protect/repo-audit/` |

---

## 6. References

- PRD: Documentation/PRD-Candescent-JARVIS-GoodAI-Mac.md  
- ADR: Documentation/adr/ADR-001-candescent-jarvis-goodai-macos.md  
- Runbook: Documentation/Candescent-JARVIS-GoodAI-Mac-Runbook.md  
- Test cases: Documentation/Testing/Candescent-JARVIS-GoodAI-Mac-Test-Cases.md  
- GoodAI SSH: Documentation/GOODAI-SSH-KEY-SETUP.md
