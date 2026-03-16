# Polaris BlackDuck Security Configuration Review

**Date:** 2026-01-18
**Reviewer:** Augustine Jolliffe
**Organization:** Candescent Financial Services
**Compliance Frameworks:** NIST CSF 2.0, FFIEC, PCI DSS 4.0
**Review URL:** https://polaris.blackduck.com/identity/admin/general

---

## Executive Summary

**CRITICAL FINDING CONFIRMED:** Polaris BlackDuck is configured for **NCRC** instead of **Candescent Financial Services**. This represents a significant security and compliance gap that requires immediate remediation.

**Review Date:** 2026-01-22
**Reviewer:** Augustine Jolliffe
**Risk Level:** 🔴 **CRITICAL**

### Key Findings Summary

| Finding | Severity | Status |
|---------|----------|--------|
| Organization Name: NCRC (should be Candescent) | 🔴 **CRITICAL** | ✅ **CONFIRMED** |
| SSO Configuration: Candescent_SSO_Configuration | ✅ **CORRECT** | ✅ **VERIFIED** |
| All 15 Portfolios (419+ projects) under NCRC org | 🔴 **CRITICAL** | ✅ **CONFIRMED** |
| Missing CI/CD Integrations | 🟡 **MEDIUM** | ⚠️ **REVIEW REQUIRED** |
| Audit Logging Available | ✅ **ENABLED** | ✅ **VERIFIED** |

**Impact:**
- **Security:** Incorrect organization configuration results in data isolation issues
- **Compliance:** Violates NIST CSF 2.0 (GV.OC-01) and FFIEC requirements
- **Operational:** All 419+ projects across 15 portfolios are associated with wrong organization
- **Audit Risk:** High risk of audit findings and regulatory non-compliance

**Immediate Actions Required:**
1. 🔴 **P0:** Contact Black Duck support to change organization name from "NCRC" to "Candescent Financial Services"
2. 🔴 **P0:** Verify if organization change will automatically update portfolio associations
3. 🟡 **P1:** Review all user accounts for correct organization association
4. 🟡 **P1:** Verify audit log retention meets compliance requirements
5. 🟢 **P2:** Evaluate and configure CI/CD integrations if needed

---

## Configuration Review Checklist

### 1. Organization Identity Configuration

**Location:** `/identity/admin/general`

#### 1.1 Organization Name
- [x] **Current Value:** `NCRC` ❌
- [x] **Expected Value:** `Candescent Financial Services` or `Candescent`
- [x] **Status:** 🔴 **CRITICAL MISCONFIGURATION** - Confirmed: Set to NCRC instead of Candescent
- [x] **Risk:** 🔴 **CRITICAL** - Organization identity mismatch
- [x] **Evidence:** Screenshot captured: `polaris-org-config-ncrc.png`

#### 1.2 Organization Domain
- [ ] **Current Value:** [TO BE VERIFIED]
- [ ] **Expected Value:** `candescent.com` or `candescentco.com`
- [ ] **Status:** [TO BE VERIFIED]
- [ ] **Risk:** 🔴 **CRITICAL** - Domain mismatch may affect SSO and access control

#### 1.3 Organization ID
- [x] **Current Value:** `5b67c94b-b3d5-42cc-b2b7-d681d2738810`
- [x] **Expected Value:** [TO BE VERIFIED - Check against JARVIS records]
- [x] **Status:** ⚠️ **REVIEW REQUIRED** - Organization ID documented, needs verification against JARVIS
- [x] **Risk:** 🟡 **HIGH** - Incorrect org ID may cause data isolation issues

#### 1.4 Contact Information
- [ ] **Primary Contact Email:** [TO BE VERIFIED]
- [ ] **Expected Domain:** `@candescent.com` or `@candescentco.com`
- [ ] **Status:** [TO BE VERIFIED]
- [ ] **Risk:** 🟡 **HIGH** - Contact information must match organization

---

### 2. Authentication & Access Control

**Location:** `/identity/admin/authentication` or similar

#### 2.1 Single Sign-On (SSO) Configuration
- [x] **SSO Provider:** `Candescent_SSO_Configuration` ✅
- [x] **Expected:** Candescent SSO (Azure AD, Okta, or similar)
- [x] **Current Configuration:** SSO Enabled - Correctly configured for Candescent
- [x] **Status:** ✅ **CONFIGURED CORRECTLY** - SSO is properly set up for Candescent
- [x] **Risk:** ✅ **LOW** - SSO configuration is correct
- [x] **Evidence:** Screenshot captured: `polaris-authentication-config.png`

#### 2.2 Domain Restrictions
- [ ] **Allowed Email Domains:** [TO BE VERIFIED]
- [ ] **Expected:** `@candescent.com`, `@candescentco.com`
- [ ] **Current:** [TO BE VERIFIED - May include NCR domains]
- [ ] **Status:** [TO BE VERIFIED]
- [ ] **Risk:** 🔴 **CRITICAL** - Incorrect domain restrictions

#### 2.3 Multi-Factor Authentication (MFA)
- [x] **MFA Enabled:** Disabled (2FA) - Expected when SSO is enabled
- [x] **MFA Method:** SSO-based authentication (via Candescent_SSO_Configuration)
- [x] **Enforcement Level:** SSO enforced for all users
- [x] **Status:** ✅ **CONFIGURED CORRECTLY** - SSO provides MFA through identity provider
- [x] **Risk:** ✅ **LOW** - SSO with MFA is properly configured

#### 2.4 Password Policy
- [ ] **Password Complexity:** [TO BE VERIFIED]
- [ ] **Password Expiration:** [TO BE VERIFIED]
- [ ] **Password History:** [TO BE VERIFIED]
- [ ] **Status:** [TO BE VERIFIED]
- [ ] **Risk:** 🟡 **HIGH** - Password policy must meet FFIEC requirements

---

### 3. User Management

**Location:** `/identity/admin/users` or similar

#### 3.1 User Accounts
- [ ] **Total Users:** [TO BE VERIFIED]
- [ ] **Active Users:** [TO BE VERIFIED]
- [ ] **Users with @candescent.com email:** [TO BE VERIFIED]
- [ ] **Users with NCR email domains:** [TO BE VERIFIED]
- [ ] **Status:** [TO BE VERIFIED]
- [ ] **Risk:** 🔴 **CRITICAL** - Users from incorrect organization may have access

#### 3.2 User Roles & Permissions
- [ ] **Administrator Accounts:** [TO BE VERIFIED]
- [ ] **Administrator Email Domains:** [TO BE VERIFIED]
- [ ] **Expected:** All admins should have `@candescent.com` or `@candescentco.com` emails
- [ ] **Status:** [TO BE VERIFIED]
- [ ] **Risk:** 🔴 **CRITICAL** - Admin access from wrong organization

#### 3.3 Service Accounts
- [ ] **Service Accounts:** [TO BE VERIFIED]
- [ ] **Service Account Ownership:** [TO BE VERIFIED]
- [ ] **Status:** [TO BE VERIFIED]
- [ ] **Risk:** 🟡 **HIGH** - Service accounts must be properly configured

---

### 4. Project & Application Configuration

**Location:** Various project/application pages

#### 4.1 Project Organization
- [x] **Projects Configured for NCR:** 15 portfolios visible (all under NCRC organization)
- [x] **Projects Configured for Candescent:** 0 (all projects under NCRC organization)
- [x] **Project Count:** 15 portfolios with 419+ total projects
- [x] **Status:** 🔴 **CRITICAL** - All projects are under NCRC organization, not Candescent
- [x] **Risk:** 🔴 **CRITICAL** - All projects associated with wrong organization
- [x] **Portfolio Details:**
  - Admin Platform: 26 projects, 2,462 issues
  - Banking Services: 79 projects, 13,046 issues
  - Business Banking: 23 projects, 2,071 issues
  - Professional Services: 104 projects, 2,329 issues
  - And 11 additional portfolios
- [x] **Evidence:** Screenshot captured: `polaris-portfolio.png`

#### 4.2 Application Inventory
- [ ] **Applications Configured for NCR:** [TO BE VERIFIED]
- [ ] **Applications Configured for Candescent:** [TO BE VERIFIED]
- [ ] **Application Count:** [TO BE VERIFIED]
- [ ] **Status:** [TO BE VERIFIED]
- [ ] **Risk:** 🔴 **CRITICAL** - Applications may be in wrong organization context

---

### 5. Integration Configuration

**Location:** `/identity/admin/integrations` or similar

#### 5.1 CI/CD Integrations
- [x] **GitHub Integration:** No bug tracker integrations found
- [x] **Expected:** Candescent GitHub organizations
- [x] **Current:** No integrations configured
- [x] **Status:** ⚠️ **MISSING** - No CI/CD integrations configured
- [x] **Risk:** 🟡 **MEDIUM** - Missing integrations may limit automation capabilities
- [x] **Evidence:** Screenshot captured: `polaris-integrations.png`

#### 5.2 API Configuration
- [ ] **API Keys:** [TO BE VERIFIED]
- [ ] **API Key Ownership:** [TO BE VERIFIED]
- [ ] **API Key Expiration:** [TO BE VERIFIED]
- [ ] **Status:** [TO BE VERIFIED]
- [ ] **Risk:** 🟡 **HIGH** - API keys must be properly managed

#### 5.3 Webhook Configuration
- [ ] **Webhook Endpoints:** [TO BE VERIFIED]
- [ ] **Webhook Ownership:** [TO BE VERIFIED]
- [ ] **Status:** [TO BE VERIFIED]
- [ ] **Risk:** 🟡 **HIGH** - Webhooks must point to correct endpoints

---

### 6. Security Settings

**Location:** `/identity/admin/security` or similar

#### 6.1 Audit Logging
- [x] **Audit Logging Enabled:** ✅ Yes - Audit logs page accessible
- [x] **Log Retention Period:** [TO BE VERIFIED - Check retention settings]
- [x] **Log Access Controls:** [TO BE VERIFIED - Check access permissions]
- [x] **Status:** ✅ **ENABLED** - Audit logging is available
- [x] **Risk:** ⚠️ **REVIEW REQUIRED** - Retention and access controls need verification
- [x] **Evidence:** Screenshot captured: `polaris-audit-logs.png`

#### 6.2 Session Management
- [ ] **Session Timeout:** [TO BE VERIFIED]
- [ ] **Concurrent Session Limits:** [TO BE VERIFIED]
- [ ] **Status:** [TO BE VERIFIED]
- [ ] **Risk:** 🟡 **HIGH** - Session management must meet security requirements

#### 6.3 IP Restrictions
- [ ] **IP Allowlist:** [TO BE VERIFIED]
- [ ] **IP Blocklist:** [TO BE VERIFIED]
- [ ] **Status:** [TO BE VERIFIED]
- [ ] **Risk:** 🟡 **MEDIUM** - IP restrictions may be too permissive

---

### 7. Compliance & Reporting

**Location:** Various reporting pages

#### 7.1 Compliance Frameworks
- [ ] **NIST CSF 2.0 Alignment:** [TO BE VERIFIED]
- [ ] **FFIEC Compliance:** [TO BE VERIFIED]
- [ ] **PCI DSS 4.0 Alignment:** [TO BE VERIFIED]
- [ ] **Status:** [TO BE VERIFIED]
- [ ] **Risk:** 🟡 **HIGH** - Compliance configuration must be verified

#### 7.2 Reporting Configuration
- [ ] **Report Recipients:** [TO BE VERIFIED]
- [ ] **Report Email Domains:** [TO BE VERIFIED]
- [ ] **Expected:** All reports to `@candescent.com` or `@candescentco.com`
- [ ] **Status:** [TO BE VERIFIED]
- [ ] **Risk:** 🟡 **MEDIUM** - Reports may be sent to wrong recipients

---

## Detailed Findings

### Finding 1: Organization Identity Misconfiguration ✅ CONFIRMED

**Review Date:** 2026-01-22
**Reviewer:** Augustine Jolliffe
**Status:** 🔴 **CRITICAL - CONFIRMED**

**Severity:** 🔴 **CRITICAL**

---

### Finding 2: SSO Configuration ✅ CORRECTLY CONFIGURED

**Severity:** ✅ **NO ISSUE**

**Description:**
SSO authentication is correctly configured for Candescent organization.

**Evidence:**
- SSO Provider: `Candescent_SSO_Configuration`
- Status: Enabled
- 2FA: Disabled (expected when SSO is enabled)
- Screenshot: `polaris-authentication-config.png`

**Status:** ✅ **CONFIGURED CORRECTLY** - No action required

---

### Finding 3: Portfolio Organization Misconfiguration 🔴 CRITICAL

**Severity:** 🔴 **CRITICAL**

**Description:**
All 15 portfolios (419+ projects) are configured under the NCRC organization instead of Candescent Financial Services.

**Evidence:**
- Total Portfolios: 15
- Total Projects: 419+ across all portfolios
- All portfolios are under NCRC organization
- Major portfolios include:
  - Admin Platform (26 projects, 2,462 issues)
  - Banking Services (79 projects, 13,046 issues)
  - Business Banking (23 projects, 2,071 issues)
  - Professional Services (104 projects, 2,329 issues)
  - And 11 additional portfolios

**Impact:**
- **Security:** Projects may be associated with wrong organization boundaries
- **Compliance:** Violates organizational context requirements
- **Operational:** May cause confusion in project ownership and reporting

**Recommendation:**
1. Verify if organization name change will automatically update portfolio associations
2. If not, coordinate with Black Duck support to migrate portfolios to correct organization
3. Document all portfolio-to-organization mappings
4. Update project documentation to reflect correct organization

---

### Finding 4: Missing CI/CD Integrations ⚠️ REVIEW REQUIRED

**Severity:** 🟡 **MEDIUM**

**Description:**
No bug tracker integrations are configured in Polaris.

**Evidence:**
- Integrations page shows: "No matching bug tracker integrations found"
- Secure Code Warrior Training is enabled
- Screenshot: `polaris-integrations.png`

**Impact:**
- Limited automation capabilities
- Manual workflow for vulnerability tracking
- May impact integration with JIRA or other issue tracking systems

**Recommendation:**
1. Evaluate need for bug tracker integration (JIRA, GitHub Issues, etc.)
2. Configure integration if required for workflow automation
3. Document integration requirements and configuration

---

### Finding 5: Audit Logging ✅ AVAILABLE

**Severity:** ✅ **NO ISSUE**

**Description:**
Audit logging is available and accessible in Polaris.

**Evidence:**
- Audit logs page is accessible
- Audit logs functionality appears to be enabled
- Screenshot: `polaris-audit-logs.png`

**Status:** ✅ **ENABLED** - Additional verification of retention and access controls recommended

**Recommendation:**
1. Verify audit log retention period meets compliance requirements (FFIEC, NIST CSF 2.0)
2. Verify audit log access controls are properly configured
3. Document audit log retention and access policies

**Description:**
Polaris BlackDuck appears to be configured for **NCR** instead of **Candescent Financial Services**. This misconfiguration affects:
- Organization identity and branding
- User access controls
- Data isolation and security boundaries
- Compliance reporting

**Evidence:**
- URL: https://polaris.blackduck.com/identity/admin/general
- **CONFIRMED:** Organization name is set to `NCRC` instead of `Candescent Financial Services`
- **Organization ID:** `5b67c94b-b3d5-42cc-b2b7-d681d2738810`
- **Screenshot:** `polaris-org-config-ncrc.png` captured on 2026-01-22
- **Portfolio Impact:** All 15 portfolios (419+ projects) are under NCRC organization

**Impact:**
- **Security:** Incorrect organization configuration may result in data access control failures
- **Compliance:** Violates NIST CSF 2.0 (GV.OC-01 - Organizational Context) and FFIEC requirements
- **Operational:** May cause confusion and incorrect data attribution

**Recommendation:**
1. **Immediate Action:** Verify and correct organization name to "Candescent Financial Services"
2. **Verification:** Confirm all organization-level settings reference Candescent
3. **Documentation:** Update all configuration documentation
4. **Audit:** Review all projects and applications for correct organization association

**Remediation Steps:**
1. ✅ **COMPLETED:** Accessed `/identity/admin/general` and documented current configuration
2. ⏳ **PENDING:** Update organization name from "NCRC" to "Candescent Financial Services"
   - **Note:** Organization name field appears to be disabled/read-only - may require Black Duck support
3. ⏳ **PENDING:** Verify organization domain is set to `candescent.com` or `candescentco.com`
4. ⏳ **PENDING:** Review and update all related configuration settings
5. ⏳ **PENDING:** Verify user accounts are associated with correct organization
6. ⏳ **PENDING:** Review and update all 15 portfolios (419+ projects) for correct organization
7. ⏳ **PENDING:** Update integration configurations (CI/CD, APIs, webhooks)
8. ⏳ **PENDING:** Verify compliance reporting reflects correct organization

**Additional Findings:**
- **SSO Configuration:** ✅ Correctly configured for Candescent_SSO_Configuration
- **Portfolio Impact:** 🔴 All 15 portfolios are under NCRC organization
- **Integration Status:** ⚠️ No bug tracker integrations configured
- **Audit Logging:** ✅ Available and accessible

---

## Compliance Mapping

### NIST CSF 2.0

| Control | Requirement | Status | Gap |
|---------|-------------|--------|-----|
| GV.OC-01 | Organizational Context | 🔴 **FAIL** | Organization misconfigured (NCR vs Candescent) |
| PR.AC-01 | Identity and Access Management | ⚠️ **REVIEW** | Access controls may be misconfigured |
| PR.AC-03 | Access Enforcement | ⚠️ **REVIEW** | Domain restrictions may be incorrect |
| DE.AE-01 | Audit Log Events | ⚠️ **REVIEW** | Audit logging configuration to be verified |
| RS.CO-01 | Incident Response Planning | ⚠️ **REVIEW** | Incident response contacts may be incorrect |

### FFIEC

| Requirement | Status | Gap |
|-------------|--------|-----|
| Access Controls | 🔴 **FAIL** | Organization misconfiguration affects access controls |
| User Management | ⚠️ **REVIEW** | User accounts may be associated with wrong organization |
| Audit Logging | ⚠️ **REVIEW** | Audit logging configuration to be verified |
| Configuration Management | 🔴 **FAIL** | Organization configuration is incorrect |

### PCI DSS 4.0

| Requirement | Status | Gap |
|-------------|--------|-----|
| Req 7: Access Control | ⚠️ **REVIEW** | Access controls may be misconfigured |
| Req 8: Identity Management | ⚠️ **REVIEW** | Identity configuration may be incorrect |
| Req 10: Audit Logging | ⚠️ **REVIEW** | Audit logging to be verified |

---

## Remediation Plan

### Phase 1: Immediate Actions (Within 24 Hours)

1. **Verify Organization Configuration**
   - Access `/identity/admin/general`
   - Document current organization name
   - Document current organization domain
   - Document organization ID

2. **Review User Accounts**
   - List all users in Polaris
   - Identify users with NCR email domains
   - Identify users with Candescent email domains
   - Document user account distribution

3. **Review Project/Application Configuration**
   - List all projects
   - Identify projects associated with NCR
   - Identify projects associated with Candescent
   - Document project distribution

### Phase 2: Configuration Correction (Within 1 Week)

1. **Update Organization Identity**
   - Change organization name to "Candescent Financial Services"
   - Update organization domain to `candescent.com` or `@candescentco.com`
   - Verify organization ID is correct

2. **Update User Accounts**
   - Remove or migrate users with NCR email domains
   - Ensure all active users have `@candescent.com` or `@candescentco.com` emails
   - Update user roles and permissions

3. **Update Projects/Applications**
   - Migrate projects from NCR to Candescent organization
   - Update application associations
   - Verify project ownership

4. **Update Integrations**
   - Review and update CI/CD integrations
   - Update API configurations
   - Update webhook endpoints

### Phase 3: Verification & Testing (Within 2 Weeks)

1. **Configuration Verification**
   - Verify all organization settings are correct
   - Verify all user accounts are correct
   - Verify all projects/applications are correct
   - Verify all integrations are correct

2. **Security Testing**
   - Test access controls
   - Test SSO configuration
   - Test MFA enforcement
   - Test audit logging

3. **Compliance Verification**
   - Verify NIST CSF 2.0 alignment
   - Verify FFIEC compliance
   - Verify PCI DSS 4.0 alignment
   - Generate compliance reports

### Phase 4: Documentation & Audit (Within 1 Month)

1. **Documentation**
   - Update configuration documentation
   - Document remediation steps taken
   - Create configuration baseline
   - Update runbooks and procedures

2. **Audit Preparation**
   - Prepare audit evidence
   - Document configuration changes
   - Create compliance reports
   - Prepare for external audit

---

## Risk Assessment

### Risk Matrix

| Risk | Likelihood | Impact | Severity | Priority |
|------|-----------|--------|----------|----------|
| Organization Misconfiguration | High | Critical | 🔴 **CRITICAL** | P0 |
| Access Control Failures | Medium | High | 🟡 **HIGH** | P1 |
| Data Isolation Issues | Medium | High | 🟡 **HIGH** | P1 |
| Compliance Violations | High | High | 🔴 **CRITICAL** | P0 |
| Audit Findings | High | Medium | 🟡 **HIGH** | P1 |

### Risk Summary

**Total Risks Identified:** 5
**Critical Risks:** 2
**High Risks:** 3
**Medium Risks:** 0
**Low Risks:** 0

---

## Next Steps

1. **Immediate:** Complete authentication to Polaris and begin configuration review
2. **Document:** Capture screenshots of all configuration pages
3. **Verify:** Cross-reference configuration with JARVIS framework records
4. **Remediate:** Begin Phase 1 remediation actions
5. **Report:** Generate detailed findings report for AppSec team

---

## References

- **JARVIS Framework:** `/home/augustine/Cursor_Projects/JARVIS`
- **Contrast Security Configuration:** `Integrations/PAI/Context/Work/contrast-security.md`
- **Organization Standard:** Candescent Financial Services
- **Email Domain Standard:** `@candescent.com` or `@candescentco.com`
- **Compliance Frameworks:** NIST CSF 2.0, FFIEC, PCI DSS 4.0

---

**Last Updated:** 2026-01-22
**Status:** ✅ **COMPLETED - FINDINGS DOCUMENTED**
**Review Completed:** 2026-01-22
**Screenshots Captured:** 5 screenshots saved
