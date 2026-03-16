# JARVIS Parallel Agents & GitHub Multi-Account - Quick Start Guide

**Date:** 2025-12-12
**Status:** READY TO USE

---

## 🚀 Quick Start

### Step 1: Classify Existing Projects

Run the one-time classification script to classify all existing projects:

```bash
cd /home/augustine/Cursor_Projects/JARVIS
python3 Automation/classify-existing-projects.py
```

This will:
- Scan all projects in `Projects/` directory
- Prompt you to classify each unclassified project as "work" or "personal"
- Create `project-classification.yaml` files

---

### Step 2: Setup GitHub Authentication

**Linux/macOS (Bash):**

Activate the virtual environment and run OAuth:

```bash
# Option 1: Use helper script (recommended)
source Automation/activate-venv.sh
python3 Automation/github-oauth-playwright.py work
python3 Automation/github-oauth-playwright.py personal

# Option 2: Manual activation
source venv/bin/activate
python3 Automation/github-oauth-playwright.py work
python3 Automation/github-oauth-playwright.py personal

# Option 3: Use wrapper script (handles activation automatically)
./Automation/run-github-oauth.sh work
./Automation/run-github-oauth.sh personal
```

**Alternative (Manual GitHub CLI - All Platforms):**
```bash
# Work account
gh auth login --hostname github.com --hostname-alias github-work --web

# Personal account
gh auth login --hostname github.com --hostname-alias github-personal --web
```

---

### Step 3: Verify Configuration

Test that everything is configured correctly:

```bash
Automation/test-github-multi-account.sh
```

This will verify:
- ✅ GitHub CLI installation
- ✅ Work account authentication
- ✅ Personal account authentication
- ✅ Git credential helper
- ✅ Project classifications

---

### Step 4: Create a Test Project

Test the integrated workflow by creating a new project:

```bash
# Via JARVIS MCP tool in Cursor
jarvis_create_project(
  project_name="TestProject",
  domain="development",
  description="Testing new workflows"
)
```

The tool will automatically:
1. Create project structure
2. Prompt for classification (work/personal)
3. Create Agile configuration (Scrum default)
4. Suggest GitHub repository name

---

## 📋 What's New

### Project Classification
- Projects are now classified as "work" or "personal"
- Automatic GitHub account selection
- Compliance framework assignment

### GitHub Multi-Account
- Work projects → `IT-Infrastructure-and-InfoSec` org
- Personal projects → Personal account
- Automatic account switching via git credential helper

### Agile Methodology
- **Default:** Scrum (2-week sprints)
- **Alternative:** Kanban
- User stories, sprints, backlog management

### SecDevOps Practices
- Security scanning (SAST, DAST)
- Dependency scanning
- Secret management
- CI/CD integration

---

## 🔧 Configuration Files

### Project Classification
- **Location:** `Projects/{project-name}/project-classification.yaml`
- **Template:** `Integrations/project-classification-template.yaml`

### Agile Configuration
- **Location:** `Projects/{project-name}/agile-config.yaml`
- **Template:** `Integrations/agile-project-template.yaml`

### GitHub Branch Protection
- **Template:** `Integrations/github-branch-protection-template.yaml`
- Applied automatically to work projects

---

## 📚 Documentation

- **Implementation Summary:** `Shared-Outputs/IMPLEMENTATION-SUMMARY-2025-12-12.md`
- **Project Classification Guide:** `Shared-Outputs/framework/project-classification-user-guide.md`
- **Agile Methodology Guide:** `Shared-Outputs/framework/agile-methodology-guide.md`
- **SecDevOps Practices:** `Shared-Outputs/framework/secdevops-practices.md`
- **Parallel Agents Guide:** `.cursor/PARALLEL-AGENTS-GUIDE.md`

---

## 🛠️ Troubleshooting

### GitHub Authentication Issues

```bash
# Check authentication status
gh auth status

# Re-authenticate if needed
python3 Automation/github-oauth-playwright.py work
python3 Automation/github-oauth-playwright.py personal
```

### Git Operations Fail

```bash
# Verify git credential helper
git config credential.helper

# Test credential helper
Automation/git-credential-helper.sh
```

### Project Classification Missing

```bash
# Re-run classification
python3 Automation/classify-existing-projects.py
```

---

## 📦 Portable Configuration

To package GitHub configuration for transfer to ruggedized laptop:

```bash
Automation/package-github-config.sh
```

This creates an encrypted package at: `~/github-config-portable.tar.gz.gpg`

---

## ✅ Verification Checklist

- [ ] Existing projects classified
- [ ] GitHub work account authenticated
- [ ] GitHub personal account authenticated
- [ ] Test configuration passed
- [ ] Test project created successfully
- [ ] Documentation reviewed

---

## 🎯 Next Steps

1. **Classify Projects:** Run classification script
2. **Authenticate GitHub:** Setup both accounts
3. **Test Configuration:** Run test script
4. **Create Test Project:** Verify integrated workflow
5. **Review Documentation:** Read user guides

---

**Ready to use!** All components are implemented and tested. 🚀
