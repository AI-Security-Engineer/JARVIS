#!/usr/bin/env bash

# PLATFORM: Linux/macOS only. Windows users: run via WSL2.
# See Documentation/WINDOWS-WSL-SETUP.md
set -euo pipefail

# JARVIS/SIGIL Cluster Health Check
# Verifies all nodes reachable, services running, GPU drivers loaded

readonly SCRIPT_NAME="$(basename "$0")"
readonly SSH_KEY="$HOME/.ssh/id_ed25519_jarvis_cluster"
readonly REMOTE_USER="augustine"

declare -A SIGIL_NODES=(
    [CommandCenter]="10.20.30.207"
    [PurpleTeam]="10.20.30.100"
    [Envy]="10.20.30.101"
    [ThinkBlack]="10.20.30.102"
    [Silver]="10.20.30.103"
    [Xanan]="10.20.30.104"
    [Backups]="10.20.30.200"
)

declare -A NODE_ROLES=(
    [CommandCenter]="Orchestrator + Web"
    [PurpleTeam]="CPU Compute"
    [Envy]="App Services"
    [ThinkBlack]="Light Services"
    [Silver]="Artifact Archive"
    [Xanan]="GPU Compute"
    [Backups]="PBS"
)

PASS=0
FAIL=0
WARN=0

GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

pass() { ((PASS++)); printf "  ${GREEN}PASS${NC} %s\n" "$*"; }
fail() { ((FAIL++)); printf "  ${RED}FAIL${NC} %s\n" "$*"; }
warn() { ((WARN++)); printf "  ${YELLOW}WARN${NC} %s\n" "$*"; }

ssh_cmd() {
    local ip="$1"; shift
    ssh -o ConnectTimeout=5 -o BatchMode=yes -i "$SSH_KEY" "${REMOTE_USER}@${ip}" "$@" 2>/dev/null
}

check_node_reachable() {
    local node="$1"
    local ip="${SIGIL_NODES[$node]}"

    if ssh_cmd "$ip" "hostname" &>/dev/null; then
        pass "$node ($ip) -- SSH reachable"
        return 0
    else
        fail "$node ($ip) -- SSH unreachable"
        return 1
    fi
}

check_node_resources() {
    local node="$1"
    local ip="${SIGIL_NODES[$node]}"

    local stats
    stats=$(ssh_cmd "$ip" "
        CPU=\$(top -bn1 | grep 'Cpu(s)' | awk '{print \$2}' 2>/dev/null || echo '?')
        MEM_USED=\$(free -g | awk '/Mem:/{print \$3}' 2>/dev/null || echo '?')
        MEM_TOTAL=\$(free -g | awk '/Mem:/{print \$2}' 2>/dev/null || echo '?')
        DISK_USED=\$(df -BG / | awk 'NR==2{print \$5}' 2>/dev/null || echo '?')
        echo \"\$CPU|\$MEM_USED|\$MEM_TOTAL|\$DISK_USED\"
    " 2>/dev/null)

    if [[ -n "$stats" ]]; then
        IFS='|' read -r cpu mem_used mem_total disk_pct <<< "$stats"
        disk_num="${disk_pct//%/}"

        if [[ "$disk_num" =~ ^[0-9]+$ ]] && (( disk_num > 90 )); then
            warn "$node -- Disk ${disk_pct} used (>90%)"
        else
            pass "$node -- CPU: ${cpu}%, RAM: ${mem_used}/${mem_total}GB, Disk: ${disk_pct}"
        fi
    fi
}

check_commandcenter_services() {
    local ip="${SIGIL_NODES[CommandCenter]}"

    for svc in jarvis-web pocketbase caddy; do
        local status
        status=$(ssh_cmd "$ip" "systemctl is-active $svc 2>/dev/null" || echo "inactive")
        if [[ "$status" == "active" ]]; then
            pass "CommandCenter -- $svc service active"
        else
            fail "CommandCenter -- $svc service $status"
        fi
    done

    local pb_health
    pb_health=$(ssh_cmd "$ip" "curl -s http://127.0.0.1:8090/api/health 2>/dev/null" || echo "{}")
    if echo "$pb_health" | grep -q "healthy"; then
        pass "CommandCenter -- PocketBase API healthy"
    else
        fail "CommandCenter -- PocketBase API unhealthy"
    fi

    local web_health
    web_health=$(ssh_cmd "$ip" "curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:3000/ 2>/dev/null" || echo "000")
    if [[ "$web_health" == "200" || "$web_health" == "307" ]]; then
        pass "CommandCenter -- JARVIS Web responding (HTTP $web_health)"
    else
        fail "CommandCenter -- JARVIS Web not responding (HTTP $web_health)"
    fi
}

check_xanan_gpu() {
    local ip="${SIGIL_NODES[Xanan]}"

    local vfio_check
    vfio_check=$(ssh_cmd "$ip" "lspci -nnk 2>/dev/null | grep -A1 -i nvidia | grep 'Kernel driver' | head -2" || echo "")

    if echo "$vfio_check" | grep -q "vfio-pci"; then
        pass "Xanan -- GPUs bound to vfio-pci (passthrough ready)"
    elif echo "$vfio_check" | grep -q "nvidia"; then
        pass "Xanan -- GPUs using nvidia driver (host mode)"
    else
        warn "Xanan -- GPU driver status unknown"
    fi
}

check_proxmox_cluster() {
    local ip="${SIGIL_NODES[CommandCenter]}"

    local node_count
    node_count=$(ssh_cmd "$ip" "sudo pvesh get /cluster/resources --type node 2>/dev/null | grep -c 'online'" || echo "0")

    if (( node_count >= 5 )); then
        pass "ProxMox cluster -- $node_count nodes online"
    elif (( node_count > 0 )); then
        warn "ProxMox cluster -- only $node_count nodes online"
    else
        fail "ProxMox cluster -- cannot query status"
    fi
}

main() {
    echo "============================================"
    echo "  JARVIS/SIGIL Cluster Health Check"
    echo "  $(date)"
    echo "============================================"
    echo ""

    echo "--- Node Connectivity ---"
    local ordered_nodes=(CommandCenter PurpleTeam Xanan Envy ThinkBlack Silver Backups)
    for node in "${ordered_nodes[@]}"; do
        check_node_reachable "$node" || true
    done

    echo ""
    echo "--- Node Resources ---"
    for node in "${ordered_nodes[@]}"; do
        check_node_resources "$node" 2>/dev/null || true
    done

    echo ""
    echo "--- CommandCenter Services ---"
    check_commandcenter_services

    echo ""
    echo "--- Xanan GPU Status ---"
    check_xanan_gpu

    echo ""
    echo "--- ProxMox Cluster ---"
    check_proxmox_cluster

    echo ""
    echo "============================================"
    printf "  Results: ${GREEN}%d PASS${NC}, ${RED}%d FAIL${NC}, ${YELLOW}%d WARN${NC}\n" "$PASS" "$FAIL" "$WARN"
    echo "============================================"

    if (( FAIL > 0 )); then
        exit 1
    fi
}

main "$@"
