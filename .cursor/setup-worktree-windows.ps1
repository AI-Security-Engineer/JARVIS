# JARVIS Worktree Setup Script for Windows
# This script initializes a Cursor worktree for parallel agents

$ErrorActionPreference = 'Stop'

Write-Host "JARVIS Worktree Setup - Windows"
Write-Host "================================"
Write-Host "Root worktree path: $env:ROOT_WORKTREE_PATH"
Write-Host ""

# Install Python dependencies if requirements.txt exists
if (Test-Path "$env:ROOT_WORKTREE_PATH\requirements.txt") {
  Write-Host "Installing Python dependencies..."
  if (-not (Test-Path "venv")) {
    python -m venv venv
  }
  & "venv\Scripts\Activate.ps1"
  pip install -q -r "$env:ROOT_WORKTREE_PATH\requirements.txt"
  Write-Host "✅ Python dependencies installed"
}

# Install Node.js dependencies if package.json exists
if (Test-Path "$env:ROOT_WORKTREE_PATH\package.json") {
  Write-Host "Installing Node.js dependencies..."
  npm ci --silent 2>$null
  if ($LASTEXITCODE -ne 0) { npm install --silent }
  Write-Host "✅ Node.js dependencies installed"
}

# Install jarvis-mcp-server dependencies if it exists
if (Test-Path "$env:ROOT_WORKTREE_PATH\jarvis-mcp-server\package.json") {
  Write-Host "Installing JARVIS MCP Server dependencies..."
  Push-Location "$env:ROOT_WORKTREE_PATH\jarvis-mcp-server"
  npm ci --silent 2>$null
  if ($LASTEXITCODE -ne 0) { npm install --silent }
  Pop-Location
  Write-Host "✅ JARVIS MCP Server dependencies installed"
}

# Copy environment files if they exist
if (Test-Path "$env:ROOT_WORKTREE_PATH\.env") {
  Copy-Item "$env:ROOT_WORKTREE_PATH\.env" .env
  Write-Host "✅ Copied .env file"
}

if (Test-Path "$env:ROOT_WORKTREE_PATH\.env.local") {
  Copy-Item "$env:ROOT_WORKTREE_PATH\.env.local" .env.local
  Write-Host "✅ Copied .env.local file"
}

# Create symlinks to shared directories from root worktree
# This ensures all worktrees share the same Projects/, Shared-Outputs/, and RiskRegister/
# We do NOT create duplicate directories - all worktrees use the same shared structure

if (-not (Test-Path "Projects")) {
  New-Item -ItemType SymbolicLink -Path "Projects" -Target "$env:ROOT_WORKTREE_PATH\Projects"
  Write-Host "✅ Created symlink: Projects -> $env:ROOT_WORKTREE_PATH\Projects"
} elseif ((Get-Item "Projects").LinkType -eq "SymbolicLink") {
  Write-Host "✅ Symlink already exists: Projects"
} else {
  Write-Host "⚠️  Projects directory already exists (not a symlink)"
}

if (-not (Test-Path "Shared-Outputs")) {
  New-Item -ItemType SymbolicLink -Path "Shared-Outputs" -Target "$env:ROOT_WORKTREE_PATH\Shared-Outputs"
  Write-Host "✅ Created symlink: Shared-Outputs -> $env:ROOT_WORKTREE_PATH\Shared-Outputs"
} elseif ((Get-Item "Shared-Outputs").LinkType -eq "SymbolicLink") {
  Write-Host "✅ Symlink already exists: Shared-Outputs"
} else {
  Write-Host "⚠️  Shared-Outputs directory already exists (not a symlink)"
}

if (-not (Test-Path "RiskRegister")) {
  New-Item -ItemType SymbolicLink -Path "RiskRegister" -Target "$env:ROOT_WORKTREE_PATH\RiskRegister"
  Write-Host "✅ Created symlink: RiskRegister -> $env:ROOT_WORKTREE_PATH\RiskRegister"
} elseif ((Get-Item "RiskRegister").LinkType -eq "SymbolicLink") {
  Write-Host "✅ Symlink already exists: RiskRegister"
} else {
  Write-Host "⚠️  RiskRegister directory already exists (not a symlink)"
}

Write-Host "✅ JARVIS worktree setup complete"
Write-Host "   All worktrees share the same Projects/, Shared-Outputs/, RiskRegister/ directories"

# Configure git user and credential helper based on project classification
function Configure-GitForProject {
    $rootProjects = "$env:ROOT_WORKTREE_PATH\Projects"

    if (Test-Path $rootProjects) {
        foreach ($projectDir in Get-ChildItem $rootProjects -Directory) {
            $classificationFile = Join-Path $projectDir.FullName "project-classification.yaml"

            if (Test-Path $classificationFile) {
                $content = Get-Content $classificationFile -Raw
                if ($content -match "type:\s*['""]?(\w+)['""]?") {
                    $classification = $matches[1]

                    if ($classification -eq "work") {
                        git config user.name "Augustine Jolliffe"
                        git config user.email "augustine.jolliffe@candescent.com"
                        $helperPath = "$env:ROOT_WORKTREE_PATH\Automation\git-credential-helper.sh"
                        git config credential.helper "!f() { $helperPath `$@; }; f"
                        Write-Host "✅ Configured git for work account (augustine.jolliffe@candescent.com)"
                        return $true
                    }
                    elseif ($classification -eq "personal") {
                        git config user.name "Augustine Jolliffe"
                        git config user.email "ai-business-consulting@proton.me"
                        $helperPath = "$env:ROOT_WORKTREE_PATH\Automation\git-credential-helper.sh"
                        git config credential.helper "!f() { $helperPath `$@; }; f"
                        Write-Host "✅ Configured git for personal account (ai-business-consulting@proton.me)"
                        return $true
                    }
                }
            }
        }
    }

    Write-Host "⚠️  No project classification found. Git not configured for specific account."
    return $false
}

# Configure git if project classification is found
Configure-GitForProject

# Configure GitHub CLI authentication if needed
function Configure-GitHubAuth {
    if (-not (Get-Command gh -ErrorAction SilentlyContinue)) {
        Write-Host "⚠️  GitHub CLI (gh) not found. Install from: https://cli.github.com/"
        Write-Host "   Git operations will fail until GitHub CLI is configured."
        return $false
    }

    $rootProjects = "$env:ROOT_WORKTREE_PATH\Projects"
    if (Test-Path $rootProjects) {
        foreach ($projectDir in Get-ChildItem $rootProjects -Directory) {
            $classificationFile = Join-Path $projectDir.FullName "project-classification.yaml"

            if (Test-Path $classificationFile) {
                $content = Get-Content $classificationFile -Raw
                if ($content -match "type:\s*['""]?(\w+)['""]?") {
                    $classification = $matches[1]

                    if ($classification -eq "work") {
                        $status = gh auth status --hostname github-work 2>&1
                        if ($LASTEXITCODE -ne 0) {
                            Write-Host "🔐 GitHub work account not authenticated"
                            Write-Host "   Run: python $env:ROOT_WORKTREE_PATH\Automation\github-oauth-playwright.py work"
                            Write-Host "   Or: gh auth login --hostname github.com --hostname-alias github-work --web"
                        } else {
                            Write-Host "✅ GitHub work account authenticated"
                        }
                        return $true
                    }
                    elseif ($classification -eq "personal") {
                        $status = gh auth status --hostname github-personal 2>&1
                        if ($LASTEXITCODE -ne 0) {
                            Write-Host "🔐 GitHub personal account not authenticated"
                            Write-Host "   Run: python $env:ROOT_WORKTREE_PATH\Automation\github-oauth-playwright.py personal"
                            Write-Host "   Or: gh auth login --hostname github.com --hostname-alias github-personal --web"
                        } else {
                            Write-Host "✅ GitHub personal account authenticated"
                        }
                        return $true
                    }
                }
            }
        }
    }

    Write-Host "⚠️  No project classification found. GitHub authentication not configured."
    return $false
}

# Check GitHub authentication status
Configure-GitHubAuth

Write-Host ""
Write-Host "JARVIS worktree setup complete!"
Write-Host "================================"
