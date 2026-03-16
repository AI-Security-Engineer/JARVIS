# Kali VM DAST Integration

> **NOTE:** This document covers DAST-only integration (ZAP, Nuclei, Nikto). For the complete security tooling reference covering all 25+ tools (SAST, SCA, SBOM, Secrets, DAST, RECON, IaC, Container), see **[Documentation/KALI-SECURITY-TOOLING.md](KALI-SECURITY-TOOLING.md)**.

**Created:** 2026-01-28
**Updated:** 2026-02-12
**Purpose:** Use an existing Kali Linux VM (SSH + Proxmox console) for DAST (ZAP, Nuclei, Nikto) in a stable, credential-based way. Defender-only: scan-only, no exploit execution.
**Rule 08 Alignment:** `.cursor/rules/08-appsec-pipeline-and-risk-acceptance.md`

---

## 1. Credentials (Single Source)

Add Kali SSH details to **`jarvis-credentials/credentials.env`** (same store as Proxmox, GitHub, Contrast):

```bash
# Kali Linux VM (DAST)
KALI_SSH_HOST=192.168.1.100
KALI_SSH_USER=jarvis
KALI_SSH_KEY_PATH=
```

- **KALI_SSH_HOST:** IP or hostname of your Kali VM (reachable from this system).
- **KALI_SSH_USER:** SSH user on Kali (e.g. `jarvis`).
- **KALI_SSH_KEY_PATH:** Optional. Path to private key (e.g. `~/.ssh/kali_vm_ed25519`). If empty, SSH uses your default key (`~/.ssh/id_rsa` or `~/.ssh/id_ed25519`).

**Preferred:** Use SSH keys (no password in env). Generate a key for Kali if needed:

```bash
ssh-keygen -t ed25519 -f ~/.ssh/kali_vm_ed25519 -C "jarvis-kali"
# Copy public key to Kali: ssh-copy-id -i ~/.ssh/kali_vm_ed25519.pub jarvis@KALI_SSH_HOST
# Then set KALI_SSH_KEY_PATH=~/.ssh/kali_vm_ed25519 in credentials.env
```

Create or update the template with:

```bash
./Automation/setup-credentials.sh
# Edit jarvis-credentials/credentials.env and add KALI_SSH_* values
```

Load before running automation:

```bash
source Automation/load-credentials.sh
```

---

## 2. Run DAST from JARVIS (SSH to Kali)

**Script:** `Automation/run-dast-via-kali.py`

- Reads Kali creds from `kali_credentials.py` (env + credentials.env).
- SSHs to Kali, runs ZAP baseline or nuclei, then copies results back to a local directory.

**Usage:**

```bash
source Automation/load-credentials.sh

# ZAP baseline (ensure zap-baseline.py is on Kali PATH)
python3 Automation/run-dast-via-kali.py --url https://your-app.example.com --tool zap --output-dir ~/Cursor_Projects/Projects/MyAssessment/dast

# Nuclei
python3 Automation/run-dast-via-kali.py --url https://your-app.example.com --tool nuclei --output-dir ~/Cursor_Projects/Projects/MyAssessment/dast

# Nikto (Rule 08 mandated -- web server configuration scanner)
python3 Automation/run-dast-via-kali.py --url https://your-app.example.com --tool nikto --output-dir ~/Cursor_Projects/Projects/MyAssessment/dast
```

**Output:**

- ZAP: `output-dir/zap-baseline-report.html` (or stdout if report path not supported).
- Nuclei: `output-dir/nuclei-results.txt`.

Use `--output-dir` with your JARVIS project folder so DAST results sit next to SAST/SCA/SBOM (e.g. `~/Cursor_Projects/Projects/DFH-Payment-Security/dast/`).

**Evidence screenshots:** All tests must have evidence. Use automated capture so screenshots exist:
- **EyeWitness (on Kali):** `python3 Automation/capture-dast-evidence-via-kali.py --url <URL> --output-dir <project>/dast` — runs EyeWitness on Jarvis-Kali (xvfb-run) and pulls screenshot to `dast/screenshots/target-url-YYYY-MM-DD.png`.
- **Playwright (local):** If Playwright is installed, `python3 Automation/capture-dast-evidence-screenshots.py --url <URL> --output-dir <project>/dast` captures target URL and ZAP report screenshots.
- Reference all evidence (reports + screenshots) in the project `dast/EVIDENCE-INDEX.md`.

---

## 3. Why This Approach (Stable, Feature-Rich)

- **Single credential source:** Same as Proxmox, GitHub, Contrast; no ad-hoc SSH config.
- **Automation-friendly:** One command from this system; no manual RDP/console for each scan.
- **Defender-only:** Script only runs ZAP/nuclei (scan-only). No exploit execution, no lateral move, no exfil (per `.cursor/rules/04-cyber-range-red-team-workflow.md`).
- **Aligned with Anthropic lessons:** High-level “run DAST on Kali” action that translates to SSH + run tool + pull results, similar in spirit to structured defender workflows.
- **Proxmox + SSH:** You keep Proxmox console/GUI for VM admin; SSH is used only for running scans and copying results. No need to change how you access the VM for maintenance.

---

## 4. Kali VM Requirements

- **Reachable:** This system can SSH to Kali (network/firewall allow).
- **Tools (per Rule 08):**
  - **ZAP:** The DAST script uses a wrapper at `~/bin/zap-baseline.py` on the VM (Jarvis user), which runs native `zaproxy -cmd -quickurl URL -quickout report -silent`. The VM already has `zaproxy` (apt); the wrapper is created by the JARVIS setup so `run-dast-via-kali.py` works without Docker. If you rebuild the VM, recreate the wrapper (see `Automation/run-dast-via-kali.py` docstring or ask for the one-liner).
  - **Nuclei:** `nuclei` on PATH (install from [projectdiscovery/nuclei](https://github.com/projectdiscovery/nuclei) if not present).
  - **Nikto:** `nikto` on PATH (typically `apt install nikto`). Rule 08 mandates Nikto for web server configuration scanning.
- **SSH:** Key-based auth preferred; password auth would require `sshpass` or similar (not recommended; use keys).

### Sudo Requirements (Kali VM)

Some DAST tools require `sudo` for raw socket access or privileged ports:

| Tool | Requires Sudo | Reason |
|---|---|---|
| ZAP (zap-baseline.py) | Yes | Java runtime needs privileged port binding |
| Nikto | Yes | Raw socket operations for SSL probing |
| Nuclei | No | Runs as user for HTTP-based scanning |
| nmap | Yes | Raw packet crafting (SYN scans) |

JARVIS uses `Automation/tool_runner.py` for sudo-aware execution. Set `JARVIS_SUDO_MODE=auto` (default) for intelligent sudo retry, or `JARVIS_SUDO_MODE=never` for non-privileged-only scans.

### Extended Pipeline Cross-Reference

The local extended scan pipeline (`Automation/extended_scan_tools.py`) handles Grype, Gitleaks, Checkov, and Hadolint. For DAST tools that require a running target, use this document's SSH-based approach via `run-dast-via-kali.py`.

See also:
- `Automation/tool_runner.py` -- sudo-aware tool execution
- `Automation/jarvis-tool-bootstrap.py` -- auto-detect and install missing tools
- `.cursor/rules/08-appsec-pipeline-and-risk-acceptance.md` -- Rule 08 (full tool mandate)

---

## 5. Optional: Proxmox API

If you want to ensure the Kali VM is on before running DAST, use Proxmox API (credentials in credentials.env: `PROXMOX_API_HOST`, `PROXMOX_API_USER`, `PROXMOX_API_PASSWORD`) to check VM status or start it. That can be a separate small script or step before calling `run-dast-via-kali.py`; the DAST script itself only needs SSH.

---

## 6. JARVIS-Kali in Capability Discovery

The JARVIS Framework capability discovery reports JARVIS-Kali tools when a cached assessment exists. To populate and refresh:

```bash
python3 Automation/assess-jarvis-vm-tooling.py --output-dir .cursor
```

Then run capability discovery as usual; the report will include a `jarvis_kali` section (DAST tools, RECON tools, runner usage). The cache file is `.cursor/jarvis-kali-capabilities.json`.

---

## 7. References

- `.cursor/rules/04-cyber-range-red-team-workflow.md`
- `Documentation/SAST-DAST-IAST-RESP-SCA-SBOM-PROXMOX-SHORT-TERM-PLAN.md`
- `Automation/kali_credentials.py`, `Automation/run-dast-via-kali.py`, `Automation/assess-jarvis-vm-tooling.py`
- `jarvis-credentials/README.md`, `Integrations/mcp-harness/SECRET-INJECTION-GUIDE.md`
