# Security Policy

## Supported Versions

To ensure the security of our financial services infrastructure, we only support the latest versions of our software.

| Version | Supported          |
| ------- | ------------------ |
| 1.0.x   | :white_check_mark: |
| < 1.0   | :x:                |

## Reporting a Vulnerability

We take the security of our systems seriously. If you believe you have found a security vulnerability in this project, please report it to us as described below.

**Do not report security vulnerabilities through public GitHub issues.**

### Reporting Process

1.  Please email `security@ai-business-consulting.com` (or your designated security contact).
2.  In your report, please include:
    *   Type of issue (e.g. buffer overflow, SQL injection, cross-site scripting, etc.)
    *   Full paths of source file(s) related to the manifestation of the issue
    *   The location of the affected source code (tag/branch/commit or direct URL)
    *   Any special configuration required to reproduce the issue
    *   Step-by-step instructions to reproduce the issue
    *   Proof-of-concept or exploit code if possible
    *   Impact of the issue, including how an attacker might exploit the issue

### Response Timeline (SLA)

*   **Acknowledgment:** 24 hours
*   **Triage:** 48 hours
*   **Remediation Plan:** 5 business days
*   **Public Disclosure:** Coordinated disclosure after remediation verification.

## Security Measures

This project adheres to the following security controls:

*   **Static Application Security Testing (SAST):** All code is scanned for vulnerabilities prior to merge.
*   **Dependency Scanning:** All dependencies are checked against the National Vulnerability Database (NVD).
*   **Secret Scanning:** Commits are blocked if they contain credentials.
*   **Code Review:** All changes require at least one approval from a CODEOWNER.

## FFIEC Alignment

This policy aligns with FFIEC Information Security Booklet guidance on:
*   Vulnerability Management
*   Incident Response
*   Software Development Life Cycle (SDLC) Security
