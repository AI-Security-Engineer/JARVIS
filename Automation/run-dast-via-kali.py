#!/usr/bin/env python3
"""
JARVIS: Run DAST (ZAP or nuclei) on Kali VM via SSH.

Uses Kali SSH credentials from jarvis-credentials/credentials.env
(Automation/kali_credentials.py). Defender-only: scan-only, no exploit execution.
Per .cursor/rules/27-cyber-range-red-team-workflow.md.

Usage:
  source Automation/load-credentials.sh
  python3 Automation/run-dast-via-kali.py --url https://your-app.example.com --tool zap --output-dir ~/Cursor_Projects/Projects/MyAssessment/dast
  python3 Automation/run-dast-via-kali.py --url https://your-app.example.com --tool nuclei --output-dir ./dast-out

Requires: Kali VM reachable via SSH; ZAP and/or nuclei installed on Kali.
References: Documentation/SAST-DAST-IAST-RESP-SCA-SBOM-PROXMOX-SHORT-TERM-PLAN.md
"""
import argparse
import subprocess
import sys
from pathlib import Path

JARVIS_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(JARVIS_ROOT))

from Automation.kali_credentials import get_kali_credentials


def ssh_run(host: str, user: str, command: str, key_path: str = "", timeout: int = 600) -> subprocess.CompletedProcess:
    """Run command on Kali via SSH. Uses key_path if set."""
    cmd = [
        "ssh",
        "-o", "ConnectTimeout=15",
        "-o", "StrictHostKeyChecking=accept-new",
        "-o", "BatchMode=yes",
    ]
    if key_path and Path(key_path).expanduser().exists():
        cmd.extend(["-i", str(Path(key_path).expanduser())])
    cmd.extend([f"{user}@{host}", command])
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)


def scp_from(host: str, user: str, remote_path: str, local_path: Path, key_path: str = "") -> bool:
    """Copy remote_path from Kali to local_path."""
    cmd = [
        "scp",
        "-o", "ConnectTimeout=15",
        "-o", "StrictHostKeyChecking=accept-new",
        "-o", "BatchMode=yes",
    ]
    if key_path and Path(key_path).expanduser().exists():
        cmd.extend(["-i", str(Path(key_path).expanduser())])
    cmd.extend([f"{user}@{host}:{remote_path}", str(local_path)])
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    return r.returncode == 0


def run_zap(kali: dict, url: str, output_dir: Path) -> bool:
    """Run ZAP baseline on Kali; fetch report to output_dir. Uses wrapper at ~/bin/zap-baseline.py (zaproxy -cmd -quickurl) or zap-baseline.py in PATH."""
    host, user, key_path = kali["host"], kali["user"], kali.get("key_path") or ""
    remote_report = "/tmp/jarvis_zap_report.html"
    # Prefer wrapper on VM: /home/jarvis/bin/zap-baseline.py (native zaproxy -cmd -quickurl); else zap-baseline.py in PATH
    zap_cmd = "/home/jarvis/bin/zap-baseline.py" if user == "jarvis" else "zap-baseline.py"
    cmd = f"{zap_cmd} -t {url!r} -r {remote_report} 2>/dev/null || true"
    print(f"Running ZAP baseline on Kali ({host}) against {url} ...", file=sys.stderr)
    result = ssh_run(host, user, cmd, key_path, timeout=900)
    if result.returncode != 0 and result.stderr:
        print(result.stderr, file=sys.stderr)
    # Try to copy report (may not exist if zap-baseline.py not in PATH or different name)
    local_report = output_dir / "zap-baseline-report.html"
    if scp_from(host, user, remote_report, local_report, key_path):
        print(f"  Report saved: {local_report}", file=sys.stderr)
        return True
    # Fallback: capture stdout as report if ZAP wrote to stdout
    if result.stdout:
        local_report.write_text(result.stdout)
        print(f"  Output saved: {local_report}", file=sys.stderr)
        return True
    print("  No report file retrieved; ensure zap-baseline.py is on Kali PATH.", file=sys.stderr)
    return False


def run_nuclei(kali: dict, url: str, output_dir: Path) -> bool:
    """Run nuclei on Kali; fetch results to output_dir."""
    host, user, key_path = kali["host"], kali["user"], kali.get("key_path") or ""
    remote_out = "/tmp/jarvis_nuclei_out.txt"
    cmd = f"nuclei -u {url!r} -o {remote_out} 2>/dev/null; cat {remote_out} 2>/dev/null || true"
    print(f"Running nuclei on Kali ({host}) against {url} ...", file=sys.stderr)
    result = ssh_run(host, user, cmd, key_path, timeout=900)
    local_out = output_dir / "nuclei-results.txt"
    if result.stdout:
        local_out.write_text(result.stdout)
        print(f"  Results saved: {local_out}", file=sys.stderr)
        return True
    if scp_from(host, user, remote_out, local_out, key_path):
        print(f"  Results saved: {local_out}", file=sys.stderr)
        return True
    print("  No output; ensure nuclei is installed on Kali.", file=sys.stderr)
    return False


def main() -> int:
    parser = argparse.ArgumentParser(description="Run DAST (ZAP or nuclei) on Kali VM via SSH.")
    parser.add_argument("--url", required=True, help="Application URL to scan (e.g. https://app.example.com)")
    parser.add_argument("--tool", choices=["zap", "nuclei"], required=True, help="DAST tool to run on Kali")
    parser.add_argument("--output-dir", default="./dast-out", help="Local directory for reports (default: ./dast-out)")
    args = parser.parse_args()

    creds = get_kali_credentials()
    if not creds:
        print("Error: Kali credentials not found. Set KALI_SSH_HOST (and KALI_SSH_USER, KALI_SSH_KEY_PATH) in jarvis-credentials/credentials.env", file=sys.stderr)
        return 1

    out = Path(args.output_dir).expanduser().resolve()
    out.mkdir(parents=True, exist_ok=True)

    if args.tool == "zap":
        ok = run_zap(creds, args.url, out)
    else:
        ok = run_nuclei(creds, args.url, out)

    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
