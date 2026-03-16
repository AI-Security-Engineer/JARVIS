# Contributing to JARVIS

We follow a secure Software Development Life Cycle (SDLC) compliant with FFIEC guidelines.

## Development Process

1.  **Issue Creation:** All work must track back to a Jira ticket or GitHub Issue.
2.  **Branching:** Create a feature branch from `main`. Naming convention: `feat/issue-ID-description`.
3.  **Development:** Follow secure coding practices (OWASP Top 10).
4.  **Testing:** Local tests must pass before pushing.
5.  **Pull Request:**
    *   Target `main` branch.
    *   Fill out the Pull Request Template completely.
    *   Request review from Code Owners.
6.  **Review:** Code must be reviewed by at least one other person (or AI agent acting as reviewer).
7.  **Merge:** Squash and merge to keep history clean.

## Security Requirements

*   **No Secrets:** Never commit API keys, passwords, or tokens.
*   **Input Validation:** Sanitize all external inputs.
*   **Least Privilege:** Request only necessary permissions.
*   **Dependencies:** Do not add new dependencies without approval.

## Commit Messages

Follow the Conventional Commits specification:

*   `feat: add new MCP server`
*   `fix: resolve memory leak in harness`
*   `docs: update FFIEC audit guide`
*   `sec: patch vulnerability in dependency`

## FFIEC Compliance

By contributing, you agree that your code:
1.  Contains no malicious logic.
2.  Does not bypass established security controls.
3.  Is your own work or properly licensed.
