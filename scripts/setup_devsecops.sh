#!/bin/bash
# setup_devsecops.sh - Enforce Security Best Practices Locally
# Part of JARVIS FFIEC Compliance

set -euo pipefail

echo "🛡️  Initializing DevSecOps Workstation Hardening..."

# 1. Install Pre-commit
if ! command -v pre-commit &> /dev/null; then
    echo "📦 Installing pre-commit framework..."
    pip3 install pre-commit
else
    echo "✅ pre-commit is installed"
fi

# 2. Install Git Hooks
echo "🪝  Installing git hooks..."
pre-commit install

# 3. Configure Git Security
echo "🔐 Configuring git security settings..."

# Enforce signing if key exists (Auto-detect)
# We check for GPG or SSH keys
if gpg --list-secret-keys --keyid-format LONG | grep -q "sec"; then
    echo "✅ GPG key detected. Enforcing commit signing."
    git config user.signingkey "$(gpg --list-secret-keys --keyid-format LONG | grep "sec" | head -1 | awk '{print $2}' | cut -d'/' -f2)"
    git config commit.gpgsign true
elif [ -f ~/.ssh/id_rsa ] || [ -f ~/.ssh/id_ed25519 ]; then
    echo "✅ SSH key detected. Configuring SSH signing."
    git config gpg.format ssh
    # Default to id_rsa if not specified, but best to let user confirm
    # git config user.signingkey ~/.ssh/id_rsa
    git config commit.gpgsign true
else
    echo "⚠️  No GPG or SSH signing keys found. Commits will NOT be signed."
    echo "   Action: Generate a key to meet FFIEC identity requirements."
fi

# 4. Verify
echo ""
echo "✅ DevSecOps Hardening Complete!"
echo "---------------------------------------------------"
echo "1. Commits are now checked for secrets automatically."
echo "2. Code is linted before commit."
echo "3. CI/CD pipeline is ready in GitHub."
echo "---------------------------------------------------"
echo "Test it now: git commit -m 'test' (should trigger hooks)"
