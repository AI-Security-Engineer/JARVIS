# Wiz Code vs Snyk Code: Pull Request Review Comparison (PCI DSS Context)

**Purpose:** Compare Wiz Code (Wiz SAST / Wiz Code ASPM) and Snyk Code for reviewing pull requests, with pros/cons and PCI DSS relevance.
**Audience:** AppSec, DevSecOps, and compliance teams evaluating SAST/PR tooling.
**Date:** January 2026.

---

## 1. Overview

| Aspect | **Snyk Code** | **Wiz Code (Wiz SAST)** |
|--------|----------------|--------------------------|
| **Product** | Developer-first SAST; part of Snyk platform (SCA, Container, IaC, etc.) | Code security within Wiz Code ASPM; SAST in Public Preview (Dec 2025) |
| **PR integration** | Native PR Checks: auto-scan on PR, security reviews/notes on PR, Pass/Fail in SCM | PR scanning; findings in PR; developer can comment `#wiz remediate` for AI-assisted fix |
| **Analysis** | Semantic, AI-based engine; data flow, control flow, taint; interfile analysis | SAST + code-to-cloud mapping (repo → CI → container → runtime); Security Graph correlation |
| **Scope** | Code-only (SAST); pairs with Snyk Open Source, Container, etc. in same platform | Code + SCA, secrets, IaC, supply chain in one ASPM; can ingest Snyk Code (and others) |

---

## 2. Pull Request Review Capabilities

### Snyk Code – PR Checks

- **When:** Webhook from SCM triggers scan when a PR is created/updated.
- **What:** Scans code changes; can run “before vs after” branch comparison so PR fails only if the *new* branch introduces more issues.
- **Where:** Results in SCM (e.g. GitHub): security review, inline notes, PR comment with issue summary by severity.
- **Tests:** Snyk Open Source (dependencies, licenses) + **Snyk Code** (code security) in PR Checks.
- **Flow:** Developer opens PR → Snyk scans → Snyk posts review/comment → developer fixes → Pass/Fail blocks merge per policy.

### Wiz Code (Wiz SAST) – PR Experience

- **When:** Repository and pull request scanning (orchestrated via Wiz policy engine).
- **What:** SAST findings plus code-to-cloud context (where code runs, exposure, permissions, sensitive data).
- **Where:** Findings in Wiz portal and in PR; in PR, developer can comment `#wiz remediate` to request an AI-suggested fix.
- **Tests:** SAST; Wiz Code also covers SCA, secrets, IaC, supply chain in same platform.
- **Flow:** Developer opens PR → Wiz scans → findings in PR + Wiz → developer uses `#wiz remediate` or portal for remediation.

---

## 3. Pros and Cons

### Snyk Code (for PR review)

| Pros | Cons |
|------|------|
| Mature PR Checks: native SCM integration, before/after branch logic, clear Pass/Fail in PR | Code-centric; no built-in cloud/runtime context for prioritization |
| AI-based engine with data flow, control flow, taint; fewer false positives in practice | Evidence for “code review” and “security testing” only; cloud exposure is separate (other tools/process) |
| Strong developer workflow: IDE plugins, CLI, API, Jira export | PCI “code review” and “vulnerability management” evidence may require mapping Snyk → controls yourself |
| Single platform with Open Source, Container, IaC in same PR/scan story | No native “is this deployed / internet-facing?” in Snyk Code itself |
| Fix guidance and “fix analysis” with examples | — |
| Many languages; interfile analysis (all supported except Ruby) | — |

### Wiz Code / Wiz SAST (for PR review)

| Pros | Cons |
|------|------|
| Code-to-cloud context: prioritization by deployment, exposure, permissions, sensitive data | SAST in Public Preview (newer than Snyk Code for PR-focused SAST) |
| Single ASPM: SAST + SCA, secrets, IaC, supply chain in one policy engine and portal | PR remediation flow (`#wiz remediate`) is newer; less long-term PR UX track record than Snyk |
| Can ingest Snyk Code (and others); one place for code + cloud risk | Requires Wiz platform and Security Graph; heavier dependency on Wiz ecosystem |
| AI SAST agent: triage, “why exploitable” / false positive, suggested fix in portal and PR | Evidence for PCI still needs to be mapped to Req 6.2.4 / 6.3 (Wiz does not publish PCI evidence packs) |
| Zero-config code-to-cloud mapping (repo → pipeline → image → workload) | — |
| PR comment `#wiz remediate` for AI fix in developer workflow | — |

---

## 4. PCI DSS Relevance (High-Level)

PCI DSS 4.0 requirements that align with “reviewing pull requests” and secure SDLC:

| PCI DSS 4.0 | Requirement | How PR review / SAST supports it |
|-------------|-------------|-----------------------------------|
| **Req 6.2** | Secure SDLC | Security activities integrated into development (e.g. PR as gate). |
| **Req 6.2.4** | Code review / security code review / code review procedures | Automated security review on every PR (SAST) + human review where required. |
| **Req 6.3** | Security vulnerabilities identified and addressed | PR scans find vulnerabilities before merge; fix or exception before production. |
| **Req 6.3.2** | Security testing (e.g. SAST), software component inventory | SAST in PR = security testing; SCA in same PR (Snyk) or same platform (Wiz) supports component inventory. |
| **Req 6.4.2** | Public-facing web applications protected (e.g. secure coding, review) | Catching injection, XSS, misconfig in PR reduces risk to public-facing apps. |

Both tools can support **Req 6.2, 6.2.4, 6.3, 6.3.2, and 6.4.2** by:

- Running automated security (SAST, and optionally SCA) on every PR.
- Providing findings and fix guidance so issues are addressed before merge.
- Producing scan results and PR status that can be retained as evidence (e.g. in JARVIS ECR) and mapped to the requirements above.

**Differentiator for PCI / risk prioritization:**

- **Snyk Code:** Evidence is “we run SAST on every PR; here are findings and resolutions.” For PCI, you document that PR checks enforce secure code review and vulnerability identification. Exposure (e.g. “is this app internet-facing?”) is not in Snyk Code; you tie that from elsewhere if needed for prioritization or scope.
- **Wiz Code:** Same evidence, plus **exposure-aware prioritization** (e.g. “this SAST finding is in code that builds an internet-exposed workload”). That can help focus remediation and audit narrative on in-scope / high-impact systems (e.g. CDE or connected-to-CDE apps).

---

## 5. Summary Table (PR Review + PCI DSS)

| Criteria | Snyk Code | Wiz Code (Wiz SAST) |
|----------|-----------|----------------------|
| **PR-native scanning** | Yes (PR Checks, before/after, Pass/Fail) | Yes (repo + PR scanning) |
| **Findings in PR** | Yes (review, comments, summary) | Yes (findings + `#wiz remediate`) |
| **AI / fix guidance** | Yes (fix analysis, examples) | Yes (AI agent + suggested fix; `#wiz remediate`) |
| **PCI 6.2.4 (code review)** | Strong (automated security review on PR) | Strong (same) |
| **PCI 6.3 (vuln identification)** | Strong (SAST in PR) | Strong (SAST in PR) |
| **Prioritization** | Severity, priority score, data flow | Severity + **cloud context** (deployed, exposed, sensitive data) |
| **Platform scope** | Snyk: Code + Open Source + Container + IaC | Wiz: Code + SCA + secrets + IaC + supply chain + cloud |
| **Evidence for PCI** | Use scan results + PR status; map to 6.2.4/6.3 yourself or via JARVIS | Same; Wiz does not ship PCI evidence packs; map via JARVIS/ECR |
| **Best fit** | Teams that want a dedicated, mature PR SAST and already use (or want) Snyk platform | Teams that want code risk prioritized by deployment/exposure and already use (or want) Wiz CNAPP/ASPM |

---

## 6. JARVIS Framework Alignment

- **Snyk:** Documented in [Snyk Security Standardization Plan](./Snyk-Security-Standardization-Plan.md) and [SNYK-MCP-SCM-CICD-INTEGRATION-VISION](./SNYK-MCP-SCM-CICD-INTEGRATION-VISION.md). Snyk Code PR Checks support “security at commit and PR time” per JARVIS shift-left and PCI Req 6.2/6.2.4/6.3. Snyk findings can feed `jarvis_create_compliant_documentation`, ECR, and risk register.
- **Wiz:** No Wiz MCP in JARVIS today. Wiz Code/SAST can still be used as the SAST layer in pipelines; evidence (scan reports, PR status) can be mapped to PCI and stored in ECR via existing JARVIS automation.
- **PCI evidence:** Use `jarvis_ecr_register_evidence` with framework `PCI-DSS-4.0` and control references (e.g. 6.2.4, 6.3) when attaching PR scan results or dashboards as evidence.

---

**Maintained by:** JARVIS
**Last updated:** January 2026
