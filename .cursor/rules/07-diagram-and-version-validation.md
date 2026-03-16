# Diagram Quality, Mermaid Validation & Library Version Mapping

**Priority**: HIGH
**Execution**: MANDATORY for security assessments, documentation, and project deliverables
**Compliance**: SDLC/SecDevOps Best Practices, PCI DSS 4.0 Req 6.3.1

---

## Purpose

Ensure all generated diagrams render correctly, all Mermaid syntax is validated before rendering, and all library/framework versions are mapped to known CVEs. Prevents:

1. Broken or illegible diagrams in deliverables (M365 Word, PDF)
2. Literal escape characters (`\n`, `\t`) appearing in rendered output
3. Missed CVEs from unscanned library versions
4. Outdated or stale vulnerability databases

---

## Rule 1: Mermaid Syntax Validation

### Before Rendering

**ALL Mermaid diagrams MUST be validated before generating PNGs or embedding in documents.**

#### Forbidden Patterns

| Pattern | Issue | Fix |
|---------|-------|-----|
| `\n` inside node labels | Renders as literal `\n` text in some renderers | Use `<br/>` instead |
| `\t` inside labels | Renders as literal `\t` | Use spaces |
| Unescaped special characters (`#`, `&`, `<`, `>`) | Breaks Mermaid parser | Use HTML entities or quotes |
| Unmatched quotes in labels | Parse failure | Ensure all `["..."]` labels are properly closed |
| Overly long single-line labels | Overflow/truncation in rendered PNG | Break into multiple lines with `<br/>` |

#### Validation Protocol

```bash
# Step 1: Extract Mermaid blocks from Markdown
python3 -c "
import re
from pathlib import Path
content = Path('report.md').read_text()
blocks = re.findall(r'\`\`\`mermaid\n(.*?)\n\`\`\`', content, re.DOTALL)
for i, block in enumerate(blocks):
    Path(f'diagram_{i}.mmd').write_text(block)
    # Check for forbidden patterns
    if '\\\\n' in block:
        print(f'WARNING: diagram_{i}.mmd contains literal backslash-n')
    if '\\\\t' in block:
        print(f'WARNING: diagram_{i}.mmd contains literal backslash-t')
"

# Step 2: Validate with mermaid-cli (mmdc)
for mmd in *.mmd; do
  mmdc -i "$mmd" -o "/tmp/test_${mmd%.mmd}.png" -p /tmp/puppeteer-config.json 2>&1
  if [ $? -ne 0 ]; then
    echo "FAIL: $mmd has syntax errors"
  fi
done

# Step 3: Only proceed to final render after all blocks validate
```

#### Auto-Fix Script

```bash
# Replace \n with <br/> in Mermaid node labels (inside ["..."] blocks)
python3 -c "
import re
from pathlib import Path

def fix_mermaid_newlines(content):
    def fix_block(match):
        block = match.group(0)
        block = re.sub(r'\[\"[^\"]*\"\]', lambda m: m.group(0).replace('\\\\n', '<br/>'), block)
        return block
    return re.sub(r'\`\`\`mermaid\n.*?\n\`\`\`', fix_block, content, flags=re.DOTALL)

for md in Path('.').glob('*.md'):
    content = md.read_text()
    fixed = fix_mermaid_newlines(content)
    if content != fixed:
        md.write_text(fixed)
        print(f'Fixed: {md.name}')
"
```

### Rendering Requirements

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| Width | 1920px minimum | Readable at full-page in M365 Word |
| Height | 1080px minimum | Proportional to width |
| Scale | 2x (`-s 2`) | High-DPI / retina quality (effective 3840x2160) |
| Background | White (`-b white`) | Print-friendly, visible in Word/PDF |
| Format | PNG | Universal compatibility |
| Output location | `~/Cursor_Projects/Projects/{Project-Name}/assets/mermaid_images/` | JARVIS project structure |

### Figma Integration (CommandCenter)

When Figma is available (CommandCenter MCP integration):

1. **Export Mermaid PNGs to Figma** for professional styling and annotation
2. **Generate high-res process flow diagrams** at 2x resolution minimum
3. **Save Figma exports** to `assets/figma/` alongside `assets/mermaid_images/`
4. **Embed Figma-styled versions** in M365 Word documents when available
5. **Fallback**: If Figma is unavailable, use Mermaid PNGs directly (still at 2x high-res)

---

## Rule 2: Library Version-to-CVE Mapping

### When to Execute

**MANDATORY** for all security assessments. Execute during SCA phase.

### Protocol

1. **Extract all dependency versions** from build files (`pom.xml`, `package.json`, `requirements.txt`, `go.mod`, etc.)
2. **Run Trivy SCA scan** with updated vulnerability DB (`trivy image --download-db-only` before scan)
3. **Cross-check framework versions** against OSV API for advisories Trivy may miss:

```bash
# Cross-check a specific library version against OSV
curl -s -X POST 'https://api.osv.dev/v1/query' \
  -H 'Content-Type: application/json' \
  -d '{"package":{"name":"org.springframework.boot:spring-boot","ecosystem":"Maven"},"version":"3.5.6"}'
```

4. **Document ALL checked libraries** in a "Library Version-to-CVE Mapping" section:
   - Libraries with CVEs: version, CVE ID, severity, fixed version, impact
   - Libraries verified CLEAN: version, verification source
   - Compile-time / test-scope only libraries: note as N/A for runtime risk

5. **Check for version overrides** that may conflict with managed versions:
   - Properties like `<log4j.version>` that override parent POM management
   - Unused version properties that risk accidental future downgrade
   - Document any discrepancies between declared and resolved versions

### Required Checks

| Library Category | Example | Check Method |
|---|---|---|
| Application framework | Spring Boot, Django, Express | OSV API + Trivy |
| Security framework | Spring Security, Passport.js | OSV API + Trivy |
| Logging libraries | Log4j, Logback, SLF4J | OSV API + Trivy |
| Serialization | Jackson, Gson, Protobuf | OSV API + Trivy |
| HTTP server | Tomcat, Netty, Undertow | OSV API + Trivy |
| Cryptography | BouncyCastle, OpenSSL bindings | OSV API + Trivy |
| Database drivers | JDBC, MongoDB driver | OSV API + Trivy |
| Container base image | amazoncorretto, alpine, debian | Trivy image scan |

### Trivy DB Freshness

- **MUST** update Trivy vulnerability DB before scanning if >24 hours old
- **MUST** record Trivy DB date in scan manifest and report
- **MUST** note if scan was performed with stale DB (>48 hours)

---

## Rule 3: Assessment Deliverable Quality Gate

Before finalizing any security assessment deliverables:

- [ ] All Mermaid diagrams validated (no `\n`, no syntax errors)
- [ ] All PNGs rendered at high-res (1920x1080 minimum, 2x scale)
- [ ] Library Version-to-CVE Mapping section present and complete
- [ ] Trivy DB date recorded (must be <48 hours old)
- [ ] OSV API cross-check performed for framework-level libraries
- [ ] Version override risks documented (if any)
- [ ] All diagram PNGs saved to `assets/mermaid_images/`
- [ ] Figma exports saved to `assets/figma/` (if Figma available)
- [ ] M365 Word document embeds high-res diagrams

**Pipeline requirement**: Any script that generates DOCX from Markdown containing Mermaid (e.g. `generate_security_assessment_deliverables.py`, report export) MUST call `convert_all_md_to_word_with_mermaid.py` (by `--path <dir>`), not `convert_single_md_to_word.py`. The single-file converter does not render Mermaid and results in raw diagram text in the deliverable.

**Framework-first (before changing conversion/embedding behavior)**: Validate existing capability first — run capability discovery; check `.cursor/capability-report.json` for `jarvis_convert_to_word`; confirm `Automation/convert_all_md_to_word_with_mermaid.py` and `Automation/HOW-TO-CONVERT-MD-TO-WORD.md`; reuse that script (or the MCP tool) rather than introducing a new path.

---

## Enforcement

This rule is enforced by:
- **Pre-render validation**: Syntax check before generating PNGs
- **Deliverable review**: Quality gate checklist before transfer
- **Audit trail**: Scan manifest records DB dates and tool versions

---

_Last Updated: 2026-02-06_
_JARVIS Framework Version: 2.0_
