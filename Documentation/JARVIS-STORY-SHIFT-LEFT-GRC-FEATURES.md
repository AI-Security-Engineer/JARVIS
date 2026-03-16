# The JARVIS Framework: A Story

**Shift left, GRC, and all features — told in under-1000-character sections.**

---

## Part 1 — What JARVIS Is

JARVIS is an AI MCP harness that lives inside Cursor. It doesn’t replace your IDE; it turns it into an AppSec intelligence system. Its job is the “AppSec Intelligence Orchestration Program”: find who owns which apps, surface AppSec risk (especially manual processes and legacy dependencies), replace brittle workflows with standards, and produce defensible, prioritized plans. JARVIS prefers evidence over completeness and runs statelessly—continuity comes from JSON and handoffs, not memory. The workspace is the framework repo; real project work lives in `~/Cursor_Projects/Projects/`, one level up. Think of JARVIS as the operating system for how security, governance, and development get orchestrated inside Cursor.

---

## Part 2 — Shift Left and JARVIS

“Shift left” means moving security earlier in the lifecycle: into design, planning, and development instead of after release. JARVIS is built for that. Threat modeling happens in the design phase (IriusRisk, STRIDE, secure-by-design patterns). Security requirements and controls are defined up front. In development, JARVIS ties into approved AI tools (Cursor, Copilot), enforces “AI-generated code must pass SAST/IAST/SCA,” and treats JARVIS as the system of record for AI governance and DevSecOps config. Security tools (Snyk, Contrast, etc.) and CI/CD integrations are standardized so findings are caught at commit and PR time, not in production. The framework’s risk order puts manual AppSec processes first—the very thing shift left is meant to eliminate. JARVIS doesn’t just describe shift left; it encodes it in rules, tools, and Confluence/automation so design, code, and pipeline all run security earlier.

---

## Part 3 — GRC Capabilities (Governance, Risk, Compliance)

JARVIS delivers GRC through structure and tooling. **Governance**: NIST CSF 2.0 GOVERN, FFIEC, and GRCM shape how policies and controls are written. JARVIS is the system of record for AI governance and AppSec config; Confluence pages reference it. **Risk**: A risk register (`jarvis_update_risk_register`), immutable risk priority (manual processes, NCR dependencies, stalled reviews, ownership ambiguity, cross-subsidiary redundancy), and confidence discipline (0–100, no guessing when signal is weak). **Compliance**: `jarvis_create_compliant_documentation` produces NIST/FFIEC/GRCM/OWASP/PCI-DSS/SOC2-aligned docs; automation and report generators output M365-ready, audit-friendly artifacts. GRC isn’t a separate module—it’s how JARVIS writes docs, ranks risk, and links controls to frameworks so audits and oversight have one coherent story.

---

## Part 4 — Tools and the MCP Harness

JARVIS exposes 80+ MCP tools across seven servers, but Cursor has a tool limit. So JARVIS uses an MCP Harness: a master config lists every server; profiles (documentation, security, communication, etc.) choose which subset loads for the task. You get “just enough” tools instead of “everything at once.” The JARVIS server itself offers docs (compliant documentation, Mermaid, Word conversion, documentation analysis), projects and risk (create project, update risk register), search and time, Cursor docs/settings, and packaging. Other servers add Atlassian (Jira, Confluence), Slack, Microsoft Learn, browser automation, and PAI (local AI, agents, skills). Capability discovery runs first every session so agents see what exists before calling tools—framework-first, no duplicate behavior.

---

## Part 5 — Fabric, PAI, and Automation

Beyond raw tools, JARVIS leans on **Fabric** (233+ patterns) and **PAI** (agents, context, skills). Fabric patterns cover threat modeling, summaries, secure-by-design questions, Semgrep/Nuclei rules, incident analysis, and report writing—reusable prompts that turn Snyk/Contrast/outputs into structured artifacts. PAI adds agent routing, skill runs, and local AI queries so specialized workflows (e.g., security analyst, compliance validator) run in a consistent way. The **Automation** layer has 60+ scripts: Confluence updates, Snyk PoV and security-tool standardization, backup management, capability discovery, report generation, and testing. Shift left and GRC are implemented here—CI/CD, Confluence, and risk evidence flow through these scripts and patterns, not ad hoc one-offs.

---

## Part 6 — Cursor, Rules, and Workflows

JARVIS is built for Cursor 2.4: skills (e.g., compliance validator, plan-mode workflow), subagents (e.g., security-auditor), hooks (compliance, audit, project organization, framework enforcement, secret redaction), and agent modes (Plan, Debug, Ask, Manual, Max). Project rules live in `.cursorrules`; capability discovery and backup-before-edit are mandatory. Workflows are explicit: discovery first, then backup before changing core files, then implement and test. Project files always go under `~/Cursor_Projects/Projects/`. Handoff discipline kicks in when context is low: write DONE/PARTIAL/BLOCKED to shared storage so the next agent can continue. Every feature—shift left, GRC, tools, Fabric, PAI, automation—runs through this rule set so the story of “what JARVIS is” is also “how JARVIS is run.”

---

## Part 7 — The Whole Story in One Line

JARVIS is the Cursor-based harness that makes shift left real (design-through-pipeline security), GRC actionable (governance, risk register, compliant docs tied to NIST/FFIEC/GRCM), and features usable (80+ tools via profiles, 233+ Fabric patterns, PAI agents, 60+ automation scripts, Cursor skills/hooks/modes)—all under one set of rules so AppSec intelligence is orchestrated, not scattered.
