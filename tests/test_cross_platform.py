"""Cross-platform compatibility tests for JARVIS Framework.

Verifies that no platform-specific assumptions break on the current OS.
These tests are safe to run on Linux, macOS, and Windows.

Run with:
    python -m pytest tests/test_cross_platform.py -v
"""

import pathlib
import platform
import shutil
import subprocess
import sys
import tempfile
import unittest

JARVIS_ROOT = pathlib.Path(__file__).resolve().parent.parent
AUTOMATION = JARVIS_ROOT / "Automation"


class TestPlatformInvariants(unittest.TestCase):
    """Core platform-invariant assumptions that must hold on all OSes."""

    def test_jarvis_root_via_file_anchor(self):
        """JARVIS_ROOT computed via Path(__file__) must exist on all platforms."""
        self.assertTrue(JARVIS_ROOT.exists(), f"JARVIS_ROOT not found: {JARVIS_ROOT}")

    def test_jarvis_root_contains_automation(self):
        """Automation/ directory must be present under JARVIS_ROOT."""
        self.assertTrue((JARVIS_ROOT / "Automation").exists())

    def test_tempdir_not_hardcoded_tmp(self):
        """tempfile.gettempdir() must return an existing OS-appropriate temp dir."""
        tmp = pathlib.Path(tempfile.gettempdir())
        self.assertTrue(tmp.exists(), f"tempdir not found: {tmp}")

    def test_python_executable_available(self):
        """sys.executable must point to an existing Python interpreter."""
        self.assertTrue(pathlib.Path(sys.executable).exists())

    def test_python_executable_runs(self):
        """sys.executable must be runnable and report correct version."""
        result = subprocess.run(
            [sys.executable, "--version"],
            capture_output=True, text=True, timeout=10
        )
        self.assertEqual(result.returncode, 0)
        self.assertIn("Python", result.stdout + result.stderr)

    def test_platform_node_alternative_to_os_uname(self):
        """platform.node() must work on all OSes (os.uname() fails on Windows)."""
        node = platform.node()
        self.assertIsNotNone(node)
        # os.uname() raises AttributeError on Windows — platform.node() is the safe alternative

    def test_platform_system_returns_known_value(self):
        """platform.system() must return a known OS name."""
        sys_name = platform.system()
        self.assertIn(sys_name, ("Linux", "Darwin", "Windows"),
                      f"Unexpected platform.system(): {sys_name}")

    def test_path_home_works_cross_platform(self):
        """pathlib.Path.home() must return an existing directory on all platforms."""
        home = pathlib.Path.home()
        self.assertTrue(home.exists(), f"Home dir not found: {home}")


class TestSymlinkGracefulDegradation(unittest.TestCase):
    """Symlink behavior: works on Linux/macOS; degrades gracefully on Windows."""

    def test_symlink_attempt_does_not_crash(self):
        """Attempting a symlink must either succeed or raise OSError — never crash."""
        tmp = pathlib.Path(tempfile.mkdtemp())
        try:
            target = tmp / "target_dir"
            target.mkdir()
            link = tmp / "link"
            try:
                link.symlink_to(target)
                symlink_worked = True
            except OSError:
                symlink_worked = False  # Acceptable on Windows without Developer Mode
            # On Linux/macOS, symlinks must work
            if platform.system() in ("Linux", "Darwin"):
                self.assertTrue(symlink_worked, "Symlink failed on Linux/macOS — unexpected")
        finally:
            shutil.rmtree(str(tmp), ignore_errors=True)


class TestBootstrapPortability(unittest.TestCase):
    """Verify jarvis-tool-bootstrap.py uses portable APIs."""

    def test_bootstrap_imports_cleanly(self):
        """jarvis-tool-bootstrap.py must import without errors on all platforms."""
        result = subprocess.run(
            [sys.executable, "-c",
             "import sys; sys.path.insert(0, '.'); "
             "import importlib.util; "
             "spec = importlib.util.spec_from_file_location('bootstrap', "
             f"'{AUTOMATION / 'jarvis-tool-bootstrap.py'}'); "
             "mod = importlib.util.module_from_spec(spec); "
             "spec.loader.exec_module(mod); "
             "print('OK')"],
            capture_output=True, text=True, cwd=str(JARVIS_ROOT), timeout=30
        )
        self.assertEqual(result.returncode, 0,
                         f"Bootstrap import failed:\n{result.stderr}")

    def test_bootstrap_no_os_uname_calls(self):
        """jarvis-tool-bootstrap.py must not call os.uname() (fails on Windows)."""
        content = (AUTOMATION / "jarvis-tool-bootstrap.py").read_text(encoding="utf-8")
        self.assertNotIn("os.uname()", content,
                         "os.uname() found in bootstrap — use platform.node() instead")

    def test_bootstrap_no_hardcoded_tmp(self):
        """jarvis-tool-bootstrap.py must not hardcode /tmp/ paths."""
        content = (AUTOMATION / "jarvis-tool-bootstrap.py").read_text(encoding="utf-8")
        # Allow comments mentioning /tmp but not Path("/tmp/") calls
        import re
        hardcoded = re.findall(r'Path\(["\']\/tmp\/', content)
        self.assertEqual(hardcoded, [],
                         f"Hardcoded /tmp/ Path() found in bootstrap: {hardcoded}")

    def test_bootstrap_has_windows_tool_notes(self):
        """WINDOWS_TOOL_NOTES dict must be present in bootstrap."""
        content = (AUTOMATION / "jarvis-tool-bootstrap.py").read_text(encoding="utf-8")
        self.assertIn("WINDOWS_TOOL_NOTES", content)


class TestValidateDatesPortability(unittest.TestCase):
    """validate_dates.py must use sys.executable instead of hardcoded python3."""

    def test_validate_dates_uses_sys_executable(self):
        """validate_dates.py must call sys.executable, not hardcoded python3."""
        content = (AUTOMATION / "validate_dates.py").read_text(encoding="utf-8")
        self.assertNotIn("'python3'", content,
                         "Hardcoded 'python3' found in validate_dates.py subprocess call")
        self.assertIn("sys.executable", content)


class TestAuditLocalToolCoveragePortability(unittest.TestCase):
    """audit_local_tool_coverage.py must use platform module, not os.uname()."""

    def test_no_os_uname_in_audit_coverage(self):
        """audit_local_tool_coverage.py must not call os.uname()."""
        content = (AUTOMATION / "audit_local_tool_coverage.py").read_text(encoding="utf-8")
        self.assertNotIn("os.uname()", content,
                         "os.uname() found in audit_local_tool_coverage.py")


class TestLoadCredentials(unittest.TestCase):
    """load_credentials.py must work cross-platform."""

    def setUp(self):
        sys.path.insert(0, str(AUTOMATION))

    def tearDown(self):
        if str(AUTOMATION) in sys.path:
            sys.path.remove(str(AUTOMATION))

    def test_load_credentials_returns_dict_for_missing_file(self):
        """load_credentials must return empty dict for non-existent file."""
        from load_credentials import load_credentials
        result = load_credentials(pathlib.Path("/nonexistent/path/credentials.env"))
        self.assertIsInstance(result, dict)
        self.assertEqual(result, {})

    def test_load_credentials_parses_key_value_pairs(self):
        """load_credentials must correctly parse KEY=VALUE pairs."""
        from load_credentials import load_credentials
        tmp = pathlib.Path(tempfile.mktemp(suffix=".env"))
        try:
            tmp.write_text('FOO=bar\nBAZ="quoted"\n# comment\nEMPTY=\n', encoding="utf-8")
            result = load_credentials(tmp)
            self.assertEqual(result.get("FOO"), "bar")
            self.assertEqual(result.get("BAZ"), "quoted")
            self.assertIn("EMPTY", result)
            self.assertNotIn("# comment", result)
        finally:
            tmp.unlink(missing_ok=True)


class TestRunAssessmentScanWrapper(unittest.TestCase):
    """run-assessment-scan.py Python wrapper must be importable and valid."""

    def test_wrapper_syntax(self):
        """run-assessment-scan.py must have no syntax errors."""
        result = subprocess.run(
            [sys.executable, "-m", "py_compile",
             str(AUTOMATION / "run-assessment-scan.py")],
            capture_output=True, text=True, timeout=10
        )
        self.assertEqual(result.returncode, 0,
                         f"Syntax error in run-assessment-scan.py:\n{result.stderr}")

    def test_wrapper_shows_help(self):
        """run-assessment-scan.py --help must exit 0."""
        result = subprocess.run(
            [sys.executable, str(AUTOMATION / "run-assessment-scan.py"), "--help"],
            capture_output=True, text=True, timeout=10
        )
        self.assertEqual(result.returncode, 0)
        self.assertIn("owner/repo", result.stdout)

    def test_wrapper_uses_sys_executable(self):
        """run-assessment-scan.py must use sys.executable, not hardcoded python3."""
        content = (AUTOMATION / "run-assessment-scan.py").read_text(encoding="utf-8")
        self.assertIn("sys.executable", content)
        # Ensure no subprocess call uses hardcoded 'python3'
        import re
        bad = re.findall(r"subprocess.*['\"]\bpython3\b", content)
        self.assertEqual(bad, [], f"Hardcoded python3 in subprocess call: {bad}")


class TestCursorrules(unittest.TestCase):
    """Verify .cursorrules has no hardcoded user-specific paths."""

    def test_no_hardcoded_augustine_paths(self):
        """.cursorrules must not contain /home/augustine/ paths."""
        content = (JARVIS_ROOT / ".cursorrules").read_text(encoding="utf-8")
        self.assertNotIn("/home/augustine/", content,
                         "Hardcoded /home/augustine/ found in .cursorrules")

    def test_has_platform_notes_block(self):
        """.cursorrules must contain the Platform Notes block."""
        content = (JARVIS_ROOT / ".cursorrules").read_text(encoding="utf-8")
        self.assertIn("Platform Notes", content)


class TestMacOSBrewStrategies(unittest.TestCase):
    """Verify all Rule 08 tools have a non-apt install strategy for macOS."""

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(JARVIS_ROOT))
        spec = importlib.util.spec_from_file_location(
            "bootstrap", str(AUTOMATION / "jarvis-tool-bootstrap.py")
        )
        cls.mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.mod)

    def test_all_tools_have_non_apt_strategy(self):
        """Every tool with an install strategy must have at least one non-apt option."""
        strategies = self.mod.INSTALL_STRATEGIES
        apt_only = []
        for tool, strats in strategies.items():
            non_apt = [s for s in strats if s["type"] != "apt"]
            if not non_apt:
                apt_only.append(tool)
        self.assertEqual(
            apt_only, [],
            f"Tools with apt-only strategies (no macOS path): {apt_only}"
        )

    def test_brew_strategies_precede_apt(self):
        """brew/brew_cask must appear before apt in strategy lists."""
        strategies = self.mod.INSTALL_STRATEGIES
        bad = []
        for tool, strats in strategies.items():
            types = [s["type"] for s in strats]
            if "apt" in types and any(t in types for t in ("brew", "brew_cask")):
                apt_idx = types.index("apt")
                brew_idx = min(
                    (types.index(t) for t in ("brew", "brew_cask") if t in types),
                    default=999,
                )
                if brew_idx > apt_idx:
                    bad.append(tool)
        self.assertEqual(
            bad, [],
            f"Tools where apt precedes brew (wrong order for macOS): {bad}"
        )

    def test_brew_cask_handler_exists(self):
        """brew_cask strategy type must be handled by the install engine."""
        src = (AUTOMATION / "jarvis-tool-bootstrap.py").read_text(encoding="utf-8")
        self.assertIn("brew_cask", src)

    def test_mmdc_and_pandoc_in_tool_list(self):
        """mmdc and pandoc must be in ALL_TOOLS for doc pipeline support."""
        tool_names = [t[0] for t in self.mod.ALL_TOOLS]
        self.assertIn("mmdc", tool_names)
        self.assertIn("pandoc", tool_names)

    def test_brewfile_exists(self):
        """Brewfile must exist at project root."""
        self.assertTrue(
            (JARVIS_ROOT / "Brewfile").exists(),
            "Brewfile not found at project root"
        )

    def test_no_readlink_f_in_shell_scripts(self):
        """Core shell scripts must not use readlink -f (macOS-incompatible)."""
        import re
        core_scripts = [
            "install-jarvis-macos.sh",
            "run-assessment-scan.sh",
            "load-credentials.sh",
            "test-github-multi-account.sh",
            "package-github-config.sh",
        ]
        bad = []
        for name in core_scripts:
            path = AUTOMATION / name
            if path.exists():
                content = path.read_text(encoding="utf-8")
                if re.search(r"readlink\s+-f", content):
                    bad.append(name)
        self.assertEqual(
            bad, [],
            f"Scripts still using readlink -f: {bad}"
        )


class TestUvPreferred(unittest.TestCase):
    """Ensure uv is used first (before pip/pipx) where JARVIS prefers uv."""

    def test_bootstrap_semgrep_uses_uv_tool_first(self):
        """jarvis-tool-bootstrap must try uv tool install for semgrep before pipx/pip."""
        spec = importlib.util.spec_from_file_location(
            "jarvis_tool_bootstrap",
            AUTOMATION / "jarvis-tool-bootstrap.py",
        )
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        strategies = mod.INSTALL_STRATEGIES.get("semgrep", [])
        self.assertGreater(len(strategies), 0, "semgrep must have at least one strategy")
        self.assertEqual(
            strategies[0].get("type"),
            "uv_tool",
            "semgrep first strategy must be uv_tool so uv is tried before pipx/pip",
        )

    def test_bootstrap_checkov_uses_uv_tool_first(self):
        """jarvis-tool-bootstrap must try uv tool install for checkov before pipx/pip."""
        spec = importlib.util.spec_from_file_location(
            "jarvis_tool_bootstrap",
            AUTOMATION / "jarvis-tool-bootstrap.py",
        )
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        strategies = mod.INSTALL_STRATEGIES.get("checkov", [])
        self.assertGreater(len(strategies), 0, "checkov must have at least one strategy")
        self.assertEqual(
            strategies[0].get("type"),
            "uv_tool",
            "checkov first strategy must be uv_tool so uv is tried before pipx/pip",
        )

    def test_restore_jarvis_prefers_uv(self):
        """restore-jarvis.sh must use uv for Python deps when available, before pip3."""
        path = AUTOMATION / "restore-jarvis.sh"
        self.assertTrue(path.exists(), f"restore script not found: {path}")
        content = path.read_text(encoding="utf-8")
        self.assertIn("command -v uv", content, "restore-jarvis.sh must check for uv")
        self.assertIn("uv pip install", content, "restore-jarvis.sh must use uv pip install")
        idx_uv = content.find("uv pip install")
        idx_pip3 = content.find("pip3 install")
        self.assertGreater(idx_uv, -1)
        self.assertGreater(idx_pip3, -1)
        self.assertLess(
            idx_uv, idx_pip3,
            "restore-jarvis.sh must use uv branch before pip3 branch",
        )

    def test_install_macos_uses_uv_for_venv(self):
        """install-jarvis-macos.sh must use uv for .venv when uv is available."""
        path = AUTOMATION / "install-jarvis-macos.sh"
        self.assertTrue(path.exists(), f"install script not found: {path}")
        content = path.read_text(encoding="utf-8")
        self.assertIn("uv venv", content, "install-jarvis-macos.sh must use uv venv for .venv")
        self.assertIn("uv pip install", content, "install-jarvis-macos.sh must use uv pip install")

    def test_backup_migrate_prefers_uv(self):
        """backup-and-migrate-to-thinkblack.sh must use uv for deps before pip3."""
        path = AUTOMATION / "backup-and-migrate-to-thinkblack.sh"
        self.assertTrue(path.exists(), f"migrate script not found: {path}")
        content = path.read_text(encoding="utf-8")
        self.assertIn("command -v uv", content, "migrate script must check for uv")
        self.assertIn("uv pip install", content, "migrate script must use uv pip install")
        idx_uv = content.find("uv pip install")
        idx_pip3 = content.find("pip3 install")
        self.assertGreater(idx_uv, -1)
        self.assertGreater(idx_pip3, -1)
        self.assertLess(idx_uv, idx_pip3, "uv branch must come before pip3 branch")

    def test_fix_roguapurple_prefers_uv(self):
        """fix-roguapurple-restore.sh must use uv for venv/deps before pip."""
        path = AUTOMATION / "fix-roguapurple-restore.sh"
        self.assertTrue(path.exists(), f"fix-roguapurple script not found: {path}")
        content = path.read_text(encoding="utf-8")
        self.assertIn("command -v uv", content, "fix-roguapurple script must check for uv")
        self.assertIn("uv pip install", content, "fix-roguapurple script must use uv pip install")
        idx_uv = content.find("uv pip install")
        idx_pip = content.find("pip install -r")
        self.assertGreater(idx_uv, -1)
        self.assertGreater(idx_pip, -1)
        self.assertLess(idx_uv, idx_pip, "uv branch must come before pip install -r branch")

    def test_activate_venv_prefers_uv(self):
        """activate-venv.sh must use uv for venv creation and deps when available."""
        path = AUTOMATION / "activate-venv.sh"
        self.assertTrue(path.exists(), f"activate-venv script not found: {path}")
        content = path.read_text(encoding="utf-8")
        self.assertIn("command -v uv", content, "activate-venv.sh must check for uv")
        self.assertIn("uv venv", content, "activate-venv.sh must use uv venv when creating .venv")
        self.assertIn("uv pip install", content, "activate-venv.sh must use uv pip install")
        idx_uv = content.find("uv pip install")
        idx_pip = content.find("pip install -r")
        self.assertGreater(idx_uv, -1)
        self.assertGreater(idx_pip, -1)
        self.assertLess(idx_uv, idx_pip, "uv branch must come before pip branch")


# Required for dynamic import in TestMacOSBrewStrategies
import importlib.util  # noqa: E402


if __name__ == "__main__":
    unittest.main(verbosity=2)
