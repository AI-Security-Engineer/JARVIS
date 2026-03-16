# Candescent Audit Pattern Categories

**Purpose:** Define what counts as "personal content" when auditing Candescent work GitHub repos. Work repos must not contain credentials, personal IPs, or references to personal projects (SAGE, COMPASS, SIGIL, Scholarship, etc.). AI-Business-Consulting repos sync those; Candescent work repos do not.

**Config:** `config/candescent-audit-patterns.yaml`
**Scanner:** `Automation/audit_candescent_repos_for_personal_content.py`

---

## Categories

| Category | Description | Examples |
|----------|-------------|----------|
| **secrets** | Credential file names, token variable names, or literal tokens | `credentials.env`, `GITHUB_PERSONAL_ACCESS_TOKEN=`, `proton.me`, `ghp_xxx`, Slack `xoxb-` |
| **personal_ips** | Personal lab IPs and node names | `192.168.1.x`, `10.20.30.x`, CommandCenter, RoguePurple, Mo-o, Envy |
| **personal_projects** | Personal project names and path fragments | Compass, SAGE, Scholarship-Aid, Scholarship-AI-Agent, MarineScienceGrants, LodoSoftware, SIGIL; paths like `Projects/tooling/Scholarship-AI-Agent` |
| **personal_identity** | Personal email, name, or org in non-instructional context | `ai-business-consulting@proton.me`, `augustine`, AI-Business-Consulting (when not in "personal account" docs) |

---

## Allowlist

Some files are allowed to contain certain matches so we avoid false positives:

- **document_style_compass_sage.py** — "Compass / SAGE" as a style name (no paths) → allowlist `personal_projects` in that file.
- **github-token-routing, mcp-harness, validate-git-remote, GITHUB-TEST-SETUP, github-repository-rules-policy** — Instructional docs that mention AI-Business-Consulting or token names → allowlist `personal_identity` or `secrets` in those paths.
- **setup-credentials, load-credentials, git-credential-helper** — Docs that reference credential variable names (not literal secrets) → allowlist `secrets` in those paths.

Allowlist is keyed by file path (repo-relative) and optional category; see `config/candescent-audit-patterns.yaml` for the full list.
