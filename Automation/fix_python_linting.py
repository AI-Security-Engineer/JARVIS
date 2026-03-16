#!/usr/bin/env python3
"""
Fix Python linting errors, particularly E501 (line too long) errors.
Uses ruff's auto-fix capabilities to fix what can be automatically fixed.
"""
import os
import subprocess
import sys
from pathlib import Path

def run_ruff_fix():
    """Run ruff with auto-fix to fix linting errors"""
    print("Running ruff to auto-fix linting errors...")

    # First, try to fix what can be automatically fixed
    result = subprocess.run(
        ['pre-commit', 'run', 'ruff', '--all-files'],
        capture_output=True,
        text=True
    )

    # Count remaining errors
    error_count = sum(
        result.stdout.count(code)
        for code in ("E501", "E722", "E402", "E701")
    )

    print(f"\nRemaining errors after auto-fix: ~{error_count}")
    print("\nNote: Some errors may require manual intervention.")
    print("E501 (line too long) errors that can't be auto-fixed may need manual line breaks.")

    return result.returncode

if __name__ == '__main__':
    os.chdir(str(Path(__file__).resolve().parent.parent))
    exit_code = run_ruff_fix()
    sys.exit(exit_code)
