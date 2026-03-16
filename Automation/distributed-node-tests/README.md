# Distributed Agent Testing Suite

This directory contains scripts to validate that a remote node (like "Chrome") is correctly configured to act as a JARVIS distributed agent.

## Usage

These scripts are designed to be run **on the remote node** (e.g., via SSH).

### 1. Validate Node Health
Checks basic environment requirements (Node, Python, Git, Network).
```bash
chmod +x validate_node_health.sh
./validate_node_health.sh
```

### 2. Test Agent Capabilities
Verifies the node can perform basic JARVIS operations like filesystem access and responding to tool logic.
```bash
python3 test_agent_capabilities.py
```

### 3. Simulate Handoff
Verifies the node can receive a context package and initialize a workspace structure, mimicking the `jarvis_handoff_to_agent` workflow.
```bash
python3 simulate_remote_handoff.py
```

## Setup
Ensure the node has the JARVIS repo cloned and dependencies installed before running these tests.
See `Automation/chrome_agent_setup.sh` for the setup process.
