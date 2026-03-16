# Candescent work repos — no personal content

**Rule:** Candescent work GitHub repos (IT-Infrastructure-and-InfoSec, dfh-digital-insight, dfh-*) must **not** contain credentials, personal IPs, Compass, SAGE, Scholarship, or other personal project references. AI-Business-Consulting repos sync personal projects (SAGE, COMPASS, SIGIL, integrations); work repos do not.

**Before pushing to remote `work`:**
- The pre-push hook runs the personal-content audit. If any finding is reported, the push is blocked.
- Remove or redact the reported content, then push again. Reports are in `Shared-Outputs/audits/`.

**To audit manually:** `python3 Automation/audit_candescent_repos_for_personal_content.py .`
**Full doc:** `Documentation/CANDESCENT-REPOS-AUDIT.md`
