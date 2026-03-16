#!/usr/bin/env node
/**
 * JARVIS MCP Server Packaging Tool
 * Packages all MCP servers for migration between systems
 *
 * Usage:
 *   tsx package-mcp-servers.ts [output-dir]
 *
 * Creates a portable package with:
 * - All MCP server configurations
 * - Server source code
 * - Dependencies list
 * - Installation instructions
 * - Cross-platform installation script
 */

import * as fs from "fs/promises";
import * as path from "path";
import { exec } from "child_process";
import { promisify } from "util";
import { getCursorMCPConfigPath, JARVIS_ROOT } from "./utils.js";

const execAsync = promisify(exec);

interface MCPServerPackage {
  name: string;
  config: any;
  sourcePath?: string;
  dependencies?: string[];
  description?: string;
}

async function main() {
  const outputDir = process.argv[2] || path.join(JARVIS_ROOT, "mcp-servers-package");

  console.log("📦 JARVIS MCP Server Packaging Tool");
  console.log("=====================================\n");

  // Read Cursor MCP config
  console.log("📖 Reading Cursor MCP configuration...");
  const configPath = getCursorMCPConfigPath();
  let mcpConfig: any;

  try {
    const content = await fs.readFile(configPath, "utf-8");
    mcpConfig = JSON.parse(content);
    console.log(`✅ Found ${Object.keys(mcpConfig.mcpServers || {}).length} MCP servers\n`);
  } catch (error) {
    console.error(`❌ Failed to read MCP config: ${error}`);
    process.exit(1);
  }

  // Create output directory
  console.log(`📁 Creating package directory: ${outputDir}`);
  await fs.mkdir(outputDir, { recursive: true });
  await fs.mkdir(path.join(outputDir, "servers"), { recursive: true });
  await fs.mkdir(path.join(outputDir, "configs"), { recursive: true });

  // Package each server
  const servers: MCPServerPackage[] = [];
  const mcpServers = mcpConfig.mcpServers || {};

  // Also check for local MCP servers in JARVIS workspace
  const localServers = [
    { name: "jarvis", path: path.join(JARVIS_ROOT, "jarvis-mcp-server") },
    { name: "cursor-docs", path: path.join(JARVIS_ROOT, "cursor-docs-mcp-server") },
  ];

  // Add local servers that exist but might not be in config
  for (const localServer of localServers) {
    try {
      const serverExists = await fs.access(path.join(localServer.path, "package.json")).then(() => true).catch(() => false);
      if (serverExists && !mcpServers[localServer.name]) {
        console.log(`\n📦 Adding local server: ${localServer.name}`);
        const pkgPath = path.join(localServer.path, "package.json");
        const pkgContent = await fs.readFile(pkgPath, "utf-8");
        const pkg = JSON.parse(pkgContent);

        // Create cross-platform config for local server
        const defaultConfig = {
          command: "npx",
          args: ["-y", "tsx", path.posix.join("${JARVIS_ROOT}", path.relative(JARVIS_ROOT, path.join(localServer.path, "index.ts")).replace(/\\/g, "/"))],
          description: pkg.description || `${localServer.name} MCP Server`,
          env: localServer.name === "jarvis" ? { JARVIS_ROOT: "${JARVIS_ROOT}" } : {},
        };

        servers.push({
          name: localServer.name,
          config: defaultConfig,
          sourcePath: path.relative(JARVIS_ROOT, localServer.path),
          dependencies: Object.keys(pkg.dependencies || {}),
        });

        // Copy server directory
        const serverOutputDir = path.join(outputDir, "servers", localServer.name);
        console.log(`   📂 Copying to: ${path.relative(outputDir, serverOutputDir)}`);
        await copyDirectory(localServer.path, serverOutputDir);

        // Save config with placeholder
        const configFile = path.join(outputDir, "configs", `${localServer.name}.json`);
        await fs.writeFile(configFile, JSON.stringify(defaultConfig, null, 2), "utf-8");
      }
    } catch (error) {
      // Server doesn't exist or can't be accessed, skip
    }
  }

  for (const [serverName, serverConfig] of Object.entries(mcpServers)) {
    console.log(`\n📦 Packaging: ${serverName}`);
    const config = serverConfig as any;

    // Extract source path from args
    let sourcePath: string | undefined;
    if (config.args && Array.isArray(config.args)) {
      // Find .ts or .js file in args
      for (const arg of config.args) {
        if (typeof arg === "string" && (arg.endsWith(".ts") || arg.endsWith(".js"))) {
          sourcePath = path.isAbsolute(arg) ? arg : path.resolve(arg);
          break;
        }
      }
    }

    // Copy server source if it exists and is in JARVIS
    if (sourcePath && sourcePath.includes(JARVIS_ROOT)) {
      const relativePath = path.relative(JARVIS_ROOT, sourcePath);
      const serverDir = path.dirname(sourcePath);
      const serverOutputDir = path.join(outputDir, "servers", serverName);

      console.log(`   📂 Source: ${relativePath}`);
      console.log(`   📂 Copying to: ${path.relative(outputDir, serverOutputDir)}`);

      // Copy entire server directory
      await copyDirectory(serverDir, serverOutputDir);

      // Read package.json if exists
      let dependencies: string[] = [];
      try {
        const pkgPath = path.join(serverDir, "package.json");
        const pkgContent = await fs.readFile(pkgPath, "utf-8");
        const pkg = JSON.parse(pkgContent);
        dependencies = Object.keys(pkg.dependencies || {});
        console.log(`   📦 Dependencies: ${dependencies.length} packages`);
      } catch (error) {
        // No package.json
      }

      // Create cross-platform config
      const crossPlatformConfig = {
        ...config,
        args: config.args?.map((arg: string) => {
          if (typeof arg === "string" && arg.includes(JARVIS_ROOT)) {
            // Replace with placeholder
            return path.posix.join("${JARVIS_ROOT}", path.relative(JARVIS_ROOT, arg).replace(/\\/g, "/"));
          }
          return arg;
        }),
        env: config.env ? Object.fromEntries(
          Object.entries(config.env).map(([key, value]) => {
            if (typeof value === "string" && value.includes(JARVIS_ROOT)) {
              return [key, "${JARVIS_ROOT}"];
            }
            return [key, value];
          })
        ) : config.env,
      };

      servers.push({
        name: serverName,
        config: crossPlatformConfig,
        sourcePath: relativePath,
        dependencies,
        description: config.description,
      });
    } else {
      // External server or Python server - sanitize paths
      let sanitizedConfig = { ...config };

      // For Python servers, replace absolute paths with placeholders
      if (config.command && typeof config.command === "string" && config.command.includes("/home/")) {
        sanitizedConfig = {
          ...config,
          command: "${PYTHON_PATH}", // Placeholder for Python path
          env: config.env ? Object.fromEntries(
            Object.entries(config.env).map(([key, value]) => {
              if (typeof value === "string" && value.includes("/home/")) {
                return [key, "${PYTHON_PROJECT_PATH}"];
              }
              return [key, value];
            })
          ) : config.env,
        };
      }

      servers.push({
        name: serverName,
        config: sanitizedConfig,
        description: config.description,
      });
      console.log(`   ℹ️  External server (config only)`);
    }

    // Save individual config
    const configFile = path.join(outputDir, "configs", `${serverName}.json`);
    await fs.writeFile(configFile, JSON.stringify(servers.find(s => s.name === serverName)?.config || config, null, 2), "utf-8");
  }

  // Create package manifest
  const manifest = {
    version: "1.0.0",
    created: new Date().toISOString(),
    sourceSystem: {
      platform: process.platform,
      nodeVersion: process.version,
      cursorConfigPath: configPath,
    },
    servers,
    jarvisRoot: "${JARVIS_ROOT}", // Placeholder
  };

  const manifestPath = path.join(outputDir, "package-manifest.json");
  await fs.writeFile(manifestPath, JSON.stringify(manifest, null, 2), "utf-8");
  console.log(`\n✅ Created manifest: ${path.relative(outputDir, manifestPath)}`);

  // Create cross-platform installation script
  await createCrossPlatformInstallScript(outputDir, manifest);

  // Create README
  await createReadme(outputDir, manifest);

  // Create cross-platform guide
  await createCrossPlatformGuide(outputDir);

  console.log(`\n✅ Package created successfully!`);
  console.log(`📦 Location: ${outputDir}`);
  console.log(`\n📋 Next steps:`);
  console.log(`   1. Transfer the package directory to your target system`);
  console.log(`   2. Run: node install.js (works on Windows, Linux, and Mac)`);
  console.log(`   3. Restart Cursor`);
}

async function copyDirectory(src: string, dest: string): Promise<void> {
  await fs.mkdir(dest, { recursive: true });

  const entries = await fs.readdir(src, { withFileTypes: true });

  for (const entry of entries) {
    const srcPath = path.join(src, entry.name);
    const destPath = path.join(dest, entry.name);

    // Skip node_modules, .git, etc.
    if (entry.name === "node_modules" || entry.name === ".git" || entry.name === "dist") {
      continue;
    }

    if (entry.isDirectory()) {
      await copyDirectory(srcPath, destPath);
    } else {
      await fs.copyFile(srcPath, destPath);
    }
  }
}

async function createCrossPlatformInstallScript(outputDir: string, manifest: any): Promise<void> {
  // Cross-platform Node.js installation script
  const installJs = `#!/usr/bin/env node
/**
 * JARVIS MCP Servers Cross-Platform Installation Script
 * Works on Windows, Linux, and macOS
 * Generated: ${new Date().toISOString()}
 */

const fs = require('fs');
const path = require('path');
const { execSync } = require('child_process');

const platform = process.platform;
const isWindows = platform === 'win32';
const homeDir = process.env.HOME || process.env.USERPROFILE || process.env.HOMEPATH || '~';

// Get JARVIS root from environment or prompt
let jarvisRoot = process.env.JARVIS_ROOT;
if (!jarvisRoot) {
  // Try to detect from current directory
  const currentDir = process.cwd();
  if (currentDir.includes('JARVIS') || currentDir.includes('jarvis')) {
    jarvisRoot = currentDir;
  } else {
    // Default to parent of package directory
    jarvisRoot = path.resolve(__dirname, '..');
  }
}

const cursorConfigDir = path.join(homeDir, '.cursor');
const cursorMcpConfig = path.join(cursorConfigDir, 'mcp.json');

console.log('🚀 Installing JARVIS MCP Servers...');
console.log('====================================');
console.log('');
console.log(\`Platform: \${platform}\`);
console.log(\`JARVIS Root: \${jarvisRoot}\`);
console.log(\`Cursor Config: \${cursorMcpConfig}\`);
console.log('');

// Create Cursor config directory
if (!fs.existsSync(cursorConfigDir)) {
  fs.mkdirSync(cursorConfigDir, { recursive: true });
  console.log(\`✅ Created Cursor config directory: \${cursorConfigDir}\`);
}

// Backup existing config
let existingConfig = { mcpServers: {} };
if (fs.existsSync(cursorMcpConfig)) {
  console.log('📖 Reading existing Cursor MCP configuration...');
  try {
    existingConfig = JSON.parse(fs.readFileSync(cursorMcpConfig, 'utf-8'));
    const backupPath = \`\${cursorMcpConfig}.backup.\${Date.now()}\`;
    fs.copyFileSync(cursorMcpConfig, backupPath);
    console.log(\`✅ Backup created: \${backupPath}\`);
  } catch (error) {
    console.warn(\`⚠️  Could not read existing config: \${error.message}\`);
  }
} else {
  console.log('📝 Creating new Cursor MCP configuration...');
}

// Install each server
const packageDir = __dirname;
const serversDir = path.join(packageDir, 'servers');
const configsDir = path.join(packageDir, 'configs');

if (!fs.existsSync(serversDir)) {
  console.error('❌ Servers directory not found!');
  process.exit(1);
}

const serverDirs = fs.readdirSync(serversDir).filter(item => {
  const itemPath = path.join(serversDir, item);
  return fs.statSync(itemPath).isDirectory();
});

console.log(\`\\n📦 Found \${serverDirs.length} local server(s) to install\\n\`);

for (const serverName of serverDirs) {
  console.log(\`\\n📦 Installing: \${serverName}\`);
  const serverDir = path.join(serversDir, serverName);
  const packageJsonPath = path.join(serverDir, 'package.json');

  if (fs.existsSync(packageJsonPath)) {
    console.log('   📥 Installing dependencies...');
    try {
      execSync('npm install', {
        cwd: serverDir,
        stdio: 'inherit',
        shell: isWindows
      });
      console.log(\`   ✅ Dependencies installed for \${serverName}\`);
    } catch (error) {
      console.error(\`   ❌ Failed to install dependencies: \${error.message}\`);
    }
  }
}

// Merge configurations
console.log('\\n📝 Updating Cursor MCP configuration...');

const configFiles = fs.readdirSync(configsDir).filter(file => file.endsWith('.json'));

for (const configFile of configFiles) {
  const serverName = path.basename(configFile, '.json');
  const configPath = path.join(configsDir, configFile);
  let serverConfig = JSON.parse(fs.readFileSync(configPath, 'utf-8'));

  // Replace placeholders
  const configStr = JSON.stringify(serverConfig);
  const resolvedConfigStr = configStr
    .replace(/\\$\\{JARVIS_ROOT\\}/g, jarvisRoot.replace(/\\\\/g, '/'))
    .replace(/\\$\\{PYTHON_PATH\\}/g, process.env.PYTHON_PATH || 'python')
    .replace(/\\$\\{PYTHON_PROJECT_PATH\\}/g, process.env.PYTHON_PROJECT_PATH || '');

  const resolvedConfig = JSON.parse(resolvedConfigStr);

  // Convert paths to platform-specific format
  if (resolvedConfig.args) {
    resolvedConfig.args = resolvedConfig.args.map((arg) => {
      if (typeof arg === 'string' && arg.includes(jarvisRoot)) {
        return isWindows ? arg.replace(/\\//g, '\\\\') : arg;
      }
      return arg;
    });
  }

  existingConfig.mcpServers[serverName] = resolvedConfig;
  console.log(\`   ✅ Added configuration for \${serverName}\`);
}

// Write updated config
fs.writeFileSync(cursorMcpConfig, JSON.stringify(existingConfig, null, 2), 'utf-8');
console.log(\`\\n✅ Configuration written to: \${cursorMcpConfig}\`);

console.log('\\n✅ Installation complete!');
console.log('\\n📋 Next steps:');
console.log('   1. Review the configuration file (paths may need adjustment)');
console.log(\`   2. Edit \${cursorMcpConfig} if needed\`);
console.log('   3. Set environment variables if needed:');
console.log('      - JARVIS_ROOT: Path to your JARVIS workspace');
console.log('      - PYTHON_PATH: Path to Python executable (for Python servers)');
console.log('      - PYTHON_PROJECT_PATH: Path to Python project (for Python servers)');
console.log('   4. Restart Cursor');
console.log('');
`;

  const installJsPath = path.join(outputDir, "install.js");
  await fs.writeFile(installJsPath, installJs, "utf-8");
  await fs.chmod(installJsPath, 0o755);

  // Also create shell scripts for convenience
  const installSh = `#!/bin/bash
# JARVIS MCP Servers Installation Script (Linux/Mac)
# This is a convenience wrapper - install.js is cross-platform

node "$(dirname "$0")/install.js" "$@"
`;

  const installShPath = path.join(outputDir, "install.sh");
  await fs.writeFile(installShPath, installSh, "utf-8");
  await fs.chmod(installShPath, 0o755);

  const installBat = `@echo off
REM JARVIS MCP Servers Installation Script (Windows)
REM This is a convenience wrapper - install.js is cross-platform

node "%~dp0install.js" %*
pause
`;

  const installBatPath = path.join(outputDir, "install.bat");
  await fs.writeFile(installBatPath, installBat, "utf-8");
}

async function createReadme(outputDir: string, manifest: any): Promise<void> {
  const readme = `# JARVIS MCP Servers Package

**Created:** ${manifest.created}
**Source System:** ${manifest.sourceSystem.platform}
**Servers:** ${manifest.servers.length}

---

## Package Contents

This package contains ${manifest.servers.length} MCP server(s) configured for JARVIS:

${manifest.servers.map((s: any) => `- **${s.name}**${s.description ? ` - ${s.description}` : ""}`).join("\n")}

---

## Installation (Cross-Platform)

### All Platforms (Recommended)

\`\`\`bash
node install.js
\`\`\`

This works on **Windows, Linux, and macOS**.

### Platform-Specific Wrappers

**Linux/Mac:**
\`\`\`bash
./install.sh
\`\`\`

**Windows:**
\`\`\`cmd
install.bat
\`\`\`

---

## Prerequisites

- **Node.js 18+** and npm (required for all platforms)
- **Python 3** (required only for Python-based servers like Cursor_MCP)
- **Cursor IDE** installed

---

## Configuration

After installation, the script will create/update \`~/.cursor/mcp.json\` (Linux/Mac) or \`%USERPROFILE%\\.cursor\\mcp.json\` (Windows).

### Environment Variables

You may need to set these environment variables:

- **JARVIS_ROOT**: Path to your JARVIS workspace
  - Linux/Mac: \`export JARVIS_ROOT=/path/to/JARVIS\`
  - Windows: \`set JARVIS_ROOT=C:\\path\\to\\JARVIS\`

- **PYTHON_PATH**: Path to Python executable (for Python servers)
- **PYTHON_PROJECT_PATH**: Path to Python project (for Python servers)

### Manual Path Updates

If paths need adjustment after installation:

1. Open \`~/.cursor/mcp.json\` (Linux/Mac) or \`%USERPROFILE%\\.cursor\\mcp.json\` (Windows)
2. Update paths to match your system
3. Use forward slashes (\`/\`) in paths (works on all platforms)
4. Restart Cursor

---

## Verification

1. Restart Cursor
2. Go to Settings > Tools & MCP
3. Verify all servers appear in "Installed MCP Servers"
4. Test servers in Cursor chat

---

## Troubleshooting

### Servers Not Appearing

- Check \`~/.cursor/mcp.json\` syntax (valid JSON)
- Verify server paths are correct
- Ensure dependencies are installed (\`npm install\` in server directories)
- Check Cursor console for errors

### Path Issues

- Update all absolute paths in config
- Set \`JARVIS_ROOT\` environment variable
- Use forward slashes in paths (Node.js handles platform conversion)

### Cross-Platform Notes

- **Windows**: Paths use backslashes, but JSON configs use forward slashes (Node.js handles conversion)
- **Linux/Mac**: Standard Unix paths
- **All Platforms**: Node.js installation script handles path conversion automatically

---

**Package Generated By:** JARVIS MCP Server Packaging Tool
**For:** Augustine Jolliffe, AI Security Engineer
`;

  const readmePath = path.join(outputDir, "README.md");
  await fs.writeFile(readmePath, readme, "utf-8");
}

async function createCrossPlatformGuide(outputDir: string): Promise<void> {
  const guide = `# Cross-Platform Installation Guide

This guide provides detailed instructions for installing JARVIS MCP servers on Windows, Linux, and macOS.

---

## Quick Start (All Platforms)

\`\`\`bash
node install.js
\`\`\`

The Node.js installation script automatically detects your platform and handles path conversions.

---

## Platform-Specific Instructions

### Windows

1. **Open Command Prompt or PowerShell**
2. **Navigate to package directory:**
   \`\`\`cmd
   cd C:\\path\\to\\mcp-servers-package
   \`\`\`
3. **Run installation:**
   \`\`\`cmd
   node install.js
   \`\`\`
   Or double-click \`install.bat\`

4. **Set Environment Variables (if needed):**
   \`\`\`cmd
   set JARVIS_ROOT=C:\\Users\\YourName\\JARVIS
   \`\`\`

5. **Configuration Location:**
   \`%USERPROFILE%\\.cursor\\mcp.json\`

### Linux

1. **Open Terminal**
2. **Navigate to package directory:**
   \`\`\`bash
   cd /path/to/mcp-servers-package
   \`\`\`
3. **Make scripts executable (if needed):**
   \`\`\`bash
   chmod +x install.sh install.js
   \`\`\`
4. **Run installation:**
   \`\`\`bash
   ./install.sh
   \`\`\`
   Or: \`node install.js\`

5. **Set Environment Variables (if needed):**
   \`\`\`bash
   export JARVIS_ROOT=/home/username/JARVIS
   \`\`\`

6. **Configuration Location:**
   \`~/.cursor/mcp.json\`

### macOS

1. **Open Terminal**
2. **Navigate to package directory:**
   \`\`\`bash
   cd /path/to/mcp-servers-package
   \`\`\`
3. **Make scripts executable (if needed):**
   \`\`\`bash
   chmod +x install.sh install.js
   \`\`\`
4. **Run installation:**
   \`\`\`bash
   ./install.sh
   \`\`\`
   Or: \`node install.js\`

5. **Set Environment Variables (if needed):**
   \`\`\`bash
   export JARVIS_ROOT=/Users/username/JARVIS
   \`\`\`

6. **Configuration Location:**
   \`~/.cursor/mcp.json\`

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
\`\`\`json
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
\`\`\`

**Linux/macOS Example:**
\`\`\`json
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
\`\`\`

**Note:** Use forward slashes (\`/\`) in JSON configs - Node.js handles platform conversion.

---

## Environment Variables

### Setting Environment Variables

**Windows (Command Prompt):**
\`\`\`cmd
set JARVIS_ROOT=C:\\Users\\YourName\\JARVIS
\`\`\`

**Windows (PowerShell):**
\`\`\`powershell
$env:JARVIS_ROOT = "C:\\Users\\YourName\\JARVIS"
\`\`\`

**Linux/macOS (Temporary):**
\`\`\`bash
export JARVIS_ROOT=/path/to/JARVIS
\`\`\`

**Linux/macOS (Permanent - add to ~/.bashrc or ~/.zshrc):**
\`\`\`bash
echo 'export JARVIS_ROOT=/path/to/JARVIS' >> ~/.bashrc
source ~/.bashrc
\`\`\`

---

## Verification Steps

### 1. Check Installation

After running \`install.js\`, verify:

- ✅ Configuration file created/updated
- ✅ Server dependencies installed
- ✅ No error messages

### 2. Check Cursor Configuration

**Windows:**
\`\`\`cmd
type %USERPROFILE%\\.cursor\\mcp.json
\`\`\`

**Linux/macOS:**
\`\`\`bash
cat ~/.cursor/mcp.json
\`\`\`

### 3. Restart Cursor

1. Close Cursor completely
2. Reopen Cursor
3. Go to Settings > Tools & MCP
4. Verify servers appear in "Installed MCP Servers"

### 4. Test Servers

In Cursor chat:
\`\`\`
Use jarvis_get_current_time
\`\`\`

Should return current date/time.

---

## Troubleshooting

### "node: command not found"

**Solution:** Install Node.js 18+ from [nodejs.org](https://nodejs.org/)

### "npm: command not found"

**Solution:** Node.js includes npm. Reinstall Node.js if npm is missing.

### Paths Not Working

**Solution:**
1. Check paths in \`~/.cursor/mcp.json\` (or Windows equivalent)
2. Use absolute paths
3. Use forward slashes in JSON (works on all platforms)
4. Verify paths exist on your system

### Servers Not Appearing in Cursor

**Solution:**
1. Verify JSON syntax is valid
2. Check Cursor console for errors (Help > Toggle Developer Tools)
3. Ensure all dependencies installed (\`npm install\` in server directories)
4. Restart Cursor completely

### Python Server Issues (Cursor_MCP)

**Solution:**
1. Verify Python is installed: \`python --version\` or \`python3 --version\`
2. Update Python path in config
3. Set PYTHON_PATH environment variable
4. Verify Python project path is correct

---

## GitHub Enterprise Deployment

When deploying to GitHub Enterprise:

1. **Package is platform-agnostic** - works on all systems
2. **Users run \`node install.js\`** - automatically detects platform
3. **Paths are resolved at installation time** - no hardcoded paths
4. **Environment variables** - users set JARVIS_ROOT for their system

### Recommended Repository Structure

\`\`\`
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
\`\`\`

---

**For Support:** See README.md or open an issue in the repository.

`;

  const guidePath = path.join(outputDir, "CROSS-PLATFORM-GUIDE.md");
  await fs.writeFile(guidePath, guide, "utf-8");
}

// ES module entry point check
if (import.meta.url === `file://${process.argv[1]}`) {
  main().catch((error) => {
    console.error("❌ Error:", error);
    process.exit(1);
  });
}
