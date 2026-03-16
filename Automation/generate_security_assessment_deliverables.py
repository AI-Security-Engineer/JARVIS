#!/usr/bin/env python3
"""
JARVIS: Security Assessment Deliverables Generator (M365 DOCX + Excel).

Consolidates findings from all pipeline tools (Semgrep, Trivy, OSV-Scanner, Grype if present)
and writes:
  - Comprehensive report (Markdown → DOCX via convert_all_md_to_word_with_mermaid for high-res diagram embedding per JARVIS Rule 07) with tool breakdown
    and cross-tool correlation analysis to validate findings.
  - Deliverables Excel (M365-compatible) with Summary, per-tool sheets, and a Correlations
    sheet listing findings confirmed by two or more tools (Trivy, OSV-Scanner, Grype).

Usage:
  python3 Automation/generate_security_assessment_deliverables.py --project-dir ~/Cursor_Projects/Projects/My-Assessment
  python3 Automation/generate_security_assessment_deliverables.py --artifacts-base Shared-Outputs/security-scan-repos --output-dir ./deliverables

Expects either:
  - project-dir containing security-scan-repos/<owner>-<repo>/artifacts/ with semgrep.json, trivy.json, osv-scanner.json
  - or artifacts-base with the same structure; output-dir for generated files.

References: .cursor/rules/08-appsec-pipeline-and-risk-acceptance.md
"""

import argparse
import json
import sys
from pathlib import Path
from datetime import datetime
from collections import defaultdict
from typing import Dict, List, Any, Optional, Tuple

JARVIS_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(JARVIS_ROOT))
from Automation.severity_mapping import normalize_semgrep, normalize_sca, max_severity


def _normalize_vuln_id(vid: str) -> str:
    """Normalize CVE/GHSA/GO/RUSTSEC etc. for correlation."""
    if not vid or not isinstance(vid, str):
        return ""
    return vid.strip().upper()


def _pkg_key(name: str, version: str) -> str:
    return f"{name or '?'}@{version or '?'}"


def _osv_severity_from_score(score_str: str) -> str:
    """Map OSV/CVSS score string (e.g. '6.5') to normalized severity for display."""
    if not score_str:
        return "LOW"
    try:
        s = float(score_str)
        if s >= 9.0:
            return "CRITICAL"
        if s >= 7.0:
            return "HIGH"
        if s >= 4.0:
            return "MEDIUM"
        return "LOW"
    except (TypeError, ValueError):
        return "LOW"


def _osv_severity_from_vuln(v: Dict[str, Any]) -> str:
    """Extract severity from OSV vulnerability object (severity array or database_specific)."""
    # Top-level severity array: [{"type": "CVSS_V3", "score": "7.5"}]
    for sev in v.get("severity") or []:
        if isinstance(sev, dict) and sev.get("score") is not None:
            return _osv_severity_from_score(str(sev.get("score", "")))
    # database_specific.severity (some advisories)
    db = v.get("database_specific") or {}
    if isinstance(db, dict) and db.get("severity"):
        return _osv_severity_from_score(str(db["severity"]))
    return "LOW"


def _extract_osv_fix_from_vuln(v: Dict[str, Any]) -> Tuple[str, str]:
    """Extract fixed version and URL from OSV vulnerability object (Tier 1 enrichment)."""
    fixed_ver = ""
    url = ""
    # database_specific often has fixed version by ecosystem
    db = v.get("database_specific") or {}
    if isinstance(db, dict):
        fixed_ver = db.get("fixed") or db.get("fixed_version") or ""
    # affected[].ranges[].events can have "fixed": "1.2.3"
    for aff in v.get("affected", []) or []:
        if fixed_ver:
            break
        for r in aff.get("ranges", []) or []:
            for ev in r.get("events", []) or []:
                if isinstance(ev, dict) and ev.get("fixed"):
                    fixed_ver = ev.get("fixed", "")
                    break
    # references or url
    refs = v.get("references") or []
    if refs and isinstance(refs[0], dict):
        url = (refs[0].get("url") or "")[:300]
    return (fixed_ver or "", url)


def load_artifacts_from_dir(artifacts_dir: Path, repo_name: str) -> Dict[str, Any]:
    """Load semgrep, trivy, osv-scanner, grype, gitleaks, hadolint from one repo's artifacts dir (all applicable JARVIS tools)."""
    out = {
        "repo": repo_name,
        "semgrep": [],
        "trivy_vuln": [],
        "trivy_secret": [],
        "trivy_misconfig": [],
        "osv": [],
        "grype": [],
        "gitleaks": [],
        "hadolint": [],
        "checkov": [],
    }
    # Semgrep
    p = artifacts_dir / "semgrep.json"
    if p.exists():
        try:
            data = json.loads(p.read_text())
            out["semgrep"] = data.get("results", [])
        except Exception:
            pass
    # Trivy
    p = artifacts_dir / "trivy.json"
    if p.exists():
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
            for r in data.get("Results", []):
                out["trivy_vuln"].extend(r.get("Vulnerabilities") or [])
                out["trivy_secret"].extend(r.get("Secrets") or [])
                target = r.get("Target", "")
                for m in r.get("Misconfigurations") or []:
                    out["trivy_misconfig"].append({**m, "_target": target})
        except Exception:
            pass
    # OSV-Scanner (include aliases; Tier 1: extract fix from vuln when present)
    # Process vulnerabilities FIRST to capture fix versions, then backfill
    # from groups for any IDs not yet seen.
    p = artifacts_dir / "osv-scanner.json"
    if p.exists():
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
            for res in data.get("results", []):
                for pkg in res.get("packages", []):
                    pkg_info = pkg.get("package", {})
                    name = pkg_info.get("name", "?")
                    ver = pkg_info.get("version", "?")
                    seen_ids = set()
                    # Build a fix-version lookup from vulnerabilities first
                    vuln_fix_map: Dict[str, Tuple[str, str]] = {}
                    vuln_severity_map: Dict[str, str] = {}
                    for v in pkg.get("vulnerabilities", []):
                        vid = v.get("id", "?")
                        fixed_ver, osv_url = _extract_osv_fix_from_vuln(v)
                        vuln_fix_map[vid] = (fixed_ver, osv_url)
                        sev = _osv_severity_from_vuln(v)
                        vuln_severity_map[vid] = sev
                        for alias in v.get("aliases", []):
                            if alias:
                                vuln_fix_map[alias] = (fixed_ver, osv_url)
                                vuln_severity_map[alias] = sev
                    # Now process groups (primary dedup source) with fix data; groups may have max_severity
                    for grp in pkg.get("groups", []):
                        grp_sev = _osv_severity_from_score(grp.get("max_severity", ""))
                        for vid in grp.get("ids", []):
                            if vid and vid not in seen_ids:
                                seen_ids.add(vid)
                                fv, fu = vuln_fix_map.get(vid, ("", ""))
                                sev = vuln_severity_map.get(vid) or grp_sev
                                out["osv"].append({"id": vid, "package": name, "version": ver, "fixed_version": fv, "url": fu, "severity": sev})
                    # Add any vulnerability IDs/aliases not already covered by groups
                    for v in pkg.get("vulnerabilities", []):
                        vid = v.get("id", "?")
                        fixed_ver, osv_url = _extract_osv_fix_from_vuln(v)
                        sev = _osv_severity_from_vuln(v)
                        for alias in v.get("aliases", []) + ([vid] if vid else []):
                            if alias and alias not in seen_ids:
                                seen_ids.add(alias)
                                out["osv"].append({
                                    "id": alias, "package": name, "version": ver,
                                    "fixed_version": fixed_ver, "url": osv_url, "severity": sev,
                                })
        except Exception:
            pass
    # Grype (optional; Tier 1: extract fix/URL from match when present)
    p = artifacts_dir / "grype.json"
    if p.exists():
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
            for m in data.get("matches", []):
                vuln = m.get("vulnerability", {})
                art = m.get("artifact", {})
                fix_ver = vuln.get("fix", {}).get("versions", []) if isinstance(vuln.get("fix"), dict) else []
                fix_ver = fix_ver[0] if fix_ver else ""
                url = (vuln.get("urls") or [])
                url = url[0] if isinstance(url, list) and url else (url if isinstance(url, str) else "")
                out["grype"].append({
                    "id": vuln.get("id", "?"),
                    "package": art.get("name", "?"),
                    "version": art.get("version", "?"),
                    "severity": vuln.get("severity", "Unknown"),
                    "fixed_version": fix_ver,
                    "url": (url or "")[:300],
                })
        except Exception:
            pass
    # Gitleaks (secrets)
    p = artifacts_dir / "gitleaks.json"
    if p.exists():
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
            out["gitleaks"] = data if isinstance(data, list) else []
        except Exception:
            pass
    # Hadolint (Dockerfile)
    p = artifacts_dir / "hadolint.json"
    if p.exists():
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
            out["hadolint"] = data if isinstance(data, list) else []
        except Exception:
            pass
    # Checkov (IaC)
    p = artifacts_dir / "checkov.json"
    if p.exists():
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
            out["checkov"] = []
            if isinstance(data, dict):
                res = data.get("results") or {}
                if isinstance(res, dict):
                    out["checkov"] = list(res.get("failed_checks") or [])
                elif isinstance(res, list):
                    out["checkov"] = res
            elif isinstance(data, list):
                out["checkov"] = data
        except Exception:
            pass
    return out


def discover_artifact_dirs(project_dir: Path) -> List[Tuple[Path, str]]:
    """Find all artifacts dirs under project_dir/security-scan-repos/<name>/artifacts."""
    base = project_dir / "security-scan-repos"
    if not base.is_dir():
        return []
    result = []
    for name_dir in base.iterdir():
        if name_dir.is_dir():
            art = name_dir / "artifacts"
            if art.is_dir():
                result.append((art, name_dir.name))
    return result


def build_correlation_map(per_repo: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Build correlation: for each (vuln_id, pkg_key) record which tools reported it.
    Returns list of dicts: vuln_id, package, version, tools (list), tool_count, severities.
    """
    # key (normalized_id, pkg_key) -> { "tools": set, "severities": list, "package", "version" }
    key_to_info: Dict[Tuple[str, str], Dict] = defaultdict(lambda: {"tools": set(), "severities": [], "package": "", "version": ""})
    for repo_data in per_repo:
        repo_data.get("repo", "?")
        # Trivy
        for v in repo_data.get("trivy_vuln", []):
            vid = _normalize_vuln_id(v.get("VulnerabilityID", ""))
            pkg = v.get("PkgName", "?")
            ver = v.get("InstalledVersion", "?")
            if not vid:
                continue
            key = (vid, _pkg_key(pkg, ver))
            key_to_info[key]["tools"].add("Trivy")
            key_to_info[key]["package"] = pkg
            key_to_info[key]["version"] = ver
            sev = normalize_sca(v.get("Severity", ""))
            if sev:
                key_to_info[key]["severities"].append(sev)
        # OSV
        for v in repo_data.get("osv", []):
            vid = _normalize_vuln_id(v.get("id", ""))
            pkg = v.get("package", "?")
            ver = v.get("version", "?")
            if not vid:
                continue
            key = (vid, _pkg_key(pkg, ver))
            key_to_info[key]["tools"].add("OSV-Scanner")
            key_to_info[key]["package"] = key_to_info[key]["package"] or pkg
            key_to_info[key]["version"] = key_to_info[key]["version"] or ver
        # Grype
        for v in repo_data.get("grype", []):
            vid = _normalize_vuln_id(v.get("id", ""))
            pkg = v.get("package", "?")
            ver = v.get("version", "?")
            if not vid:
                continue
            key = (vid, _pkg_key(pkg, ver))
            key_to_info[key]["tools"].add("Grype")
            key_to_info[key]["package"] = key_to_info[key]["package"] or pkg
            key_to_info[key]["version"] = key_to_info[key]["version"] or ver
            sev = normalize_sca(v.get("severity", ""))
            if sev:
                key_to_info[key]["severities"].append(sev)
    # Only return findings confirmed by 2+ tools
    correlated = []
    for (vid, _), info in key_to_info.items():
        tools = list(info["tools"])
        if len(tools) < 2:
            continue
        severities = info["severities"] or ["N/A"]
        correlated.append({
            "vuln_id": vid,
            "package": info["package"],
            "version": info["version"],
            "tools": ", ".join(sorted(tools)),
            "tool_count": len(tools),
            "severity": max_severity(*severities) if severities else "LOW",
        })
    return sorted(correlated, key=lambda x: (-x["tool_count"], x["vuln_id"]))


# ---- Evidence and remediation (enforce: every finding must have both) ----

def _evidence_semgrep(f: Dict[str, Any]) -> str:
    """Evidence string for a Semgrep finding: path:line (traceable to artifact)."""
    path = (f.get("path") or "").strip()
    line = f.get("start", {}).get("line") if isinstance(f.get("start"), dict) else None
    if path and line is not None:
        return f"{path}:{line}"
    if path:
        return path
    return ""


def _evidence_trivy(v: Dict[str, Any]) -> str:
    """Evidence for Trivy vuln: PrimaryURL or VulnID | pkg@version."""
    url = (v.get("PrimaryURL") or "").strip()
    if url:
        return url[:300]
    vid = (v.get("VulnerabilityID") or "").strip()
    pkg = v.get("PkgName") or "?"
    ver = v.get("InstalledVersion") or "?"
    if vid:
        return f"{vid} | {pkg}@{ver}"
    return f"{pkg}@{ver}" if pkg or ver else ""


def _evidence_osv(v: Dict[str, Any]) -> str:
    """Evidence for OSV finding: id | package@version."""
    vid = (v.get("id") or "").strip()
    pkg = v.get("package") or "?"
    ver = v.get("version") or "?"
    if vid:
        return f"{vid} | {pkg}@{ver}"
    return f"{pkg}@{ver}" if pkg or ver else ""


def _evidence_grype(v: Dict[str, Any]) -> str:
    """Evidence for Grype finding: id | package@version."""
    vid = (v.get("id") or "").strip()
    pkg = v.get("package") or "?"
    ver = v.get("version") or "?"
    if vid:
        return f"{vid} | {pkg}@{ver}"
    return f"{pkg}@{ver}" if pkg or ver else ""


def _remediation_semgrep(f: Dict[str, Any]) -> str:
    """Remediation string for Semgrep finding; never empty."""
    extra = f.get("extra", {}) or {}
    fix = extra.get("fix")
    if fix and isinstance(fix, dict):
        rem = (fix.get("regex", {}).get("replacement") or "") or (str(fix)[:200] if fix else "")
    else:
        rem = (str(fix)[:200] if fix else "") if fix else ""
    if not rem:
        rem = "Review rule; apply fix per Semgrep rule guidance (check_id: " + (f.get("check_id") or "?") + ")."
    return rem[:400]


def _remediation_trivy(v: Dict[str, Any]) -> str:
    """Remediation string for Trivy vuln; never empty."""
    fv = v.get("FixedVersion") or ""
    url = (v.get("PrimaryURL") or "")[:200]
    rem = f"Upgrade {v.get('PkgName', '')} to {fv}." if fv else "Check advisory for fix."
    if url:
        rem += f" See: {url}"
    return rem[:400]


def _remediation_osv(v: Dict[str, Any]) -> str:
    """Remediation for OSV finding; Tier 1 uses fixed_version/url when present."""
    fv = (v.get("fixed_version") or "").strip()
    url = (v.get("url") or "").strip()[:200]
    pkg = v.get("package") or "?"
    if fv:
        rem = f"Upgrade {pkg} to {fv} per OSV."
    else:
        rem = "Check OSV database for fix; upgrade package if available."
    if url:
        rem += f" See: {url}"
    return rem[:400]


def _remediation_grype(v: Dict[str, Any]) -> str:
    """Remediation for Grype finding; Tier 1 uses fixed_version/url when present."""
    fv = (v.get("fixed_version") or "").strip()
    url = (v.get("url") or "").strip()[:200]
    pkg = v.get("package") or "?"
    if fv:
        rem = f"Upgrade {pkg} to {fv}."
    else:
        rem = "Check advisory for fix; upgrade package if available."
    if url:
        rem += f" See: {url}"
    return rem[:400]


def _evidence_trivy_misconfig(m: Dict[str, Any]) -> str:
    """Evidence for Trivy misconfig: Target (file/path) + ID or PrimaryURL (Rule 14)."""
    target = (m.get("_target") or m.get("Target") or "").strip()
    mid = (m.get("ID") or m.get("AVDID") or "").strip()
    url = (m.get("PrimaryURL") or "").strip()[:200]
    if target and mid:
        return f"{target} | {mid}"
    if target:
        return target
    if url:
        return url
    return mid or "Trivy misconfig"


def _remediation_trivy_misconfig(m: Dict[str, Any]) -> str:
    """Remediation for Trivy misconfig; use Resolution or PrimaryURL."""
    res = (m.get("Resolution") or "").strip()
    url = (m.get("PrimaryURL") or "").strip()[:200]
    if res:
        rem = res[:350]
        if url:
            rem += f" See: {url}"
        return rem
    if url:
        return f"Apply fix per check. See: {url}"
    return "Review finding and apply configuration fix per Trivy check guidance."


def _evidence_checkov(c: Dict[str, Any]) -> str:
    """Evidence for Checkov finding: file_path + check_id (Rule 14)."""
    path = (c.get("file_path") or c.get("file_abs_path") or "").strip()
    cid = (c.get("check_id") or "").strip()
    if path and cid:
        return f"{path} | {cid}"
    if path:
        return path
    return cid or "Checkov"


def _remediation_checkov(c: Dict[str, Any]) -> str:
    """Remediation for Checkov finding; use guideline or description."""
    guideline = (c.get("guideline") or "").strip()
    desc = (c.get("short_description") or c.get("description") or "").strip()
    if guideline:
        return guideline[:400]
    if desc:
        return desc[:400]
    return "Apply fix per Checkov check guidance (see check_id and file_path)."


def _finding_key_semgrep(repo: str, f: Dict[str, Any]) -> str:
    """Stable key for Semgrep finding (must match generate_ai_remediation.py)."""
    path = f.get("path", "")
    line = f.get("start", {}).get("line") if isinstance(f.get("start"), dict) else ""
    check_id = f.get("check_id", "")
    return f"Semgrep|{repo}|{check_id}|{path}|{line}"


def _load_ai_remediations(out_dir: Path) -> Dict[str, str]:
    """Load ai_remediations.json from out_dir or parent if present (Rule 15)."""
    for path in [out_dir / "ai_remediations.json", out_dir.parent / "ai_remediations.json"]:
        if path.exists():
            try:
                return json.loads(path.read_text(encoding="utf-8"))
            except Exception:
                pass
    return {}


def validate_findings_evidence_remediation(per_repo: List[Dict[str, Any]]) -> Tuple[bool, List[Dict[str, Any]]]:
    """
    Validate that every finding has non-empty evidence and non-empty remediation.
    Returns (passed: bool, violations: list). Each violation has tool, finding_id, repo, missing_evidence, missing_remediation.
    """
    violations: List[Dict[str, Any]] = []
    for repo_data in per_repo:
        repo = repo_data.get("repo", "?")
        for f in repo_data.get("semgrep", []):
            fid = f.get("check_id") or "?"
            ev = _evidence_semgrep(f)
            rem = _remediation_semgrep(f)
            if not ev or not rem:
                violations.append({
                    "tool": "Semgrep",
                    "finding_id": fid,
                    "repo": repo,
                    "missing_evidence": not ev,
                    "missing_remediation": not rem,
                })
        for v in repo_data.get("trivy_vuln", []):
            fid = v.get("VulnerabilityID") or "?"
            ev = _evidence_trivy(v)
            rem = _remediation_trivy(v)
            if not ev or not rem:
                violations.append({
                    "tool": "Trivy",
                    "finding_id": fid,
                    "repo": repo,
                    "missing_evidence": not ev,
                    "missing_remediation": not rem,
                })
        for v in repo_data.get("osv", []):
            fid = v.get("id") or "?"
            ev = _evidence_osv(v)
            rem = _remediation_osv(v)
            if not ev or not rem:
                violations.append({
                    "tool": "OSV-Scanner",
                    "finding_id": fid,
                    "repo": repo,
                    "missing_evidence": not ev,
                    "missing_remediation": not rem,
                })
        for v in repo_data.get("grype", []):
            fid = v.get("id") or "?"
            ev = _evidence_grype(v)
            rem = _remediation_grype(v)
            if not ev or not rem:
                violations.append({
                    "tool": "Grype",
                    "finding_id": fid,
                    "repo": repo,
                    "missing_evidence": not ev,
                    "missing_remediation": not rem,
                })
        for m in repo_data.get("trivy_misconfig", []):
            fid = m.get("ID") or m.get("AVDID") or "?"
            ev = _evidence_trivy_misconfig(m)
            rem = _remediation_trivy_misconfig(m)
            if not ev or not rem:
                violations.append({
                    "tool": "Trivy (misconfig)",
                    "finding_id": fid,
                    "repo": repo,
                    "missing_evidence": not ev,
                    "missing_remediation": not rem,
                })
        for c in repo_data.get("checkov", []):
            fid = c.get("check_id") or "?"
            ev = _evidence_checkov(c)
            rem = _remediation_checkov(c)
            if not ev or not rem:
                violations.append({
                    "tool": "Checkov",
                    "finding_id": fid,
                    "repo": repo,
                    "missing_evidence": not ev,
                    "missing_remediation": not rem,
                })
    return (len(violations) == 0, violations)


def write_excel(
    per_repo: List[Dict[str, Any]],
    correlated: List[Dict[str, Any]],
    output_path: Path,
    project_name: str,
    ai_remediations: Optional[Dict[str, str]] = None,
) -> None:
    """Write M365-compatible Excel: Summary, Semgrep, Trivy, OSV-Scanner, Grype (if any), Correlations, Remediations (with optional Remediation source)."""
    ai_remediations = ai_remediations or {}
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill, Border, Side
        from openpyxl.utils import get_column_letter
    except ImportError:
        print("openpyxl not installed; pip install openpyxl", file=sys.stderr)
        return
    wb = Workbook()
    if "Sheet" in wb.sheetnames:
        wb.remove(wb["Sheet"])
    header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF", size=11)
    border = Border(
        left=Side(style="thin"), right=Side(style="thin"),
        top=Side(style="thin"), bottom=Side(style="thin"),
    )
    # Summary
    ws = wb.create_sheet("Summary", 0)
    ws.cell(1, 1, "Security Assessment Deliverables — Tool Summary").font = Font(bold=True, size=14)
    ws.cell(2, 1, f"Project: {project_name}")
    ws.cell(3, 1, f"Generated: {datetime.utcnow().isoformat()}Z")
    row = 5
    total_semgrep = sum(len(r.get("semgrep", [])) for r in per_repo)
    total_trivy_v = sum(len(r.get("trivy_vuln", [])) for r in per_repo)
    total_trivy_s = sum(len(r.get("trivy_secret", [])) for r in per_repo)
    total_trivy_m = sum(len(r.get("trivy_misconfig", [])) for r in per_repo)
    total_osv = sum(len(r.get("osv", [])) for r in per_repo)
    total_grype = sum(len(r.get("grype", [])) for r in per_repo)
    total_gitleaks = sum(len(r.get("gitleaks", [])) for r in per_repo)
    total_hadolint = sum(len(r.get("hadolint", [])) for r in per_repo)
    total_checkov = sum(len(r.get("checkov", [])) for r in per_repo)
    ws.cell(row, 1, "Tool").font = Font(bold=True)
    ws.cell(row, 2, "Count").font = Font(bold=True)
    row += 1
    ws.cell(row, 1, "Semgrep (SAST)")
    ws.cell(row, 2, total_semgrep)
    row += 1
    ws.cell(row, 1, "Trivy (vulnerabilities)")
    ws.cell(row, 2, total_trivy_v)
    row += 1
    ws.cell(row, 1, "Trivy (secrets)")
    ws.cell(row, 2, total_trivy_s)
    row += 1
    ws.cell(row, 1, "Trivy (misconfig)")
    ws.cell(row, 2, total_trivy_m)
    row += 1
    ws.cell(row, 1, "OSV-Scanner")
    ws.cell(row, 2, total_osv)
    row += 1
    ws.cell(row, 1, "Grype")
    ws.cell(row, 2, total_grype)
    row += 1
    ws.cell(row, 1, "Gitleaks (secrets)")
    ws.cell(row, 2, total_gitleaks)
    row += 1
    ws.cell(row, 1, "Hadolint (Dockerfile)")
    ws.cell(row, 2, total_hadolint)
    row += 1
    ws.cell(row, 1, "Checkov (IaC)")
    ws.cell(row, 2, total_checkov)
    row += 2
    ws.cell(row, 1, "Findings confirmed by 2+ tools (correlated)").font = Font(bold=True)
    ws.cell(row, 2, len(correlated))
    ws.column_dimensions["A"].width = 35
    ws.column_dimensions["B"].width = 12
    # Correlations sheet (high value for validation)
    ws_corr = wb.create_sheet("Correlations", 1)
    headers = ["Vulnerability ID", "Package", "Version", "Tools", "Tool count", "Severity", "Fixed Version", "Remediation URL"]
    for c, h in enumerate(headers, 1):
        cell = ws_corr.cell(1, c, h)
        cell.fill = header_fill
        cell.font = header_font
        cell.border = border
    # Build vuln_id -> (FixedVersion, PrimaryURL) from Trivy for correlated rows
    trivy_fix = {}
    for repo_data in per_repo:
        for v in repo_data.get("trivy_vuln", []):
            vid = (v.get("VulnerabilityID") or "").strip()
            if vid:
                trivy_fix[vid] = (v.get("FixedVersion") or "", (v.get("PrimaryURL") or "")[:200])
    for r, row_data in enumerate(correlated, 2):
        ws_corr.cell(r, 1, row_data["vuln_id"]).border = border
        ws_corr.cell(r, 2, row_data["package"]).border = border
        ws_corr.cell(r, 3, row_data["version"]).border = border
        ws_corr.cell(r, 4, row_data["tools"]).border = border
        ws_corr.cell(r, 5, row_data["tool_count"]).border = border
        ws_corr.cell(r, 6, row_data["severity"]).border = border
        fv, url = trivy_fix.get(row_data["vuln_id"], ("", ""))
        ws_corr.cell(r, 7, fv).border = border
        ws_corr.cell(r, 8, url).border = border
    for c in range(1, 9):
        ws_corr.column_dimensions[get_column_letter(c)].width = [22, 30, 18, 25, 10, 10, 18, 45][c - 1]
    # Semgrep sheet (with Remediation column)
    ws_sg = wb.create_sheet("Semgrep", 2)
    sg_headers = ["Repo", "Check ID", "Path", "Line", "Severity", "Message", "Remediation"]
    for c, h in enumerate(sg_headers, 1):
        cell = ws_sg.cell(1, c, h)
        cell.fill = header_fill
        cell.font = header_font
        cell.border = border
    r = 2
    for repo_data in per_repo:
        repo = repo_data.get("repo", "?")
        for f in repo_data.get("semgrep", [])[:500]:
            extra = f.get("extra", {}) or {}
            msg = (extra.get("message", ""))[:200]
            fix = extra.get("fix")
            if fix:
                remediation = (fix.get("regex", {}).get("replacement") or str(fix)[:150]) if isinstance(fix, dict) else str(fix)[:150]
            else:
                remediation = "Review rule; apply fix per Semgrep rule guidance (see check_id)."
            ws_sg.cell(r, 1, repo).border = border
            ws_sg.cell(r, 2, f.get("check_id", "")).border = border
            ws_sg.cell(r, 3, f.get("path", "")).border = border
            ws_sg.cell(r, 4, f.get("start", {}).get("line", "")).border = border
            ws_sg.cell(r, 5, normalize_semgrep(extra.get("severity", ""), f.get("check_id", ""))).border = border
            ws_sg.cell(r, 6, msg).border = border
            ws_sg.cell(r, 7, (remediation or "")[:200]).border = border
            r += 1
    ws_sg.column_dimensions["A"].width = 30
    ws_sg.column_dimensions["B"].width = 40
    ws_sg.column_dimensions["C"].width = 50
    ws_sg.column_dimensions["D"].width = 8
    ws_sg.column_dimensions["E"].width = 10
    ws_sg.column_dimensions["F"].width = 40
    ws_sg.column_dimensions["G"].width = 45
    # Trivy sheet (with Fixed Version and Remediation URL)
    ws_tv = wb.create_sheet("Trivy", 3)
    tv_headers = ["Repo", "Vulnerability ID", "Package", "Version", "Severity", "Title", "Fixed Version", "Remediation URL"]
    for c, h in enumerate(tv_headers, 1):
        cell = ws_tv.cell(1, c, h)
        cell.fill = header_fill
        cell.font = header_font
        cell.border = border
    r = 2
    for repo_data in per_repo:
        repo = repo_data.get("repo", "?")
        for v in repo_data.get("trivy_vuln", [])[:500]:
            fv = v.get("FixedVersion") or ""
            url = (v.get("PrimaryURL") or "")[:200]
            ws_tv.cell(r, 1, repo).border = border
            ws_tv.cell(r, 2, v.get("VulnerabilityID", "")).border = border
            ws_tv.cell(r, 3, v.get("PkgName", "")).border = border
            ws_tv.cell(r, 4, v.get("InstalledVersion", "")).border = border
            ws_tv.cell(r, 5, normalize_sca(v.get("Severity", ""))).border = border
            ws_tv.cell(r, 6, (v.get("Title") or "")[:100]).border = border
            ws_tv.cell(r, 7, fv).border = border
            ws_tv.cell(r, 8, url).border = border
            r += 1
    ws_tv.column_dimensions["A"].width = 30
    ws_tv.column_dimensions["B"].width = 22
    ws_tv.column_dimensions["C"].width = 35
    ws_tv.column_dimensions["D"].width = 18
    ws_tv.column_dimensions["E"].width = 10
    ws_tv.column_dimensions["F"].width = 45
    ws_tv.column_dimensions["G"].width = 18
    ws_tv.column_dimensions["H"].width = 45
    # Trivy Misconfig sheet (evidence: Target | ID; remediation: Resolution)
    ws_tm = wb.create_sheet("Trivy Misconfig", 4)
    tm_headers = ["Repo", "Check ID", "Target", "Severity", "Title", "Message", "Resolution", "Primary URL"]
    for c, h in enumerate(tm_headers, 1):
        cell = ws_tm.cell(1, c, h)
        cell.fill = header_fill
        cell.font = header_font
        cell.border = border
    r_tm = 2
    for repo_data in per_repo:
        repo = repo_data.get("repo", "?")
        for m in repo_data.get("trivy_misconfig", [])[:500]:
            target = m.get("_target") or m.get("Target") or ""
            ws_tm.cell(r_tm, 1, repo).border = border
            ws_tm.cell(r_tm, 2, m.get("ID") or m.get("AVDID") or "").border = border
            ws_tm.cell(r_tm, 3, (str(target))[:120]).border = border
            ws_tm.cell(r_tm, 4, normalize_sca(m.get("Severity", ""))).border = border
            ws_tm.cell(r_tm, 5, (m.get("Title") or "")[:80]).border = border
            ws_tm.cell(r_tm, 6, (m.get("Message") or "")[:200]).border = border
            ws_tm.cell(r_tm, 7, (m.get("Resolution") or "")[:250]).border = border
            ws_tm.cell(r_tm, 8, (m.get("PrimaryURL") or "")[:200]).border = border
            r_tm += 1
    for c in range(1, 9):
        ws_tm.column_dimensions[get_column_letter(c)].width = [28, 18, 50, 10, 35, 45, 50, 45][c - 1]
    # Checkov sheet (evidence: file_path | check_id)
    total_checkov = sum(len(r.get("checkov", [])) for r in per_repo)
    if total_checkov > 0:
        ws_ck = wb.create_sheet("Checkov", 5)
        ck_headers = ["Repo", "Check ID", "Check Name", "File Path", "Severity", "Guideline", "Description"]
        for c, h in enumerate(ck_headers, 1):
            cell = ws_ck.cell(1, c, h)
            cell.fill = header_fill
            cell.font = header_font
            cell.border = border
        r_ck = 2
        for repo_data in per_repo:
            repo = repo_data.get("repo", "?")
            for c in repo_data.get("checkov", [])[:500]:
                ws_ck.cell(r_ck, 1, repo).border = border
                ws_ck.cell(r_ck, 2, c.get("check_id") or "").border = border
                ws_ck.cell(r_ck, 3, (c.get("check_name") or "")[:60]).border = border
                ws_ck.cell(r_ck, 4, (c.get("file_path") or c.get("file_abs_path") or "")[:120]).border = border
                ws_ck.cell(r_ck, 5, normalize_sca(c.get("severity", ""))).border = border
                ws_ck.cell(r_ck, 6, (c.get("guideline") or "")[:300]).border = border
                ws_ck.cell(r_ck, 7, (c.get("short_description") or c.get("description") or "")[:200]).border = border
                r_ck += 1
        for c in range(1, 8):
            ws_ck.column_dimensions[get_column_letter(c)].width = [28, 18, 40, 55, 10, 50, 45][c - 1]
    # Remediations sheet (every finding must have Evidence + Remediation; optional Remediation source - Rule 14/15)
    ws_rem = wb.create_sheet("Remediations", 6)
    rem_headers = ["Tool", "Finding ID", "Repo", "Severity", "Evidence", "Remediation", "Remediation source"]
    for c, h in enumerate(rem_headers, 1):
        cell = ws_rem.cell(1, c, h)
        cell.fill = header_fill
        cell.font = header_font
        cell.border = border
    r = 2
    for repo_data in per_repo:
        repo = repo_data.get("repo", "?")
        for f in repo_data.get("semgrep", [])[:500]:
            ev = _evidence_semgrep(f)
            key = _finding_key_semgrep(repo, f)
            rem = ai_remediations.get(key) or _remediation_semgrep(f)
            source = "ai" if key in ai_remediations else "tool"
            extra = f.get("extra", {}) or {}
            ws_rem.cell(r, 1, "Semgrep").border = border
            ws_rem.cell(r, 2, f.get("check_id", "")).border = border
            ws_rem.cell(r, 3, repo).border = border
            ws_rem.cell(r, 4, normalize_semgrep(extra.get("severity", ""), f.get("check_id", ""))).border = border
            ws_rem.cell(r, 5, (ev or "")[:300]).border = border
            ws_rem.cell(r, 6, (rem or "")[:400]).border = border
            ws_rem.cell(r, 7, source).border = border
            r += 1
        for v in repo_data.get("trivy_vuln", [])[:500]:
            ev = _evidence_trivy(v)
            rem = _remediation_trivy(v)
            ws_rem.cell(r, 1, "Trivy").border = border
            ws_rem.cell(r, 2, v.get("VulnerabilityID", "")).border = border
            ws_rem.cell(r, 3, repo).border = border
            ws_rem.cell(r, 4, normalize_sca(v.get("Severity", ""))).border = border
            ws_rem.cell(r, 5, (ev or "")[:300]).border = border
            ws_rem.cell(r, 6, rem).border = border
            ws_rem.cell(r, 7, "tool").border = border
            r += 1
        for v in repo_data.get("osv", [])[:500]:
            ev = _evidence_osv(v)
            rem = _remediation_osv(v)
            ws_rem.cell(r, 1, "OSV-Scanner").border = border
            ws_rem.cell(r, 2, v.get("id", "")).border = border
            ws_rem.cell(r, 3, repo).border = border
            ws_rem.cell(r, 4, normalize_sca(v.get("severity", ""))).border = border
            ws_rem.cell(r, 5, (ev or "")[:300]).border = border
            ws_rem.cell(r, 6, rem).border = border
            ws_rem.cell(r, 7, "tool").border = border
            r += 1
        for v in repo_data.get("grype", [])[:500]:
            ev = _evidence_grype(v)
            rem = _remediation_grype(v)
            ws_rem.cell(r, 1, "Grype").border = border
            ws_rem.cell(r, 2, v.get("id", "")).border = border
            ws_rem.cell(r, 3, repo).border = border
            ws_rem.cell(r, 4, normalize_sca(v.get("severity", ""))).border = border
            ws_rem.cell(r, 5, (ev or "")[:300]).border = border
            ws_rem.cell(r, 6, rem).border = border
            ws_rem.cell(r, 7, "tool").border = border
            r += 1
        for m in repo_data.get("trivy_misconfig", [])[:500]:
            ev = _evidence_trivy_misconfig(m)
            rem = _remediation_trivy_misconfig(m)
            ws_rem.cell(r, 1, "Trivy (misconfig)").border = border
            ws_rem.cell(r, 2, m.get("ID") or m.get("AVDID") or "").border = border
            ws_rem.cell(r, 3, repo).border = border
            ws_rem.cell(r, 4, normalize_sca(m.get("Severity", ""))).border = border
            ws_rem.cell(r, 5, (ev or "")[:300]).border = border
            ws_rem.cell(r, 6, rem).border = border
            ws_rem.cell(r, 7, "tool").border = border
            r += 1
        for c in repo_data.get("checkov", [])[:500]:
            ev = _evidence_checkov(c)
            rem = _remediation_checkov(c)
            ws_rem.cell(r, 1, "Checkov").border = border
            ws_rem.cell(r, 2, c.get("check_id") or "").border = border
            ws_rem.cell(r, 3, repo).border = border
            ws_rem.cell(r, 4, normalize_sca(c.get("severity", ""))).border = border
            ws_rem.cell(r, 5, (ev or "")[:300]).border = border
            ws_rem.cell(r, 6, rem).border = border
            ws_rem.cell(r, 7, "tool").border = border
            r += 1
    for c in range(1, 8):
        ws_rem.column_dimensions[get_column_letter(c)].width = [12, 28, 30, 10, 45, 55, 12][c - 1]
    # OSV-Scanner sheet
    ws_osv = wb.create_sheet("OSV-Scanner", 4)
    osv_headers = ["Repo", "Vulnerability ID", "Package", "Version"]
    for c, h in enumerate(osv_headers, 1):
        cell = ws_osv.cell(1, c, h)
        cell.fill = header_fill
        cell.font = header_font
        cell.border = border
    r = 2
    for repo_data in per_repo:
        repo = repo_data.get("repo", "?")
        for v in repo_data.get("osv", [])[:500]:
            ws_osv.cell(r, 1, repo).border = border
            ws_osv.cell(r, 2, v.get("id", "")).border = border
            ws_osv.cell(r, 3, v.get("package", "")).border = border
            ws_osv.cell(r, 4, v.get("version", "")).border = border
            r += 1
    ws_osv.column_dimensions["A"].width = 30
    ws_osv.column_dimensions["B"].width = 22
    ws_osv.column_dimensions["C"].width = 40
    ws_osv.column_dimensions["D"].width = 18
    # Grype sheet (if any)
    if total_grype > 0:
        ws_gy = wb.create_sheet("Grype", 5)
        gy_headers = ["Repo", "Vulnerability ID", "Package", "Version", "Severity"]
        for c, h in enumerate(gy_headers, 1):
            cell = ws_gy.cell(1, c, h)
            cell.fill = header_fill
            cell.font = header_font
            cell.border = border
        r = 2
        for repo_data in per_repo:
            repo = repo_data.get("repo", "?")
            for v in repo_data.get("grype", [])[:500]:
                ws_gy.cell(r, 1, repo).border = border
                ws_gy.cell(r, 2, v.get("id", "")).border = border
                ws_gy.cell(r, 3, v.get("package", "")).border = border
                ws_gy.cell(r, 4, v.get("version", "")).border = border
                ws_gy.cell(r, 5, normalize_sca(v.get("severity", ""))).border = border
                r += 1
    wb.active = wb["Summary"]
    wb.save(str(output_path))
    print(f"  Excel: {output_path}")


def write_comprehensive_md(
    per_repo: List[Dict[str, Any]],
    correlated: List[Dict[str, Any]],
    output_path: Path,
    project_name: str,
) -> None:
    """Write comprehensive report in Markdown (then convert to DOCX). Includes all applicable JARVIS tools."""
    total_semgrep = sum(len(r.get("semgrep", [])) for r in per_repo)
    total_trivy_v = sum(len(r.get("trivy_vuln", [])) for r in per_repo)
    total_trivy_s = sum(len(r.get("trivy_secret", [])) for r in per_repo)
    total_trivy_m = sum(len(r.get("trivy_misconfig", [])) for r in per_repo)
    total_osv = sum(len(r.get("osv", [])) for r in per_repo)
    total_grype = sum(len(r.get("grype", [])) for r in per_repo)
    total_gitleaks = sum(len(r.get("gitleaks", [])) for r in per_repo)
    total_hadolint = sum(len(r.get("hadolint", [])) for r in per_repo)
    total_checkov = sum(len(r.get("checkov", [])) for r in per_repo)
    lines = [
        f"# Comprehensive Security Assessment Report: {project_name}",
        "",
        f"**Generated:** {datetime.utcnow().isoformat()}Z",
        "",
        "## Executive Summary",
        "",
        "This report consolidates findings from all JARVIS pipeline tools (SAST, SCA, secrets, IaC/container) to support validation and correlation of results.",
        "",
        "### Evidence (Rule 14)",
        "",
        "Evidence for every finding is traceable and documented:",
        "- **Excel Remediations sheet** — Column **Evidence** (file path, VulnID, or package@version) and **Remediation** for each finding.",
        "- **Per-tool sheets** — Semgrep (path, line); Trivy / Trivy Misconfig (Target, ID, URL); Checkov (file_path, check_id); OSV-Scanner; Grype.",
        "- **Scan artifacts** — Raw tool outputs under `security-scan-repos/<repo>/artifacts/` (semgrep.json, trivy.json, checkov.json, etc.) are the source of truth.",
        "- **evidence/README.md** — Index of evidence locations for this assessment (when present).",
        "",
        "| Tool | Role | Finding count |",
        "|------|------|----------------|",
        f"| Semgrep | SAST | {total_semgrep} |",
        f"| Trivy (vulnerabilities) | SCA | {total_trivy_v} |",
        f"| Trivy (secrets) | Secrets | {total_trivy_s} |",
        f"| Trivy (misconfigurations) | Config/IaC | {total_trivy_m} |",
        f"| OSV-Scanner | SCA (OSV database cross-check) | {total_osv} |",
        f"| Grype | SCA (when present) | {total_grype} |",
        f"| Gitleaks | Secrets (dedicated) | {total_gitleaks} |",
        f"| Hadolint | Container/Dockerfile | {total_hadolint} |",
        f"| Checkov | IaC | {total_checkov} |",
        "",
        "## Cross-Tool Correlation (Validation)",
        "",
        "Findings reported by **two or more tools** (Trivy, OSV-Scanner, Grype) provide higher confidence and should be prioritized for remediation.",
        "",
        f"**Correlated findings (validated by 2+ tools):** {len(correlated)}",
        "",
    ]
    if correlated:
        lines.append("| Vulnerability ID | Package | Version | Tools | Severity |")
        lines.append("|------------------|---------|---------|-------|----------|")
        for row in correlated[:100]:
            lines.append(f"| {row['vuln_id']} | {row['package']} | {row['version']} | {row['tools']} | {row['severity']} |")
        if len(correlated) > 100:
            lines.append(f"| ... | *({len(correlated) - 100} more in deliverables Excel)* | | | |")
        lines.append("")
    lines.extend([
        "## Per-Repository Summary",
        "",
    ])
    for repo_data in per_repo:
        repo = repo_data.get("repo", "?")
        sg = len(repo_data.get("semgrep", []))
        tv = len(repo_data.get("trivy_vuln", []))
        ts = len(repo_data.get("trivy_secret", []))
        tm = len(repo_data.get("trivy_misconfig", []))
        osv = len(repo_data.get("osv", []))
        gy = len(repo_data.get("grype", []))
        gl = len(repo_data.get("gitleaks", []))
        hl = len(repo_data.get("hadolint", []))
        ck = len(repo_data.get("checkov", []))
        lines.append(
            f"- **{repo}**: Semgrep {sg} | Trivy vuln {tv}, secret {ts}, misconfig {tm} | "
            f"OSV {osv} | Grype {gy} | Gitleaks {gl} | Hadolint {hl} | Checkov {ck}"
        )
    # Remediations section (per-finding fix guidance) — include all tools with findings (Rule 14)
    lines.extend(["", "## Remediations", ""])
    rem_rows: List[Tuple[str, str, str, str]] = []
    for repo_data in per_repo:
        repo = repo_data.get("repo", "?")
        for f in repo_data.get("semgrep", [])[:200]:
            extra = f.get("extra", {}) or {}
            fix = extra.get("fix")
            rem = ""
            if fix and isinstance(fix, dict):
                rem = fix.get("regex", {}).get("replacement", "") or ""
            if not rem:
                rem = f"Review rule; apply fix per Semgrep rule guidance (check_id: {f.get('check_id') or '?'})."
            rem_rows.append(("Semgrep", f.get("check_id", ""), normalize_semgrep(extra.get("severity", ""), f.get("check_id", "")), rem[:300]))
        for v in repo_data.get("trivy_vuln", [])[:200]:
            rem = _remediation_trivy(v)
            rem_rows.append(("Trivy", v.get("VulnerabilityID", ""), normalize_sca(v.get("Severity", "")), rem[:300]))
        for m in repo_data.get("trivy_misconfig", [])[:200]:
            rem = _remediation_trivy_misconfig(m)
            rem_rows.append(("Trivy (misconfig)", m.get("ID") or m.get("AVDID", ""), normalize_sca(m.get("Severity", "")), rem[:300]))
        for v in repo_data.get("osv", [])[:200]:
            rem = _remediation_osv(v)
            rem_rows.append(("OSV-Scanner", v.get("id", ""), normalize_sca(v.get("severity", "")), rem[:300]))
        for v in repo_data.get("grype", [])[:200]:
            rem = _remediation_grype(v)
            rem_rows.append(("Grype", v.get("id", ""), normalize_sca(v.get("severity", "")), rem[:300]))
        for c in repo_data.get("checkov", [])[:200]:
            rem = _remediation_checkov(c)
            rem_rows.append(("Checkov", c.get("check_id", ""), normalize_sca(c.get("severity", "")), rem[:300]))
    if rem_rows:
        lines.append("| Tool | Finding ID | Severity | Remediation |")
        lines.append("|-----|------------|----------|-------------|")
        for tool, fid, sev, rem in rem_rows[:150]:
            rem_esc = rem.replace("|", "\\|")[:200]
            lines.append(f"| {tool} | {fid} | {sev} | {rem_esc} |")
        if len(rem_rows) > 150:
            lines.append(f"| ... | *({len(rem_rows) - 150} more in deliverables Excel → Remediations sheet)* | | |")
        lines.append("")
    else:
        lines.append("No findings with remediation guidance in this run. See Excel **Remediations** sheet when findings exist.")
        lines.append("")
    lines.extend([
        "## Recommendations",
        "",
        "1. **Prioritize correlated findings** — Items in the Correlations sheet (Excel) or table above are confirmed by multiple SCA tools.",
        "2. **Remediate by severity** — Address CRITICAL and HIGH from Trivy and OSV-Scanner first.",
        "3. **Use OSV-Scanner** — Ensures coverage against the OSV database (Google) in addition to Trivy's sources.",
        "4. **Re-scan after remediation** — Re-run the pipeline and regenerate deliverables to verify fixes.",
        "",
    ])
    output_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"  Report (MD): {output_path}")


def write_evidence_readme(project_dir: Path, artifacts_dirs: List[Tuple[Path, str]], deliverables_dir: Path) -> None:
    """Write evidence/README.md indexing where evidence for each finding lives (Rule 14)."""
    evidence_dir = project_dir / "evidence"
    evidence_dir.mkdir(parents=True, exist_ok=True)
    readme = evidence_dir / "README.md"
    lines = [
        "# Evidence Index",
        "",
        "This folder documents where **evidence** for every security finding in this assessment can be found (JARVIS Rule 14).",
        "",
        "## 1. Deliverables Excel — Remediations sheet",
        "",
        "**Path:** `deliverables/Security-Assessment-Deliverables-*.xlsx` (latest file in this project's deliverables folder).",
        "",
        "The **Remediations** sheet contains, for every finding:",
        "- **Tool** — Semgrep, Trivy, Trivy (misconfig), OSV-Scanner, Grype, Checkov.",
        "- **Finding ID** — Rule or CVE/check identifier.",
        "- **Evidence** — Traceable proof (file path, VulnID, or package@version).",
        "- **Remediation** — Fix guidance.",
        "",
        "## 2. Per-tool sheets (same Excel)",
        "",
        "| Sheet | Evidence columns |",
        "|-------|------------------|",
        "| Semgrep | Path, Line, Check ID |",
        "| Trivy | Vulnerability ID, Package, Version, Remediation URL |",
        "| Trivy Misconfig | Target, Check ID, Resolution, Primary URL |",
        "| Checkov | File Path, Check ID, Guideline |",
        "| OSV-Scanner | Vulnerability ID, Package, Version |",
        "| Grype | Vulnerability ID, Package, Version |",
        "",
        "## 3. Scan artifacts (source of truth)",
        "",
        "Raw tool outputs used to generate the above:",
        "",
    ]
    for art_path, name in artifacts_dirs:
        rel = art_path.relative_to(project_dir) if project_dir in art_path.parents else art_path
        lines.append(f"- **{name}**: `{rel}/`")
        lines.append("  - semgrep.json, trivy.json, osv-scanner.json, grype.json, gitleaks.json, hadolint.json, checkov.json")
        lines.append("")
    lines.append("## 4. Comprehensive report")
    lines.append("")
    lines.append("`deliverables/Comprehensive-Security-Assessment-Report-*.md` (and DOCX) includes an Executive Summary, tool counts, and a **Remediations** table with Finding ID, Severity, and Remediation for each finding.")
    lines.append("")
    readme.write_text("\n".join(lines), encoding="utf-8")
    print(f"  Evidence index: {readme}")


def convert_md_to_docx(md_path: Path, docx_path: Path, out_dir: Path) -> bool:
    """Convert Markdown to DOCX with high-res Mermaid rendering (JARVIS Rule 07).
    Uses the existing framework script convert_all_md_to_word_with_mermaid.py (same as
    jarvis_convert_to_word MCP tool and generate-project-reports.py); diagrams rendered
    at 1920x1080 and embedded as PNGs. Do not use convert_single_md_to_word.py here."""
    # Framework-first: existing high-res embedding is convert_all_md_to_word_with_mermaid.py
    # (see .cursor/capability-report.json jarvis_convert_to_word; Automation/HOW-TO-CONVERT-MD-TO-WORD.md)
    convert_script = JARVIS_ROOT / "Automation" / "convert_all_md_to_word_with_mermaid.py"
    if not convert_script.exists():
        return False
    import subprocess
    # Converter processes all .md in out_dir and writes .docx alongside each (same stem)
    r = subprocess.run(
        [sys.executable, str(convert_script), "--path", str(out_dir)],
        cwd=str(JARVIS_ROOT),
        capture_output=True,
        text=True,
        timeout=600,
    )
    return r.returncode == 0 and docx_path.exists()


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate security assessment deliverables (Excel + comprehensive DOCX) with tool correlation.")
    parser.add_argument("--project-dir", type=str, help="Project directory containing security-scan-repos/")
    parser.add_argument("--artifacts-base", type=str, help="Base path for artifacts (e.g. Shared-Outputs/security-scan-repos)")
    parser.add_argument("--output-dir", type=str, help="Output directory for Excel and report (default: project-dir/deliverables)")
    parser.add_argument("--project-name", type=str, default="Security-Assessment", help="Project name for report title")
    parser.add_argument("--no-docx", action="store_true", help="Skip DOCX generation (only Excel + MD)")
    parser.add_argument("--no-enforce-evidence-remediation", action="store_true", dest="no_enforce", help="Do not enforce rule that every finding must have evidence and remediation (default: enforce)")
    parser.add_argument("--allow-multi-repo", action="store_true", help="Allow multiple repos in one project folder (overrides ONE REPO = ONE FOLDER; for legacy aggregation only)")
    args = parser.parse_args()
    if args.project_dir:
        project_dir = Path(args.project_dir).expanduser().resolve()
        artifacts_dirs = discover_artifact_dirs(project_dir)
        out_dir = Path(args.output_dir).expanduser().resolve() if args.output_dir else project_dir / "deliverables"
        project_name = args.project_name or project_dir.name
        # ONE REPO = ONE FOLDER: assessment folders under Projects must contain exactly one repo
        if not getattr(args, "allow_multi_repo", False) and len(artifacts_dirs) > 1:
            if project_dir.name.endswith("-Security-Assessment") or "Projects" in str(project_dir):
                print("ERROR: ONE REPO = ONE FOLDER violation.", file=sys.stderr)
                print(f"  This assessment folder must contain exactly one repo. Found {len(artifacts_dirs)}: {[n for _, n in artifacts_dirs]}.", file=sys.stderr)
                print("  Each repo (and each sub-repo) must have its own folder so teams can review only their findings.", file=sys.stderr)
                print("  See Documentation/ONE-REPO-ONE-FOLDER-WHY-MULTIPLE-REPOS-APPEAR.md.", file=sys.stderr)
                print("  To aggregate multiple repos in one report (legacy), use --allow-multi-repo.", file=sys.stderr)
                return 1
    elif args.artifacts_base:
        base = Path(args.artifacts_base).expanduser().resolve()
        if not base.is_dir():
            print(f"Error: not a directory: {base}", file=sys.stderr)
            return 1
        artifacts_dirs = [(d / "artifacts", d.name) for d in base.iterdir() if d.is_dir() and (d / "artifacts").is_dir()]
        out_dir = Path(args.output_dir).expanduser().resolve() if args.output_dir else base / "deliverables"
        project_name = args.project_name or "Security-Assessment"
    else:
        print("Error: provide --project-dir or --artifacts-base", file=sys.stderr)
        return 1
    if not artifacts_dirs:
        print("No artifact directories found.", file=sys.stderr)
        return 1
    out_dir.mkdir(parents=True, exist_ok=True)
    per_repo = []
    for art_path, name in artifacts_dirs:
        per_repo.append(load_artifacts_from_dir(art_path, name))
    # Enforce: every finding must have evidence and remediation (JARVIS rule)
    enforce = not getattr(args, "no_enforce", False)
    passed, violations = validate_findings_evidence_remediation(per_repo)
    if enforce and not passed:
        print("ERROR: JARVIS rule violation — every finding must have evidence and remediation.", file=sys.stderr)
        for v in violations:
            parts = [v["tool"], v["finding_id"], v["repo"]]
            if v.get("missing_evidence"):
                parts.append("missing_evidence")
            if v.get("missing_remediation"):
                parts.append("missing_remediation")
            print(f"  - {' | '.join(parts)}", file=sys.stderr)
        print(f"Total violations: {len(violations)}. Fix artifact data or run with --no-enforce-evidence-remediation to skip.", file=sys.stderr)
        return 1
    if not passed and not enforce:
        print(f"WARNING: {len(violations)} finding(s) missing evidence or remediation (enforcement disabled).", file=sys.stderr)
    correlated = build_correlation_map(per_repo)
    ai_remediations = _load_ai_remediations(out_dir)
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    excel_path = out_dir / f"Security-Assessment-Deliverables-{timestamp}.xlsx"
    md_path = out_dir / f"Comprehensive-Security-Assessment-Report-{timestamp}.md"
    write_excel(per_repo, correlated, excel_path, project_name, ai_remediations=ai_remediations)
    write_comprehensive_md(per_repo, correlated, md_path, project_name)
    if args.project_dir:
        write_evidence_readme(project_dir, artifacts_dirs, out_dir)
    if not args.no_docx:
        docx_path = out_dir / f"Comprehensive-Security-Assessment-Report-{timestamp}.docx"
        if convert_md_to_docx(md_path, docx_path, out_dir):
            print(f"  DOCX: {docx_path}")
        else:
            print("  DOCX: skipped (convert_all_md_to_word_with_mermaid.py failed or missing)", file=sys.stderr)
    print("Done.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
