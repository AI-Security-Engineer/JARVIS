#!/usr/bin/env python3
"""JARVIS Cross-Platform Smoke Test.

Quick pass/fail check for cross-platform portability fixes.
Imports all Phase 2 fixed modules and runs the cross-platform test suite.

Usage:
    python3 Automation/smoke-test-cross-platform.py
    python3 Automation/smoke-test-cross-platform.py --verbose
    python3 Automation/smoke-test-cross-platform.py --junit-xml test-reports/cross-platform.xml

Exit codes:
    0 = all tests passed
    1 = one or more tests failed
    2 = setup/import error
"""

import argparse
import pathlib
import platform
import subprocess
import sys
import tempfile

JARVIS_ROOT = pathlib.Path(__file__).resolve().parent.parent
TEST_FILE = JARVIS_ROOT / "tests" / "test_cross_platform.py"


def _banner():
    print("=" * 60)
    print("  JARVIS Cross-Platform Smoke Test")
    print(f"  Platform:  {platform.system()} {platform.release()}")
    print(f"  Python:    {sys.version.split()[0]} ({sys.executable})")
    print(f"  JARVIS:    {JARVIS_ROOT}")
    print(f"  TempDir:   {tempfile.gettempdir()}")
    print("=" * 60)


def _check_imports() -> list[str]:
    """Verify all Phase 2 fixed modules import without errors."""
    errors = []
    modules_to_check = [
        JARVIS_ROOT / "Automation" / "load_credentials.py",
        JARVIS_ROOT / "Automation" / "run-assessment-scan.py",
    ]
    for mod_path in modules_to_check:
        if not mod_path.exists():
            errors.append(f"MISSING: {mod_path.name}")
            continue
        result = subprocess.run(
            [sys.executable, "-m", "py_compile", str(mod_path)],
            capture_output=True, text=True
        )
        if result.returncode != 0:
            errors.append(f"SYNTAX ERROR in {mod_path.name}: {result.stderr.strip()}")
        else:
            print(f"  [OK] {mod_path.name} — syntax valid")
    return errors


def _check_portability() -> list[str]:
    """Run static checks for known anti-patterns."""
    issues = []
    checks = [
        (JARVIS_ROOT / "Automation" / "jarvis-tool-bootstrap.py",
         "os.uname()", "replace with platform.node() / platform.system()"),
        (JARVIS_ROOT / "Automation" / "audit_local_tool_coverage.py",
         "os.uname()", "replace with platform.node()"),
        (JARVIS_ROOT / "Automation" / "validate_dates.py",
         "'python3'", "replace with sys.executable"),
        (JARVIS_ROOT / ".cursorrules",
         "/home/augustine/", "replace with ~/"),
    ]
    for path, pattern, remedy in checks:
        if not path.exists():
            issues.append(f"MISSING FILE: {path}")
            continue
        content = path.read_text(encoding="utf-8", errors="replace")
        if pattern in content:
            issues.append(f"ANTI-PATTERN '{pattern}' in {path.name} — {remedy}")
        else:
            print(f"  [OK] {path.name} — no '{pattern}'")
    return issues


def _run_unit_tests(verbose: bool, junit_xml: str | None) -> int:
    """Run tests/test_cross_platform.py via pytest."""
    cmd = [sys.executable, "-m", "pytest", str(TEST_FILE)]
    if verbose:
        cmd.append("-v")
    else:
        cmd.append("-q")
    if junit_xml:
        pathlib.Path(junit_xml).parent.mkdir(parents=True, exist_ok=True)
        cmd += [f"--junit-xml={junit_xml}"]

    print(f"\n  Running: {' '.join(cmd[2:])}")
    result = subprocess.run(cmd, cwd=str(JARVIS_ROOT))
    return result.returncode


def main() -> int:
    parser = argparse.ArgumentParser(
        description="JARVIS cross-platform smoke test runner."
    )
    parser.add_argument("--verbose", "-v", action="store_true",
                        help="Verbose pytest output")
    parser.add_argument("--junit-xml", metavar="PATH",
                        help="Write JUnit XML report to this path")
    args = parser.parse_args()

    _banner()

    print("\n[1] Import & Syntax Checks")
    import_errors = _check_imports()

    print("\n[2] Portability Anti-Pattern Checks")
    portability_issues = _check_portability()

    all_static_issues = import_errors + portability_issues
    if all_static_issues:
        print("\n  STATIC CHECK FAILURES:")
        for issue in all_static_issues:
            print(f"    ✗ {issue}")
    else:
        print("\n  All static checks passed.")

    print("\n[3] Unit Tests")
    if not TEST_FILE.exists():
        print(f"  ERROR: Test file not found: {TEST_FILE}")
        return 2

    test_rc = _run_unit_tests(args.verbose, args.junit_xml)

    print("\n" + "=" * 60)
    if all_static_issues or test_rc != 0:
        failed = len(all_static_issues)
        print(f"  RESULT: FAIL  (static issues: {failed}, test exit: {test_rc})")
        print("=" * 60)
        return 1
    else:
        print("  RESULT: PASS  — JARVIS is cross-platform ready")
        print("=" * 60)
        return 0


if __name__ == "__main__":
    sys.exit(main())
