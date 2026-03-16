# Cross-Platform Installation Guide

This guide provides detailed instructions for installing JARVIS MCP servers on Windows, Linux, and macOS.

---

## Quick Start (All Platforms)

```bash
node install.js
```

The Node.js installation script automatically detects your platform and handles path conversions.

---

## Platform-Specific Instructions

### Windows

1. **Open Command Prompt or PowerShell**
2. **Navigate to package directory:**
   ```cmd
   cd C:\path\to\mcp-servers-package
   ```
3. **Run installation:**
   ```cmd
   node install.js
   ```
   Or double-click `install.bat`

4. **Set Environment Variables (if needed):**
   ```cmd
   set JARVIS_ROOT=C:\Users\YourName\JARVIS
   ```

5. **Configuration Location:**
   `%USERPROFILE%\.cursor\mcp.json`

### Linux

1. **Open Terminal**
2. **Navigate to package directory:**
   ```bash
   cd /path/to/mcp-servers-package
   ```
3. **Make scripts executable (if needed):**
   ```bash
   chmod +x install.sh install.js
   ```
4. **Run installation:**
   ```bash
   ./install.sh
   ```
   Or: `node install.js`

5. **Set Environment Variables (if needed):**
   ```bash
   export JARVIS_ROOT=/home/username/JARVIS
   ```

6. **Configuration Location:**
   `~/.cursor/mcp.json`

### macOS

1. **Open Terminal**
2. **Navigate to package directory:**
   ```bash
   cd /path/to/mcp-servers-package
   ```
3. **Make scripts executable (if needed):**
   ```bash
   chmod +x install.sh install.js
   ```
4. **Run installation:**
   ```bash
   ./install.sh
   ```
   Or: `node install.js`

5. **Set Environment Variables (if needed):**
   ```bash
   export JARVIS_ROOT=/Users/username/JARVIS
   ```

6. **Configuration Location:**
   `~/.cursor/mcp.json`

---

## Path Handling

### Automatic Path Conversion

The installation script automatically:
- Converts forward slashes to backslashes on Windows
- Preserves forward slashes on Linux/macOS
- Handles environment variable substitution
- Resolves relative paths

### Manual Path Configuration

If you need to manually configure paths:

**Windows Example:**
```json
{
  "mcpServers": {
    "jarvis": {
      "command": "npx",
      "args": ["-y", "tsx", "C:/Users/YourName/JARVIS/jarvis-mcp-server/index.ts"],
      "env": {
        "JARVIS_ROOT": "C:/Users/YourName/JARVIS"
      }
    }
  }
}
```

**Linux/macOS Example:**
```json
{
  "mcpServers": {
    "jarvis": {
      "command": "npx",
      "args": ["-y", "tsx", "/home/username/JARVIS/jarvis-mcp-server/index.ts"],
      "env": {
        "JARVIS_ROOT": "/home/username/JARVIS"
      }
    }
  }
}
```

**Note:** Use forward slashes (`/`) in JSON configs - Node.js handles platform conversion.

---

## Environment Variables

### Setting Environment Variables

**Windows (Command Prompt):**
```cmd
set JARVIS_ROOT=C:\Users\YourName\JARVIS
```

**Windows (PowerShell):**
```powershell
$env:JARVIS_ROOT = "C:\Users\YourName\JARVIS"
```

**Linux/macOS (Temporary):**
```bash
export JARVIS_ROOT=/path/to/JARVIS
```

**Linux/macOS (Permanent - add to ~/.bashrc or ~/.zshrc):**
```bash
echo 'export JARVIS_ROOT=/path/to/JARVIS' >> ~/.bashrc
source ~/.bashrc
```

---

## Verification Steps

### 1. Check Installation

After running `install.js`, verify:

- ✅ Configuration file created/updated
- ✅ Server dependencies installed
- ✅ No error messages

### 2. Check Cursor Configuration

**Windows:**
```cmd
type %USERPROFILE%\.cursor\mcp.json
```

**Linux/macOS:**
```bash
cat ~/.cursor/mcp.json
```

### 3. Restart Cursor

1. Close Cursor completely
2. Reopen Cursor
3. Go to Settings > Tools & MCP
4. Verify servers appear in "Installed MCP Servers"

### 4. Test Servers

In Cursor chat:
```
Use jarvis_get_current_time
```

Should return current date/time.

---

## Troubleshooting

### "node: command not found"

**Solution:** Install Node.js 18+ from [nodejs.org](https://nodejs.org/)

### "npm: command not found"

**Solution:** Node.js includes npm. Reinstall Node.js if npm is missing.

### Paths Not Working

**Solution:**
1. Check paths in `~/.cursor/mcp.json` (or Windows equivalent)
2. Use absolute paths
3. Use forward slashes in JSON (works on all platforms)
4. Verify paths exist on your system

### Servers Not Appearing in Cursor

**Solution:**
1. Verify JSON syntax is valid
2. Check Cursor console for errors (Help > Toggle Developer Tools)
3. Ensure all dependencies installed (`npm install` in server directories)
4. Restart Cursor completely

### Python Server Issues (Cursor_MCP)

**Solution:**
1. Verify Python is installed: `python --version` or `python3 --version`
2. Update Python path in config
3. Set PYTHON_PATH environment variable
4. Verify Python project path is correct

---

## GitHub Enterprise Deployment

When deploying to GitHub Enterprise:

1. **Package is platform-agnostic** - works on all systems
2. **Users run `node install.js`** - automatically detects platform
3. **Paths are resolved at installation time** - no hardcoded paths
4. **Environment variables** - users set JARVIS_ROOT for their system

### Recommended Repository Structure

```
mcp-servers-package/
├── README.md
├── CROSS-PLATFORM-GUIDE.md (this file)
├── install.js (cross-platform installer)
├── install.sh (Linux/Mac wrapper)
├── install.bat (Windows wrapper)
├── configs/
│   └── *.json (server configurations)
└── servers/
    └── */ (server source code)
```

---

**For Support:** See README.md or open an issue in the repository.
