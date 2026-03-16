#!/usr/bin/env python3
"""
Generate attack path flow diagrams from Wiz issues CSV.
Produces: Entry points -> Vulnerabilities -> Impact (left to right).
Output: PNG (or SVG) to Shared-Outputs/attack-path-pareto/.
"""
from __future__ import annotations

import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

# Reuse Pareto categories for vulnerability labels
def _normalize_title(row: dict) -> str:
    """Map issue title to a short vulnerability category (< 40 chars)."""
    t = (row.get("Title") or "").strip()
    if not t:
        return "Unknown"
    if "Publicly exposed VM/serverless with high privileges" in t:
        return "VM/serverless high priv"
    if "Publicly exposed VM/serverless with initial access" in t:
        return "VM/Serverless initial access"
    if "Externally validated unauthorized access" in t:
        return "Unauthorized access (ext)"
    if "CVE-2023-46604" in t:
        return "CVE-2023-46604"
    if "CVE-2024-23897" in t:
        return "CVE-2024-23897"
    if "Publicly readable" in t and ("blob" in t.lower() or "bucket" in t.lower()):
        return "Blob/bucket public read"
    if "Spring Boot Actuator heapdump" in t:
        return "Actuator heapdump"
    if "CVE-2023-28252" in t:
        return "CVE-2023-28252"
    if "CVE-2023-36884" in t:
        return "CVE-2023-36884 (RCE)"
    if "sensitive data" in t.lower() or "contains sensitive" in t.lower():
        return "Public read + sensitive data"
    if "database backup" in t.lower():
        return "Public read + DB backup"
    return t[:38] + ".." if len(t) > 40 else t


def _entry_from_risks(row: dict) -> list[str]:
    """Derive entry point labels from Risks column."""
    risks = (row.get("Risks") or "").strip().upper()
    if not risks:
        return ["Unknown entry"]
    entry_map = {
        "EXTERNAL_EXPOSURE": "Public exposure",
        "EXTERNAL_ATTACK_SURFACE": "External exposure",
        "UNPROTECTED_DATA": "Unprotected data",
        "INSECURE_APPLICATION": "Unauthenticated access",
        "UNPROTECTED_PRINCIPAL": "Unprotected principal",
        "VULNERABILITY": "Vulnerability",
        "HIGH_PROFILE_THREAT": "High-profile threat",
    }
    out = []
    for r in risks.replace(",", " ").split():
        r = r.strip()
        if r in entry_map and entry_map[r] not in out:
            out.append(entry_map[r])
    return out if out else ["External exposure"]


def _impact_from_title(row: dict) -> str:
    """Infer impact from Title/Description."""
    t = (row.get("Title") or "").lower()
    if "rce" in t or "cve-2023-36884" in t:
        return "RCE"
    if "heapdump" in t or "actuator" in t:
        return "Credential leak"
    if "sensitive data" in t or "sensitive data" in (row.get("Description") or "").lower():
        return "Data breach"
    if "database backup" in t:
        return "Data breach"
    if "unauthorized access" in t:
        return "Unauthorized access"
    if "high privileges" in t or "initial access" in t:
        return "Privilege escalation"
    if "eop" in t or "elevation" in t:
        return "Privilege escalation"
    return "Compromise"


def _truncate(s: str, max_len: int = 40) -> str:
    s = (s or "").strip()
    return s[: max_len - 2] + ".." if len(s) > max_len else s


def load_flows(csv_path: Path) -> tuple[list[tuple], dict, dict]:
    """Load CSV and return (edges, platform_rows, all_rows). Edges = (entry, vuln, impact, platform)."""
    with open(csv_path, "r", encoding="utf-8-sig", errors="replace") as f:
        rows = list(csv.DictReader(f))
    edges = []
    for r in rows:
        entries = _entry_from_risks(r)
        vuln = _truncate(_normalize_title(r), 38)
        impact = _impact_from_title(r)
        platform = (r.get("Resource Platform") or "Unknown").strip()
        for e in entries:
            edges.append((_truncate(e, 38), vuln, _truncate(impact, 38), platform))
    return edges, defaultdict(list), rows


def draw_overview(edges: list, out_path: Path) -> None:
    """Draw single overview diagram: Entry -> Vuln -> Impact using matplotlib."""
    import matplotlib.pyplot as plt
    import matplotlib.patches as mpatches
    from matplotlib.patches import FancyArrowPatch

    # Unique nodes by column
    entries = sorted(set(e[0] for e in edges))
    vulns = sorted(set(e[1] for e in edges))
    impacts = sorted(set(e[2] for e in edges))

    # Edge counts (entry,vuln) and (vuln,impact)
    e2v = defaultdict(int)
    v2i = defaultdict(int)
    for e, v, i, _ in edges:
        e2v[(e, v)] += 1
        v2i[(v, i)] += 1

    fig, ax = plt.subplots(1, 1, figsize=(14, 8))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 12)
    ax.axis("off")

    # Column x positions
    x1, x2, x3 = 1.5, 5, 8.5
    node_ys = {}  # (col, label) -> y

    def place_nodes(nodes, x, col_key):
        y_step = 10 / (len(nodes) + 1)
        for i, n in enumerate(nodes):
            y = 10 - (i + 1) * y_step
            node_ys[(col_key, n)] = y
            color = "#E8F4FD" if col_key == 0 else "#FFF4E6" if col_key == 1 else "#E8F8F0"
            box = mpatches.FancyBboxPatch((x - 0.5, y - 0.2), 1.8, 0.4, boxstyle="round,pad=0.02",
                                          facecolor=color, edgecolor="#333", linewidth=0.8)
            ax.add_patch(box)
            ax.text(x, y, _truncate(n, 22), ha="center", va="center", fontsize=7, wrap=True)

    place_nodes(entries, x1, 0)
    place_nodes(vulns, x2, 1)
    place_nodes(impacts, x3, 2)

    def get_y(col_key, label):
        return node_ys.get((col_key, label), 5)

    # Arrows entry -> vuln
    for (e, v), count in e2v.items():
        if (0, e) not in node_ys or (1, v) not in node_ys:
            continue
        y1, y2 = get_y(0, e), get_y(1, v)
        ax.annotate("", xy=(x2 - 0.55, y2), xytext=(x1 + 0.55, y1),
                    arrowprops=dict(arrowstyle="->", color="gray", lw=0.8 + min(count * 0.2, 2)))
        if count > 1:
            mid_x, mid_y = (x1 + x2) / 2, (y1 + y2) / 2
            ax.text(mid_x, mid_y, str(count), fontsize=6, color="gray", ha="center")

    # Arrows vuln -> impact
    for (v, i), count in v2i.items():
        if (1, v) not in node_ys or (2, i) not in node_ys:
            continue
        y1, y2 = get_y(1, v), get_y(2, i)
        ax.annotate("", xy=(x3 - 0.55, y2), xytext=(x2 + 0.55, y1),
                    arrowprops=dict(arrowstyle="->", color="gray", lw=0.8 + min(count * 0.2, 2)))
        if count > 1:
            mid_x, mid_y = (x2 + x3) / 2, (y1 + y2) / 2
            ax.text(mid_x, mid_y, str(count), fontsize=6, color="gray", ha="center")

    ax.text(x1, 11, "Entry points", ha="center", fontsize=11, fontweight="bold")
    ax.text(x2, 11, "Vulnerabilities", ha="center", fontsize=11, fontweight="bold")
    ax.text(x3, 11, "Impact", ha="center", fontsize=11, fontweight="bold")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout()
    plt.savefig(out_path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close()


def draw_by_platform(edges: list, out_path: Path) -> None:
    """Draw two subgraphs (Azure / GCP) side by side."""
    import matplotlib.pyplot as plt
    import matplotlib.patches as mpatches

    platforms = sorted(set(e[3] for e in edges if e[3] and e[3] != "Unknown"))
    if not platforms:
        platforms = ["All"]

    fig, axes = plt.subplots(1, len(platforms), figsize=(7 * len(platforms), 8))
    if len(platforms) == 1:
        axes = [axes]
    fig.suptitle("Attack path by platform", fontsize=14, fontweight="bold", y=1.02)

    for idx, plat in enumerate(platforms):
        ax = axes[idx]
        sub = [(e, v, i, p) for e, v, i, p in edges if p == plat]
        if not sub:
            ax.text(0.5, 0.5, f"No data for {plat}", ha="center", va="center", transform=ax.transAxes)
            ax.axis("off")
            continue

        entries = sorted(set(e[0] for e in sub))
        vulns = sorted(set(e[1] for e in sub))
        impacts = sorted(set(e[2] for e in sub))
        e2v = defaultdict(int)
        v2i = defaultdict(int)
        for e, v, i, _ in sub:
            e2v[(e, v)] += 1
            v2i[(v, i)] += 1

        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.axis("off")
        ax.set_title(plat, fontsize=12, fontweight="bold")

        x1, x2, x3 = 1.5, 5, 8.5
        node_ys = {}

        def place(nodes, x, col_key):
            y_step = 8 / (len(nodes) + 1)
            for i, n in enumerate(nodes):
                y = 8 - (i + 1) * y_step
                node_ys[(col_key, n)] = y
                color = "#E8F4FD" if col_key == 0 else "#FFF4E6" if col_key == 1 else "#E8F8F0"
                box = mpatches.FancyBboxPatch((x - 0.5, y - 0.18), 1.7, 0.36, boxstyle="round,pad=0.02",
                                              facecolor=color, edgecolor="#333", linewidth=0.7)
                ax.add_patch(box)
                ax.text(x, y, _truncate(n, 18), ha="center", va="center", fontsize=6)

        place(entries, x1, 0)
        place(vulns, x2, 1)
        place(impacts, x3, 2)

        def get_y(ck, lbl):
            return node_ys.get((ck, lbl), 4)

        for (e, v), count in e2v.items():
            if (0, e) in node_ys and (1, v) in node_ys:
                y1, y2 = get_y(0, e), get_y(1, v)
                ax.annotate("", xy=(x2 - 0.5, y2), xytext=(x1 + 0.5, y1),
                            arrowprops=dict(arrowstyle="->", color="gray", lw=0.7))
        for (v, i), count in v2i.items():
            if (1, v) in node_ys and (2, i) in node_ys:
                y1, y2 = get_y(1, v), get_y(2, i)
                ax.annotate("", xy=(x3 - 0.5, y2), xytext=(x2 + 0.5, y1),
                            arrowprops=dict(arrowstyle="->", color="gray", lw=0.7))

        ax.text(x1, 9.2, "Entry", ha="center", fontsize=9, fontweight="bold")
        ax.text(x2, 9.2, "Vulnerabilities", ha="center", fontsize=9, fontweight="bold")
        ax.text(x3, 9.2, "Impact", ha="center", fontsize=9, fontweight="bold")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout()
    plt.savefig(out_path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close()


def main():
    csv_path = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    out_dir = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parent.parent / "Shared-Outputs" / "attack-path-pareto"
    if not csv_path or not csv_path.exists():
        print("Usage: attack_path_diagrams.py <wiz-issues.csv> [output-dir]", file=sys.stderr)
        sys.exit(1)
    edges, _, _ = load_flows(csv_path)
    if not edges:
        print("No rows in CSV.", file=sys.stderr)
        sys.exit(2)
    out_dir = out_dir.resolve()
    overview = out_dir / "attack_path_overview.png"
    by_platform = out_dir / "attack_path_by_platform.png"
    try:
        draw_overview(edges, overview)
        print("Created:", overview)
    except Exception as err:
        print("Overview diagram failed:", err, file=sys.stderr)
    try:
        draw_by_platform(edges, by_platform)
        print("Created:", by_platform)
    except Exception as err:
        print("By-platform diagram failed:", err, file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main() or 0)
