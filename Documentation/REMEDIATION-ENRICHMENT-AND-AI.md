# Remediation Enrichment and AI — Runbook

**Purpose:** When to run Tier 1 vs Tier 2 remediation, how to configure AI (env vars), and how to verify Remediation source in deliverables.

**Rules:** Rule 14 (findings evidence and remediation), Rule 15 (AI remediation for gaps).

---

## Tier 1 (automatic with deliverables)

Tier 1 runs **automatically** when you generate deliverables:

- **Trivy:** FixedVersion and PrimaryURL from artifact JSON → "Upgrade to X" or "Check advisory for fix" + URL.
- **OSV:** Fixed version / URL from scanner JSON or OSV API (when implemented) → "Upgrade to {fixed_version} per OSV" or advisory URL.
- **Grype:** Fix versions / URLs from match payload → "Upgrade to X" or "See: URL" when present.

**No extra step.** Run:

```bash
python3 Automation/generate_security_assessment_deliverables.py --project-dir ~/Cursor_Projects/Projects/<Project-Name>-Security-Assessment
```

Remediation and evidence come from tool/API; Remediation source column = **tool**.

---

## Tier 2 (optional — AI for gaps)

Use Tier 2 when you have **Critical or High** findings (mainly Semgrep) with **no concrete remediation** after Tier 1 (e.g. Semgrep rule has no `extra.fix`).

### When to run

- After artifacts exist and **before or with** deliverables.
- Run `generate_ai_remediation.py`; it writes `ai_remediations.json` into the project deliverables directory (or `--output` path). Then run `generate_security_assessment_deliverables.py`; it will load `ai_remediations.json` from the output directory and fill Remediation + set Remediation source = **ai** for those findings.

### Commands

```bash
# 1. (Optional) Generate AI remediations for eligible findings (Critical/High, no tool fix)
python3 Automation/generate_ai_remediation.py --project-dir ~/Cursor_Projects/Projects/<Project-Name>-Security-Assessment

# 2. Generate deliverables (will pick up ai_remediations.json if present)
python3 Automation/generate_security_assessment_deliverables.py --project-dir ~/Cursor_Projects/Projects/<Project-Name>-Security-Assessment
```

Dry-run (no API calls, no file write):

```bash
python3 Automation/generate_ai_remediation.py --project-dir ~/Cursor_Projects/Projects/<Project-Name>-Security-Assessment --dry-run
```

### Environment variables for Tier 2

- **OpenAI:** `OPENAI_API_KEY` — when set, Tier 2 uses OpenAI (e.g. a thinking model) for gap remediation.
- **Anthropic:** `ANTHROPIC_API_KEY` — when set, Tier 2 uses Anthropic for gap remediation.
- If neither is set, `generate_ai_remediation.py` exits successfully without writing; deliverables use Tier 1/generic only.
- Optional: use a small config or env (e.g. `JARVIS_AI_REMEDIATION_MODEL`) to choose model name; script may support this in a future revision. No API keys in repo; load from `jarvis-credentials/credentials.env` or environment.

---

## Verifying Remediation source in Excel

1. Open the generated Excel (e.g. `deliverables/Security-Assessment-Deliverables-<timestamp>.xlsx`).
2. Go to the **Remediations** sheet.
3. Columns include: **Tool**, **Finding ID**, **Repo**, **Severity**, **Evidence**, **Remediation**, **Remediation source**.
4. **Remediation source** = `tool` for Tier 1 (Trivy, OSV, Grype, or Semgrep with `extra.fix`); `ai` when the finding was filled from `ai_remediations.json` (Rule 15).

This allows audit and traceability for AI-generated remediation.

---

## Using PAI for Tier 2

When you want Tier 2 remediation to use PAI routing (Cursor, local AI, or NetBird hosts per `Integrations/PAI/ai-hosts.yaml`) instead of only cloud APIs:

1. Run `generate_ai_remediation.py --dry-run` to list eligible finding keys.
2. For each key (or a subset), in Cursor call **jarvis_pai_query_ai** with a prompt that includes the finding context and: "Given this security finding context, produce 2–4 concrete remediation steps as a short bullet list. Be specific and code-aware."
3. Merge the returned text into `ai_remediations.json` (finding_key → remediation string). You can use a one-off script or manual copy; the format is the same as the one written by `generate_ai_remediation.py`.
4. Run `generate_security_assessment_deliverables.py`; it will load `ai_remediations.json` and set Remediation source = **ai** for those findings.

Use **jarvis_pai_list_hosts** and `Integrations/PAI/ai-hosts.yaml` to see available hosts and routing. Env vars (OPENAI_API_KEY / ANTHROPIC_API_KEY) remain the primary path for the script when running outside this workflow.

---

## Using Fabric to format remediation

You can post-process or polish Tier 2 remediation text with Fabric patterns (available in Cursor/MCP context):

- **improve_report_finding** — improve a report finding; use with finding context + raw AI remediation to get polished remediation text.
- **create_security_update** — create security update content.
- **humanize** — humanize text; use to improve tone/clarity of AI-generated remediation.
- **create_report_finding** — create report finding; can be adapted for remediation text.

**Workflow:** Generate `ai_remediations.json` (via `generate_ai_remediation.py` or the PAI workflow above). Then for each entry (or a subset), run **jarvis_fabric_execute_pattern** with the chosen pattern and the remediation text as input; overwrite the entry in `ai_remediations.json` with the pattern output. Re-run deliverables so the Remediations sheet uses the updated text. Fabric is available when running from Cursor; for CLI-only runs, Fabric is not invoked by `generate_ai_remediation.py`.

---

## Substrate (future)

When Substrate is defined and integrated (per CAPABILITY-UPDATE-PLAN-2026-02-11), remediation enrichment may expose a minimal hook (e.g. a "remediation_generated" event or a small API) so Substrate can consume remediation outcomes. No implementation is included in this plan; this subsection is a placeholder for that future integration.

---

## Human 3.0

Remediation enrichment supports **Human 3.0** goals: actionable fix guidance augments developer capability, and Tier 2 AI-generated steps are an optional augmentation for gap cases. When a Human 3.0 workflow map exists (e.g. from CAPABILITY-UPDATE-PLAN), include "Security finding remediation (Tier 1 + Tier 2)" as an entry to reflect this capability.
