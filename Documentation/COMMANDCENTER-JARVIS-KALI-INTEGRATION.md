# CommandCenter ↔ Jarvis-Kali Integration

**Created:** 2026-01-28
**Purpose:** Test and document integration between CommandCenter (JARVIS host) and Jarvis-Kali (Kali VM with cursor-agent): backup JARVIS, transfer to Kali, and hand off work to cursor-agent.

---

## 1. Overview

- **CommandCenter:** Runs JARVIS (personal edition); can SSH to Jarvis-Kali via key (`jarvis@10.20.30.157`).
- **Jarvis-Kali:** Kali VM with security tooling (DAST, recon) and **cursor-agent** CLI for handoffs.
- **Flow:** Backup JARVIS (personal) → transfer to Jarvis-Kali → invoke cursor-agent with a handoff prompt so the agent on Kali uses the JARVIS Framework from the backup.

---

## 2. Transfer Options (from CommandCenter)

### Option A — 1-to-1 mirror (recommended)

Full copy of JARVIS (tooling, credentials, Integrations, .cursor) and optionally Projects. Same layout on remote; no redaction.

```bash
python3 Automation/mirror-jarvis-to-remote.py
python3 Automation/mirror-jarvis-to-remote.py --include-projects
```

- **JARVIS on Kali:** `/home/jarvis/JARVIS/` (1-to-1). **Projects:** `/home/jarvis/Cursor_Projects/Projects/` (with `--include-projects`).
- **credentials.env:** Mirrored at `/home/jarvis/JARVIS/jarvis-credentials/`. Re-run the mirror to push the current credentials from CommandCenter to Kali.
- Script: `Automation/mirror-jarvis-to-remote.py`; destination from kali_credentials.

### Option B — Structured backup (legacy)

From the JARVIS workspace on CommandCenter:

```bash
cd /home/augustine/Cursor_Projects/JARVIS

# Backup (personal) and transfer to Jarvis-Kali in one step
python3 Automation/jarvis-backup-manager.py --backup-personal --transfer-to jarvis@10.20.30.157:/home/jarvis/JARVIS-backup
```

- Backup is created under `Shared-Outputs/backups/jarvis-backup-YYYYMMDD_HHMMSS/`.
- Contents are **rsync**’d to `jarvis@10.20.30.157:/home/jarvis/JARVIS-backup/` (jarvis-core, pai-core, configs, credentials, etc.).
- **JARVIS “root” on Kali** = `/home/jarvis/JARVIS-backup/jarvis-core` (Automation, Documentation, jarvis-mcp-server, etc.).

Credentials: use `jarvis-credentials/credentials.env` or `source Automation/load-credentials.sh`; SSH key must work for `jarvis@10.20.30.157`.

---

## 3. cursor-agent on Jarvis-Kali

- **Binary:** `/home/jarvis/.local/bin/cursor-agent` (not on default non-interactive PATH).
- **Usage:** `cursor-agent [options] [prompt...]`
  - `--workspace <path>` — workspace directory (e.g. `/home/jarvis/JARVIS`).
  - `--print` — non-interactive; print responses to console (for SSH/scripts).
  - Prompt can be passed as arguments.

### 3.1 Agent must follow JARVIS Framework rules

The workspace at `/home/jarvis/JARVIS` contains `.cursorrules`. When handing off to cursor-agent, **include instructions so the agent follows JARVIS rules**: run capability discovery first, state results, use framework-first approach, and save project files to `/home/jarvis/Cursor_Projects/Projects/{Project-Name}/`.

**Standard handoff prompt** (use this so the agent follows JARVIS rules):

```text
You are working in the JARVIS Framework workspace (1-to-1 copy at /home/jarvis/JARVIS). You MUST follow the rules in .cursorrules.

MANDATORY first steps:
1. Run capability discovery: python3 Automation/capability-discovery.py --format json --output .cursor/capability-report.json
2. State the result: "Capability discovery complete. Found X tools, Y patterns..." and report any errors.
3. Check .cursor/capability-report.json and use framework-first approach (existing JARVIS tools and Automation/ scripts before creating new code).

Project files on this host go to: /home/jarvis/Cursor_Projects/Projects/{Project-Name}/.

After that, proceed with: [YOUR TASK]
```

**Canonical handoff doc (project):** `~/Cursor_Projects/Projects/Kali-VM-DAST-Integration/handoffs/CURSOR-AGENT-JARVIS-RULES-HANDOFF.md`

**Example (from CommandCenter via SSH):**

```bash
ssh jarvis@10.20.30.157 '/home/jarvis/.local/bin/cursor-agent --workspace /home/jarvis/JARVIS --print "You are working in the JARVIS Framework workspace at /home/jarvis/JARVIS. You MUST follow .cursorrules. MANDATORY: 1) Run capability discovery (python3 Automation/capability-discovery.py --format json --output .cursor/capability-report.json). 2) State results. 3) Use framework-first approach. Project files go to /home/jarvis/Cursor_Projects/Projects/{Project-Name}/. Then summarize what DAST tools are available on this VM."'
```

To run **on** Jarvis-Kali (terminal there), ensure `~/.local/bin` is in PATH and use the same handoff text so the agent follows JARVIS rules:

```bash
cd /home/jarvis/JARVIS
cursor-agent --workspace . --print "You are working in the JARVIS Framework. You MUST follow .cursorrules. MANDATORY: run capability discovery first, state results, use framework-first. Project files: /home/jarvis/Cursor_Projects/Projects/{Project-Name}/. Then [YOUR TASK]."
```

---

## 4. Test Result (2026-01-28)

1. **Backup + transfer:** Succeeded; files present at `jarvis@10.20.30.157:/home/jarvis/JARVIS-backup/`.
2. **cursor-agent handoff:** Succeeded; agent used `--workspace /home/jarvis/JARVIS-backup/jarvis-core` and `--print`, attempted capability discovery, and returned a summary of available components (jarvis-mcp-server, jarvis-common, Automation, config, Documentation, Knowledge-Base, .cursor/rules) and noted missing pieces (Integrations/, pyyaml, etc.) from the partial backup.

---

## 5. References

- **1-to-1 mirror:** `Automation/mirror-jarvis-to-remote.py` (full framework + optional Projects).
- Backup manager: `Automation/jarvis-backup-manager.py` (e.g. `--transfer-to user@host:path`).
- Kali SSH credentials: `Automation/kali_credentials.py`, `Documentation/KALI-VM-DAST-INTEGRATION.md`.
- Cursor CLI / cursor-agent: Cursor docs (CLI, agent modes, cloud handoff).
