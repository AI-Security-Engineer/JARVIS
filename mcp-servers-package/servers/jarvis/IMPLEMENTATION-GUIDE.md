# JARVIS MCP Server Enhancement - Implementation Guide

**Date:** 2025-12-01
**Status:** Implementation Ready

---

## Overview

This guide provides the code additions needed to enhance the JARVIS MCP Server with:
1. Compliance-aware documentation
2. Mermaid diagram generation
3. Document conversion tools
4. Documentation analysis
5. Multi-model agent orchestration
6. Enhanced agent communication

---

## Implementation Strategy

Due to the comprehensive nature of these enhancements, I recommend:

### Option 1: Incremental Enhancement (Recommended)
Add tools incrementally, testing each phase:
1. Phase 1: Documentation & Mermaid (Core)
2. Phase 2: Conversion tools
3. Phase 3: Analysis tools
4. Phase 4: Agent orchestration

### Option 2: Complete Enhancement
Add all tools at once (larger change, more testing needed)

---

## Key Code Additions Required

### 1. Helper Functions (Add after existing helpers)

```typescript
/**
 * Get GRC compliance frameworks based on project type
 */
function getComplianceFrameworks(projectType: string): string[] {
  const primary = ["NIST CSF 2.0", "FFIEC", "PMP", "PRINCE2"];
  const fintech = [
    "ECOA", "FHA", "FCRA", "Banking Regulators' Model Risk Management",
    "State AI Accountability Laws", "Bank Secrecy Act (AML/KYC)",
    "GLBA", "FTC Safeguards Rule", "NY SHIELD Act", "CAN-SPAM Act", "CalFIPA"
  ];
  const conditional = ["HIPAA", "PCI-DSS", "SOX", "GDPR", "CCPA/CPRA"];

  // Return appropriate frameworks based on project type
  if (projectType === "fintech" || projectType === "ai-product") {
    return [...primary, ...fintech];
  }
  return primary;
}

/**
 * Generate NIST CSF 2.0 compliance mapping
 */
function generateNISTMapping(content: string): string {
  const functions = ["GOVERN", "IDENTIFY", "PROTECT", "DETECT", "RESPOND", "RECOVER"];
  // Analyze content and map to NIST functions
  // Return compliance mapping table
  return `## NIST CSF 2.0 Compliance Mapping\n\n| Function | Coverage | Evidence |\n|----------|----------|----------|\n`;
}

/**
 * Render Mermaid diagram to PNG
 */
async function renderMermaidDiagram(
  diagramCode: string,
  outputPath: string,
  width: number = 1920,
  height: number = 1080
): Promise<boolean> {
  try {
    const result = await execAsync(
      `npx --yes @mermaid-js/mermaid-cli -i - -o "${outputPath}" -w ${width} -H ${height} -b white`,
      { input: diagramCode, timeout: 120000 }
    );
    return result.code === 0;
  } catch (error) {
    return false;
  }
}

/**
 * Select model for task type
 */
function selectModelForTask(taskType: string, excludeModel?: string): string {
  const modelMap: Record<string, string[]> = {
    "complex-reasoning": ["Claude Opus", "o1", "GPT-4o"],
    "executive-communication": ["GPT-4o", "Claude Opus", "Claude Sonnet 4.5"],
    "data-processing": ["Gemini 2.0 Flash", "GPT-4o", "Claude Sonnet 4.5"],
    "technical-work": ["Claude Sonnet 4.5", "GPT-4o", "Gemini 2.0 Flash"],
    "problem-solving": ["o1", "Claude Opus", "GPT-4o"],
  };

  const models = modelMap[taskType] || ["Claude Sonnet 4.5", "GPT-4o", "Gemini 2.0 Flash"];
  return models.find(m => m !== excludeModel) || models[0];
}
```

### 2. New Tool Definitions (Add to tools array, before closing bracket)

```typescript
// Add these tool definitions in the ListToolsRequestSchema handler

{
  name: "jarvis_create_compliant_documentation",
  description: "Create documentation with NIST CSF 2.0 and GRCM mandate alignment. Automatically includes timestamps, compliance mapping, and framework-specific sections.",
  inputSchema: {
    type: "object",
    properties: {
      file_path: { type: "string", description: "Path to documentation file" },
      title: { type: "string", description: "Document title" },
      content: { type: "string", description: "Main content (markdown)" },
      project_type: { type: "string", description: "Project type (security, fintech, ai-product, etc.)" },
      compliance_frameworks: { type: "array", items: { type: "string" }, description: "Specific frameworks to include" },
      include_mermaid: { type: "boolean", description: "Include Mermaid diagram section", default: false },
    },
    required: ["file_path", "title", "content"],
  },
},
{
  name: "jarvis_generate_mermaid_diagram",
  description: "Generate Mermaid diagram from description. Creates high-resolution PNG (1920x1080) and embeds in Markdown.",
  inputSchema: {
    type: "object",
    properties: {
      diagram_type: { type: "string", enum: ["flowchart", "sequence", "class", "state", "gantt", "pie", "git", "er"], description: "Diagram type" },
      diagram_code: { type: "string", description: "Mermaid diagram code" },
      output_directory: { type: "string", description: "Output directory for PNG files", default: "mermaid_images" },
      diagram_name: { type: "string", description: "Name for diagram file" },
      high_res: { type: "boolean", description: "Render at high resolution (1920x1080)", default: true },
    },
    required: ["diagram_type", "diagram_code"],
  },
},
{
  name: "jarvis_convert_to_word",
  description: "Convert Markdown file to Word document with embedded Mermaid diagrams. Uses JARVIS conversion script.",
  inputSchema: {
    type: "object",
    properties: {
      markdown_file: { type: "string", description: "Path to Markdown file" },
      output_file: { type: "string", description: "Output Word file path (optional, defaults to same directory)" },
    },
    required: ["markdown_file"],
  },
},
{
  name: "jarvis_analyze_documentation",
  description: "Analyze all documentation in workspace. Identifies compliance gaps, missing frameworks, timestamp issues, and generates gap analysis report.",
  inputSchema: {
    type: "object",
    properties: {
      directory: { type: "string", description: "Directory to analyze (default: Projects/)", default: "Projects" },
      output_report: { type: "string", description: "Path for gap analysis report", default: "Shared-Outputs/documentation-gap-analysis.md" },
    },
  },
},
{
  name: "jarvis_create_agent",
  description: "Create new JARVIS agent with model selection. Sets up workspace, configuration, and environment variables.",
  inputSchema: {
    type: "object",
    properties: {
      agent_name: { type: "string", description: "Agent name" },
      agent_type: { type: "string", description: "Agent type (working, qa, etc.)" },
      model: { type: "string", description: "Model to use (or 'auto' for automatic selection)" },
      task_type: { type: "string", description: "Task type for model selection (complex-reasoning, executive-communication, etc.)" },
      workspace_path: { type: "string", description: "Workspace directory path" },
      project_name: { type: "string", description: "Project name (for project-based agents)" },
    },
    required: ["agent_name", "agent_type", "workspace_path"],
  },
},
{
  name: "jarvis_assign_qa_agent",
  description: "Assign QA agent with different model. Automatically selects different model from agent being reviewed.",
  inputSchema: {
    type: "object",
    properties: {
      target_agent_model: { type: "string", description: "Model used by agent being reviewed" },
      target_deliverable: { type: "string", description: "Deliverable file to review" },
      qa_workspace: { type: "string", description: "QA agent workspace path" },
    },
    required: ["target_agent_model", "target_deliverable"],
  },
},
{
  name: "jarvis_create_agent_context",
  description: "Create structured context package for agent handoff. Maintains file-based isolation while adding structure.",
  inputSchema: {
    type: "object",
    properties: {
      agent_id: { type: "string", description: "Agent identifier" },
      task: { type: "string", description: "Task description" },
      model: { type: "string", description: "Selected model" },
      context_files: { type: "array", items: { type: "string" }, description: "Relevant file paths" },
      compliance_frameworks: { type: "array", items: { type: "string" }, description: "Required compliance frameworks" },
      deliverable_spec: { type: "string", description: "Deliverable specification" },
    },
    required: ["agent_id", "task"],
  },
},
```

### 3. Tool Handlers (Add to switch statement)

Add corresponding case statements for each new tool in the `CallToolRequestSchema` handler.

---

## Next Steps

1. **Review this guide** - Confirm approach
2. **Implement incrementally** - Start with Phase 1
3. **Test each phase** - Verify functionality
4. **Integrate Python scripts** - Connect to existing automation
5. **Add agent orchestration** - Multi-model coordination

---

## Questions for User

1. **Model Selection**: Should we query Cursor's available models dynamically, or use a predefined list?
2. **Mermaid Rendering**: Should we require mermaid-cli to be installed, or provide fallback?
3. **Conversion Scripts**: Should we call Python scripts directly, or create Node.js equivalents?
4. **Agent Communication**: Confirm hybrid file-based + structured data approach?

---

**Prepared By:** JARVIS (J.A.R.V.I.S.)
