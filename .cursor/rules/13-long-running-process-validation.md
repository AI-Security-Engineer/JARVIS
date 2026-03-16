# Long-Running Process Validation

**Priority**: CRITICAL
**Execution**: MANDATORY for any process expected to run longer than 2 minutes
**Last Updated**: 2026-02-12

---

## Purpose

Agents MUST NOT blindly run a long process and wait for a single timeout. Without checking progress, there is no way to know if the process is executing correctly, hanging, or stuck. Validation logic is required so the wait ends when progress is observed or when lack of progress is detected.

---

## Rule 1: Progress Validation Required

When starting a process that may run **longer than 2 minutes**:

1. **Do not** rely only on a single long timeout with no progress checks.
2. **Do** verify the process is making progress by checking its output (e.g. tail the log or terminal file) on an interval (e.g. every 45-60 seconds).
3. **Do** define what "done" looks like (completion marker in output) and what "no progress" means (no new output for N minutes).
4. **Do** end the wait when: completion is detected, or no progress for the defined threshold (treat as hung), or a maximum total time is reached.

---

## Rule 2: Use the Progress-Check Runner When Possible

For the security scan pipeline and other Automation scripts that stream output:

  python3 Automation/run_with_progress_check.py -- python3 Automation/security-scan-unified-workflow.py --repo owner/repo --project-name "Name-Security-Assessment"

- Script: Automation/run_with_progress_check.py
- Behavior: Runs the command, streams output to Shared-Outputs/logs/run_PID.log, polls every 45s.
- Exit: 0 when Done./COMPLETE seen; 2 when no new output for 5 min (hung); 3 when total time over 60 min.
- Options: --poll N, --no-progress N, --timeout N

---

## Rule 3: If Not Using the Runner - Poll Explicitly

If the process is run in the background or output goes to a terminal/log file:

1. Start the process (output to a known log path or use the terminal file in terminals/).
2. Loop: Every 45-60 seconds, read the last N lines of the log (tail or read the terminal file).
3. Check: Is there a completion marker? Has the log grown since last check?
4. Decide: If completed report success and stop. If no new output for 5 minutes report possibly hung and stop. If total time over max report timeout and stop.
5. Report the outcome and if hung/timeout the log path for inspection.

---

## Rule 4: Completion and Hung Criteria

- Completion: Process exit code 0 and/or a known completion string in output (Done., COMPLETE, Security scan complete).
- No progress (hung): No new lines or no increase in log size for 5 minutes (configurable).
- Timeout: Total elapsed time exceeds maximum (e.g. 30-60 min for a full scan).

---

## Enforcement

Agents: When invoking long-running commands, use run_with_progress_check.py or implement an explicit poll-and-check loop. Do not run with a single long timeout and no progress validation.

_JARVIS Framework Version: 2.1_
