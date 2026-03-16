# JARVIS Portable Package - Installation Guide

**Package Version:** 2.0
**Created:** 2025-11-07
**Updated:** 2025-11-08
**For:** Remote Cursor Instance (tgg@192.168.1.248)
**JARVIS Version:** 3.0 - J.A.R.V.I.S. (Jolliffe's Autonomous Resource for Vigilant Information Security)

---

## What's Included

This package contains everything needed to run JARVIS on a new Cursor instance:

### 1. Core JARVIS Configuration
- `.cursorrules` - Main JARVIS configuration (PMP/PRINCE2 Project Manager Agent)
- `Shared-Outputs/jarvis-identity-update.md` - JARVIS identity and model configuration

### 2. Framework & Standards
- `Shared-Outputs/multi-agent-prd.md` (+ .docx) - Product Requirements Document v2.2
- `Shared-Outputs/qa-validation-framework.md` (+ .docx) - QA validation standards
- `RiskRegister/risk-register.md` - Risk tracking template

### 3. Project Documentation
- All completion reports and status updates
- All Quick-Start Guides (4 stakeholders)
- Executive Status Report
- Excel WBS

### 4. Agent Configurations
- `Executive-Report-Agent/.cursorrules` - GPT-4o report writer agent
- `Excel-WBS-Agent/.cursorrules` - Gemini 2.0 Flash WBS creator agent
- `IAM-EntraID/.cursorrules` - IAM-EntraID data quality agent

### 5. Automation Scripts
- `Automation/convert_all_md_to_word_with_mermaid.py` - Universal MD→Word converter
- `Automation/HOW-TO-CONVERT-MD-TO-WORD.md` - Conversion guide
- `Automation/jarvis-project-init.py` - Project scaffolding script (creates new projects from template)
- `Automation/get_current_time.py` - Time utility for accurate date/time in documents

---

## Installation Instructions

### Step 1: Extract Package on Remote Machine

```bash
# On local machine, transfer the zip file
scp JARVIS-Portable-Package.zip tgg@192.168.1.248:~/

# SSH to remote machine
ssh tgg@192.168.1.248

# Extract the package
cd ~/
unzip JARVIS-Portable-Package.zip
cd JARVIS-Portable-Package
```

### Step 2: Install Prerequisites

**Option A: Automated Installation (Recommended)**
```bash
# Run the installation script
./scripts/install-dependencies.sh

# Verify installation
./scripts/check-env.sh
```

**Option B: Manual Installation**
```bash
# Install Python packages (for conversion scripts)
pip install -r requirements.txt

# Install Node.js packages (for mermaid diagram rendering)
npm install

# Verify installations
python3 --version
pip show python-docx
mmdc --version
```

### Step 3: Open in Cursor

```bash
# Open the JARVIS package directory in Cursor
cursor .

# OR manually open Cursor and navigate to this directory
```

### Step 4: Verify JARVIS is Active

Once Cursor opens:
1. Check that `.cursorrules` is present in the root directory
2. Start a new chat with Cursor
3. Type: "Who are you?"
4. JARVIS should respond with: "I am JARVIS (Jolliffe's Autonomous Resource for Vigilant Information Security)..."

### Step 5: Configure for New Environment (Optional)

If you need to adjust paths for the new machine:

1. **Update paths in `.cursorrules`:**
   - Search for `/home/augustine/Documents/AI Business Consulting Inc./`
   - Replace with your new base path (e.g., `/home/tgg/projects/`)

2. **Update workspace path:**
   - Current: `Application-Security-Strategy`
   - Update to your preferred directory name

---

## Directory Structure (After Extraction)

```
JARVIS-Portable-Package/
├── .cursorrules                          # Main JARVIS configuration
├── JARVIS-PACKAGE-README.md              # This file
├── Shared-Outputs/                       # JARVIS coordination files
│   ├── multi-agent-prd.md (+ .docx)
│   ├── qa-validation-framework.md (+ .docx)
│   ├── jarvis-identity-update.md
│   ├── JARVIS-COMPLETION-REPORT-2025-11-07.md
│   ├── STATUS-UPDATE-JT-KELVIN.md (+ .docx)
│   ├── QUICK-START-ERNIE-SMITH.md (+ .docx)
│   ├── QUICK-START-MARCHETTA-PARKER.md (+ .docx)
│   ├── QUICK-START-JONATHAN-AMAKOH.md (+ .docx)
│   └── QUICK-START-MAYANK-ARYA.md (+ .docx)
├── RiskRegister/
│   └── risk-register.md
├── Executive-Report-Agent/
│   ├── .cursorrules
│   ├── Executive-Status-Report-Data-Governance-Assessment.md (+ .docx)
│   └── mermaid_images/
│       └── architecture_diagram_0.png
├── Excel-WBS-Agent/
│   ├── .cursorrules
│   └── Data-Governance-Assessment-WBS.csv
├── IAM-EntraID/
│   ├── .cursorrules
│   └── [All 12 deliverables + scripts]
└── Automation/
    ├── convert_all_md_to_word_with_mermaid.py
    ├── HOW-TO-CONVERT-MD-TO-WORD.md
    ├── jarvis-project-init.py
    └── get_current_time.py
├── scripts/
    ├── install-dependencies.sh
    └── check-env.sh
├── requirements.txt
└── package.json
```

---

## Using JARVIS on the New Machine

### Basic Commands

**1. Check JARVIS Status:**
```
"JARVIS, what's the current project status?"
```

**2. Create a New Project (v3.0):**

**Option A: Using the Initialization Script (Recommended)**
```bash
# Basic usage
python3 Automation/jarvis-project-init.py my-project

# With options
python3 Automation/jarvis-project-init.py security-audit \
  --domain security \
  --description "Security audit project"
```

The script automatically:
- Creates project directory structure (`agents/`, `deliverables/`, `synchronizations/`)
- Generates `project-config.yaml` from template with current dates
- Creates project-specific `.cursorrules`
- Generates project `README.md`
- Sets up risk register

**Option B: Using Cursor Chat**
```
"JARVIS, create a new project called 'my-project' for [problem description]"
```

**3. Create a New Agent:**
```
"JARVIS, I need to create a [type] agent for [purpose]. Help me design it."
```

**4. Use External Tools:**
```
"JARVIS, create a code security audit project using Fabric"
"JARVIS, create a data discovery project using EXO"
"JARVIS, create a project using Docker containers"
```

**5. Generate Reports:**
```
"JARVIS, generate an executive status report for [project]."
```

**6. Risk Management:**
```
"JARVIS, show me the current risk register and add a new risk: [description]"
```

**7. Convert Documents:**
```
"JARVIS, convert all Markdown files to Word with embedded mermaid diagrams."
```

---

## JARVIS Capabilities (v3.0)

### Project Management
- PMP (Project Management Professional) certified methodologies
- PRINCE2 frameworks for governance
- Risk management and tracking
- Status reporting and dashboards
- Resource allocation and planning
- **Multi-domain support** (security, data governance, development, research)

### Multi-Agent Orchestration
- Create and manage specialized AI agents
- Each agent uses different AI models (GPT-4o, Gemini, Claude)
- Isolated context windows prevent contamination
- Multi-model QA validation
- **Project-based organization** in `Projects/` directory

### Tool Integration & Orchestration (NEW in v3.0)
- **Fabric** (Daniel M. Miessler) - AI workflow automation, code analysis
- **EXO** (Exo Explore) - Exploration and analysis framework
- **Docker** - Containerization and environment isolation
- **MCP Servers** - Model Context Protocol integration
- Tool selection based on problem domain
- Multi-tool orchestration workflows

### Automation
- Universal MD→Word conversion with mermaid diagrams
- PowerShell script generation
- Automated compliance reporting
- Audit trail generation

### Compliance & Governance
- NIST CSF 2.0 alignment (when applicable)
- FFIEC regulatory compliance (when applicable)
- Audit-ready documentation
- Evidence mapping
- **Domain-agnostic** - adapts to project requirements

---

## Model Configuration

**JARVIS (Project Manager):**
- Model: Claude Sonnet 4.5
- Context Window: 200,000 tokens
- Purpose: Project orchestration, coordination, oversight

**Subsidiary Agents:**
- Executive-Report-Writer: GPT-4o (OpenAI)
- Excel-WBS-Creator: Gemini 2.0 Flash (Google)
- IAM-EntraID: Claude Sonnet 4.5 (Anthropic)
- QA Agents: Rotate between GPT-4o, Gemini 2.0 Flash, Claude Sonnet 4.5

---

## Troubleshooting

### Issue 1: JARVIS Not Responding
- **Solution:** Ensure `.cursorrules` is in the root directory of your Cursor workspace
- **Check:** Cursor workspace settings → verify `.cursorrules` is loaded

### Issue 2: Conversion Script Fails
- **Solution:** Install Python dependencies: `pip install python-docx markdown markdown2`
- **Check:** Run `python3 convert_all_md_to_word_with_mermaid.py` to see error details

### Issue 3: Mermaid Diagrams Not Rendering
- **Solution:** Install mermaid-cli: `npm install -g @mermaid-js/mermaid-cli`
- **Check:** Run `mmdc --version` to verify installation

### Issue 4: Paths Not Working
- **Solution:** Update all paths in `.cursorrules` and documentation to match new machine
- **Search/Replace:** Find `/home/augustine/Documents/` → Replace with your base path

---

## Support

**For Questions:**
- Review `Shared-Outputs/multi-agent-prd.md` - Comprehensive framework documentation
- Review `Shared-Outputs/JARVIS-COMPLETION-REPORT-2025-11-07.md` - Latest work summary

**Original Author:**
- Augustine Jolliffe
- AI Security Engineer
- Candescent Financial Services

---

## License & Usage

This JARVIS package is proprietary to Candescent Financial Services.

**Authorized Use:**
- Internal Candescent projects only
- Approved remote machines (tgg@192.168.1.248)
- Project management and governance initiatives

**Restrictions:**
- Do not distribute outside Candescent
- Do not modify core JARVIS configuration without approval
- Maintain audit trails for all JARVIS activities

---

**Package Status:** ✅ READY FOR DEPLOYMENT (v3.0)
**Last Updated:** 2025-11-08
**Packaged By:** JARVIS (Jolliffe's Autonomous Resource for Vigilant Information Security)
**Version:** 3.0 - Portable Multi-Domain Framework

---

## What's New in v3.0

- ✅ **Portable Architecture:** Projects organized in `Projects/` directory
- ✅ **Tool Integration:** Fabric, EXO, Docker, MCP server support
- ✅ **Multi-Domain Support:** Security, data governance, development, research
- ✅ **Backward Compatible:** Existing projects continue to work
- ✅ **Project Templates:** Standardized project structure
- ✅ **Project Scaffolding:** `jarvis-project-init.py` script automates project creation
- ✅ **Dependency Management:** `requirements.txt` and `package.json` with pinned versions
- ✅ **Installation Scripts:** Automated dependency installation and environment verification

See `QUICK-START-V3.md` for quick start guide and `Shared-Outputs/JARVIS-V3-PORTABILITY-GUIDE.md` for comprehensive documentation.
