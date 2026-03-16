# Cursor Landlock Sandbox Error Fix

## Problem

Cursor is showing errors related to Landlock V3 filesystem restrictions:

```
Error: Failed to apply sandbox: Failed to apply Landlock: Step 5/7 (landlock) failed:
Failed to apply Landlock: Landlock V3 filesystem restrictions not supported.
Error: fully incompatible access-rights: BitFlags<AccessFs>(...)
Ensure Landlock LSM is enabled (CONFIG_SECURITY_LANDLOCK=y) on a kernel with V3 support.
```

## Root Cause

- **Kernel Support**: Landlock is compiled into the kernel (`CONFIG_SECURITY_LANDLOCK=y`) ✅
- **LSM Activation**: Landlock is NOT enabled in the active LSM list ❌
- **Current LSM**: `lockdown,capability,yama,apparmor` (missing `landlock`)

## Solution

Enable Landlock in the kernel boot parameters by adding it to the LSM list.

### Quick Fix (Automated)

Run the fix script as root:

```bash
sudo /home/augustine/Cursor_Projects/JARVIS/Automation/fix-cursor-landlock-sandbox.sh
```

This script will:
1. Verify kernel has Landlock support
2. Backup GRUB configuration
3. Add `landlock` to the LSM boot parameter
4. Update GRUB configuration
5. Provide reboot instructions

### Manual Fix

If you prefer to do it manually:

1. **Edit GRUB configuration**:
   ```bash
   sudo nano /etc/default/grub
   ```

2. **Update the boot parameter**:
   Find the line:
   ```bash
   GRUB_CMDLINE_LINUX_DEFAULT="quiet"
   ```

   Change it to:
   ```bash
   GRUB_CMDLINE_LINUX_DEFAULT="quiet security=landlock,lockdown,capability,yama,apparmor"
   ```

   Or if you already have a `security=` parameter, add `landlock,` at the beginning.

3. **Update GRUB**:
   ```bash
   sudo update-grub
   ```

4. **Reboot**:
   ```bash
   sudo reboot
   ```

### Verification

After reboot, verify Landlock is enabled:

```bash
cat /sys/kernel/security/lsm
```

You should see `landlock` in the output:
```
lockdown,capability,yama,apparmor,landlock
```

Then restart Cursor - the sandbox errors should be resolved.

## Impact

- **Before Fix**: Cursor logs sandbox errors but continues working (graceful fallback)
- **After Fix**: Cursor can use full sandbox capabilities with Landlock V3 support
- **Reboot Required**: Yes - kernel LSM configuration requires reboot

## Notes

- This fix enables Landlock at the kernel level for all applications
- Landlock V3 requires kernel 6.6+ (you have 6.8.12, which supports it)
- The error is non-fatal - Cursor works without sandbox, but sandbox provides additional security
- ProxMox VE systems use GRUB for boot configuration

## Troubleshooting

If Landlock still doesn't work after reboot:

1. **Check kernel version**:
   ```bash
   uname -r
   ```
   Must be 6.6+ for Landlock V3

2. **Verify kernel config**:
   ```bash
   grep CONFIG_SECURITY_LANDLOCK /boot/config-$(uname -r)
   ```
   Should show: `CONFIG_SECURITY_LANDLOCK=y`

3. **Check LSM list**:
   ```bash
   cat /sys/kernel/security/lsm
   ```
   Should include `landlock`

4. **Check boot parameters**:
   ```bash
   cat /proc/cmdline
   ```
   Should include `security=landlock,...`

## References

- [Landlock Documentation](https://www.kernel.org/doc/html/latest/userspace-api/landlock.html)
- [Linux Security Modules](https://www.kernel.org/doc/html/latest/admin-guide/LSM/index.html)
- Cursor Sandbox Documentation (internal)
