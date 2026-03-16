# Kali Linux VM Clipboard (SPICE) Setup

**Scope:** Copy/paste is between **JARVIS-Kali** (the Kali VM guest) and **CommandCenter** (the client). CommandCenter is where you run the SPICE client and where the shared clipboard lives with the guest. Proxmox hosts the VM; the `.vv` file is typically downloaded on CommandCenter (or another machine) and opened there with a SPICE client.

## Reassessment: What’s Missing (as of 2026-02-08)

If SPICE and copy-paste still don’t work after following this doc, check the following.

### 1. Guest (Kali VM) – agent and units

| Check | What to verify |
|-------|----------------|
| **Packages** | `spice-vdagent` and `spice-vdagentd` installed. Run: `apt list --installed 2>/dev/null | grep spice-vdagent` |
| **System socket** | After graphical login, socket exists: `ls -la /run/spice-vdagentd/spice-vdagent-sock` (if missing, `spice-vdagentd` may not be running or not started early enough) |
| **User agent** | User service running: `systemctl --user status spice-vdagent.service` → should be `active (running)` |
| **Delayed start** | If the agent fails to start at login (race with socket), the **delayed timer** must be installed so it starts ~8 s after session start. Unit files are in the repo; use the install script so you don’t rely on manually created files. |
| **Repeatable setup** | Unit files and an install script are in the repo: run `Automation/install-kali-vm-spice-clipboard.sh` **on the Kali guest** (as the desktop user) to install and enable the delayed timer and override. |

### 2. Host (Proxmox) – SPICE and clipboard

| Check | What to verify |
|-------|----------------|
| **Display** | VM must use **SPICE** for the primary display (not VNC-only). In Proxmox: VM → Hardware → Display(s) → ensure type is SPICE or compatible. |
| **SPICE agent channel** | VM must have the **QEMU guest agent / SPICE agent** channel. In Proxmox: VM → Hardware → Add → “QEMU Guest Agent” or ensure the VM config includes a `virtio-serial`/`spicevmc` channel for the agent. Some setups use “Add” → “SPICE” or rely on the default SPICE display; if clipboard still doesn’t work, confirm the channel is present (e.g. `qm config <vmid>` and look for `vga: virtio` or SPICE and `virtio-serial`/spicevmc). |
| **Console choice** | In the Proxmox UI, open **Console** and choose **SPICE** (not noVNC). The browser will typically offer to download a `.vv` file. |

### 3. Client (CommandCenter – where you see the desktop)

| Check | What to verify |
|-------|----------------|
| **Real SPICE client** | Clipboard works only when using a **SPICE client** (e.g. `remote-viewer` / `virt-viewer`) opening the downloaded `.vv` file. The **in-browser noVNC console does not support SPICE clipboard**; copy-paste there will not work. |
| **Same machine** | The SPICE client must run on **CommandCenter** (the machine that shares the clipboard with JARVIS-Kali). Use that desktop session to open the `.vv` file. |

**Checking CommandCenter via SSH:** You can use the existing SSH key to CommandCenter to ascertain its configuration without being at the physical console. From JARVIS-Kali (or any host with the key), SSH to CommandCenter and verify:

- **SPICE client installed:** `which remote-viewer` or `apt list --installed 2>/dev/null | grep -E 'virt-viewer|spice-client'`
- **Display/session:** If you need to run `remote-viewer` from an SSH session, the `.vv` file must be opened in a graphical session (e.g. export `DISPLAY=:0` and run as the desktop user, or run the client on CommandCenter’s local desktop). Clipboard sync is between the SPICE client window and the guest, so the client must run in the same desktop session where you want copy-paste.
- **Proxmox web UI:** If you use CommandCenter’s browser to open the Proxmox UI and download the `.vv` file, run `remote-viewer /path/to/file.vv` on CommandCenter (same machine) so the SPICE connection and clipboard are local to that desktop.

### 4. Quick checklist

- [ ] Kali: `spice-vdagent` and `spice-vdagentd` installed; socket exists after login.
- [ ] Kali: `spice-vdagent` user service running (`systemctl --user status spice-vdagent.service`); if not, run `Automation/install-kali-vm-spice-clipboard.sh` on the guest and reboot or log out/in.
- [ ] Proxmox: VM uses SPICE display and has SPICE agent channel; Console → SPICE chosen.
- [ ] Client (CommandCenter): Using `remote-viewer <file.vv>` (or another SPICE client) on CommandCenter, not the browser noVNC console. Use SSH to CommandCenter to verify `virt-viewer` is installed and configuration if needed.

---

## Problem
Copy/cut/paste between host and guest was not working. The **SPICE guest agent** user service (`spice-vdagent`) was **inactive** because at graphical login the socket `/run/spice-vdagentd/spice-vdagent-sock` did not exist yet (race with `spice-vdagentd`), so the service’s `ConditionPathExists` failed and it never started.

## Fix Applied (2026-02-08)

1. **Immediate fix**
   Started the SPICE vdagent user service:
   ```bash
   systemctl --user start spice-vdagent.service
   ```

2. **Automatic start on future logins**
   A user timer starts the agent 8 seconds after session start (after the socket exists). **Version-controlled unit files and an install script are in the repo:**
   - `Automation/kali-vm-spice/spice-vdagent-delayed.timer`
   - `Automation/kali-vm-spice/spice-vdagent-delayed.service`
   - `Automation/kali-vm-spice/spice-vdagent.service.d/override.conf`
   - **Install on the Kali guest (as your desktop user):**
     `./Automation/install-kali-vm-spice-clipboard.sh`
     This copies the units to `~/.config/systemd/user/`, enables the timer, and starts the agent.

3. **Service override**
   The override file sets `StandardError=null` under `[Service]` so logs are not duplicated (installed by the script above).

## If Clipboard Stops Working Again

- Restart the agent **as your user** (do **not** use `sudo` — user services run in your session):
  ```bash
  systemctl --user restart spice-vdagent.service
  ```
- If you see "unit file, source configuration file or drop-ins changed on disk", reload then restart:
  ```bash
  systemctl --user daemon-reload
  systemctl --user restart spice-vdagent.service
  ```
- Confirm it’s running:
  ```bash
  systemctl --user status spice-vdagent.service
  ```
- On the **host** (Proxmox/SPICE client), ensure clipboard sharing is enabled for the VM/SPICE session.

## Proxmox Console: “Save file” and clipboard

When you click **Console** in the Proxmox GUI and choose SPICE, the browser often **downloads a `.vv` file** instead of opening the session. That’s normal.

- **Clipboard only works over a real SPICE connection.** The in-browser console (noVNC) is **not** SPICE, so guest clipboard sync won’t work there.
- **Do this for SPICE + clipboard:**
  1. In Proxmox: **Console** → choose **SPICE** (or default that offers SPICE).
  2. When the browser asks to save a file, save the **`.vv`** file (e.g. to Downloads).
  3. On **CommandCenter** (the client that shares the clipboard with JARVIS-Kali), open that `.vv` file with a **SPICE client**:
     - **Linux:** `remote-viewer` (package `virt-viewer`) or `spice-client-gtk`
       ```bash
       remote-viewer /path/to/downloaded.vv
       ```
     - **Windows:** install [Virt Viewer](https://virt-manager.org/download/) and open the `.vv` file.
  4. Use that SPICE window as the VM console. With `spice-vdagent` running in the guest, copy/paste should work between host and guest in that window.

- **Optional:** Reboot the VM so the delayed timer starts `spice-vdagent` cleanly after login; then connect with the SPICE client as above.

## Environment
- **Guest**: JARVIS-Kali (Kali GNU/Linux Rolling), X11 (`XDG_SESSION_TYPE=x11`).
- **Client**: CommandCenter (where the SPICE client runs and clipboard is shared with the guest). You can SSH to CommandCenter (using the existing SSH key) to check that `virt-viewer` is installed and to inspect its configuration.
- **VM**: QEMU/KVM with SPICE; `spice-vdagent` and `spice-vdagentd` installed.
- **Clipboard**: CommandCenter ↔ JARVIS-Kali via SPICE vdagent; `xclip` is available on the guest for CLI.
