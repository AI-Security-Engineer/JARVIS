#!/usr/bin/env python3
"""
JARVIS Framework — CSV/XLSX Repository Importer

Converts a stakeholder spreadsheet of GitHub repos into a validated
repo-manifest JSON consumed by batch_assess_from_manifest.py.

Supports flexible column-mapping via YAML config (csv-column-map.yaml)
so you never need to reformat your existing spreadsheet.

Usage:
  python3 Automation/import_repos_from_csv.py \\
    --input my-repos.csv \\
    --output repo-manifest-20260221-1430.json

  python3 Automation/import_repos_from_csv.py \\
    --input my-repos.xlsx \\
    --column-map config/csv-column-map.yaml \\
    --output ~/manifest.json

Output schema (repo-manifest-{YYYYMMDD-HHMM}.json):
  {
    "generated": "ISO timestamp",
    "source_csv": "path/to/input",
    "total_repos": N,
    "external_facing_count": N,
    "repos": [{
      "repo": "owner/repo",
      "external_facing": true,
      "asset_context": "Customer API",
      "team": "payments",
      "environment": "production",
      "priority_override": null
    }]
  }
"""

import csv
import json
import logging
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

try:
    import yaml
    HAS_YAML = True
except ImportError:
    HAS_YAML = False

try:
    import openpyxl
    HAS_OPENPYXL = True
except ImportError:
    HAS_OPENPYXL = False

JARVIS_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_COLUMN_MAP_PATH = JARVIS_ROOT / "config" / "csv-column-map.yaml"
REPO_PATTERN = re.compile(r"^[\w.\-]+/[\w.\-]+$")

log = logging.getLogger("CSVImport")


# ---------------------------------------------------------------------------
# Default column map (used when no YAML config provided)
# ---------------------------------------------------------------------------

DEFAULT_COLUMN_MAP: Dict[str, Any] = {
    "column_map": {
        "repo": "repo",
        "external_facing": "external_facing",
        "asset_context": "asset_context",
        "team": "team",
        "environment": "environment",
        "priority_override": None,
    },
    "bool_true_values": ["yes", "true", "1", "y", "external"],
    "bool_false_values": ["no", "false", "0", "n", "internal"],
}


# ---------------------------------------------------------------------------
# Custom exceptions
# ---------------------------------------------------------------------------

class ValidationError(ValueError):
    """Raised when a row fails validation."""
    def __init__(self, message: str, row_number: int, column: str = ""):
        self.row_number = row_number
        self.column = column
        super().__init__(f"Row {row_number}" + (f", column '{column}'" if column else "") + f": {message}")


# ---------------------------------------------------------------------------
# Config loading
# ---------------------------------------------------------------------------

def load_column_map(config_path: Optional[Path] = None) -> Dict[str, Any]:
    """Load column map config from YAML, falling back to defaults."""
    if config_path is None:
        config_path = DEFAULT_COLUMN_MAP_PATH

    if config_path.exists():
        if not HAS_YAML:
            log.warning("PyYAML not installed; falling back to default column map.")
            return DEFAULT_COLUMN_MAP
        try:
            with open(config_path) as fh:
                loaded = yaml.safe_load(fh)
            if isinstance(loaded, dict):
                # Merge with defaults to fill missing keys
                merged = dict(DEFAULT_COLUMN_MAP)
                merged.update({k: v for k, v in loaded.items() if v is not None})
                if "column_map" in loaded:
                    merged["column_map"] = dict(DEFAULT_COLUMN_MAP["column_map"])
                    merged["column_map"].update(loaded["column_map"])
                log.info(f"Loaded column map from {config_path}")
                return merged
        except Exception as exc:
            log.warning(f"Could not parse column map at {config_path}: {exc}. Using defaults.")

    log.info("Using default column map (no config file found)")
    return DEFAULT_COLUMN_MAP


# ---------------------------------------------------------------------------
# CSV / XLSX reading
# ---------------------------------------------------------------------------

def _read_csv(path: Path) -> Tuple[List[str], List[Dict[str, str]]]:
    """Return (headers, rows) from a CSV file."""
    with open(path, newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        headers = list(reader.fieldnames or [])
        rows = [dict(row) for row in reader]
    return headers, rows


def _read_xlsx(path: Path) -> Tuple[List[str], List[Dict[str, str]]]:
    """Return (headers, rows) from the first sheet of an XLSX file."""
    if not HAS_OPENPYXL:
        raise ImportError("openpyxl is required for XLSX support: pip install openpyxl")
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    ws = wb.active
    rows_iter = ws.iter_rows(values_only=True)
    try:
        header_row = next(rows_iter)
    except StopIteration:
        return [], []
    headers = [str(h).strip() if h is not None else "" for h in header_row]
    rows = []
    for raw_row in rows_iter:
        row_dict = {}
        for i, val in enumerate(raw_row):
            if i < len(headers):
                row_dict[headers[i]] = str(val).strip() if val is not None else ""
        rows.append(row_dict)
    wb.close()
    return headers, rows


def read_input_file(path: Path) -> Tuple[List[str], List[Dict[str, str]]]:
    """Auto-detect CSV vs XLSX and return (headers, rows)."""
    suffix = path.suffix.lower()
    if suffix in (".xlsx", ".xls"):
        return _read_xlsx(path)
    return _read_csv(path)


# ---------------------------------------------------------------------------
# Validation helpers
# ---------------------------------------------------------------------------

def _resolve_column(row: Dict[str, str], col_name: Optional[str], headers: List[str]) -> Optional[str]:
    """Return the value from row for a configured column name, or None if not configured."""
    if col_name is None:
        return None
    # Case-insensitive header lookup
    for h in headers:
        if h.strip().lower() == col_name.strip().lower():
            return row.get(h, "").strip()
    return None


def _parse_bool(value: str, true_vals: List[str], false_vals: List[str], row_num: int) -> bool:
    """Parse external_facing value to bool using config-defined true/false lists.

    Handles YAML-loaded values that may be Python booleans or integers (e.g., YAML
    interprets 'true' as True and '1' as 1) by normalising to lowercase strings.
    """
    lowered = str(value).lower().strip()
    if lowered in [str(v).lower() for v in true_vals]:
        return True
    if lowered in [str(v).lower() for v in false_vals]:
        return False
    raise ValidationError(
        f"Cannot interpret '{value}' as external_facing boolean. "
        f"Accepted true values: {true_vals}. Accepted false values: {false_vals}.",
        row_num,
        "external_facing",
    )


def validate_row(
    row: Dict[str, str],
    headers: List[str],
    col_map: Dict[str, Any],
    row_num: int,
) -> Dict[str, Any]:
    """Validate a single row and return the normalised record.

    Raises ValidationError on invalid data — never silently drops rows.
    """
    column_map = col_map["column_map"]
    true_vals = col_map["bool_true_values"]
    false_vals = col_map["bool_false_values"]

    # Required: repo
    repo_col = column_map.get("repo", "repo")
    repo_val = _resolve_column(row, repo_col, headers)
    if not repo_val:
        raise ValidationError(
            f"Missing required column '{repo_col}' (maps to 'repo'). "
            f"Check your column map config.",
            row_num,
            "repo",
        )
    repo_val = repo_val.strip()
    if not REPO_PATTERN.match(repo_val):
        raise ValidationError(
            f"Invalid repo format '{repo_val}'. Expected 'owner/repo' pattern (^[\\w.-]+/[\\w.-]+$).",
            row_num,
            "repo",
        )

    # Required: external_facing
    ef_col = column_map.get("external_facing", "external_facing")
    ef_val = _resolve_column(row, ef_col, headers)
    if ef_val is None or ef_val == "":
        raise ValidationError(
            f"Missing required column '{ef_col}' (maps to 'external_facing'). "
            f"Check your column map config.",
            row_num,
            "external_facing",
        )
    external_facing = _parse_bool(ef_val, true_vals, false_vals, row_num)

    # Optional fields
    asset_context = _resolve_column(row, column_map.get("asset_context"), headers) or ""
    team = _resolve_column(row, column_map.get("team"), headers) or ""
    environment = _resolve_column(row, column_map.get("environment"), headers) or ""
    priority_raw = _resolve_column(row, column_map.get("priority_override"), headers)
    priority_override = priority_raw if priority_raw else None

    return {
        "repo": repo_val,
        "external_facing": external_facing,
        "asset_context": asset_context,
        "team": team,
        "environment": environment,
        "priority_override": priority_override,
    }


# ---------------------------------------------------------------------------
# Main import logic
# ---------------------------------------------------------------------------

def import_repos(
    input_path: Path,
    column_map_path: Optional[Path] = None,
    output_path: Optional[Path] = None,
) -> dict:
    """Import repos from CSV/XLSX → validated manifest dict.

    Args:
        input_path: Path to .csv or .xlsx file
        column_map_path: Optional path to csv-column-map.yaml
        output_path: Optional output path (default: auto-generated name)

    Returns:
        The manifest dict (also written to output_path).
    """
    input_path = Path(input_path).resolve()
    if not input_path.exists():
        raise FileNotFoundError(f"Input file not found: {input_path}")

    col_map = load_column_map(column_map_path)
    log.info(f"Reading {input_path}")
    headers, rows = read_input_file(input_path)

    if not rows:
        log.warning(f"Input file {input_path} contains no data rows")

    seen_repos: Dict[str, int] = {}   # repo → first row number (for dedup)
    validated: List[Dict] = []
    errors: List[str] = []

    for row_num, row in enumerate(rows, 2):  # 2 because row 1 is the header
        # Skip completely blank rows
        if not any(v.strip() for v in row.values() if isinstance(v, str)):
            continue
        try:
            record = validate_row(row, headers, col_map, row_num)
        except ValidationError as exc:
            log.error(str(exc))
            errors.append(str(exc))
            continue

        repo_key = record["repo"].lower()
        if repo_key in seen_repos:
            log.warning(
                f"Duplicate repo '{record['repo']}' at row {row_num} "
                f"(first seen at row {seen_repos[repo_key]}) — skipped"
            )
            continue

        seen_repos[repo_key] = row_num
        validated.append(record)

    if errors:
        error_summary = "\n  ".join(errors)
        log.error(f"{len(errors)} validation error(s):\n  {error_summary}")
        raise SystemExit(
            f"\nImport failed with {len(errors)} validation error(s). "
            f"Fix the rows above and retry.\n"
        )

    external_count = sum(1 for r in validated if r["external_facing"])

    manifest = {
        "generated": datetime.utcnow().isoformat() + "Z",
        "source_csv": str(input_path),
        "total_repos": len(validated),
        "external_facing_count": external_count,
        "repos": validated,
    }

    # Determine output path
    if output_path is None:
        date_str = datetime.now().strftime("%Y%m%d-%H%M")
        output_path = Path(f"repo-manifest-{date_str}.json")
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(manifest, indent=2))

    log.info(
        f"Manifest written: {output_path} "
        f"({len(validated)} repos, {external_count} external-facing)"
    )
    return manifest


# ---------------------------------------------------------------------------
# Logging setup
# ---------------------------------------------------------------------------

def _setup_logging() -> None:
    logs_dir = JARVIS_ROOT / "logs" / "operations"
    logs_dir.mkdir(parents=True, exist_ok=True)
    date_str = datetime.now().strftime("%Y%m%d")
    log_file = logs_dir / f"csv-import-{date_str}.log"
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - CSVImport - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler(sys.stdout),
        ],
    )


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main() -> None:
    import argparse

    _setup_logging()

    parser = argparse.ArgumentParser(
        description="JARVIS CSV/XLSX → Repo Manifest Importer"
    )
    parser.add_argument("--input", required=True, metavar="FILE",
                        help="Input CSV or XLSX file")
    parser.add_argument("--column-map", metavar="YAML",
                        help=f"Column map config (default: {DEFAULT_COLUMN_MAP_PATH})")
    parser.add_argument("--output", metavar="JSON",
                        help="Output manifest path (default: repo-manifest-{date}.json)")
    args = parser.parse_args()

    col_map_path = Path(args.column_map) if args.column_map else None
    out_path = Path(args.output) if args.output else None

    manifest = import_repos(
        input_path=Path(args.input),
        column_map_path=col_map_path,
        output_path=out_path,
    )
    print(
        f"\nDone: {manifest['total_repos']} repos imported "
        f"({manifest['external_facing_count']} external-facing)"
    )
    print(f"Manifest: {manifest.get('_output_path', args.output or 'repo-manifest-*.json')}")


if __name__ == "__main__":
    main()
