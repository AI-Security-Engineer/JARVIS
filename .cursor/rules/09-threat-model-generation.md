# Threat Model Generation & Visualization Standards

**Priority**: HIGH
**Execution**: MANDATORY for all security assessments
**Compliance**: NIST CSF 2.0, OWASP ASVS, STRIDE, IriusRisk Integration

---

## Purpose

Establishes standards for generating threat models from JARVIS security assessment results. All threat models MUST be produced in both **machine-readable** formats (for tool ingestion) and **human-readable** Mermaid visualizations (for review and communication).

---

## Rule 1: Threat Model Outputs (Mandatory)

Every security assessment project MUST produce the following threat model artifacts in the `threat-models/` subdirectory:

### Machine-Readable Formats

| Format | File Pattern | Purpose |
|--------|-------------|---------|
| **OTM JSON** | `{repo}-threat-model.otm.json` | Open Threat Model standard - primary IriusRisk import format |
| **IriusRisk XML** | `{repo}-threat-model.xml` | IriusRisk-native XML import |
| **YAML** | `{repo}-threat-model.yaml` | Human-editable, Git-friendly format |
| **Threats JSON** | `{repo}-threats.json` | Simplified threat list for programmatic use |

### Human-Readable Format (Mermaid)

| Format | File Pattern | Purpose |
|--------|-------------|---------|
| **Mermaid Markdown** | `{repo}-threat-model-visual.md` | Visual threat model with embedded Mermaid diagrams |
| **Mermaid DOCX** | `{repo}-threat-model-visual.docx` | M365-compatible Word document (auto-generated from .md) |

### Required Mermaid Diagram Types

Every threat model visualization MUST include these diagrams:

1. **Architecture & Trust Zones** (flowchart) - Components, trust boundaries, and dataflows
2. **Severity Distribution** (pie chart) - Findings by Critical/High/Medium/Low
3. **STRIDE Distribution** (pie chart) - Threats classified by STRIDE category
4. **Security Tool Coverage** (pie chart) - Findings by scanning tool
5. **Threat Category Breakdown** (flowchart) - Categories with severity indicators
6. **Risk Assessment Quadrant** (quadrant chart) - Likelihood vs. Impact
7. **Top Threats Table** (markdown) - Detailed listing with CWE and STRIDE mappings
8. **CWE Summary Table** (markdown) - Aggregated CWE findings

---

## Rule 2: Mermaid Diagram Quality Standards

### FORBIDDEN Patterns in Mermaid Diagrams

| Pattern | Issue | Correct Alternative |
|---------|-------|---------------------|
| `\n` in node labels | Renders as literal text | Use `<br/>` for line breaks |
| `\t` in labels | Renders as literal text | Use spaces |
| Unescaped `<`, `>` | Breaks parser | Use `&lt;`, `&gt;` or quote the label |
| Unescaped `#` | Interpreted as comment | Use `&num;` or quote the label |
| Labels longer than 60 chars | Overflow in rendered output | Truncate with `...` |
| Unmatched quotes | Parse failure | Ensure all `["..."]` are balanced |

### Required Rendering Parameters

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| Line breaks | `<br/>` only | `\n` FORBIDDEN in all Mermaid content |
| Label length | 60 characters max | Prevents overflow |
| Node text | Sanitized | HTML entities for special chars |
| Trust zone styling | Color-coded subgraphs | Visual trust boundary distinction |
| Severity colors | Critical=#dc3545, High=#fd7e14, Medium=#ffc107, Low=#28a745 | Consistent severity color coding |

**Severity distribution (color by name):** Color is **by severity name/variable**, not by slice order. **Critical = red, High = orange, Medium = yellow, Low = green** — always. Mermaid pie charts assign color by slice position (and reorder by size), so they cannot guarantee color-by-name. Use a **flowchart** with one node per severity and explicit `style &lt;node&gt; fill:#hex` so each severity always gets its Rule 09 color. Script: `Automation/enhance_assessment_reports.py` `gen_severity_pie()` emits a flowchart, not a pie.

---

## Rule 3: Severity Label Standards

### Semgrep Severity Mapping

Semgrep uses non-standard severity labels. ALL reports MUST map them:

| Semgrep Label | Industry Standard | Condition |
|---------------|-------------------|-----------|
| `ERROR` | **Critical** | If finding is injection, RCE, deserialization, command injection |
| `ERROR` | **High** | All other ERROR findings |
| `WARNING` | **Medium** | All WARNING findings |
| `INFO` | **Low** | All INFO findings |

### Hadolint Severity Mapping

| Hadolint Label | Industry Standard |
|----------------|-------------------|
| `error` | **High** |
| `warning` | **Medium** |
| `info` | **Low** |
| `style` | **Low** |

### Forbidden Raw Labels

The following labels MUST NEVER appear in any deliverable (Markdown, DOCX, XLSX, OTM):

- `ERROR` (use Critical or High)
- `WARNING` (use Medium)
- `INFO` as severity (use Low; "Info" as an informational note is acceptable in prose)

---

## Rule 4: Threat Model Generation Pipeline

### Execution Order

```bash
# Step 1: Generate machine-readable threat models from scan results
python3 Automation/generate_iriusrisk_threat_models.py

# Step 2: Generate Mermaid visualizations from threat model data
python3 Automation/generate_threat_model_mermaid.py

# Step 3: Convert Mermaid visualizations to M365 DOCX
for proj_dir in ~/Cursor_Projects/Projects/*-Security-Assessment/threat-models/; do
  python3 Automation/convert_all_md_to_word_with_mermaid.py --path "$proj_dir"
done
```

### When to Execute

- **After every security assessment** (new or rescan)
- **After fixing findings** (to update threat model with current state)
- **Before delivering assessment reports** (threat models are part of deliverables)
- **When regenerating M365 documents** (include threat model DOCX in regeneration)

---

## Rule 5: STRIDE Classification Standards

### Mapping Scan Findings to STRIDE

| Finding Category | STRIDE Elements |
|------------------|----------------|
| Hardcoded secrets, API key exposure | Information Disclosure, Spoofing |
| Shell injection, command injection | Tampering, Elevation of Privilege |
| XSS, insecure DOM methods | Tampering, Information Disclosure |
| Deserialization vulnerabilities | Tampering, Elevation of Privilege |
| Container running as root | Elevation of Privilege |
| Missing branch protection | Repudiation, Tampering |
| SCA Critical/High CVEs | Varies by CVE type |
| Insecure configuration | Information Disclosure, Elevation of Privilege |
| Unsafe reflection | Tampering, Elevation of Privilege |
| Path traversal | Information Disclosure, Tampering |

---

## Rule 6: IriusRisk Integration

### OTM Standard Compliance

All OTM JSON files MUST include:

- `otmVersion`: "0.2.0"
- `project`: name, id, description, owner, tags, attributes (riskRating, assessmentDate, framework, compliance)
- `representations`: at least one threat-model representation
- `trustZones`: Source Code Repository, CI/CD Pipeline, Container Runtime, Application Runtime, Data Store
- `components`: assessed repository, CI/CD pipeline, source code
- `dataflows`: source-to-cicd, cicd-to-runtime
- `threats`: all findings with STRIDE categories, CWEs, risk scores, mitigations
- `mitigations`: remediation guidance for each threat

### Import Testing

Before delivering threat models:
1. Validate OTM JSON against schema
2. Verify XML contains all trust zones, components, and threats
3. Confirm YAML is parseable
4. Test import into IriusRisk (when available)

---

## Rule 7: Project Directory Structure

```
~/Cursor_Projects/Projects/{Project-Name}-Security-Assessment/
├── reports/                    # Comprehensive assessment reports
├── scan-results/               # Raw scan output (JSON, text)
├── deliverables/               # Excel remediation plans, final docs
├── threat-models/              # ALL threat model artifacts
│   ├── {repo}-threat-model.otm.json       # OTM standard
│   ├── {repo}-threat-model.xml            # IriusRisk XML
│   ├── {repo}-threat-model.yaml           # YAML format
│   ├── {repo}-threats.json                # Simplified threats
│   ├── {repo}-threat-model-visual.md      # Mermaid visualization (Markdown)
│   └── {repo}-threat-model-visual.docx    # Mermaid visualization (Word)
└── documentation/              # Supporting documentation
```

---

## Enforcement

- **Generator scripts**: `Automation/generate_iriusrisk_threat_models.py`, `Automation/generate_threat_model_mermaid.py`
- **Converter**: `Automation/convert_all_md_to_word_with_mermaid.py`
- **Quality gate**: No `\n` in Mermaid, no raw Semgrep labels in any deliverable
- **Audit**: Verify all 6 threat model files exist per project before delivery

---

_Last Updated: 2026-02-09_
_JARVIS Framework Version: 2.1_
