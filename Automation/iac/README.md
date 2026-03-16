# JARVIS Infrastructure as Code

Ansible and Terraform configurations for the 7-node SIGIL cluster.

## Cluster Topology

| Node | IP | Role | Services |
|------|-----|------|----------|
| CommandCenter | 10.20.30.207 | Orchestrator | jarvis-web, pocketbase, caddy |
| PurpleTeam | 10.20.30.100 | Compute Worker | jarvis-worker, scan tools |
| Envy | 10.20.30.101 | Application Services | COMPASS, SAGE, Email |
| ThinkBlack | 10.20.30.102 | Knowledge | PocketBase replica, Fabric |
| Silver | 10.20.30.103 | Archive/NAS | rsync, nightly backups |
| Xanan | 10.20.30.104 | GPU Inference | vLLM (2x RTX 3060) |
| Backups | 10.20.30.200 | PBS | ProxMox Backup Server |

## Prerequisites

- SSH key `~/.ssh/id_ed25519_jarvis_cluster` distributed to all nodes
- **Ansible** installed: `pip3 install ansible` (primary config management for SIGIL cluster)
- **Terraform** installed (for VM provisioning only)
- Credentials in `jarvis-credentials/credentials.env`

## IaC and configuration management tooling (GitHub-managed)

JARVIS expects the following tooling for Infrastructure as Code and configuration management managed via GitHub:

| Tool | Role | Install / reference |
|------|------|---------------------|
| **Ansible** | Configuration management, playbooks/roles | `pip install ansible`; used in this directory |
| **Terraform** | VM/infra provisioning, state in version control | Install from hashicorp; `Automation/iac/terraform/` |
| **SALT** | Alternative config management (minion/master) | Install per platform if adopting Salt states |
| **Puppet** | Alternative config management (agent/master) | Install per platform if adopting Puppet manifests |

Use Ansible and Terraform as the primary stack for this repo; add SALT or Puppet when projects require them. All IaC and CM code should live under version control (e.g. this repo or org-specific repos) and be applied via CI or manual runs.

## Ansible Usage

```bash
# Full cluster deployment
./run-ansible.sh

# Specific role only
./run-ansible.sh --tags security

# Single node
./run-ansible.sh --limit commandcenter

# Dry run
./run-ansible.sh --check

# Specific role on specific node
./run-ansible.sh --tags fabric --limit thinkblack
```

### Available Tags

| Tag | Roles | Nodes |
|-----|-------|-------|
| `common` | SSH keys, PATH, ~/bin | All |
| `security` | 28 security tools | CommandCenter, PurpleTeam |
| `fabric` | Fabric CLI + patterns | CommandCenter, PurpleTeam, ThinkBlack |
| `pocketbase` | PocketBase primary | CommandCenter |
| `replica` | PocketBase replica | ThinkBlack |
| `worker` | Scan job worker | PurpleTeam |
| `services` | COMPASS/SAGE/Email | Envy |
| `web` | Next.js platform | CommandCenter |
| `backup` | Nightly rsync to Silver | CommandCenter |
| `vllm` | NVIDIA + vLLM | Xanan VMs |

## Terraform Usage

Terraform manages VM provisioning on Xanan only.

```bash
# Copy and fill in variables
cp terraform/terraform.tfvars.example terraform/terraform.tfvars

# Plan (review changes)
./run-terraform.sh plan

# Apply (create VMs)
./run-terraform.sh apply

# Show outputs (VM IPs)
./run-terraform.sh output
```

## Node-Specific Notes

- **PurpleTeam/ThinkBlack**: No sudo access. Tools install to `~/bin/`.
- **PurpleTeam**: No DNS. Binary tools copied from CommandCenter.
- **Xanan VMs**: Require manual Ubuntu 24.04 install after Terraform creates VMs.
- **Silver**: Receives nightly backups from CommandCenter.
- **Backups**: Managed by ProxMox Backup Server (PBS), not Ansible.

## NIST CSF 2.0 Alignment

- **PR.PS** (Platform Security): Ansible enforces consistent configuration
- **GV.RM** (Risk Management): Terraform state tracks infrastructure drift
- **PR.AA** (Access Control): SSH key distribution via `common` role
- **RC.RP** (Recovery Planning): Backup role automates nightly archival
