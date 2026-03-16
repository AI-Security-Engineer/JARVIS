#!/usr/bin/env python3
"""
Evidence Control Registry (ECR) Module

This module provides CRUD operations and evidence management for the ECR database.
The ECR is the centralized evidence governance system for regulatory compliance.

Author: JARVIS Framework
Date: 2026-01-14
Compliance: NIST CSF 2.0, FFIEC, PCI DSS 4.0, OWASP Top 10:2025, OWASP ASVS, OWASP MASVS, NIST AI RMF
"""

import sqlite3
import json
import hashlib
import uuid
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from enum import Enum

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Database path
JARVIS_ROOT = Path(__file__).parent.parent
ECR_DB_PATH = JARVIS_ROOT / "data" / "ecr.db"


class ValidationStatus(Enum):
    """Evidence validation status."""
    PENDING = "pending"
    VALIDATED = "validated"
    INVALID = "invalid"
    EXPIRED = "expired"
    REJECTED = "rejected"


class CollectionMethod(Enum):
    """Evidence collection method."""
    MANUAL = "manual"
    AUTOMATED = "automated"
    MCP = "MCP"
    SCHEDULED = "scheduled"
    ON_DEMAND = "on-demand"


class Framework(Enum):
    """Regulatory frameworks."""
    NIST_CSF_2_0 = "NIST-CSF-2.0"
    FFIEC = "FFIEC"
    PCI_DSS_4_0 = "PCI-DSS-4.0"
    OWASP_2025 = "OWASP-2025"
    OWASP_ASVS = "OWASP-ASVS"
    OWASP_MASVS = "OWASP-MASVS"
    NIST_AI_RMF = "NIST-AI-RMF"
    SOC2 = "SOC2"
    ISO27001 = "ISO27001"


class EvidenceType(Enum):
    """Types of evidence."""
    CONFIG = "config"
    LOG = "log"
    REPORT = "report"
    SCREENSHOT = "screenshot"
    TICKET = "ticket"
    CODE = "code"
    TEST_RESULT = "test_result"
    POLICY = "policy"
    SCAN_RESULT = "scan_result"
    AUDIT_TRAIL = "audit_trail"


@dataclass
class EvidenceRecord:
    """Evidence record data class."""
    evidence_id: str
    control_id: str
    framework: str
    evidence_type: str
    source_system: str
    collection_method: str
    validation_status: str
    retention_period: int
    last_collected: str
    examiner_ready: bool
    evidence_location: Optional[str] = None
    evidence_hash: Optional[str] = None
    collected_by: Optional[str] = None
    validation_timestamp: Optional[str] = None
    related_controls: Optional[List[str]] = None
    metadata: Optional[Dict[str, Any]] = None
    validation_notes: Optional[str] = None
    expiration_date: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None


class EvidenceControlRegistry:
    """Evidence Control Registry manager."""

    def __init__(self, db_path: Optional[Path] = None):
        """
        Initialize ECR manager.

        Args:
            db_path: Optional custom database path
        """
        self.db_path = db_path or ECR_DB_PATH
        self._ensure_database()

    def _ensure_database(self) -> None:
        """Ensure database exists and is initialized."""
        if not self.db_path.exists():
            logger.error(f"ECR database not found at: {self.db_path}")
            logger.info("Please run: python3 Automation/init_ecr_database.py")
            raise FileNotFoundError(f"ECR database not initialized: {self.db_path}")

    def _get_connection(self) -> sqlite3.Connection:
        """Get database connection."""
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return conn

    def _calculate_evidence_hash(self, evidence_location: str) -> Optional[str]:
        """
        Calculate SHA-256 hash of evidence file.

        Args:
            evidence_location: Path to evidence file

        Returns:
            str: SHA-256 hash or None if file not accessible
        """
        try:
            if evidence_location.startswith(('http://', 'https://')):
                # For URLs, hash the URL itself
                return hashlib.sha256(evidence_location.encode()).hexdigest()

            # For file paths, hash the file content
            path = Path(evidence_location)
            if path.exists():
                return hashlib.sha256(path.read_bytes()).hexdigest()

            return None
        except Exception as e:
            logger.warning(f"Could not calculate evidence hash: {e}")
            return None

    def _calculate_expiration_date(self, last_collected: str, retention_period: int) -> str:
        """
        Calculate evidence expiration date.

        Args:
            last_collected: ISO 8601 timestamp
            retention_period: Retention period in days

        Returns:
            str: ISO 8601 expiration date
        """
        collected_dt = datetime.fromisoformat(last_collected.replace('Z', '+00:00'))
        expiration_dt = collected_dt + timedelta(days=retention_period)
        return expiration_dt.isoformat()

    def register_evidence(
        self,
        control_id: str,
        framework: str,
        evidence_type: str,
        source_system: str,
        collection_method: str,
        retention_period: int,
        evidence_location: Optional[str] = None,
        collected_by: Optional[str] = None,
        related_controls: Optional[List[str]] = None,
        metadata: Optional[Dict[str, Any]] = None,
        validation_notes: Optional[str] = None,
        auto_validate: bool = False
    ) -> str:
        """
        Register new evidence in ECR.

        Args:
            control_id: Control identifier
            framework: Regulatory framework
            evidence_type: Type of evidence
            source_system: Source system
            collection_method: Collection method
            retention_period: Retention period in days
            evidence_location: Optional evidence location
            collected_by: Optional collector identifier
            related_controls: Optional related control IDs
            metadata: Optional metadata dictionary
            validation_notes: Optional validation notes
            auto_validate: Auto-validate evidence

        Returns:
            str: Evidence ID (UUID)
        """
        evidence_id = str(uuid.uuid4())
        now = datetime.utcnow().isoformat() + 'Z'

        # Calculate evidence hash if location provided
        evidence_hash = None
        if evidence_location:
            evidence_hash = self._calculate_evidence_hash(evidence_location)

        # Calculate expiration date
        expiration_date = self._calculate_expiration_date(now, retention_period)

        # Validation status
        validation_status = ValidationStatus.VALIDATED.value if auto_validate else ValidationStatus.PENDING.value
        validation_timestamp = now if auto_validate else None

        # Prepare data
        related_controls_json = json.dumps(related_controls) if related_controls else None
        metadata_json = json.dumps(metadata) if metadata else None

        conn = self._get_connection()
        cursor = conn.cursor()

        try:
            # Insert evidence record
            cursor.execute("""
                INSERT INTO evidence_registry (
                    evidence_id, control_id, framework, evidence_type,
                    source_system, collection_method, validation_status,
                    retention_period, last_collected, examiner_ready,
                    evidence_location, evidence_hash, collected_by,
                    validation_timestamp, related_controls, metadata,
                    validation_notes, expiration_date, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                evidence_id, control_id, framework, evidence_type,
                source_system, collection_method, validation_status,
                retention_period, now, 1 if auto_validate else 0,
                evidence_location, evidence_hash, collected_by,
                validation_timestamp, related_controls_json, metadata_json,
                validation_notes, expiration_date, now, now
            ))

            # Log audit trail
            cursor.execute("""
                INSERT INTO evidence_audit_log (
                    evidence_id, action, changed_by, change_timestamp, new_values
                ) VALUES (?, ?, ?, ?, ?)
            """, (
                evidence_id, 'created', collected_by or 'system', now,
                json.dumps({'control_id': control_id, 'framework': framework})
            ))

            conn.commit()
            logger.info(f"Evidence registered: {evidence_id} for control {control_id}")
            return evidence_id

        except Exception as e:
            conn.rollback()
            logger.error(f"Failed to register evidence: {e}")
            raise
        finally:
            conn.close()

    def get_evidence(self, evidence_id: str) -> Optional[Dict[str, Any]]:
        """
        Get evidence record by ID.

        Args:
            evidence_id: Evidence ID

        Returns:
            Dict or None: Evidence record
        """
        conn = self._get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                SELECT * FROM evidence_registry WHERE evidence_id = ?
            """, (evidence_id,))

            row = cursor.fetchone()
            if not row:
                return None

            # Convert to dict
            evidence = dict(row)

            # Parse JSON fields
            if evidence.get('related_controls'):
                evidence['related_controls'] = json.loads(evidence['related_controls'])
            if evidence.get('metadata'):
                evidence['metadata'] = json.loads(evidence['metadata'])

            # Convert examiner_ready to boolean
            evidence['examiner_ready'] = bool(evidence['examiner_ready'])

            return evidence

        finally:
            conn.close()

    def query_evidence(
        self,
        control_id: Optional[str] = None,
        framework: Optional[str] = None,
        evidence_type: Optional[str] = None,
        validation_status: Optional[str] = None,
        examiner_ready: Optional[bool] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """
        Query evidence records with filters.

        Args:
            control_id: Optional control ID filter
            framework: Optional framework filter
            evidence_type: Optional evidence type filter
            validation_status: Optional validation status filter
            examiner_ready: Optional examiner ready filter
            limit: Maximum results
            offset: Results offset

        Returns:
            List[Dict]: List of evidence records
        """
        conn = self._get_connection()
        cursor = conn.cursor()

        try:
            # Build query
            query = "SELECT * FROM evidence_registry WHERE 1=1"
            params = []

            if control_id:
                query += " AND control_id = ?"
                params.append(control_id)

            if framework:
                query += " AND framework = ?"
                params.append(framework)

            if evidence_type:
                query += " AND evidence_type = ?"
                params.append(evidence_type)

            if validation_status:
                query += " AND validation_status = ?"
                params.append(validation_status)

            if examiner_ready is not None:
                query += " AND examiner_ready = ?"
                params.append(1 if examiner_ready else 0)

            query += " ORDER BY last_collected DESC LIMIT ? OFFSET ?"
            params.extend([limit, offset])

            cursor.execute(query, params)
            rows = cursor.fetchall()

            # Convert to list of dicts
            evidence_list = []
            for row in rows:
                evidence = dict(row)

                # Parse JSON fields
                if evidence.get('related_controls'):
                    evidence['related_controls'] = json.loads(evidence['related_controls'])
                if evidence.get('metadata'):
                    evidence['metadata'] = json.loads(evidence['metadata'])

                # Convert examiner_ready to boolean
                evidence['examiner_ready'] = bool(evidence['examiner_ready'])

                evidence_list.append(evidence)

            return evidence_list

        finally:
            conn.close()

    def validate_evidence(
        self,
        evidence_id: str,
        validated_by: str,
        validation_notes: Optional[str] = None,
        examiner_ready: bool = True
    ) -> bool:
        """
        Validate evidence record.

        Args:
            evidence_id: Evidence ID
            validated_by: Validator identifier
            validation_notes: Optional validation notes
            examiner_ready: Mark as examiner ready

        Returns:
            bool: Success status
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        now = datetime.utcnow().isoformat() + 'Z'

        try:
            # Update evidence record
            cursor.execute("""
                UPDATE evidence_registry
                SET validation_status = ?,
                    validation_timestamp = ?,
                    validation_notes = ?,
                    examiner_ready = ?,
                    updated_at = ?
                WHERE evidence_id = ?
            """, (
                ValidationStatus.VALIDATED.value,
                now,
                validation_notes,
                1 if examiner_ready else 0,
                now,
                evidence_id
            ))

            if cursor.rowcount == 0:
                logger.warning(f"Evidence not found: {evidence_id}")
                return False

            # Log audit trail
            cursor.execute("""
                INSERT INTO evidence_audit_log (
                    evidence_id, action, changed_by, change_timestamp, notes
                ) VALUES (?, ?, ?, ?, ?)
            """, (
                evidence_id, 'validated', validated_by, now, validation_notes
            ))

            conn.commit()
            logger.info(f"Evidence validated: {evidence_id}")
            return True

        except Exception as e:
            conn.rollback()
            logger.error(f"Failed to validate evidence: {e}")
            raise
        finally:
            conn.close()

    def trace_evidence(self, control_id: str) -> Tuple[List[Dict[str, Any]], float]:
        """
        Trace all evidence for a control (audit trail).

        Args:
            control_id: Control ID

        Returns:
            Tuple[List[Dict], float]: Evidence list and trace time in seconds
        """
        start_time = datetime.utcnow()

        evidence_list = self.query_evidence(control_id=control_id, limit=1000)

        end_time = datetime.utcnow()
        trace_time = (end_time - start_time).total_seconds()

        logger.info(f"Evidence trace for {control_id}: {len(evidence_list)} records in {trace_time:.3f}s")

        return evidence_list, trace_time

    def check_expired_evidence(self) -> List[Dict[str, Any]]:
        """
        Check for expired evidence.

        Returns:
            List[Dict]: List of expired evidence records
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        now = datetime.utcnow().isoformat() + 'Z'

        try:
            cursor.execute("""
                SELECT * FROM evidence_registry
                WHERE expiration_date < ?
                AND validation_status != 'expired'
                ORDER BY expiration_date
            """, (now,))

            rows = cursor.fetchall()
            expired_list = [dict(row) for row in rows]

            logger.info(f"Found {len(expired_list)} expired evidence records")
            return expired_list

        finally:
            conn.close()

    def mark_evidence_expired(self, evidence_id: str) -> bool:
        """
        Mark evidence as expired.

        Args:
            evidence_id: Evidence ID

        Returns:
            bool: Success status
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        now = datetime.utcnow().isoformat() + 'Z'

        try:
            cursor.execute("""
                UPDATE evidence_registry
                SET validation_status = ?,
                    examiner_ready = 0,
                    updated_at = ?
                WHERE evidence_id = ?
            """, (ValidationStatus.EXPIRED.value, now, evidence_id))

            if cursor.rowcount == 0:
                return False

            # Log audit trail
            cursor.execute("""
                INSERT INTO evidence_audit_log (
                    evidence_id, action, changed_by, change_timestamp
                ) VALUES (?, ?, ?, ?)
            """, (evidence_id, 'expired', 'system', now))

            conn.commit()
            logger.info(f"Evidence marked expired: {evidence_id}")
            return True

        except Exception as e:
            conn.rollback()
            logger.error(f"Failed to mark evidence expired: {e}")
            raise
        finally:
            conn.close()

    def get_audit_trail(self, evidence_id: str) -> List[Dict[str, Any]]:
        """
        Get audit trail for evidence.

        Args:
            evidence_id: Evidence ID

        Returns:
            List[Dict]: Audit trail records
        """
        conn = self._get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                SELECT * FROM evidence_audit_log
                WHERE evidence_id = ?
                ORDER BY change_timestamp DESC
            """, (evidence_id,))

            rows = cursor.fetchall()
            return [dict(row) for row in rows]

        finally:
            conn.close()


# Convenience functions
def register_evidence(**kwargs) -> str:
    """Register evidence (convenience function)."""
    ecr = EvidenceControlRegistry()
    return ecr.register_evidence(**kwargs)


def get_evidence(evidence_id: str) -> Optional[Dict[str, Any]]:
    """Get evidence (convenience function)."""
    ecr = EvidenceControlRegistry()
    return ecr.get_evidence(evidence_id)


def query_evidence(**kwargs) -> List[Dict[str, Any]]:
    """Query evidence (convenience function)."""
    ecr = EvidenceControlRegistry()
    return ecr.query_evidence(**kwargs)


def validate_evidence(evidence_id: str, validated_by: str, **kwargs) -> bool:
    """Validate evidence (convenience function)."""
    ecr = EvidenceControlRegistry()
    return ecr.validate_evidence(evidence_id, validated_by, **kwargs)


def trace_evidence(control_id: str) -> Tuple[List[Dict[str, Any]], float]:
    """Trace evidence (convenience function)."""
    ecr = EvidenceControlRegistry()
    return ecr.trace_evidence(control_id)
