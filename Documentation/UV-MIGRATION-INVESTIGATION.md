# uv vs pip/pipx/venv — Investigation and Migration Plan

**Purpose:** Evaluate leveraging **uv** (Astral) instead of pip/pipx/venv across the JARVIS codebase for significant performance gains where applicable.

**References:** [uv docs](https://docs.astral.sh/uv/), [uv vs pip benchmarks](https://docs.bswen.com/blog/2026-03-05-uv-vs-pip/), [uvx vs pipx](https://docs.bswen.com/blog/2026-03-05-uvx-vs-pipx/).

---

## 1. Performance summary (uv vs pip/pipx)

| Scenario | pip / pipx | uv | Typical speedup |
|----------|------------|-----|------------------|
| Cold install (e.g. JupyterLab) | ~21 s | ~2.6 s | **~8x** |
| Cold dependency resolution (complex) | ~45 s | ~0.5 s | **~90x** |
| Warm installs (cached) | baseline | 10–40x faster | **10–40x** |
| CLI tool run (ephemeral) | pipx run | uvx | **10–100x** |
| Venv create + install -r requirements.txt | venv + pip | uv venv + uv pip | **5–20x** |

**Why uv is faster:** Rust implementation, parallel resolution, aggressive caching, fewer network round-trips. **uvx** runs tools without installing (like `pipx run` but much faster). **uv tool install** is the long-lived alternative to pipx.

---

## 2. Current JARVIS usage

### 2.1 Already using uv

| Location | Usage |
|----------|--------|
| **Brewfile** | `brew "uv"` (macOS) |
| **install-jarvis-macos.sh** | Install uv via brew; create `.venv` with `uv venv` + `uv pip install -r requirements.txt` if uv present |
| **activate-venv.sh** | Prefer uv for creating/using .venv; fallback to `python3 -m venv` + pip |
| **INSTALL-MACOS.md** | Documents uv as preferred for venv and deps |

### 2.2 Still using pip / pipx / venv only

| Category | Files / areas | Current usage |
|----------|----------------|---------------|
| **CI** | `.github/workflows/jarvis-bootstrap.yml` | `pip install pytest`, `pipx install semgrep` / `checkov` (macOS job) |
| **Bootstrap** | `Automation/jarvis-tool-bootstrap.py` | Install strategies: `pip`, `pip_user`, `pipx`; no uv/uvx strategy |
| **Restore / migrate** | `restore-jarvis.sh`, `backup-and-migrate-to-thinkblack.sh`, `fix-roguapurple-restore.sh` | `pip3 install -r requirements.txt` or `python3 -m venv` + pip |
| **Debian install** | `scripts/install-jarvis-debian.sh` | `python3 -m venv`, `pip install -r requirements.txt` |
| **SLM / lab** | `install-slm-throughput-lab.sh`, `setup-llama-throughput-lab.sh`, `slm-adaptive-prompt.sh`, `run_adaptive_prompt.py` | `python3 -m venv` + pip for lab .venv |
| **IaC** | `Automation/iac/run-ansible.sh`, `Automation/iac/README.md` | `pip3 install ansible` |
| **Error messages** | Many Automation/*.py and scripts/*.py | Print "pip install X" or "pipx install X" when a dependency is missing |
| **Docs** | CROSS-PLATFORM-SETUP.md, SAST/DAST docs, USERS-GUIDE.md, etc. | Recommend pip/pipx |

---

## 3. Replacement candidates (by impact)

### High impact (CI and one-time setup)

1. **GitHub Actions (jarvis-bootstrap.yml)**
   - **Current:** `pip install pytest`, `pipx install semgrep` / `checkov` (macOS).
   - **Change:** Install uv (e.g. `pip install uv` or [astral-sh/setup-uv](https://github.com/astral-sh/setup-uv)); use `uv venv` + `uv pip install -r requirements.txt` for project deps, `uv pip install pytest` or run tests with uv; use `uv tool install semgrep checkov` (or `uvx` for ephemeral) on macOS job.
   - **Benefit:** Faster CI (especially dependency install and tool install).

2. **jarvis-tool-bootstrap.py**
   - **Current:** Only pip/pip_user/pipx strategies for Python tools (e.g. semgrep, checkov).
   - **Change:** Add `uv` strategy: prefer `uv tool install <pkg>` (or `uvx` for run-once), and/or `uv pip install <pkg>` inside a managed venv. Keep pip/pipx as fallback when uv not present.
   - **Benefit:** Faster tool install on dev and CI when uv is available.

3. **install-jarvis-macos.sh** (already uses uv for .venv)
   - Optional: use `uv tool install semgrep checkov` instead of pipx so one tool handles both venv and CLI tools (or keep pipx as fallback if uv tool install has different behavior for some packages).

### Medium impact (restore / migrate / Debian)

4. **restore-jarvis.sh**, **backup-and-migrate-to-thinkblack.sh**
   - **Current:** `pip3 install -r requirements.txt --user` or similar.
   - **Change:** If `uv` is present, use `uv pip install -r requirements.txt` (with optional `uv venv` first); else keep pip.

5. **fix-roguapurple-restore.sh**
   - **Current:** `python3 -m venv .venv`, then `pip install -r requirements.txt`.
   - **Change:** If `uv` present: `uv venv .venv` and `uv pip install -r requirements.txt`; else keep venv + pip.

6. **scripts/install-jarvis-debian.sh**
   - **Current:** `python3 -m venv`, `pip install -r requirements.txt`.
   - **Change:** Optionally install uv (e.g. from GitHub release or `pip install uv`), then prefer `uv venv` + `uv pip install -r requirements.txt` when uv is available.

### Lower impact (docs and error messages)

7. **Error messages in Python scripts**
   - Many scripts print "Install: pip install X" or "pipx install X". Update to: "Install: uv pip install X (or pip install X)" or "uv tool install X (or pipx install X)" so users with uv get the faster path without breaking pip/pipx users.

8. **Documentation**
   - CROSS-PLATFORM-SETUP.md, INSTALL-MACOS.md (already mentions uv), SAST/DAST docs, USERS-GUIDE.md: add uv as preferred where relevant, with pip/pipx as fallback.

### Niche (lab / IaC)

9. **SLM throughput lab** (install-slm-throughput-lab.sh, setup-llama-throughput-lab.sh, slm-adaptive-prompt.sh, run_adaptive_prompt.py)
   - **Current:** `python3 -m venv` + pip for PyYAML etc.
   - **Change:** If uv available in that environment, use `uv venv` + `uv pip install` for the lab .venv; else keep venv + pip.

10. **IaC (Ansible)**
    - **Current:** `pip3 install ansible` in README and run-ansible.sh.
    - **Change:** Document "uv pip install ansible" (or "uv tool install ansible" if run as CLI) as preferred when uv is present; keep pip as fallback.

---

## 4. Recommended order and risks

**Order (for maximum benefit with minimal risk):**

1. **CI** — Add uv to GitHub Actions and switch dependency/tool install to uv; keep a pip fallback or skip uv on an optional path so CI still passes if uv has a regression.
2. **jarvis-tool-bootstrap.py** — Add uv/uvx strategy for semgrep, checkov, etc., with pip/pipx fallback.
3. **Restore/migrate scripts** — Prefer uv when present (restore-jarvis, backup-and-migrate, fix-roguapurple-restore).
4. **Debian installer** — Optional uv path in install-jarvis-debian.sh.
5. **Docs and error messages** — Prefer "uv … (or pip/pipx …)" everywhere.
6. **Lab and IaC** — Prefer uv when available.

**Risks / mitigations:**

- **uv not installed:** All changes should be "if uv present use uv else use pip/pipx/venv" so existing environments keep working.
- **Linux CI:** uv is available on Linux (install via official installer or `pip install uv`); add a step to install uv in the workflow.
- **pipx vs uv tool install:** Some tools may behave differently with `uv tool install` vs pipx; test semgrep and checkov with uv tool install and keep pipx as fallback if needed.
- **Windows:** uv supports Windows; when JARVIS Windows support is in scope, use uv there instead of pip/venv where possible.

---

## 5. Summary

- **Already in place:** Brewfile, install-jarvis-macos.sh, activate-venv.sh, and INSTALL-MACOS.md use or document uv for venv and deps on macOS.
- **High-value next steps:** Use uv in CI (deps + optional tool install) and add a uv strategy in jarvis-tool-bootstrap.py with pip/pipx fallback.
- **Everywhere else:** Prefer uv when available (restore scripts, Debian installer, lab, IaC, docs, and error messages) so that users and automation get a large speedup without losing compatibility with pip/pipx/venv.

---

## 6. Implementation status

- **CI:** uv installed in both bootstrap and macos-brew-install jobs; `uv pip install pytest` and (macOS) `uv tool install semgrep checkov` with pipx fallback; `$HOME/.local/bin` added to PATH for uv-installed tools.
- **jarvis-tool-bootstrap.py:** `uv_tool` strategy added for semgrep and checkov (before pipx); handler runs `uv tool install <pkg>` with pipx fallback when uv is not installed.
- **Restore/migrate:** restore-jarvis.sh, backup-and-migrate-to-thinkblack.sh, and fix-roguapurple-restore.sh prefer uv when present (uv pip install or uv venv + uv pip), then fall back to pip/venv.
- **Docs and error messages:** CROSS-PLATFORM-SETUP.md and install hints in run-security-scan-pipeline.py, extended_scan_tools.py, audit_local_tool_coverage.py updated to recommend uv first.
- **Tests:** "uv first" is enforced by `tests/test_cross_platform.py::TestUvPreferred` (7 tests): bootstrap strategy order for semgrep and checkov (`uv_tool` first), and restore/install/migrate/venv scripts (restore-jarvis.sh, install-jarvis-macos.sh, backup-and-migrate-to-thinkblack.sh, fix-roguapurple-restore.sh, activate-venv.sh) must use uv before pip/pip3. CI runs these as part of the cross-platform portability job.
