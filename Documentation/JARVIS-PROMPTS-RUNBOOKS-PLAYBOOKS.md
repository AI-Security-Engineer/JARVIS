# JARVIS Framework — Prompts for Runbooks and Playbooks

**Purpose:** Copy-paste prompts that help team members use the JARVIS framework in Cursor to create, update, and maintain runbooks and playbooks.

**Audience:** Team members setting up or using JARVIS in Cursor.

**Conventions:**
- **Runbook:** Step-by-step operational procedure for a repeatable task (e.g. deployment, backup, access review).
- **Playbook:** Scenario-based response guide (e.g. incident response, outage, security event) with roles, decisions, and actions.
- Replace `[brackets]` with your actual values. Save outputs under `~/Cursor_Projects/Projects/{Project-Name}/documentation/` (or your project folder).

---

## 1. Create a new runbook (from scratch)

Use this when you need a new operational runbook.

```
Using the JARVIS framework:

1. Run capability discovery first, then check .cursor/capability-report.json.
2. Create a runbook for: [brief description, e.g. "quarterly access review for Okta"].

Include:
- Title and date (use jarvis_create_compliant_documentation or jarvis_write_documentation so the doc is time-stamped).
- Purpose and scope.
- Prerequisites (access, tools, approvals).
- Step-by-step procedure with clear numbered steps and sub-steps.
- Expected outcomes and how to verify success.
- Rollback or undo steps if applicable.
- Contacts/escalation and references (links or doc names).
- Optional: a Mermaid flowchart of the process (use jarvis_generate_mermaid_diagram).

Save the runbook under ~/Cursor_Projects/Projects/[Project-Name]/documentation/runbooks/ as Markdown. If we need Word, use jarvis_convert_to_word after the Markdown is done.
```

---

## 2. Create a new playbook (incident or response scenario)

Use this for incident response, outage, or other scenario-based guides.

```
Using the JARVIS framework:

1. Run capability discovery first, then check .cursor/capability-report.json.
2. Create a playbook for: [scenario, e.g. "ransomware detection and containment"].

Include:
- Title and date (use jarvis_create_compliant_documentation for compliance alignment).
- Scenario definition and when to invoke this playbook.
- Roles and responsibilities (who does what).
- Decision points and criteria (when to escalate, when to declare incident).
- Ordered actions (phases: detect, contain, eradicate, recover, post-incident).
- Communication (internal, external, regulatory if applicable).
- Evidence and logging requirements (for audit/compliance).
- References to runbooks or tools used in each step.
- Optional: Mermaid diagram of the flow (use jarvis_generate_mermaid_diagram).

Align with NIST CSF 2.0 (e.g. RESPOND, RECOVER) and FFIEC where relevant. Save under ~/Cursor_Projects/Projects/[Project-Name]/documentation/playbooks/ as Markdown.
```

---

## 3. Turn an existing process into a runbook

Use this when you have notes or a process and want a formal runbook.

```
Using the JARVIS framework:

1. Run capability discovery, then check .cursor/capability-report.json.
2. I have an existing process: [paste or describe the process].

Turn it into a proper runbook:
- Use jarvis_write_documentation or jarvis_create_compliant_documentation so the doc has a title, date, and (if needed) compliance section.
- Structure: Purpose, Prerequisites, Steps (numbered), Verification, Rollback, Contacts/References.
- Add a simple Mermaid flowchart of the steps if it helps (jarvis_generate_mermaid_diagram).
- Save under ~/Cursor_Projects/Projects/[Project-Name]/documentation/runbooks/[short-name].md.
```

---

## 4. Add compliance and framework alignment to a runbook/playbook

Use this when you need NIST/FFIEC (or other) alignment on an existing doc.

```
Using the JARVIS framework:

1. Run capability discovery.
2. I have a runbook/playbook at: [path or paste content].

Use jarvis_create_compliant_documentation (or update the existing doc) to:
- Add a compliance section (NIST CSF 2.0, FFIEC) and map steps to relevant controls where applicable.
- Keep the existing procedure intact; add the alignment as a separate section or table.
- Ensure the document has date and classification.
- Save the updated version under ~/Cursor_Projects/Projects/[Project-Name]/documentation/runbooks/ or playbooks/.
```

---

## 5. Generate a runbook from a workflow YAML or checklist

Use this when you have a workflow or checklist and want a human-readable runbook.

```
Using the JARVIS framework:

1. Run capability discovery.
2. I have a workflow/checklist: [paste YAML, list, or path].

Generate a runbook that:
- Converts each step or task into a clear numbered procedure with prerequisites and verification.
- Uses jarvis_write_documentation or jarvis_create_compliant_documentation for the main body (title, date, structure).
- Optionally adds a Mermaid diagram (jarvis_generate_mermaid_diagram) showing the flow.
- Saves to ~/Cursor_Projects/Projects/[Project-Name]/documentation/runbooks/[name].md.
```

---

## 6. Review and improve an existing runbook or playbook

Use this for quality and consistency.

```
Using the JARVIS framework:

1. Run capability discovery.
2. Review this runbook/playbook: [path or paste content].

Use jarvis_analyze_documentation (if applicable) or a manual pass to:
- Check structure (purpose, steps, verification, rollback, contacts).
- Suggest clearer wording, missing steps, or safety checks.
- Suggest where a Mermaid diagram would help (and propose content for jarvis_generate_mermaid_diagram).
- Recommend compliance mapping (NIST CSF 2.0 / FFIEC) if not present.
- Output an improved version and save under the same project documentation folder.
```

---

## 7. Export runbook or playbook to Word

Use this when you need M365-compatible Word output.

```
Using the JARVIS framework:

1. Run capability discovery.
2. Convert this runbook/playbook to Word: [path to the .md file].

Use jarvis_convert_to_word so that:
- The Markdown is converted with headings, lists, and tables preserved.
- Any Mermaid diagrams are embedded or described so the Word doc is self-contained.
- The output is saved under ~/Cursor_Projects/Projects/[Project-Name]/deliverables/ or documentation/ (same project, no JARVIS workspace path).
```

---

## 8. Create a runbook index or catalog

Use this to maintain a list of runbooks/playbooks.

```
Using the JARVIS framework:

1. Run capability discovery.
2. Create a runbook and playbook index for the project: [Project-Name].

Scan or use the list I provide: [list or path to documentation/runbooks and playbooks/].

Generate a single Markdown index (jarvis_write_documentation) that includes:
- Title: "Runbook and Playbook Index"
- Date
- Table: Document name, Type (Runbook/Playbook), Purpose (1 line), Path or link.
- Optional: tags (e.g. access-review, incident, deployment).

Save as ~/Cursor_Projects/Projects/[Project-Name]/documentation/RUNBOOK-PLAYBOOK-INDEX.md.
```

---

## 9. Read a Word document and produce an assessment

Use this when you have a Word (.docx) document and want JARVIS to read it and produce a structured assessment.

```
Using the JARVIS framework:

1. Run capability discovery first, then check .cursor/capability-report.json.
2. Read the Word document and produce an assessment.

Document: [path to the .docx file, e.g. Documentation/JARVIS-PROMPTS-RUNBOOKS-PLAYBOOKS.docx, or paste/attach the document content if .docx is not readable as text].

Steps:
- If the file is in the workspace: use jarvis_read_file with file_path set to the document path. If the result is not readable (e.g. binary .docx), use the document I have attached or pasted below instead.
- Summarize the document: purpose, main sections, key points.
- Produce an assessment that includes:
  - Structure: heading hierarchy, tables, lists, completeness.
  - Compliance alignment: where it references or implies NIST CSF 2.0, FFIEC, or other frameworks; gaps.
  - Quality: clarity, consistency, missing elements (e.g. dates, ownership, version).
  - Recommendations: concrete improvements (structure, compliance mapping, wording).
- Optionally use jarvis_analyze_documentation if you first save the document content as Markdown in a temp path and pass that directory (or use the analysis style on the summarized content).
- Save the assessment report using jarvis_write_documentation or jarvis_create_compliant_documentation to ~/Cursor_Projects/Projects/[Project-Name]/documentation/assessments/ or Shared-Outputs/ (for framework-level). Include date and classification.
- If a Word version of the assessment is needed, use jarvis_convert_to_word on the saved Markdown assessment.
```

---

## Quick reference: JARVIS tools used

| Goal                         | Prefer this tool / step                          |
|-----------------------------|---------------------------------------------------|
| Time-stamped, compliant doc | `jarvis_create_compliant_documentation`          |
| General Markdown doc        | `jarvis_write_documentation`                     |
| Process/diagnostic diagram   | `jarvis_generate_mermaid_diagram`                 |
| Markdown → Word              | `jarvis_convert_to_word`                         |
| Quality / gap analysis      | `jarvis_analyze_documentation`                   |
| Read file                   | `jarvis_read_file`                               |
| Where to save               | `~/Cursor_Projects/Projects/{Project-Name}/documentation/runbooks/` or `playbooks/` |

---

## Where to save (reminder)

- **Correct:** `~/Cursor_Projects/Projects/{Project-Name}/documentation/runbooks/` or `playbooks/`
- **Wrong:** `~/Cursor_Projects/JARVIS/Projects/...` (do not save project deliverables inside the JARVIS workspace).

---

**Maintained by:** JARVIS Framework
**Version:** 1.0
**Last updated:** 2026-01-30
