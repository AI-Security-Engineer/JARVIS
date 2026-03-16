# Credentials CIA — never in AI context, chats, or logs

**Rule:** Maintain Confidentiality, Integrity, and Availability (CIA) of credentials in `jarvis-credentials/credentials.env`. Those values must **never**:

- Enter AI model context (no MCP tool, script, or agent may read or stream credentials.env contents into an LLM).
- Appear in chat transcripts, logs, or stdout (scripts must only use env vars in process; never echo, log, or write to file).
- Be committed to any repo (already enforced by .gitignore and export excludes).

**Allowed:** Scripts that source or load credentials.env and use the resulting environment variables only within the same process (e.g. `source Automation/load-credentials.sh` then run a command that uses `GITHUB_TOKEN`). Redact any token or secret in log messages (e.g. `[REDACTED]`).

**Reference:** `.cursor/rules/11-redact-tokens-and-credentials.md`, `.gitignore` (jarvis-credentials/, **/credentials.env).
