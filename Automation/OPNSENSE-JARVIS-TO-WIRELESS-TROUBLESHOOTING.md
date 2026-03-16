# Troubleshooting: SSH from jarvis@10.20.30.157 to 192.168.1.x Failing

When `ssh augustine@192.168.1.250` from **jarvis@10.20.30.157** (JARVIS-Kali) fails, use this checklist.

## 1. Run diagnostics from JARVIS-Kali (jarvis@10.20.30.157)

Run these on the Kali host and note the results:

```bash
# Can you reach the gateway (OPNSense)?
ping -c 2 10.20.30.1

# Can you reach the wireless host?
ping -c 2 192.168.1.250

# Where does the path stop?
traceroute -n 192.168.1.250

# SSH with verbose (shows timeout vs refused)
ssh -v -o ConnectTimeout=5 augustine@192.168.1.250
```

- **Ping 10.20.30.1 fails:** JARVIS-Kali has no route to the firewall; check Kali’s default gateway.
- **Ping 10.20.30.1 OK, ping 192.168.1.250 fails:** Problem is between OPNSense and 192.168.1.x (firewall rule, routing, or AP).
- **SSH "Connection timed out":** Traffic is likely blocked or not routed (firewall or routing).
- **SSH "Connection refused":** Traffic reaches 192.168.1.250 but nothing listens on port 22 (SSH not running or different port).

## 2. OPNSense: rule must be on the right interface

The allow rule (10.20.30.157 → 192.168.1.0/24) must be evaluated when traffic **enters** the interface that faces 10.20.30.x (usually **LAN**).

- In **Firewall > Rules**, open the rule “Allow JARVIS-Kali to wireless segment”.
- **Interface** must be the one that has 10.20.30.x (e.g. **LAN**), not “Floating” or “Any”.
- If it was wrong, set it to **LAN**, save, then **Firewall > Rules > Apply**.

**Fix via API (from a host that can reach 10.20.30.1):**

```bash
source jarvis-credentials/credentials.env
RULE_UUID="0fb76920-aff2-4515-81bb-deb361f0d79c"   # or get from Firewall > Rules
curl -s -k -X POST -u "${OPNSENSE_API_KEY}:${OPNSENSE_API_SECRET}" \
  -H "Content-Type: application/json" \
  -d '{"rule":{"interface":"lan"}}' \
  "https://10.20.30.1/api/firewall/filter/setRule/${RULE_UUID}"
curl -s -k -X POST -u "${OPNSENSE_API_KEY}:${OPNSENSE_API_SECRET}" \
  "https://10.20.30.1/api/firewall/filter/apply"
```

## 3. OPNSense: routing to 192.168.1.0/24

OPNSense must have a route to 192.168.1.0/24.

- **System > Routes > Configuration** (or **Interfaces**): confirm an interface has an address in 192.168.1.x, or a static route **192.168.1.0/24** via the next hop toward the wireless AP (e.g. 10.20.30.2 if the AP is at 10.20.30.2).
- If 192.168.1.x is on a different interface (e.g. OPT1), the allow rule may need to be on that interface instead of LAN; match the interface where traffic **from** 10.20.30.157 **enters** OPNSense.

## 4. Spectrum wireless AP (192.168.1.1)

If the AP is a router with its own firewall:

- Allow **inbound** from **10.20.30.0/24** (or 10.20.30.157) to **192.168.1.0/24** (or 192.168.1.250).
- No need to open the AP to the public internet; only internal 10.20.30.x → 192.168.1.x.

## 5. RoguePurple (192.168.1.250): SSH and local firewall

- **SSH server:** `sudo systemctl status ssh` (or `sshd`); ensure it’s running and listening on 0.0.0.0:22 or 192.168.1.250:22.
- **Local firewall:** If `ufw` or `firewall-cmd` is enabled, allow port 22 from 10.20.30.0/24 (or 10.20.30.157).

## Quick fix that was applied (2026-03-08)

The rule “Allow JARVIS-Kali to wireless segment” was created without an interface, so it appeared under “Any” and might not have been evaluated on the LAN. It was updated via API to use **interface = LAN** and the firewall was reapplied. After that, re-test from JARVIS-Kali:

```bash
ssh -v augustine@192.168.1.250
```

If it still fails, use the diagnostics in section 1 and the routing/interface checks in sections 2–3.
