# How-To: Automate Workflows with PAI + Fabric + Cursor

**Use Case**: Create reusable, automated workflows
**Time**: 10-15 minutes
**Difficulty**: Intermediate

---

## Quick Start

Save a workflow for reuse:

```typescript
// Define workflow
const workflow = {
  name: 'security-incident-analysis',
  pattern: 'analyze_threat_report',
  agent: 'security-analyst',
  context: ['Work/domains/security/threat-intel.md']
};

// Execute workflow
const result = await jarvis_fabric_pai_cursor_workflow({
  pattern_name: workflow.pattern,
  input_content: incidentData,
  agent_name: workflow.agent,
  context_files: workflow.context,
  workflow_name: workflow.name
});
```

---

## Workflow Components

### 1. Pattern Selection
Choose patterns for each step.

### 2. Agent Assignment
Assign specialized agents.

### 3. Context Loading
Define required context.

### 4. Input/Output Mapping
Map outputs to inputs.

### 5. Error Handling
Define fallback behavior.

---

## Example: Complete Security Workflow

### Workflow Definition

```yaml
name: complete-security-analysis
description: Full security incident analysis and reporting
version: 1.0

steps:
  - name: triage
    pattern: analyze_threat_report
    agent: security-analyst
    context:
      - Work/domains/security/threat-intel.md

  - name: extract_iocs
    pattern: extract_patterns
    input: ${steps.triage.output}

  - name: create_finding
    pattern: create_report_finding
    input: ${steps.triage.output}
    agent: security-analyst

  - name: improve_report
    pattern: improve_report_finding
    input: ${steps.create_finding.output}

  - name: final_polish
    pattern: improve_writing
    input: ${steps.improve_report.output}

outputs:
  - final_report: ${steps.final_polish.output}
  - severity: ${steps.triage.output.severity}
  - iocs: ${steps.extract_iocs.output}
```

### Implementation

```typescript
async function executeSecurityWorkflow(incidentData: string) {
  // Step 1: Triage
  const triage = await jarvis_fabric_pai_cursor_workflow({
    pattern_name: 'analyze_threat_report',
    input_content: incidentData,
    agent_name: 'security-analyst',
    context_files: ['Work/domains/security/threat-intel.md'],
    workflow_name: 'security-triage'
  });

  // Copy triage.formatted_prompt → Paste in Cursor → Get result
  const triageResult = `[Cursor AI result]`;

  // Step 2: Extract IOCs
  const iocs = await jarvis_execute_fabric_pattern_cursor({
    pattern_name: 'extract_patterns',
    input_content: triageResult
  });

  // Step 3: Create Finding
  const finding = await jarvis_execute_fabric_pattern_cursor({
    pattern_name: 'create_report_finding',
    input_content: triageResult,
    agent_name: 'security-analyst'
  });

  // Step 4: Improve Report
  const improved = await jarvis_execute_fabric_pattern_cursor({
    pattern_name: 'improve_report_finding',
    input_content: `[Cursor result from finding]`
  });

  // Step 5: Final Polish
  const final = await jarvis_execute_fabric_pattern_cursor({
    pattern_name: 'improve_writing',
    input_content: `[Cursor result from improved]`
  });

  return {
    triage: triageResult,
    iocs: `[Cursor result from iocs]`,
    final_report: `[Cursor result from final]`
  };
}
```

---

## Workflow Patterns

### Pattern 1: Analysis → Extraction → Creation

```
Input → analyze → extract → create → Output
```

**Example**: Security analysis
```
Alert → analyze_threat_report → extract_iocs → create_report_finding
```

### Pattern 2: Creation → Improvement → Polish

```
Input → create → improve → polish → Output
```

**Example**: Documentation
```
Code → create_design_document → improve_writing → final_doc
```

### Pattern 3: Extraction → Summarization → Reporting

```
Input → extract → summarize → report → Output
```

**Example**: Research
```
Paper → extract_wisdom → create_summary → final_summary
```

---

## Saving Workflows

### Method 1: YAML File

```yaml
# workflows/security-analysis.yaml
name: security-incident-analysis
patterns:
  - analyze_threat_report
  - extract_patterns
  - create_report_finding
  - improve_writing
agent: security-analyst
context:
  - Work/domains/security/threat-intel.md
  - Work/domains/security/procedures.md
```

### Method 2: TypeScript Function

```typescript
// workflows/security-analysis.ts
export async function analyzeSecurityIncident(
  incidentData: string,
  options?: {
    skipTriage?: boolean;
    additionalContext?: string[];
  }
) {
  // Workflow implementation
  const steps = [
    { pattern: 'analyze_threat_report', agent: 'security-analyst' },
    { pattern: 'extract_patterns' },
    { pattern: 'create_report_finding', agent: 'security-analyst' },
    { pattern: 'improve_writing' }
  ];

  // Execute steps
  for (const step of steps) {
    // Execute and collect results
  }

  return results;
}
```

---

## Automation Tips

### 1. Standardize Inputs
Define clear input formats.

### 2. Validate Outputs
Check output quality at each step.

### 3. Handle Errors
Implement retry logic and fallbacks.

### 4. Log Everything
Track workflow execution for debugging.

### 5. Make Reusable
Parameterize workflows for flexibility.

---

## Advanced: Conditional Workflows

```typescript
async function adaptiveSecurityWorkflow(alert: string) {
  // Step 1: Triage
  const triage = await triageAlert(alert);

  // Step 2: Branch based on severity
  if (triage.severity === 'CRITICAL') {
    // Critical path: immediate response
    return await criticalIncidentWorkflow(alert, triage);
  } else if (triage.severity === 'HIGH') {
    // High severity: standard analysis
    return await standardAnalysisWorkflow(alert, triage);
  } else {
    // Low severity: quick review
    return await quickReviewWorkflow(alert, triage);
  }
}
```

---

## Testing Workflows

### Test Checklist
- ✅ Test with sample data
- ✅ Test with edge cases
- ✅ Test error handling
- ✅ Test performance
- ✅ Validate outputs
- ✅ Document results

---

**Created**: 2026-01-06
**Purpose**: Workflow automation guide
**Difficulty**: Intermediate
