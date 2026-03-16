# SAST / DAST / IAST / RESP / SCA / SBOM - What We Have vs. What to Stand Up (Short-Term)

**Created:** 2026-01-28
**Purpose:** Put the cyber-range implementation plan into action: use existing capabilities where possible and stand up only what is needed on the Proxmox cluster until a commercial solution (Snyk, Contrast, Black Duck, etc.) is finalized.

---

## 1. Requirement Summary

- **SAST** (Static code analysis): In place (Semgrep).
- **DAST** (Dynamic scan of running app): Partially - plan and tools; need runner plus optional Kali/LXC.
- **IAST** (Runtime instrumentation): Defer to commercial (Contrast, etc.).
- **RESP** (Security / incident response): In place (workflows, playbooks); no dedicated RESP scanner.
- **SCA** (Dependency vulnerabilities): In place (Trivy).
- **SBOM** (Software Bill of Materials): In place (Trivy CycloneDX).

---

## 2. What We Have Today (No New Proxmox Stand-Up)

### 2.1 SAST - Ready

- **Tool:** Semgrep (Java, OWASP, `--config auto` or `p/security-audit`).
- **Automation:** `Automation/run-security-scan-pipeline.py` runs Semgrep when the `semgrep` binary is on PATH.
- **Where it runs:** Any host with Python + Semgrep (Cursor host, Proxmox VM, or Docker). No Kali required.
- **Install (if missing):** `pip install semgrep` or Docker: `returntocorp/semgrep`.

### 2.2 SCA - Ready

- **Tool:** Trivy (`vuln`, `secret`, `misconfig`).
- **Config:** `trivy.yaml` at JARVIS root (severity CRITICAL/HIGH, 10m timeout).
- **Automation:** Same pipeline runs `trivy fs . --scanners vuln,secret,misconfig` and uses `trivy.yaml` when present.
- **Where it runs:** Any host with Trivy binary or Trivy Docker image. No Kali required.
- **Install (if missing):** Download from [Trivy releases](https://github.com/aquasecurity/trivy/releases) or `docker run aquasec/trivy fs .`.

### 2.3 SBOM - Ready

- **Tool:** Trivy CycloneDX (`trivy fs . -o sbom.cyclonedx.json --format cyclonedx`).
- **Automation:** Same pipeline writes `artifacts/sbom.cyclonedx.json` per repo.
- **Where it runs:** Same as SCA.

### 2.4 RESP (Security / Incident Response) - Ready

- **Meaning:** Process and tooling for security response (triage, IOCs, findings), not a single "RESP scanner."
- **What we have:**
  - **Workflow:** `Examples/Workflows/security-analysis-workflow.yaml` (triage, extract IOCs, create/improve finding).
  - **Fabric:** `analyze_threat_report`, `extract_patterns`, `create_report_finding`, etc.
  - **Output:** Findings and reports; can consume SAST/SCA/DAST outputs as input.
- **No extra Proxmox stand-up:** Runs in Cursor / existing automation.

### 2.5 Unified Pipeline and Reporting - Ready

- **Script:** `Automation/security-scan-unified-workflow.py`.
- **Behavior:** Clone one or more repos (GitHub token), run `run-security-scan-pipeline.py` per repo, aggregate results.
- **Outputs:** `unified-report.json`, `unified-report.md`, `README.md`; with `--project-name` everything goes to `~/Cursor_Projects/Projects/` plus your project name.
- **Usage:**

```bash
source Automation/load-credentials.sh
python3 Automation/security-scan-unified-workflow.py --project-name DFH-Payment-Security --repo dfh-digital-insight/dbk-mm-payment-processor --repo dfh-digital-insight/dbk-mm-instant-payments
```

---

## 3. What We Do Not Have (IAST - Defer)

- **IAST (Interactive Application Security Testing):** Runtime instrumentation (agent in app, traffic analysis). No open-source equivalent in JARVIS; **defer until commercial** (Contrast, Snyk, etc.).
- **Action:** No Proxmox stand-up for IAST in the short term.

---

## 4. What We Need to Stand Up (DAST + Optional Kali/LXC)

### 4.1 DAST Today

- **Plan:** Documented in `Documentation/SAST-DAST-IAST-SCA-SBOM-BARE-MINIMUM-PLAN.md`: OWASP ZAP baseline and/or nuclei against an app URL.
- **Gap:** Pipeline does **not** call ZAP/nuclei automatically; DAST is "run separately" and results are not yet aggregated into the unified report.
- **Prerequisite:** A **running instance** of the app (e.g. built and run in Docker on Proxmox, or deployed to a test URL) so DAST has something to scan.

### 4.2 Stand-Up Options for DAST (Proxmox Cluster)

Choose one (or combine) of the following.

#### Option A - Docker on Existing Node (Fastest)

- **Where:** Any Proxmox VM or LXC that already runs Docker (e.g. CommandCenter or an AI node with Docker).
- **What:** Run ZAP and/or nuclei via Docker; no new VM/LXC.
- **Commands (manual today):**

  ZAP baseline:

  ```bash
  docker run -v $(pwd):/zap/wrk -t owasp/zap2docker-stable zap-baseline.py -t https://your-app-url
  ```

  Nuclei:

  ```bash
  docker run -v $(pwd):/output projectdiscovery/nuclei -u https://your-app-url -o /output/nuclei.txt
  ```
- **Stand-up:** Ensure Docker is installed and `owasp/zap2docker-stable` and `projectdiscovery/nuclei` are pulled. **No new VM/LXC.**

#### Option B - Kali LXC on Proxmox (Matches Existing Docs)

- **Where:** Proxmox (CommandCenter): create an **LXC** or **VM** with Kali Linux.
- **Reference:** `Integrations/PAI/Context/Work/infrastructure/ai-nodes-distributed.md` (Kali Scanner Template, deploy procedures); `.cursor/rules/04-cyber-range-red-team-workflow.md` (read-only / scan-only).
- **What to do:**
  1. Create Kali LXC from template (e.g. Kali Rolling) or use Kali VM image.
  2. Install/ensure ZAP (`zap` or `zap-baseline.py`) and nuclei.
  3. Network: ensure Kali can reach the **app URL** (same VLAN or routed; no exploit execution, scan-only).
  4. Run DAST from Kali against the app URL; copy results back to JARVIS project folder or Shared-Outputs.
- **Stand-up:** One Kali LXC/VM; document "DAST scan-only, read-only" in a short runbook.

#### Option C - Dedicated "DAST runner" LXC (Ubuntu/Debian)

- **Where:** Proxmox: one lightweight LXC (Ubuntu/Debian).
- **What:** Install only ZAP (CLI) and/or nuclei + optional Docker. Use this LXC only for launching DAST against app URLs; store results in a shared volume or copy to JARVIS project folder.
- **Stand-up:** One LXC; no full Kali stack unless you want it.

### 4.3 Recommended Short-Term Path for DAST

1. **Immediate (no new infra):** Use **Option A** (Docker on existing node) for ZAP baseline and nuclei. Document the exact `docker run` commands and where to save outputs (e.g. `~/Cursor_Projects/Projects/YourAssessmentName/dast/`).
2. **Optional (when you want a dedicated scan host):** Stand up **Option B** (Kali LXC) or **Option C** (DAST runner LXC) and add a one-page runbook: scope (read-only DAST), allowed tools (ZAP, nuclei), and where results go.
3. **Later (automation):** Add an optional `--dast-url` (and optionally `--dast-runner host`) to the pipeline or a small wrapper script that runs ZAP/nuclei and places results in the same project folder as SAST/SCA/SBOM so the unified report can reference them.

---

## 5. Proxmox Checklist - Short-Term

- **SAST/SCA/SBOM:** Use existing pipeline on Cursor or any VM with Semgrep and Trivy. Priority: P0 - already done.
- **RESP:** Use existing security-analysis workflow and Fabric patterns. Priority: P0 - already done.
- **IAST:** Defer; no stand-up. Priority: N/A.
- **DAST (minimal):** Use Docker on existing node (ZAP and nuclei); document commands and output path. Priority: P1.
- **DAST (Kali VM via SSH):** Use existing Kali VM: add KALI_SSH_HOST, KALI_SSH_USER, KALI_SSH_KEY_PATH to jarvis-credentials/credentials.env; run `Automation/run-dast-via-kali.py --url URL --tool zap|nuclei --output-dir PROJECT/dast`. See Documentation/KALI-VM-DAST-INTEGRATION.md. Priority: P1 when Kali is available.
- **DAST (Kali LXC):** Optional: create Kali LXC/VM if you do not already have one; install ZAP/nuclei, runbook scan-only. Priority: P2.
- **DAST automation:** Optional: script or pipeline flag to run DAST and write results to project folder. Priority: P3.
- **App runtime for DAST:** Build/run app (e.g. Docker) on Proxmox so DAST has a target URL. Priority: P1 if you want DAST.

---

## 6. Summary

- **SAST:** We have Semgrep in pipeline. Stand up: Nothing; ensure Semgrep on runner host or use Docker.
- **SCA:** We have Trivy in pipeline. Stand up: Nothing; ensure Trivy on runner host or use Docker.
- **SBOM:** We have Trivy CycloneDX in pipeline. Stand up: Nothing.
- **RESP:** We have security-analysis workflow, Fabric, playbooks. Stand up: Nothing.
- **IAST:** We have (none). Stand up: Nothing; defer to commercial.
- **DAST:** We have plan and tool names (ZAP, nuclei). Stand up: Option A - Docker on existing node. Option B - Kali VM via SSH: add KALI_SSH_* to credentials.env, use Automation/run-dast-via-kali.py (see KALI-VM-DAST-INTEGRATION.md). Option C - Optional Kali or DAST-runner LXC plus runbook. Plus: App running somewhere for a target URL.

---

## 7. References

- `Documentation/SAST-DAST-IAST-SCA-SBOM-BARE-MINIMUM-PLAN.md`
- `Documentation/CYBER-RANGE-SECURITY-SCAN-IMPLEMENTATION-PLAN.md`
- `Automation/run-security-scan-pipeline.py`, `Automation/security-scan-unified-workflow.py`
- `Examples/Workflows/security-analysis-workflow.yaml`, `Examples/Workflows/cyber-range-assessment-workflow.yaml`
- `Integrations/PAI/Context/Work/infrastructure/proxmox-commandcenter.md`, `ai-nodes-distributed.md` (Kali section)
- `.cursor/rules/04-cyber-range-red-team-workflow.md`
- **Kali VM (existing):** `Documentation/KALI-VM-DAST-INTEGRATION.md`, `Automation/kali_credentials.py`, `Automation/run-dast-via-kali.py`
