# Validation Before Claim (JARVIS Framework)

**Priority**: CRITICAL
**Principle**: Do not state something as true before validating it.

---

## Rule

1. **Do not assert outcomes you have not verified.**
   Report only what was actually observed (e.g. HTTP status, script output, probe results). Do not claim an outcome is true without running the check or citing a validated source.

2. **Validate assumptions against official documentation or code.**
   When documenting API behavior, credentials, or product behavior, validate against official docs or existing working code (e.g. successful runs in the repo or in project evidence).

3. **Reuse proven patterns from successful workflows.**
   If a workflow already succeeded in this workspace (e.g. GitHub Security Assessment projects using `GITHUB_ENTERPRISE_ADMIN_TOKEN` and `GITHUB_API_URL`), use the same credential source, API base, and run pattern instead of inventing new ones.

4. **State what was validated.**
   When giving instructions, distinguish between "validated" (we ran it / we checked the doc) and "expected" or "required" (user must ensure X).

---

## Examples

**Bad:** "The org is on GitHub Enterprise." (stated without having checked the API base or run a request.)

**Good:** "GET /orgs/dfh-digital-insight/installations returned 404 at https://api.github.com. For GitHub Enterprise, set GITHUB_API_URL in credentials.env and run the same way as successful assessments (source Automation/load-credentials.sh)."

**Bad:** "Set GITHUB_API_URL to your GHE URL." (without pointing to where that URL is already used successfully.)

**Good:** "Use the same API base as GitHub Security Assessment runs: source Automation/load-credentials.sh (loads credentials.env), then run the script; GITHUB_API_URL is used by Automation/assess-github-repo.py for dfh-digital-insight repos."

---

## References

- `.cursorrules`: "Validate assumptions from official Contrast documentation"
- `Documentation/CONTRAST-OFFICIAL-DOCUMENTATION.md`: "Validation: Assumptions and credential/API behavior are validated against the official documentation"
- Successful GitHub assessments: e.g. `~/Cursor_Projects/Projects/ibe-Admin-BFF-Security-Assessment/evidence/github-assessment.md` (uses GitHub Admin token from credentials.env)
