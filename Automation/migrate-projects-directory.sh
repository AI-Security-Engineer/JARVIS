#!/bin/bash
# Migrate Projects directory from JARVIS root to ~/Cursor_Projects/Projects
# This prevents Projects from being overwritten during JARVIS restore operations

set -e

JARVIS_ROOT="${JARVIS_ROOT:-/home/augustine/Cursor_Projects/JARVIS}"
SOURCE_DIR="$JARVIS_ROOT/Projects"
TARGET_DIR="${JARVIS_PROJECTS_DIR:-$HOME/Cursor_Projects/Projects}"

echo "=========================================="
echo "Projects Directory Migration"
echo "=========================================="
echo ""
echo "Source: $SOURCE_DIR"
echo "Target: $TARGET_DIR"
echo ""

# Check if source exists
if [ ! -d "$SOURCE_DIR" ]; then
    echo "❌ Source directory does not exist: $SOURCE_DIR"
    exit 1
fi

# Check if target already exists
if [ -d "$TARGET_DIR" ]; then
    echo "⚠️  Target directory already exists: $TARGET_DIR"
    echo "   This migration will not overwrite existing directory."
    echo "   Please backup or remove the target directory first."
    exit 1
fi

# Create target parent directory
echo "📁 Creating target directory..."
mkdir -p "$(dirname "$TARGET_DIR")"

# Move directory
echo "📦 Moving Projects directory..."
echo "   This may take a while (718MB, 33 projects)..."
mv "$SOURCE_DIR" "$TARGET_DIR"

# Verify move
if [ -d "$TARGET_DIR" ] && [ ! -d "$SOURCE_DIR" ]; then
    echo "✅ Migration successful!"
    echo ""
    echo "Projects directory is now at: $TARGET_DIR"
    echo ""
    echo "Next steps:"
    echo "1. Set JARVIS_PROJECTS_DIR environment variable (optional):"
    echo "   export JARVIS_PROJECTS_DIR=\"$TARGET_DIR\""
    echo ""
    echo "2. Add to ~/.bashrc or ~/.zshrc for persistence:"
    echo "   echo 'export JARVIS_PROJECTS_DIR=\"$TARGET_DIR\"' >> ~/.bashrc"
    echo ""
    echo "3. Restart Cursor to apply changes"
else
    echo "❌ Migration failed - please check manually"
    exit 1
fi
