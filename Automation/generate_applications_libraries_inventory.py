#!/usr/bin/env python3
"""
JARVIS: Generate Applications and Libraries inventory (Excel + optional JSON).

Uses existing patterns: discovery output (multi-platform-repo-discovery.py) and
SBOM artifacts (sbom.syft.cyclonedx.json). Produces M365-compatible Excel with
Applications sheet (from discovery) and Libraries sheet (from aggregated SBOMs).

Usage:
  # After discovery: Applications only
  python3 Automation/generate_applications_libraries_inventory.py \\
    --inventory Shared-Outputs/repository-inventory-2026-03-02.json \\
    --output Shared-Outputs/applications-libraries-inventory-2026-03-02.xlsx

  # Add Libraries from existing scan artifacts (multiple bases allowed)
  python3 Automation/generate_applications_libraries_inventory.py \\
    --inventory Shared-Outputs/repository-inventory-2026-03-02.json \\
    --output Shared-Outputs/applications-libraries-inventory-2026-03-02.xlsx \\
    --include-libraries --artifacts-base ~/Cursor_Projects/Projects --artifacts-base Shared-Outputs

  # Libraries only (from existing SBOMs)
  python3 Automation/generate_applications_libraries_inventory.py \\
    --output Shared-Outputs/libraries-inventory.xlsx \\
    --libraries-only --artifacts-base ~/Cursor_Projects/JARVIS/Shared-Outputs
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from datetime import datetime, timezone

JARVIS_ROOT = Path(__file__).resolve().parent.parent


def _load_inventory(path: Path) -> dict:
    """Load discovery output (JSON or YAML)."""
    raw = path.read_text(encoding="utf-8")
    if path.suffix in (".json",):
        return json.loads(raw)
    if path.suffix in (".yaml", ".yml"):
        try:
            import yaml
            return yaml.safe_load(raw)
        except ImportError:
            raise RuntimeError("PyYAML required for YAML inventory: pip install pyyaml")
    raise ValueError(f"Unsupported inventory format: {path.suffix}")


def _applications_from_inventory(data: dict) -> list[dict]:
    """Extract application rows from discovery structure."""
    repos = data.get("repositories") or data.get("repos") or []
    rows = []
    for r in repos:
        if isinstance(r, dict):
            rows.append({
                "organization": r.get("organization", ""),
                "name": r.get("name", ""),
                "full_name": f"{r.get('organization', '')}/{r.get('name', '')}".strip("/"),
                "url": r.get("url", ""),
                "language": r.get("language") or "",
                "default_branch": r.get("default_branch") or "",
                "last_updated": r.get("last_updated") or "",
                "visibility": r.get("visibility") or "",
                "discovered_at": r.get("discovered_at") or "",
            })
    return rows


def _find_sbom_artifacts(artifacts_base: Path) -> list[tuple[Path, str]]:
    """Return list of (sbom_path, repo_identifier)."""
    found = []
    # security-scan-repos/<org-repo>/artifacts/sbom.syft.cyclonedx.json
    for sbom in artifacts_base.rglob("artifacts/sbom.syft.cyclonedx.json"):
        try:
            repo_dir = sbom.parent.parent
            repo_id = repo_dir.name
            found.append((sbom, repo_id))
        except Exception:
            continue
    for sbom in artifacts_base.rglob("artifacts/sbom.cyclonedx.json"):
        try:
            repo_dir = sbom.parent.parent
            repo_id = repo_dir.name
            if (sbom, repo_id) not in [(p, rid) for p, rid in found]:
                found.append((sbom, repo_id))
        except Exception:
            continue
    # scan-results/sbom.syft.cyclonedx.json (assessment project layout)
    for sbom in artifacts_base.rglob("scan-results/sbom.syft.cyclonedx.json"):
        try:
            proj = sbom.parent.parent.name
            if proj.endswith("-Security-Assessment"):
                repo_id = proj.replace("-Security-Assessment", "").replace("DFH-", "dfh-digital-insight-")
            else:
                repo_id = proj
            if (sbom, repo_id) not in [(p, rid) for p, rid in found]:
                found.append((sbom, repo_id))
        except Exception:
            continue
    for sbom in artifacts_base.rglob("scan-results/sbom.cyclonedx.json"):
        try:
            proj = sbom.parent.parent.name
            if proj.endswith("-Security-Assessment"):
                repo_id = proj.replace("-Security-Assessment", "").replace("DFH-", "dfh-digital-insight-")
            else:
                repo_id = proj
            if (sbom, repo_id) not in [(p, rid) for p, rid in found]:
                found.append((sbom, repo_id))
        except Exception:
            continue
    return found


def _libraries_from_sboms(sbom_paths: list[tuple[Path, str]]) -> list[dict]:
    """Extract library rows from SBOM CycloneDX components."""
    rows = []
    seen = set()
    for sbom_path, repo_id in sbom_paths:
        try:
            data = json.loads(sbom_path.read_text(encoding="utf-8"))
        except Exception:
            continue
        components = data.get("components") or []
        for comp in components:
            name = comp.get("name") or ""
            version = comp.get("version") or ""
            purl = comp.get("purl") or ""
            ctype = comp.get("type") or ""
            key = (repo_id, name, version)
            if key in seen:
                continue
            seen.add(key)
            rows.append({
                "repo_id": repo_id,
                "package_name": name,
                "version": version,
                "purl": purl,
                "type": ctype,
            })
    return rows


def _run_query(args) -> int:
    """Find and print repos that contain the given package name (substring match on name/purl)."""
    bases = args.artifacts_bases or [JARVIS_ROOT / "Shared-Outputs"]
    sbom_list = []
    for ab in bases:
        ab = Path(ab).expanduser()
        if not ab.is_absolute():
            ab = (JARVIS_ROOT / ab).resolve()
        if ab.exists():
            sbom_list.extend(_find_sbom_artifacts(ab))
    q = args.query.strip().lower()
    results = []
    for sbom_path, repo_id in sbom_list:
        try:
            data = json.loads(sbom_path.read_text())
        except Exception:
            continue
        for c in data.get("components") or []:
            name = (c.get("name") or "").lower()
            purl = (c.get("purl") or "").lower()
            if q in name or q in purl:
                results.append((repo_id, c.get("version") or "?", c.get("group") or "", c.get("name") or ""))
                break
    seen = set()
    for repo_id, ver, group, name in results:
        k = (repo_id, ver)
        if k not in seen:
            seen.add(k)
            print(f"{repo_id}\t{ver}\t{group}/{name}" if group else f"{repo_id}\t{ver}\t{name}")
    print(f"\nTotal repos with '{args.query}': {len(set(r[0] for r in results))}")
    return 0


def _write_excel(applications: list[dict], libraries: list[dict], out_path: Path) -> None:
    """Write M365-compatible Excel (openpyxl)."""
    try:
        import openpyxl
        from openpyxl.styles import Font, PatternFill
        from openpyxl.utils import get_column_letter
    except ImportError:
        print("openpyxl required: pip install openpyxl", file=sys.stderr)
        raise
    wb = openpyxl.Workbook()
    hfont = Font(bold=True, color="FFFFFF", size=11)
    hfill = PatternFill(start_color="1a237e", fill_type="solid")

    def style_hdr(ws, n):
        for c in range(1, n + 1):
            ws.cell(row=1, column=c).font = hfont
            ws.cell(row=1, column=c).fill = hfill

    # Sheet 1: Applications
    ws_app = wb.active
    ws_app.title = "Applications"
    app_headers = ["organization", "name", "full_name", "url", "language", "default_branch", "last_updated", "visibility", "discovered_at"]
    for ci, h in enumerate(app_headers, 1):
        ws_app.cell(row=1, column=ci, value=h)
    style_hdr(ws_app, len(app_headers))
    for ri, row in enumerate(applications, 2):
        for ci, h in enumerate(app_headers, 1):
            ws_app.cell(row=ri, column=ci, value=row.get(h, ""))
    for ci in range(1, len(app_headers) + 1):
        ws_app.column_dimensions[get_column_letter(ci)].width = 18

    # Sheet 2: Libraries (if any)
    if libraries:
        ws_lib = wb.create_sheet("Libraries")
        lib_headers = ["repo_id", "package_name", "version", "purl", "type"]
        for ci, h in enumerate(lib_headers, 1):
            ws_lib.cell(row=1, column=ci, value=h)
        style_hdr(ws_lib, len(lib_headers))
        for ri, row in enumerate(libraries, 2):
            for ci, h in enumerate(lib_headers, 1):
                ws_lib.cell(row=ri, column=ci, value=row.get(h, ""))
        for ci in range(1, len(lib_headers) + 1):
            ws_lib.column_dimensions[get_column_letter(ci)].width = 24
    else:
        ws_lib = wb.create_sheet("Libraries")
        ws_lib.cell(row=1, column=1, value="(No SBOM artifacts found; run scans to populate)")

    wb.properties.title = "JARVIS Applications and Libraries Inventory"
    wb.properties.subject = f"Generated {datetime.now(timezone.utc).isoformat()}"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(out_path)


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate Applications and Libraries inventory Excel")
    parser.add_argument("--inventory", type=Path, help="Discovery output JSON or YAML")
    parser.add_argument("--output", type=Path, default=JARVIS_ROOT / "Shared-Outputs" / "applications-libraries-inventory.xlsx", help="Output Excel path")
    parser.add_argument("--include-libraries", action="store_true", help="Scan for SBOMs and add Libraries sheet")
    parser.add_argument("--libraries-only", action="store_true", help="Only Libraries sheet (no inventory file needed)")
    parser.add_argument("--artifacts-base", type=Path, action="append", dest="artifacts_bases", help="Base path(s) to scan for .../artifacts/sbom.*.json (can repeat)")
    parser.add_argument("--json-out", type=Path, help="Also write JSON summary to this path")
    parser.add_argument("--query", type=str, help="Print repos that contain this package (e.g. jackson-databind); no Excel written")
    args = parser.parse_args()

    if args.query:
        return _run_query(args)

    applications = []
    if not args.libraries_only and args.inventory and args.inventory.exists():
        data = _load_inventory(args.inventory)
        applications = _applications_from_inventory(data)
        print(f"Applications: {len(applications)} from {args.inventory}")
    elif not args.libraries_only:
        if args.inventory and not args.inventory.exists():
            print(f"Warning: inventory not found: {args.inventory}", file=sys.stderr)
        print("Applications: 0 (no inventory or --libraries-only)")

    libraries = []
    if args.include_libraries or args.libraries_only:
        bases = args.artifacts_bases or [JARVIS_ROOT / "Shared-Outputs"]
        sbom_list = []
        for ab in bases:
            ab = Path(ab).expanduser()
            if not ab.is_absolute():
                ab = (JARVIS_ROOT / ab).resolve()
            if ab.exists():
                sbom_list.extend(_find_sbom_artifacts(ab))
        libraries = _libraries_from_sboms(sbom_list)
        print(f"Libraries: {len(libraries)} from {len(sbom_list)} SBOM(s)")

    _write_excel(applications, libraries, args.output)
    print(f"Excel: {args.output}")

    if args.json_out:
        summary = {
            "generated": datetime.now(timezone.utc).isoformat(),
            "applications_count": len(applications),
            "libraries_count": len(libraries),
            "applications_sample": applications[:5],
            "libraries_sample": libraries[:5],
        }
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(summary, indent=2), encoding="utf-8")
        print(f"JSON: {args.json_out}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
