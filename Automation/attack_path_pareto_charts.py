#!/usr/bin/env python3
"""
Generate PNG charts for attack path Pareto analysis.
Uses run_pareto() from attack_path_pareto_analysis.py; outputs to Shared-Outputs/attack-path-pareto/.
Non-interactive (Agg backend). Requires: matplotlib.
"""
from __future__ import annotations

import sys
from pathlib import Path

# Ensure we can import from same directory
_SCRIPT_DIR = Path(__file__).resolve().parent
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from attack_path_pareto_analysis import run_pareto


OUTPUT_DIR = Path(__file__).resolve().parent.parent / "Shared-Outputs" / "attack-path-pareto"
CSV_PATH = Path.home() / "Downloads" / "Sample_Attack_Path_2026_02_25T18_28_00Z.csv"


def _ensure_output_dir():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def save_fig(outpath: Path, dpi: int = 150):
    plt.savefig(outpath, dpi=dpi, bbox_inches="tight")
    plt.close()


def plot_pareto_chart(data: dict) -> Path:
    """Pareto: bars (count by category, descending) + line (cumulative %)."""
    cum = data["cumulative"]
    if not cum:
        fig, ax = plt.subplots(figsize=(8, 5))
        ax.set_title("Attack Path Pareto (80/20)")
        outpath = OUTPUT_DIR / "pareto_chart.png"
        save_fig(outpath)
        return outpath

    categories = [x["category"] for x in cum]
    counts = [x["count"] for x in cum]
    cum_pct = [x["cum_pct"] for x in cum]
    x_pos = np.arange(len(categories))

    fig, ax1 = plt.subplots(figsize=(10, 6))
    bars = ax1.bar(x_pos, counts, color="steelblue", alpha=0.8, label="Issue count")
    ax1.set_xlabel("Category")
    ax1.set_ylabel("Issue count", color="steelblue")
    ax1.set_xticks(x_pos)
    ax1.set_xticklabels(categories, rotation=45, ha="right")
    ax1.tick_params(axis="y", labelcolor="steelblue")

    ax2 = ax1.twinx()
    ax2.plot(x_pos, cum_pct, color="coral", marker="o", markersize=4, linewidth=2, label="Cumulative %")
    ax2.set_ylabel("Cumulative %", color="coral")
    ax2.set_ylim(0, 105)
    ax2.tick_params(axis="y", labelcolor="coral")
    ax2.axhline(y=80, color="gray", linestyle="--", alpha=0.7)

    ax1.set_title("Attack Path Pareto (80/20)")
    fig.legend(loc="upper right", bbox_to_anchor=(0.88, 0.88))
    outpath = OUTPUT_DIR / "pareto_chart.png"
    save_fig(outpath)
    return outpath


def plot_category_bar_chart(data: dict) -> Path:
    """Horizontal bar chart: issue count by category (category names on left)."""
    categories = data.get("categories") or {}
    if not categories:
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.set_title("Issues by Category")
        outpath = OUTPUT_DIR / "category_bar_chart.png"
        save_fig(outpath)
        return outpath

    names = list(categories.keys())
    counts = list(categories.values())
    y_pos = np.arange(len(names))[::-1]

    fig, ax = plt.subplots(figsize=(9, max(5, len(names) * 0.35)))
    ax.barh(y_pos, counts, color="steelblue", alpha=0.8)
    ax.set_yticks(y_pos)
    ax.set_yticklabels(names, fontsize=9)
    ax.set_xlabel("Issue count")
    ax.set_title("Issues by Category")
    outpath = OUTPUT_DIR / "category_bar_chart.png"
    save_fig(outpath)
    return outpath


def plot_platform_severity_chart(data: dict) -> Path:
    """Breakdown by Platform and Severity (stacked bar or two subplots)."""
    platform = data.get("platform") or {}
    severity = data.get("severity") or {}

    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    if platform:
        ax = axes[0]
        labels = list(platform.keys())
        sizes = list(platform.values())
        colors = plt.cm.Set3(np.linspace(0, 1, len(labels)))
        ax.pie(sizes, labels=labels, autopct="%1.1f%%", colors=colors, startangle=90)
        ax.set_title("Issues by Platform")
    else:
        axes[0].set_title("Issues by Platform")
        axes[0].text(0.5, 0.5, "No platform data", ha="center", va="center")

    if severity:
        ax = axes[1]
        labels = list(severity.keys())
        sizes = list(severity.values())
        colors = plt.cm.Set2(np.linspace(0, 1, len(labels)))
        ax.pie(sizes, labels=labels, autopct="%1.1f%%", colors=colors, startangle=90)
        ax.set_title("Issues by Severity")
    else:
        axes[1].set_title("Issues by Severity")
        axes[1].text(0.5, 0.5, "No severity data", ha="center", va="center")

    fig.suptitle("By Platform and Severity", fontsize=12, y=1.02)
    outpath = OUTPUT_DIR / "platform_severity_chart.png"
    save_fig(outpath)
    return outpath


def main():
    csv_path = sys.argv[1] if len(sys.argv) > 1 else CSV_PATH
    if not Path(csv_path).exists():
        print(f"Error: CSV not found: {csv_path}", file=sys.stderr)
        return 1

    _ensure_output_dir()
    data = run_pareto(csv_path)
    if data.get("error"):
        print(data["error"], file=sys.stderr)
        return 2

    paths = []
    paths.append(plot_pareto_chart(data))
    paths.append(plot_category_bar_chart(data))
    paths.append(plot_platform_severity_chart(data))

    for p in paths:
        print(p)
    return 0


if __name__ == "__main__":
    sys.exit(main() or 0)
