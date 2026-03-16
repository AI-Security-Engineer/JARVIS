"""macOS GitHub Repository Audit Readiness Tests.

Validates that all tooling required for JARVIS GitHub repo security
assessments has a working macOS install path (brew, pipx, binary, etc.)
and that the pipeline scripts are syntactically valid and portable.

These tests run on all platforms (they check strategy definitions, not
actual tool presence), ensuring a fresh macOS clone + brew bundle would
succeed.

Run with:
    python -m pytest tests/test_macos_github_audit_readiness.py -v
"""

import importlib.util
import pathlib
import platform
import re
import subprocess
import sys
import unittest

JARVIS_ROOT = pathlib.Path(__file__).resolve().parent.parent
AUTOMATION = JARVIS_ROOT / "Automation"

# Tools required for each stage of the GitHub repo audit pipeline
CORE_SCAN_TOOLS = ["semgrep", "trivy", "osv-scanner", "syft"]
EXTENDED_SCAN_TOOLS = ["grype", "gitleaks", "checkov", "hadolint", "tfsec"]
POSTURE_TOOLS = ["gh"]
DOC_PIPELINE_TOOLS = ["mmdc", "pandoc"]

ALL_AUDIT_TOOLS = CORE_SCAN_TOOLS + EXTENDED_SCAN_TOOLS + POSTURE_TOOLS + DOC_PIPELINE_TOOLS

PIPELINE_SCRIPTS = [
    "run-security-scan-pipeline.py",
    "run-assessment-scan.py",
    "generate_comprehensive_stub_from_scan.py",
    "enhance_assessment_reports.py",
    "generate_security_assessment_deliverables.py",
    "extended_scan_tools.py",
    "assessment_folder_registry.py",
    "assessment_timestamping.py",
    "convert_all_md_to_word_with_mermaid.py",
]

SHELL_ENTRY_POINTS = [
    "run-assessment-scan.sh",
    "load-credentials.sh",
    "install-jarvis-macos.sh",
]


def _load_bootstrap():
    """Import bootstrap module to inspect strategies and tool lists."""
    spec = importlib.util.spec_from_file_location(
        "bootstrap", str(AUTOMATION / "jarvis-tool-bootstrap.py")
    )
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(JARVIS_ROOT))
    spec.loader.exec_module(mod)
    return mod


class TestAuditToolBrewStrategies(unittest.TestCase):
    """Every GitHub audit tool must have a macOS-compatible install strategy."""

    @classmethod
    def setUpClass(cls):
        cls.mod = _load_bootstrap()
        cls.strategies = cls.mod.INSTALL_STRATEGIES

    def test_all_audit_tools_have_strategies(self):
        """Every audit tool must have at least one install strategy defined."""
        missing = [t for t in ALL_AUDIT_TOOLS if t not in self.strategies]
        self.assertEqual(
            missing, [],
            f"Audit tools with no install strategy: {missing}"
        )

    def test_core_scan_tools_have_brew_or_pipx(self):
        """Core scan tools must have brew, pipx, or binary_gh strategy for macOS."""
        macos_types = {"brew", "brew_cask", "pipx", "pip_user", "binary_gh", "script"}
        no_macos = []
        for tool in CORE_SCAN_TOOLS:
            strats = self.strategies.get(tool, [])
            types = {s["type"] for s in strats}
            if not types.intersection(macos_types):
                no_macos.append(tool)
        self.assertEqual(
            no_macos, [],
            f"Core scan tools without macOS install path: {no_macos}"
        )

    def test_extended_tools_have_non_apt_strategy(self):
        """Extended scan tools must have at least one non-apt strategy."""
        apt_only = []
        for tool in EXTENDED_SCAN_TOOLS:
            strats = self.strategies.get(tool, [])
            non_apt = [s for s in strats if s["type"] != "apt"]
            if not non_apt:
                apt_only.append(tool)
        self.assertEqual(
            apt_only, [],
            f"Extended tools with apt-only strategies: {apt_only}"
        )

    def test_doc_pipeline_tools_have_strategies(self):
        """mmdc and pandoc must have install strategies for macOS."""
        for tool in DOC_PIPELINE_TOOLS:
            strats = self.strategies.get(tool, [])
            self.assertGreater(
                len(strats), 0,
                f"Doc pipeline tool '{tool}' has no install strategy"
            )
            types = {s["type"] for s in strats}
            macos_ok = types.intersection({"brew", "npm_global"})
            self.assertTrue(
                macos_ok,
                f"'{tool}' has no brew/npm strategy for macOS: {types}"
            )

    def test_gh_has_brew_strategy(self):
        """GitHub CLI must install via brew as first strategy."""
        strats = self.strategies.get("gh", [])
        self.assertGreater(len(strats), 0, "gh has no strategies")
        self.assertEqual(strats[0]["type"], "brew")
        self.assertEqual(strats[0]["package"], "gh")

    def test_brew_precedes_apt_for_all_audit_tools(self):
        """brew/brew_cask must appear before apt in strategy order."""
        bad = []
        for tool in ALL_AUDIT_TOOLS:
            strats = self.strategies.get(tool, [])
            types = [s["type"] for s in strats]
            if "apt" not in types:
                continue
            brew_types = {"brew", "brew_cask"}
            if not brew_types.intersection(types):
                continue
            apt_idx = types.index("apt")
            brew_idx = min(
                (types.index(t) for t in brew_types if t in types),
                default=999,
            )
            if brew_idx > apt_idx:
                bad.append(tool)
        self.assertEqual(bad, [], f"Tools where apt precedes brew: {bad}")


class TestAuditToolsInAllTools(unittest.TestCase):
    """Every audit tool must be registered in the ALL_TOOLS list."""

    @classmethod
    def setUpClass(cls):
        cls.mod = _load_bootstrap()
        cls.all_tool_names = [t[0] for t in cls.mod.ALL_TOOLS]

    def test_core_tools_registered(self):
        missing = [t for t in CORE_SCAN_TOOLS if t not in self.all_tool_names]
        self.assertEqual(missing, [], f"Core tools not in ALL_TOOLS: {missing}")

    def test_extended_tools_registered(self):
        missing = [t for t in EXTENDED_SCAN_TOOLS if t not in self.all_tool_names]
        self.assertEqual(missing, [], f"Extended tools not in ALL_TOOLS: {missing}")

    def test_posture_tools_registered(self):
        missing = [t for t in POSTURE_TOOLS if t not in self.all_tool_names]
        self.assertEqual(missing, [], f"Posture tools not in ALL_TOOLS: {missing}")

    def test_doc_tools_registered(self):
        missing = [t for t in DOC_PIPELINE_TOOLS if t not in self.all_tool_names]
        self.assertEqual(missing, [], f"Doc tools not in ALL_TOOLS: {missing}")


class TestBrewfileCoversAuditTools(unittest.TestCase):
    """The Brewfile must include formulae/casks for all brew-installable audit tools."""

    @classmethod
    def setUpClass(cls):
        bf = JARVIS_ROOT / "Brewfile"
        cls.brewfile_exists = bf.exists()
        cls.brewfile_content = bf.read_text(encoding="utf-8") if cls.brewfile_exists else ""

    def test_brewfile_exists(self):
        self.assertTrue(self.brewfile_exists, "Brewfile not found at project root")

    def _assert_in_brewfile(self, formula):
        pat = re.compile(rf'(?:brew|cask)\s+"?{re.escape(formula)}"?')
        self.assertTrue(
            pat.search(self.brewfile_content),
            f"'{formula}' not found in Brewfile"
        )

    def test_trivy_in_brewfile(self):
        self._assert_in_brewfile("trivy")

    def test_grype_in_brewfile(self):
        self._assert_in_brewfile("grype")

    def test_syft_in_brewfile(self):
        self._assert_in_brewfile("syft")

    def test_osv_scanner_in_brewfile(self):
        self._assert_in_brewfile("osv-scanner")

    def test_gitleaks_in_brewfile(self):
        self._assert_in_brewfile("gitleaks")

    def test_hadolint_in_brewfile(self):
        self._assert_in_brewfile("hadolint")

    def test_tfsec_in_brewfile(self):
        self._assert_in_brewfile("tfsec")

    def test_gh_in_brewfile(self):
        self._assert_in_brewfile("gh")

    def test_nmap_in_brewfile(self):
        self._assert_in_brewfile("nmap")

    def test_pandoc_in_brewfile(self):
        self._assert_in_brewfile("pandoc")

    def test_snyk_in_brewfile(self):
        self._assert_in_brewfile("snyk")

    def test_nuclei_in_brewfile(self):
        self._assert_in_brewfile("nuclei")


class TestPipelineScriptsSyntax(unittest.TestCase):
    """All pipeline Python scripts must compile without errors."""

    def _check_syntax(self, script_name):
        path = AUTOMATION / script_name
        if not path.exists():
            self.skipTest(f"{script_name} not found")
        result = subprocess.run(
            [sys.executable, "-m", "py_compile", str(path)],
            capture_output=True, text=True, timeout=15,
        )
        self.assertEqual(
            result.returncode, 0,
            f"Syntax error in {script_name}:\n{result.stderr}"
        )

    def test_run_security_scan_pipeline(self):
        self._check_syntax("run-security-scan-pipeline.py")

    def test_run_assessment_scan_wrapper(self):
        self._check_syntax("run-assessment-scan.py")

    def test_generate_comprehensive_stub(self):
        self._check_syntax("generate_comprehensive_stub_from_scan.py")

    def test_enhance_assessment_reports(self):
        self._check_syntax("enhance_assessment_reports.py")

    def test_generate_deliverables(self):
        self._check_syntax("generate_security_assessment_deliverables.py")

    def test_extended_scan_tools(self):
        self._check_syntax("extended_scan_tools.py")

    def test_assessment_folder_registry(self):
        self._check_syntax("assessment_folder_registry.py")

    def test_assessment_timestamping(self):
        self._check_syntax("assessment_timestamping.py")

    def test_convert_md_to_word(self):
        self._check_syntax("convert_all_md_to_word_with_mermaid.py")


class TestShellEntryPointsPortability(unittest.TestCase):
    """Shell entry points must use portable constructs (no GNU-isms)."""

    def _read_script(self, name):
        path = AUTOMATION / name
        if not path.exists():
            self.skipTest(f"{name} not found")
        return path.read_text(encoding="utf-8")

    def test_run_assessment_scan_no_readlink_f(self):
        content = self._read_script("run-assessment-scan.sh")
        self.assertNotRegex(content, r"readlink\s+-f")

    def test_run_assessment_scan_no_gnu_sed(self):
        content = self._read_script("run-assessment-scan.sh")
        self.assertNotRegex(content, r"sed\s+-i\s+['\"]s")

    def test_load_credentials_no_readlink_f(self):
        content = self._read_script("load-credentials.sh")
        self.assertNotRegex(content, r"readlink\s+-f")

    def test_install_macos_no_readlink_f(self):
        content = self._read_script("install-jarvis-macos.sh")
        self.assertNotRegex(content, r"readlink\s+-f")

    def test_install_macos_has_brewfile_support(self):
        content = self._read_script("install-jarvis-macos.sh")
        self.assertIn("brew bundle", content)
        self.assertIn("Brewfile", content)

    def test_install_macos_has_pipx_installs(self):
        content = self._read_script("install-jarvis-macos.sh")
        self.assertIn("pipx install semgrep", content)
        self.assertIn("pipx install checkov", content)

    def test_install_macos_has_mmdc_install(self):
        content = self._read_script("install-jarvis-macos.sh")
        self.assertIn("mermaid-js/mermaid-cli", content)

    def test_run_assessment_scan_uses_bash_source(self):
        """run-assessment-scan.sh must use BASH_SOURCE for script dir (portable)."""
        content = self._read_script("run-assessment-scan.sh")
        self.assertIn("BASH_SOURCE", content)

    def test_shell_scripts_pass_bash_syntax_check(self):
        """All shell entry points must pass bash -n syntax check."""
        for name in SHELL_ENTRY_POINTS:
            path = AUTOMATION / name
            if not path.exists():
                continue
            result = subprocess.run(
                ["bash", "-n", str(path)],
                capture_output=True, text=True, timeout=10,
            )
            self.assertEqual(
                result.returncode, 0,
                f"bash -n failed for {name}:\n{result.stderr}"
            )


class TestBootstrapDryRunForAuditTools(unittest.TestCase):
    """Dry-run bootstrap must succeed and show install strategies for audit tools."""

    def test_dry_run_exits_cleanly(self):
        """bootstrap --dry-run --fix --quiet must exit 0."""
        result = subprocess.run(
            [
                sys.executable,
                str(AUTOMATION / "jarvis-tool-bootstrap.py"),
                "--dry-run", "--fix", "--quiet",
            ],
            capture_output=True, text=True, timeout=30,
            cwd=str(JARVIS_ROOT),
        )
        self.assertEqual(
            result.returncode, 0,
            f"Bootstrap dry-run failed:\n{result.stderr}"
        )

    def test_dry_run_verbose_shows_brew(self):
        """bootstrap --dry-run --fix (non-quiet) must mention brew strategies."""
        result = subprocess.run(
            [
                sys.executable,
                str(AUTOMATION / "jarvis-tool-bootstrap.py"),
                "--dry-run", "--fix",
            ],
            capture_output=True, text=True, timeout=30,
            cwd=str(JARVIS_ROOT),
        )
        combined = result.stdout + result.stderr
        if platform.system() == "Darwin":
            self.assertIn("brew install", combined.lower(),
                          "No brew install strategies shown on macOS dry-run")


class TestInstallGhDarwinSupport(unittest.TestCase):
    """_install_gh must produce a Darwin-appropriate URL on macOS."""

    @classmethod
    def setUpClass(cls):
        cls.mod = _load_bootstrap()

    def test_install_gh_uses_platform_variable(self):
        """_install_gh source must reference _os_family for platform detection."""
        import inspect
        src = inspect.getsource(self.mod._install_gh)
        self.assertIn("_os_family", src)
        self.assertIn("darwin", src.lower())

    def test_snyk_binary_url_has_darwin_variant(self):
        """snyk strategy must use snyk-macos on Darwin, snyk-linux elsewhere."""
        strats = self.mod.INSTALL_STRATEGIES.get("snyk", [])
        binary_strats = [s for s in strats if s["type"] == "binary_url"]
        if binary_strats:
            url = binary_strats[0]["url"]
            if self.mod._os_family == "darwin":
                self.assertIn("snyk-macos", url)
            else:
                self.assertIn("snyk-linux", url)


if __name__ == "__main__":
    unittest.main(verbosity=2)
