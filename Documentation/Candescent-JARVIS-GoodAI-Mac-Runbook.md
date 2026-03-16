# Candescent JARVIS on GoodAI (macOS) — Runbook

**One-page operator runbook.**  
**Companion:** ADR-001, PRD-Candescent-JARVIS-GoodAI-Mac.md, TRD-Candescent-JARVIS-GoodAI-Mac.md  

**Hosts:** RoguePurple = 192.168.1.250 (Kali Linux, personal JARVIS). GoodAI = 192.168.1.248 (macOS). JARVIS-Kali = 10.20.30.157 (Kali VM). SSH to GoodAI: `ssh GoodAI@192.168.1.248`.

**Credentials:** This workflow uses `jarvis-credentials/credentials.env` for authentication and syncing to the Candescent work environment only (IT-Infrastructure-and-InfoSec/JARVIS, GoodAI). Do not paste, attach, or display credentials.env (or any tokens/keys from it) in Cursor chat or send them to the AI model. Scripts source the file locally; the system is configured to use it only via those scripts. See `.cursor/rules/31-credentials-env-candescent-only.md` and Rule 11 (redaction).

---

## Prerequisites

- SSH key–only access from RoguePurple (or any host) to GoodAI: `ssh GoodAI@192.168.1.248` (no password). See Documentation/GOODAI-SSH-KEY-SETUP.md.
- Work GitHub token for Candescent (GITHUB_WORK_TOKEN or GITHUB_ENTERPRISE_ADMIN_TOKEN).
- Cursor (and Cursor CLI, e.g. `agent`) installed on GoodAI (Mac).

---

## Data Flow Diagram

```mermaid
flowchart LR
  subgraph rogue [RoguePurple 192.168.1.250 Kali]
    A[goodai_credentials]
    B[SSH invoker]
  end
  subgraph goodai [GoodAI 192.168.1.248 macOS]
    C[Clone IT-Infra/JARVIS]
    D[install-jarvis-macos.sh]
    E[credentials.env + gh auth]
    F[run-assessment-scan.sh]
    G[Projects/protect/repo-audit]
  end
  A --> B
  B --> C
  C --> D
  D --> E
  E --> F
  F --> G
```

---

## Create the repo (one-time, org admin)

If **IT-Infrastructure-and-InfoSec/JARVIS** does not exist yet, create it (run locally with your full admin **gh** auth):

```bash
# Use work host if you use hostname alias (e.g. github-work)
export GH_HOST=github-work   # optional
./Automation/create_candescent_jarvis_repo.sh
```

- Creates **IT-Infrastructure-and-InfoSec/JARVIS** with **internal** visibility: all Candescent org members can clone (no per-user collaborators).
- If your org does not support internal repos: `VISIBILITY=private ./Automation/create_candescent_jarvis_repo.sh`, then grant access via repo Settings or org base permissions.

Then push framework content: use **Before deploying to GoodAI** below (export + WORK_CLONE_DIR + push).

---

## Clone URL

- **Default:** `https://github.com/IT-Infrastructure-and-InfoSec/JARVIS.git`
- **Override:** Set `CANDESCENT_JARVIS_CLONE_URL` or pass URL as first argument to clone script.

**If clone fails from RoguePurple** (e.g. "could not read Username for 'https://github.com'"): GitHub auth is required on GoodAI. On GoodAI (SSH in or use the Mac directly), run:
```bash
gh auth login
# or for work host: gh auth login --hostname github.com --hostname-alias github-work
```
Then either re-run from RoguePurple: `./Automation/clone-candescent-jarvis-to-goodai.sh`, or on GoodAI:
```bash
mkdir -p ~/Cursor_Projects && gh repo clone IT-Infrastructure-and-InfoSec/JARVIS ~/Cursor_Projects/JARVIS
```

---

## Before deploying to GoodAI: sync work repo

So that GoodAI gets the latest Candescent JARVIS, update IT-Infrastructure-and-InfoSec/JARVIS first:

1. **Export and apply to work clone** (from personal JARVIS root, e.g. RoguePurple):
   ```bash
   ./Automation/sync_jarvis_to_candescent.sh
   # With a local clone of the work repo:
   WORK_CLONE_DIR=~/path/to/JARVIS-work ./Automation/sync_jarvis_to_candescent.sh
   # Then push (manual or PUSH=1): script prints the git push command.
   ```
2. **On GoodAI:** Pull latest (if already cloned) or run clone + install (steps 2–3 below).

See Documentation/CANDESCENT-REPOS-AUDIT.md for export-based sync and pre-push audit.

---

## Commands (from RoguePurple / Kali)

| Step | Command |
|------|---------|
| 0. Sync to work repo | `./Automation/sync_jarvis_to_candescent.sh` (+ WORK_CLONE_DIR then push) |
| 1. Verify SSH | `./Automation/setup-goodai-ssh-key.sh` |
| 2. Clone to GoodAI | `./Automation/clone-candescent-jarvis-to-goodai.sh [url]` |
| 3. Install on GoodAI | `./Automation/run-install-jarvis-on-goodai.sh` |
| 4. Run scan (from RoguePurple) | `./Automation/run-assessment-scan-on-goodai.sh owner/repo` |
| 5. Verify all | `./Automation/test-candescent-jarvis-on-goodai.sh` |

## Optional: Cursor-to-Cursor (agent-to-agent) on GoodAI

GoodAI has Cursor CLI installed (e.g. `agent`). Theoretically this agent (on RoguePurple) can drive GoodAI by SSH and invoke Cursor there to sync JARVIS or run commands. Example pattern (from RoguePurple):

```bash
ssh GoodAI@192.168.1.248 'cd ~/Cursor_Projects/JARVIS && agent "Run capability discovery"'
```

Use this pattern for future automation that delegates work to GoodAI’s Cursor agent instead of raw shell commands.

---

## Config Checklist (on GoodAI)

1. **Credentials:** Create or edit `~/Cursor_Projects/JARVIS/jarvis-credentials/credentials.env` with work-only values:
   - `GITHUB_WORK_TOKEN=` or `GITHUB_ENTERPRISE_ADMIN_TOKEN=`
   - Optional: `GITHUB_API_URL=` for GHE.
   - Do not copy personal JARVIS credentials from Kali.

2. **GitHub CLI:** On GoodAI run:
   - `gh auth status`
   - If work not configured: `gh auth login --hostname github.com` (or GHE) and use hostname alias for work (e.g. github-work).
   - Verify: `gh auth status --hostname github-work` shows authenticated.

3. **Load and test:** `cd ~/Cursor_Projects/JARVIS && source Automation/load-credentials.sh && gh repo view IT-Infrastructure-and-InfoSec/JARVIS` (or equivalent).

---

## Run a Scan (on GoodAI)

```bash
cd ~/Cursor_Projects/JARVIS
source Automation/load-credentials.sh
./Automation/run-assessment-scan.sh owner/repo
```

Artifacts: `~/Cursor_Projects/Projects/protect/repo-audit/<owner>-<repo>/`.

**If clone or collaborators/updates fail** (e.g. 403, "not updating"): the pipeline normally uses `GITHUB_ENTERPRISE_ADMIN_TOKEN` or `GITHUB_WORK_TOKEN` first. To use the Full Admin token from `credentials.env` (`GITHUB_ENTERPRISE_ADMIN_FULL_TOKEN`), set:

```bash
export JARVIS_USE_FULL_ADMIN_TOKEN=1
./Automation/run-assessment-scan.sh owner/repo
```

---

## Re-run Tests

From RoguePurple (personal JARVIS root):

```bash
./Automation/test-candescent-jarvis-on-goodai.sh
```

Optional: run one assessment from Kali and verify artifacts on GoodAI:

```bash
./Automation/test-candescent-jarvis-on-goodai.sh --scan owner/repo
```

---

## References

- **ADR:** Documentation/adr/ADR-001-candescent-jarvis-goodai-macos.md  
- **PRD:** Documentation/PRD-Candescent-JARVIS-GoodAI-Mac.md  
- **TRD:** Documentation/TRD-Candescent-JARVIS-GoodAI-Mac.md  
- **Test cases:** Documentation/Testing/Candescent-JARVIS-GoodAI-Mac-Test-Cases.md  
- **GoodAI SSH:** Documentation/GOODAI-SSH-KEY-SETUP.md  
- **Candescent audit:** Documentation/CANDESCENT-REPOS-AUDIT.md  
