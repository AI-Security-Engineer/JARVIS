# Polaris BlackDuck Security Configuration Review - Executive Summary

**Date:** 2026-01-22
**Reviewer:** Augustine Jolliffe
**Organization:** Candescent Financial Services
**Review URL:** https://polaris.blackduck.com/identity/admin/general

---

## 🔴 CRITICAL FINDING CONFIRMED

**Polaris BlackDuck is configured for NCRC instead of Candescent Financial Services.**

---

## Key Findings

### ✅ Confirmed Issues

1. **Organization Name: NCRC** 🔴 **CRITICAL**
   - **Current:** `NCRC`
   - **Expected:** `Candescent Financial Services`
   - **Organization ID:** `5b67c94b-b3d5-42cc-b2b7-d681d2738810`
   - **Impact:** All system data is associated with wrong organization

2. **All Portfolios Under NCRC Organization** 🔴 **CRITICAL**
   - **Total Portfolios:** 15
   - **Total Projects:** 419+
   - **Impact:** All projects are associated with wrong organization
   - **Major Portfolios:**
     - Admin Platform: 26 projects, 2,462 issues
     - Banking Services: 79 projects, 13,046 issues
     - Business Banking: 23 projects, 2,071 issues
     - Professional Services: 104 projects, 2,329 issues

### ✅ Correctly Configured

1. **SSO Configuration** ✅
   - **Provider:** `Candescent_SSO_Configuration`
   - **Status:** Enabled
   - **Configuration:** Correctly set up for Candescent

2. **Audit Logging** ✅
   - **Status:** Enabled and accessible
   - **Note:** Retention and access controls need verification

### ⚠️ Review Required

1. **CI/CD Integrations** ⚠️
   - **Status:** No bug tracker integrations configured
   - **Impact:** Limited automation capabilities
   - **Action:** Evaluate need for JIRA/GitHub integration

---

## Compliance Impact

### NIST CSF 2.0
- **GV.OC-01 (Organizational Context):** 🔴 **FAIL** - Organization misconfigured
- **PR.AC-01 (Identity Management):** ⚠️ **REVIEW** - SSO correct, but org context wrong

### FFIEC
- **Access Controls:** 🔴 **FAIL** - Organization misconfiguration affects access controls
- **Configuration Management:** 🔴 **FAIL** - Organization configuration is incorrect

### PCI DSS 4.0
- **Req 7 (Access Control):** ⚠️ **REVIEW** - Access controls may be misconfigured
- **Req 8 (Identity Management):** ⚠️ **REVIEW** - Identity configuration needs verification

---

## Immediate Actions Required

### Priority 0 (Critical - Within 24 Hours)

1. **Contact Black Duck Support**
   - Request organization name change from "NCRC" to "Candescent Financial Services"
   - Verify if organization name field is editable or requires support intervention
   - Document organization ID and verify it's correct

2. **Verify Portfolio Impact**
   - Confirm if organization name change will automatically update portfolio associations
   - If not, coordinate migration of all 15 portfolios to correct organization
   - Document all portfolio-to-organization mappings

### Priority 1 (High - Within 1 Week)

1. **User Account Review**
   - Review all user accounts for correct organization association
   - Verify all users have `@candescent.com` or `@candescentco.com` emails
   - Remove or migrate users with NCR email domains

2. **Audit Log Verification**
   - Verify audit log retention period meets compliance requirements
   - Verify audit log access controls are properly configured
   - Document audit log retention and access policies

### Priority 2 (Medium - Within 2 Weeks)

1. **Integration Configuration**
   - Evaluate need for bug tracker integration (JIRA, GitHub Issues)
   - Configure integration if required for workflow automation
   - Document integration requirements and configuration

---

## Risk Assessment

| Risk | Likelihood | Impact | Severity | Priority |
|------|-----------|--------|----------|----------|
| Organization Misconfiguration | High | Critical | 🔴 **CRITICAL** | P0 |
| Portfolio Association Issues | High | Critical | 🔴 **CRITICAL** | P0 |
| Compliance Violations | High | High | 🔴 **CRITICAL** | P0 |
| Access Control Failures | Medium | High | 🟡 **HIGH** | P1 |
| Missing Integrations | Medium | Medium | 🟡 **MEDIUM** | P2 |

**Total Risks:** 5
**Critical Risks:** 3
**High Risks:** 1
**Medium Risks:** 1

---

## Screenshots Captured

1. `polaris-org-config-ncrc.png` - Organization configuration showing NCRC
2. `polaris-authentication-config.png` - SSO configuration (correctly configured)
3. `polaris-integrations.png` - Integrations page (no bug tracker integrations)
4. `polaris-audit-logs.png` - Audit logs page (enabled)
5. `polaris-portfolio.png` - Portfolio view showing all projects under NCRC

---

## Next Steps

1. **Immediate:** Contact Black Duck support to change organization name
2. **Document:** Update configuration documentation with findings
3. **Remediate:** Execute Priority 0 actions within 24 hours
4. **Verify:** Complete Priority 1 verification tasks within 1 week
5. **Report:** Generate detailed findings report for AppSec team

---

## Full Report

For complete details, see: `Documentation/Polaris-Security-Configuration-Review.md`

---

**Status:** ✅ **REVIEW COMPLETED**
**Next Review:** After remediation actions completed
