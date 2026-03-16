#!/usr/bin/env node
/**
 * JARVIS MCP Servers Cross-Platform Installation Script
 * Works on Windows, Linux, and macOS
 * Generated: 2025-12-01T19:54:22.041Z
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
console.log(`Platform: ${platform}`);
console.log(`JARVIS Root: ${jarvisRoot}`);
console.log(`Cursor Config: ${cursorMcpConfig}`);
console.log('');

// Create Cursor config directory
if (!fs.existsSync(cursorConfigDir)) {
  fs.mkdirSync(cursorConfigDir, { recursive: true });
  console.log(`✅ Created Cursor config directory: ${cursorConfigDir}`);
}

// Backup existing config
let existingConfig = { mcpServers: {} };
if (fs.existsSync(cursorMcpConfig)) {
  console.log('📖 Reading existing Cursor MCP configuration...');
  try {
    existingConfig = JSON.parse(fs.readFileSync(cursorMcpConfig, 'utf-8'));
    const backupPath = `${cursorMcpConfig}.backup.${Date.now()}`;
    fs.copyFileSync(cursorMcpConfig, backupPath);
    console.log(`✅ Backup created: ${backupPath}`);
  } catch (error) {
    console.warn(`⚠️  Could not read existing config: ${error.message}`);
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

console.log(`\n📦 Found ${serverDirs.length} local server(s) to install\n`);

for (const serverName of serverDirs) {
  console.log(`\n📦 Installing: ${serverName}`);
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
      console.log(`   ✅ Dependencies installed for ${serverName}`);
    } catch (error) {
      console.error(`   ❌ Failed to install dependencies: ${error.message}`);
    }
  }
}

// Merge configurations
console.log('\n📝 Updating Cursor MCP configuration...');

const configFiles = fs.readdirSync(configsDir).filter(file => file.endsWith('.json'));

for (const configFile of configFiles) {
  const serverName = path.basename(configFile, '.json');
  const configPath = path.join(configsDir, configFile);
  let serverConfig = JSON.parse(fs.readFileSync(configPath, 'utf-8'));

  // Replace placeholders
  const configStr = JSON.stringify(serverConfig);
  const resolvedConfigStr = configStr
    .replace(/\$\{JARVIS_ROOT\}/g, jarvisRoot.replace(/\\/g, '/'))
    .replace(/\$\{PYTHON_PATH\}/g, process.env.PYTHON_PATH || 'python')
    .replace(/\$\{PYTHON_PROJECT_PATH\}/g, process.env.PYTHON_PROJECT_PATH || '');

  const resolvedConfig = JSON.parse(resolvedConfigStr);

  // Convert paths to platform-specific format
  if (resolvedConfig.args) {
    resolvedConfig.args = resolvedConfig.args.map((arg) => {
      if (typeof arg === 'string' && arg.includes(jarvisRoot)) {
        return isWindows ? arg.replace(/\//g, '\\') : arg;
      }
      return arg;
    });
  }

  existingConfig.mcpServers[serverName] = resolvedConfig;
  console.log(`   ✅ Added configuration for ${serverName}`);
}

// Write updated config
fs.writeFileSync(cursorMcpConfig, JSON.stringify(existingConfig, null, 2), 'utf-8');
console.log(`\n✅ Configuration written to: ${cursorMcpConfig}`);

console.log('\n✅ Installation complete!');
console.log('\n📋 Next steps:');
console.log('   1. Review the configuration file (paths may need adjustment)');
console.log(`   2. Edit ${cursorMcpConfig} if needed`);
console.log('   3. Set environment variables if needed:');
console.log('      - JARVIS_ROOT: Path to your JARVIS workspace');
console.log('      - PYTHON_PATH: Path to Python executable (for Python servers)');
console.log('      - PYTHON_PROJECT_PATH: Path to Python project (for Python servers)');
console.log('   4. Restart Cursor');
console.log('');
