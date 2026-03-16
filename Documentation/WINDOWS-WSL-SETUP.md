# JARVIS Framework — Windows WSL2 Setup Guide

**Last updated:** 2026-03-13
**Audience:** Windows users who need full JARVIS shell script support

---

## Why WSL2?

JARVIS has 87 shell scripts (`.sh`) that use Unix commands (`bash`, `source`, `tar`, `grep`, etc.).
These are not compatible with Windows PowerShell or CMD. WSL2 runs a full Linux kernel
inside Windows, enabling all JARVIS shell scripts to work identically to Linux.

**Alternative (limited):** Use the Python wrappers in `Automation/*.py` — these work
natively on Windows without WSL2 but cover only the core scan pipeline, not cluster ops.

---

## Step 1 — Enable WSL2

Open PowerShell as **Administrator**:

```powershell
# Enable WSL and Virtual Machine Platform features
dism.exe /online /enable-feature /featurename:Microsoft-Windows-Subsystem-Linux /all /norestart
dism.exe /online /enable-feature /featurename:VirtualMachinePlatform /all /norestart

# Restart Windows
Restart-Computer
```

After restart, set WSL2 as default:

```powershell
wsl --set-default-version 2
```

---

## Step 2 — Install Ubuntu (or Kali)

**Recommended for JARVIS:** Ubuntu 22.04 LTS

```powershell
# Install Ubuntu 22.04 from Microsoft Store (or via CLI)
wsl --install -d Ubuntu-22.04

# For Kali Linux (recommended for security tooling):
wsl --install -d kali-linux
```

After installation, launch the distro and set up a username/password.

---

## Step 3 — Install Python and Git

Inside WSL2 terminal:

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y python3 python3-pip git curl wget unzip
```

---

## Step 4 — Clone JARVIS

```bash
# Inside WSL2
git clone <jarvis-repo> ~/Cursor_Projects/JARVIS
cd ~/Cursor_Projects/JARVIS
```

**Windows path interop:** Your Windows `C:\` drive is at `/mnt/c/` inside WSL2.
If you want JARVIS at the same location as your Windows projects:

```bash
# Symlink WSL home to Windows user profile (optional)
ln -s /mnt/c/Users/$WINDOWS_USER/Cursor_Projects ~/Cursor_Projects
```

---

## Step 5 — Set Up Credentials

```bash
cd ~/Cursor_Projects/JARVIS
mkdir -p jarvis-credentials
cp /mnt/c/Users/$WINDOWS_USER/path/to/credentials.env jarvis-credentials/credentials.env
source Automation/load-credentials.sh
```

---

## Step 6 — Bootstrap Security Tools

```bash
cd ~/Cursor_Projects/JARVIS
python3 Automation/jarvis-tool-bootstrap.py --regen --quiet

# If tools are missing, auto-install:
python3 Automation/jarvis-tool-bootstrap.py --fix --regen
```

---

## Step 7 — Run a GitHub Security Assessment

```bash
cd ~/Cursor_Projects/JARVIS
source Automation/load-credentials.sh
./Automation/run-assessment-scan.sh owner/repo
```

---

## Step 8 — Configure Cursor to Use WSL2 (Optional)

If you run Cursor IDE on Windows:

1. Install the **WSL** extension for VS Code / Cursor
2. Open Cursor, press `Ctrl+Shift+P` → "WSL: Connect to WSL"
3. Open your JARVIS folder inside WSL: `\\wsl.localhost\Ubuntu-22.04\home\{user}\Cursor_Projects\JARVIS`
4. The integrated terminal will now use bash inside WSL2

---

## Troubleshooting

### `tar: command not found` on Windows (outside WSL2)
The Python bootstrap uses `tar` to extract downloaded binaries.
On Windows 10 before 1803, `tar` may not be present.

Fix:
```powershell
winget install GnuWin32.Tar
# OR: use WSL2 (recommended)
```

### Symlink errors (`OSError: privilege not held`)
JARVIS FFIEC symlinks degrade gracefully on Windows without Developer Mode.
Enable Developer Mode or use WSL2 to avoid this.

Settings → System → For Developers → Developer Mode: On

### `python3` not found on Windows PowerShell
Use `python` (without the `3`) on Windows, or install from the Microsoft Store:
```powershell
winget install Python.Python.3.12
# After install, python3 alias is typically available
```

### Git line ending issues
If shell scripts fail with `^M` (carriage return) errors when run inside WSL2:
```bash
# Inside WSL2
git config --global core.autocrlf input
git config --global core.eol lf
# Re-clone or: dos2unix Automation/*.sh
```

---

## Performance Notes

- WSL2 file system operations are fastest when files are stored **inside** WSL2 (`/home/...`)
  rather than on the Windows filesystem (`/mnt/c/...`).
- For best JARVIS performance on Windows, keep the repo inside WSL2 home directory.
- Cursor IDE with the WSL extension provides near-native Linux development experience.

---

## Related Documentation

- [CROSS-PLATFORM-SETUP.md](./CROSS-PLATFORM-SETUP.md) — Full cross-platform overview
- `.cursor/rules/04-security-scan-pipeline.md` — Platform entry point table
