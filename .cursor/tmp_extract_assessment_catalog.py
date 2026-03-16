#!/usr/bin/env python3
"""Extract languages, build tools, and frameworks from security assessment folders."""

import json
import os
from pathlib import Path
from collections import defaultdict

PROJECTS = Path("/home/tgg/Cursor_Projects/Projects")
EXCLUDE = ("Archives", ".archived-superseded", "identify/threat-model", "Security-Assessment-Threat-Models")

languages = set()
types_ecosystems = set()
frameworks = set()

# Framework/package manager mappings
ECOSYSTEM_MAP = {
    "java-archive": "Maven/Gradle (Java)",
    "maven-plugin": "Maven",
    "gradle-plugin": "Gradle",
    "npm": "npm",
    "yarn": "yarn",
    "pnpm": "pnpm",
    "pip": "pip",
    "python-package": "pip",
    "gem": "RubyGems",
    "go-module": "Go modules",
    "cargo": "Cargo",
    "nuget": "NuGet",
    "composer": "Composer",
    "cocoapods": "CocoaPods",
    "rust-cargo": "Cargo",
}

FRAMEWORK_PATTERNS = {
    "spring": "Spring",
    "spring-boot": "Spring Boot",
    "react": "React",
    "angular": "Angular",
    "vue": "Vue",
    "express": "Express",
    "django": "Django",
    "flask": "Flask",
    "next": "Next.js",
    "nestjs": "NestJS",
}

def scan_syft_sbom(path):
    try:
        with open(path) as f:
            data = json.load(f)
    except (json.JSONDecodeError, OSError):
        return
    artifacts = data.get("artifacts", [])
    for a in artifacts:
        if lang := a.get("language"):
            languages.add(lang)
        if t := a.get("type"):
            types_ecosystems.add(t)
            if t in ECOSYSTEM_MAP:
                types_ecosystems.add(ECOSYSTEM_MAP[t])
        name = (a.get("name") or "").lower()
        for p, fw in FRAMEWORK_PATTERNS.items():
            if p in name:
                frameworks.add(fw)
                break

def scan_cyclonedx(path):
    try:
        with open(path) as f:
            data = json.load(f)
    except (json.JSONDecodeError, OSError):
        return
    comps = data.get("components", [])
    for c in comps:
        t = c.get("type")
        if t == "library" or t == "application":
            purl = c.get("purl", "")
            if "maven" in purl:
                languages.add("java")
                types_ecosystems.add("Maven")
            elif "npm" in purl or "pkg:npm" in purl:
                languages.add("javascript")
                types_ecosystems.add("npm")
            elif "pypi" in purl or "pkg:pypi" in purl:
                languages.add("python")
                types_ecosystems.add("pip")
            elif "golang" in purl or "pkg:golang" in purl:
                languages.add("go")
                types_ecosystems.add("Go modules")
        name = (c.get("name") or "").lower()
        for p, fw in FRAMEWORK_PATTERNS.items():
            if p in name:
                frameworks.add(fw)
                break

def main():
    assessment_folders = []
    sbom_count = 0

    for root, dirs, files in os.walk(PROJECTS, topdown=True):
        if any(ex in root for ex in EXCLUDE):
            dirs[:] = []
            continue
        if "Security-Assessment" in root:
            folder = Path(root)
            # Consider parent if we're in a subdir
            parts = folder.parts
            for i, p in enumerate(parts):
                if "Security-Assessment" in p:
                    assessment_folders.append(str(Path(*parts[: i + 1])))
                    break

        # syft-sbom.json (scan-results)
        if "syft-sbom.json" in files:
            p = Path(root) / "syft-sbom.json"
            scan_syft_sbom(p)
            sbom_count += 1

        # sbom.syft.cyclonedx.json (artifacts)
        for f in files:
            if "syft" in f and "cyclonedx" in f and f.endswith(".json"):
                scan_cyclonedx(Path(root) / f)
                sbom_count += 1

    # Also grep scan results for pom.xml, package.json, etc.
    for root, dirs, files in os.walk(PROJECTS, topdown=True):
        if any(ex in root for ex in EXCLUDE):
            dirs[:] = []
            continue
        for f in files:
            if f in ("semgrep.json", "trivy.json", "grype.json"):
                p = Path(root) / f
                try:
                    content = p.read_text(errors="ignore")[:50000]
                    if "pom.xml" in content:
                        types_ecosystems.add("Maven")
                        languages.add("java")
                    if "package.json" in content:
                        types_ecosystems.add("npm")
                        languages.add("javascript")
                    if "build.gradle" in content or "build.gradle.kts" in content:
                        types_ecosystems.add("Gradle")
                        languages.add("java")
                    if "requirements.txt" in content:
                        types_ecosystems.add("pip")
                        languages.add("python")
                    if "go.mod" in content:
                        types_ecosystems.add("Go modules")
                        languages.add("go")
                except OSError:
                    pass

    # Dedupe assessment folders
    unique_folders = sorted(set(assessment_folders))

    # COMPREHENSIVE reports for framework mentions
    for root, dirs, files in os.walk(PROJECTS, topdown=True):
        if any(ex in root for ex in EXCLUDE):
            dirs[:] = []
            continue
        for f in files:
            if f.startswith("COMPREHENSIVE") and f.endswith(".md"):
                p = Path(root) / f
                try:
                    content = p.read_text(errors="ignore")[:80000]
                    for ptn, fw in FRAMEWORK_PATTERNS.items():
                        if ptn in content.lower():
                            frameworks.add(fw)
                except OSError:
                    pass

    print("=== ASSESSMENT FOLDER COUNT ===")
    print(len(unique_folders))
    print()
    print("=== LANGUAGES ===")
    lang_sorted = sorted(languages, key=str.lower)
    print(", ".join(lang_sorted))
    print()
    print("=== BUILD TOOLS / PACKAGE MANAGERS ===")
    build_sorted = sorted(types_ecosystems, key=str.lower)
    print(", ".join(build_sorted))
    print()
    print("=== FRAMEWORKS ===")
    fw_sorted = sorted(frameworks, key=str.lower)
    print(", ".join(fw_sorted))
    print()
    print("=== SBOM FILES SCANNED ===")
    print(sbom_count)

if __name__ == "__main__":
    main()
