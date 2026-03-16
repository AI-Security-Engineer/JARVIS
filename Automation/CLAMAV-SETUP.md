# ClamAV Automated Scanning Setup

## Overview

This document describes the ClamAV antivirus/malware scanning setup for the JARVIS framework. ClamAV is a free, open-source antivirus engine designed for detecting trojans, viruses, malware, and other malicious threats.

## Installation

ClamAV has been installed with the following components:
- `clamav`: Core ClamAV scanner
- `clamav-daemon`: ClamAV daemon service for on-demand scanning
- `clamav-freshclam`: Automatic virus definition updater

## Services

### Automatic Definition Updates

The `clamav-freshclam` service automatically updates virus definitions multiple times per day:
- **Service**: `clamav-freshclam.service`
- **Status**: Enabled and running
- **Location**: `/lib/systemd/system/clamav-freshclam.service`

### ClamAV Daemon

The `clamav-daemon` service provides on-demand scanning capabilities:
- **Service**: `clamav-daemon.service`
- **Status**: Enabled and running
- **Socket**: `/var/run/clamav/clamd.ctl`

## Automated Scanning

### Scan Script

The automated scan script is located at:
```
/home/augustine/Cursor_Projects/JARVIS/Automation/clamav-automated-scan.sh
```

**Features:**
- Multiple scan types: `full`, `quick`, `home`
- Comprehensive logging with timestamps
- JSON summary generation for JARVIS integration
- Automatic cleanup of old reports (30+ days)
- Threat detection and alerting

**Usage:**
```bash
# Quick scan (default - scans /home/augustine)
./clamav-automated-scan.sh quick

# Full system scan
./clamav-automated-scan.sh full

# Home directory scan
./clamav-automated-scan.sh home

# Custom path scan
./clamav-automated-scan.sh quick /path/to/scan
```

### Scheduled Scans

Automatic daily scans are configured via systemd timer:
- **Timer**: `clamav-automated-scan.timer`
- **Schedule**: Daily at 2:00 AM
- **Scan Type**: Quick scan of `/home/augustine`
- **Service**: `clamav-automated-scan.service`

**Check timer status:**
```bash
systemctl status clamav-automated-scan.timer
systemctl list-timers | grep clamav
```

**Manual scan trigger:**
```bash
systemctl start clamav-automated-scan.service
```

## Output and Reports

### Log Files

Scan logs are stored in:
```
/home/augustine/Cursor_Projects/JARVIS/Shared-Outputs/clamav-scans/
```

### Report Files

Detailed scan reports are stored in:
```
/home/augustine/Cursor_Projects/JARVIS/Shared-Outputs/clamav-scans/reports/
```

**File formats:**
- `scan_YYYYMMDD_HHMMSS.log`: Detailed scan log
- `scan_report_YYYYMMDD_HHMMSS.txt`: Full scan report
- `scan_summary_YYYYMMDD_HHMMSS.json`: JSON summary for integration

### JSON Summary Format

```json
{
  "scan_id": "20260117_190432",
  "scan_type": "quick",
  "scan_name": "Quick Scan",
  "target_path": "/home/augustine",
  "timestamp": "2026-01-17T19:04:32+00:00",
  "status": "CLEAN",
  "exit_code": 0,
  "duration_seconds": 45,
  "statistics": {
    "scanned_files": 1234,
    "infected_files": 0,
    "known_viruses": 3287027
  },
  "clamav_version": "ClamAV 1.4.3/27883/...",
  "log_file": "/path/to/log",
  "report_file": "/path/to/report"
}
```

## Compliance Alignment

### NIST CSF 2.0

- **PROTECT (PR)**: Malware protection and system hardening
  - PR.MA-1: Maintenance and repair of organizational assets
  - PR.DS-5: Protections against data leaks
  - PR.PT-4: Communications and control networks are protected

- **DETECT (DE)**: Continuous monitoring and threat detection
  - DE.AE-1: Baseline of network operations and expected data flows
  - DE.CM-1: Networks are monitored to detect potential cybersecurity events
  - DE.CM-4: Malicious code is detected

### FFIEC Information Security Booklet

- **II.C.12**: Malware Mitigation
  - Automated malware scanning
  - Regular updates of virus definitions
  - Threat detection and reporting

## Maintenance

### Update Virus Definitions Manually

```bash
freshclam
```

Note: This is typically handled automatically by the `clamav-freshclam` service.

### Check ClamAV Status

```bash
# Check services
systemctl status clamav-daemon
systemctl status clamav-freshclam

# Check ClamAV version
clamscan --version

# Test scan
clamscan --infected --remove /tmp
```

### View Recent Scan Results

```bash
# List recent reports
ls -lth /home/augustine/Cursor_Projects/JARVIS/Shared-Outputs/clamav-scans/reports/

# View latest report
cat $(ls -t /home/augustine/Cursor_Projects/JARVIS/Shared-Outputs/clamav-scans/reports/scan_report_*.txt | head -1)

# View latest summary
cat $(ls -t /home/augustine/Cursor_Projects/JARVIS/Shared-Outputs/clamav-scans/reports/scan_summary_*.json | head -1)
```

## Troubleshooting

### Freshclam Lock Issues

If you see lock file errors:
```bash
# Check if freshclam is running
ps aux | grep freshclam

# Remove stale lock (if needed)
rm -f /var/log/clamav/freshclam.log.lock
```

### Daemon Not Running

```bash
# Start daemon
systemctl start clamav-daemon

# Check status
systemctl status clamav-daemon
```

### Scan Failures

Check logs:
```bash
# Systemd journal
journalctl -u clamav-automated-scan.service -n 50

# Scan logs
tail -f /home/augustine/Cursor_Projects/JARVIS/Shared-Outputs/clamav-scans/scan_*.log
```

## Security Considerations

1. **Root Access**: The scan service runs as root to ensure full system access. This is necessary for comprehensive scanning but requires proper security controls.

2. **Log Rotation**: Old scan logs and reports are automatically cleaned up after 30 days to prevent disk space issues.

3. **Network Isolation**: ClamAV definition updates require internet access. Ensure proper network security controls are in place.

4. **Performance Impact**: Full system scans can be resource-intensive. The default schedule (2 AM) minimizes impact during business hours.

## Integration with JARVIS

The scan script generates JSON summaries that can be integrated with:
- JARVIS compliance reporting
- Security automation workflows
- Alerting systems
- Compliance dashboards

## References

- [ClamAV Documentation](https://docs.clamav.net/)
- [NIST CSF 2.0](https://www.nist.gov/cyberframework)
- [FFIEC Information Security Booklet](https://www.ffiec.gov/press/PDF/FFIEC_IT_Booklet_Information_Security.pdf)
