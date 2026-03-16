# ADR-001: Deploy Candescent JARVIS on GoodAI (macOS) for Corporate GitHub Security Reviews

**Status:** Accepted  
**Date:** 2026-03-14  
**Context:** JARVIS Framework deployment for Candescent corporate security assessments on macOS.

---

## Decision

Deploy the Candescent version of JARVIS (IT-Infrastructure-and-InfoSec/JARVIS) natively on GoodAI (macOS Tahoe 26.3.1) so that GitHub security reviews run on the Mac using the user's configured GitHub CLI and work identity, with artifacts under `~/Cursor_Projects/Projects/protect/repo-audit/`.

---

## Context

- **Personal JARVIS** runs on RoguePurple (192.168.1.250, Kali Linux); same host as JARVIS-Kali-style tooling. Uses SSH key–only access to GoodAI via `Automation/goodai_credentials.py`.
- **Corporate JARVIS** lives in the work org: `IT-Infrastructure-and-InfoSec/JARVIS`. Scans must use work GitHub identity (e.g. github-work) and produce Candescent-compliant outputs.
- **GoodAI** is a macOS host at 192.168.1.248 with Cursor (and Cursor CLI, e.g. `agent`) already installed; SSH key–only auth: `ssh GoodAI@192.168.1.248`.

Running scans from Kali against work repos would require either cross-OS path handling, copying work credentials to Kali, or complex remote execution. Native deployment on GoodAI keeps credentials and `gh` on the Mac and aligns with Cursor-on-Mac usage.

---

## Options Considered

1. **Run all scans from Kali only**  
   Use personal JARVIS to clone work repos and run the pipeline on Kali. Rejected: work GitHub token and `gh` identity would live on Kali; path and OS differences (Linux vs Mac) complicate Cursor/MCP usage on GoodAI and duplicate credential handling.

2. **Native clone/install on GoodAI**  
   Clone IT-Infrastructure-and-InfoSec/JARVIS on GoodAI, install dependencies via Brewfile and install-jarvis-macos.sh, configure work credentials and `gh` on the Mac, run `run-assessment-scan.sh` on GoodAI. Chosen: single place for work identity and artifacts; Cursor on Mac can use the same project paths and MCP.

---

## Consequences

- **Mac-specific commands and paths:** All install and run commands on GoodAI use macOS tools (brew, xcode-select, pipx) and Mac paths (e.g. `/Users/GoodAI/Cursor_Projects/Projects`). Documentation and scripts must use Darwin-compatible commands.
- **macOS test matrix:** Capability report and Rule 08 tool coverage on Mac may differ from Kali (e.g. some DAST/recon tools Linux-only). TRD documents the Mac subset and any scan limitations.
- **GoodAI credential usage:** Kali uses `goodai_credentials.py` only for SSH (host, user, key_path). GoodAI uses `jarvis-credentials/credentials.env` with work GitHub token(s); no GoodAI SSH password is stored.
- **Operational:** One-time clone and install on GoodAI; ongoing scans run on GoodAI. Kali may still drive automation (e.g. SSH to run commands) or operators may run directly on the Mac.

---

## References

- **PRD:** Documentation/PRD-Candescent-JARVIS-GoodAI-Mac.md  
- **TRD:** Documentation/TRD-Candescent-JARVIS-GoodAI-Mac.md  
- **Runbook:** Documentation/Candescent-JARVIS-GoodAI-Mac-Runbook.md  
- **GoodAI SSH:** Documentation/GOODAI-SSH-KEY-SETUP.md, Automation/goodai_credentials.py
