# JARVIS Agent Tool Platform - Policy & Capability Configuration

This directory contains policy controls and capability mappings for the JARVIS agent tool platform.

## Files

### `policy.yaml`

Defines policy controls for MCP tools:
- **Permissions**: read, write, execute
- **Approval gates**: When approval is required
- **Evidence requirements**: What must be captured
- **Scope restrictions**: Workspace boundaries
- **Risk levels**: none, low, medium, high, critical

**Policy Structure:**
```yaml
tools:
  tool_name:
    permission: "write"
    requires_approval: true
    requires_evidence: true
    scope_restrictions: [ ... ]
    approval_triggers: [ ... ]
    evidence_required: [ ... ]
    risk_level: "medium"
```

**Profile Overrides:**
Profiles can relax or tighten policy:
```yaml
profile_overrides:
  minimal:
    default_requires_approval: true
  documentation:
    default_requires_approval: false
```

### `capability-aliases.yaml`

Maps abstract capability names to concrete MCP tools.

**Capability Format:**
```yaml
capabilities:
  cap.git.read:
    description: "Read Git repository information"
    tools:
      - github_get_repository
      - github_get_file_contents
    servers:
      - github-work
      - github-personal
```

**Capability Groups:**
Groups capabilities for profile definitions:
- `read_only`: Safe read operations
- `write_operations`: Write operations requiring approval
- `high_risk`: Operations with high risk
- `security_focused`: Security-related capabilities

## Policy Enforcement

Policy is enforced at runtime by the JARVIS control plane:

1. **Tool-level**: Policy applies to individual tools
2. **Capability-level**: Policy applies when capabilities are used
3. **Profile-level**: Profile overrides can modify policy

## Protected Files

Files matching patterns in `policy.yaml` → `protected_files` always require approval:
- `.cursorrules`
- `mcp.json`, `mcp-master.json`
- `policy.yaml`
- `risk-register.yaml`
- `project-classification.yaml`
- Configuration files (package.json, requirements.txt, etc.)

## Evidence Retention

Evidence is retained based on risk level:
- Default: 90 days
- High risk: 365 days
- Critical risk: 2555 days (7 years for compliance)

## Usage

### Requesting Capabilities

Agents request capabilities instead of tools:
```python
# Instead of: github_get_repository
# Use: cap.git.read
```

### Policy Checks

Before executing tools, check policy:
```python
policy = load_policy("config/policy.yaml")
tool_policy = policy.get_tool_policy("jarvis_write_file")

if tool_policy.requires_approval:
    request_approval(...)

if tool_policy.requires_evidence:
    capture_evidence(...)
```

## Integration with MCP Harness

The policy system integrates with the MCP harness:
- Profiles in `tool-profiles.yaml` can reference capabilities
- Policy is applied when tools are loaded
- Evidence is captured in `runtime/evidence/`
- Approvals are stored in `runtime/approvals/`

## Examples

See `runtime/examples/` for example epistemic status outputs that demonstrate policy compliance.
