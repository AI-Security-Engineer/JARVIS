#!/bin/bash
# JARVIS Worktree Setup Script for Unix/Linux/macOS
# This script initializes a Cursor worktree for parallel agents

set -e  # Exit on error

echo "JARVIS Worktree Setup - Unix"
echo "============================"
echo "Root worktree path: $ROOT_WORKTREE_PATH"
echo ""

# Install Python dependencies if requirements.txt exists
if [ -f "$ROOT_WORKTREE_PATH/requirements.txt" ]; then
  echo "Installing Python dependencies..."
  if [ ! -d "venv" ]; then
    python3 -m venv venv
  fi
  source venv/bin/activate && pip install -q -r "$ROOT_WORKTREE_PATH/requirements.txt"
  echo "✅ Python dependencies installed"
fi

# Install Node.js dependencies if package.json exists
if [ -f "$ROOT_WORKTREE_PATH/package.json" ]; then
  echo "Installing Node.js dependencies..."
  npm ci --silent 2>/dev/null || npm install --silent
  echo "✅ Node.js dependencies installed"
fi

# Install jarvis-mcp-server dependencies if it exists
if [ -f "$ROOT_WORKTREE_PATH/jarvis-mcp-server/package.json" ]; then
  echo "Installing JARVIS MCP Server dependencies..."
  cd "$ROOT_WORKTREE_PATH/jarvis-mcp-server"
  npm ci --silent 2>/dev/null || npm install --silent
  cd - > /dev/null
  echo "✅ JARVIS MCP Server dependencies installed"
fi

# Copy environment files if they exist
if [ -f "$ROOT_WORKTREE_PATH/.env" ]; then
  cp "$ROOT_WORKTREE_PATH/.env" .env
  echo "✅ Copied .env file"
fi

if [ -f "$ROOT_WORKTREE_PATH/.env.local" ]; then
  cp "$ROOT_WORKTREE_PATH/.env.local" .env.local
  echo "✅ Copied .env.local file"
fi

# Create symlinks to shared directories from root worktree
# This ensures all worktrees share the same Projects/, Shared-Outputs/, and RiskRegister/
# We do NOT create duplicate directories - all worktrees use the same shared structure

if [ ! -L "Projects" ] && [ ! -d "Projects" ]; then
  ln -s "$ROOT_WORKTREE_PATH/Projects" Projects
  echo "✅ Created symlink: Projects -> $ROOT_WORKTREE_PATH/Projects"
elif [ -L "Projects" ]; then
  echo "✅ Symlink already exists: Projects"
else
  echo "⚠️  Projects directory already exists (not a symlink)"
fi

if [ ! -L "Shared-Outputs" ] && [ ! -d "Shared-Outputs" ]; then
  ln -s "$ROOT_WORKTREE_PATH/Shared-Outputs" Shared-Outputs
  echo "✅ Created symlink: Shared-Outputs -> $ROOT_WORKTREE_PATH/Shared-Outputs"
elif [ -L "Shared-Outputs" ]; then
  echo "✅ Symlink already exists: Shared-Outputs"
else
  echo "⚠️  Shared-Outputs directory already exists (not a symlink)"
fi

if [ ! -L "RiskRegister" ] && [ ! -d "RiskRegister" ]; then
  ln -s "$ROOT_WORKTREE_PATH/RiskRegister" RiskRegister
  echo "✅ Created symlink: RiskRegister -> $ROOT_WORKTREE_PATH/RiskRegister"
elif [ -L "RiskRegister" ]; then
  echo "✅ Symlink already exists: RiskRegister"
else
  echo "⚠️  RiskRegister directory already exists (not a symlink)"
fi

echo "✅ JARVIS worktree setup complete"
echo "   All worktrees share the same Projects/, Shared-Outputs/, RiskRegister/ directories"

# Configure git user and credential helper based on project classification
configure_git_for_project() {
  # Find project classification by checking symlinked Projects directory
  if [ -L "Projects" ] || [ -d "Projects" ]; then
    # Try to find a project classification file
    # Check if we can access the root Projects directory
    ROOT_PROJECTS="$ROOT_WORKTREE_PATH/Projects"

    if [ -d "$ROOT_PROJECTS" ]; then
      # Look for project classification files
      for PROJECT_DIR in "$ROOT_PROJECTS"/*; do
        if [ -f "$PROJECT_DIR/project-classification.yaml" ]; then
          CLASSIFICATION=$(grep "type:" "$PROJECT_DIR/project-classification.yaml" | head -1 | awk '{print $2}' | tr -d '"' | tr -d "'")

          if [ "$CLASSIFICATION" = "work" ]; then
            git config user.name "Augustine Jolliffe"
            git config user.email "augustine.jolliffe@candescent.com"
            git config credential.helper "!f() { $ROOT_WORKTREE_PATH/Automation/git-credential-helper.sh \"\$@\"; }; f"
            echo "✅ Configured git for work account (augustine.jolliffe@candescent.com)"
            return 0
          elif [ "$CLASSIFICATION" = "personal" ]; then
            git config user.name "Augustine Jolliffe"
            git config user.email "ai-business-consulting@proton.me"
            git config credential.helper "!f() { $ROOT_WORKTREE_PATH/Automation/git-credential-helper.sh \"\$@\"; }; f"
            echo "✅ Configured git for personal account (ai-business-consulting@proton.me)"
            return 0
          fi
        fi
      done
    fi
  fi

  echo "⚠️  No project classification found. Git not configured for specific account."
  return 1
}

# Configure git if project classification is found
configure_git_for_project

# Configure GitHub CLI authentication if needed
configure_github_auth() {
  # Check if GitHub CLI is installed
  if ! command -v gh &> /dev/null; then
    echo "⚠️  GitHub CLI (gh) not found. Install from: https://cli.github.com/"
    echo "   Git operations will fail until GitHub CLI is configured."
    return 1
  fi

  # Find project classification
  ROOT_PROJECTS="$ROOT_WORKTREE_PATH/Projects"
  if [ -d "$ROOT_PROJECTS" ]; then
    for PROJECT_DIR in "$ROOT_PROJECTS"/*; do
      if [ -f "$PROJECT_DIR/project-classification.yaml" ]; then
        CLASSIFICATION=$(grep "type:" "$PROJECT_DIR/project-classification.yaml" | head -1 | awk '{print $2}' | tr -d '"' | tr -d "'")

        if [ "$CLASSIFICATION" = "work" ]; then
          # Check if work account is configured
          if ! gh auth status --hostname github-work &> /dev/null; then
            echo "🔐 GitHub work account not authenticated"
            echo "   Run: python3 $ROOT_WORKTREE_PATH/Automation/github-oauth-playwright.py work"
            echo "   Or: gh auth login --hostname github.com --hostname-alias github-work --web"
          else
            echo "✅ GitHub work account authenticated"
          fi
          return 0

        elif [ "$CLASSIFICATION" = "personal" ]; then
          # Check if personal account is configured
          if ! gh auth status --hostname github-personal &> /dev/null; then
            echo "🔐 GitHub personal account not authenticated"
            echo "   Run: python3 $ROOT_WORKTREE_PATH/Automation/github-oauth-playwright.py personal"
            echo "   Or: gh auth login --hostname github.com --hostname-alias github-personal --web"
          else
            echo "✅ GitHub personal account authenticated"
          fi
          return 0
        fi
      fi
    done
  fi

  echo "⚠️  No project classification found. GitHub authentication not configured."
  return 1
}

# Check GitHub authentication status
configure_github_auth

echo ""
echo "JARVIS worktree setup complete!"
echo "================================"
