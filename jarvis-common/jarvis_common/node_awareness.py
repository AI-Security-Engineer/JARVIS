"""
JARVIS Node Awareness Module
Detects current node identity and network configuration for intelligent routing

Created: 2026-01-08
Purpose: Enable JARVIS to be self-aware of which node it's running on
"""

import socket
import subprocess
import json
from pathlib import Path
from typing import Dict, List, Optional, Any
import ipaddress

# JARVIS root
JARVIS_ROOT = Path(__file__).parent.parent.parent


def get_current_hostname() -> str:
    """Get current system hostname"""
    return socket.gethostname().lower()


def get_all_ip_addresses() -> List[str]:
    """Get all IP addresses assigned to this system"""
    ips = []
    try:
        # Get hostname
        hostname = socket.gethostname()

        # Get all IPs
        result = socket.getaddrinfo(hostname, None, socket.AF_INET)
        for item in result:
            ip = item[4][0]
            if ip not in ips and not ip.startswith('127.'):
                ips.append(ip)

        # Also check network interfaces directly
        try:
            result = subprocess.run(
                ['ip', 'addr', 'show'],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0:
                for line in result.stdout.split('\n'):
                    if 'inet ' in line and '127.0.0.1' not in line:
                        ip = line.split()[1].split('/')[0]
                        if ip not in ips:
                            ips.append(ip)
        except:
            pass

    except Exception:
        pass

    return ips


def identify_current_node() -> Optional[Dict[str, Any]]:
    """Identify which JARVIS node this system is"""
    hostname = get_current_hostname()
    ips = get_all_ip_addresses()

    # Load node registry
    node_registry = load_node_registry()

    # Try to match by hostname first
    for node in node_registry:
        node_hostname = node.get('hostname', '').replace('.netbird.cloud', '').lower()
        if hostname.startswith(node_hostname) or node_hostname in hostname:
            return {
                'name': node['name'],
                'hostname': hostname,
                'ips': ips,
                'matched_by': 'hostname',
                'node_config': node
            }

    # Try to match by IP address
    for node in node_registry:
        node_lan_ip = node.get('lan_ip')
        node_ips = node.get('ips', [])

        if node_lan_ip and node_lan_ip in ips:
            return {
                'name': node['name'],
                'hostname': hostname,
                'ips': ips,
                'matched_by': 'lan_ip',
                'node_config': node
            }

        for node_ip in node_ips:
            if node_ip in ips:
                return {
                    'name': node['name'],
                    'hostname': hostname,
                    'ips': ips,
                    'matched_by': 'ip',
                    'node_config': node
                }

    # No match found
    return {
        'name': 'unknown',
        'hostname': hostname,
        'ips': ips,
        'matched_by': None,
        'node_config': None
    }


def load_node_registry() -> List[Dict[str, Any]]:
    """Load node registry from configuration files"""
    nodes = []

    # Try to load from ai-hosts.yaml
    ai_hosts_file = JARVIS_ROOT / "Integrations" / "PAI" / "ai-hosts.yaml"
    if ai_hosts_file.exists():
        try:
            import yaml
            with open(ai_hosts_file, 'r') as f:
                config = yaml.safe_load(f)

            if 'hosts' in config:
                # Add NetBird static hosts
                if 'netbird_hosts' in config['hosts']:
                    static_hosts = config['hosts']['netbird_hosts'].get('static_hosts', [])
                    for host in static_hosts:
                        if host.get('enabled', False):
                            node_ips = []
                            if host.get('lan_ip'):
                                node_ips.append(host['lan_ip'])
                            if host.get('ip'):
                                node_ips.append(host['ip'])

                            nodes.append({
                                'name': host['name'],
                                'hostname': host.get('hostname', ''),
                                'lan_ip': host.get('lan_ip'),
                                'ip': host.get('ip'),
                                'ips': node_ips,
                                'ssh_user': host.get('ssh_user', 'augustine'),
                                'type': host.get('type', 'physical')
                            })
        except Exception:
            pass

    # Add known nodes (from user's information)
    known_nodes = [
        {
            'name': 'CommandCenter',
            'hostname': 'commandcenter',
            'lan_ip': '192.168.1.98',
            'ips': ['192.168.1.98', '10.20.30.207'],
            'ssh_user': 'augustine',
            'type': 'physical',
            'networks': {
                'primary': '192.168.1.0/24',
                'secondary': '10.20.30.0/24'
            }
        },
        {
            'name': 'TeamPurple',
            'hostname': 'teampurple',
            'lan_ip': '192.168.1.191',
            'ips': ['192.168.1.191'],
            'ssh_user': 'augustine',
            'type': 'physical'
        },
        {
            'name': 'Tab',
            'hostname': 'tab',
            'lan_ip': '192.168.1.194',
            'ips': ['192.168.1.194'],
            'ssh_user': 'augustine',
            'type': 'container',
            'parent': 'CommandCenter'
        },
        {
            'name': 'Mo-o',
            'hostname': 'mo-o',
            'lan_ip': '10.20.30.12',
            'ips': ['10.20.30.12'],
            'ssh_user': 'augustine',
            'type': 'physical',
            'network': '10.20.30.0/24',
            'accessible_via': {
                'node': 'CommandCenter',
                'via_ip': '10.20.30.207'
            }
        }
    ]

    # Merge known nodes (don't duplicate)
    existing_names = {n['name'] for n in nodes}
    for node in known_nodes:
        if node['name'] not in existing_names:
            nodes.append(node)

    return nodes


def get_best_route_to_node(target_node: str, current_node: Optional[Dict[str, Any]] = None) -> Optional[str]:
    """Determine best route (IP) to reach target node from current node"""
    if not current_node:
        current_node = identify_current_node()

    # Load target node config
    node_registry = load_node_registry()
    target_config = None
    for node in node_registry:
        if node['name'].lower() == target_node.lower():
            target_config = node
            break

    if not target_config:
        return None

    # If we're on the same network, use LAN IP
    current_ips = current_node.get('ips', [])
    target_lan_ip = target_config.get('lan_ip')

    # Check if target is on same network as any of our IPs
    for current_ip in current_ips:
        if target_lan_ip:
            # Simple check: same subnet
            try:
                current_net = ipaddress.ip_network(f"{current_ip}/24", strict=False)
                target_net = ipaddress.ip_network(f"{target_lan_ip}/24", strict=False)
                if current_net == target_net:
                    return target_lan_ip
            except:
                pass

    # Check if target is accessible via gateway node
    accessible_via = target_config.get('accessible_via')
    if accessible_via:
        gateway_node = accessible_via.get('node')
        if gateway_node == current_node.get('name'):
            # We are the gateway, use the via IP
            return target_lan_ip

    # Default: return LAN IP
    return target_lan_ip


def get_node_info() -> Dict[str, Any]:
    """Get comprehensive information about current node"""
    current = identify_current_node()

    return {
        'current_node': current,
        'hostname': get_current_hostname(),
        'all_ips': get_all_ip_addresses(),
        'network_interfaces': get_network_interfaces(),
        'can_reach_mo_o': can_reach_mo_o(current)
    }


def get_network_interfaces() -> List[Dict[str, Any]]:
    """Get network interface information"""
    interfaces = []
    try:
        result = subprocess.run(
            ['ip', 'addr', 'show'],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            current_if = None
            for line in result.stdout.split('\n'):
                if line.strip().startswith('1:') or line.strip().startswith('2:'):
                    if current_if:
                        interfaces.append(current_if)
                    parts = line.split(':')
                    if len(parts) >= 2:
                        current_if = {
                            'name': parts[1].strip(),
                            'ips': []
                        }
                elif 'inet ' in line and current_if:
                    ip = line.split()[1].split('/')[0]
                    current_if['ips'].append(ip)

            if current_if:
                interfaces.append(current_if)
    except:
        pass

    return interfaces


def can_reach_mo_o(current_node: Optional[Dict[str, Any]] = None) -> bool:
    """Check if current node can reach Mo-o (10.20.30.12)"""
    if not current_node:
        current_node = identify_current_node()

    # CommandCenter can reach Mo-o via 10.20.30.207
    if current_node.get('name') == 'CommandCenter':
        return True

    # Check if we have an IP on 10.20.30.0/24 network
    current_ips = current_node.get('ips', [])
    for ip in current_ips:
        try:
            ip_obj = ipaddress.ip_address(ip)
            if ip_obj in ipaddress.ip_network('10.20.30.0/24'):
                return True
        except:
            pass

    return False


if __name__ == '__main__':
    # Test node awareness
    info = get_node_info()
    print(json.dumps(info, indent=2))
