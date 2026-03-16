#!/usr/bin/env python3
"""
JARVIS Framework — False Positive Validation Module (Rule 15)

Classifies every finding from all scan tools as:
  VERIFIED_LIVE  — TruffleHog verified the secret is active
  CONFIRMED      — High-confidence true positive
  NEEDS_REVIEW   — Ambiguous, human review recommended
  LIKELY_FP      — Strong FP signals (test path, placeholder, low entropy)
  FALSE_POSITIVE — Definitive FP (known test artifact, .git/config, etc.)

Six validation categories:
  1. Secrets   (Gitleaks + TruffleHog + Trivy secrets)
  2. SCA       (Grype + Trivy + OSV — transitive, scope, test artifacts)
  3. SAST      (Semgrep — confidence, path, audit rules)
  4. IaC       (Checkov + Hadolint — path, environment)
  5. Cross-tool correlation confidence
  6. Contextual downranking (no fix, very low EPSS)

Usage:
  python3 Automation/false_positive_validator.py --artifacts-dir /path/to/artifacts
  python3 Automation/false_positive_validator.py --project-dir /path/to/project
"""

import argparse
import json
import re
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

JARVIS_ROOT = Path(__file__).resolve().parent.parent

# ── Path patterns indicating non-production code ──────────────────────

TEST_PATH_PATTERNS = [
    r"/test/", r"/tests/", r"/src/test/", r"/__tests__/",
    r"/spec/", r"/specs/", r"/e2e/", r"/it-test/",
    r"/functional-test/", r"/integration-test/",
    r"/benchmark/", r"/perf/", r"/fixtures/",
    r"/tools/simulators/", r"/wiremock/", r"/mock/", r"/mocks/",
    r"/Postman-collections/",
]
TEST_FILE_PATTERNS = [
    r"Test\.java$", r"Tests\.java$", r"Spec\.(js|ts)$",
    r"\.test\.(js|ts|tsx)$", r"\.spec\.(js|ts|tsx)$",
    r"_test\.go$", r"_test\.py$", r"test_.*\.py$",
]
GENERATED_PATH_PATTERNS = [
    r"/target/", r"/build/", r"/dist/", r"/node_modules/",
    r"\.generated\.", r"/generated/",
]
DOC_PATH_PATTERNS = [
    r"/docs/", r"/documentation/", r"\.md$",
    r"/extensibility-docs/", r"/examples/", r"/example/",
    r"/sample/", r"/samples/", r"/demo/",
]
IAC_NONPROD_PATTERNS = [
    r"/dev/", r"/staging/", r"/nonprod/", r"/sandbox/",
    r"Dockerfile\.dev", r"Dockerfile\.test", r"docker-compose\.dev",
    r"/test/.*Dockerfile", r"/example/.*Dockerfile",
    r"/templates/", r"\.example\.", r"\.sample\.",
]
GIT_METADATA_PATHS = [r"\.git/config", r"\.git/packed-refs", r"\.git/"]

# ── Secret placeholder patterns ───────────────────────────────────────

PLACEHOLDER_PATTERNS = [
    r"^x{4,}$", r"^X{4,}$", r"^\*{4,}$",
    r"^0{6,}$", r"^1234", r"^abcdef",
    r"changeme", r"password$", r"^password$",
    r"^example", r"^dummy", r"^fake", r"^test[_-]?",
    r"^TODO", r"^FIXME", r"^REPLACE",
    r"^sk_live_12345", r"^sk_test_", r"^pk_test_",
    r"^\$\{", r"^\{\{",  # Variable references
    r"^your[_-]", r"^my[_-]",
    r"^insert[_-]", r"^put[_-]",
    r"^<.*>$",  # XML-style placeholders
]
_PLACEHOLDER_RE = [re.compile(p, re.IGNORECASE) for p in PLACEHOLDER_PATTERNS]

JAVA_KEY_CONSTANT_PATTERNS = [
    r'^-----BEGIN.*KEY-----"?\s*;?\s*$',
    r'^-----END.*KEY-----',
    r'^-----BEGIN CERTIFICATE',
]
_JAVA_KEY_RE = [re.compile(p) for p in JAVA_KEY_CONSTANT_PATTERNS]

GENERIC_SECRET_RULES = {
    "generic-api-key", "generic-password", "generic-secret",
    "generic-token", "generic-credential",
}

KNOWN_TEST_ARTIFACTS = {
    'junit', 'junit-jupiter', 'junit-jupiter-api', 'junit-jupiter-engine',
    'junit-vintage-engine', 'junit-platform-launcher',
    'mockito-core', 'mockito-all', 'mockito-inline', 'mockito-junit-jupiter',
    'hamcrest-core', 'hamcrest-all', 'assertj-core', 'truth', 'testng',
    'spring-test', 'spring-boot-test', 'spring-boot-starter-test',
    'rest-assured', 'wiremock', 'testcontainers',
    'powermock-core', 'easymock', 'jmock', 'dbunit', 'xmlunit',
    'cucumber-java', 'cucumber-junit', 'selenium-java', 'htmlunit',
    'jacoco-maven-plugin', 'surefire', 'maven-surefire-plugin',
    'maven-failsafe-plugin', 'pitest-maven',
    'jmh-core', 'jmh-generator-annprocess',
}

SPLIT_ARTIFACT_MAP = {
    "log4j-api": "log4j-core",
    "slf4j-api": "slf4j-ext",
    "spring-core": "spring-webmvc",
    "jackson-annotations": "jackson-databind",
    "commons-logging": None,
}


def _load_json(path):
    try:
        with open(path) as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def _matches_any(text, patterns):
    return any(re.search(p, text, re.IGNORECASE) for p in patterns)


def _is_test_path(path):
    return _matches_any(path, TEST_PATH_PATTERNS) or _matches_any(path, TEST_FILE_PATTERNS)


def _is_generated_path(path):
    return _matches_any(path, GENERATED_PATH_PATTERNS)


def _is_doc_path(path):
    return _matches_any(path, DOC_PATH_PATTERNS)


def _is_git_metadata(path):
    return _matches_any(path, GIT_METADATA_PATHS)


def _is_iac_nonprod(path):
    return _matches_any(path, IAC_NONPROD_PATTERNS)


def _is_placeholder(secret_value):
    if not secret_value:
        return False
    val = secret_value.strip()
    if len(val) < 4:
        return True
    return any(p.search(val) for p in _PLACEHOLDER_RE)


def _is_java_key_constant(match_text):
    if not match_text:
        return False
    return any(p.search(match_text) for p in _JAVA_KEY_RE)


# ── Category 1: Secrets Validation ────────────────────────────────────

def validate_secrets(artifacts_dir):
    """Validate Gitleaks + TruffleHog + Trivy secret findings."""
    artifacts_dir = Path(artifacts_dir)
    results = []

    # Load Gitleaks
    gl_data = _load_json(artifacts_dir / "gitleaks.json")
    if isinstance(gl_data, dict):
        gl_data = gl_data.get("results", [])
    if not isinstance(gl_data, list):
        gl_data = []

    # Load TruffleHog
    th_data = _load_json(artifacts_dir / "trufflehog.json")
    if not isinstance(th_data, list):
        th_data = []

    # Build TruffleHog lookup by file for cross-correlation
    th_by_file = defaultdict(list)
    for th in th_data:
        fp = th.get("SourceMetadata", {}).get("Data", {}).get("Filesystem", {}).get("file", "")
        th_by_file[fp].append(th)

    # Validate each Gitleaks finding
    for gl in gl_data:
        entry = {
            "id": gl.get("RuleID", ""),
            "tool": "Gitleaks",
            "category": "secret",
            "file": gl.get("File", ""),
            "line": gl.get("StartLine", 0),
            "description": gl.get("Description", ""),
            "entropy": gl.get("Entropy", 0),
            "original_severity": "high",
            "reasons": [],
        }

        file_path = gl.get("File", "")
        secret_val = gl.get("Secret", "")
        match_text = gl.get("Match", "")
        entropy = gl.get("Entropy", 0)
        rule_id = gl.get("RuleID", "")

        # Check TruffleHog cross-correlation for this file
        th_matches = []
        for fp_key, th_list in th_by_file.items():
            if file_path and file_path in fp_key:
                th_matches.extend(th_list)

        th_verified = any(th.get("Verified") for th in th_matches)

        if th_verified:
            entry["classification"] = "VERIFIED_LIVE"
            entry["confidence"] = 1.0
            entry["fp_reason_category"] = "Verified Live Secret"
            entry["reasons"].append("TruffleHog verified secret is active")
        elif _is_git_metadata(file_path):
            entry["classification"] = "FALSE_POSITIVE"
            entry["confidence"] = 0.95
            entry["fp_reason_category"] = "Git Metadata"
            entry["reasons"].append(f"Git metadata path: {file_path}")
        elif _is_placeholder(secret_val):
            entry["classification"] = "LIKELY_FP"
            entry["confidence"] = 0.85
            entry["fp_reason_category"] = "Placeholder Value"
            entry["reasons"].append("Placeholder pattern detected in secret value")
        elif _is_java_key_constant(match_text):
            entry["classification"] = "LIKELY_FP"
            entry["confidence"] = 0.85
            entry["fp_reason_category"] = "Java Key Constant"
            entry["reasons"].append("Java key format constant (not actual key material)")
        elif _is_doc_path(file_path):
            entry["classification"] = "LIKELY_FP"
            entry["confidence"] = 0.80
            entry["fp_reason_category"] = "Documentation Path"
            entry["reasons"].append(f"Documentation/example file: {file_path}")
        elif _is_test_path(file_path):
            entry["classification"] = "LIKELY_FP"
            entry["confidence"] = 0.75
            entry["fp_reason_category"] = "Test Path"
            entry["reasons"].append(f"Test file path: {file_path}")
        elif entropy < 3.0 and rule_id in GENERIC_SECRET_RULES:
            entry["classification"] = "LIKELY_FP"
            entry["confidence"] = 0.70
            entry["fp_reason_category"] = "Low Entropy"
            entry["reasons"].append(f"Low entropy ({entropy:.2f}) on generic rule ({rule_id})")
        elif rule_id in GENERIC_SECRET_RULES and entropy < 3.5:
            entry["classification"] = "NEEDS_REVIEW"
            entry["confidence"] = 0.50
            entry["fp_reason_category"] = "Generic Rule"
            entry["reasons"].append(f"Generic rule ({rule_id}) with moderate entropy ({entropy:.2f})")
        elif th_matches and not th_verified:
            entry["classification"] = "NEEDS_REVIEW"
            entry["confidence"] = 0.55
            entry["fp_reason_category"] = "Unverified Detection"
            entry["reasons"].append("TruffleHog found but could not verify")
        else:
            entry["classification"] = "CONFIRMED"
            entry["confidence"] = 0.80
            entry["fp_reason_category"] = "High-Confidence Secret"
            entry["reasons"].append(f"Entropy {entropy:.2f}, specific rule, production path")

        results.append(entry)

    # Validate TruffleHog-only findings (not already covered by Gitleaks)
    gl_files = {gl.get("File", "") for gl in gl_data}
    for th in th_data:
        fp = th.get("SourceMetadata", {}).get("Data", {}).get("Filesystem", {}).get("file", "")
        short_fp = fp.split("/repo/", 1)[-1] if "/repo/" in fp else fp

        if short_fp in gl_files:
            continue

        entry = {
            "id": th.get("DetectorName", ""),
            "tool": "TruffleHog",
            "category": "secret",
            "file": short_fp,
            "line": th.get("SourceMetadata", {}).get("Data", {}).get("Filesystem", {}).get("line", 0),
            "description": f"Detector: {th.get('DetectorName', '')}",
            "entropy": 0,
            "original_severity": "high",
            "reasons": [],
        }

        if th.get("Verified"):
            entry["classification"] = "VERIFIED_LIVE"
            entry["confidence"] = 1.0
            entry["fp_reason_category"] = "Verified Live Secret"
            entry["reasons"].append("TruffleHog verified secret is active")
        elif _is_git_metadata(fp):
            entry["classification"] = "FALSE_POSITIVE"
            entry["confidence"] = 0.95
            entry["fp_reason_category"] = "Git Metadata"
            entry["reasons"].append("Git metadata path")
        elif _is_test_path(fp) or _is_doc_path(fp):
            entry["classification"] = "LIKELY_FP"
            entry["confidence"] = 0.75
            entry["fp_reason_category"] = "Test/Doc Path"
            entry["reasons"].append("Test/doc path")
        else:
            entry["classification"] = "NEEDS_REVIEW"
            entry["confidence"] = 0.50
            entry["fp_reason_category"] = "Unverified Detection"
            entry["reasons"].append("Unverified TruffleHog detection")

        results.append(entry)

    return results


# ── Category 2: SCA Validation ────────────────────────────────────────

def _parse_pom_scopes(artifacts_dir):
    """Parse all pom.xml files under the repo to build a Maven scope map.

    Returns {artifactId: scope, "groupId:artifactId": scope} where scope is
    one of compile, test, provided, runtime, system, plugin.
    """
    import xml.etree.ElementTree as ET
    scope_map = {}
    repo_dirs = list(Path(artifacts_dir).parent.parent.glob("*/repo"))
    if not repo_dirs:
        repo_dirs = [Path(artifacts_dir).parent.parent]
    for repo_dir in repo_dirs:
        for pom_path in repo_dir.rglob("pom.xml"):
            try:
                tree = ET.parse(pom_path)
                root = tree.getroot()
                ns = ""
                if root.tag.startswith("{"):
                    ns = root.tag.split("}")[0] + "}"
                for dep in root.iter(f"{ns}dependency"):
                    gid = dep.findtext(f"{ns}groupId", "")
                    aid = dep.findtext(f"{ns}artifactId", "")
                    scope = dep.findtext(f"{ns}scope", "compile")
                    key_full = f"{gid}:{aid}"
                    if key_full not in scope_map or scope in ("test", "provided", "plugin"):
                        if scope_map.get(key_full) != "compile":
                            scope_map[key_full] = scope
                    scope_map.setdefault(aid, scope)
                for plugin in root.iter(f"{ns}plugin"):
                    aid = plugin.findtext(f"{ns}artifactId", "")
                    if aid:
                        scope_map[aid] = "plugin"
                        gid = plugin.findtext(f"{ns}groupId", "org.apache.maven.plugins")
                        scope_map[f"{gid}:{aid}"] = "plugin"
            except (ET.ParseError, OSError):
                continue
    return scope_map


def get_trivy_package_relationship_map(artifacts_dir):
    """
    Build Trivy package -> {indirect, relationship} map from trivy.json (FP validation / escalation reuse).
    Returns dict keyed by package name, name:version, short name (artifactId) for lookups.
    Empty dict if trivy.json is missing or invalid.
    """
    artifacts_dir = Path(artifacts_dir)
    trivy = _load_json(artifacts_dir / "trivy.json")
    trivy_pkg_info = {}
    for r in trivy.get("Results", []):
        target = r.get("Target", "")
        for pkg in r.get("Packages", []):
            info = {
                "indirect": pkg.get("Indirect", False),
                "relationship": pkg.get("Relationship", "unknown"),
                "target": target,
            }
            full_name = pkg.get("Name", "")
            version = pkg.get("Version", "")
            trivy_pkg_info[f"{full_name}:{version}"] = info
            trivy_pkg_info[full_name] = info
            short_name = full_name.split(":")[-1] if ":" in full_name else full_name
            trivy_pkg_info[f"{short_name}:{version}"] = info
            trivy_pkg_info[short_name] = info
    return trivy_pkg_info


def validate_sca(artifacts_dir):
    """Validate SCA findings for transitive deps, test scope, split artifacts."""
    artifacts_dir = Path(artifacts_dir)
    results = []

    grype = _load_json(artifacts_dir / "grype.json")
    trivy = _load_json(artifacts_dir / "trivy.json")
    trivy_pkg_info = get_trivy_package_relationship_map(artifacts_dir)

    # Parse Maven scopes from POM files
    maven_scopes = _parse_pom_scopes(artifacts_dir)

    # Build SBOM component set for cross-reference
    sbom = _load_json(artifacts_dir / "sbom.syft.cyclonedx.json")
    sbom_packages = set()
    for comp in sbom.get("components", []):
        sbom_packages.add(f"{comp.get('name', '')}:{comp.get('version', '')}")
        sbom_packages.add(comp.get("name", ""))

    # Build multi-tool CVE set for correlation
    grype_cves = set()
    for m in grype.get("matches", []):
        v = m.get("vulnerability", {})
        grype_cves.add(v.get("id", ""))
        for rv in v.get("relatedVulnerabilities", []):
            grype_cves.add(rv.get("id", ""))

    trivy_cves = set()
    for r in trivy.get("Results", []):
        for v in r.get("Vulnerabilities", []):
            trivy_cves.add(v.get("VulnerabilityID", ""))

    # All SBOM artifact names for split-artifact check
    sbom_names = {comp.get("name", "").split(":")[-1] for comp in sbom.get("components", [])}

    # Validate Grype findings
    for m in grype.get("matches", []):
        v = m.get("vulnerability", {})
        pkg = m.get("artifact", {})
        pkg_name = pkg.get("name", "")
        pkg_version = pkg.get("version", "")
        vid = v.get("id", "")
        severity = v.get("severity", "Unknown").lower()
        fix_versions = v.get("fix", {}).get("versions", [])
        loc_path = ""
        if pkg.get("locations"):
            loc_path = pkg["locations"][0].get("path", "")

        # Resolve Maven scope and Trivy relationship for this package
        meta = pkg.get("metadata", {})
        group_id = meta.get("pomGroupID", "")
        artifact_id = meta.get("pomArtifactID", pkg_name)
        artifact_short = pkg_name.split(":")[-1] if ":" in pkg_name else pkg_name

        # Maven scope from POM parsing
        maven_scope = (
            maven_scopes.get(f"{group_id}:{artifact_id}")
            or maven_scopes.get(artifact_id)
            or maven_scopes.get(pkg_name)
            or "compile"
        )

        entry = {
            "id": vid,
            "tool": "Grype",
            "category": "sca",
            "file": loc_path,
            "package": pkg_name,
            "version": pkg_version,
            "original_severity": severity,
            "maven_scope": maven_scope,
            "reasons": [],
        }

        # Check if in Trivy too (multi-tool correlation)
        cve_id = vid
        for rv in v.get("relatedVulnerabilities", []):
            if rv.get("id", "").startswith("CVE-"):
                cve_id = rv["id"]
                break
        multi_tool = cve_id in trivy_cves or vid in trivy_cves

        # Check Trivy relationship for this package.
        pkg_info = (
            trivy_pkg_info.get(f"{group_id}:{artifact_id}:{pkg_version}")
            or trivy_pkg_info.get(f"{group_id}:{artifact_id}")
            or trivy_pkg_info.get(f"{pkg_name}:{pkg_version}")
            or trivy_pkg_info.get(pkg_name)
            or trivy_pkg_info.get(artifact_id)
            or {}
        )
        is_indirect = pkg_info.get("indirect", False)

        is_test_artifact = artifact_short in KNOWN_TEST_ARTIFACTS
        is_test_scope = maven_scope in ("test", "provided", "plugin")

        # Check split artifact
        is_split_fp = False
        if artifact_short in SPLIT_ARTIFACT_MAP:
            required = SPLIT_ARTIFACT_MAP[artifact_short]
            if required is None or required not in sbom_names:
                is_split_fp = True

        is_test_loc = _is_test_path(loc_path)

        # Check SBOM presence (try multiple name formats)
        pkg_key = f"{pkg_name}:{pkg_version}"
        full_key = f"{group_id}:{artifact_id}:{pkg_version}" if group_id else ""
        in_sbom = (
            pkg_name in sbom_packages
            or pkg_key in sbom_packages
            or artifact_id in sbom_packages
            or (full_key and full_key in sbom_packages)
            or f"{group_id}:{artifact_id}" in sbom_packages
        )

        # Classification with reason categories
        if is_test_artifact:
            entry["classification"] = "FALSE_POSITIVE"
            entry["confidence"] = 0.95
            entry["fp_reason_category"] = "Test Artifact"
            entry["reasons"].append(f"Known test artifact: {artifact_short} (scope: {maven_scope})")
        elif is_test_scope and not is_test_artifact:
            entry["classification"] = "FALSE_POSITIVE"
            entry["confidence"] = 0.92
            entry["fp_reason_category"] = f"Maven Scope: {maven_scope}"
            entry["reasons"].append(f"Maven scope '{maven_scope}' — not in production runtime classpath")
        elif is_split_fp:
            entry["classification"] = "FALSE_POSITIVE"
            entry["confidence"] = 0.90
            entry["fp_reason_category"] = "Split Artifact"
            entry["reasons"].append(f"Split artifact: {artifact_short} present but vulnerable module absent")
        elif is_test_loc:
            entry["classification"] = "LIKELY_FP"
            entry["confidence"] = 0.80
            entry["fp_reason_category"] = "Test Module Path"
            entry["reasons"].append(f"Dependency in test module: {loc_path}")
        elif is_indirect and not multi_tool:
            entry["classification"] = "NEEDS_REVIEW"
            entry["confidence"] = 0.50
            entry["fp_reason_category"] = "Transitive Dependency"
            entry["reasons"].append("Transitive dependency, single-tool finding")
            entry["transitive"] = True
        elif is_indirect and multi_tool:
            entry["classification"] = "CONFIRMED"
            entry["confidence"] = 0.70
            entry["fp_reason_category"] = "Transitive (Multi-Tool)"
            entry["reasons"].append("Transitive dependency but confirmed by multiple tools")
            entry["transitive"] = True
        elif not in_sbom and not multi_tool:
            entry["classification"] = "NEEDS_REVIEW"
            entry["confidence"] = 0.45
            entry["fp_reason_category"] = "Not in SBOM"
            entry["reasons"].append("Not found in SBOM, single-tool finding")
        elif multi_tool:
            entry["classification"] = "CONFIRMED"
            entry["confidence"] = 0.90
            entry["fp_reason_category"] = "Multi-Tool Confirmed"
            entry["reasons"].append("Confirmed by multiple SCA tools")
        else:
            entry["classification"] = "CONFIRMED"
            entry["confidence"] = 0.75
            entry["fp_reason_category"] = "Direct Production Dep"
            entry["reasons"].append(f"Direct dependency in production scope (scope: {maven_scope})")

        if not fix_versions:
            entry["reasons"].append("No fix available")
        entry["transitive"] = entry.get("transitive", is_indirect)
        results.append(entry)

    return results


# ── Category 3: SAST Validation ───────────────────────────────────────

def validate_sast(artifacts_dir):
    """Validate Semgrep SAST findings using confidence, path, and rule metadata."""
    artifacts_dir = Path(artifacts_dir)
    results = []

    semgrep = _load_json(artifacts_dir / "semgrep.json")
    for r in semgrep.get("results", []):
        meta = r.get("extra", {}).get("metadata", {})
        file_path = r.get("path", "")
        check_id = r.get("check_id", "")
        confidence = meta.get("confidence", "MEDIUM").upper()
        likelihood = meta.get("likelihood", "MEDIUM").upper()
        impact = meta.get("impact", "MEDIUM").upper()

        entry = {
            "id": check_id,
            "tool": "Semgrep",
            "category": "sast",
            "file": file_path,
            "line": r.get("start", {}).get("line", 0),
            "original_severity": r.get("extra", {}).get("severity", "WARNING").lower(),
            "confidence_meta": confidence,
            "likelihood_meta": likelihood,
            "impact_meta": impact,
            "reasons": [],
        }

        if _is_test_path(file_path):
            entry["classification"] = "LIKELY_FP"
            entry["confidence"] = 0.80
            entry["fp_reason_category"] = "Test Path"
            entry["reasons"].append(f"Test file: {file_path}")
        elif _is_generated_path(file_path):
            entry["classification"] = "LIKELY_FP"
            entry["confidence"] = 0.85
            entry["fp_reason_category"] = "Generated Code"
            entry["reasons"].append(f"Generated code: {file_path}")
        elif confidence == "LOW" and likelihood == "LOW":
            entry["classification"] = "LIKELY_FP"
            entry["confidence"] = 0.75
            entry["fp_reason_category"] = "Low Confidence"
            entry["reasons"].append("Low confidence + low likelihood from Semgrep metadata")
        elif confidence == "LOW":
            entry["classification"] = "NEEDS_REVIEW"
            entry["confidence"] = 0.50
            entry["fp_reason_category"] = "Low Confidence"
            entry["reasons"].append(f"Low confidence (likelihood: {likelihood})")
        elif "audit" in check_id.lower():
            entry["classification"] = "NEEDS_REVIEW"
            entry["confidence"] = 0.55
            entry["fp_reason_category"] = "Audit Rule"
            entry["reasons"].append("Audit-class rule (broader detection, higher FP rate)")
        elif _is_doc_path(file_path):
            entry["classification"] = "LIKELY_FP"
            entry["confidence"] = 0.80
            entry["fp_reason_category"] = "Documentation Path"
            entry["reasons"].append(f"Documentation file: {file_path}")
        else:
            entry["classification"] = "CONFIRMED"
            entry["confidence"] = 0.85
            entry["fp_reason_category"] = "Production SAST Finding"
            entry["reasons"].append(f"Confidence: {confidence}, Likelihood: {likelihood}, Impact: {impact}")

        results.append(entry)

    return results


# ── Category 4: IaC Validation ────────────────────────────────────────

def validate_iac(artifacts_dir):
    """Validate Checkov + Hadolint IaC findings."""
    artifacts_dir = Path(artifacts_dir)
    results = []

    # Checkov
    checkov = _load_json(artifacts_dir / "checkov.json")
    failed_checks = []
    if isinstance(checkov, dict):
        for result_block in checkov.get("results", {}).values():
            if isinstance(result_block, dict):
                failed_checks.extend(result_block.get("failed_checks", []))
            elif isinstance(result_block, list):
                for rb in result_block:
                    if isinstance(rb, dict):
                        failed_checks.extend(rb.get("failed_checks", []))

    for chk in failed_checks:
        file_path = chk.get("file_path", chk.get("repo_file_path", ""))
        check_id = chk.get("check_id", "")

        entry = {
            "id": check_id,
            "tool": "Checkov",
            "category": "iac",
            "file": file_path,
            "description": chk.get("check_class", ""),
            "original_severity": "medium",
            "reasons": [],
        }

        if _is_iac_nonprod(file_path):
            entry["classification"] = "LIKELY_FP"
            entry["confidence"] = 0.80
            entry["fp_reason_category"] = "Non-Production IaC"
            entry["reasons"].append(f"Non-production IaC: {file_path}")
        elif _is_test_path(file_path):
            entry["classification"] = "LIKELY_FP"
            entry["confidence"] = 0.75
            entry["fp_reason_category"] = "Test Path"
            entry["reasons"].append(f"Test path: {file_path}")
        elif _is_doc_path(file_path):
            entry["classification"] = "LIKELY_FP"
            entry["confidence"] = 0.80
            entry["fp_reason_category"] = "Documentation Path"
            entry["reasons"].append(f"Example/doc path: {file_path}")
        else:
            entry["classification"] = "CONFIRMED"
            entry["confidence"] = 0.80
            entry["fp_reason_category"] = "Production IaC"
            entry["reasons"].append("Production IaC configuration")

        results.append(entry)

    # Hadolint
    hadolint = _load_json(artifacts_dir / "hadolint.json")
    if isinstance(hadolint, list):
        for h in hadolint:
            file_path = h.get("file", h.get("dockerfile", ""))
            entry = {
                "id": h.get("code", ""),
                "tool": "Hadolint",
                "category": "iac",
                "file": file_path,
                "description": h.get("message", ""),
                "original_severity": h.get("level", "warning").lower(),
                "reasons": [],
            }

            if _is_iac_nonprod(file_path):
                entry["classification"] = "LIKELY_FP"
                entry["confidence"] = 0.80
                entry["fp_reason_category"] = "Non-Production IaC"
                entry["reasons"].append(f"Non-production Dockerfile: {file_path}")
            elif _is_test_path(file_path):
                entry["classification"] = "LIKELY_FP"
                entry["confidence"] = 0.75
                entry["fp_reason_category"] = "Test Path"
                entry["reasons"].append(f"Test Dockerfile: {file_path}")
            else:
                entry["classification"] = "CONFIRMED"
                entry["confidence"] = 0.80
                entry["fp_reason_category"] = "Production IaC"
                entry["reasons"].append("Production Dockerfile")

            results.append(entry)

    return results


# ── NFF / DAST Validation (cross-tool corroboration) ──────────────────

def _nff_corroboration_key(finding: dict) -> str:
    """Build a grouping key for cross-tool corroboration.

    Findings from different tools that flag the same issue (e.g. "missing CSP"
    from ZAP, httpx, and manual observation) share a key so we can count how
    many independent tools agree.
    """
    cat = finding.get("category", "").lower()
    # Normalize location to domain-level for URL-based findings
    loc = finding.get("location", "")
    if "://" in loc:
        from urllib.parse import urlparse
        try:
            parsed = urlparse(loc)
            loc = parsed.netloc or loc
        except Exception:
            pass
    return f"{cat}|{loc}"


def validate_nff(artifacts_dir):
    """Validate NFF findings with cross-tool corroboration.

    Loads findings from two sources:
      1. normalized-findings.json (hand-written / curated findings)
      2. Auto-detected tool output files (ZAP, Nikto, httpx, Nuclei, etc.)
         via the NFF module's load_all_findings()

    For each unique (category, domain) pair, counts how many independent
    tools reported the same issue.  Multi-tool agreement raises confidence:
      3+ tools  -> CONFIRMED  (confidence 0.99)
      2 tools   -> CONFIRMED  (confidence 0.95)
      1 tool, confidence=confirmed -> CONFIRMED (confidence 0.90)
      1 tool, confidence=likely    -> NEEDS_REVIEW (confidence 0.60)
      1 tool, confidence=possible  -> NEEDS_REVIEW (confidence 0.40)
    """
    results = []

    # Try NFF module for full auto-detection (picks up ZAP, Nikto, httpx, etc.)
    items = []
    try:
        sys.path.insert(0, str(JARVIS_ROOT))
        from Automation.normalized_finding_format import load_all_findings
        for search_dir in [artifacts_dir / "authenticated", artifacts_dir]:
            if search_dir.is_dir():
                found = load_all_findings(search_dir)
                if found:
                    items = found
                    break
    except ImportError:
        pass

    # Fallback: read normalized-findings.json directly
    if not items:
        nff_candidates = [
            artifacts_dir / "normalized-findings.json",
            artifacts_dir / "authenticated" / "normalized-findings.json",
        ]
        for candidate in nff_candidates:
            if candidate.is_file():
                try:
                    data = json.loads(candidate.read_text())
                    raw = data if isinstance(data, list) else data.get("findings", [])
                    items = [dict(f) for f in raw]
                    break
                except Exception:
                    pass

    if not items:
        return results

    # Group by corroboration key
    groups = defaultdict(list)
    for item in items:
        key = _nff_corroboration_key(item)
        groups[key].append(item)

    for key, group in groups.items():
        tools = list({f.get("tool", "Unknown") for f in group})
        tool_count = len(tools)
        tool_str = ", ".join(sorted(tools))

        # Use the highest-severity finding in the group as representative
        sev_order = {"CRITICAL": 4, "HIGH": 3, "MEDIUM": 2, "LOW": 1}
        representative = max(group, key=lambda f: sev_order.get(f.get("severity", "LOW"), 0))

        fid = representative.get("id", "")
        representative.get("title", "")
        sev = representative.get("severity", "MEDIUM")
        cat = representative.get("category", "dast_config")
        confidence_raw = representative.get("confidence", "confirmed")
        cwe_list = representative.get("cwe", [])

        reasons = []

        if tool_count >= 3:
            classification = "CONFIRMED"
            conf_score = 0.99
            reasons.append(f"Cross-tool corroboration: {tool_count} tools agree ({tool_str})")
        elif tool_count == 2:
            classification = "CONFIRMED"
            conf_score = 0.95
            reasons.append(f"Dual-tool corroboration: {tool_str}")
        elif confidence_raw == "confirmed":
            classification = "CONFIRMED"
            conf_score = 0.90
            reasons.append(f"Single tool ({tool_str}) with manual confirmation")
        elif confidence_raw == "likely":
            classification = "NEEDS_REVIEW"
            conf_score = 0.60
            reasons.append(f"Single tool ({tool_str}), likely confidence — needs verification")
        else:
            classification = "NEEDS_REVIEW"
            conf_score = 0.40
            reasons.append(f"Single tool ({tool_str}), possible confidence — needs verification")

        # Additional context for multi-finding groups
        if len(group) > 1 and tool_count == 1:
            reasons.append(f"{len(group)} instances from same tool")

        results.append({
            "id": fid,
            "tool": tool_str,
            "category": cat,
            "file": representative.get("location", ""),
            "original_severity": sev.lower(),
            "classification": classification,
            "confidence": conf_score,
            "fp_reason_category": "Cross-Tool Corroboration" if tool_count >= 2 else "NFF Confidence",
            "reasons": reasons,
            "cwe": cwe_list,
            "tool_count": tool_count,
            "tools_agreeing": sorted(tools),
            "finding_count_in_group": len(group),
        })

    return results


# ── Unified Validation ────────────────────────────────────────────────

def validate_all(artifacts_dir):
    """Run all validation categories. Returns full validation result dict."""
    artifacts_dir = Path(artifacts_dir)

    secrets = validate_secrets(artifacts_dir)
    sca = validate_sca(artifacts_dir)
    sast = validate_sast(artifacts_dir)
    iac = validate_iac(artifacts_dir)
    nff = validate_nff(artifacts_dir)

    all_findings = secrets + sca + sast + iac + nff

    # Summary counts
    counts = defaultdict(int)
    by_category = defaultdict(lambda: defaultdict(int))
    for f in all_findings:
        cls = f.get("classification", "NEEDS_REVIEW")
        counts[cls] += 1
        by_category[f["category"]][cls] += 1

    total = len(all_findings)
    confirmed = counts.get("CONFIRMED", 0) + counts.get("VERIFIED_LIVE", 0)
    likely_fp = counts.get("LIKELY_FP", 0) + counts.get("FALSE_POSITIVE", 0)
    needs_review = counts.get("NEEDS_REVIEW", 0)

    result = {
        "version": "1.0.0",
        "generated_at": datetime.now(timezone.utc).isoformat() + "Z",
        "generated_by": "false_positive_validator.py",
        "summary": {
            "total_findings": total,
            "confirmed": confirmed,
            "likely_fp": likely_fp,
            "needs_review": needs_review,
            "false_positive": counts.get("FALSE_POSITIVE", 0),
            "verified_live": counts.get("VERIFIED_LIVE", 0),
            "fp_rate": round(likely_fp / total * 100, 1) if total > 0 else 0,
            "classification_counts": dict(counts),
            "by_category": {k: dict(v) for k, v in by_category.items()},
        },
        "findings": all_findings,
    }
    return result


# ── Markdown Report Section ───────────────────────────────────────────

def generate_fp_markdown(validation):
    """Generate Markdown section for false positive analysis."""
    summary = validation.get("summary", {})
    findings = validation.get("findings", [])
    lines = []

    lines.append("## False Positive Validation Analysis")
    lines.append("")
    lines.append("Automated false positive detection using entropy analysis, TruffleHog verification, ")
    lines.append("path heuristics, transitive dependency detection, Semgrep confidence metadata, ")
    lines.append("cross-tool correlation, and NFF cross-tool corroboration for DAST/manual findings ")
    lines.append("(JARVIS Rule 15).")
    lines.append("")

    total = summary.get("total_findings", 0)
    confirmed = summary.get("confirmed", 0)
    likely_fp = summary.get("likely_fp", 0)
    needs_review = summary.get("needs_review", 0)
    verified_live = summary.get("verified_live", 0)
    fp_rate = summary.get("fp_rate", 0)

    if total == 0:
        lines.append("No findings to validate. Repository has a clean security posture.")
        lines.append("")
        return "\n".join(lines)

    lines.append(f"**Total findings analyzed:** {total} | "
                 f"**Confirmed true positives:** {confirmed} | "
                 f"**Likely false positives:** {likely_fp} | "
                 f"**Needs review:** {needs_review} | "
                 f"**Estimated FP rate:** {fp_rate}%")
    lines.append("")

    if verified_live > 0:
        lines.append(f"> **VERIFIED LIVE SECRETS**: {verified_live} secret(s) were verified as active ")
        lines.append("> by TruffleHog API validation. These require immediate rotation and revocation.")
        lines.append("")

    # Classification distribution diagram
    cls_counts = summary.get("classification_counts", {})
    if cls_counts:
        lines.append("### FP Classification Distribution")
        lines.append("")
        lines.append("```mermaid")
        lines.append("flowchart LR")
        lines.append('    subgraph fpDist["Finding Classification"]')
        if cls_counts.get("VERIFIED_LIVE", 0) > 0:
            lines.append(f'        vl["Verified Live<br/>{cls_counts["VERIFIED_LIVE"]}"]')
        if cls_counts.get("CONFIRMED", 0) > 0:
            lines.append(f'        conf["Confirmed TP<br/>{cls_counts["CONFIRMED"]}"]')
        if cls_counts.get("NEEDS_REVIEW", 0) > 0:
            lines.append(f'        nr["Needs Review<br/>{cls_counts["NEEDS_REVIEW"]}"]')
        if cls_counts.get("LIKELY_FP", 0) > 0:
            lines.append(f'        lfp["Likely FP<br/>{cls_counts["LIKELY_FP"]}"]')
        if cls_counts.get("FALSE_POSITIVE", 0) > 0:
            lines.append(f'        fp["False Positive<br/>{cls_counts["FALSE_POSITIVE"]}"]')
        lines.append("    end")
        if cls_counts.get("VERIFIED_LIVE", 0) > 0:
            lines.append("    style vl fill:#dc3545,color:#fff")
        if cls_counts.get("CONFIRMED", 0) > 0:
            lines.append("    style conf fill:#fd7e14,color:#fff")
        if cls_counts.get("NEEDS_REVIEW", 0) > 0:
            lines.append("    style nr fill:#ffc107,color:#000")
        if cls_counts.get("LIKELY_FP", 0) > 0:
            lines.append("    style lfp fill:#28a745,color:#fff")
        if cls_counts.get("FALSE_POSITIVE", 0) > 0:
            lines.append("    style fp fill:#6c757d,color:#fff")
        lines.append("```")
        lines.append("")

    # Before/after comparison diagram
    lines.append("### Adjusted Finding Counts")
    lines.append("")
    lines.append("```mermaid")
    lines.append("flowchart LR")
    lines.append(f'    raw["Raw Findings<br/>{total}"]')
    lines.append(f'    validated["Confirmed TPs<br/>{confirmed}"]')
    lines.append(f'    filtered["FP/Deprioritized<br/>{likely_fp}"]')
    lines.append(f'    review["Needs Review<br/>{needs_review}"]')
    lines.append("    raw --> validated")
    lines.append("    raw --> filtered")
    lines.append("    raw --> review")
    lines.append("    style raw fill:#1a237e,color:#fff")
    lines.append("    style validated fill:#fd7e14,color:#fff")
    lines.append("    style filtered fill:#28a745,color:#fff")
    lines.append("    style review fill:#ffc107,color:#000")
    lines.append("```")
    lines.append("")

    # By-category breakdown
    by_cat = summary.get("by_category", {})
    if by_cat:
        lines.append("### Validation by Category")
        lines.append("")
        lines.append("| Category | Confirmed | Needs Review | Likely FP | False Positive | Total |")
        lines.append("|----------|-----------|-------------|-----------|----------------|-------|")
        for cat in ["secret", "sca", "sast", "iac",
                    "missing_csp", "missing_hsts", "session_exposure",
                    "info_disclosure", "env_separation", "monitoring_gap",
                    "supply_chain_cdn", "session_mgmt", "dast_config",
                    "dast_header", "dast_info", "dast_injection",
                    "port_exposure"]:
            if cat in by_cat:
                d = by_cat[cat]
                c = d.get("CONFIRMED", 0) + d.get("VERIFIED_LIVE", 0)
                nr = d.get("NEEDS_REVIEW", 0)
                lfp = d.get("LIKELY_FP", 0)
                fp_count = d.get("FALSE_POSITIVE", 0)
                t = c + nr + lfp + fp_count
                lines.append(f"| {cat.upper()} | {c} | {nr} | {lfp} | {fp_count} | {t} |")
        lines.append("")

    # Cross-tool corroboration table (NFF findings with tool_count)
    corroborated = [f for f in findings if f.get("tool_count", 0) >= 2]
    if corroborated:
        lines.append("### Cross-Tool Corroboration")
        lines.append("")
        lines.append("Findings independently reported by multiple tools have higher confidence. "
                     "Multi-tool agreement is the strongest signal against false positives.")
        lines.append("")
        lines.append("| Finding | Category | Tools Agreeing | Tool Count | Classification | Confidence |")
        lines.append("|---------|----------|---------------|------------|----------------|------------|")
        for f in sorted(corroborated, key=lambda x: -x.get("tool_count", 0)):
            fid = f.get("id", "")[:25]
            tools = ", ".join(f.get("tools_agreeing", []))
            tc = f.get("tool_count", 0)
            cls = f.get("classification", "")
            conf = f"{f.get('confidence', 0):.0%}"
            lines.append(f"| {fid} | {f['category']} | {tools} | {tc} | {cls} | {conf} |")
        lines.append("")

    # Single-tool NFF findings needing review
    nff_review = [f for f in findings
                  if f.get("tool_count", 0) == 1
                  and f.get("classification") == "NEEDS_REVIEW"
                  and f.get("fp_reason_category") == "NFF Confidence"]
    if nff_review:
        lines.append("### Single-Tool Findings (Needs Verification)")
        lines.append("")
        lines.append("| Finding | Tool | Category | Confidence | Reason |")
        lines.append("|---------|------|----------|------------|--------|")
        for f in nff_review:
            fid = f.get("id", "")[:25]
            reason = "; ".join(f.get("reasons", []))[:60]
            conf = f"{f.get('confidence', 0):.0%}"
            lines.append(f"| {fid} | {f['tool']} | {f['category']} | {conf} | {reason} |")
        lines.append("")

    # Likely FP details table
    fp_findings = [f for f in findings if f.get("classification") in ("LIKELY_FP", "FALSE_POSITIVE")]
    if fp_findings:
        lines.append("### Likely False Positives (Deprioritized)")
        lines.append("")
        lines.append("| ID | Tool | Category | File | Classification | Reason |")
        lines.append("|-----|------|----------|------|----------------|--------|")
        for f in fp_findings[:30]:
            fid = f.get("id", "")[:30]
            file_path = f.get("file", "")
            if len(file_path) > 35:
                file_path = "..." + file_path[-32:]
            reason = "; ".join(f.get("reasons", []))[:60]
            lines.append(f"| {fid} | {f['tool']} | {f['category']} | {file_path} | "
                         f"{f['classification']} | {reason} |")
        lines.append("")

    # Verified live secrets
    verified = [f for f in findings if f.get("classification") == "VERIFIED_LIVE"]
    if verified:
        lines.append("### Verified Live Secrets (Immediate Action)")
        lines.append("")
        for f in verified:
            lines.append(f"- **{f['id']}** in `{f['file']}` — {'; '.join(f.get('reasons', []))}")
        lines.append("")

    return "\n".join(lines)


# ── Excel Sheet ───────────────────────────────────────────────────────

def generate_fp_excel_sheet(wb, validation, repo_info=None):
    """Add FP Validation sheet to an openpyxl workbook."""
    try:
        from openpyxl.styles import Font, PatternFill
        from openpyxl.utils import get_column_letter
    except ImportError:
        return

    short_repo = ""
    if repo_info:
        short_repo = repo_info.get("repo", "")[:10]
        sheet_name = f"FP Valid-{short_repo}"
    else:
        sheet_name = "FP Validation"
    if len(sheet_name) > 31:
        sheet_name = sheet_name[:31]

    ws = wb.create_sheet(sheet_name)
    hfont = Font(bold=True, color="FFFFFF", size=11)
    hfill = PatternFill(start_color="1a237e", fill_type="solid")

    headers = ["Finding ID", "Tool", "Category", "Original Severity",
               "FP Classification", "Reason Category", "Confidence",
               "Maven Scope", "Reason", "File Path",
               "Entropy", "Transitive"]
    for ci, h in enumerate(headers, 1):
        cell = ws.cell(row=1, column=ci, value=h)
        cell.font = hfont
        cell.fill = hfill

    cls_colors = {
        "VERIFIED_LIVE": ("FF1744", True),
        "CONFIRMED": ("FF6D00", True),
        "NEEDS_REVIEW": ("FFD600", False),
        "LIKELY_FP": ("00C853", True),
        "FALSE_POSITIVE": ("9E9E9E", True),
    }

    scope_colors = {
        "test": ("B39DDB", False),
        "provided": ("B39DDB", False),
        "plugin": ("B39DDB", False),
    }

    for ri, f in enumerate(validation.get("findings", [])[:200], 2):
        ws.cell(row=ri, column=1, value=f.get("id", ""))
        ws.cell(row=ri, column=2, value=f.get("tool", ""))
        ws.cell(row=ri, column=3, value=f.get("category", ""))
        ws.cell(row=ri, column=4, value=f.get("original_severity", "").upper())
        cls_cell = ws.cell(row=ri, column=5, value=f.get("classification", ""))
        cc = cls_colors.get(f.get("classification"), None)
        if cc:
            cls_cell.fill = PatternFill(start_color=cc[0], fill_type="solid")
            if cc[1]:
                cls_cell.font = Font(color="FFFFFF", bold=True)
        ws.cell(row=ri, column=6, value=f.get("fp_reason_category", ""))
        ws.cell(row=ri, column=7, value=f"{f.get('confidence', 0):.0%}")
        scope_val = f.get("maven_scope", "")
        scope_cell = ws.cell(row=ri, column=8, value=scope_val if scope_val else "N/A")
        sc = scope_colors.get(scope_val)
        if sc:
            scope_cell.fill = PatternFill(start_color=sc[0], fill_type="solid")
        ws.cell(row=ri, column=9, value="; ".join(f.get("reasons", []))[:200])
        ws.cell(row=ri, column=10, value=f.get("file", ""))
        ws.cell(row=ri, column=11, value=f.get("entropy", "") if f.get("entropy") else "N/A")
        ws.cell(row=ri, column=12, value="Yes" if f.get("transitive") else "No")

    widths = [30, 12, 10, 12, 16, 20, 10, 12, 55, 40, 8, 10]
    for ci, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(ci)].width = w


def main():
    parser = argparse.ArgumentParser(description="JARVIS False Positive Validator")
    parser.add_argument("--artifacts-dir", help="Path to scan artifacts directory")
    parser.add_argument("--project-dir", help="Path to project directory")
    args = parser.parse_args()

    if args.project_dir:
        project_dir = Path(args.project_dir)
        artifacts_dirs = list(project_dir.glob("security-scan-repos/*/artifacts"))
        if not artifacts_dirs:
            print(f"No artifacts found in {project_dir}", file=sys.stderr)
            sys.exit(1)
        artifacts_dir = artifacts_dirs[0]
    elif args.artifacts_dir:
        artifacts_dir = Path(args.artifacts_dir)
    else:
        parser.print_help()
        sys.exit(1)

    print(f"  Validating findings from: {artifacts_dir}")
    validation = validate_all(artifacts_dir)
    out_path = artifacts_dir / "fp-validation.json"
    out_path.write_text(json.dumps(validation, indent=2, default=str))
    s = validation["summary"]
    print(f"  FP validation: {s['total_findings']} analyzed, "
          f"{s['confirmed']} confirmed, {s['likely_fp']} likely FP, "
          f"{s['needs_review']} needs review ({s['fp_rate']}% FP rate)")
    print(f"  Saved: {out_path}")
    return validation


if __name__ == "__main__":
    main()
