"""
JARVIS Common Utilities
Shared utilities for JARVIS framework — OS-agnostic runtime detection,
node awareness, and cross-platform path resolution.
"""

from .node_awareness import (
    get_current_hostname,
    get_all_ip_addresses,
    identify_current_node,
    get_best_route_to_node,
    get_node_info,
    can_reach_mo_o,
)

from .environment import (
    Platform,
    ContainerRuntime,
    LLMBackend,
    JarvisEnvironment,
    detect_platform,
    detect_container,
    detect_environment,
    find_jarvis_root,
    find_projects_root,
    detect_llm_backends,
    get_environment,
)

__all__ = [
    # Node awareness
    'get_current_hostname',
    'get_all_ip_addresses',
    'identify_current_node',
    'get_best_route_to_node',
    'get_node_info',
    'can_reach_mo_o',
    # Environment detection
    'Platform',
    'ContainerRuntime',
    'LLMBackend',
    'JarvisEnvironment',
    'detect_platform',
    'detect_container',
    'detect_environment',
    'find_jarvis_root',
    'find_projects_root',
    'detect_llm_backends',
    'get_environment',
]
