# Rule 15: AI-Generated Remediation for Gaps

## When

Only for **Critical or High** findings where **Tier 1** (Rule 14) did not yield concrete remediation:

- Semgrep findings without `extra.fix`
- OSV/Grype/Trivy findings with no fix version or advisory URL after enrichment

## How

1. Call a **thinking/smarter model** (e.g. extended thinking API) with structured input: tool, finding_id, severity, message, path, line, code_snippet, rule_url (if any).
2. Prompt: produce **2–4 bullet remediation steps**.
3. Store result in the **Remediation** field for that finding.
4. Record source as **remediation_source: "ai"** (e.g. column in Excel/Remediations sheet) for traceability.

## Scope

- **Limit to Critical/High** to control cost and focus.
- **No AI for:** Evidence, severity, correlation, or pass/fail decisions — only remediation text for the above gap cases.

## Implementation

- **Script:** `Automation/generate_ai_remediation.py` reads artifacts, filters eligible findings, calls the model, and writes `ai_remediations.json` (finding key → remediation). The deliverables generator reads this file when present and uses AI text for those findings; otherwise Tier 1/generic.
- **Config:** Use env vars (e.g. `JARVIS_AI_REMEDIATION_MODEL`, `OPENAI_API_KEY` or `ANTHROPIC_API_KEY`). No hardcoded keys in repo.
- **Optional:** Caching by finding fingerprint to avoid re-calling the model for the same finding.

## Integrations

- **PAI:** When running in Cursor, users may call `jarvis_pai_query_ai` with the remediation prompt (finding context + "produce 2–4 bullet remediation steps") and merge the returned text into `ai_remediations.json` (e.g. via a one-off script or manual step). Env vars remain the primary path for `generate_ai_remediation.py`. See Documentation/REMEDIATION-ENRICHMENT-AND-AI.md ("Using PAI for Tier 2").
- **Fabric:** For Tier 2, optionally use `jarvis_fabric_execute_pattern` with a pattern such as `improve_report_finding` or `humanize` with input = finding context + raw AI remediation; use pattern output as the final Remediation value. Fabric runs in Cursor/MCP context; for CLI-only `generate_ai_remediation.py`, Fabric is available only when invoked from a context that has MCP (e.g. Cursor). See REMEDIATION-ENRICHMENT-AND-AI.md ("Using Fabric to format remediation").
- **Substrate:** When defined, Tier 2 remediation may be exposed via Substrate's minimal surface (see REMEDIATION-ENRICHMENT-AND-AI.md).
- **Human 3.0:** Remediation as augmented fix guidance; see REMEDIATION-ENRICHMENT-AND-AI.md.

## References

- Rule 14 (evidence + remediation, Tier 1 vs Tier 2)
- Rule 08 (remediation enrichment in pipeline)
