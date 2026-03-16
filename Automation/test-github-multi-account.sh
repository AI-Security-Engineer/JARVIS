#!/bin/bash
# Test GitHub Multi-Account Configuration
# Verifies that work and personal GitHub accounts are configured correctly
# Tests git credential helper and account switching

set -e

JARVIS_ROOT="${JARVIS_ROOT:-$(cd "$(dirname "$0")/.." && pwd -P)}"
PROJECTS_DIR="$JARVIS_ROOT/Projects"

echo "JARVIS GitHub Multi-Account Configuration Test"
echo "=============================================="
echo ""

# Test 1: Check GitHub CLI installation
echo "Test 1: GitHub CLI Installation"
if command -v gh &> /dev/null; then
  GH_VERSION=$(gh --version | head -1)
  echo "✅ GitHub CLI installed: $GH_VERSION"
else
  echo "❌ GitHub CLI not found. Install from: https://cli.github.com/"
  exit 1
fi

# Test 2: Check work account authentication
echo ""
echo "Test 2: Work Account Authentication"
if gh auth status --hostname github-work &> /dev/null; then
  WORK_USER=$(gh api user --hostname github-work --jq .login 2>/dev/null || echo "unknown")
  echo "✅ Work account authenticated: $WORK_USER"
else
  echo "❌ Work account not authenticated"
  echo "   Run: python3 $JARVIS_ROOT/Automation/github-oauth-playwright.py work"
fi

# Test 3: Check personal account authentication
echo ""
echo "Test 3: Personal Account Authentication"
if gh auth status --hostname github-personal &> /dev/null; then
  PERSONAL_USER=$(gh api user --hostname github-personal --jq .login 2>/dev/null || echo "unknown")
  echo "✅ Personal account authenticated: $PERSONAL_USER"
else
  echo "❌ Personal account not authenticated"
  echo "   Run: python3 $JARVIS_ROOT/Automation/github-oauth-playwright.py personal"
fi

# Test 4: Check git credential helper
echo ""
echo "Test 4: Git Credential Helper"
if [ -f "$JARVIS_ROOT/Automation/git-credential-helper.sh" ]; then
  if [ -x "$JARVIS_ROOT/Automation/git-credential-helper.sh" ]; then
    echo "✅ Git credential helper exists and is executable"
  else
    echo "⚠️  Git credential helper exists but is not executable"
    echo "   Run: chmod +x $JARVIS_ROOT/Automation/git-credential-helper.sh"
  fi
else
  echo "❌ Git credential helper not found"
fi

# Test 5: Check project classifications
echo ""
echo "Test 5: Project Classifications"
WORK_PROJECTS=0
PERSONAL_PROJECTS=0
UNCLASSIFIED=0

if [ -d "$PROJECTS_DIR" ]; then
  for PROJECT_DIR in "$PROJECTS_DIR"/*; do
    if [ -d "$PROJECT_DIR" ]; then
      CLASSIFICATION_FILE="$PROJECT_DIR/project-classification.yaml"
      if [ -f "$CLASSIFICATION_FILE" ]; then
        CLASSIFICATION=$(grep "type:" "$CLASSIFICATION_FILE" | head -1 | awk '{print $2}' | tr -d '"' | tr -d "'")
        if [ "$CLASSIFICATION" = "work" ]; then
          WORK_PROJECTS=$((WORK_PROJECTS + 1))
        elif [ "$CLASSIFICATION" = "personal" ]; then
          PERSONAL_PROJECTS=$((PERSONAL_PROJECTS + 1))
        fi
      else
        UNCLASSIFIED=$((UNCLASSIFIED + 1))
      fi
    fi
  done

  echo "   Work projects: $WORK_PROJECTS"
  echo "   Personal projects: $PERSONAL_PROJECTS"
  echo "   Unclassified projects: $UNCLASSIFIED"

  if [ $UNCLASSIFIED -gt 0 ]; then
    echo "   ⚠️  Run: python3 $JARVIS_ROOT/Automation/classify-existing-projects.py"
  fi
else
  echo "❌ Projects directory not found: $PROJECTS_DIR"
fi

# Test 6: Test git credential helper with sample project
echo ""
echo "Test 6: Git Credential Helper Test"
if [ -d "$PROJECTS_DIR" ]; then
  TEST_PROJECT=""
  for PROJECT_DIR in "$PROJECTS_DIR"/*; do
    if [ -d "$PROJECT_DIR" ] && [ -f "$PROJECT_DIR/project-classification.yaml" ]; then
      TEST_PROJECT="$PROJECT_DIR"
      break
    fi
  done

  if [ -n "$TEST_PROJECT" ]; then
    CLASSIFICATION=$(grep "type:" "$TEST_PROJECT/project-classification.yaml" | head -1 | awk '{print $2}' | tr -d '"' | tr -d "'")
    PROJECT_NAME=$(basename "$TEST_PROJECT")
    echo "   Testing with project: $PROJECT_NAME (type: $CLASSIFICATION)"

    # Test credential helper (dry run)
    cd "$TEST_PROJECT" 2>/dev/null || echo "   ⚠️  Cannot cd to project directory"

    if [ "$CLASSIFICATION" = "work" ]; then
      EXPECTED_HOST="github-work"
    else
      EXPECTED_HOST="github-personal"
    fi

    if gh auth status --hostname "$EXPECTED_HOST" &> /dev/null; then
      echo "   ✅ Correct GitHub account is authenticated for this project type"
    else
      echo "   ❌ GitHub account not authenticated for this project type"
    fi
  else
    echo "   ⚠️  No classified projects found for testing"
  fi
fi

# Summary
echo ""
echo "=============================================="
echo "Test Summary"
echo "=============================================="
echo ""

ALL_TESTS_PASS=true

if ! command -v gh &> /dev/null; then
  echo "❌ GitHub CLI not installed"
  ALL_TESTS_PASS=false
fi

if ! gh auth status --hostname github-work &> /dev/null; then
  echo "❌ Work account not authenticated"
  ALL_TESTS_PASS=false
fi

if ! gh auth status --hostname github-personal &> /dev/null; then
  echo "❌ Personal account not authenticated"
  ALL_TESTS_PASS=false
fi

if [ ! -f "$JARVIS_ROOT/Automation/git-credential-helper.sh" ]; then
  echo "❌ Git credential helper not found"
  ALL_TESTS_PASS=false
fi

if [ $UNCLASSIFIED -gt 0 ]; then
  echo "⚠️  Some projects are unclassified"
fi

if [ "$ALL_TESTS_PASS" = true ] && [ $UNCLASSIFIED -eq 0 ]; then
  echo "✅ All tests passed! GitHub multi-account configuration is working correctly."
  exit 0
else
  echo "⚠️  Some tests failed or warnings present. Review output above."
  exit 1
fi
