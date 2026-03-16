# Assessment Pipeline Audit: Tool-Driven Data, AI for Risk Explanation Only

**Date:** 2026-02-13
**Scope:** Last 10 assessment folders, JARVIS scan pipeline, deliverables, and documentation generation.
**Goal:** Ensure all findings have evidence and remediation; use tools/scripts for data and reserve AI for explaining risk after reviewing tool results.

---

## 1. Last 10 Assessments — Documentation Status

The following 10 assessment folders were processed with **ensure_assessment_documentation.py** (JARVIS framework rules):

| # | Project | Deliverables | Reports (MD→DOCX + mermaid) | Threat models |
|---|---------|--------------|-----------------------------|---------------|
| 1 | DFH-digital-banking-Security-Assessment | ✓ | ✓ | ✓ (iriusrisk + mermaid) |
| 2 | DFH-dbk-psa-application-automatedsavings-Security-Assessment | ✓ | ✓ | ✓ |
| 3 | DFH-dbk-niis-c-jha-symitar-symxchange-Security-Assessment | ✓ | ✓ | ✓ |
| 4 | DFH-dbk-mm-instant-payments-Security-Assessment | ✓ | ✓ | ✓ |
| 5 | dbk-sie-authentications-Security-Assessment | ✓ | ✓ | ✓ |
| 6 | DFH-Instant-Payments-Security-Assessment | ✓ | ✓ | ✓ |
| 7 | DBK-cbs2-Security-Assessment | ✓ | ✓ | ✓ |
| 8 | DFH-dbk-account-preferences-deploy-resources-nonprod-Security-Assessment | ✓ | ✓ | ✓ |
| 9 | DFH-dbk-ts-pipeline-batch-importer-Security-Assessment | ✓ | ✓ | ✓ |
| 10 | NCR-dbk-mnv-mosaic-Security-Assessment | ✓ | ✓ | ✓ |

**Requisite documentation per folder:**

- **deliverables/** — Excel (Summary, Semgrep, Trivy, OSV, Correlations, **Remediations** with Evidence + Remediation), comprehensive report MD/DOCX.
- **reports/** — Comprehensive report + threat-model Mermaid visual (copied from deliverables + threat-models), DOCX and **mermaid_images/** (PNG) via convert_all_md_to_word_with_mermaid.
- **threat-models/** — OTM JSON, IriusRisk XML, YAML, threats JSON, *-threat-model-visual.md (from generate_iriusrisk_threat_models.py + generate_threat_model_mermaid.py).

**Script used:** `Automation/ensure_assessment_documentation.py --last 10`

---

## 2. Data Flow: Tools → Artifacts → Scripts → Deliverables (No AI in Pipeline)

The pipeline is **fully tool- and script-driven** for data collection and report generation. No LLM/AI is invoked in scan or deliverables code.

### 2.1 Tool execution (run-security-scan-pipeline.py)

| Step | What runs | Data source | Output |
|------|-----------|-------------|--------|
| Clone | `git clone` (subprocess) | GitHub API token env | Repo on disk |
| SAST | Semgrep CLI | Repo files | `semgrep.json` |
| SCA | Trivy CLI | Repo + DBs | `trivy.json`, `trivy.txt` |
| SCA | OSV-Scanner CLI | Repo + OSV API | `osv-scanner.json` |
| SBOM | Syft or Trivy CycloneDX | Repo | `sbom.*.cyclonedx.json` |
| Manifest | Python (read JSONs) | Artifacts dir | `scan-manifest.json` |
| Metrics | calculate_dora_metrics, extract_security_metrics | Artifacts dir | `metrics/`, history |
| Deliverables | generate_security_assessment_deliverables.py | Artifacts dir | Excel, MD, DOCX |

All of the above use **subprocess** for binaries and **JSON/file I/O** for data. No model API calls.

### 2.2 Deliverables and threat models (no AI)

| Script | Input | Output | Logic |
|--------|--------|--------|--------|
| generate_security_assessment_deliverables.py | `security-scan-repos/*/artifacts/*.json` | Excel, MD, DOCX | Read artifact JSONs, normalize severity, correlate by vuln_id, write Remediations (evidence + remediation from tool fields). |
| generate_iriusrisk_threat_models.py | Same artifacts | OTM, XML, YAML, threats JSON | Map findings → threats from artifact structure. |
| generate_threat_model_mermaid.py | threat-models/*.otm.json, *-threats.json | *-threat-model-visual.md | Mermaid diagram generation from structured data. |
| convert_all_md_to_word_with_mermaid.py | reports/*.md | DOCX, mermaid_images/*.png | Extract Mermaid blocks, render via **mermaid-cli** (npx @mermaid-js/mermaid-cli), embed in Word. |

So: **data** comes only from **tools (CLI) and artifact files**; **narrative** in reports is **templated** (e.g. “Remediate by severity”, “Re-scan after remediation”) or **copied from tool fields** (message, FixedVersion, PrimaryURL). No AI is used to generate findings or remediation text.

---

## 3. Where Logic Is or Isn’t Clearly Documented / Executed

### 3.1 Well documented and executed

- **run-security-scan-pipeline.py** — Docstrings per function; tool CLI args and timeouts explicit; order: clone → parallel Semgrep/Trivy/OSV/SBOM → manifest → metrics → deliverables (when `--project-folder`).
- **generate_security_assessment_deliverables.py** — Evidence/remediation from tool fields; validation (evidence + remediation) and enforcement (exit 1) documented; Remediations sheet and columns described in Rule 14.
- **validate_findings_evidence_remediation.py** — Single responsibility; CLI and exit codes documented.
- **ensure_assessment_documentation.py** — Purpose and steps (deliverables → copy to reports → convert) in module docstring.

### 3.2 Gaps / improvements

| Area | Issue | Recommendation |
|------|--------|-----------------|
| **Entry point** | Multiple ways to run (run-assessment-scan.sh, run-security-scan-pipeline.py, ensure_assessment_documentation.py). | Document in Rule 08 or README: “Single entry point for a full assessment: run-assessment-scan.sh owner/repo [branch]; for doc-only refresh: ensure_assessment_documentation.py --last N.” |
| **Order of operations** | Threat models (iriusrisk, mermaid) are project-wide; deliverables are per-project. Order dependency (artifacts → deliverables; threat-models → reports copy) is implicit. | Add a short “Assessment documentation workflow” section to Documentation or Rule 08: 1) Scan (pipeline); 2) generate_iriusrisk_threat_models.py; 3) generate_threat_model_mermaid.py; 4) ensure_assessment_documentation.py or generate_security_assessment_deliverables + copy + convert. |
| **Assessment folder list** | “Last 10” is by mtime of project dir; can differ from “last 10 scans” if folders are touched. | Optional: persist “last N scans” in assessment-history.json or a small registry so “last 10” is reproducible. |
| **DFH-dbk-ts-chief** | Has 0 security-scan-repos in the snapshot; deliverables skipped. | Normal for assessments without a scan in that folder; doc that ensure_assessment_documentation skips deliverables when there are no artifact dirs. |

### 3.3 Execution paths that are coded but not obvious from docs

- **run-security-scan-pipeline.py**: When `--project-folder` is set, `project_dir_for_deliverables` is derived from `output_base`; deliverables generator is run via subprocess. Not called when `--repo` is used without `--project-folder`. Rule 08 mentions the pipeline but doesn’t state that **with --project-folder** deliverables (and thus evidence/remediation enforcement) run automatically.
- **Severity mapping**: normalize_semgrep / normalize_sca live in severity_mapping.py; used by deliverables and threat models. Rule 09 (severity labels) is referenced but the exact mapping (ERROR→Critical/High, etc.) is in code; a one-line pointer in Rule 08 or 09 to severity_mapping.py would help.

---

## 4. AI vs Tool-Driven: Current State and Intended Split

### 4.1 Current state

- **Data acquisition:** 100% from tools (Semgrep, Trivy, OSV, Syft/Trivy SBOM) and from GitHub (clone, API in assess-github-repo.py). No AI.
- **Finding and remediation text:** From artifact fields (path, line, check_id, FixedVersion, PrimaryURL, etc.) and fixed strings (“Review rule…”, “Upgrade … to X”, “Check advisory”). No AI.
- **Risk explanation:** Not implemented in scripts. Today a human (or Cursor) reads the deliverables and writes executive summaries or risk narratives. So **risk explanation is the only place where AI is intended to be used**, and it is currently outside the automated pipeline.

### 4.2 Intended split (enforce via design and docs)

| Responsibility | Implemented by | AI? |
|----------------|----------------|-----|
| Run scans | Semgrep, Trivy, OSV, Syft (CLI) | No |
| Persist results | Pipeline writing JSON to artifacts/ | No |
| Evidence + remediation per finding | Scripts reading artifact fields (Rule 14) | No |
| Correlated findings, Remediations sheet | generate_security_assessment_deliverables.py | No |
| Threat models (OTM, Mermaid) | generate_iriusrisk_threat_models.py, generate_threat_model_mermaid.py | No |
| Executive / risk narrative | Human or optional “risk explain” step that takes **deliverables as input** | **Yes (optional)** |
| Remediation text (gap cases) | Tier 2: AI for Critical/High when Tier 1 yielded no concrete remediation (Rule 15) | **Yes (optional)** |

So: **all coded/scripted logic for scanning and for evidence/remediation is tool- and script-driven.** AI should only be used to **explain risk after reviewing the results** of these tools (e.g. input = Excel + report; output = short executive summary or risk paragraph), and for **remediation text only in gap cases** per Rule 15 (Critical/High with no tool/API remediation). That can stay outside the core pipeline or be a separate, optional step that explicitly consumes deliverables and calls an LLM only for narrative or gap remediation.

### 4.3 Where not to use AI

- Do **not** use AI to infer or generate findings, evidence, or remediation text **except** in Tier 2 gap cases (Rule 15): Critical/High findings with no concrete remediation after Tier 1. Otherwise remediation must come from tool outputs and script logic.
- Do **not** use AI to decide pass/fail or severity; use severity_mapping.py and tool-reported severities.
- Do **not** use AI to correlate findings across tools; use the existing correlation key (vuln_id, package, version) in the deliverables script.

### 4.4 Remediation tiers (Rule 14, Rule 15)

- **Tier 1 (preferred):** Remediation from tool output or upstream API — Trivy (FixedVersion, PrimaryURL), OSV (fixed-in from scanner JSON or OSV API), Grype (fix/URL from match payload). No AI. Implemented in `generate_security_assessment_deliverables.py` (load + remediation helpers).
- **Tier 2 (gaps only):** For Critical/High findings that still have only generic remediation (e.g. Semgrep without `extra.fix`, or SCA with no fix version after Tier 1), a thinking/smarter model may be invoked to produce 2–4 concrete remediation steps. Optional script: `Automation/generate_ai_remediation.py`; output `ai_remediations.json` is consumed by deliverables. Remediation source column (tool | ai) in the Remediations sheet provides traceability. See Rule 14 and Rule 15 (`.cursor/rules/15-ai-remediation-for-gaps.md`).

---

## 5. Recommendations

1. **Keep pipeline and deliverables as-is** for data and evidence/remediation: tools → artifacts → scripts → Excel/reports. No AI in this path.
2. **Document entry points and order** in Rule 08 or Documentation: run-assessment-scan.sh for full scan + deliverables; ensure_assessment_documentation.py --last N for doc-only; explicit order for threat-model scripts.
3. **Optional “risk explain” step:** If desired, add a single script (e.g. `generate_risk_narrative.py`) that (a) reads the project’s deliverables (Excel or report), (b) calls an LLM with a fixed prompt: “Given these findings and remediations, write a one-paragraph executive risk summary.” (c) Writes the result to reports/. That keeps AI only for explanation and leaves all data to tools/scripts.
4. **Add a one-line pointer** in Rule 08 or 09 to `Automation/severity_mapping.py` for severity semantics.
5. **Run ensure_assessment_documentation.py** after bulk scans or periodically for “last N” so all assessment folders keep requisite documentation (deliverables, reports, threat-model visuals, mermaid_images).

---

## 6. Script Reference (Tool-Driven, No AI)

| Script | Purpose | Invocation |
|--------|---------|------------|
| run-assessment-scan.sh | Single entry point: clone + pipeline + (with --project-folder) deliverables | `./Automation/run-assessment-scan.sh owner/repo [branch]` |
| run-security-scan-pipeline.py | Run Semgrep, Trivy, OSV, SBOM; manifest; metrics; optionally deliverables | `python3 Automation/run-security-scan-pipeline.py --repo owner/repo --project-folder` |
| generate_security_assessment_deliverables.py | Excel + report from artifacts; enforces evidence + remediation | `python3 Automation/generate_security_assessment_deliverables.py --project-dir <path>` |
| validate_findings_evidence_remediation.py | Check every finding has evidence + remediation | `python3 Automation/validate_findings_evidence_remediation.py --project-dir <path>` |
| generate_iriusrisk_threat_models.py | OTM, XML, YAML, threats JSON from artifacts | `python3 Automation/generate_iriusrisk_threat_models.py` |
| generate_threat_model_mermaid.py | Mermaid visual from threat-models | `python3 Automation/generate_threat_model_mermaid.py` |
| ensure_assessment_documentation.py | Deliverables + copy to reports + convert (MD→DOCX, mermaid) for last N or given dirs | `python3 Automation/ensure_assessment_documentation.py --last 10` |
| convert_all_md_to_word_with_mermaid.py | MD → DOCX with Mermaid rendered via mermaid-cli | `python3 Automation/convert_all_md_to_word_with_mermaid.py --path <reports_dir>` |

All of the above use only tools (CLI), artifact files, and deterministic script logic. AI is reserved for risk explanation after reviewing these outputs.
