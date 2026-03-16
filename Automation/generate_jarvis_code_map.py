#!/usr/bin/env python3
"""
Generate a single-file HTML code map of the JARVIS repository for browser review.
Output: Shared-Outputs/jarvis-code-map.html (or path given via --output).

Usage:
    python3 Automation/generate_jarvis_code_map.py [--output PATH]
"""

import argparse
from pathlib import Path
import json


# Paths to exclude from the tree (partial match or exact)
EXCLUDE = {
    ".git", "node_modules", "venv", "__pycache__", ".cursor", ".pytest_cache",
    ".ruff_cache", ".vscode", "dist", ".cache", ".test-output", "Shared-Outputs",
    "Archives", "mcp-servers-package", "mcp-package-transfer", "jarvis-cursor-complete-package",
}


def should_skip(path: Path, base: Path) -> bool:
    rel = path.relative_to(base) if base != path else path
    parts = rel.parts if isinstance(rel, Path) else (str(rel),)
    for part in parts:
        if part in EXCLUDE or part.startswith(".") and part != ".cursorrules":
            return True
    return False


def build_tree(root: Path, base: Path, max_depth: int, current_depth: int = 0) -> list:
    if current_depth >= max_depth:
        return []
    try:
        entries = sorted(root.iterdir())
    except PermissionError:
        return []
    children = []
    for p in entries:
        if p.name.startswith(".") and p.name not in (".cursorrules", ".cgcignore"):
            continue
        if any(ex in p.name for ex in EXCLUDE):
            continue
        if should_skip(p, base):
            continue
        if p.is_dir():
            sub = build_tree(p, base, max_depth, current_depth + 1)
            children.append({"name": p.name, "type": "dir", "children": sub})
    return children


def tree_to_html(nodes: list, base_path: str = "") -> str:
    if not nodes:
        return ""
    out = []
    for n in nodes:
        name = n["name"]
        path = f"{base_path}/{name}" if base_path else name
        if n["type"] == "dir":
            child_html = tree_to_html(n.get("children", []), path)
            if child_html:
                out.append(
                    f'<li class="dir"><span class="toggle" aria-hidden="true"></span>'
                    f'<span class="name">{name}</span><ul class="children">{child_html}</ul></li>'
                )
            else:
                out.append(f'<li class="dir empty"><span class="name">{name}</span></li>')
        else:
            out.append(f'<li class="file"><span class="name">{name}</span></li>')
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description="Generate JARVIS code map HTML")
    ap.add_argument("--output", "-o", default=None, help="Output HTML file path")
    ap.add_argument("--depth", type=int, default=4, help="Max directory depth (default 4)")
    args = ap.parse_args()

    root = Path(__file__).resolve().parent.parent
    out_path = Path(args.output) if args.output else root / "Shared-Outputs" / "jarvis-code-map.html"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    tree = build_tree(root, root, args.depth)
    tree_html = tree_to_html(tree)

    mermaid = """
flowchart TB
  subgraph Core["Core"]
    JMC[jarvis-mcp-server]
    JCO[jarvis-common]
    CFG[config]
    SCH[schemas]
  end
  subgraph Auto["Automation"]
    PIP[Scan pipelines]
    RPT[report_generators]
    IAC[iac]
    RUN[run-assessment-scan]
  end
  subgraph Int["Integrations"]
    MCPH[mcp-harness]
    PAI[PAI]
    FAB[fabric-mcp-server]
    ORCH[mcp-orchestration-engine]
  end
  subgraph MCP["MCP Servers"]
    ATL[atlassian]
    SLK[slack]
    CON[contrast]
    QB[quickbase]
    MEM[memory-mcp]
  end
  subgraph Doc["Documentation"]
    DOCS[Documentation]
    KB[Knowledge-Base]
  end
  Cursor((Cursor IDE)) --> JMC
  JMC --> Auto
  JMC --> Int
  JMC --> MCP
  PIP --> RPT
  MCPH --> MCP
"""

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>JARVIS Code Map</title>
  <script src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"></script>
  <style>
    :root {{ --bg: #0f1419; --panel: #1a2332; --text: #e6edf3; --muted: #8b949e; --accent: #58a6ff; --border: #30363d; }}
    * {{ box-sizing: border-box; }}
    body {{ font-family: ui-sans-serif, system-ui, sans-serif; margin: 0; background: var(--bg); color: var(--text); min-height: 100vh; }}
    header {{ padding: 1rem 1.5rem; border-bottom: 1px solid var(--border); background: var(--panel); }}
    header h1 {{ margin: 0; font-size: 1.25rem; font-weight: 600; }}
    header p {{ margin: 0.25rem 0 0; font-size: 0.875rem; color: var(--muted); }}
    .layout {{ display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; padding: 1rem; max-width: 1600px; margin: 0 auto; }}
    @media (max-width: 900px) {{ .layout {{ grid-template-columns: 1fr; }} }}
    section {{ background: var(--panel); border-radius: 8px; border: 1px solid var(--border); overflow: hidden; }}
    section h2 {{ margin: 0; padding: 0.75rem 1rem; font-size: 0.9375rem; font-weight: 600; border-bottom: 1px solid var(--border); }}
    .tree {{ padding: 0.5rem 1rem 1rem; font-size: 0.8125rem; overflow: auto; max-height: 70vh; }}
    .tree ul {{ list-style: none; margin: 0; padding-left: 1.25rem; }}
    .tree li {{ margin: 0.15rem 0; }}
    .tree .toggle {{ display: inline-block; width: 1em; cursor: pointer; user-select: none; }}
    .tree .toggle::before {{ content: "\\25B6"; color: var(--muted); }}
    .tree li.open > .toggle::before {{ content: "\\25BC"; }}
    .tree li.dir ul.children {{ display: none; }}
    .tree li.dir.open ul.children {{ display: block; }}
    .tree li.dir.empty .toggle {{ visibility: hidden; }}
    .tree .name {{ color: var(--text); }}
    .tree .file .name {{ color: var(--muted); }}
    #mermaid {{ padding: 1rem; overflow: auto; }}
    #mermaid svg {{ max-width: 100%; }}
    .muted {{ color: var(--muted); font-size: 0.75rem; padding: 0.5rem 1rem; border-top: 1px solid var(--border); }}
  </style>
</head>
<body>
  <header>
    <h1>JARVIS Code Map</h1>
    <p>Directory tree and high-level architecture. Open this file in a browser (file:// or local server).</p>
  </header>
  <div class="layout">
    <section>
      <h2>Directory tree (root)</h2>
      <div class="tree">
        <ul class="root"><li class="dir open"><span class="toggle" aria-hidden="true"></span><span class="name">JARVIS</span><ul class="children">{tree_html}</ul></li></ul>
      </div>
      <p class="muted">Click a folder to expand/collapse. Depth limited for readability.</p>
    </section>
    <section>
      <h2>High-level architecture</h2>
      <div id="mermaid" class="mermaid">
{mermaid}
      </div>
      <p class="muted">Cursor and MCP servers drive automation and integrations.</p>
    </section>
  </div>
  <script>
    document.querySelectorAll(".tree .dir:not(.empty)").forEach(el => {{
      const toggle = el.querySelector(".toggle");
      if (toggle) {{
        toggle.addEventListener("click", e => {{
          e.stopPropagation();
          el.classList.toggle("open");
        }});
      }}
    }});
    mermaid.initialize({{ startOnLoad: true, theme: "dark", securityLevel: "loose" }});
  </script>
</body>
</html>
"""

    out_path.write_text(html, encoding="utf-8")
    print(f"Wrote {out_path}")
    print(f"Open in browser: file://{out_path.resolve()}")


if __name__ == "__main__":
    main()
