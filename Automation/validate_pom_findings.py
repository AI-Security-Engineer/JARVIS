#!/usr/bin/env python3
"""
JARVIS Framework - POM Dependency False-Positive Validator

Validates SCA findings against Maven dependency scopes and SBOM to detect
false positives from test/provided/plugin scope dependencies.

For each SCA finding:
1. Checks if the vulnerable package appears in pom.xml and what scope
2. Cross-references SBOM (CycloneDX) to see if the artifact is actually shipped
3. Searches source code for import statements of the vulnerable package
4. Classifies: CONFIRMED, CONTEXTUAL, FALSE_POSITIVE, NEEDS_REVIEW

Usage:
    python3 validate_pom_findings.py --project-dir /path/to/Project-Security-Assessment
    python3 validate_pom_findings.py --pattern "DBK-*"
"""

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

PROJECTS_BASE = Path("/home/jarvis/Cursor_Projects/Projects")

# Maven scopes and their production relevance
SCOPE_CLASSIFICATION = {
    "compile": "production",
    "runtime": "production",
    "provided": "contextual",
    "test": "test_only",
    "plugin": "build_only",
    "system": "contextual",
    "import": "bom_only",
}

# Submodule path patterns that indicate non-production code
TEST_MODULE_PATTERNS = [
    r"test", r"tests", r"functional-test", r"integration-test",
    r"it-test", r"e2e", r"benchmark", r"perf", r"example", r"sample",
    r"demo", r"mock", r"stub", r"fixture",
]

# Artifacts that are ALWAYS test/build tools, never production dependencies
# Even if declared as compile scope, they indicate test code
KNOWN_TEST_ARTIFACTS = {
    'junit', 'junit-jupiter', 'junit-jupiter-api', 'junit-jupiter-engine',
    'junit-vintage-engine', 'junit-platform-launcher', 'junit-platform-engine',
    'mockito-core', 'mockito-all', 'mockito-inline', 'mockito-junit-jupiter',
    'hamcrest-core', 'hamcrest-all', 'hamcrest-library',
    'assertj-core', 'truth', 'testng',
    'spring-test', 'spring-boot-test', 'spring-boot-starter-test',
    'arquillian-junit-container', 'rest-assured',
    'powermock-core', 'powermock-api-mockito', 'powermock-module-junit4',
    'easymock', 'jmock', 'dbunit', 'xmlunit',
    'cucumber-java', 'cucumber-junit', 'cucumber-spring',
    'selenium-java', 'selenium-api', 'htmlunit',
    'wiremock', 'testcontainers',
    'jacoco-maven-plugin', 'surefire', 'maven-surefire-plugin',
    'maven-failsafe-plugin', 'cobertura-maven-plugin',
    'pitest-maven', 'pitest-junit5-plugin',
    'jmh-core', 'jmh-generator-annprocess',  # Benchmarking
}

# Known split-artifact vulnerabilities where API module != vulnerable module
SPLIT_ARTIFACT_MAP = {
    # artifact_name -> vulnerable_module (the one that must be present for CVE to apply)
    "log4j-api": "log4j-core",          # Log4j: API is safe, core is vulnerable
    "slf4j-api": "slf4j-ext",           # SLF4J: API is safe, ext had deserialization
    "spring-core": "spring-webmvc",     # Spring4Shell: needs webmvc specifically
    "jackson-annotations": "jackson-databind",  # Jackson deser: needs databind
    "commons-logging": None,            # Thin API, usually safe
}


def load_json(path):
    try:
        with open(path) as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def parse_all_poms(project_dir):
    """Parse all pom.xml files and build a dependency scope map."""
    poms = list(project_dir.glob("security-scan-repos/**/pom.xml"))
    dep_scope_map = {}  # "groupId:artifactId" -> {"scope": ..., "pom": ..., "version": ...}

    for pom_path in poms:
        try:
            tree = ET.parse(pom_path)
            root = tree.getroot()
            ns = ""
            if root.tag.startswith("{"):
                ns = root.tag.split("}")[0] + "}"

            rel_path = str(pom_path.relative_to(project_dir))

            for dep in root.iter(f"{ns}dependency"):
                gid = dep.findtext(f"{ns}groupId", "")
                aid = dep.findtext(f"{ns}artifactId", "")
                ver = dep.findtext(f"{ns}version", "")
                scope = dep.findtext(f"{ns}scope", "compile")
                key = f"{gid}:{aid}"

                # If we already have this dep, prefer the more restrictive scope info
                if key not in dep_scope_map:
                    dep_scope_map[key] = {
                        "groupId": gid, "artifactId": aid,
                        "version": ver, "scope": scope,
                        "pom": rel_path,
                    }
                elif scope in ("test", "provided", "plugin"):
                    # Only override if current is more restrictive
                    existing_scope = dep_scope_map[key]["scope"]
                    if existing_scope == "compile":
                        # Found in compile elsewhere, keep as compile (more relevant)
                        pass
                    else:
                        dep_scope_map[key]["scope"] = scope

            # Also capture plugins
            for plugin in root.iter(f"{ns}plugin"):
                gid = plugin.findtext(f"{ns}groupId", "org.apache.maven.plugins")
                aid = plugin.findtext(f"{ns}artifactId", "")
                if aid:
                    key = f"{gid}:{aid}"
                    if key not in dep_scope_map:
                        dep_scope_map[key] = {
                            "groupId": gid, "artifactId": aid,
                            "version": plugin.findtext(f"{ns}version", ""),
                            "scope": "plugin", "pom": rel_path,
                        }

        except ET.ParseError:
            continue

    return dep_scope_map


def load_sbom_components(project_dir):
    """Load SBOM and extract component list. Normalize for Maven groupId:artifactId lookups."""
    sbom = load_json(project_dir / "scan-results" / "sbom.syft.cyclonedx.json")
    components = set()
    for comp in sbom.get("components", []):
        name = comp.get("name", "")
        purl = comp.get("purl", "")
        components.add(name.lower())
        # Maven purl: pkg:maven/org.apache.avro/avro@1.11.0 -> artifact "avro", group:artifact "org.apache.avro:avro"
        if "maven" in purl:
            parts = purl.split("/")
            if len(parts) >= 3:
                artifact = parts[-1].split("@")[0]
                components.add(artifact.lower())
                if len(parts) >= 2:
                    group = parts[-2].split("/")[-1] if len(parts) > 2 else parts[-2]
                    components.add(f"{group}:{artifact}".lower())
    return components


def check_source_imports(project_dir, package_name):
    """Check if a package is actually imported in source code."""
    # Convert artifact name to likely Java package pattern
    # e.g., "commons-beanutils" -> "org.apache.commons.beanutils"
    # e.g., "spring-context" -> "org.springframework.context"
    import_patterns = []

    # Direct artifact name patterns
    artifact_clean = package_name.replace("-", ".").lower()
    import_patterns.append(artifact_clean)

    # Common group-to-package mappings
    GROUP_MAPPINGS = {
        "commons-": "org.apache.commons.",
        "spring-": "org.springframework.",
        "jackson-": "com.fasterxml.jackson.",
        "log4j": "org.apache.logging.log4j",
        "logback": "ch.qos.logback",
        "slf4j": "org.slf4j",
        "junit": "org.junit",
        "mockito": "org.mockito",
        "hamcrest": "org.hamcrest",
        "guava": "com.google.common",
        "gson": "com.google.gson",
        "httpclient": "org.apache.http",
        "axis": "org.apache.axis",
        "struts": "org.apache.struts",
        "xstream": "com.thoughtworks.xstream",
    }

    for prefix, java_pkg in GROUP_MAPPINGS.items():
        if package_name.lower().startswith(prefix):
            import_patterns.append(java_pkg)
            break

    # Search Java source files
    found_in = []
    is_test_only = True

    for src_file in project_dir.glob("security-scan-repos/**/*.java"):
        try:
            content = src_file.read_text(errors="ignore")
        except (OSError, UnicodeDecodeError):
            continue

        for pattern in import_patterns:
            if pattern in content.lower():
                rel_path = str(src_file.relative_to(project_dir))
                found_in.append(rel_path)
                # Check if this is test code
                path_lower = rel_path.lower()
                is_test_file = any(
                    p in path_lower for p in
                    ["/test/", "/tests/", "test.java", "tests.java",
                     "/it/", "/functional", "mock", "stub"]
                )
                if not is_test_file:
                    is_test_only = False
                break

    return {
        "found": len(found_in) > 0,
        "files": found_in[:5],  # Limit to 5 examples
        "test_only": is_test_only if found_in else None,
    }


def is_test_module_path(file_path):
    """Check if a file path is inside a test-only submodule."""
    path_lower = file_path.lower()
    for pattern in TEST_MODULE_PATTERNS:
        if re.search(rf"/{pattern}[/-]", path_lower):
            return True
        if path_lower.startswith(f"{pattern}/"):
            return True
    return False


def classify_finding(finding, dep_scope_map, sbom_components, project_dir):
    """Classify a single SCA finding as CONFIRMED/CONTEXTUAL/FALSE_POSITIVE/NEEDS_REVIEW."""
    pkg_name = finding.get("package", "")
    pkg_version = finding.get("version", "")
    cve_id = finding.get("cve_id", "")
    file_path = finding.get("file_path", "")

    result = {
        "cve_id": cve_id,
        "package": f"{pkg_name}@{pkg_version}",
        "scope": "unknown",
        "in_sbom": False,
        "imported_in_code": "unknown",
        "test_module": False,
        "split_artifact": None,
        "classification": "NEEDS_REVIEW",
        "reason": "",
    }

    # 1. Check Maven scope
    matched_scope = None
    for key, dep_info in dep_scope_map.items():
        if pkg_name.lower() in key.lower() or dep_info["artifactId"].lower() == pkg_name.lower():
            matched_scope = dep_info["scope"]
            result["scope"] = matched_scope
            break

    # 2. Check SBOM (normalize Maven group:artifact and artifact-only for transitive deps)
    pkg_lower = pkg_name.lower()
    result["in_sbom"] = (
        pkg_lower in sbom_components
        or (":" in pkg_lower and pkg_lower.split(":")[-1] in sbom_components)
    )

    # 3. Check if file path is in a test module
    if file_path:
        result["test_module"] = is_test_module_path(file_path)

    # 4. Check source imports (if not already classified)
    import_check = check_source_imports(project_dir, pkg_name)
    if import_check["found"]:
        if import_check["test_only"]:
            result["imported_in_code"] = "test_only"
        else:
            result["imported_in_code"] = "production"
    else:
        result["imported_in_code"] = "not_found"

    # 5. Check split-artifact pattern
    if pkg_name.lower() in SPLIT_ARTIFACT_MAP:
        vulnerable_module = SPLIT_ARTIFACT_MAP[pkg_name.lower()]
        if vulnerable_module:
            if vulnerable_module.lower() not in sbom_components:
                result["split_artifact"] = vulnerable_module
                result["classification"] = "FALSE_POSITIVE"
                result["reason"] = (
                    f"API module present but vulnerable module "
                    f"({vulnerable_module}) not in SBOM"
                )
                return result

    # 5.5 Check if this is a known test-only artifact
    if pkg_name.lower() in KNOWN_TEST_ARTIFACTS:
        result["classification"] = "FALSE_POSITIVE"
        result["reason"] = (
            f"'{pkg_name}' is a known test/build tool — "
            "never deployed to production regardless of POM scope"
        )
        return result

    # 5.6 Check if the POM declaring this dep is in a test submodule
    if matched_scope and matched_scope != "unknown":
        for key, dep_info in dep_scope_map.items():
            if pkg_name.lower() in key.lower():
                pom_path = dep_info.get("pom", "")
                if is_test_module_path(pom_path):
                    result["classification"] = "FALSE_POSITIVE"
                    result["reason"] = (
                        f"Declared in test-only submodule: {pom_path}"
                    )
                    return result
                break

    # 6. Classify based on evidence
    scope_class = SCOPE_CLASSIFICATION.get(matched_scope, "unknown")

    if scope_class == "test_only":
        result["classification"] = "FALSE_POSITIVE"
        result["reason"] = f"Dependency scope is '{matched_scope}' (test-only, not deployed)"

    elif scope_class == "build_only":
        result["classification"] = "FALSE_POSITIVE"
        result["reason"] = f"Dependency scope is '{matched_scope}' (build-time plugin, not deployed)"

    elif scope_class == "bom_only":
        result["classification"] = "NEEDS_REVIEW"
        result["reason"] = "BOM import scope — check managed dependencies individually"

    elif scope_class == "contextual":
        result["classification"] = "CONTEXTUAL"
        result["reason"] = (
            f"Scope is '{matched_scope}' — container/server provides this; "
            "verify deployment environment"
        )

    elif scope_class == "production":
        if result["in_sbom"]:
            result["classification"] = "CONFIRMED"
            result["reason"] = (
                "Compile/runtime scope AND present in SBOM — "
                "this artifact IS shipped to production"
            )
        elif result["imported_in_code"] == "production":
            result["classification"] = "CONFIRMED"
            result["reason"] = "Compile scope AND imported in production source code"
        elif result["imported_in_code"] == "test_only":
            result["classification"] = "CONTEXTUAL"
            result["reason"] = (
                "Compile scope but only imported in test files — "
                "may still be transitively loaded"
            )
        else:
            result["classification"] = "CONFIRMED"
            result["reason"] = "Compile/runtime scope — conservatively classified as confirmed"

    elif result["test_module"]:
        result["classification"] = "FALSE_POSITIVE"
        result["reason"] = "Finding is in a test-only submodule"

    elif result["in_sbom"]:
        result["classification"] = "CONFIRMED"
        result["reason"] = "Present in SBOM (shipped artifact)"

    else:
        result["classification"] = "NEEDS_REVIEW"
        result["reason"] = "Could not determine scope or SBOM presence"

    return result


def extract_sca_findings(project_dir):
    """Extract all SCA findings from scan results."""
    findings = []

    # Grype
    grype = load_json(project_dir / "scan-results" / "grype.json")
    for match in grype.get("matches", []):
        vuln = match.get("vulnerability", {})
        pkg = match.get("artifact", {})
        locations = pkg.get("locations", [{}])
        loc = locations[0].get("path", "") if locations else ""
        findings.append({
            "cve_id": vuln.get("id", ""),
            "package": pkg.get("name", ""),
            "version": pkg.get("version", ""),
            "severity": vuln.get("severity", ""),
            "tool": "Grype",
            "file_path": loc,
            "description": vuln.get("description", "")[:150],
        })

    # Trivy
    trivy = load_json(project_dir / "scan-results" / "trivy.json")
    for rg in trivy.get("Results", []):
        for vuln in rg.get("Vulnerabilities", []):
            findings.append({
                "cve_id": vuln.get("VulnerabilityID", ""),
                "package": vuln.get("PkgName", ""),
                "version": vuln.get("InstalledVersion", ""),
                "severity": vuln.get("Severity", ""),
                "tool": "Trivy",
                "file_path": rg.get("Target", ""),
                "description": vuln.get("Title", "")[:150],
            })

    return findings


def process_project(project_dir):
    """Validate all SCA findings for a project."""
    project_name = project_dir.name
    print(f"\n  Validating: {project_name}")
    print(f"  {'=' * 60}")

    # Check if Java project
    pom_files = list(project_dir.glob("security-scan-repos/**/pom.xml"))
    if not pom_files:
        print("    Not a Java/Maven project — skipping POM validation")
        return None

    print(f"    Found {len(pom_files)} pom.xml files")

    # Load data
    dep_scope_map = parse_all_poms(project_dir)
    sbom_components = load_sbom_components(project_dir)
    sca_findings = extract_sca_findings(project_dir)

    print(f"    Dependencies mapped: {len(dep_scope_map)}")
    print(f"    SBOM components: {len(sbom_components)}")
    print(f"    SCA findings to validate: {len(sca_findings)}")

    if not sca_findings:
        print("    No SCA findings to validate")
        return None

    # Deduplicate findings by CVE+package
    seen = set()
    unique_findings = []
    for f in sca_findings:
        key = f"{f['cve_id']}:{f['package']}"
        if key not in seen:
            seen.add(key)
            unique_findings.append(f)

    print(f"    Unique findings: {len(unique_findings)}")

    # Classify each finding
    results = []
    for finding in unique_findings:
        classification = classify_finding(
            finding, dep_scope_map, sbom_components, project_dir
        )
        results.append(classification)

    # Summary
    from collections import Counter
    class_counts = Counter(r["classification"] for r in results)
    print("\n    Classification Summary:")
    print(f"      CONFIRMED:      {class_counts.get('CONFIRMED', 0)}")
    print(f"      CONTEXTUAL:     {class_counts.get('CONTEXTUAL', 0)}")
    print(f"      FALSE_POSITIVE: {class_counts.get('FALSE_POSITIVE', 0)}")
    print(f"      NEEDS_REVIEW:   {class_counts.get('NEEDS_REVIEW', 0)}")

    # Save report
    output = {
        "project": project_name,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "pom_files": len(pom_files),
        "dependencies_mapped": len(dep_scope_map),
        "sbom_components": len(sbom_components),
        "total_sca_findings": len(sca_findings),
        "unique_findings": len(unique_findings),
        "summary": dict(class_counts),
        "validations": results,
    }

    out_path = project_dir / "scan-results" / "dependency-validation.json"
    with open(out_path, "w") as f:
        json.dump(output, f, indent=2)
    print(f"    Saved: {out_path}")

    return output


def main():
    parser = argparse.ArgumentParser(
        description="JARVIS POM Dependency False-Positive Validator"
    )
    parser.add_argument("--project-dir", help="Path to project directory")
    parser.add_argument("--pattern", help="Glob pattern (e.g. 'DBK-*')")
    args = parser.parse_args()

    print("=" * 70)
    print("  JARVIS POM Dependency Validator")
    print(f"  Date: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}")
    print("=" * 70)

    if args.project_dir:
        process_project(Path(args.project_dir))
    elif args.pattern:
        projects = sorted(PROJECTS_BASE.glob(args.pattern))
        projects = [p for p in projects if p.is_dir()]
        print(f"  Found {len(projects)} projects matching '{args.pattern}'")
        for p in projects:
            process_project(p)
    else:
        parser.print_help()
        sys.exit(1)

    print("\n" + "=" * 70)
    print("  COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    main()
