#!/usr/bin/env python3
"""
JARVIS Automation: Sierra Wireless modem status check.

Uses ModemManager (mmcli) to report modem state and suggest next steps.
Reference: Knowledge-Base/Sierra-Wireless-Modem-Not-Enabled-Troubleshooting.md
"""

import re
import subprocess
import sys


def run_cmd(cmd: list[str]) -> tuple[int, str]:
    """Run command; return (returncode, stdout+stderr)."""
    try:
        r = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=10,
        )
        return r.returncode, (r.stdout or "") + (r.stderr or "")
    except (FileNotFoundError, subprocess.TimeoutExpired) as e:
        return -1, str(e)


def main() -> int:
    code, out = run_cmd(["mmcli", "-L"])
    if code != 0:
        print("ModemManager not available or no modems found. Ensure ModemManager is installed and running.")
        print("  systemctl status ModemManager")
        return 1

    # Find first modem path
    match = re.search(r"Modem/(\d+)", out)
    if not match:
        print("No modem listed by ModemManager.")
        return 1

    modem_idx = match.group(1)
    code, out = run_cmd(["mmcli", "-m", modem_idx])
    if code != 0:
        print(f"Failed to get details for modem {modem_idx}.")
        return 1

    # Parse key lines (strip ANSI)
    out_plain = re.sub(r"\x1b\[[0-9;]*m", "", out)
    state = ""
    failed_reason = ""
    power = ""
    sim_slots = []

    for line in out_plain.splitlines():
        line = line.strip()
        if "state:" in line and "power state" not in line and "failed reason" not in line:
            state = line.split("state:")[-1].strip()
        elif "failed reason:" in line:
            failed_reason = line.split("failed reason:")[-1].strip()
        elif "power state:" in line:
            power = line.split("power state:")[-1].strip()
        elif "sim slot paths:" in line or "slot 1:" in line or "slot 2:" in line:
            sim_slots.append(line)

    # Summary
    print("Sierra modem status (JARVIS check)")
    print("-" * 50)
    print(f"  Modem index: {modem_idx}")
    print(f"  State:       {state}")
    if failed_reason:
        print(f"  Reason:      {failed_reason}")
    print(f"  Power:       {power}")
    if sim_slots:
        for s in sim_slots[:3]:
            print(f"  {s}")

    # Next step
    print()
    if state == "failed" and failed_reason == "sim-missing":
        print("Next step: Insert or reseat SIM in WWAN slot (often under battery/side tray).")
        print("Then run: mmcli -m 0   or re-run this script.")
        return 2  # distinct exit for sim-missing
    if state in ("disabled", "disabling"):
        print("Next step: sudo rfkill unblock wwan  ;  sudo mmcli -m " + modem_idx + " --enable")
        return 3
    if state in ("connected", "registered", "connecting"):
        print("Modem is operational.")
        return 0
    if state:
        print("See: Knowledge-Base/Sierra-Wireless-Modem-Not-Enabled-Troubleshooting.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
