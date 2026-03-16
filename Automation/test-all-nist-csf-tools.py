#!/usr/bin/env python3
"""
JARVIS: Test all NIST CSF 2.0 tools from full inventory.
Reads config/nist-csf-tool-inventory.yaml; runs test_command for each tool; records pass/fail, runtime, output size.
Outputs: Shared-Outputs/nist-csf-tool-runs/test_results.json for compare script.
"""

import json
import subprocess
import sys
import time
from pathlib import Path
from datetime import datetime, timezone

JARVIS_ROOT = Path(__file__).resolve().parent.parent
INVENTORY_YAML = JARVIS_ROOT / "config" / "nist-csf-tool-inventory.yaml"
OUT_DIR = JARVIS_ROOT / "Shared-Outputs" / "nist-csf-tool-runs"
RESULTS_JSON = OUT_DIR / "test_results.json"


def load_inventory():
    import yaml
    with open(INVENTORY_YAML, encoding="utf-8") as f:
        return yaml.safe_load(f)


def run_test(test_command: list, timeout_seconds: int) -> tuple[bool, float, int, str]:
    if not test_command:
        return False, 0.0, 0, "no test command"
    try:
        start = time.perf_counter()
        r = subprocess.run(
            test_command,
            capture_output=True,
            text=True,
            timeout=timeout_seconds or 30,
            cwd=str(JARVIS_ROOT),
        )
        elapsed = time.perf_counter() - start
        out = (r.stdout or "") + (r.stderr or "")
        return r.returncode == 0, elapsed, len(out), out[:500]
    except subprocess.TimeoutExpired:
        return False, float(timeout_seconds), 0, "timeout"
    except FileNotFoundError:
        return False, 0.0, 0, "command not found"
    except Exception as e:
        return False, 0.0, 0, str(e)


def main():
    if not INVENTORY_YAML.exists():
        print(f"Inventory not found: {INVENTORY_YAML}", file=sys.stderr)
        sys.exit(2)

    inv = load_inventory()
    tools = inv.get("tools", {})
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    results = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "tools": {},
    }

    for key, t in tools.items():
        test_cmd = t.get("test_command") or []
        if not test_cmd:
            results["tools"][key] = {"passed": False, "reason": "no_test_command", "runtime_seconds": 0, "output_size": 0}
            continue
        timeout = t.get("test_timeout_seconds") or 30
        passed, elapsed, out_size, out_preview = run_test(test_cmd, timeout)
        results["tools"][key] = {
            "passed": passed,
            "runtime_seconds": round(elapsed, 2),
            "output_size": out_size,
            "output_preview": out_preview[:200] if out_preview else None,
        }

    with open(RESULTS_JSON, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print(f"Test results: {RESULTS_JSON}")
    passed = sum(1 for v in results["tools"].values() if v.get("passed"))
    total = len(results["tools"])
    print(f"Passed: {passed}/{total}")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
