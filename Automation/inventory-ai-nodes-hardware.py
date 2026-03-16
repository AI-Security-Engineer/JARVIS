#!/usr/bin/env python3
"""
JARVIS AI Nodes Hardware Inventory Script
Queries all AI nodes for comprehensive hardware specifications:
- CPU (model, cores, threads, frequency)
- RAM (total, available, speed)
- Storage (size, speed, type, model)
- GPU (if available - model, VRAM, compute capability)
- Operating System
- Compute capabilities assessment

Created: 2026-01-08
Purpose: Enable intelligent compute routing decisions
"""

import subprocess
import json
import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Any
import yaml

# JARVIS root
JARVIS_ROOT = Path(__file__).parent.parent
COORDINATION_DIR = JARVIS_ROOT / "Shared-Outputs" / "coordination" / "inventory"
COORDINATION_DIR.mkdir(parents=True, exist_ok=True)

# Load node configuration
AI_HOSTS_YAML = JARVIS_ROOT / "Integrations" / "PAI" / "ai-hosts.yaml"


def load_node_config() -> Dict[str, Any]:
    """Load AI node configuration from ai-hosts.yaml"""
    try:
        with open(AI_HOSTS_YAML, 'r') as f:
            config = yaml.safe_load(f)
        return config
    except Exception as e:
        print(f"Error loading config: {e}", file=sys.stderr)
        return {}


def get_node_list() -> List[Dict[str, Any]]:
    """Extract node list from configuration"""
    config = load_node_config()
    nodes = []

    # Add NetBird static hosts
    if 'hosts' in config and 'netbird_hosts' in config['hosts']:
        static_hosts = config['hosts']['netbird_hosts'].get('static_hosts', [])
        for host in static_hosts:
            if host.get('enabled', False):
                nodes.append({
                    'name': host['name'],
                    'hostname': host.get('hostname', ''),
                    'ip': host.get('ip', ''),
                    'lan_ip': host.get('lan_ip', ''),
                    'ssh_user': host.get('ssh_user', 'augustine'),
                    'type': 'physical' if 'Physical' in host.get('name', '') else 'container'
                })

    # Add local primary
    if 'hosts' in config and 'local_primary' in config['hosts']:
        local = config['hosts']['local_primary']
        if local.get('enabled', False):
            # Extract from base_url
            base_url = local.get('base_url', '')
            if '10.20.30.12' in base_url:
                nodes.append({
                    'name': 'Mo-o',
                    'hostname': 'mo-o.netbird.cloud',
                    'ip': '100.127.151.216',
                    'lan_ip': '10.20.30.12',
                    'ssh_user': 'augustine',
                    'type': 'physical'
                })

    # Add known nodes from infrastructure docs (prioritize LAN IPs per JARVIS guidance)
    known_nodes = [
        {'name': 'ThinkBlack', 'hostname': 'thinkblack.netbird.cloud', 'lan_ip': '192.168.1.251', 'ssh_user': 'abcinc', 'type': 'physical'},
        {'name': 'Tab', 'hostname': 'tab.netbird.cloud', 'lan_ip': None, 'ssh_user': 'augustine', 'type': 'container'},  # LXC on CommandCenter
        {'name': 'RoguePurple', 'hostname': 'roguepurple.netbird.cloud', 'lan_ip': '192.168.1.248', 'ip': '100.127.173.26', 'ssh_user': 'tgg', 'type': 'physical'},
        {'name': 'Silver', 'hostname': 'silver.netbird.cloud', 'lan_ip': '192.168.1.142', 'ssh_user': 'augustine', 'type': 'physical'},
        {'name': 'ThinkPurple', 'hostname': 'thinkpurple.netbird.cloud', 'lan_ip': None, 'ssh_user': 'augustine', 'type': 'container'},  # LXC on CommandCenter
        {'name': 'CommandCenter', 'hostname': 'commandcenter.netbird.cloud', 'lan_ip': '192.168.1.98', 'ip': '100.127.32.139', 'ssh_user': 'augustine', 'type': 'physical'},
    ]

    # Merge known nodes (don't duplicate)
    existing_names = {n['name'] for n in nodes}
    for node in known_nodes:
        if node['name'] not in existing_names:
            nodes.append(node)

    return nodes


def execute_remote_command(hostname: str, user: str, command: str, timeout: int = 10, lan_ip: Optional[str] = None) -> Optional[str]:
    """Execute command on remote node via SSH
    Per JARVIS guidance: Prioritize LAN IPs over NetBird hostnames for local nodes
    """
    # Try LAN IP first if available (per JARVIS guidance)
    targets = []
    if lan_ip:
        targets.append((lan_ip, 'LAN IP'))
    targets.append((hostname, 'NetBird hostname'))

    for target, target_type in targets:
        try:
            ssh_cmd = [
                'ssh',
                '-o', 'ConnectTimeout=5',
                '-o', 'StrictHostKeyChecking=no',
                '-o', 'BatchMode=yes',
                f'{user}@{target}',
                command
            ]
            result = subprocess.run(
                ssh_cmd,
                capture_output=True,
                text=True,
                timeout=timeout
            )
            if result.returncode == 0:
                if target_type == 'LAN IP':
                    print(f"  ✅ Connected via {target_type} ({target})", file=sys.stderr)
                return result.stdout.strip()
            else:
                # Only print error if this was the last attempt
                if target == targets[-1][0]:
                    print(f"  ⚠️  Command failed on {target} ({target_type}): {result.stderr.strip()}", file=sys.stderr)
        except subprocess.TimeoutExpired:
            if target == targets[-1][0]:
                print(f"  ⏱️  Timeout on {target} ({target_type})", file=sys.stderr)
        except Exception as e:
            if target == targets[-1][0]:
                print(f"  ❌ Error on {target} ({target_type}): {e}", file=sys.stderr)

    return None


def get_cpu_info(hostname: str, user: str, lan_ip: Optional[str] = None) -> Dict[str, Any]:
    """Get CPU information"""
    cpu_info = {}

    # CPU model
    model = execute_remote_command(hostname, user, "lscpu | grep 'Model name' | cut -d: -f2 | xargs", lan_ip=lan_ip)
    if model:
        cpu_info['model'] = model

    # CPU cores
    cores = execute_remote_command(hostname, user, "nproc", lan_ip=lan_ip)
    if cores:
        cpu_info['cores'] = int(cores)

    # CPU threads
    threads = execute_remote_command(hostname, user, "lscpu | grep '^CPU(s):' | awk '{print $2}'", lan_ip=lan_ip)
    if threads:
        cpu_info['threads'] = int(threads)

    # CPU frequency
    freq = execute_remote_command(hostname, user, "lscpu | grep 'CPU max MHz' | awk '{print $4}' || lscpu | grep 'CPU MHz' | awk '{print $3}' | head -1", lan_ip=lan_ip)
    if freq:
        try:
            cpu_info['frequency_mhz'] = float(freq)
        except:
            pass

    # CPU architecture
    arch = execute_remote_command(hostname, user, "uname -m", lan_ip=lan_ip)
    if arch:
        cpu_info['architecture'] = arch

    # CPU flags (for compute capabilities)
    flags = execute_remote_command(hostname, user, "lscpu | grep 'Flags' | cut -d: -f2", lan_ip=lan_ip)
    if flags:
        cpu_info['flags'] = flags.strip()
        # Check for specific compute capabilities
        flags_lower = flags.lower()
        cpu_info['has_avx'] = 'avx' in flags_lower
        cpu_info['has_avx2'] = 'avx2' in flags_lower
        cpu_info['has_avx512'] = 'avx512' in flags_lower
        cpu_info['has_sse4'] = 'sse4' in flags_lower

    return cpu_info


def get_ram_info(hostname: str, user: str, lan_ip: Optional[str] = None) -> Dict[str, Any]:
    """Get RAM information"""
    ram_info = {}

    # Total RAM
    total_ram = execute_remote_command(hostname, user, "free -g | grep '^Mem:' | awk '{print $2}'", lan_ip=lan_ip)
    if total_ram:
        ram_info['total_gb'] = int(total_ram)

    # Available RAM
    avail_ram = execute_remote_command(hostname, user, "free -g | grep '^Mem:' | awk '{print $7}'", lan_ip=lan_ip)
    if avail_ram:
        ram_info['available_gb'] = int(avail_ram)

    # RAM speed (if available)
    ram_speed = execute_remote_command(hostname, user, "sudo dmidecode -t memory 2>/dev/null | grep -i speed | head -1 | grep -oE '[0-9]+' | head -1 || echo ''", lan_ip=lan_ip)
    if ram_speed and ram_speed.isdigit():
        ram_info['speed_mhz'] = int(ram_speed)

    # RAM type
    ram_type = execute_remote_command(hostname, user, "sudo dmidecode -t memory 2>/dev/null | grep -i 'DDR' | head -1 | awk '{print $2}' || echo ''", lan_ip=lan_ip)
    if ram_type:
        ram_info['type'] = ram_type.strip()

    return ram_info


def get_storage_info(hostname: str, user: str, lan_ip: Optional[str] = None) -> Dict[str, Any]:
    """Get storage information"""
    storage_info = {}

    # Root filesystem size
    root_size = execute_remote_command(hostname, user, "df -h / | tail -1 | awk '{print $2}'", lan_ip=lan_ip)
    if root_size:
        storage_info['root_size'] = root_size

    # Root filesystem used
    root_used = execute_remote_command(hostname, user, "df -h / | tail -1 | awk '{print $3}'", lan_ip=lan_ip)
    if root_used:
        storage_info['root_used'] = root_used

    # Root filesystem available
    root_avail = execute_remote_command(hostname, user, "df -h / | tail -1 | awk '{print $4}'", lan_ip=lan_ip)
    if root_avail:
        storage_info['root_available'] = root_avail

    # Disk model and type (if available)
    disk_model = execute_remote_command(hostname, user, "lsblk -d -o MODEL,SIZE,TYPE | grep -v '^MODEL' | head -1", lan_ip=lan_ip)
    if disk_model:
        parts = disk_model.split()
        if len(parts) >= 2:
            storage_info['primary_disk_model'] = parts[0] if parts[0] != '-' else None
            storage_info['primary_disk_size'] = parts[1] if len(parts) > 1 else None
            storage_info['primary_disk_type'] = parts[2] if len(parts) > 2 else None

    # Check if SSD
    is_ssd = execute_remote_command(hostname, user, "lsblk -d -o ROTA | tail -n +2 | head -1", lan_ip=lan_ip)
    if is_ssd:
        storage_info['is_ssd'] = (is_ssd.strip() == '0')

    # Disk speed (if available via hdparm)
    disk_speed = execute_remote_command(hostname, user, "sudo hdparm -Tt /dev/sda 2>/dev/null | grep 'Timing' | tail -1 || echo ''", lan_ip=lan_ip)
    if disk_speed:
        storage_info['disk_speed_test'] = disk_speed.strip()

    return storage_info


def get_gpu_info(hostname: str, user: str, lan_ip: Optional[str] = None) -> Dict[str, Any]:
    """Get GPU information"""
    gpu_info = {}

    # Check for NVIDIA GPUs
    nvidia_gpus = execute_remote_command(hostname, user, "nvidia-smi --query-gpu=name,memory.total,compute_cap --format=csv,noheader 2>/dev/null || echo ''", lan_ip=lan_ip)
    if nvidia_gpus and nvidia_gpus.strip():
        gpu_list = []
        for line in nvidia_gpus.strip().split('\n'):
            if line.strip():
                parts = line.split(',')
                if len(parts) >= 2:
                    gpu_list.append({
                        'model': parts[0].strip(),
                        'vram': parts[1].strip() if len(parts) > 1 else 'Unknown',
                        'compute_capability': parts[2].strip() if len(parts) > 2 else 'Unknown'
                    })
        if gpu_list:
            gpu_info['nvidia_gpus'] = gpu_list
            gpu_info['gpu_count'] = len(gpu_list)

    # Check for AMD GPUs
    amd_gpus = execute_remote_command(hostname, user, "lspci | grep -i 'vga\\|3d\\|display' | grep -i amd || echo ''", lan_ip=lan_ip)
    if amd_gpus and amd_gpus.strip():
        gpu_info['amd_gpus'] = amd_gpus.strip().split('\n')
        if 'gpu_count' not in gpu_info:
            gpu_info['gpu_count'] = len(gpu_info['amd_gpus'])

    # Check for Intel integrated graphics
    intel_gpu = execute_remote_command(hostname, user, "lspci | grep -i 'vga\\|3d\\|display' | grep -i intel || echo ''", lan_ip=lan_ip)
    if intel_gpu and intel_gpu.strip():
        gpu_info['intel_integrated'] = True

    # Overall GPU status
    if not gpu_info:
        gpu_info['gpu_available'] = False
    else:
        gpu_info['gpu_available'] = True

    return gpu_info


def get_os_info(hostname: str, user: str, lan_ip: Optional[str] = None) -> Dict[str, Any]:
    """Get operating system information"""
    os_info = {}

    # OS name
    os_name = execute_remote_command(hostname, user, "cat /etc/os-release | grep '^NAME=' | cut -d= -f2 | tr -d '\"'", lan_ip=lan_ip)
    if os_name:
        os_info['name'] = os_name

    # OS version
    os_version = execute_remote_command(hostname, user, "cat /etc/os-release | grep '^VERSION=' | cut -d= -f2 | tr -d '\"'", lan_ip=lan_ip)
    if os_version:
        os_info['version'] = os_version

    # Kernel version
    kernel = execute_remote_command(hostname, user, "uname -r", lan_ip=lan_ip)
    if kernel:
        os_info['kernel'] = kernel

    # Hostname
    hostname_actual = execute_remote_command(hostname, user, "hostname", lan_ip=lan_ip)
    if hostname_actual:
        os_info['hostname'] = hostname_actual

    return os_info


def assess_compute_capabilities(node_data: Dict[str, Any]) -> Dict[str, Any]:
    """Assess compute capabilities based on hardware"""
    capabilities = {
        'cpu_compute_tier': 'low',
        'gpu_compute_tier': 'none',
        'recommended_workloads': [],
        'compute_score': 0
    }

    # CPU assessment
    cpu_cores = node_data.get('cpu', {}).get('cores', 0)
    cpu_threads = node_data.get('cpu', {}).get('threads', 0)
    ram_gb = node_data.get('ram', {}).get('total_gb', 0)

    if cpu_cores >= 16 or cpu_threads >= 32:
        capabilities['cpu_compute_tier'] = 'high'
        capabilities['compute_score'] += 30
    elif cpu_cores >= 8 or cpu_threads >= 16:
        capabilities['cpu_compute_tier'] = 'medium'
        capabilities['compute_score'] += 20
    else:
        capabilities['cpu_compute_tier'] = 'low'
        capabilities['compute_score'] += 10

    # RAM assessment
    if ram_gb >= 32:
        capabilities['compute_score'] += 30
        capabilities['recommended_workloads'].append('large_model_inference')
        capabilities['recommended_workloads'].append('batch_processing')
    elif ram_gb >= 16:
        capabilities['compute_score'] += 20
        capabilities['recommended_workloads'].append('medium_model_inference')
    else:
        capabilities['compute_score'] += 10
        capabilities['recommended_workloads'].append('light_tasks')

    # GPU assessment
    gpu_info = node_data.get('gpu', {})
    if gpu_info.get('gpu_available', False):
        nvidia_gpus = gpu_info.get('nvidia_gpus', [])
        if nvidia_gpus:
            total_vram = 0
            for gpu in nvidia_gpus:
                vram_str = gpu.get('vram', '0 MiB')
                try:
                    vram_mb = int(vram_str.replace(' MiB', '').replace(' MB', ''))
                    total_vram += vram_mb
                except:
                    pass

            if total_vram >= 24000:  # 24GB+
                capabilities['gpu_compute_tier'] = 'high'
                capabilities['compute_score'] += 40
                capabilities['recommended_workloads'].append('gpu_training')
                capabilities['recommended_workloads'].append('gpu_inference')
            elif total_vram >= 12000:  # 12GB+
                capabilities['gpu_compute_tier'] = 'medium'
                capabilities['compute_score'] += 30
                capabilities['recommended_workloads'].append('gpu_inference')
            else:
                capabilities['gpu_compute_tier'] = 'low'
                capabilities['compute_score'] += 20
                capabilities['recommended_workloads'].append('light_gpu_tasks')

    # Overall tier
    if capabilities['compute_score'] >= 80:
        capabilities['overall_tier'] = 'high'
    elif capabilities['compute_score'] >= 50:
        capabilities['overall_tier'] = 'medium'
    else:
        capabilities['overall_tier'] = 'low'

    return capabilities


def inventory_node(node: Dict[str, Any]) -> Dict[str, Any]:
    """Inventory a single node"""
    name = node['name']
    hostname = node.get('hostname', '')
    user = node.get('ssh_user', 'augustine')

    print(f"\n🔍 Inventorying {name} ({hostname})...")

    node_data = {
        'name': name,
        'hostname': hostname,
        'ip': node.get('ip', ''),
        'lan_ip': node.get('lan_ip', ''),
        'type': node.get('type', 'unknown'),
        'inventory_timestamp': datetime.now().isoformat(),
        'status': 'success'
    }

    try:
        # Test connectivity first (prioritize LAN IP per JARVIS guidance)
        lan_ip = node.get('lan_ip')
        connection_method = f"LAN IP ({lan_ip})" if lan_ip else f"NetBird ({hostname})"
        print(f"  🔌 Connecting via {connection_method}...")

        test = execute_remote_command(hostname, user, "echo 'connected'", lan_ip=lan_ip)
        if not test:
            node_data['status'] = 'unreachable'
            print(f"  ❌ Cannot connect to {name}")
            return node_data

        print("  ✅ Connected")

        # Gather hardware info (pass LAN IP to all functions)
        print("  📊 Gathering CPU info...")
        node_data['cpu'] = get_cpu_info(hostname, user, lan_ip=lan_ip)

        print("  💾 Gathering RAM info...")
        node_data['ram'] = get_ram_info(hostname, user, lan_ip=lan_ip)

        print("  💿 Gathering storage info...")
        node_data['storage'] = get_storage_info(hostname, user, lan_ip=lan_ip)

        print("  🎮 Gathering GPU info...")
        node_data['gpu'] = get_gpu_info(hostname, user, lan_ip=lan_ip)

        print("  🖥️  Gathering OS info...")
        node_data['os'] = get_os_info(hostname, user, lan_ip=lan_ip)

        # Assess capabilities
        print("  ⚡ Assessing compute capabilities...")
        node_data['capabilities'] = assess_compute_capabilities(node_data)

        print(f"  ✅ {name} inventory complete")

    except Exception as e:
        node_data['status'] = 'error'
        node_data['error'] = str(e)
        print(f"  ❌ Error inventorying {name}: {e}")

    return node_data


def main():
    """Main inventory function"""
    print("=" * 80)
    print("JARVIS AI Nodes Hardware Inventory")
    print("=" * 80)
    print(f"Timestamp: {datetime.now().isoformat()}")
    print(f"Coordination Directory: {COORDINATION_DIR}")
    print()

    # Get node list
    nodes = get_node_list()
    print(f"Found {len(nodes)} nodes to inventory:")
    for node in nodes:
        print(f"  - {node['name']} ({node.get('hostname', 'N/A')})")

    # Inventory all nodes
    inventory_results = []
    for node in nodes:
        result = inventory_node(node)
        inventory_results.append(result)

    # Save individual node results
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    for result in inventory_results:
        node_file = COORDINATION_DIR / f"{result['name']}_inventory_{timestamp}.json"
        with open(node_file, 'w') as f:
            json.dump(result, f, indent=2)
        print(f"  💾 Saved: {node_file}")

    # Create consolidated inventory
    consolidated = {
        'inventory_timestamp': datetime.now().isoformat(),
        'total_nodes': len(inventory_results),
        'nodes': inventory_results,
        'summary': {
            'successful': len([n for n in inventory_results if n.get('status') == 'success']),
            'unreachable': len([n for n in inventory_results if n.get('status') == 'unreachable']),
            'errors': len([n for n in inventory_results if n.get('status') == 'error'])
        }
    }

    # Save consolidated inventory
    consolidated_file = COORDINATION_DIR / f"consolidated_inventory_{timestamp}.json"
    with open(consolidated_file, 'w') as f:
        json.dump(consolidated, f, indent=2)

    # Generate markdown report
    report_file = COORDINATION_DIR / f"hardware_inventory_report_{timestamp}.md"
    generate_markdown_report(consolidated, report_file)

    print("\n" + "=" * 80)
    print("Inventory Complete")
    print("=" * 80)
    print(f"✅ Consolidated inventory: {consolidated_file}")
    print(f"✅ Markdown report: {report_file}")
    print("\nSummary:")
    print(f"  - Successful: {consolidated['summary']['successful']}")
    print(f"  - Unreachable: {consolidated['summary']['unreachable']}")
    print(f"  - Errors: {consolidated['summary']['errors']}")

    return consolidated


def generate_markdown_report(data: Dict[str, Any], output_file: Path):
    """Generate markdown report from inventory data"""
    with open(output_file, 'w') as f:
        f.write("# JARVIS AI Nodes Hardware Inventory Report\n\n")
        f.write(f"**Generated:** {data['inventory_timestamp']}\n\n")
        f.write(f"**Total Nodes:** {data['total_nodes']}\n\n")
        f.write("**Summary:**\n")
        f.write(f"- ✅ Successful: {data['summary']['successful']}\n")
        f.write(f"- ⚠️  Unreachable: {data['summary']['unreachable']}\n")
        f.write(f"- ❌ Errors: {data['summary']['errors']}\n\n")
        f.write("---\n\n")

        for node in data['nodes']:
            f.write(f"## {node['name']}\n\n")
            f.write(f"**Status:** {node.get('status', 'unknown').upper()}\n\n")

            if node.get('status') != 'success':
                f.write("*Node unreachable or error occurred*\n\n")
                if 'error' in node:
                    f.write(f"**Error:** {node['error']}\n\n")
                continue

            # CPU
            cpu = node.get('cpu', {})
            f.write("### CPU\n\n")
            f.write(f"- **Model:** {cpu.get('model', 'Unknown')}\n")
            f.write(f"- **Cores:** {cpu.get('cores', 'Unknown')}\n")
            f.write(f"- **Threads:** {cpu.get('threads', 'Unknown')}\n")
            if 'frequency_mhz' in cpu:
                f.write(f"- **Frequency:** {cpu['frequency_mhz']} MHz\n")
            f.write(f"- **Architecture:** {cpu.get('architecture', 'Unknown')}\n")
            if cpu.get('has_avx2'):
                f.write("- **AVX2:** ✅ Yes\n")
            if cpu.get('has_avx512'):
                f.write("- **AVX512:** ✅ Yes\n")
            f.write("\n")

            # RAM
            ram = node.get('ram', {})
            f.write("### RAM\n\n")
            f.write(f"- **Total:** {ram.get('total_gb', 'Unknown')} GB\n")
            f.write(f"- **Available:** {ram.get('available_gb', 'Unknown')} GB\n")
            if 'speed_mhz' in ram:
                f.write(f"- **Speed:** {ram['speed_mhz']} MHz\n")
            if 'type' in ram:
                f.write(f"- **Type:** {ram['type']}\n")
            f.write("\n")

            # Storage
            storage = node.get('storage', {})
            f.write("### Storage\n\n")
            f.write(f"- **Root Size:** {storage.get('root_size', 'Unknown')}\n")
            f.write(f"- **Root Used:** {storage.get('root_used', 'Unknown')}\n")
            f.write(f"- **Root Available:** {storage.get('root_available', 'Unknown')}\n")
            if 'primary_disk_model' in storage:
                f.write(f"- **Primary Disk:** {storage.get('primary_disk_model', 'Unknown')} ")
                f.write(f"({storage.get('primary_disk_size', 'Unknown')}, {storage.get('primary_disk_type', 'Unknown')})\n")
            if 'is_ssd' in storage:
                f.write(f"- **SSD:** {'✅ Yes' if storage['is_ssd'] else '❌ No'}\n")
            f.write("\n")

            # GPU
            gpu = node.get('gpu', {})
            f.write("### GPU\n\n")
            if gpu.get('gpu_available', False):
                if 'nvidia_gpus' in gpu:
                    f.write("**NVIDIA GPUs:**\n")
                    for i, gpu_info in enumerate(gpu['nvidia_gpus'], 1):
                        f.write(f"- **GPU {i}:** {gpu_info.get('model', 'Unknown')}\n")
                        f.write(f"  - VRAM: {gpu_info.get('vram', 'Unknown')}\n")
                        f.write(f"  - Compute Capability: {gpu_info.get('compute_capability', 'Unknown')}\n")
                if 'amd_gpus' in gpu:
                    f.write("**AMD GPUs:**\n")
                    for gpu_line in gpu['amd_gpus']:
                        f.write(f"- {gpu_line}\n")
                if gpu.get('intel_integrated'):
                    f.write("- **Intel Integrated Graphics:** ✅ Yes\n")
            else:
                f.write("❌ No GPU detected\n")
            f.write("\n")

            # OS
            os_info = node.get('os', {})
            f.write("### Operating System\n\n")
            f.write(f"- **OS:** {os_info.get('name', 'Unknown')} {os_info.get('version', '')}\n")
            f.write(f"- **Kernel:** {os_info.get('kernel', 'Unknown')}\n")
            f.write(f"- **Hostname:** {os_info.get('hostname', 'Unknown')}\n")
            f.write("\n")

            # Capabilities
            caps = node.get('capabilities', {})
            f.write("### Compute Capabilities Assessment\n\n")
            f.write(f"- **Overall Tier:** {caps.get('overall_tier', 'Unknown').upper()}\n")
            f.write(f"- **CPU Tier:** {caps.get('cpu_compute_tier', 'Unknown').upper()}\n")
            f.write(f"- **GPU Tier:** {caps.get('gpu_compute_tier', 'Unknown').upper()}\n")
            f.write(f"- **Compute Score:** {caps.get('compute_score', 0)}/100\n")
            if caps.get('recommended_workloads'):
                f.write(f"- **Recommended Workloads:** {', '.join(caps['recommended_workloads'])}\n")
            f.write("\n")

            f.write("---\n\n")


if __name__ == '__main__':
    try:
        result = main()
        sys.exit(0 if result['summary']['successful'] > 0 else 1)
    except KeyboardInterrupt:
        print("\n\n⚠️  Inventory interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Fatal error: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)
