# GitHub UI Verification (Playwright)

**Status:** ⚠️ NOT ATTEMPTED (repository not accessible)

---

## Purpose

If GitHub CLI/API cannot verify security settings, Playwright can be used to:
1. Navigate to repository Settings → Security & analysis
2. Extract security settings from UI
3. Capture screenshots as evidence
4. Document findings

---

## When to Use

**Use Playwright when:**
- GitHub CLI/API cannot access repository
- Repository exists but API permissions are insufficient
- UI verification is required for audit purposes

**Prefer CLI/API when:**
- Repository is accessible via GitHub CLI
- API provides sufficient information
- Repeatable, automated verification is preferred

---

## Verification Steps (When Repository Accessible)

### 1. Navigate to Security Settings

**URL Pattern:**
```
https://github.com/<owner>/<repo>/settings/security_analysis
```

**Steps:**
1. Navigate to repository
2. Click "Settings" tab
3. Click "Security & analysis" in left sidebar

### 2. Extract Settings

**Settings to Verify:**
- Secret scanning: Enabled/Disabled
- Push protection: Enabled/Disabled
- Dependabot alerts: Enabled/Disabled
- Code scanning: Enabled/Disabled

### 3. Capture Evidence

**Screenshots:**
- Full security settings page
- Each enabled/disabled toggle
- Branch protection settings (if applicable)

**Save to:** `runtime/evidence/github-ui/`

---

## Current Status

**Not Attempted:** Repository not accessible, so UI verification cannot be performed.

**When Repository is Created:**
1. Use Playwright to navigate to security settings
2. Extract and document settings
3. Capture screenshots
4. Update `github-security-settings.md` with findings

---

**Status:** ⚠️ DEFERRED (requires repository access)
