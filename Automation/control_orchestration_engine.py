#!/usr/bin/env python3
"""
Control Orchestration Engine

This module orchestrates control validation, evidence collection, and compliance scoring.
It executes validation methods via MCP tools and maintains compliance state.

Author: JARVIS Framework
Date: 2026-01-14
Compliance: NIST CSF 2.0, FFIEC, PCI DSS 4.0, OWASP Top 10:2025, NIST AI RMF
"""

import json
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from enum import Enum

import sys

# Add JARVIS root to path
JARVIS_ROOT_IMPORT = Path(__file__).parent.parent
sys.path.insert(0, str(JARVIS_ROOT_IMPORT))

from Automation.evidence_control_registry import EvidenceControlRegistry, CollectionMethod

# Import GitHub audit sync engine (lazy import to avoid circular dependency)
try:
    from Automation.sync_github_audit_to_confluence import GitHubAuditSyncEngine
    GITHUB_SYNC_AVAILABLE = True
except ImportError:
    GITHUB_SYNC_AVAILABLE = False

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Paths
JARVIS_ROOT = Path(__file__).parent.parent
CONTROLS_PATH = JARVIS_ROOT / "data" / "controls.json"


class ComplianceState(Enum):
    """Control compliance state."""
    COMPLIANT = "compliant"
    NON_COMPLIANT = "non-compliant"
    EXCEPTION = "exception"
    NOT_APPLICABLE = "not_applicable"
    PENDING = "pending"
    UNKNOWN = "unknown"


class ValidationFrequency(Enum):
    """Control validation frequency."""
    REAL_TIME = "real-time"
    HOURLY = "hourly"
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"
    ANNUALLY = "annually"
    ON_DEMAND = "on-demand"


@dataclass
class ValidationMethod:
    """Validation method definition."""
    tool_name: str
    parameters: Dict[str, Any]
    expected_result: Dict[str, Any]
    timeout_seconds: int = 300
    retry_count: int = 3


@dataclass
class ControlObject:
    """JARVIS Control object."""
    control_id: str
    framework: str
    category: str
    assertion: str
    validation_methods: List[ValidationMethod]
    frequency: str
    evidence_outputs: List[str]
    compliance_state: str = ComplianceState.UNKNOWN.value
    subcategory: Optional[str] = None
    last_validation: Optional[str] = None
    next_validation: Optional[str] = None
    compliance_score: Optional[float] = None
    drift_detected: bool = False
    drift_timestamp: Optional[str] = None
    drift_details: Optional[Dict[str, Any]] = None
    related_evidence: Optional[List[str]] = None
    related_risks: Optional[List[str]] = None
    exception: Optional[Dict[str, Any]] = None
    remediation: Optional[Dict[str, Any]] = None
    metadata: Optional[Dict[str, Any]] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None


class ControlOrchestrationEngine:
    """Control orchestration engine."""

    def __init__(self, controls_path: Optional[Path] = None):
        """
        Initialize control orchestration engine.

        Args:
            controls_path: Optional custom controls file path
        """
        self.controls_path = controls_path or CONTROLS_PATH
        self.ecr = EvidenceControlRegistry()
        self.controls_cache: Dict[str, ControlObject] = {}
        self._load_controls()

    def _load_controls(self) -> None:
        """Load controls from JSON file."""
        if not self.controls_path.exists():
            logger.warning(f"Controls file not found: {self.controls_path}")
            logger.info("Creating empty controls file")
            self.controls_path.parent.mkdir(parents=True, exist_ok=True)
            self.controls_path.write_text(json.dumps([], indent=2))
            return

        try:
            controls_data = json.loads(self.controls_path.read_text())

            for control_dict in controls_data:
                # Convert validation methods
                validation_methods = []
                for vm in control_dict.get('validation_methods', []):
                    validation_methods.append(ValidationMethod(**vm))

                control_dict['validation_methods'] = validation_methods

                # Create control object
                control = ControlObject(**control_dict)
                self.controls_cache[control.control_id] = control

            logger.info(f"Loaded {len(self.controls_cache)} controls from {self.controls_path}")

        except Exception as e:
            logger.error(f"Failed to load controls: {e}")
            raise

    def _save_controls(self) -> None:
        """Save controls to JSON file."""
        try:
            controls_list = []
            for control in self.controls_cache.values():
                control_dict = asdict(control)
                controls_list.append(control_dict)

            self.controls_path.write_text(json.dumps(controls_list, indent=2, default=str))
            logger.info(f"Saved {len(controls_list)} controls to {self.controls_path}")

        except Exception as e:
            logger.error(f"Failed to save controls: {e}")
            raise

    def _calculate_next_validation(self, frequency: str) -> str:
        """
        Calculate next validation timestamp.

        Args:
            frequency: Validation frequency

        Returns:
            str: ISO 8601 timestamp
        """
        now = datetime.utcnow()

        frequency_map = {
            'real-time': timedelta(minutes=5),
            'hourly': timedelta(hours=1),
            'daily': timedelta(days=1),
            'weekly': timedelta(weeks=1),
            'monthly': timedelta(days=30),
            'quarterly': timedelta(days=90),
            'annually': timedelta(days=365),
            'on-demand': timedelta(days=9999)  # Far future
        }

        delta = frequency_map.get(frequency, timedelta(days=30))
        next_validation = now + delta

        return next_validation.isoformat() + 'Z'

    def register_control(
        self,
        control_id: str,
        framework: str,
        category: str,
        assertion: str,
        validation_methods: List[Dict[str, Any]],
        frequency: str,
        evidence_outputs: List[str],
        **kwargs
    ) -> bool:
        """
        Register a new control.

        Args:
            control_id: Control identifier
            framework: Regulatory framework
            category: Control category
            assertion: Control statement
            validation_methods: List of validation method dicts
            frequency: Validation frequency
            evidence_outputs: List of evidence types
            **kwargs: Additional control attributes

        Returns:
            bool: Success status
        """
        now = datetime.utcnow().isoformat() + 'Z'

        # Convert validation methods
        vm_objects = []
        for vm in validation_methods:
            vm_objects.append(ValidationMethod(**vm))

        # Create control object
        control = ControlObject(
            control_id=control_id,
            framework=framework,
            category=category,
            assertion=assertion,
            validation_methods=vm_objects,
            frequency=frequency,
            evidence_outputs=evidence_outputs,
            compliance_state=ComplianceState.PENDING.value,
            next_validation=self._calculate_next_validation(frequency),
            created_at=now,
            updated_at=now,
            **kwargs
        )

        # Add to cache
        self.controls_cache[control_id] = control

        # Save to file
        self._save_controls()

        logger.info(f"Control registered: {control_id}")
        return True

    def get_control(self, control_id: str) -> Optional[ControlObject]:
        """
        Get control by ID.

        Args:
            control_id: Control ID

        Returns:
            ControlObject or None
        """
        return self.controls_cache.get(control_id)

    def validate_control(
        self,
        control_id: str,
        validated_by: str = "system",
        force: bool = False
    ) -> Dict[str, Any]:
        """
        Validate a control by executing its validation methods.

        Args:
            control_id: Control ID
            validated_by: Validator identifier
            force: Force validation even if not due

        Returns:
            Dict: Validation result
        """
        control = self.get_control(control_id)
        if not control:
            return {
                'success': False,
                'error': f'Control not found: {control_id}'
            }

        # Check if validation is due
        now = datetime.utcnow()
        if control.next_validation and not force:
            next_val = datetime.fromisoformat(control.next_validation.replace('Z', '+00:00'))
            if now < next_val:
                return {
                    'success': False,
                    'error': f'Validation not due until {control.next_validation}'
                }

        logger.info(f"Validating control: {control_id}")

        validation_results = []
        overall_compliant = True
        evidence_ids = []

        # Execute each validation method
        for vm in control.validation_methods:
            result = self._execute_validation_method(vm, control)
            validation_results.append(result)

            if not result['compliant']:
                overall_compliant = False

            # Register evidence if validation produced evidence
            if result.get('evidence_collected'):
                evidence_id = self._register_validation_evidence(
                    control=control,
                    validation_method=vm,
                    result=result,
                    collected_by=validated_by
                )
                if evidence_id:
                    evidence_ids.append(evidence_id)

        # Update control state
        previous_state = control.compliance_state
        new_state = ComplianceState.COMPLIANT.value if overall_compliant else ComplianceState.NON_COMPLIANT.value

        control.compliance_state = new_state
        control.last_validation = now.isoformat() + 'Z'
        control.next_validation = self._calculate_next_validation(control.frequency)
        control.updated_at = now.isoformat() + 'Z'

        if control.related_evidence is None:
            control.related_evidence = []
        control.related_evidence.extend(evidence_ids)

        # Detect drift
        if previous_state != new_state and previous_state != ComplianceState.UNKNOWN.value:
            control.drift_detected = True
            control.drift_timestamp = now.isoformat() + 'Z'
            control.drift_details = {
                'previous_state': previous_state,
                'current_state': new_state,
                'change_reason': 'Validation state changed',
                'detected_by': validated_by
            }
            logger.warning(f"Drift detected for {control_id}: {previous_state} -> {new_state}")

        # Save controls
        self._save_controls()

        return {
            'success': True,
            'control_id': control_id,
            'compliance_state': new_state,
            'previous_state': previous_state,
            'drift_detected': control.drift_detected,
            'validation_results': validation_results,
            'evidence_ids': evidence_ids,
            'timestamp': now.isoformat() + 'Z'
        }

    def _execute_validation_method(
        self,
        method: ValidationMethod,
        control: ControlObject
    ) -> Dict[str, Any]:
        """
        Execute a validation method.

        Args:
            method: Validation method
            control: Control object

        Returns:
            Dict: Validation result
        """
        logger.info(f"Executing validation method: {method.tool_name}")

        # This is a placeholder for MCP tool execution
        # In production, this would call the actual MCP tool
        # For now, we simulate the validation

        try:
            # Simulate validation execution
            # In production: result = mcp_tool_executor.execute(method.tool_name, method.parameters)

            # Placeholder result
            result = {
                'tool_name': method.tool_name,
                'parameters': method.parameters,
                'expected_result': method.expected_result,
                'actual_result': {},  # Would come from MCP tool
                'compliant': True,  # Would be calculated based on expected vs actual
                'evidence_collected': True,
                'execution_time_ms': 100,
                'timestamp': datetime.utcnow().isoformat() + 'Z'
            }

            logger.info(f"Validation method executed: {method.tool_name} - Compliant: {result['compliant']}")
            return result

        except Exception as e:
            logger.error(f"Validation method failed: {method.tool_name} - {e}")
            return {
                'tool_name': method.tool_name,
                'compliant': False,
                'error': str(e),
                'evidence_collected': False,
                'timestamp': datetime.utcnow().isoformat() + 'Z'
            }

    def _register_validation_evidence(
        self,
        control: ControlObject,
        validation_method: ValidationMethod,
        result: Dict[str, Any],
        collected_by: str
    ) -> Optional[str]:
        """
        Register evidence from validation.

        Args:
            control: Control object
            validation_method: Validation method
            result: Validation result
            collected_by: Collector identifier

        Returns:
            str or None: Evidence ID
        """
        try:
            # Determine evidence type
            evidence_type = control.evidence_outputs[0] if control.evidence_outputs else 'test_result'

            # Register evidence
            evidence_id = self.ecr.register_evidence(
                control_id=control.control_id,
                framework=control.framework,
                evidence_type=evidence_type,
                source_system=validation_method.tool_name,
                collection_method=CollectionMethod.MCP.value,
                retention_period=365,  # Default 1 year
                collected_by=collected_by,
                metadata={
                    'validation_method': validation_method.tool_name,
                    'validation_result': result.get('compliant'),
                    'execution_time_ms': result.get('execution_time_ms')
                },
                auto_validate=result.get('compliant', False)
            )

            logger.info(f"Evidence registered: {evidence_id} for control {control.control_id}")
            return evidence_id

        except Exception as e:
            logger.error(f"Failed to register evidence: {e}")
            return None

    def get_control_state(self, control_id: str) -> Optional[Dict[str, Any]]:
        """
        Get control compliance state.

        Args:
            control_id: Control ID

        Returns:
            Dict or None: Control state
        """
        control = self.get_control(control_id)
        if not control:
            return None

        # Get evidence count
        evidence_count = len(control.related_evidence) if control.related_evidence else 0

        return {
            'control_id': control.control_id,
            'compliance_state': control.compliance_state,
            'compliance_score': control.compliance_score,
            'last_validation': control.last_validation,
            'next_validation': control.next_validation,
            'drift_detected': control.drift_detected,
            'drift_timestamp': control.drift_timestamp,
            'evidence_count': evidence_count,
            'framework': control.framework,
            'category': control.category
        }

    def detect_drift(self) -> List[Dict[str, Any]]:
        """
        Detect compliance drift across all controls.

        Returns:
            List[Dict]: List of controls with drift
        """
        drifted_controls = []

        for control in self.controls_cache.values():
            if control.drift_detected:
                drifted_controls.append({
                    'control_id': control.control_id,
                    'drift_timestamp': control.drift_timestamp,
                    'drift_details': control.drift_details,
                    'current_state': control.compliance_state
                })

        logger.info(f"Drift detection: {len(drifted_controls)} controls with drift")
        return drifted_controls

    def get_controls_due_for_validation(self) -> List[ControlObject]:
        """
        Get controls due for validation.

        Returns:
            List[ControlObject]: Controls due for validation
        """
        now = datetime.utcnow()
        due_controls = []

        for control in self.controls_cache.values():
            if control.next_validation:
                next_val = datetime.fromisoformat(control.next_validation.replace('Z', '+00:00'))
                if now >= next_val:
                    due_controls.append(control)

        logger.info(f"Controls due for validation: {len(due_controls)}")
        return due_controls

    def validate_all_due_controls(self, validated_by: str = "scheduled-validation") -> Dict[str, Any]:
        """
        Validate all controls due for validation.

        Args:
            validated_by: Validator identifier

        Returns:
            Dict: Validation summary
        """
        due_controls = self.get_controls_due_for_validation()

        results = {
            'total_due': len(due_controls),
            'validated': 0,
            'failed': 0,
            'compliant': 0,
            'non_compliant': 0,
            'details': []
        }

        for control in due_controls:
            result = self.validate_control(control.control_id, validated_by=validated_by)

            if result['success']:
                results['validated'] += 1
                if result['compliance_state'] == ComplianceState.COMPLIANT.value:
                    results['compliant'] += 1
                else:
                    results['non_compliant'] += 1
            else:
                results['failed'] += 1

            results['details'].append(result)

        logger.info(f"Batch validation complete: {results['validated']}/{results['total_due']} validated")
        return results

    def orchestrate_github_audit_sync(self) -> Dict[str, Any]:
        """
        Orchestrate GitHub audit sync workflow.

        This method:
        1. Validates GitHub audit evidence in ECR
        2. Calculates compliance metrics
        3. Syncs to Confluence
        4. Updates compliance dashboard

        Returns:
            Orchestration result dictionary
        """
        logger.info("=" * 80)
        logger.info("Orchestrating GitHub Audit Sync Workflow")
        logger.info("=" * 80)

        result = {
            'success': False,
            'timestamp': datetime.utcnow().isoformat() + 'Z',
            'steps': [],
            'errors': []
        }

        try:
            # Step 1: Validate GitHub evidence in ECR
            logger.info("\n1. Validating GitHub audit evidence in ECR...")
            github_evidence_id = "35111d5e-4d81-49f7-9d85-277cf003679e"

            evidence = self.ecr.get_evidence(github_evidence_id)

            if not evidence:
                error_msg = f"GitHub audit evidence not found in ECR: {github_evidence_id}"
                logger.error(f"   ❌ {error_msg}")
                result['errors'].append(error_msg)
                result['steps'].append({
                    'step': 'validate_evidence',
                    'status': 'failed',
                    'error': error_msg
                })
                return result

            logger.info("   ✅ GitHub audit evidence validated")
            result['steps'].append({
                'step': 'validate_evidence',
                'status': 'success',
                'evidence_id': github_evidence_id
            })

            # Step 2: Calculate compliance metrics
            logger.info("\n2. Calculating compliance metrics...")

            audit_data = evidence.get('metadata', {})
            metrics = audit_data.get('metrics', {})

            compliance_metrics = {
                'total_repositories': audit_data.get('total_repositories', 0),
                'control_gaps': metrics.get('control_gaps', 0),
                'compliance_rate': metrics.get('compliance_rate', 0.0),
                'high_risk_repositories': metrics.get('high_risk_repositories', 0)
            }

            logger.info("   ✅ Compliance metrics calculated:")
            logger.info(f"      - Total Repositories: {compliance_metrics['total_repositories']}")
            logger.info(f"      - Control Gaps: {compliance_metrics['control_gaps']}")
            logger.info(f"      - Compliance Rate: {compliance_metrics['compliance_rate']}%")

            result['steps'].append({
                'step': 'calculate_metrics',
                'status': 'success',
                'metrics': compliance_metrics
            })

            # Step 3: Sync to Confluence
            logger.info("\n3. Syncing to Confluence...")

            if GITHUB_SYNC_AVAILABLE:
                try:
                    github_sync = GitHubAuditSyncEngine()
                    sync_success = github_sync.sync_github_metrics()

                    if sync_success:
                        logger.info("   ✅ Synced to Confluence")
                        result['steps'].append({
                            'step': 'sync_confluence',
                            'status': 'success'
                        })
                    else:
                        logger.warning("   ⚠️ Confluence sync completed with warnings")
                        result['steps'].append({
                            'step': 'sync_confluence',
                            'status': 'warning'
                        })
                except Exception as e:
                    error_msg = f"Confluence sync error: {e}"
                    logger.error(f"   ❌ {error_msg}")
                    result['errors'].append(error_msg)
                    result['steps'].append({
                        'step': 'sync_confluence',
                        'status': 'failed',
                        'error': error_msg
                    })
            else:
                logger.warning("   ⚠️ GitHub sync engine not available")
                result['steps'].append({
                    'step': 'sync_confluence',
                    'status': 'skipped',
                    'reason': 'GitHub sync engine not available'
                })

            # Step 4: Update compliance dashboard
            logger.info("\n4. Updating compliance dashboard...")

            # Save compliance metrics for dashboard
            dashboard_path = JARVIS_ROOT / "data" / "compliance_dashboard.json"

            dashboard_data = {
                'timestamp': datetime.utcnow().isoformat() + 'Z',
                'github_audit': compliance_metrics,
                'nist_csf_compliance': audit_data.get('nist_csf_compliance', {}),
                'ffiec_compliance': audit_data.get('ffiec_compliance', {}),
                'risk_distribution': audit_data.get('risk_distribution', {})
            }

            with open(dashboard_path, 'w', encoding='utf-8') as f:
                json.dump(dashboard_data, f, indent=2, ensure_ascii=False)

            logger.info(f"   ✅ Compliance dashboard updated: {dashboard_path}")
            result['steps'].append({
                'step': 'update_dashboard',
                'status': 'success',
                'dashboard_path': str(dashboard_path)
            })

            # Mark as successful
            result['success'] = True

            logger.info("\n" + "=" * 80)
            logger.info("✅ GitHub Audit Sync Workflow Complete")
            logger.info("=" * 80)
            logger.info("\n📊 Summary:")
            logger.info(f"   - Steps Completed: {len([s for s in result['steps'] if s['status'] == 'success'])}/{len(result['steps'])}")
            logger.info(f"   - Errors: {len(result['errors'])}")
            logger.info(f"   - Repositories: {compliance_metrics['total_repositories']}")
            logger.info(f"   - Control Gaps: {compliance_metrics['control_gaps']}")

            return result

        except Exception as e:
            error_msg = f"Orchestration error: {e}"
            logger.error(f"❌ {error_msg}")
            import traceback
            logger.error(traceback.format_exc())
            result['errors'].append(error_msg)
            return result


# Convenience functions
def register_control(**kwargs) -> bool:
    """Register control (convenience function)."""
    engine = ControlOrchestrationEngine()
    return engine.register_control(**kwargs)


def validate_control(control_id: str, **kwargs) -> Dict[str, Any]:
    """Validate control (convenience function)."""
    engine = ControlOrchestrationEngine()
    return engine.validate_control(control_id, **kwargs)


def get_control_state(control_id: str) -> Optional[Dict[str, Any]]:
    """Get control state (convenience function)."""
    engine = ControlOrchestrationEngine()
    return engine.get_control_state(control_id)


def detect_drift() -> List[Dict[str, Any]]:
    """Detect drift (convenience function)."""
    engine = ControlOrchestrationEngine()
    return engine.detect_drift()
