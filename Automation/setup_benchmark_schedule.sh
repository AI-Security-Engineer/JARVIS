#!/bin/bash
# Setup Scheduled Benchmark for JARVIS
# Run this script to configure monthly model benchmarking
#
# Author: JARVIS MCP Framework
# Date: 2025-12-04

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
JARVIS_ROOT="$(dirname "$SCRIPT_DIR")"
CONFIG_DIR="$HOME/.config/jarvis"

echo "=================================================="
echo "JARVIS Scheduled Benchmark Setup"
echo "=================================================="

# Create config directory
mkdir -p "$CONFIG_DIR"

# Create environment file template if it doesn't exist
if [ ! -f "$CONFIG_DIR/benchmark.env" ]; then
    cat > "$CONFIG_DIR/benchmark.env" << 'EOF'
# JARVIS Benchmark API Keys
# Add your API keys here for real model benchmarking

# Anthropic (Claude) API Key
# Get from: https://console.anthropic.com/
ANTHROPIC_API_KEY=

# OpenAI (GPT) API Key
# Get from: https://platform.openai.com/api-keys
OPENAI_API_KEY=
EOF
    echo "✓ Created API key template: $CONFIG_DIR/benchmark.env"
    echo "  Please edit this file and add your API keys"
else
    echo "✓ API key file exists: $CONFIG_DIR/benchmark.env"
fi

# Set correct permissions
chmod 600 "$CONFIG_DIR/benchmark.env"

# Copy systemd service and timer files
echo ""
echo "Setting up systemd timer..."

# Check if systemd is available
if command -v systemctl &> /dev/null; then
    SYSTEMD_USER_DIR="$HOME/.config/systemd/user"
    mkdir -p "$SYSTEMD_USER_DIR"

    cp "$SCRIPT_DIR/scheduled_benchmark.service" "$SYSTEMD_USER_DIR/"
    cp "$SCRIPT_DIR/scheduled_benchmark.timer" "$SYSTEMD_USER_DIR/"

    # Update paths in service file
    sed -i'' -e "s|/home/augustine|$HOME|g" "$SYSTEMD_USER_DIR/scheduled_benchmark.service"

    # Reload systemd
    systemctl --user daemon-reload

    echo "✓ Systemd files installed to: $SYSTEMD_USER_DIR"
    echo ""
    echo "To enable the monthly benchmark timer, run:"
    echo "  systemctl --user enable scheduled_benchmark.timer"
    echo "  systemctl --user start scheduled_benchmark.timer"
    echo ""
    echo "To check timer status:"
    echo "  systemctl --user status scheduled_benchmark.timer"
    echo "  systemctl --user list-timers"
else
    echo "⚠ systemd not available - using cron instead"

    # Add cron job
    CRON_CMD="0 2 1-7 * 1 cd $JARVIS_ROOT && /usr/bin/python3 $SCRIPT_DIR/scheduled_benchmark.py >> /tmp/jarvis_benchmark.log 2>&1"

    # Check if cron job already exists
    if crontab -l 2>/dev/null | grep -q "scheduled_benchmark.py"; then
        echo "✓ Cron job already exists"
    else
        (crontab -l 2>/dev/null; echo "$CRON_CMD") | crontab -
        echo "✓ Added cron job for monthly benchmark"
    fi
fi

# Create monitoring directory
mkdir -p "$JARVIS_ROOT/Shared-Outputs/monitoring"
mkdir -p "$JARVIS_ROOT/Shared-Outputs/benchmark-archive"

echo ""
echo "=================================================="
echo "Setup Complete!"
echo "=================================================="
echo ""
echo "Next steps:"
echo "1. Add your API keys to: $CONFIG_DIR/benchmark.env"
echo "2. Test the benchmark manually:"
echo "   cd $JARVIS_ROOT/jarvis-mcp-server"
echo "   node dist/run-benchmark.js --category quick_tasks"
echo ""
echo "3. Enable the scheduled timer (if using systemd):"
echo "   systemctl --user enable --now scheduled_benchmark.timer"
echo ""
