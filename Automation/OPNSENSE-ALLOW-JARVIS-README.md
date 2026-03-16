# OPNSense: Allow JARVIS-Kali (10.20.30.157) to Wireless Segment

One-time setup so **jarvis@10.20.30.157** can initiate connections **to** your machine on the wireless segment (192.168.1.x) behind the Spectrum AP.

## Topology

- **WAN:** 98.150.223.27 (DSL modem)
- **OPNSense:** 10.20.30.1
- **Wireless AP:** 192.168.1.1 → you (192.168.1.x)
- **JARVIS-Kali:** 10.20.30.157

The script adds an **allow** rule on OPNSense: source `10.20.30.157` → destination `192.168.1.0/24`, then applies the firewall.

## 1. Create an API key on OPNSense (one-time)

You need an API key so the script can add the rule. With root/admin access:

1. Log in to OPNSense: `https://10.20.30.1`
2. Go to **System > Access > API**
3. Enable the API if it is not already enabled
4. **Add** a new API key:
   - **Effective Privileges:** include **Firewall** (read + write) or **Full Admin**
   - Save and **download** the key file (e.g. `apikey.txt`)
5. From `apikey.txt` you get two values:
   - **key** (long string)
   - **secret** (long string)

## 2. Add credentials to JARVIS credentials.env

Under the JARVIS framework, the script uses **`jarvis-credentials/credentials.env`** as the single source of truth (do not commit this file).

Add to `jarvis-credentials/credentials.env`:

```bash
OPNSENSE_HOST="10.20.30.1"
OPNSENSE_API_KEY="<paste key from apikey.txt>"
OPNSENSE_API_SECRET="<paste secret from apikey.txt>"
```

The script loads this file automatically. No need to `source` it first unless you prefer:

```bash
source Automation/load-credentials.sh
./Automation/opnsense-allow-jarvis-to-wireless.sh
```

## 3. Run the script

From the JARVIS repo root:

```bash
./Automation/opnsense-allow-jarvis-to-wireless.sh
```

Optional arguments:

- `--host 10.20.30.1`   – OPNSense address (default: 10.20.30.1)
- `--source 10.20.30.157` – Source host/network (default: 10.20.30.157)
- `--dest 192.168.1.0/24` – Destination network (default: 192.168.1.0/24)
- `--insecure` – Skip TLS verification (default)
- `--secure` – Require TLS verification

Example:

```bash
./Automation/opnsense-allow-jarvis-to-wireless.sh --source 10.20.30.157 --dest 192.168.1.0/24
```

## 4. Verify

From JARVIS-Kali:

```bash
ssh <your-user>@<your-192.168.1.x>
```

If it still fails, check:

- **OPNSense:** Firewall > Rules – confirm the new rule exists and is applied.
- **Routing:** OPNSense must have a route to 192.168.1.0/24 (e.g. via the interface toward the AP).
- **Spectrum AP:** If it has its own firewall, allow inbound from 10.20.30.0/24 to your 192.168.1.x.

## Removing the rule

In OPNSense: **Firewall > Rules**, find the rule with description *"Allow JARVIS-Kali to wireless segment"* and delete it, then click **Apply**.

## References

- [OPNSense API – Firewall](https://docs.opnsense.org/development/api/core/firewall.html)
- Script: `Automation/opnsense-allow-jarvis-to-wireless.sh`
