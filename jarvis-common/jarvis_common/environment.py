"""
JARVIS Environment Detection Module
Runtime self-discovery of OS, paths, user identity, container status,
and LLM backend availability. Zero hardcoded paths.

Created: 2026-03-15
Purpose: Make JARVIS Framework fully OS-agnostic (Linux/macOS/Windows/Container)
"""

import os
import platform
import shutil
import subprocess
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional


class Platform(Enum):
    LINUX = "linux"
    MACOS = "macos"
    WINDOWS = "windows"
    UNKNOWN = "unknown"


class ContainerRuntime(Enum):
    DOCKER = "docker"
    PODMAN = "podman"
    LXC = "lxc"
    NONE = "none"


@dataclass
class LLMBackend:
    name: str
    endpoint: str
    available: bool = False
    models: List[str] = field(default_factory=list)


@dataclass
class JarvisEnvironment:
    """Complete runtime environment snapshot."""
    platform: Platform
    hostname: str
    username: str
    home_dir: Path
    jarvis_root: Path
    projects_root: Path
    container_runtime: ContainerRuntime
    is_containerized: bool
    python_path: Path
    node_path: Optional[Path]
    uv_path: Optional[Path]
    git_path: Optional[Path]
    llm_backends: List[LLMBackend] = field(default_factory=list)
    env_vars: Dict[str, str] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "platform": self.platform.value,
            "hostname": self.hostname,
            "username": self.username,
            "home_dir": str(self.home_dir),
            "jarvis_root": str(self.jarvis_root),
            "projects_root": str(self.projects_root),
            "container_runtime": self.container_runtime.value,
            "is_containerized": self.is_containerized,
            "python_path": str(self.python_path),
            "node_path": str(self.node_path) if self.node_path else None,
            "uv_path": str(self.uv_path) if self.uv_path else None,
            "git_path": str(self.git_path) if self.git_path else None,
            "llm_backends": [
                {"name": b.name, "endpoint": b.endpoint, "available": b.available}
                for b in self.llm_backends
            ],
        }


def detect_platform() -> Platform:
    """Detect host operating system."""
    system = platform.system().lower()
    if system == "linux":
        return Platform.LINUX
    elif system == "darwin":
        return Platform.MACOS
    elif system == "windows":
        return Platform.WINDOWS
    return Platform.UNKNOWN


def detect_container() -> tuple[bool, ContainerRuntime]:
    """Detect if running inside a container and which runtime."""
    if Path("/.dockerenv").exists():
        return True, ContainerRuntime.DOCKER

    cgroup = Path("/proc/1/cgroup")
    if cgroup.exists():
        try:
            text = cgroup.read_text()
            if "docker" in text:
                return True, ContainerRuntime.DOCKER
            if "lxc" in text:
                return True, ContainerRuntime.LXC
        except PermissionError:
            pass

    if os.environ.get("container") == "podman":
        return True, ContainerRuntime.PODMAN

    if os.environ.get("JARVIS_CONTAINER") == "1":
        runtime_hint = os.environ.get("JARVIS_CONTAINER_RUNTIME", "docker")
        try:
            return True, ContainerRuntime(runtime_hint)
        except ValueError:
            return True, ContainerRuntime.DOCKER

    return False, ContainerRuntime.NONE


def find_jarvis_root() -> Path:
    """
    Auto-discover JARVIS root directory. Search order:
    1. JARVIS_ROOT env var
    2. Walk up from this file (works when jarvis-common is inside JARVIS)
    3. Well-known paths per platform
    """
    env_root = os.environ.get("JARVIS_ROOT")
    if env_root:
        p = Path(env_root).resolve()
        if p.exists() and (p / "Automation").is_dir():
            return p

    candidate = Path(__file__).resolve().parent.parent.parent
    if (candidate / "Automation").is_dir() and (candidate / "jarvis-common").is_dir():
        return candidate

    home = Path.home()
    well_known = [
        home / "Cursor_Projects" / "JARVIS",
        home / "Claude_Projects" / "JARVIS",
        home / "JARVIS",
        Path("/opt/jarvis"),
    ]
    for p in well_known:
        if p.exists() and (p / "Automation").is_dir():
            return p

    return candidate


def find_projects_root(jarvis_root: Path) -> Path:
    """
    Resolve the Projects directory. Projects are always OUTSIDE JARVIS.
    Search order:
    1. JARVIS_PROJECTS_ROOT env var
    2. Sibling to JARVIS parent: ~/Cursor_Projects/Projects/
    3. ~/Projects/
    """
    env_proj = os.environ.get("JARVIS_PROJECTS_ROOT")
    if env_proj:
        p = Path(env_proj).resolve()
        p.mkdir(parents=True, exist_ok=True)
        return p

    sibling = jarvis_root.parent / "Projects"
    if sibling.exists():
        return sibling

    home_proj = Path.home() / "Cursor_Projects" / "Projects"
    if home_proj.exists():
        return home_proj

    fallback = Path.home() / "Projects"
    fallback.mkdir(parents=True, exist_ok=True)
    return fallback


def _which(name: str) -> Optional[Path]:
    """Cross-platform shutil.which wrapper."""
    result = shutil.which(name)
    return Path(result) if result else None


def detect_llm_backends() -> List[LLMBackend]:
    """Probe for available LLM backends (non-blocking, best-effort)."""
    backends = []

    checks = [
        ("ollama", "http://localhost:11434", "ollama"),
        ("lmstudio", "http://localhost:1234", None),
        ("vllm", "http://localhost:8000", None),
        ("openwebui", "http://localhost:3000", None),
        ("localai", "http://localhost:8080", None),
    ]

    for name, endpoint, binary in checks:
        available = False
        if binary and _which(binary):
            available = True
        elif os.environ.get(f"JARVIS_LLM_{name.upper()}_URL"):
            endpoint = os.environ[f"JARVIS_LLM_{name.upper()}_URL"]
            available = True

        backends.append(LLMBackend(name=name, endpoint=endpoint, available=available))

    if os.environ.get("ANTHROPIC_API_KEY"):
        backends.append(LLMBackend(name="claude", endpoint="https://api.anthropic.com", available=True))
    if os.environ.get("OPENAI_API_KEY"):
        backends.append(LLMBackend(name="openai", endpoint="https://api.openai.com", available=True))

    return backends


def detect_environment() -> JarvisEnvironment:
    """Full environment detection — call once at session start."""
    plat = detect_platform()
    is_container, container_rt = detect_container()
    jarvis_root = find_jarvis_root()
    projects_root = find_projects_root(jarvis_root)

    import sys
    env = JarvisEnvironment(
        platform=plat,
        hostname=platform.node(),
        username=os.environ.get("USER") or os.environ.get("USERNAME") or "unknown",
        home_dir=Path.home(),
        jarvis_root=jarvis_root,
        projects_root=projects_root,
        container_runtime=container_rt,
        is_containerized=is_container,
        python_path=Path(sys.executable),
        node_path=_which("node"),
        uv_path=_which("uv"),
        git_path=_which("git"),
        llm_backends=detect_llm_backends(),
        env_vars={
            k: v for k, v in os.environ.items()
            if k.startswith("JARVIS_") or k in (
                "GITHUB_TOKEN", "ANTHROPIC_API_KEY", "OPENAI_API_KEY",
                "CONTRAST_API_KEY", "VIRTUAL_ENV", "CONDA_DEFAULT_ENV",
            )
        },
    )
    return env


_cached_env: Optional[JarvisEnvironment] = None


def get_environment(force_refresh: bool = False) -> JarvisEnvironment:
    """Cached environment — reuses detection within a session."""
    global _cached_env
    if _cached_env is None or force_refresh:
        _cached_env = detect_environment()
    return _cached_env


if __name__ == "__main__":
    import json
    env = detect_environment()
    print(json.dumps(env.to_dict(), indent=2))
