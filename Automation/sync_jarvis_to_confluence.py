#!/usr/bin/env python3
"""
JARVIS to Confluence Sync Script

This script syncs JARVIS control state and evidence references to Confluence.
CRITICAL: Confluence NEVER stores evidence. It only displays read-only references to JARVIS ECR.

Author: JARVIS Framework
Date: 2026-01-14
Compliance: NIST CSF 2.0, FFIEC, PCI DSS 4.0
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional, Any

from evidence_control_registry import EvidenceControlRegistry
from control_orchestration_engine import ControlOrchestrationEngine
from control_ownership_matrix import ControlOwnershipMatrix
from compliance_metrics import ComplianceMetricsEngine

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Paths
JARVIS_ROOT = Path(__file__).parent.parent
SYNC_LOG_PATH = JARVIS_ROOT / "data" / "confluence_sync_log.json"


class ConfluenceSyncEngine:
    """Confluence sync engine for JARVIS data."""

    def __init__(self):
        """Initialize Confluence sync engine."""
        self.ecr = EvidenceControlRegistry()
        self.engine = ControlOrchestrationEngine()
        self.ownership = ControlOwnershipMatrix()
        self.metrics = ComplianceMetricsEngine()
        self.sync_log_path = SYNC_LOG_PATH

    def generate_system_of_record_declaration(self) -> str:
        """
        Generate system of record declaration for Confluence parent page.

        Returns:
            str: Confluence storage format content
        """
        content = """
{panel:title=System of Record Declaration|borderStyle=solid|borderColor=#0052CC|titleBGColor=#0052CC|titleColor=#FFFFFF|bgColor=#DEEBFF}
*JARVIS is the authoritative system of record for control truth, compliance state, and evidence validation.*

Confluence serves as the visualization layer, displaying read-only snapshots and references to JARVIS data.

*Confluence NEVER stores evidence.* All evidence is stored in JARVIS Evidence Control Registry (ECR).
{panel}

h2. Architecture

{code:title=System Architecture}
┌─────────────────────────────────────────────────────────┐
│                    JARVIS (System of Record)             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │ Evidence ECR │  │ Control State│  │ Compliance   │  │
│  │  (SQLite)    │  │  (JSON)      │  │  Metrics     │  │
│  └──────────────┘  └──────────────┘  └──────────────┘  │
└─────────────────────────────────────────────────────────┘
                            │
                            │ Read-Only Sync
                            ▼
┌─────────────────────────────────────────────────────────┐
│              Confluence (Visualization Layer)            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │ Evidence     │  │ Compliance   │  │ Control      │  │
│  │ References   │  │ Dashboards   │  │ Status       │  │
│  └──────────────┘  └──────────────┘  └──────────────┘  │
└─────────────────────────────────────────────────────────┘
{code}

h2. MCP Topology

See [MCP Topology Configuration|https://jarvis.internal/config/mcp_topology.yaml] for complete architecture.

*Control Plane:* jarvis-core-mcp (control reasoning, compliance state)
*Knowledge Plane:* confluence-mcp (visualization layer)
*Remediation Plane:* jira-mcp (remediation tracking)
*Execution Plane:* github-mcp, scanners (contrast, mend, blackduck), cloud (gcp, azure)

---
_Last Updated: {timestamp}_
_Sync Status: {sync_status}_
"""
        return content.format(
            timestamp=datetime.utcnow().isoformat() + 'Z',
            sync_status='Active'
        )

    def generate_evidence_reference(self, evidence_id: str) -> str:
        """
        Generate Confluence evidence reference (read-only link to JARVIS).

        Args:
            evidence_id: Evidence ID

        Returns:
            str: Confluence storage format content
        """
        evidence = self.ecr.get_evidence(evidence_id)
        if not evidence:
            return f"{{warning}}Evidence not found: {evidence_id}{{warning}}"

        content = f"""
{{panel:title=Evidence|borderStyle=solid|borderColor=#ccc|titleBGColor=#F7F7F7|bgColor=#ffffff}}
*Evidence ID:* {{{{code}}}}{evidence_id}{{{{code}}}}
*Control:* {evidence['control_id']}
*Framework:* {evidence['framework']}
*Type:* {evidence['evidence_type']}
*Source:* {evidence['source_system']}
*Collected:* {evidence['last_collected']}
*Status:* {evidence['validation_status']}
*Examiner Ready:* {'✅ Yes' if evidence['examiner_ready'] else '❌ No'}

*View in JARVIS ECR:* [Evidence Details|https://jarvis.internal/ecr/{evidence_id}]
{{panel}}
"""
        return content

    def generate_control_state_panel(self, control_id: str) -> str:
        """
        Generate Confluence control state panel.

        Args:
            control_id: Control ID

        Returns:
            str: Confluence storage format content
        """
        control_state = self.engine.get_control_state(control_id)
        if not control_state:
            return f"{{warning}}Control not found: {control_id}{{warning}}"

        # Status color based on compliance state
        status_color = {
            'compliant': '#00875A',
            'non-compliant': '#DE350B',
            'pending': '#FF991F',
            'exception': '#0052CC',
            'not_applicable': '#6B778C',
            'unknown': '#6B778C'
        }.get(control_state['compliance_state'], '#6B778C')

        status_icon = {
            'compliant': '✅',
            'non-compliant': '❌',
            'pending': '⏳',
            'exception': '⚠️',
            'not_applicable': '➖',
            'unknown': '❓'
        }.get(control_state['compliance_state'], '❓')

        content = f"""
{{panel:title={control_id}|borderStyle=solid|borderColor={status_color}|titleBGColor={status_color}|titleColor=#FFFFFF}}
*Status:* {status_icon} {control_state['compliance_state'].upper()}
*Framework:* {control_state['framework']}
*Category:* {control_state['category']}
*Last Validation:* {control_state['last_validation'] or 'Never'}
*Next Validation:* {control_state['next_validation'] or 'Not scheduled'}
*Evidence Count:* {control_state['evidence_count']}
*Drift Detected:* {'⚠️ Yes' if control_state['drift_detected'] else '✅ No'}

*View in JARVIS:* [Control Details|https://jarvis.internal/controls/{control_id}]
{{panel}}
"""
        return content

    def generate_compliance_dashboard(self) -> str:
        """
        Generate Confluence compliance dashboard.

        Returns:
            str: Confluence storage format content
        """
        report = self.metrics.generate_compliance_report()

        audit_ready_icon = '✅' if report['audit_ready'] else '❌'
        audit_ready_color = '#00875A' if report['audit_ready'] else '#DE350B'

        content = f"""
h1. Compliance Dashboard

{{panel:title=Audit Readiness|borderStyle=solid|borderColor={audit_ready_color}|titleBGColor={audit_ready_color}|titleColor=#FFFFFF}}
*Status:* {audit_ready_icon} {'AUDIT READY' if report['audit_ready'] else 'NOT AUDIT READY'}
*Report Date:* {report['report_date']}
{{panel}}

h2. Summary Metrics

||Metric||Target||Actual||Status||
|Control Coverage|≥ 95%|{report['summary']['control_coverage']}|{'✅' if report['audit_requirements']['control_coverage_met'] else '❌'}|
|Automated Evidence|≥ 70%|{report['summary']['automated_evidence']}|{'✅' if report['audit_requirements']['automated_evidence_met'] else '❌'}|
|Critical Findings|0|{report['summary']['critical_findings']}|{'✅' if report['audit_requirements']['critical_findings_met'] else '❌'}|
|Evidence Trace Time|< 5 minutes|{report['summary']['evidence_trace_time']}|{'✅' if report['audit_requirements']['evidence_trace_time_met'] else '❌'}|
|Drift Detection|Active|{report['summary']['drift_detection']}|✅|

h2. Control Status

||Status||Count||Percentage||
|Compliant|{report['controls']['compliant']}|{(report['controls']['compliant'] / report['controls']['total'] * 100):.1f}%|
|Non-Compliant|{report['controls']['non_compliant']}|{(report['controls']['non_compliant'] / report['controls']['total'] * 100):.1f}%|
|Pending|{report['controls']['pending']}|{(report['controls']['pending'] / report['controls']['total'] * 100):.1f}%|
|Exception|{report['controls']['exception']}|{(report['controls']['exception'] / report['controls']['total'] * 100):.1f}%|
|*Total*|*{report['controls']['total']}*|*100%*|

h2. Evidence Status

||Status||Count||
|Total Evidence|{report['evidence']['total']}|
|Validated|{report['evidence']['validated']}|
|Examiner Ready|{report['evidence']['examiner_ready']}|

h2. Compliance by Framework

"""

        for framework, metrics in report['by_framework'].items():
            content += f"""
h3. {framework}

||Metric||Value||
|Total Controls|{metrics['total_controls']}|
|Compliant|{metrics['compliant']}|
|Non-Compliant|{metrics['non_compliant']}|
|Pending|{metrics['pending']}|
|Compliance Score|{metrics['compliance_score']:.1f}%|

"""

        content += f"""
---
_Data Source: JARVIS Evidence Control Registry_
_Last Sync: {datetime.utcnow().isoformat() + 'Z'}_
_This is a read-only snapshot. For real-time data, access JARVIS directly._
"""

        return content

    def generate_control_ownership_table(self) -> str:
        """
        Generate Confluence control ownership table.

        Returns:
            str: Confluence storage format content
        """
        ownership_records = self.ownership.query_ownership(limit=1000)

        content = """
h1. Control Ownership Matrix

{panel:title=FFIEC Requirement|borderStyle=solid|borderColor=#0052CC|titleBGColor=#0052CC|titleColor=#FFFFFF}
Per FFIEC requirements, every control must have named accountability.
{panel}

||Control ID||Owner||Owner Role||Reviewer||Evidence Owner||Subsidiary||Next Review||
"""

        for record in ownership_records:
            content += f"|{record['control_id']}|{record['control_owner_name']}|{record['control_owner_role']}|{record['reviewer_name']}|{record['evidence_owner']}|{record['subsidiary']}|{record['next_review_date']}|\n"

        content += f"""

---
_Total Controls: {len(ownership_records)}_
_Data Source: JARVIS Control Ownership Matrix_
_Last Sync: {datetime.utcnow().isoformat() + 'Z'}_
"""

        return content

    def generate_examiner_validation_path(self) -> str:
        """
        Generate examiner validation path documentation.

        Returns:
            str: Confluence storage format content
        """
        content = """
h1. Examiner Validation Path

{panel:title=Audit Trail|borderStyle=solid|borderColor=#00875A|titleBGColor=#00875A|titleColor=#FFFFFF}
This page documents the path for examiners to validate controls and evidence.
All evidence is traceable in < 5 minutes per FFIEC requirements.
{panel}

h2. Evidence Traceability Process

{code:title=Evidence Trace Steps}
1. Examiner identifies control to validate (e.g., NIST-CSF-2.0-GV.OC-01)
2. Access JARVIS Control State: https://jarvis.internal/controls/{control_id}
3. View related evidence list (all evidence IDs linked to control)
4. Access JARVIS ECR: https://jarvis.internal/ecr/{evidence_id}
5. Retrieve evidence artifact (config, log, report, etc.)
6. Validate evidence integrity via SHA-256 hash
7. Confirm evidence is examiner-ready
8. Review audit trail for evidence collection and validation
{code}

h2. JARVIS Access for Examiners

*ECR Database:* `JARVIS/data/ecr.db` (SQLite)
*Control Objects:* `JARVIS/data/controls.json`
*Ownership Matrix:* `JARVIS/data/ownership.json`
*Compliance Metrics:* `JARVIS/data/compliance_metrics.json`

h2. Evidence Query Examples

h3. Query Evidence by Control ID

{code:language=bash}
# Using JARVIS CLI
python3 Automation/evidence_control_registry.py query --control-id NIST-CSF-2.0-GV.OC-01

# Using SQLite directly
sqlite3 data/ecr.db "SELECT * FROM evidence_registry WHERE control_id = 'NIST-CSF-2.0-GV.OC-01'"
{code}

h3. Query Examiner-Ready Evidence

{code:language=bash}
# Using JARVIS CLI
python3 Automation/evidence_control_registry.py query --examiner-ready true

# Using SQLite directly
sqlite3 data/ecr.db "SELECT * FROM evidence_registry WHERE examiner_ready = 1"
{code}

h3. Trace Evidence for Control (Audit Trail)

{code:language=bash}
# Using JARVIS CLI
python3 Automation/evidence_control_registry.py trace --control-id NIST-CSF-2.0-GV.OC-01

# Returns: Evidence list + trace time (must be < 5 minutes)
{code}

h2. Audit Trail Verification

All evidence operations are logged in the immutable audit log:

{code:language=bash}
# Query audit trail for evidence
sqlite3 data/ecr.db "SELECT * FROM evidence_audit_log WHERE evidence_id = '{evidence_id}' ORDER BY change_timestamp DESC"
{code}

h2. Control Validation History

{code:language=bash}
# Get control validation history
python3 Automation/control_orchestration_engine.py history --control-id NIST-CSF-2.0-GV.OC-01
{code}

---
_Data Source: JARVIS Evidence Control Registry_
_Last Updated: {timestamp}_
"""
        return content.format(timestamp=datetime.utcnow().isoformat() + 'Z')

    def sync_to_confluence(
        self,
        space_key: str,
        parent_page_id: Optional[str] = None,
        dry_run: bool = True
    ) -> Dict[str, Any]:
        """
        Sync JARVIS data to Confluence.

        Args:
            space_key: Confluence space key
            parent_page_id: Optional parent page ID
            dry_run: If True, generate content but don't sync

        Returns:
            Dict: Sync result
        """
        logger.info(f"Starting Confluence sync (dry_run={dry_run})")

        sync_result = {
            'timestamp': datetime.utcnow().isoformat() + 'Z',
            'space_key': space_key,
            'parent_page_id': parent_page_id,
            'dry_run': dry_run,
            'pages_generated': [],
            'errors': []
        }

        try:
            # Generate content for each page
            pages = {
                'System of Record Declaration': self.generate_system_of_record_declaration(),
                'Compliance Dashboard': self.generate_compliance_dashboard(),
                'Control Ownership Matrix': self.generate_control_ownership_table(),
                'Examiner Validation Path': self.generate_examiner_validation_path()
            }

            for page_title, content in pages.items():
                sync_result['pages_generated'].append({
                    'title': page_title,
                    'content_length': len(content),
                    'generated': True
                })

                if not dry_run:
                    # In production, this would call Confluence API
                    # Example: atlassian_create_confluence_page(space_key, page_title, content)
                    logger.info(f"Would sync page: {page_title}")

            logger.info(f"Sync complete: {len(pages)} pages generated")

        except Exception as e:
            logger.error(f"Sync failed: {e}")
            sync_result['errors'].append(str(e))

        # Log sync
        self._log_sync(sync_result)

        return sync_result

    def _log_sync(self, sync_result: Dict[str, Any]) -> None:
        """
        Log sync operation.

        Args:
            sync_result: Sync result dictionary
        """
        self.sync_log_path.parent.mkdir(parents=True, exist_ok=True)

        # Load existing log
        log = []
        if self.sync_log_path.exists():
            try:
                log = json.loads(self.sync_log_path.read_text())
            except Exception as e:
                logger.warning(f"Could not load sync log: {e}")

        # Add new entry
        log.append(sync_result)

        # Keep last 100 syncs
        log = log[-100:]

        # Save
        self.sync_log_path.write_text(json.dumps(log, indent=2))
        logger.info(f"Sync logged: {self.sync_log_path}")


def main():
    """Main function for Confluence sync."""
    import argparse

    parser = argparse.ArgumentParser(description='Sync JARVIS data to Confluence')
    parser.add_argument('--space-key', required=True, help='Confluence space key')
    parser.add_argument('--parent-page-id', help='Parent page ID')
    parser.add_argument('--dry-run', action='store_true', help='Dry run (no actual sync)')

    args = parser.parse_args()

    sync_engine = ConfluenceSyncEngine()
    result = sync_engine.sync_to_confluence(
        space_key=args.space_key,
        parent_page_id=args.parent_page_id,
        dry_run=args.dry_run
    )

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
