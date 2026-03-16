#!/usr/bin/env node
/**
 * JARVIS Environment Verification Script (Node.js version)
 * Checks that all required dependencies are installed and accessible
 */

const { execSync } = require('child_process');
const fs = require('fs');
const path = require('path');

const ROOT_DIR = path.resolve(__dirname, '..');
let errors = 0;
let warnings = 0;

function checkCommand(command, name, required = true) {
    try {
        const version = execSync(`${command} --version`, { encoding: 'utf-8', stdio: 'pipe' });
        console.log(`  ✓ ${name} found: ${version.trim()}`);
        return true;
    } catch (error) {
        if (required) {
            console.log(`  ✗ ${name} not found`);
            errors++;
        } else {
            console.log(`  ⚠ ${name} not found (optional)`);
            warnings++;
        }
        return false;
    }
}

function checkPythonPackage(packageName) {
    try {
        execSync(`python3 -c "import ${packageName}"`, { encoding: 'utf-8', stdio: 'pipe' });
        console.log(`  ✓ ${packageName} installed`);
        return true;
    } catch (error) {
        console.log(`  ✗ ${packageName} not installed (pip install ${packageName})`);
        errors++;
        return false;
    }
}

console.log('==========================================');
console.log('JARVIS Environment Verification');
console.log('==========================================');
console.log('');

// Check Python
console.log('Checking Python...');
checkCommand('python3', 'Python3', true);

// Check Python packages
console.log('');
console.log('Checking Python packages...');
checkPythonPackage('docx');
checkPythonPackage('markdown');
checkPythonPackage('yaml');

// Check JARVIS time utility
console.log('');
console.log('Checking JARVIS utilities...');
try {
    const timeScript = path.join(ROOT_DIR, 'Automation', 'get_current_time.py');
    if (fs.existsSync(timeScript)) {
        const currentDate = execSync(`python3 "${timeScript}" date`, { encoding: 'utf-8', stdio: 'pipe' }).trim();
        console.log(`  ✓ JARVIS time utility working (current date: ${currentDate})`);
    } else {
        console.log('  ✗ JARVIS time utility not found');
        errors++;
    }
} catch (error) {
    console.log('  ✗ JARVIS time utility not working');
    errors++;
}

// Check Node.js (optional but recommended)
console.log('');
console.log('Checking Node.js (optional for mermaid diagrams)...');
const nodeInstalled = checkCommand('node', 'Node.js', false);

if (nodeInstalled) {
    // Check mermaid-cli
    try {
        const version = execSync('mmdc --version', { encoding: 'utf-8', stdio: 'pipe' }).trim();
        console.log(`  ✓ mermaid-cli installed: ${version}`);
    } catch (error) {
        if (checkCommand('npx', 'npx', false)) {
            console.log('  ⚠ mermaid-cli not globally installed (will use npx)');
            warnings++;
        } else {
            console.log('  ⚠ mermaid-cli not found (npm install -g @mermaid-js/mermaid-cli)');
            warnings++;
        }
    }
}

// Summary
console.log('');
console.log('==========================================');
console.log('Verification Summary');
console.log('==========================================');
console.log(`Errors:   ${errors}`);
console.log(`Warnings: ${warnings}`);
console.log('');

if (errors === 0) {
    if (warnings === 0) {
        console.log('✅ All checks passed!');
        process.exit(0);
    } else {
        console.log('⚠️  All required checks passed, but some optional components are missing');
        process.exit(0);
    }
} else {
    console.log('❌ Some required components are missing. Please install them before using JARVIS.');
    process.exit(1);
}
