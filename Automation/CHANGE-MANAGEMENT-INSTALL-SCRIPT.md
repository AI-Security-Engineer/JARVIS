# Change Management: Install Script Updates

**Component**: `scripts/install-jarvis-debian.sh`
**Purpose**: Installation script for Debian-based Linux systems (Kali Linux, WSL2, Ubuntu, Debian)
**Status**: ✅ Active
**Last Updated**: 2026-01-07

---

## Overview

The install script (`scripts/install-jarvis-debian.sh`) is a critical component for JARVIS deployment on new systems. It must be kept current with all dependency changes.

---

## Change Management Protocol

### Protected File Status

**Status**: ✅ Protected (part of change management)
**Category**: Automation Script
**Update Frequency**: Updated whenever dependencies change

### Update Triggers

The install script MUST be updated when:

1. **System Package Changes**
   - New apt packages required
   - Package version requirements change
   - WSL2-specific dependencies added

2. **Python Dependency Changes**
   - `requirements.txt` updated
   - New Python packages added
   - Python version requirements change

3. **Node.js Dependency Changes**
   - `package.json` updated
   - New npm packages added
   - Node.js version requirements change
   - MCP server dependencies change

4. **Playwright Changes**
   - Playwright version updates
   - Browser installation changes
   - System dependency changes

5. **Platform Support Changes**
   - New Linux distributions supported
   - WSL2-specific changes
   - Bare metal vs WSL2 differences

6. **Verification Changes**
   - New verification checks added
   - Verification logic updated
   - Error handling improved

---

## Update Process

### Step 1: Identify Change

When any dependency changes:
- ✅ Update `requirements.txt` (if Python)
- ✅ Update `package.json` (if Node.js)
- ✅ Update system package list (if apt)
- ⚠️ **MUST ALSO UPDATE**: `scripts/install-jarvis-debian.sh`

### Step 2: Update Install Script

**Required Updates**:

1. **System Packages Section** (`install_system_packages()`)
   - Add new apt packages to install list
   - Update package versions if needed
   - Add WSL2-specific packages if needed

2. **Python Dependencies Section** (`install_python_dependencies()`)
   - Script automatically reads `requirements.txt`
   - Add Playwright browser install if needed
   - Update Python version checks if needed

3. **Node.js Dependencies Section** (`install_node_dependencies()`)
   - Script automatically reads `package.json`
   - Add MCP server installs if new servers added
   - Update Node.js version checks if needed

4. **Verification Section** (`verify_installation()`)
   - Add checks for new packages
   - Update version checks
   - Add new verification logic

### Step 3: Test Install Script

**Test on**:
- ✅ Kali Linux (bare metal)
- ✅ Kali Linux (WSL2)
- ✅ Ubuntu (if supported)
- ✅ Debian (if supported)

**Test Scenarios**:
- ✅ Fresh system (no dependencies)
- ✅ Partial install (some dependencies exist)
- ✅ Full install (all dependencies exist)
- ✅ Skip flags (`--skip-system`, `--skip-python`, `--skip-node`)

### Step 4: Update Backup Manager

**MUST UPDATE**: `Automation/jarvis-backup-manager.py`
- ✅ Ensure install script is included in backups
- ✅ Verify script is executable in backup
- ✅ Update backup README if install instructions change

### Step 5: Update Documentation

**Update**:
- ✅ `Documentation/USERS-GUIDE.md` - Installation section
- ✅ `Documentation/CONFIGURATION-CHECKLIST.md` - If install steps change
- ✅ Backup README templates - Installation instructions

### Step 6: Version History

**Record in**:
- ✅ Change log (this file)
- ✅ Version history system (when implemented)
- ✅ Git commit message

---

## Version History

### 2026-01-07 - Initial Creation
- ✅ Created comprehensive Debian-based install script
- ✅ Supports Kali Linux (bare metal and WSL2)
- ✅ Supports Ubuntu and Debian
- ✅ Includes system packages, Python, Node.js
- ✅ Includes Playwright browser installation
- ✅ Includes verification checks
- ✅ Integrated into backup system
- ✅ Added to change management

---

## Integration Points

### Backup System
- ✅ Script included in all backups (`scripts/install-jarvis-debian.sh`)
- ✅ Script is executable in backups
- ✅ Backup README references install script

### Discovery Gate
- ✅ Install script verified during capability discovery
- ✅ Install script version tracked in capability report

### Update Management
- ✅ Install script updated when dependencies change
- ✅ Install script tested after dependency updates
- ✅ Install script version tracked in version history

---

## Testing Checklist

Before marking install script as updated:

- [ ] Script runs on Kali Linux (bare metal)
- [ ] Script runs on Kali Linux (WSL2)
- [ ] Script handles fresh system (no dependencies)
- [ ] Script handles partial install (some dependencies exist)
- [ ] Script handles full install (all dependencies exist)
- [ ] Skip flags work correctly
- [ ] Verification checks all dependencies
- [ ] Error messages are clear
- [ ] Script is included in backup
- [ ] Script is executable in backup
- [ ] Documentation updated

---

## Rollback Plan

If install script update breaks:

1. **Immediate**: Revert to previous version from git
2. **Backup**: Restore from backup if needed
3. **Fix**: Identify issue and create fix
4. **Test**: Test fix on all platforms
5. **Deploy**: Deploy fixed version

---

## Related Files

- `scripts/install-jarvis-debian.sh` - The install script
- `requirements.txt` - Python dependencies
- `package.json` - Node.js dependencies
- `jarvis-mcp-server/package.json` - JARVIS MCP server dependencies
- `Automation/jarvis-backup-manager.py` - Backup manager (includes script)
- `Documentation/USERS-GUIDE.md` - User documentation
- `Projects/Money-Movement-Architecture/diagrams/DISCOVERY-GATE-COMPLETE.md` - Update management

---

## Notes

- Install script is **critical** for JARVIS deployment
- Must be kept **synchronized** with all dependency changes
- Must be **tested** on all supported platforms
- Must be **included** in all backups
- Must be **documented** in user guides

---

**Status**: ✅ Active and maintained
**Next Review**: When dependencies change
