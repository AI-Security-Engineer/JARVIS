#!/usr/bin/env python3
"""
JARVIS Tool Runner -- sudo-aware command execution for security tools.

Provides a unified interface for running CLI tools that may or may not
require elevated privileges. Supports three modes:

  JARVIS_SUDO_MODE=auto   (default) Try without sudo first; retry with
                           sudo only for tools in SUDO_CANDIDATES and
                           only when the first attempt fails with permission error.
  JARVIS_SUDO_MODE=always  Prefix every tool invocation with sudo.
  JARVIS_SUDO_MODE=never   Never use sudo; fail on permission errors.

Usage:
  from Automation.tool_runner import run_tool, find_tool

  result = run_tool("nmap", ["-sV", "10.0.0.1"])       # auto-detect
  result = run_tool("masscan", ["-p1-65535"], sudo=True) # force sudo
  info   = find_tool("docker")                           # path + sudo check

Environment variables:
  JARVIS_SUDO_MODE     auto | always | never  (default: auto)
  JARVIS_TOOL_TIMEOUT  Default timeout in seconds (default: 600)

Author: JARVIS Framework
Date: 2026-02-11
"""

import os
import shutil
import subprocess
import sys
from dataclasses import dataclass
from typing import Any, Dict, List, Optional


# -- Configuration -----------------------------------------------------------

SUDO_CANDIDATES = {
    "nmap", "masscan", "naabu",
    "docker", "docker-scout",
    "nikto", "zap-baseline.py", "zaproxy",
    "systemctl", "apt", "dpkg",
}

NEVER_SUDO = {
    "semgrep", "checkov", "pip", "pip3", "pipx", "python3",
}

DEFAULT_TIMEOUT = int(os.environ.get("JARVIS_TOOL_TIMEOUT", "600"))


def _get_sudo_mode() -> str:
    mode = os.environ.get("JARVIS_SUDO_MODE", "auto").lower().strip()
    return mode if mode in ("auto", "always", "never") else "auto"


def _has_sudo() -> bool:
    return shutil.which("sudo") is not None


def _build_cmd(tool: str, args: List[str], use_sudo: bool) -> List[str]:
    tool_path = shutil.which(tool)
    if not tool_path:
        for p in ["/usr/sbin", "/sbin", "/usr/local/sbin"]:
            candidate = os.path.join(p, tool)
            if os.path.isfile(candidate) and os.access(candidate, os.X_OK):
                tool_path = candidate
                break
    if not tool_path and use_sudo and _has_sudo():
        try:
            r = subprocess.run(["sudo", "which", tool],
                               capture_output=True, text=True, timeout=5)
            if r.returncode == 0 and r.stdout.strip():
                tool_path = r.stdout.strip()
        except Exception:
            pass
    if not tool_path:
        tool_path = tool
    cmd = [tool_path] + args
    if use_sudo:
        cmd = ["sudo"] + cmd
    return cmd


def _is_permission_error(returncode: int, stderr: str) -> bool:
    if returncode == 0:
        return False
    lo = stderr.lower()
    return any(s in lo for s in (
        "permission denied", "operation not permitted", "eacces",
        "requires root", "must be root", "need to be root",
        "run as root", "insufficient privileges", "you must be root",
        "requires elevated privileges", "socket: operation not permitted",
    ))


# -- Public API --------------------------------------------------------------

@dataclass
class ToolResult:
    """Result of a tool invocation."""
    tool: str
    command: List[str]
    returncode: int
    stdout: str
    stderr: str
    used_sudo: bool
    timed_out: bool = False
    error: Optional[str] = None

    @property
    def success(self) -> bool:
        return self.returncode in (0, 1) and not self.timed_out

    def to_dict(self) -> Dict[str, Any]:
        return {
            "tool": self.tool,
            "command": " ".join(self.command),
            "returncode": self.returncode,
            "used_sudo": self.used_sudo,
            "timed_out": self.timed_out,
            "error": self.error,
        }


def run_tool(
    tool: str,
    args: Optional[List[str]] = None,
    sudo: Optional[bool] = None,
    timeout: Optional[int] = None,
    cwd: Optional[str] = None,
    env: Optional[Dict[str, str]] = None,
    capture: bool = True,
) -> ToolResult:
    """Run a security tool with sudo-aware execution.

    Args:
        tool: Binary name (e.g. "nmap", "trivy", "semgrep")
        args: Command arguments
        sudo: Force sudo (True/False) or None for auto-detection
        timeout: Timeout in seconds (default from env or 600)
        cwd: Working directory
        env: Additional environment variables
        capture: Capture stdout/stderr (default True)

    Returns:
        ToolResult with command output and metadata
    """
    args = args or []
    timeout = timeout or DEFAULT_TIMEOUT
    mode = _get_sudo_mode()

    if tool in NEVER_SUDO:
        use_sudo = False
    elif sudo is True:
        use_sudo = True
    elif sudo is False:
        use_sudo = False
    elif mode == "always":
        use_sudo = _has_sudo()
    elif mode == "never":
        use_sudo = False
    else:
        use_sudo = False

    run_env = os.environ.copy()
    if env:
        run_env.update(env)

    cmd = _build_cmd(tool, args, use_sudo)
    try:
        r = subprocess.run(
            cmd, capture_output=capture, text=True,
            timeout=timeout, cwd=cwd, env=run_env,
        )
        result = ToolResult(
            tool=tool, command=cmd, returncode=r.returncode,
            stdout=r.stdout if capture else "",
            stderr=r.stderr if capture else "",
            used_sudo=use_sudo,
        )
        # Auto-retry with sudo on permission error
        if (mode == "auto" and not use_sudo and tool not in NEVER_SUDO
                and _has_sudo()
                and _is_permission_error(r.returncode, r.stderr if capture else "")):
            cmd_sudo = _build_cmd(tool, args, use_sudo=True)
            try:
                r2 = subprocess.run(
                    cmd_sudo, capture_output=capture, text=True,
                    timeout=timeout, cwd=cwd, env=run_env,
                )
                result = ToolResult(
                    tool=tool, command=cmd_sudo, returncode=r2.returncode,
                    stdout=r2.stdout if capture else "",
                    stderr=r2.stderr if capture else "",
                    used_sudo=True,
                )
            except subprocess.TimeoutExpired:
                result = ToolResult(
                    tool=tool, command=cmd_sudo, returncode=-1,
                    stdout="", stderr="", used_sudo=True, timed_out=True,
                    error=f"Timed out after {timeout}s (with sudo)",
                )
        return result
    except subprocess.TimeoutExpired:
        return ToolResult(
            tool=tool, command=cmd, returncode=-1,
            stdout="", stderr="", used_sudo=use_sudo, timed_out=True,
            error=f"Timed out after {timeout}s",
        )
    except FileNotFoundError:
        return ToolResult(
            tool=tool, command=cmd, returncode=-1,
            stdout="", stderr="", used_sudo=use_sudo,
            error=f"Tool not found: {tool}",
        )
    except PermissionError as e:
        if mode == "auto" and not use_sudo and _has_sudo() and tool not in NEVER_SUDO:
            return run_tool(tool, args, sudo=True, timeout=timeout,
                            cwd=cwd, env=env, capture=capture)
        return ToolResult(
            tool=tool, command=cmd, returncode=-1,
            stdout="", stderr="", used_sudo=use_sudo,
            error=f"Permission error: {e}",
        )


def find_tool(tool: str) -> Dict[str, Any]:
    """Find a tool and determine if it needs sudo."""
    path = shutil.which(tool)
    needs_sudo = False
    version = None
    installed = path is not None

    if not installed:
        for p in ["/usr/sbin", "/sbin", "/usr/local/sbin"]:
            candidate = os.path.join(p, tool)
            if os.path.isfile(candidate):
                path = candidate
                installed = True
                needs_sudo = True
                break

    if not installed and _has_sudo():
        try:
            r = subprocess.run(["sudo", "which", tool],
                               capture_output=True, text=True, timeout=5)
            if r.returncode == 0 and r.stdout.strip():
                path = r.stdout.strip()
                installed = True
                needs_sudo = True
        except Exception:
            pass

    if installed and path:
        for flag in ["--version", "-V", "-v", "version"]:
            try:
                cmd = ["sudo", path, flag] if needs_sudo else [path, flag]
                r = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
                output = (r.stdout + r.stderr).strip()
                if output and len(output) < 500:
                    for line in output.splitlines():
                        line = line.strip()
                        if line and len(line) > 3:
                            version = line[:200]
                            break
                if version:
                    break
            except Exception:
                continue

    if installed and not needs_sudo and tool in SUDO_CANDIDATES:
        needs_sudo = True

    return {
        "tool": tool, "path": path, "installed": installed,
        "needs_sudo": needs_sudo, "version": version,
    }


def check_sudo_available() -> Dict[str, Any]:
    """Check sudo availability and passwordless status."""
    has = _has_sudo()
    passwordless = False
    if has:
        try:
            r = subprocess.run(["sudo", "-n", "true"],
                               capture_output=True, text=True, timeout=5)
            passwordless = r.returncode == 0
        except Exception:
            pass
    return {
        "sudo_available": has,
        "passwordless_sudo": passwordless,
        "sudo_mode": _get_sudo_mode(),
    }


# -- CLI ---------------------------------------------------------------------

def main() -> int:
    import argparse
    import json

    parser = argparse.ArgumentParser(description="JARVIS Tool Runner")
    sub = parser.add_subparsers(dest="action")

    find_p = sub.add_parser("find", help="Find tool and check sudo")
    find_p.add_argument("tool")

    run_p = sub.add_parser("run", help="Run a tool")
    run_p.add_argument("tool")
    run_p.add_argument("args", nargs="*")
    run_p.add_argument("--sudo", action="store_true", default=None)
    run_p.add_argument("--no-sudo", action="store_true")
    run_p.add_argument("--timeout", type=int, default=None)

    sub.add_parser("check", help="Check sudo availability")

    inv_p = sub.add_parser("inventory", help="Inventory known tools")
    inv_p.add_argument("--json", dest="json_out", action="store_true")

    args = parser.parse_args()

    if args.action == "find":
        info = find_tool(args.tool)
        print(json.dumps(info, indent=2))
        return 0 if info["installed"] else 1
    elif args.action == "run":
        sudo_flag = True if args.sudo else (False if args.no_sudo else None)
        result = run_tool(args.tool, args.args, sudo=sudo_flag, timeout=args.timeout)
        if result.stdout:
            print(result.stdout, end="")
        if result.stderr:
            print(result.stderr, end="", file=sys.stderr)
        if result.error:
            print(f"Error: {result.error}", file=sys.stderr)
        return result.returncode if result.returncode >= 0 else 1
    elif args.action == "check":
        print(json.dumps(check_sudo_available(), indent=2))
        return 0
    elif args.action == "inventory":
        all_tools = sorted(SUDO_CANDIDATES | NEVER_SUDO | {
            "trivy", "grype", "osv-scanner", "syft", "gitleaks",
            "trufflehog", "hadolint", "nuclei", "httpx", "ffuf",
            "gobuster", "whatweb", "wpscan", "sqlmap",
        })
        for t in all_tools:
            info = find_tool(t)
            status = "installed" if info["installed"] else "MISSING"
            sudo_note = " (needs sudo)" if info["needs_sudo"] else ""
            print(f"  {t:20s} {status:10s}{sudo_note}")
        return 0
    else:
        parser.print_help()
        return 1


if __name__ == "__main__":
    sys.exit(main())
