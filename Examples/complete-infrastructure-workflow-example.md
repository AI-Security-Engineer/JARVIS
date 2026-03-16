# Complete Infrastructure Workflow Example

**Scenario**: Deploy new AI node, extract YouTube knowledge, run security scan
**Created**: 2026-01-06

---

## Workflow: Deploy AI Node with YouTube Knowledge

### Step 1: Extract Knowledge from Daniel Miessler Video

```typescript
// Get video transcript (manual or yt-dlp)
const transcript = `[Video transcript text]`;

// Extract wisdom using Fabric + Cursor
const wisdom = await jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'extract_wisdom',
  input_content: transcript
});

// Copy formatted_prompt → Paste in Cursor → Get wisdom

// Save to PAI context
await jarvis_pai_manage_context({
  action: 'write',
  context_path: 'Work/knowledge/daniel-miessler-latest.md',
  content: `[Cursor AI's extracted wisdom]`
});
```

### Step 2: Design AI Node Deployment

```typescript
// Use sysadmin agent to plan deployment
const deploymentPlan = await jarvis_query_pai_cursor({
  prompt: `
    Design deployment for new AI node:
    - Name: ai-node-6
    - Purpose: Codex AI execution
    - Resources: 8GB RAM, 4 cores
    - Network: NetBird mesh
    - Host: CommandCenter (Proxmox)
  `,
  agent_name: 'sysadmin-architect',
  context_files: [
    'Work/infrastructure/proxmox-commandcenter.md',
    'Work/infrastructure/ai-nodes-distributed.md'
  ]
});

// Copy formatted_prompt → Paste in Cursor → Get deployment plan
```

### Step 3: Execute Deployment (On CommandCenter)

```bash
# SSH to CommandCenter
ssh augustine@commandcenter

# Create LXC container
pct create 206 local:vztmpl/ubuntu-22.04-standard_22.04-1_amd64.tar.zst \
  --hostname ai-node-6 \
  --memory 8192 \
  --cores 4 \
  --rootfs local-lvm:50 \
  --net0 name=eth0,bridge=vmbr0,ip=dhcp \
  --unprivileged 1 \
  --features nesting=1,keyctl=1 \
  --onboot 1

# Start container
pct start 206

# Configure NetBird
pct exec 206 -- bash -c "curl -fsSL https://pkgs.netbird.io/install.sh | sh"
pct exec 206 -- netbird up --setup-key YOUR_SETUP_KEY

# Install Codex AI
pct exec 206 -- bash /opt/install-codex-ai.sh
```

### Step 4: Register Node in PAI

```typescript
// Update ai-hosts.yaml
await jarvis_pai_manage_context({
  action: 'read',
  context_path: 'Integrations/PAI/ai-hosts.yaml'
});

// Add new node configuration (manual edit of ai-hosts.yaml)
// Or use automation script
```

### Step 5: Verify Deployment

```typescript
// Check if node is available
const hosts = await jarvis_pai_list_hosts();

// Should show ai-node-6 as healthy
console.log(hosts.available_hosts.find(h => h.name === 'ai-node-6'));
```

### Step 6: Test AI Node with Fabric Pattern

```typescript
// Execute pattern on new node
const result = await jarvis_pai_query_ai({
  prompt: 'Test query for new AI node',
  prefer_netbird: true,
  // Will route to available NetBird node
});
```

---

## Workflow: Security Scan with Kali + Analysis

### Step 1: Run Security Scan

```bash
# On CommandCenter
docker exec kali-scanner nmap -sV -sC -oN /results/scan-$(date +%Y%m%d).txt 192.168.1.0/24
```

### Step 2: Analyze Scan Results with Fabric + Cursor

```typescript
// Read scan results
const scanResults = await fs.readFile('/path/to/scan-results.txt', 'utf-8');

// Analyze with security analyst agent
const analysis = await jarvis_fabric_pai_cursor_workflow({
  pattern_name: 'analyze_logs',
  input_content: scanResults,
  agent_name: 'security-analyst',
  context_files: [
    'Work/domains/security/threat-intel.md',
    'Work/infrastructure/network-topology.md'
  ],
  workflow_name: 'network-scan-analysis'
});

// Copy formatted_prompt → Paste in Cursor → Get analysis
```

### Step 3: Create Security Report

```typescript
// Create findings from analysis
const findings = await jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'create_report_finding',
  input_content: `[Cursor AI's analysis]`,
  agent_name: 'security-analyst'
});

// Polish report
const finalReport = await jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'improve_writing',
  input_content: `[Cursor AI's findings]`
});

// Save report
await jarvis_pai_manage_context({
  action: 'write',
  context_path: `Work/security/scan-reports/scan-${Date.now()}.md`,
  content: `[Final report]`
});
```

---

## Workflow: Infrastructure Documentation

### Generate Infrastructure Docs with Sysadmin Agent

```typescript
// Document current infrastructure
const infraDocs = await jarvis_query_pai_cursor({
  prompt: `
    Document the current AI node infrastructure:
    - 6 AI nodes (Mo-o, ThinkBlack, Tab, RoguePurple, Silver, ThinkPurple)
    - NetBird mesh network
    - Proxmox host (CommandCenter)
    - Kali Linux security tools

    Include: Architecture, network topology, deployment procedures, troubleshooting
  `,
  agent_name: 'sysadmin-architect',
  context_files: [
    'Work/infrastructure/proxmox-commandcenter.md',
    'Work/infrastructure/ai-nodes-distributed.md',
    'Work/infrastructure/network-topology.md'
  ]
});

// Copy formatted_prompt → Paste in Cursor → Get documentation

// Polish documentation
const polished = await jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'improve_writing',
  input_content: `[Cursor AI's documentation]`
});

// Create diagrams
const diagrams = await jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'create_mermaid_visualization',
  input_content: `[Infrastructure documentation]`
});
```

---

## Workflow: Distributed AI Task Execution

### Execute Task Across Multiple Nodes

```typescript
// Define distributed task
const distributedTask = {
  task: 'Analyze 100 security alerts',
  chunks: 5,  // Split into 5 chunks
  pattern: 'analyze_threat_report',
  agent: 'security-analyst'
};

// Execute in parallel across nodes
const results = await Promise.all([
  // Chunk 1 → ThinkBlack
  executeOnNode('ThinkBlack', alerts.slice(0, 20)),

  // Chunk 2 → Tab
  executeOnNode('Tab', alerts.slice(20, 40)),

  // Chunk 3 → RoguePurple
  executeOnNode('RoguePurple', alerts.slice(40, 60)),

  // Chunk 4 → Silver
  executeOnNode('Silver', alerts.slice(60, 80)),

  // Chunk 5 → ThinkPurple
  executeOnNode('ThinkPurple', alerts.slice(80, 100))
]);

// Aggregate results
const aggregated = await jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'create_summary',
  input_content: results.join('\n\n')
});
```

---

## Complete Example: End-to-End

### Scenario: New Security Tool Deployment

```typescript
// 1. Extract knowledge about the tool from YouTube
const toolKnowledge = await extractYouTubeKnowledge(
  'https://www.youtube.com/watch?v=TOOL_VIDEO_ID'
);

// 2. Design deployment with sysadmin agent
const deployment = await jarvis_query_pai_cursor({
  prompt: `Design deployment for ${toolName} on CommandCenter`,
  agent_name: 'sysadmin-architect',
  context_files: ['Work/infrastructure/proxmox-commandcenter.md']
});

// 3. Create LXC container
await createLXCContainer({
  name: `tool-${toolName}`,
  template: 'ubuntu-22.04',
  resources: { memory: 4096, cores: 2 }
});

// 4. Install tool
await installInContainer(vmid, toolName);

// 5. Run security scan with tool
const scanResults = await runSecurityScan(toolName, target);

// 6. Analyze results with Fabric + Cursor
const analysis = await jarvis_fabric_pai_cursor_workflow({
  pattern_name: 'analyze_logs',
  input_content: scanResults,
  agent_name: 'security-analyst',
  context_files: ['Work/domains/security/threat-intel.md']
});

// 7. Create report
const report = await jarvis_execute_fabric_pattern_cursor({
  pattern_name: 'create_report_finding',
  input_content: `[Analysis from Cursor]`
});

// 8. Save and distribute
await saveReport(report);
await notifyTeam(report);
```

---

## Next Steps

1. **Update PAI ai-hosts.yaml** with all your AI nodes
2. **Create infrastructure context files** with your actual setup
3. **Test distributed routing** with `jarvis_pai_list_hosts()`
4. **Deploy Kali container** for security tools
5. **Build automation scripts** for common tasks

---

**Created**: 2026-01-06
**Status**: Complete workflow examples for advanced integration
**Next**: Implement Proxmox API client and distributed AI router
