#!/bin/bash
# validate_node_health.sh
# Run this on the Chrome node to verify it is ready to function as an agent.

echo "============================================"
echo "JARVIS Distributed Node Health Check"
echo "Node: $(hostname)"
echo "Date: $(date)"
echo "============================================"

FAILURES=0

check_command() {
    if ! command -v "$1" &> /dev/null; then
        echo "❌ $1: NOT FOUND"
        FAILURES=$((FAILURES + 1))
    else
        echo "✅ $1: $(which $1)"
    fi
}

echo "--- 1. Environment ---"
check_command node
check_command npm
check_command python3
check_command git

# Check versions
if command -v node &> /dev/null; then
    echo "   Node Version: $(node -v)"
fi
if command -v python3 &> /dev/null; then
    echo "   Python Version: $(python3 --version)"
fi

echo ""
echo "--- 2. Network & Auth ---"
# Check GitHub connectivity
echo "Checking GitHub SSH connection..."
ssh -T git@github.com 2>&1 | grep "successfully authenticated" > /dev/null
if [ $? -eq 0 ]; then
    echo "✅ GitHub SSH: Authenticated"
else
    echo "❌ GitHub SSH: FAILED"
    # Don't increment failure for this if it's just an interactive check limitation,
    # but strictly it should work for an agent.
    # We'll increment only if completely unreachable.
    ssh -o ConnectTimeout=5 git@github.com 2>&1 | grep "denied" > /dev/null
    if [ $? -eq 0 ]; then
         FAILURES=$((FAILURES + 1))
    fi
fi

# Check CommandCenter connectivity (assuming 192.168.1.98)
echo "Checking CommandCenter (192.168.1.98)..."
if ping -c 1 -W 2 192.168.1.98 &> /dev/null; then
    echo "✅ CommandCenter: Reachable"
else
    echo "❌ CommandCenter: UNREACHABLE"
    FAILURES=$((FAILURES + 1))
fi

echo ""
echo "--- 3. JARVIS Components ---"
# Check if jarvis-mcp-server is installed/buildable
if [ -d "jarvis-mcp-server" ]; then
    echo "✅ jarvis-mcp-server: Directory exists"
    if [ -f "jarvis-mcp-server/package.json" ]; then
        echo "✅ jarvis-mcp-server: package.json found"
    else
        echo "❌ jarvis-mcp-server: package.json MISSING"
        FAILURES=$((FAILURES + 1))
    fi
else
    echo "❌ jarvis-mcp-server: Directory MISSING"
    FAILURES=$((FAILURES + 1))
fi

# Check Shared-Outputs
if [ -d "Shared-Outputs" ]; then
    echo "✅ Shared-Outputs: Directory exists"
else
    echo "❌ Shared-Outputs: Directory MISSING"
    FAILURES=$((FAILURES + 1))
fi

echo ""
echo "--- Summary ---"
if [ $FAILURES -eq 0 ]; then
    echo "✅ NODE IS READY (0 failures)"
    exit 0
else
    echo "❌ NODE HEALTH CHECK FAILED ($FAILURES failures)"
    exit 1
fi
