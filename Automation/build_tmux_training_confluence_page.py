#!/usr/bin/env python3
"""
Build a Confluence page payload for the CLI tmux training module.

Output format matches Automation/publish_to_confluence_automated.py:
{
  "space_key": "...",
  "title": "...",
  "content": "<confluence wiki markup>",
  "parent_title": "...",
  "labels": [...]
}
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

CAPABILITY_REPORT_MAX_AGE_HOURS = 24


JARVIS_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SOURCE_MD = JARVIS_ROOT / "Projects" / "AI-Micro-Courses" / "cli-tmux-multi-agent-training-playbook.md"
DEFAULT_REPORT_JSON = JARVIS_ROOT / ".cursor" / "capability-report.json"
DEFAULT_OUTPUT_JSON = JARVIS_ROOT / "data" / "confluence_pages_enhanced" / "training_cli_multi_agent_tmux_glass.json"


def load_capability_summary(report_path: Path) -> dict[str, Any]:
    summary = {
        "tools_total": "unknown",
        "server_count": "unknown",
        "patterns_total": "unknown",
        "pai_agents": "unknown",
        "work_contexts": "unknown",
        "personal_contexts": "unknown",
        "profiles_total": "unknown",
        "warnings": [],
        "errors": [],
        "security_installed": "unknown",
        "security_total": "unknown",
        "security_missing": [],
    }

    if not report_path.exists():
        return summary

    # Guard: warn or fail if report is stale so the Confluence snapshot is current
    mtime = report_path.stat().st_mtime
    age = datetime.now(timezone.utc).timestamp() - mtime
    if age > CAPABILITY_REPORT_MAX_AGE_HOURS * 3600:
        msg = (
            f"Capability report is {age / 3600:.1f} hours old. "
            "Run jarvis-tool-bootstrap and capability-discovery first."
        )
        sys.stderr.write(f"Warning: {msg}\n")
        # Optional: uncomment next line to fail the build instead of warning
        # sys.exit(1)

    data = json.loads(report_path.read_text(encoding="utf-8"))

    servers = data.get("jarvis_mcp_tools", {}).get("servers", {})
    summary["tools_total"] = data.get("jarvis_mcp_tools", {}).get("total_tools", "unknown")
    summary["server_count"] = len(servers)

    summary["patterns_total"] = data.get("fabric_patterns", {}).get("total_patterns", "unknown")

    pai_agents = data.get("pai_infrastructure", {}).get("agents", {})
    pai_contexts = data.get("pai_infrastructure", {}).get("contexts", {})
    summary["pai_agents"] = pai_agents.get("count", "unknown")
    summary["work_contexts"] = len(pai_contexts.get("work", []))
    summary["personal_contexts"] = len(pai_contexts.get("personal", []))

    profiles_dir = JARVIS_ROOT / "Integrations" / "mcp-harness" / "profiles"
    if profiles_dir.exists():
        summary["profiles_total"] = len(list(profiles_dir.glob("*.json")))

    validation = data.get("validation", {})
    summary["warnings"] = validation.get("warnings", [])
    summary["errors"] = validation.get("errors", [])

    local_cov = data.get("local_tool_coverage", {})
    summary["security_installed"] = local_cov.get("installed", "unknown")
    summary["security_total"] = local_cov.get("total_tools", "unknown")
    summary["security_missing"] = local_cov.get("missing_tools", [])

    return summary


def as_bullets(items: list[str], fallback: str) -> str:
    if not items:
        return f"* {fallback}"
    return "\n".join(f"* {item}" for item in items)


def build_wiki_content(summary: dict[str, Any], source_md: Path) -> str:
    now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    warning_block = as_bullets(summary["warnings"], "none")
    error_block = as_bullets(summary["errors"], "none")
    missing_tools = as_bullets(summary["security_missing"], "none")

    return f"""h1. LightCLI: Fast, Friendly, Frictionless

{{panel:title=About This Page|borderStyle=solid|borderColor=#1e3a5f|titleBGColor=#1e3a5f|titleColor=#FFFFFF|bgColor=#E8EEF4}}
This page is the publication view for training delivery and team sharing. Source: JARVIS training module.
{{panel}}

h2. Capability Discovery Snapshot

Run capability discovery (and tool bootstrap) before class or before building this page; it ensures the tool and profile counts below are current.

|| Metric || Value ||
| Tools | {summary["tools_total"]} |
| Servers | {summary["server_count"]} |
| Fabric patterns | {summary["patterns_total"]} |
| PAI agents | {summary["pai_agents"]} |
| Work contexts | {summary["work_contexts"]} |
| Personal contexts | {summary["personal_contexts"]} |
| MCP harness profiles | {summary["profiles_total"]} |
| Security tool coverage | {summary["security_installed"]}/{summary["security_total"]} |

h3. Warnings
{warning_block}

h3. Errors
{error_block}

h3. Missing Security Tools
{missing_tools}

h2. CLI-First Operating Standard

Use CLI (cursor-agent in tmux) by default; use the full IDE only when you need visual debugging, breakpoint-heavy sessions, or rich manual formatting.

|| Work Type || Default || IDE Only If Needed ||
| Coding | cursor-agent CLI in tmux | Visual debugging, breakpoint-heavy sessions |
| Documentation | cursor-agent --print + automation | Final visual formatting work |
| Research | cursor-agent with profile switching | Side-by-side browser workflows |
| Compliance Evidence | CLI pipelines and artifacts | Not a default IDE reason |

h2. Website Follow-Along Workflow

Get the follow-along page so you can run it on your own machine alongside the training. The facilitator uses the same page; diagrams support click/zoom.

* *Where to get it:* Download the follow-along package (ZIP) from the attachment on this Confluence page (or from your training facilitator). If you have access to the course repo, you can also clone it and use the web folder.
* *How to run:* Extract the ZIP, then open the HTML file in your browser. For the full experience (e.g. if the page loads assets by path), run in a terminal from the extracted folder: {{code:bash}}python3 -m http.server 8787{{code}} then open http://localhost:8787/ in your browser and navigate to the follow-along page.
* The page mirrors the facilitator view and includes the same process, data, and flame diagrams with click/zoom.

|| Time || Website Section || Facilitator Action || Participant Action || Output ||
| 0:00-0:05 | Session Overview | Set CLI-first objective and outcomes | Open website + terminal side by side | Shared objective |
| 0:05-0:12 | Trainer Prep + Intake Lens | Frame one PRD task for execution | Confirm scope and success criteria | Intake statement |
| 0:12-0:20 | AppSec Chain + Diagrams | Map one control to procedure/tool and walk process/data/flame flows | Identify PRD/TRD AppSec minimums and evidence flow | Control-mapped flow understanding |
| 0:20-0:30 | tmux Session Flow | Launch ca-main, ca-review, ca-jobs | Reproduce session switching and detach | Parallel sessions live |
| 0:30-0:42 | Role Lanes | Assign role presets and tasks | Produce one role output | Role artifact draft |
| 0:42-0:50 | Alerts + Completion | Run long job with notify wrapper | Observe bell/message/desktop notice | Completion evidence |
| 0:50-0:57 | Evidence + Exit Gate | Validate outputs and handoff files | Submit artifact + review delta | Pass/fail gate |
| 0:57-1:00 | Commitments | Capture weekly CLI-first action | Commit one follow-up action | Adoption commitment |

h2. AppSec Policy -> Process -> Procedure -> Tool

{{panel:title=Timing Guidance|borderStyle=solid|borderColor=#2d5a87|titleBGColor=#2d5a87|titleColor=#FFFFFF|bgColor=#F5F8FA}}
Spend 10-15 minutes on this block in a 60-minute session. Run one learning-outcome checkpoint in-class and run the optional exercise in the GRC lane.
{{panel}}

Required reading (ask your facilitator for links or copies if not in your repo):

* AppSec and GRC policy-to-tool reference
* Policy-to-tool mapping
* GRC frameworks and priority
* Procedures by capability

|| Artifact || Minimum AppSec/GRC requirement ||
| ARD | For security-relevant decisions, include one control + procedure/tool sentence. |
| PRD | At least one security requirement and one control-linked success criterion. |
| TRD | At least one process/data diagram, named AppSec procedures/tools/scripts, and security pass/fail strategy. |
| Diagrams | Include process + data flow and follow Rule 07 standards. |
| AppSec checks | Define check set, tool entry points, control mapping, and risk-acceptance path. |

|| Role || Entry point focus ||
| Developer | Start from procedures by capability; name exact scripts/tools in TRD. |
| Product Owner / PM | Ensure PRD security requirements and control-linked success criteria. |
| QA | Verify TRD scan pass/fail criteria and evidence handoff expectations. |
| GRC | Map one control to procedure + tool and identify examiner evidence location. |

h3. Optional Exercise

Search your AppSec policy docs for control IDs and script names (replace the file path with your NIST-CSF tool matrix or policy-to-tool mapping path):

{{code:bash}}
rg -n "DE.CM-8|PR.IP-2" <path-to-NIST-CSF-TOOL-MATRIX>
rg -n "run-security-scan-pipeline|generate_risk_acceptance|compliance_framework_mapper" <path-to-POLICY-TO-TOOL-MAPPING>
{{code}}

h2. Process Flow Diagram

!process-flow.png!

h2. Data Flow Diagram

!data-flow.png!

h2. Flame Diagram (Friction Profile)

!flame-profile.png!

h2. Session Topology

Use three named tmux sessions: ca-main for primary work, ca-review for a second cursor-agent that challenges assumptions, and ca-jobs for long-running scans or builds. Switch between them as needed.

|| Session || Role || Typical Use ||
| ca-main | Primary execution | Implement coding and documentation tasks with cursor-agent |
| ca-review | Independent verifier | Challenge assumptions with a second cursor-agent session |
| ca-jobs | Long-running work | Run scans, builds, and detached pipelines |

h2. Role-Based Fast Lanes

Pick the role that matches your task (Developer, PO/PM, QA, GRC) and use the recommended profile and pattern so cursor-agent has the right tools and output format.

|| Role || Recommended Profile || Core Pattern || Main Outputs ||
| Developer | minimal / github_work | cursor-agent --mode ask + review in plan mode | Code deltas, PR notes |
| Product Owner / PM | project_management | cursor-agent --print --output-format json | Backlog, acceptance criteria, status |
| QA Tester | security | cursor-agent --mode plan + long-job wrapper | Test plans, logs, triage notes |
| GRC Auditor | documentation / security | cursor-agent --mode plan --print | Risk register and compliant docs |

h2. Core Patterns: Ready-to-Use Examples

Copy and paste these blocks for each use case. Replace placeholders (e.g. your repo path or feature name) before running.

h3. Review my code

When to use: Get a security and style review of your recent changes in the current branch.

{{code:bash}}
cursor-agent --mode ask "Review the changes in this branch for security issues and code style. Focus on the last 2-3 commits."
{{code}}

h3. Create ARD/PRD/TRD with data flow diagram

When to use: Draft a TRD section (or PRD/ARD) that includes a Mermaid data flow diagram and AppSec procedure references.

{{code:bash}}
cursor-agent --mode plan --print "Draft a one-page TRD section for feature X. Include a Mermaid data flow diagram (flowchart LR) and name at least one AppSec procedure or script (e.g. run-security-scan-pipeline). Output to TRD-draft.md."
{{code}}

Example of what done looks like: TRD-draft.md contains a short process description, a code block with Mermaid flowchart LR, and a line referencing a security scan or compliance script.

h3. Plan and upload to GitHub

When to use: Create a small doc (e.g. ARD or PRD) and push it to your repo.

{{code:bash}}
cursor-agent --mode plan --print "Create a one-page ARD for [your topic] with one control and one procedure/tool sentence. Output to ARD.md"
# After the file is created:
git add ARD.md && git commit -m "Add ARD for [topic]" && git push
{{code}}

h3. Scan or create test cases (e.g. Playwright)

When to use: Run a security scan or generate Playwright test cases using cursor-agent with a QA/security profile (or long-job wrapper).

{{code:bash}}
# Option A: Generate test cases (replace with your app path)
cursor-agent --mode plan "Generate 5 Playwright test cases for the login and dashboard flows. Output as a single spec file."

# Option B: Long-running scan in tmux (replace owner/repo with your repo)
./scripts/tmux-notify-done.sh python3 Automation/run-security-scan-pipeline.py --repo owner/repo --project-folder
{{code}}

h2. Bootstrap Commands

Bootstrap prepares your tmux sessions and optional MCP profile for the course or lab. Run it at the start of a training session or when starting a new tmux-based workflow.

{{code:bash}}
./scripts/tmux-ai-course-bootstrap.sh
./scripts/cursor-agent-role-lane.sh qa --apply-profile --run
{{code}}

h2. Least-Privilege Standard

Run cursor-agent as your normal user for project docs, code, and tests. Use sudo only for system-scope changes (packages, config), and then only at the command level, not for the agent itself.

|| Scenario || Recommended Pattern || sudo cursor-agent ||
| Project docs/code/tests in workspace | Run as normal user (`cursor-agent`) | No |
| System package/service/config changes | Use command-level sudo in shell | No |
| Root-owned system-wide change touching many files | Isolated, time-boxed exception | Rare exception only |

h2. cursor-agent Settings Switching

Use one tmux session with three windows and switch between them as each task runs. You can combine this with MCP profile switching (e.g. Window 2 uses documentation profile, Window 3 uses security profile).

|| Window || Scenario || Example command ||
| 1 | Review my code | cursor-agent --mode ask "Review the last commit for security and style" |
| 2 | Create ARD/PRD/TRD and upload to GitHub | cursor-agent --mode plan --print "Draft a one-page PRD for [feature] with security requirements and control-linked success criteria; output to PRD.md"; then git add PRD.md && git commit -m "Add PRD" && git push |
| 3 | Scan or create test cases (e.g. Playwright) | cursor-agent --mode plan "Generate Playwright test cases for login flow" or run a long job (tmux-notify-done.sh + run-security-scan-pipeline.py) |

Single-window examples:

{{code:bash}}
# Switch model (run cursor-agent --list-models for your current list)
cursor-agent --mode plan --model gpt-5.2
cursor-agent --mode ask --model sonnet-4.6
# Enable sandbox mode
cursor-agent --sandbox enabled
# Headless/scripted use: --print outputs to stdout, --output-format json for machine parsing
cursor-agent --print --output-format json "Summarize risk posture"
{{code}}

h2. MCP Profile Switching

Many readers may not have an MCP server or harness. Here is when each option fits:

* *MCP Server:* A single process exposing tools to your IDE (e.g. Jira, Slack). Use when you have one integration and a small set of tools.
* *MCP Harness:* Switches which MCP config (which servers/tools) are active. Use when you have many tools and want to load only a subset (e.g. "documentation" vs "security") to save context and reduce noise.
* *When a CLI tool is better/faster:* For one-off or scripted tasks, a CLI or script is often faster and more repeatable than MCP. Use MCP when you want interactive, in-IDE use. Prefer CLI when a well-maintained CLI exists.

If you use JARVIS MCP Harness, you can switch profiles as follows:

{{code:bash}}
python3 Integrations/mcp-harness/generate-mcp-config.py --status
python3 Integrations/mcp-harness/generate-mcp-config.py --list
python3 Integrations/mcp-harness/generate-mcp-config.py documentation --apply
./Integrations/mcp-harness/switch-profile.sh security
{{code}}

h3. MCP Memory and Efficient Model/Token/Context Usage (Cursor)

Use Cursor memory (or MCP memory when available) to store preferences and context across sessions. To use model and tokens efficiently: switch profiles to limit how many tools are in context; start a new chat when the thread is long; use concise prompts and context pills so the model stays focused and you avoid unnecessary token use.

h2. Long-Running Job Pattern with Alerts

Use this pattern when a scan, build, or pipeline takes several minutes: wrap the command so that when it finishes, you get a bell and (optionally) a desktop notification. You can keep working in another tmux window until the job completes.

{{code:bash}}
./scripts/tmux-notify-done.sh \\
  python3 Automation/run_with_progress_check.py -- \\
  python3 Automation/run-security-scan-pipeline.py \\
    --repo owner/repo --project-folder --correlate
{{code}}

h2. tmux Alert Configuration

Use alerts so you can work in one window (e.g. coding) while a long job runs in another; when the job finishes, a bell (visual and audible) and tmux message tell you to switch back. Works in a pure CLI or SSH environment—no IDE required.

*Concrete workflow:* Window 1: run tests (e.g. pytest or a security scan). Window 2: edit code or docs. When the job in Window 1 completes, tmux plays the bell and shows a message; switch to Window 1 to see results. During training we run a long job in one pane, switch to another, and when the bell fires we switch back to confirm completion.

Add to your .tmux.conf or run in the session:

{{code}}
set -g bell-action any
set -g visual-bell on
set -g visual-activity on
setw -g monitor-activity on
set-hook -g alert-bell 'display-message "Bell: #{{session_name}}:#{{window_name}}.#{{pane_index}}"'
{{code}}

h2. JARVIS Framework Assets Used

|| Asset Type || References ||
| Scripts | jarvis-tool-bootstrap, capability-discovery, mcp-harness generate-mcp-config, tmux-ai-course-bootstrap.sh, cursor-agent-role-lane.sh, tmux-agent-team-orchestrator.sh, tmux-notify-done.sh |
| Actions | Bootstrap -> Configure -> Execute -> Verify -> Notify -> Handoff |

----

h1. Build Your Own: The JARVIS Ecosystem

{{panel:title=What Is JARVIS?|borderStyle=solid|borderColor=#1e3a5f|titleBGColor=#1e3a5f|titleColor=#FFFFFF|bgColor=#E8EEF4}}
JARVIS is a framework that connects five open-source ideas into one orchestration layer. It is not a product to install; it is a pattern to copy and adapt. Everything described here can be rebuilt from scratch on any OS using only a shell, an AI coding assistant, and the open-source tools below. Your credentials, paths, and tooling will differ from what is shown—that is by design.
{{panel}}

h2. The Five Pillars

Each pillar is independent. You can adopt one, three, or all five. JARVIS is the glue that connects them.

|| Pillar || What It Does || Core Idea || Source ||
| TELOS | Structured self-knowledge: who you are, what you value, what you are trying to achieve | AI can only align with your goals if those goals are written down in a format it can read | Daniel Miessler, personal knowledge management |
| PAI (Personal AI Infrastructure) | The file system is the context system: context files, agents, skills, hooks | AI sessions are ephemeral; a persistent file structure gives every session the same starting knowledge | Daniel Miessler, PAI pattern |
| Substrate | A framework for understanding humans: nature, desires, what progress means | Guides AI to enhance human capability and agency rather than replace it | Philosophy of technology + positive psychology |
| Fabric | 235+ community-tested prompt patterns you pipe content through (extract_wisdom, analyze_threat_report, etc.) | Reuse proven prompts instead of writing new ones from scratch | github.com/danielmiessler/fabric |
| Human 3.0 | A philosophy for flourishing when AI handles routine work: what to automate, what to keep human | Prevents over-automation; keeps meaningful work with people | Daniel Miessler, Human 3.0 framework |

h3. How They Connect

The flow is bottom-up:

{{code}}
Substrate (what humans are)
  -> TELOS (who you are)
    -> PAI (how AI helps you)
      -> Fabric (proven patterns)
        -> Your orchestration layer (JARVIS or equivalent)
          -> Human 3.0 (how you flourish)
{{code}}

You do not need to adopt the philosophy layers (Substrate, Human 3.0) to get value from the practical layers (TELOS, PAI, Fabric). Start where it is useful.

h2. What JARVIS Actually Provides (Architecture)

JARVIS is a set of conventions plus a few concrete tools. Here is what each piece does and what it would take to rebuild it.

|| Component || What It Does || How You Could Build It ||
| .cursorrules / CLAUDE.md | A rules file that every AI session reads at startup: framework-first principle, validation-before-claim, backup requirements, project organization | Write your own rules file. Put it in the root of your workspace. Cursor reads .cursorrules; Claude Code reads CLAUDE.md. Start with 5 rules and grow. |
| Capability Discovery | A Python script that scans your system for installed tools, MCP servers, Fabric patterns, credentials, and reports what is available | Write a script that checks which CLIs are on your PATH, which MCP servers are configured, and outputs JSON. 50-100 lines of Python. |
| Tool Bootstrap | Checks that required security tools are installed; installs missing ones | A shell script that runs 'which <tool>' for each required tool and 'apt install' or 'brew install' for missing ones. Adapt for your OS. |
| MCP Harness | Switches which MCP server config is active so you load only the tools you need for a given task | A script that copies one of several JSON config files into the active mcp.json location. One file per profile (security, documentation, etc.). |
| PAI Context Directory | A folder tree of markdown files that AI sessions load as context: work knowledge, personal preferences, agent definitions | Create a folder like ~/ai-context/ with subfolders: work/, personal/, agents/. Put markdown files in each. Reference them with @ in Cursor or --context in Fabric. |
| TELOS Profile | A structured markdown file: who you are, what you value, what you are trying to achieve | Write a markdown file answering those three questions. Keep it honest and specific. AI uses it to align recommendations with your actual priorities. |
| Fabric Patterns | 235+ prompt patterns you can pipe content through via CLI | Install Fabric (Go binary): go install github.com/danielmiessler/fabric@latest. Then 'fabric -U' to pull patterns. Use: echo "text" pipe to fabric -p extract_wisdom |
| Memory System | A structured file-based memory that persists preferences, learnings, decisions, and signals across sessions | Create a ~/ai-memory/ folder with files: preferences.md, learnings.md, decisions.md. Append to them at the end of each session. Index periodically. |

h2. Quick-Start: Build Your Own in 30 Minutes

This section is OS-agnostic. Commands shown for Linux/macOS; Windows equivalents noted where they differ.

h3. Step 1: Create the Folder Structure (5 min)

{{code:bash}}
# Linux / macOS
mkdir -p ~/my-jarvis/rules ~/my-jarvis/automation ~/my-jarvis/context/work \
         ~/my-jarvis/context/personal ~/my-jarvis/agents ~/my-jarvis/memory \
         ~/my-jarvis/patterns

# Windows PowerShell
New-Item -ItemType Directory -Force -Path ~/my-jarvis/rules, ~/my-jarvis/automation, ~/my-jarvis/context/work, ~/my-jarvis/context/personal, ~/my-jarvis/agents, ~/my-jarvis/memory, ~/my-jarvis/patterns
{{code}}

This is your workspace root. All AI sessions start here.

h3. Step 2: Write Your Rules File (5 min)

Create ~/my-jarvis/.cursorrules (for Cursor) or ~/my-jarvis/CLAUDE.md (for Claude Code). This is the single most important file. Every AI session reads it. Start simple and grow.

{{code:bash}}
cat > ~/my-jarvis/.cursorrules << 'RULES'
# My AI Framework Rules

## Rule 1: Check before you create
Before writing new code, check if a script or tool already exists for this task.

## Rule 2: Validate before you claim
Never state something as true without running the command or reading the file first.

## Rule 3: Use the context directory
Load relevant context files from context/ before starting work.

## Rule 4: Log what you did
After completing a task, append a one-line summary to memory/session-log.md.

## Rule 5: Ask when uncertain
If a decision has security or architecture implications, ask before acting.
RULES
{{code}}

h3. Step 3: Create Your TELOS Profile (10 min)

This is the file that tells AI who you are. It does not need to be long, but it needs to be honest and specific.

{{code:bash}}
cat > ~/my-jarvis/context/personal/telos-profile.md << 'TELOS'
# TELOS Profile

## Who I Am
- Role: [your job title or description]
- Strengths: [what you are good at]
- Personality: [how you work best]

## What I Value
- Priorities: [what matters most in your work]
- Communication style: [how you prefer to communicate]
- Quality standards: [what "done" means to you]

## What I Am Trying to Achieve
- This quarter: [concrete goals]
- This year: [bigger goals]
- Long term: [where you are heading]

## How AI Should Help Me
- Do: [what AI should handle]
- Do not: [what AI should leave to you]
- Tone: [how AI should communicate with you]
TELOS
{{code}}

Fill it in with real answers. The more specific you are, the better AI aligns with you.

h3. Step 4: Install Fabric (5 min)

Fabric gives you 235+ reusable prompt patterns. It is a single Go binary.

{{code:bash}}
# Linux / macOS (requires Go 1.22+)
go install github.com/danielmiessler/fabric@latest

# If you do not have Go, install it first:
# macOS: brew install go
# Ubuntu/Debian: sudo apt install golang-go
# Windows: winget install GoLang.Go

# Pull all community patterns
fabric -U

# Verify
fabric -l | head -10
# You should see patterns like: extract_wisdom, analyze_claims, summarize, etc.

# Try it
echo "AI should enhance human capability, not replace it" | fabric -p extract_wisdom
{{code}}

If you cannot install Go, you can still use Fabric patterns manually: browse them at github.com/danielmiessler/fabric/tree/main/patterns, copy the system prompt from any pattern, and paste it into your AI tool.

h3. Step 5: Write a Capability Discovery Script (5 min)

This script checks what tools are available on your system. Adapt the tool list to your needs.

{{code:bash}}
cat > ~/my-jarvis/automation/discover.sh << 'DISC'
#!/usr/bin/env bash
set -euo pipefail
echo "=== Capability Discovery ==="
echo "Date: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo ""

TOOLS="git python3 node npm docker fabric cursor-agent semgrep trivy nmap"
found=0; missing=0
for tool in $TOOLS; do
  if command -v "$tool" &>/dev/null; then
    ver=$($tool --version 2>&1 | head -1)
    echo "[OK]  $tool  ($ver)"
    found=$((found + 1))
  else
    echo "[MISSING]  $tool"
    missing=$((missing + 1))
  fi
done
echo ""
echo "Found: $found    Missing: $missing    Total: $((found + missing))"
DISC
chmod +x ~/my-jarvis/automation/discover.sh
{{code}}

Run it: ./automation/discover.sh. Adapt the TOOLS list to whatever matters for your workflow (e.g. add aws, kubectl, terraform, eslint, pytest, etc.).

h2. Starter Prompts for Your First Session

These are copy-paste prompts you can send to Cursor Agent, Claude Code, or any AI coding assistant. They assume you have completed Steps 1-5 above.

h3. Prompt 1: "Bootstrap my workspace"

{{code}}
Read .cursorrules and context/personal/telos-profile.md. Then run automation/discover.sh
and tell me what tools are available, what is missing, and whether my rules file
and TELOS profile are well-formed. Suggest improvements to both.
{{code}}

h3. Prompt 2: "Set up a memory system"

{{code}}
Create a simple memory system in the memory/ directory:
- preferences.md (how I like to work)
- learnings.md (things discovered during sessions)
- decisions.md (decisions made and why)
- session-log.md (one-line summaries of each session)

Add a rule to .cursorrules that says: "At the end of every session, append
a one-line summary to memory/session-log.md and record any new learnings
in memory/learnings.md."
{{code}}

h3. Prompt 3: "Create my first agent"

{{code}}
Create an agent definition in agents/code-reviewer.md. The agent should:
- Have a name and role description
- List what it is good at (code review, security, style)
- List what it should NOT do (make architectural decisions, push to git)
- Include a system prompt I can paste into any AI tool

Base the agent on my TELOS profile values (read context/personal/telos-profile.md).
{{code}}

h3. Prompt 4: "Build an MCP profile switcher"

{{code}}
Create a script at automation/switch-profile.sh that:
- Takes a profile name as argument (e.g. "security", "documentation", "default")
- Copies the matching JSON config from patterns/<profile>.json to the active MCP location
- Prints which profile is now active and how many tools it includes

Create three starter profiles:
- default.json (minimal tools: filesystem, git)
- security.json (adds: semgrep, trivy, nuclei if available)
- documentation.json (adds: confluence, slack if available)

Adapt paths for my OS (detect Linux vs macOS vs Windows automatically).
{{code}}

h3. Prompt 5: "Pipe a document through Fabric"

{{code}}
Take the file at [path-to-any-document] and run it through three Fabric patterns:
1. extract_wisdom — pull out key insights
2. summarize — create a concise summary
3. analyze_claims — check claims for accuracy

Save each output to a separate file in a results/ folder.
Show me the commands so I can run them myself next time.
{{code}}

h2. Adapting for Your Environment

JARVIS was built on Kali Linux with Cursor and Claude Code. Your environment will differ. Here is how to adapt.

|| If You Use || Instead Of || Change This ||
| macOS | Linux | Replace apt with brew. Paths are ~/Library/ instead of ~/.config/. Fabric and cursor-agent install the same way. |
| Windows | Linux | Use PowerShell or WSL. Fabric requires Go (winget install GoLang.Go). cursor-agent works on Windows. Paths use backslashes. |
| VS Code + Continue/Copilot | Cursor | .cursorrules becomes .continue/rules or GitHub Copilot instructions. MCP config location differs. Same principles apply. |
| ChatGPT / other chat UI | cursor-agent CLI | Copy the system prompt from .cursorrules into your chat as the first message. Manually load context files. No MCP available. |
| Ollama / local LLM | Cloud models | Set FABRIC_DEFAULT_VENDOR and FABRIC_DEFAULT_MODEL. Performance varies by model size. Start with llama3.1:8b or similar. |
| No MCP at all | Full MCP setup | Skip the MCP harness. Use Fabric CLI and direct tool CLIs instead. Most JARVIS patterns work without MCP. |

h3. Credentials and Secrets

Every environment has different credential sources. The pattern is the same: one file, one loader.

{{code:bash}}
# Create a credentials file (NEVER commit this to git)
cat > ~/my-jarvis/credentials.env << 'CREDS'
# GitHub
GITHUB_TOKEN=ghp_your_token_here

# Jira / Confluence (if applicable)
ATLASSIAN_HOST=your-domain.atlassian.net
ATLASSIAN_EMAIL=you@example.com
ATLASSIAN_API_TOKEN=your_token_here

# Add your own integrations below
CREDS

# Create a loader script
cat > ~/my-jarvis/automation/load-credentials.sh << 'LOAD'
#!/usr/bin/env bash
set -a
source "$(dirname "$0")/../credentials.env"
set +a
echo "Credentials loaded."
LOAD
chmod +x ~/my-jarvis/automation/load-credentials.sh

# Add credentials.env to .gitignore
echo "credentials.env" >> ~/my-jarvis/.gitignore
{{code}}

h2. From Five Rules to a Full Framework

You do not need to build everything at once. Here is a growth path:

|| Week || What to Add || Outcome ||
| 1 | .cursorrules + TELOS profile + discover.sh | AI sessions are consistent and context-aware |
| 2 | Memory system (preferences, learnings, decisions, session log) | Knowledge persists across sessions |
| 3 | Fabric patterns (install, try 5 patterns, pick your favorites) | Reusable prompt workflows |
| 4 | First agent definition + first automation script | Specialized AI behavior + one repeatable task |
| Month 2 | MCP profile switcher, credential management, more agents | Tool orchestration without manual config |
| Month 3 | Substrate philosophy, Human 3.0 thinking, TELOS refinement | AI aligns deeply with your values and goals |
| Ongoing | Add rules as you discover patterns; retire rules that no longer serve you | Framework evolves with your needs |

----

h1. Starter Rules for Your Own AI Framework

{{{{panel:title=Why Rules?|borderStyle=solid|borderColor=#1e3a5f|titleBGColor=#1e3a5f|titleColor=#FFFFFF|bgColor=#E8EEF4}}}}
Rules tell the AI how to behave in your workspace. Without them, every chat session starts from zero. With even five rules, the AI knows your tools, your standards, and your workflow. JARVIS uses 29 rules organized by number; you can adopt as few or as many as you need. Start with Tier 1 and grow.
{{{{/panel}}}}

h2. All 29 Rules at a Glance

|| # || Rule Name || Purpose ||
| 00 | Pre-Session Protocol | Run discovery before every session; state what tools are available |
| 01 | Framework-First | Use existing tools/scripts before writing new ones |
| 02 | Backup Before Changes | Create a backup before modifying core files |
| 03 | Project File Organization | Files go in project folders, not scattered across the workspace |
| 04 | Security Scan Pipeline | Standard pipeline for security assessments |
| 05 | Enhancer-Owned Sections | Certain report sections are auto-generated, not hand-written |
| 06 | Validation Before Claim | Never state something as true without checking it first |
| 07 | Diagram and Version Validation | Mermaid quality, version checks, rendering standards |
| 08 | AppSec Pipeline and Risk Acceptance | 30 security tools, credential management, Contrast integration |
| 09 | Threat Model Generation | Generate threat models in 6 formats after every assessment |
| 10 | DAST and Multi-Repo Credentials | DAST evidence capture and multi-repo credential handling |
| 11 | Redact Tokens and Credentials | Never log or commit secrets |
| 12 | Report Generation Standards | 18-section reports, M365-compatible, compliance-mapped |
| 13 | Long-Running Process Validation | Don't kill scans early; use proper timeouts |
| 14 | Blast Radius and Exploitability | EPSS, KEV, root cause enrichment for every finding |
| 15 | False Positive Validation | Validate findings against dependency scope, SBOM, source |
| 16 | Zero-Trust Agentic AI | Agent logging, cross-tool edit tracking, trust boundaries |
| 17 | Agent Role Registry | Named agent roles with CSF function alignment |
| 18 | Risk Tier Classification | Tier 0-3 operation classification (blocked / ask / log / auto) |
| 19 | Outbound Network Policy | Pre-approved endpoints; everything else needs approval |
| 20 | Scope Completion | The user defines "done"; never redefine success downward |
| 21 | Document Style | Consistent formatting for all deliverables |
| 22 | Discovery Gate | Gate that blocks work until discovery is complete |
| 23 | Logging and Visibility | Structured logging to operations, errors, and audit logs |
| 24 | Cursor Features Integration | Skills, subagents, CLI, enterprise features |
| 25 | PAI Integration | Portable AI: agents, context files, knowledge base |
| 26 | Security Skills Reference | Domain-specific AI skills for security workflows |
| 27 | Cyber Range and Red Team | Authorized offensive testing workflows |
| 28 | IaC Standards | Infrastructure as Code via Ansible and Terraform |

h2. Tiered Adoption Guide

{{{{panel:title=Start Small, Grow Steadily|borderStyle=solid|borderColor=#2d5a87|titleBGColor=#2d5a87|titleColor=#FFFFFF|bgColor=#F5F8FA}}}}
You do not need all 29 rules. Start with Tier 1 (five rules that make the biggest difference), then add Tier 2 when you need them.
{{{{/panel}}}}

h3. Tier 1 — Start Here (5 Rules)

These five rules give you 80% of the value. Copy these into your {{{{.cursorrules}}}} file today.

*Rule 00 — Pre-Session Protocol*: Make the AI discover what is available before it does anything.

{{{{code:title=Rule 00 starter|language=none}}}}
BEFORE responding to ANY request:
1. List available tools: ls Automation/*.py | head -20
2. State what you found: "Found X scripts, Y tools available."
3. Check if requested functionality already exists before writing new code.
VIOLATION: If you skip discovery and recreate existing functionality, stop and restart.
{{{{/code}}}}

*Rule 01 — Framework-First*: Use what exists. Don't rebuild.

{{{{code:title=Rule 01 starter|language=none}}}}
ALWAYS check existing scripts and tools before writing new code.
- Check Automation/ for existing scripts.
- Check installed CLI tools before creating wrappers.
- If it exists, use it. If it almost exists, extend it. Only create new if truly needed.
{{{{/code}}}}

*Rule 06 — Validation Before Claim*: Prove it before you say it.

{{{{code:title=Rule 06 starter|language=none}}}}
NEVER state something as true without validating it first.
- Run the command; report what you observed.
- Do not assume a tool succeeded without checking output.
- For every claim: name the source, run it, show the result, then present.
{{{{/code}}}}

*Rule 11 — Redact Tokens and Credentials*: No secrets in output.

{{{{code:title=Rule 11 starter|language=none}}}}
NEVER log, display, or commit credentials, tokens, API keys, or secrets.
- Redact with [REDACTED] in all logs and outputs.
- Load credentials from environment variables, never hardcode.
- If a secret appears in output, stop and redact immediately.
{{{{/code}}}}

*Rule 20 — Scope Completion*: The user defines "done."

{{{{code:title=Rule 20 starter|language=none}}}}
The user defines what "done" means. Never redefine success downward.
- Never declare partial completion as acceptable without user approval.
- When blocked, report: what is done, what is NOT done, why, and the path to completion.
- Do not abandon work because of rate limits or errors. Report the obstacle and ask.
{{{{/code}}}}

h3. Tier 2 — Add When Needed (8 Rules)

Add these when your workflows grow beyond simple Q&A:

|| Rule || When to Add ||
| 02 — Backup Before Changes | When you start modifying important files regularly |
| 07 — Diagram Quality | When you generate Mermaid diagrams in reports |
| 08 — Security Pipeline | When you run security scans (Semgrep, Trivy, etc.) |
| 12 — Report Standards | When you produce professional reports for stakeholders |
| 13 — Long-Running Jobs | When scans or builds take more than 5 minutes |
| 21 — Document Style | When you need consistent formatting across deliverables |
| 23 — Logging | When you need audit trails of AI operations |
| 28 — IaC Standards | When you manage infrastructure with Ansible or Terraform |

h3. Tier 3 — Advanced and Domain-Specific (16 Rules)

These rules are powerful but specialized. Add them as your framework matures:

- *Security assessment specialists*: Rules 04, 05, 09, 10, 14, 15, 27
- *Governance and compliance*: Rules 03, 16, 17, 18, 19
- *Platform and tooling*: Rules 22, 24, 25, 26

h2. Putting It All Together

A minimal {{{{.cursorrules}}}} file with the five Tier 1 rules looks like this:

{{{{code:title=Minimal .cursorrules Starter|language=none}}}}
# My AI Framework Rules

## Rule 00 — Discovery First
Before responding to any request:
1. List available tools and scripts in this workspace.
2. State what you found.
3. Check if requested functionality already exists.
Violation: If you skip this, acknowledge and restart.

## Rule 01 — Use What Exists
Always check existing scripts before writing new code.
If it exists, use it. If it almost exists, extend it.

## Rule 06 — Validate Before Claiming
Never state something as true without checking.
Run commands, observe output, then report.

## Rule 11 — No Secrets in Output
Never log, display, or commit credentials.
Load from environment variables. Redact with [REDACTED].

## Rule 20 — User Defines Done
Never redefine success downward.
When blocked: report what is done, what is not, why, and the path forward.
{{{{/code}}}}

Save this as {{{{.cursorrules}}}} in your project root. The AI will read it at the start of every session. As you discover patterns that matter to your workflow, add them as new numbered rules.

----

h2. JARVIS Framework Assets Used

|| Asset Type || References ||
| Scripts | jarvis-tool-bootstrap, capability-discovery, mcp-harness generate-mcp-config, tmux-ai-course-bootstrap.sh, cursor-agent-role-lane.sh, tmux-agent-team-orchestrator.sh, tmux-notify-done.sh |
| Actions | Bootstrap -> Configure -> Execute -> Verify -> Notify -> Handoff |

----

_Last Updated: {now_utc}_
_System of Record: JARVIS_
_Visualization Layer: Confluence_
"""


def build_payload(
    source_md: Path,
    report_json: Path,
    space_key: str,
    title: str,
    parent_title: str,
    labels: list[str],
) -> dict[str, Any]:
    summary = load_capability_summary(report_json)
    content = build_wiki_content(summary, source_md)
    return {
        "space_key": space_key,
        "title": title,
        "content": content,
        "parent_title": parent_title,
        "labels": labels,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Build Confluence page payload for CLI tmux training using Compass/SAGE glass style."
    )
    parser.add_argument("--source-md", default=str(DEFAULT_SOURCE_MD), help="Source markdown path")
    parser.add_argument("--report-json", default=str(DEFAULT_REPORT_JSON), help="Capability report json path")
    parser.add_argument("--output-json", default=str(DEFAULT_OUTPUT_JSON), help="Output page payload path")
    parser.add_argument("--space-key", default="APPSEC", help="Confluence space key")
    parser.add_argument(
        "--title",
        default="LightCLI: Fast, Friendly, Frictionless",
        help="Confluence page title",
    )
    parser.add_argument(
        "--parent-title",
        default="Application Security Program",
        help="Confluence parent page title",
    )
    parser.add_argument(
        "--labels",
        default="appsec,training,ai-coding,tmux,cursor-agent,cursor,jarvis,glass-template",
        help="Comma-separated Confluence labels",
    )
    args = parser.parse_args()

    source_md = Path(args.source_md).expanduser().resolve()
    report_json = Path(args.report_json).expanduser().resolve()
    output_json = Path(args.output_json).expanduser().resolve()
    labels = [label.strip() for label in args.labels.split(",") if label.strip()]

    payload = build_payload(
        source_md=source_md,
        report_json=report_json,
        space_key=args.space_key,
        title=args.title,
        parent_title=args.parent_title,
        labels=labels,
    )

    output_json.parent.mkdir(parents=True, exist_ok=True)
    output_json.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"Wrote Confluence payload: {output_json}")
    print(f"Title: {payload['title']}")
    print(f"Space: {payload['space_key']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
