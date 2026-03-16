#!/usr/bin/env python3
"""
JARVIS Framework — Findings Age Tracker

Tracks when each unique finding was first seen, providing the "Age" dimension
for the CISO vulnerability dashboard.

Storage:     Shared-Outputs/findings-age-db.jsonl (append-only JSONL)
Fingerprint: SHA256(tool:rule_id/cve_id:file_path:line)
             For SCA: SHA256(tool:cve_id:package@version)

Rule 6 compliance: Age is only reported when fingerprint is in DB.
New findings report "first seen: today (new this scan)" — never asserts age without data.

Usage:
  python3 Automation/findings_age_tracker.py --artifacts-dir /path/to/artifacts --repo owner/repo
  python3 Automation/findings_age_tracker.py --stats
"""

import hashlib
import json
import logging
import sys
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional

JARVIS_ROOT = Path(__file__).resolve().parent.parent
AGE_DB_PATH = JARVIS_ROOT / "Shared-Outputs" / "findings-age-db.jsonl"


@dataclass
class FindingRecord:
    fingerprint: str
    first_seen: str       # ISO 8601 UTC with trailing Z
    repo: str
    tool: str
    cve_id: str = ""
    rule_id: str = ""
    package: str = ""
    file_path: str = ""
    line: int = 0


@dataclass
class Finding:
    tool: str
    rule_id: str
    cve_id: str
    file_path: str
    line: int
    package: str = ""
    version: str = ""
    severity: str = ""
    description: str = ""


def compute_fingerprint(tool: str, identifier: str, file_path: str, line: int = 0) -> str:
    """Compute SHA256 fingerprint for a SAST/secret/misconfig finding."""
    raw = f"{tool}:{identifier}:{file_path}:{line}"
    return hashlib.sha256(raw.encode()).hexdigest()


def compute_sca_fingerprint(tool: str, cve_id: str, package: str, version: str) -> str:
    """Compute SHA256 fingerprint for an SCA finding (CVE + package + version)."""
    raw = f"{tool}:{cve_id}:{package}@{version}"
    return hashlib.sha256(raw.encode()).hexdigest()


def get_finding_fingerprint(finding: "Finding") -> str:
    """Compute the canonical fingerprint for a Finding."""
    if finding.cve_id and finding.package:
        return compute_sca_fingerprint(finding.tool, finding.cve_id, finding.package, finding.version)
    elif finding.cve_id:
        return compute_fingerprint(finding.tool, finding.cve_id, finding.file_path, finding.line)
    else:
        return compute_fingerprint(finding.tool, finding.rule_id, finding.file_path, finding.line)


class FindingsAgeTracker:
    """JSONL-backed fingerprint store for first-seen dates.

    Thread-safety: NOT thread-safe. Use one instance per process/thread.
    """

    def __init__(self, db_path: Path = AGE_DB_PATH):
        self.db_path = Path(db_path)
        self._cache: Dict[str, FindingRecord] = {}
        self._loaded = False

    def _ensure_loaded(self) -> None:
        if not self._loaded:
            self._load()

    def _load(self) -> None:
        """Load JSONL database into memory cache."""
        self._cache = {}
        if not self.db_path.exists():
            self._loaded = True
            return
        try:
            for line_num, raw_line in enumerate(self.db_path.read_text().splitlines(), 1):
                line = raw_line.strip()
                if not line:
                    continue
                try:
                    record_dict = json.loads(line)
                    fp = record_dict.get("fingerprint", "")
                    if fp:
                        self._cache[fp] = FindingRecord(**record_dict)
                except (json.JSONDecodeError, TypeError) as exc:
                    log.warning(f"Skipping malformed line {line_num} in age-db: {exc}")
        except OSError as exc:
            log.error(f"Could not load age DB from {self.db_path}: {exc}")
        self._loaded = True
        log.debug(f"Loaded {len(self._cache)} records from {self.db_path}")

    def get_or_set_first_seen(
        self,
        fingerprint: str,
        repo: str,
        scan_date: Optional[datetime] = None,
        tool: str = "",
        cve_id: str = "",
        rule_id: str = "",
        package: str = "",
        file_path: str = "",
        line: int = 0,
    ) -> datetime:
        """Idempotent — returns existing first-seen date or records scan_date as first-seen.

        Rule 6: Only returns a date that is definitively in the DB.
        """
        self._ensure_loaded()

        if fingerprint in self._cache:
            record = self._cache[fingerprint]
            ts = record.first_seen.rstrip("Z")
            return datetime.fromisoformat(ts).replace(tzinfo=timezone.utc)

        if scan_date is None:
            scan_date = datetime.now(timezone.utc)

        iso_ts = scan_date.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
        record = FindingRecord(
            fingerprint=fingerprint,
            first_seen=iso_ts,
            repo=repo,
            tool=tool,
            cve_id=cve_id,
            rule_id=rule_id,
            package=package,
            file_path=file_path,
            line=line,
        )
        self._cache[fingerprint] = record
        self._append_record(record)
        return scan_date

    def get_age_days(self, fingerprint: str) -> Optional[int]:
        """Return age in days since first seen, or None if not in DB.

        Rule 6: Returns None for new findings — never asserts age without evidence.
        """
        self._ensure_loaded()
        if fingerprint not in self._cache:
            return None
        record = self._cache[fingerprint]
        first_seen = datetime.fromisoformat(record.first_seen.rstrip("Z")).replace(tzinfo=timezone.utc)
        return max(0, (datetime.now(timezone.utc) - first_seen).days)

    def get_first_seen(self, fingerprint: str) -> Optional[datetime]:
        """Return first-seen datetime, or None if not in DB."""
        self._ensure_loaded()
        if fingerprint not in self._cache:
            return None
        record = self._cache[fingerprint]
        return datetime.fromisoformat(record.first_seen.rstrip("Z")).replace(tzinfo=timezone.utc)

    def is_known(self, fingerprint: str) -> bool:
        """Return True if this fingerprint has been seen before."""
        self._ensure_loaded()
        return fingerprint in self._cache

    def get_age_label(self, fingerprint: str, sla_days: int = 45) -> str:
        """Return a Rule 6-compliant age label.

        Examples:
          "first seen: 2026-01-15 (47 days — ⚠️ EXCEEDS 45-day SLA)"
          "first seen: today (new this scan)"
        """
        age = self.get_age_days(fingerprint)
        if age is None:
            return "first seen: today (new this scan)"
        first_seen = self.get_first_seen(fingerprint)
        date_str = first_seen.strftime("%Y-%m-%d") if first_seen else "unknown"
        if age > sla_days:
            return f"first seen: {date_str} ({age} days — ⚠️ EXCEEDS {sla_days}-day SLA)"
        return f"first seen: {date_str} ({age} days)"

    def _append_record(self, record: FindingRecord) -> None:
        """Append a new record to the JSONL file (append-only)."""
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        try:
            with open(self.db_path, "a") as fh:
                fh.write(json.dumps(asdict(record)) + "\n")
        except OSError as exc:
            log.error(f"Could not write to age DB {self.db_path}: {exc}")

    def stats(self) -> dict:
        """Return summary statistics."""
        self._ensure_loaded()
        return {
            "total_tracked": len(self._cache),
            "db_path": str(self.db_path),
        }

    def all_records(self) -> List[FindingRecord]:
        """Return all records in the DB."""
        self._ensure_loaded()
        return list(self._cache.values())


# ---------------------------------------------------------------------------
# Artifact parsing
# ---------------------------------------------------------------------------

def load_findings_from_artifacts(artifacts_dir: Path) -> List[Finding]:
    """Parse trivy.json, semgrep.json, osv-scanner.json, gitleaks.json → List[Finding].

    Returns all findings for fingerprinting and age tracking.
    """
    artifacts_dir = Path(artifacts_dir)
    findings: List[Finding] = []

    # Trivy
    trivy_path = artifacts_dir / "trivy.json"
    if trivy_path.exists():
        try:
            trivy_data = json.loads(trivy_path.read_text())
            for result in trivy_data.get("Results", []):
                target = result.get("Target", "")
                for v in result.get("Vulnerabilities") or []:
                    findings.append(Finding(
                        tool="trivy",
                        rule_id="",
                        cve_id=v.get("VulnerabilityID", ""),
                        file_path=target,
                        line=0,
                        package=v.get("PkgName", ""),
                        version=v.get("InstalledVersion", ""),
                        severity=v.get("Severity", "").lower(),
                        description=v.get("Title", ""),
                    ))
                for m in result.get("Misconfigurations") or []:
                    findings.append(Finding(
                        tool="trivy",
                        rule_id=m.get("ID", ""),
                        cve_id="",
                        file_path=target,
                        line=0,
                        severity=m.get("Severity", "").lower(),
                        description=m.get("Title", ""),
                    ))
        except (json.JSONDecodeError, KeyError) as exc:
            log.warning(f"Could not parse trivy.json: {exc}")

    # Semgrep
    semgrep_path = artifacts_dir / "semgrep.json"
    if semgrep_path.exists():
        try:
            semgrep_data = json.loads(semgrep_path.read_text())
            for r in semgrep_data.get("results", []):
                findings.append(Finding(
                    tool="semgrep",
                    rule_id=r.get("check_id", ""),
                    cve_id="",
                    file_path=r.get("path", ""),
                    line=r.get("start", {}).get("line", 0),
                    severity=r.get("extra", {}).get("severity", "").lower(),
                    description=r.get("extra", {}).get("message", ""),
                ))
        except (json.JSONDecodeError, KeyError) as exc:
            log.warning(f"Could not parse semgrep.json: {exc}")

    # OSV-Scanner
    osv_path = artifacts_dir / "osv-scanner.json"
    if osv_path.exists():
        try:
            osv_data = json.loads(osv_path.read_text())
            for result in osv_data.get("results", []):
                source = result.get("source", {}).get("path", "")
                for pkg_entry in result.get("packages", []):
                    pkg_info = pkg_entry.get("package", {})
                    pkg_name = pkg_info.get("name", "")
                    pkg_version = pkg_info.get("version", "")
                    for group in pkg_entry.get("groups", []):
                        for alias in group.get("ids", []):
                            findings.append(Finding(
                                tool="osv-scanner",
                                rule_id="",
                                cve_id=alias,
                                file_path=source,
                                line=0,
                                package=pkg_name,
                                version=pkg_version,
                            ))
        except (json.JSONDecodeError, KeyError) as exc:
            log.warning(f"Could not parse osv-scanner.json: {exc}")

    # Gitleaks
    gitleaks_path = artifacts_dir / "gitleaks.json"
    if gitleaks_path.exists():
        try:
            raw = json.loads(gitleaks_path.read_text())
            gitleaks_data = raw if isinstance(raw, list) else raw.get("results", [])
            for leak in gitleaks_data:
                findings.append(Finding(
                    tool="gitleaks",
                    rule_id=leak.get("RuleID", ""),
                    cve_id="",
                    file_path=leak.get("File", ""),
                    line=leak.get("StartLine", 0),
                    severity="high",
                    description=leak.get("Description", ""),
                ))
        except (json.JSONDecodeError, KeyError) as exc:
            log.warning(f"Could not parse gitleaks.json: {exc}")

    return findings


def update_age_db_from_artifacts(
    artifacts_dir: Path,
    repo: str,
    scan_date: Optional[datetime] = None,
    db_path: Path = AGE_DB_PATH,
) -> dict:
    """Load findings from artifacts and update the age DB.

    Returns summary: {"new": N, "existing": N, "total": N}
    """
    if scan_date is None:
        scan_date = datetime.now(timezone.utc)

    tracker = FindingsAgeTracker(db_path)
    findings = load_findings_from_artifacts(Path(artifacts_dir))

    new_count = 0
    existing_count = 0

    for finding in findings:
        fp = get_finding_fingerprint(finding)
        was_known = tracker.is_known(fp)
        tracker.get_or_set_first_seen(
            fingerprint=fp,
            repo=repo,
            scan_date=scan_date,
            tool=finding.tool,
            cve_id=finding.cve_id,
            rule_id=finding.rule_id,
            package=finding.package,
            file_path=finding.file_path,
            line=finding.line,
        )
        if was_known:
            existing_count += 1
        else:
            new_count += 1

    log.info(
        f"Age DB updated for {repo}: {new_count} new, {existing_count} existing, "
        f"{len(findings)} total findings"
    )
    return {"new": new_count, "existing": existing_count, "total": len(findings)}


# ---------------------------------------------------------------------------
# Logging setup
# ---------------------------------------------------------------------------

log = logging.getLogger("AgeTracker")


def _setup_logging() -> None:
    logs_dir = JARVIS_ROOT / "logs" / "operations"
    logs_dir.mkdir(parents=True, exist_ok=True)
    date_str = datetime.now().strftime("%Y%m%d")
    log_file = logs_dir / f"findings-age-tracker-{date_str}.log"
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - AgeTracker - %(levelname)s - %(message)s",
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
        description="JARVIS Findings Age Tracker — update age DB from scan artifacts"
    )
    parser.add_argument("--artifacts-dir", help="Path to scan artifacts directory")
    parser.add_argument("--repo", help="Repository identifier (owner/repo)")
    parser.add_argument(
        "--db-path",
        help=f"Path to age DB JSONL (default: {AGE_DB_PATH})",
    )
    parser.add_argument("--stats", action="store_true", help="Print DB stats and exit")
    args = parser.parse_args()

    db_path = Path(args.db_path) if args.db_path else AGE_DB_PATH
    tracker = FindingsAgeTracker(db_path)

    if args.stats:
        print(json.dumps(tracker.stats(), indent=2))
        return

    if not args.artifacts_dir or not args.repo:
        parser.error("--artifacts-dir and --repo are required (unless --stats)")

    result = update_age_db_from_artifacts(
        artifacts_dir=Path(args.artifacts_dir),
        repo=args.repo,
        db_path=db_path,
    )
    print(
        f"Age DB updated: {result['new']} new, {result['existing']} existing, "
        f"{result['total']} total findings tracked"
    )


if __name__ == "__main__":
    main()
