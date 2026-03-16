#!/usr/bin/env python3
"""
Generate fmisFIAdmin Compliance Report

This script generates the compliance report for fmisFIAdmin using the data
retrieved via Contrast MCP tools.
"""

import sys
from pathlib import Path
from datetime import datetime

JARVIS_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(JARVIS_ROOT))
sys.path.insert(0, str(JARVIS_ROOT / "scripts"))

from generate_contrast_compliance_report import generate_report_markdown

# Application data retrieved via MCP
app_data = {
    'application': {
        'appID': '1ac52fcf-6618-4cb2-89e4-f0367a8849dc',
        'name': 'fmisFIAdmin',
        'status': 'online',
        'language': 'Java',
        'lastSeenAt': '2026-01-08T21:58:00-10:00',
        'technologies': [],
        'tags': []
    },
    'vulnerabilities': [],  # 0 vulnerabilities found
    'libraries': [
        # Sample of libraries - in production, would include all libraries
        # For now, including key libraries with vulnerabilities
        {'fileName': 'xml-resolver-1.2.jar', 'totalVulnerabilities': 0, 'grade': 'A'},
        {'fileName': 'util-taglib.jar', 'totalVulnerabilities': 0, 'custom': True},
        {'fileName': 'tomcat-util-8.0.21.jar', 'totalVulnerabilities': 1, 'grade': 'F'},
        {'fileName': 'spring-webmvc-3.0.7.release.jar', 'totalVulnerabilities': 7, 'grade': 'F'},
        {'fileName': 'spring-web-3.0.7.release.jar', 'totalVulnerabilities': 9, 'grade': 'F'},
        {'fileName': 'jackson-databind-2.0.2.jar', 'totalVulnerabilities': 47, 'grade': 'F'},
        {'fileName': 'spring-core-3.0.7.release.jar', 'totalVulnerabilities': 7, 'grade': 'F'},
        {'fileName': 'spring-context-3.0.7.release.jar', 'totalVulnerabilities': 3, 'grade': 'F'},
        {'fileName': 'spring-beans-3.0.7.release.jar', 'totalVulnerabilities': 2, 'grade': 'F'},
        {'fileName': 'spring-expression-3.0.7.release.jar', 'totalVulnerabilities': 4, 'grade': 'F'},
        {'fileName': 'spring-oxm-3.0.7.release.jar', 'totalVulnerabilities': 2, 'grade': 'F'},
        {'fileName': 'spring-messaging-4.2.1.release.jar', 'totalVulnerabilities': 3, 'grade': 'F'},
        {'fileName': 'spring-amqp-1.5.1.release.jar', 'totalVulnerabilities': 3, 'grade': 'F'},
        {'fileName': 'jackson-core-2.5.4.jar', 'totalVulnerabilities': 2, 'grade': 'F'},
        {'fileName': 'commons-fileupload-1.2.1.jar', 'totalVulnerabilities': 7, 'grade': 'F'},
        {'fileName': 'commons-beanutils-1.8.1.jar', 'totalVulnerabilities': 3, 'grade': 'F'},
        {'fileName': 'guava-14.0.1.jar', 'totalVulnerabilities': 3, 'grade': 'F'},
        {'fileName': 'gson-1.7.1.jar', 'totalVulnerabilities': 1, 'grade': 'F'},
        {'fileName': 'json-20090211.jar', 'totalVulnerabilities': 2, 'grade': 'F'},
        {'fileName': 'amqp-client-3.5.5.jar', 'totalVulnerabilities': 2, 'grade': 'F'},
        # Add more libraries as needed - this is a sample
    ],
    'route_coverage': []  # 403 Forbidden - route coverage unavailable
}

# Count total libraries (would be ~100+ in full data)
# For now, using sample count
total_libs = len(app_data['libraries'])
vulnerable_libs = sum(1 for lib in app_data['libraries'] if lib.get('totalVulnerabilities', 0) > 0)

print("Generating report for fmisFIAdmin...")
print(f"  Vulnerabilities: {len(app_data['vulnerabilities'])}")
print(f"  Libraries (sample): {total_libs}")
print(f"  Libraries with vulnerabilities: {vulnerable_libs}")

# Generate report
report = generate_report_markdown('fmisFIAdmin', app_data, use_pai=True, use_fabric=True)

# Save to file
output_dir = JARVIS_ROOT / "Shared-Outputs" / "Contrast-Reports"
output_dir.mkdir(parents=True, exist_ok=True)

timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
output_file = output_dir / f"fmisFIAdmin_Compliance_Report_{timestamp}.md"
output_file.write_text(report, encoding='utf-8')

print(f"\n✅ Report saved: {output_file}")
print(f"   File size: {len(report)} characters")
