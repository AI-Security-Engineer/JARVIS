# JARVIS Cursor Instance - USB Transfer Instructions

**Created:** December 05, 2025
**Package:** `jarvis-cursor-complete-package.tar.gz`
**Size:** 403KB

---

## ✅ Package Ready for USB Transfer

Your complete JARVIS Cursor instance has been packaged and is ready for transfer.

---

## 📦 Package Location

```
/home/augustine/Cursor_Projects/JARVIS/jarvis-cursor-complete-package.tar.gz
```

---

## 🔌 Transfer to USB

### Step 1: Insert USB Drive

Insert your USB drive and identify the mount point:

```bash
lsblk
# Look for your USB device (usually /dev/sdb1 or similar)
```

### Step 2: Mount USB (if not auto-mounted)

```bash
# Create mount point if needed
sudo mkdir -p /mnt/usb

# Mount the USB drive (replace sdb1 with your device)
sudo mount /dev/sdb1 /mnt/usb
```

### Step 3: Copy Package to USB

```bash
cp /home/augustine/Cursor_Projects/JARVIS/jarvis-cursor-complete-package.tar.gz /mnt/usb/
```

### Step 4: Safely Eject USB

```bash
sync
sudo umount /mnt/usb
```

---

## 📥 Installation on Target Lab Machine

### Step 1: Copy from USB

```bash
# Mount USB on target machine
sudo mount /dev/sdb1 /mnt/usb

# Copy to home directory
cp /mnt/usb/jarvis-cursor-complete-package.tar.gz ~/
```

### Step 2: Extract Package

```bash
cd ~
tar -xzf jarvis-cursor-complete-package.tar.gz
cd jarvis-cursor-complete-package
```

### Step 3: Run Installer

```bash
chmod +x install.sh
./install.sh
```

### Step 4: Configure Credentials

After installation, edit the environment file:

```bash
cd ~/Cursor_Projects/JARVIS
cp .env.template .env
nano .env
```

Fill in your credentials:
- `SLACK_BOT_TOKEN` - Your Slack bot token
- `SLACK_USER_TOKEN` - Your Slack user token
- `ATLASSIAN_HOST` - Your Atlassian domain
- `ATLASSIAN_EMAIL` - Your Atlassian email
- `ATLASSIAN_API_TOKEN` - Your Atlassian API token

### Step 5: Configure Cursor MCP

Copy the MCP configuration template:

```bash
cp ~/Cursor_Projects/JARVIS/cursor-config/mcp.json.template ~/.cursor/mcp.json
```

Edit and replace all `${VARIABLE}` placeholders with actual paths:

```bash
nano ~/.cursor/mcp.json
```

**Required replacements:**

| Variable | Replace With |
|----------|-------------|
| `${JARVIS_ROOT}` | `/home/YOUR_USERNAME/Cursor_Projects/JARVIS` |
| `${PYTHON_VENV}` | `/home/YOUR_USERNAME/Cursor_Projects/JARVIS/mcp-servers/cursor-mcp-server-python/venv` |
| `${CURSOR_MCP_PYTHON_PATH}` | `/home/YOUR_USERNAME/Cursor_Projects/JARVIS/mcp-servers/cursor-mcp-server-python` |

### Step 6: Restart Cursor

Close and reopen Cursor IDE to load the MCP servers.

---

## 📋 Package Contents Summary

| Component | Description |
|-----------|-------------|
| **jarvis-mcp-server** | Main JARVIS orchestration (TypeScript) |
| **slack-mcp-server** | Slack workspace integration |
| **atlassian-mcp-server** | Jira & Confluence integration |
| **cursor-docs-mcp-server** | Cursor documentation access |
| **cursor-mcp-server-python** | Cursor settings management (Python) |
| **.cursorrules** | JARVIS agent identity & rules |
| **mcp.json.template** | MCP configuration template |
| **Automation scripts** | Time awareness, conversion utilities |
| **Integration frameworks** | MCP orchestration, sync engine |
| **Shared outputs** | Key JARVIS documentation |

---

## 🔐 Security Notes

- **No credentials included** - All API tokens removed
- **Template-based config** - Fill in your own credentials
- **Environment variables** - Secure credential storage

---

## ⚠️ Prerequisites on Target Machine

Ensure these are installed:
- **Node.js 18+** (`node --version`)
- **npm** (`npm --version`)
- **Python 3.10+** (`python3 --version`)
- **Cursor IDE**

---

**Prepared by:** JARVIS v5.0
**Date:** December 05, 2025
