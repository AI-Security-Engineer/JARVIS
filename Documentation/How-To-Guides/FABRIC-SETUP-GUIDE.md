# Fabric CLI Setup Guide

**Issue:** Fabric requires initial configuration before use.

---

## Quick Fix

### Option 1: Create Empty Config (Use Patterns Without AI)

```bash
# Create config directory and file
mkdir -p ~/.config/fabric
touch ~/.config/fabric/.env

# Now you can list patterns
fabric --listpatterns
```

This allows you to:
- ✅ List patterns
- ✅ View pattern content
- ❌ Execute patterns (requires AI provider setup)

### Option 2: Full Setup (Enable AI Pattern Execution)

```bash
# Run Fabric setup wizard
fabric --setup
```

The setup wizard will ask for:
1. **AI Provider** (OpenAI, Anthropic, Ollama, etc.)
2. **API Key** (if using cloud provider)
3. **Default Model**
4. **Patterns Directory** (use default)

---

## Setup Options

### For OpenAI
```bash
fabric --setup
# Select: OpenAI
# Enter: Your OpenAI API key
# Select: Default model (e.g., gpt-4o)
```

### For Anthropic (Claude)
```bash
fabric --setup
# Select: Anthropic
# Enter: Your Anthropic API key
# Select: Default model (e.g., claude-3-5-sonnet-20241022)
```

### For Local AI (Ollama)
```bash
fabric --setup
# Select: Ollama
# No API key needed
# Select: Model (e.g., llama2, mistral)
```

### For Custom OpenAI-Compatible Endpoint
```bash
fabric --setup
# Select: OpenAI
# Enter: Custom base URL (e.g., http://10.20.30.12:8001/v1)
# Enter: API key (or "none" if not required)
```

---

## Using Fabric Without Setup

You can still use Fabric patterns **without AI execution** by reading the pattern files directly:

```bash
# View a pattern
cat ~/.config/fabric/patterns/analyze_paper/system.md

# Or from JARVIS patterns directory
cat /home/augustine/Cursor_Projects/JARVIS/Integrations/fabric-mcp-server/patterns/analyze_paper/system.md
```

Then use the pattern prompts with any AI tool (Cursor, ChatGPT, Claude, etc.).

---

## JARVIS MCP Tools (No Setup Required)

The JARVIS MCP tools work **without Fabric CLI setup**:

```typescript
// List all patterns (works immediately)
jarvis_fabric_list_patterns()

// Validate pattern structure (works immediately)
jarvis_fabric_validate_pattern({ pattern_name: 'analyze_paper' })

// Read pattern content via PAI
jarvis_pai_manage_context({
  action: 'read',
  context_path: 'Integrations/fabric-mcp-server/patterns/analyze_paper/system.md'
})
```

---

## Recommended Approach

### For Immediate Use (No AI Setup)

1. Create empty config:
   ```bash
   mkdir -p ~/.config/fabric
   touch ~/.config/fabric/.env
   ```

2. Use JARVIS MCP tools to access patterns:
   ```typescript
   jarvis_fabric_list_patterns()
   ```

3. Copy pattern prompts and use with Cursor AI or other AI tools

### For Full Fabric CLI Functionality

1. Run setup:
   ```bash
   fabric --setup
   ```

2. Configure your preferred AI provider

3. Execute patterns directly:
   ```bash
   cat file.txt | fabric --pattern analyze_paper
   ```

---

## Example: Using Patterns Without Fabric CLI

### Step 1: Get Pattern Content
```typescript
// Using JARVIS MCP
jarvis_pai_manage_context({
  action: 'read',
  context_path: 'Integrations/fabric-mcp-server/patterns/summarize/system.md'
})
```

### Step 2: Use Pattern with AI
Copy the pattern prompt and use it with:
- Cursor AI (built-in)
- ChatGPT
- Claude
- Any AI tool

This gives you **all the benefits of Fabric patterns** without needing Fabric CLI setup!

---

## Troubleshooting

### Error: "error loading .env file"
**Solution:** Create the config file:
```bash
mkdir -p ~/.config/fabric
touch ~/.config/fabric/.env
```

### Error: "API key not found"
**Solution:** Run setup:
```bash
fabric --setup
```

### Want to use patterns without AI provider?
**Solution:** Use JARVIS MCP tools - they work immediately without any setup!

---

## Summary

**Quick Start (No Setup):**
```bash
mkdir -p ~/.config/fabric && touch ~/.config/fabric/.env
```

**Full Setup (With AI):**
```bash
fabric --setup
```

**Best Option for JARVIS:**
Use JARVIS MCP tools - no Fabric CLI setup required! ✅

---

**Created:** 2026-01-05
**Status:** Fabric CLI installed, setup optional based on usage needs
