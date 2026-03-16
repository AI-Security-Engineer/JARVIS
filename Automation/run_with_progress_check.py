#!/usr/bin/env python3
"""Run long-running command with progress validation. Polls log; exits on completion, hung, or timeout."""
import os
import subprocess
import sys
import time
from pathlib import Path

JARVIS_ROOT = Path(__file__).resolve().parent.parent
LOG_DIR = JARVIS_ROOT / "Shared-Outputs" / "logs"
POLL = 45
NO_PROGRESS = 300
MAX_TOTAL = 3600
DONE_MARKERS = ("Done.", "COMPLETE", "Security scan complete")

def main():
    if "--" not in sys.argv:
        print("Usage: run_with_progress_check.py [--poll N] [--no-progress N] [--timeout N] -- cmd ...", file=sys.stderr)
        sys.exit(4)
    idx = sys.argv.index("--")
    cmd = sys.argv[idx + 1:]
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    log_path = LOG_DIR / ("run_%s.log" % os.getpid())
    f = open(log_path, "w")
    proc = subprocess.Popen(cmd, cwd=str(JARVIS_ROOT), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
    last_progress = time.monotonic()
    start = last_progress
    try:
        while True:
            line = proc.stdout.readline()
            if line:
                f.write(line)
                f.flush()
                last_progress = time.monotonic()
                if any(m in line for m in DONE_MARKERS):
                    proc.wait()
                    f.close()
                    sys.exit(proc.returncode if proc.returncode is not None else 0)
            elif proc.poll() is not None:
                f.close()
                sys.exit(proc.returncode if proc.returncode == 0 else 1)
            time.sleep(POLL)
            now = time.monotonic()
            if now - last_progress >= NO_PROGRESS:
                proc.terminate()
                proc.wait(timeout=15)
                f.write("\n# HUNG\n")
                f.close()
                print("No progress for %ss. Log: %s" % (NO_PROGRESS, log_path), file=sys.stderr)
                sys.exit(2)
            if now - start >= MAX_TOTAL:
                proc.terminate()
                proc.wait(timeout=15)
                f.write("\n# TIMEOUT\n")
                f.close()
                sys.exit(3)
    except KeyboardInterrupt:
        proc.terminate()
        f.close()
        sys.exit(130)

if __name__ == "__main__":
    main()
