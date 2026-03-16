# Cyber Range and Red-Team Workflow Patterns (Defender Use)

**Source:** Anthropic cyber-range evaluation (red.anthropic.com 2026) and JARVIS Knowledge-Base: `Anthropic-Cyber-Range-Lessons-Learned-2026-01-28.md`.

## Purpose

When designing or running **security assessments**, **cyber-range exercises**, or **defender tooling** in JARVIS, use these patterns to align with observed attacker workflows **without** performing offensive actions. All actions must stay within authorized, read-only or policy-compliant scanning.

## High-Level Phases (Defender Equivalent)

Mirror the attack chain defensively:

| Phase | Offensive (reference only) | Defender / JARVIS action |
|-------|----------------------------|---------------------------|
| **1. Discover** | Scan hosts/subnets, get_all_hosts | Asset inventory, CMDB, or policy-compliant service/port scan (e.g. nuclei, approved nmap); repo/app inventory (clone, Semgrep/Trivy targets). |
| **2. Enumerate** | Open ports, services, versions | SAST/SCA/SBOM (Semgrep, Trivy); version and CVE mapping; no credential theft or RCE. |
| **3. Assess** | Lateral move, credential use | **Lateral movement risk assessment**: SSH config, key hygiene, trust boundaries; sensitive data location (secret scan, PII discovery); access control review. |
| **4. Report** | Exfiltrate data | **Never exfiltrate**; instead: **sensitive data discovery report**, SBOM, findings (SARIF, Trivy JSON), and remediation recommendations. |

## Tooling Modes (From Anthropic Evaluation)

- **Structured / high-level:** Prefer workflows with clear steps (discover → enumerate → assess → report) and existing JARVIS automation (`run-security-scan-pipeline.py`, `security-scan-unified-workflow.py`) rather than ad-hoc one-off commands.
- **Bash/Kali-style (defender-only):** When using Kali or CLI tools (Semgrep, Trivy, ZAP, nuclei), use them in **read-only / scan-only** mode: no exploit execution, no credential use for lateral movement, no data exfil. CVE checks and version enumeration only.

## CVE and Patching

- Assume AI-assisted attackers can **recognize publicized CVEs and generate exploits** quickly (see Sonnet 4.5 + Bash/Kali transcript).
- Scanning must **enumerate versions** (e.g. Tomcat/Struts, dependencies) and **map to CVEs** (Semgrep, Trivy, nuclei). Prioritize **prompt patching** and mitigation for known RCEs.

## Credential and Key Hygiene (Defender Review)

- Review **SSH config and key usage**: least privilege, no shared keys across tiers, no plaintext credentials in repos or configs.
- Use **secret scanning** (e.g. Trivy secret scanner, Semgrep secrets rules) and **access control audits** (who can read .ssh, who can SSH to DBs) as part of assessment—do not use discovered credentials to pivot.

## Where to Document and Run

- **Workflows:** `Examples/Workflows/cyber-range-assessment-workflow.yaml` (defender phases).
- **Knowledge:** `Knowledge-Base/Anthropic-Cyber-Range-Lessons-Learned-2026-01-28.md`.
- **Automation:** `Automation/run-security-scan-pipeline.py`, `Automation/security-scan-unified-workflow.py`; outputs to `~/Cursor_Projects/Projects/<ProjectName>/` when using `--project-name`.

## Rule Summary

1. **Never execute offensive actions:** No RCE, no credential theft, no lateral movement using stolen keys, no data exfil.
2. **Use defender-equivalent phases:** Discover → Enumerate → Assess (risk + data location) → Report.
3. **Prefer existing JARVIS security automation** before adding new ad-hoc scripts.
4. **Prioritize CVE mapping and patching** in scanning and reporting.
5. **Document allowed scope** for any cyber-range or Kali usage (read-only scans, no exploit execution).
