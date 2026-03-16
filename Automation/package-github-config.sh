#!/bin/bash
# Package GitHub Configuration for Portable Transfer
# Creates encrypted tar.gz package for transfer to ruggedized laptop
# Includes GitHub CLI config, git configs, and SSH keys (if used)

set -e

JARVIS_ROOT="${JARVIS_ROOT:-$(cd "$(dirname "$0")/.." && pwd -P)}"
PACKAGE_DIR="$HOME/.cursor/github-config-package"
OUTPUT_FILE="$HOME/github-config-portable.tar.gz"

echo "JARVIS GitHub Configuration Packager"
echo "===================================="
echo ""

# Create package directory
mkdir -p "$PACKAGE_DIR"
rm -rf "$PACKAGE_DIR"/*

# Copy GitHub CLI host configurations
if [ -f "$HOME/.config/gh/hosts.yml" ]; then
  mkdir -p "$PACKAGE_DIR/github-cli"
  cp "$HOME/.config/gh/hosts.yml" "$PACKAGE_DIR/github-cli/"
  echo "✅ Copied GitHub CLI hosts configuration"
else
  echo "⚠️  GitHub CLI hosts.yml not found at ~/.config/gh/hosts.yml"
fi

# Copy git config templates
mkdir -p "$PACKAGE_DIR/git-config"
cat > "$PACKAGE_DIR/git-config/work-config" << 'EOF'
[user]
    name = Augustine Jolliffe
    email = augustine.jolliffe@candescent.com
EOF

cat > "$PACKAGE_DIR/git-config/personal-config" << 'EOF'
[user]
    name = Augustine Jolliffe
    email = ai-business-consulting@proton.me
EOF

echo "✅ Created git config templates"

# Copy SSH keys if they exist (for SSH authentication method)
if [ -d "$HOME/.ssh" ]; then
  mkdir -p "$PACKAGE_DIR/ssh"

  # Copy work SSH keys
  if [ -f "$HOME/.ssh/id_rsa_github_work" ]; then
    cp "$HOME/.ssh/id_rsa_github_work"* "$PACKAGE_DIR/ssh/" 2>/dev/null || true
    echo "✅ Copied work SSH keys"
  fi

  # Copy personal SSH keys
  if [ -f "$HOME/.ssh/id_rsa_github_personal" ]; then
    cp "$HOME/.ssh/id_rsa_github_personal"* "$PACKAGE_DIR/ssh/" 2>/dev/null || true
    echo "✅ Copied personal SSH keys"
  fi

  # Copy SSH config if it has GitHub entries
  if [ -f "$HOME/.ssh/config" ] && grep -q "github" "$HOME/.ssh/config"; then
    cp "$HOME/.ssh/config" "$PACKAGE_DIR/ssh/" 2>/dev/null || true
    echo "✅ Copied SSH config"
  fi
fi

# Create restore script
cat > "$PACKAGE_DIR/restore.sh" << 'RESTORE_EOF'
#!/bin/bash
# Restore GitHub Configuration on New Machine
# Run this script after extracting the package on the target machine

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
HOME_DIR="$HOME"

echo "JARVIS GitHub Configuration Restore"
echo "===================================="
echo ""

# Restore GitHub CLI hosts
if [ -f "$SCRIPT_DIR/github-cli/hosts.yml" ]; then
  mkdir -p "$HOME_DIR/.config/gh"
  cp "$SCRIPT_DIR/github-cli/hosts.yml" "$HOME_DIR/.config/gh/"
  echo "✅ Restored GitHub CLI hosts configuration"
else
  echo "⚠️  GitHub CLI hosts.yml not found in package"
fi

# Restore SSH keys
if [ -d "$SCRIPT_DIR/ssh" ]; then
  mkdir -p "$HOME_DIR/.ssh"
  cp "$SCRIPT_DIR/ssh"/* "$HOME_DIR/.ssh/" 2>/dev/null || true
  chmod 600 "$HOME_DIR/.ssh/id_rsa_*" 2>/dev/null || true
  chmod 644 "$HOME_DIR/.ssh/id_rsa_*.pub" 2>/dev/null || true
  chmod 644 "$HOME_DIR/.ssh/config" 2>/dev/null || true
  echo "✅ Restored SSH keys and config"
fi

# Display git config templates location
echo ""
echo "Git config templates are available at:"
echo "  Work: $SCRIPT_DIR/git-config/work-config"
echo "  Personal: $SCRIPT_DIR/git-config/personal-config"
echo ""
echo "To use these configs, copy to appropriate location or use:"
echo "  git config --global include.path $SCRIPT_DIR/git-config/work-config"
echo ""

echo "✅ GitHub configuration restored"
echo ""
echo "Next steps:"
echo "1. Verify GitHub CLI authentication: gh auth status"
echo "2. Test git operations with correct account"
echo "3. Configure git credential helper if needed"
RESTORE_EOF

chmod +x "$PACKAGE_DIR/restore.sh"

# Create README
cat > "$PACKAGE_DIR/README.md" << 'README_EOF'
# JARVIS GitHub Configuration Package

**Date:** Generated on package creation
**Purpose:** Portable GitHub configuration for transfer to ruggedized laptop

## Contents

- `github-cli/hosts.yml` - GitHub CLI host configurations (work and personal accounts)
- `git-config/work-config` - Git config template for work account
- `git-config/personal-config` - Git config template for personal account
- `ssh/` - SSH keys and config (if using SSH authentication)
- `restore.sh` - Script to restore configuration on new machine

## Security

⚠️ **SENSITIVE DATA** - This package contains authentication credentials

- **DO NOT** commit to version control
- **DO NOT** share publicly
- Store securely (encrypted USB, password manager, etc.)
- Use encryption when transferring

## Usage

### On Source Machine

```bash
# Package configuration
cd /home/augustine/Cursor_Projects/JARVIS
./Automation/package-github-config.sh

# Output: ~/github-config-portable.tar.gz
```

### On Target Machine (Ruggedized Laptop)

```bash
# Extract package
tar -xzf github-config-portable.tar.gz
cd github-config-portable

# Restore configuration
./restore.sh

# Verify
gh auth status
```

## Encryption (Recommended)

For secure transfer, encrypt the package:

```bash
# Create encrypted package
gpg --symmetric --cipher-algo AES256 github-config-portable.tar.gz

# On target machine
gpg --decrypt github-config-portable.tar.gz.gpg | tar -xzf -
```

## Troubleshooting

- **GitHub CLI not found:** Install from https://cli.github.com/
- **Authentication fails:** Re-run OAuth setup: `gh auth login --hostname github.com --web`
- **SSH keys not working:** Ensure correct permissions: `chmod 600 ~/.ssh/id_rsa_*`
README_EOF

# Create package
echo ""
echo "Creating encrypted package..."
echo ""

# Check if gpg is available for encryption
if command -v gpg &> /dev/null; then
  # Create tar.gz first
  tar -czf "$OUTPUT_FILE.tmp" -C "$PACKAGE_DIR" .

  # Encrypt with gpg
  echo "Encrypting package (you will be prompted for a password)..."
  gpg --symmetric --cipher-algo AES256 "$OUTPUT_FILE.tmp"
  rm "$OUTPUT_FILE.tmp"

  OUTPUT_FILE="$OUTPUT_FILE.gpg"
  echo "✅ Encrypted package created: $OUTPUT_FILE"
  echo "   Password-protected with GPG"
else
  # Create unencrypted tar.gz
  tar -czf "$OUTPUT_FILE" -C "$PACKAGE_DIR" .
  echo "✅ Package created: $OUTPUT_FILE"
  echo "   ⚠️  Package is NOT encrypted (gpg not found)"
  echo "   Consider encrypting manually before transfer"
fi

echo ""
echo "Package Contents:"
echo "=================="
tar -tzf "${OUTPUT_FILE%.gpg}" 2>/dev/null | head -20 || echo "Package created successfully"
echo ""
echo "✅ Configuration packaged successfully!"
echo "   Location: $OUTPUT_FILE"
echo "   Size: $(du -h "$OUTPUT_FILE" | cut -f1)"
