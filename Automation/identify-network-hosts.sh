#!/usr/bin/env bash
# One-liner to identify network hosts from RoguePurple
# Usage: Run on RoguePurple (Kali Linux Purple)

for ip in 192.168.1.98 192.168.1.157 192.168.1.109 192.168.1.218 192.168.1.142 192.168.1.240 192.168.1.254; do echo "=== $ip ==="; host $ip 2>/dev/null | grep -oP 'pointer \K.*' || getent hosts $ip 2>/dev/null | awk '{print $2}'; ssh -o ConnectTimeout=2 -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null $ip "hostname 2>/dev/null || uname -n" 2>/dev/null | head -1 && echo "  [SSH: Connected]" || echo "  [SSH: No access]"; curl -s --connect-timeout 2 http://$ip 2>/dev/null | grep -iPo '<title>\K[^<]*' | head -1 && echo "  [HTTP: Web interface found]" || true; nmap -Pn -sV -p 22,80,443,3389,5900 --open $ip 2>/dev/null | grep -E "^(22|80|443|3389|5900)/" | awk '{print "  [Port " $1 ": " $3 " " $4 " " $5 "]"}'; done
