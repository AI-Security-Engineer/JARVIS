# Bare-Minimum Security Assessment (SAST, DAST, IAST, SCA, SBOM) Without Contrast

**Created:** 2026-01-29
**Repos:** dfh-digital-insight/dbk-mm-payment-processor, dfh-digital-insight/dbk-mm-instant-payments
**Context:** Kali Linux + Proxmox cluster; Cursor; need automatable SAST, DAST, IAST, SCA, SBOM until Contrast is available.

---

## Tool Mapping (Bare Minimum)

| Type | Purpose | Recommended tool(s) | Kali / Proxmox | Automatable |
|------|---------|---------------------|----------------|-------------|
| **SAST** | Static code analysis | **Semgrep** (Java, OWASP rules) | Install: `pip install semgrep` or container | Yes, CLI |
| **DAST** | Dynamic scan of running app | **OWASP ZAP** (baseline), **nuclei** | Kali has both; run in LXC/VM | Yes, if app URL provided |
| **IAST** | Runtime instrumentation | **Skip** or Contrast when available | No open-source equivalent in JARVIS | No (use Contrast later) |
| **SCA** | Dependency vulnerabilities | **Trivy** (Java/Maven), optional **OWASP Dependency-Check** | Trivy: binary/container; Dependency-Check: Java | Yes, CLI |
| **SBOM** | Software Bill of Materials | **Trivy** (CycloneDX), **Syft**, or **CycloneDX Maven plugin** | Trivy/Syft: binary; Maven: `mvn cyclonedx:makeBom` | Yes, CLI |

---

## Minimal Pipeline (Automated)

1. **Clone** repo (or use existing path) — use `GITHUB_ENTERPRISE_ADMIN_TOKEN` from `jarvis-credentials/credentials.env`.
2. **SAST:** `semgrep scan --config auto .` (or `--config p/security-audit` for security-only). Output: JSON/SARIF.
3. **SCA + SBOM:** `trivy fs . --scanners vuln,secret,misconfig` (uses existing `trivy.yaml`). SBOM: `trivy fs . -o sbom.cyclonedx.json --format cyclonedx`.
4. **DAST (optional):** Build and run the app (e.g. in Docker on Proxmox), then run ZAP baseline or nuclei against the app URL. Automate with `zap-baseline.py -t https://app-url` or `nuclei -u https://app-url`.
5. **IAST:** Omit until Contrast (or commercial IAST) is available.

**Runner script (single repo):** `Automation/run-security-scan-pipeline.py` — runs SAST (Semgrep) + SCA/SBOM (Trivy) for a given repo path or owner/repo.

**Unified workflow (multiple repos, daisychained):** `Automation/security-scan-unified-workflow.py` — uses GitHub Enterprise Admin token to clone one or more repos, runs the pipeline per repo, and aggregates results. **Assessments as Projects (JARVIS):** use `--project-name <Name>` so outputs go to `~/Cursor_Projects/Projects/<Name>/` (README.md, unified-report.json, unified-report.md, security-scan-repos/). Without `--project-name`, outputs go to Shared-Outputs/security-scan-unified/&lt;timestamp&gt;. Supports `--repo owner/repo` (repeat) and/or `--repos-file FILE`. DAST: run ZAP or nuclei separately (see Tool Install and Kali options).

---

## Where to Run (Proxmox / Kali)

| Option | Use case |
|--------|----------|
| **Cursor host (Proxmox VM)** | Run Semgrep + Trivy in repo clone; no Kali needed for SAST/SCA/SBOM. |
| **Kali LXC/VM on Proxmox** | Run ZAP, nuclei, or other Kali tools; point at app URL when app is deployed in same network. |
| **Docker on any node** | `docker run` Semgrep, Trivy, ZAP (e.g. `owasp/zap2docker-stable`) for consistent, repeatable scans. |

---

## Tool Install (Bare Minimum)

- **Semgrep:** `pip install semgrep` or `docker run -v $(pwd):/src returntocorp/semgrep semgrep scan --config auto /src`
- **Trivy:** Download from [GitHub releases](https://github.com/aquasecurity/trivy/releases) or `docker run -v $(pwd):/src aquasec/trivy fs /src`
- **OWASP ZAP (DAST):** Kali: `zap`; Docker: `owasp/zap2docker-stable`; CLI: `zap-baseline.py -t <URL>`
- **nuclei (DAST):** Kali or install from [projectdiscovery/nuclei](https://github.com/projectdiscovery/nuclei); `nuclei -u <URL>`
- **SBOM (alternative):** CycloneDX Maven plugin in repo `pom.xml`; then `mvn cyclonedx:makeBom` (requires Maven build).

---

## Java/Maven Repos (Your Two Repos)

Both repos are Java/Maven (`pom.xml`). Trivy scans `pom.xml` and resolves dependencies (Maven Central, etc.). Semgrep supports Java; use `--config auto` or `p/java` / `p/security-audit`. For DAST, build with `mvn package`, run the app (e.g. `java -jar` or Docker), then run ZAP/nuclei against the base URL.

---

## References

- JARVIS: `trivy.yaml`, `Automation/run-security-scan-pipeline.py`, `jarvis-credentials/credentials.env` (GitHub token for clone).
- Semgrep: [CLI](https://semgrep.dev/docs/cli-reference), [Java](https://semgrep.dev/docs/languages/java).
- Trivy: [Java/Maven](https://trivy.dev/docs/latest/guide/coverage/language/java/), [CycloneDX SBOM](https://trivy.dev/docs/latest/configuration/sbom/).
- Contrast: Use when available for IAST and integrated SAST/SCA.
