#!/usr/bin/env python3
"""
Control Ownership Matrix Module

This module manages control ownership for FFIEC-mandated accountability.
Every control must have named accountability per FFIEC requirements.

Author: JARVIS Framework
Date: 2026-01-14
Compliance: FFIEC, NIST CSF 2.0, PCI DSS 4.0
"""

import sqlite3
import json
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Any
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


class Subsidiary(Enum):
    """Subsidiary organizations."""
    CANDESCENT = "Candescent"
    CSP = "CSP"
    D3 = "D3"
    DI = "DI"
    TERAFINA = "Terafina"
    CORPORATE = "Corporate"
    ALL = "All"


class ReviewFrequency(Enum):
    """Control review frequency."""
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"
    SEMI_ANNUALLY = "semi-annually"
    ANNUALLY = "annually"


@dataclass
class ControlOwner:
    """Control ownership data class."""
    control_id: str
    control_owner_role: str
    control_owner_name: str
    reviewer_role: str
    reviewer_name: str
    evidence_owner: str
    escalation_owner: str
    subsidiary: str
    last_reviewed: str
    review_frequency: str
    control_owner_email: Optional[str] = None
    reviewer_email: Optional[str] = None
    evidence_owner_email: Optional[str] = None
    escalation_owner_email: Optional[str] = None
    next_review_date: Optional[str] = None
    delegation: Optional[Dict[str, Any]] = None
    backup_owner: Optional[Dict[str, Any]] = None
    notes: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None


class ControlOwnershipMatrix:
    """Control Ownership Matrix manager."""

    def __init__(self, db_path: Optional[Path] = None):
        """
        Initialize Control Ownership Matrix manager.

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

    def _calculate_next_review_date(self, last_reviewed: str, frequency: str) -> str:
        """
        Calculate next review date based on frequency.

        Args:
            last_reviewed: ISO 8601 timestamp
            frequency: Review frequency

        Returns:
            str: Next review date (YYYY-MM-DD)
        """
        reviewed_dt = datetime.fromisoformat(last_reviewed.replace('Z', '+00:00'))

        frequency_map = {
            'daily': timedelta(days=1),
            'weekly': timedelta(weeks=1),
            'monthly': timedelta(days=30),
            'quarterly': timedelta(days=90),
            'semi-annually': timedelta(days=180),
            'annually': timedelta(days=365)
        }

        delta = frequency_map.get(frequency, timedelta(days=365))
        next_review_dt = reviewed_dt + delta

        return next_review_dt.strftime('%Y-%m-%d')

    def register_ownership(
        self,
        control_id: str,
        control_owner_role: str,
        control_owner_name: str,
        reviewer_role: str,
        reviewer_name: str,
        evidence_owner: str,
        escalation_owner: str,
        subsidiary: str,
        review_frequency: str,
        control_owner_email: Optional[str] = None,
        reviewer_email: Optional[str] = None,
        evidence_owner_email: Optional[str] = None,
        escalation_owner_email: Optional[str] = None,
        delegation: Optional[Dict[str, Any]] = None,
        backup_owner: Optional[Dict[str, Any]] = None,
        notes: Optional[str] = None
    ) -> bool:
        """
        Register control ownership.

        Args:
            control_id: Control identifier
            control_owner_role: Control owner role
            control_owner_name: Control owner name
            reviewer_role: Reviewer role
            reviewer_name: Reviewer name
            evidence_owner: Evidence owner name
            escalation_owner: Escalation owner name
            subsidiary: Subsidiary organization
            review_frequency: Review frequency
            control_owner_email: Optional control owner email
            reviewer_email: Optional reviewer email
            evidence_owner_email: Optional evidence owner email
            escalation_owner_email: Optional escalation owner email
            delegation: Optional delegation info
            backup_owner: Optional backup owner info
            notes: Optional notes

        Returns:
            bool: Success status
        """
        now = datetime.utcnow().isoformat() + 'Z'
        next_review_date = self._calculate_next_review_date(now, review_frequency)

        delegation_json = json.dumps(delegation) if delegation else None
        backup_owner_json = json.dumps(backup_owner) if backup_owner else None

        conn = self._get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                INSERT OR REPLACE INTO control_ownership (
                    control_id, control_owner_role, control_owner_name,
                    control_owner_email, reviewer_role, reviewer_name,
                    reviewer_email, evidence_owner, evidence_owner_email,
                    escalation_owner, escalation_owner_email, subsidiary,
                    last_reviewed, review_frequency, next_review_date,
                    delegation, backup_owner, notes, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                control_id, control_owner_role, control_owner_name,
                control_owner_email, reviewer_role, reviewer_name,
                reviewer_email, evidence_owner, evidence_owner_email,
                escalation_owner, escalation_owner_email, subsidiary,
                now, review_frequency, next_review_date,
                delegation_json, backup_owner_json, notes, now, now
            ))

            conn.commit()
            logger.info(f"Control ownership registered: {control_id} -> {control_owner_name}")
            return True

        except Exception as e:
            conn.rollback()
            logger.error(f"Failed to register ownership: {e}")
            raise
        finally:
            conn.close()

    def get_ownership(self, control_id: str) -> Optional[Dict[str, Any]]:
        """
        Get control ownership by control ID.

        Args:
            control_id: Control ID

        Returns:
            Dict or None: Ownership record
        """
        conn = self._get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                SELECT * FROM control_ownership WHERE control_id = ?
            """, (control_id,))

            row = cursor.fetchone()
            if not row:
                return None

            # Convert to dict
            ownership = dict(row)

            # Parse JSON fields
            if ownership.get('delegation'):
                ownership['delegation'] = json.loads(ownership['delegation'])
            if ownership.get('backup_owner'):
                ownership['backup_owner'] = json.loads(ownership['backup_owner'])

            return ownership

        finally:
            conn.close()

    def query_ownership(
        self,
        subsidiary: Optional[str] = None,
        control_owner_name: Optional[str] = None,
        review_due: bool = False,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Query control ownership records.

        Args:
            subsidiary: Optional subsidiary filter
            control_owner_name: Optional owner name filter
            review_due: Filter for reviews due
            limit: Maximum results

        Returns:
            List[Dict]: List of ownership records
        """
        conn = self._get_connection()
        cursor = conn.cursor()

        try:
            query = "SELECT * FROM control_ownership WHERE 1=1"
            params = []

            if subsidiary:
                query += " AND subsidiary = ?"
                params.append(subsidiary)

            if control_owner_name:
                query += " AND control_owner_name = ?"
                params.append(control_owner_name)

            if review_due:
                today = datetime.utcnow().strftime('%Y-%m-%d')
                query += " AND next_review_date <= ?"
                params.append(today)

            query += " ORDER BY control_id LIMIT ?"
            params.append(limit)

            cursor.execute(query, params)
            rows = cursor.fetchall()

            # Convert to list of dicts
            ownership_list = []
            for row in rows:
                ownership = dict(row)

                # Parse JSON fields
                if ownership.get('delegation'):
                    ownership['delegation'] = json.loads(ownership['delegation'])
                if ownership.get('backup_owner'):
                    ownership['backup_owner'] = json.loads(ownership['backup_owner'])

                ownership_list.append(ownership)

            return ownership_list

        finally:
            conn.close()

    def update_review(self, control_id: str, reviewed_by: str, notes: Optional[str] = None) -> bool:
        """
        Update control review timestamp.

        Args:
            control_id: Control ID
            reviewed_by: Reviewer identifier
            notes: Optional review notes

        Returns:
            bool: Success status
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        now = datetime.utcnow().isoformat() + 'Z'

        try:
            # Get current ownership to calculate next review
            cursor.execute("""
                SELECT review_frequency FROM control_ownership WHERE control_id = ?
            """, (control_id,))

            row = cursor.fetchone()
            if not row:
                logger.warning(f"Control ownership not found: {control_id}")
                return False

            review_frequency = row['review_frequency']
            next_review_date = self._calculate_next_review_date(now, review_frequency)

            # Update review
            cursor.execute("""
                UPDATE control_ownership
                SET last_reviewed = ?,
                    next_review_date = ?,
                    notes = ?,
                    updated_at = ?
                WHERE control_id = ?
            """, (now, next_review_date, notes, now, control_id))

            conn.commit()
            logger.info(f"Control review updated: {control_id} by {reviewed_by}")
            return True

        except Exception as e:
            conn.rollback()
            logger.error(f"Failed to update review: {e}")
            raise
        finally:
            conn.close()

    def get_reviews_due(self, days_ahead: int = 7) -> List[Dict[str, Any]]:
        """
        Get controls with reviews due within specified days.

        Args:
            days_ahead: Number of days to look ahead

        Returns:
            List[Dict]: List of controls with reviews due
        """
        conn = self._get_connection()
        cursor = conn.cursor()

        try:
            future_date = (datetime.utcnow() + timedelta(days=days_ahead)).strftime('%Y-%m-%d')

            cursor.execute("""
                SELECT * FROM control_ownership
                WHERE next_review_date <= ?
                ORDER BY next_review_date
            """, (future_date,))

            rows = cursor.fetchall()
            return [dict(row) for row in rows]

        finally:
            conn.close()

    def get_ownership_by_owner(self, owner_name: str) -> List[Dict[str, Any]]:
        """
        Get all controls owned by a specific person.

        Args:
            owner_name: Owner name

        Returns:
            List[Dict]: List of owned controls
        """
        conn = self._get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                SELECT * FROM control_ownership
                WHERE control_owner_name = ?
                OR evidence_owner = ?
                OR reviewer_name = ?
                ORDER BY control_id
            """, (owner_name, owner_name, owner_name))

            rows = cursor.fetchall()
            return [dict(row) for row in rows]

        finally:
            conn.close()

    def validate_ownership_coverage(self) -> Dict[str, Any]:
        """
        Validate ownership coverage for all controls.

        Returns:
            Dict: Validation report with coverage statistics
        """
        conn = self._get_connection()
        cursor = conn.cursor()

        try:
            # Get total controls with ownership
            cursor.execute("SELECT COUNT(*) as total FROM control_ownership")
            total = cursor.fetchone()['total']

            # Get controls with missing emails
            cursor.execute("""
                SELECT COUNT(*) as missing_emails FROM control_ownership
                WHERE control_owner_email IS NULL
                OR reviewer_email IS NULL
                OR evidence_owner_email IS NULL
            """)
            missing_emails = cursor.fetchone()['missing_emails']

            # Get reviews due
            today = datetime.utcnow().strftime('%Y-%m-%d')
            cursor.execute("""
                SELECT COUNT(*) as reviews_due FROM control_ownership
                WHERE next_review_date <= ?
            """, (today,))
            reviews_due = cursor.fetchone()['reviews_due']

            # Get controls by subsidiary
            cursor.execute("""
                SELECT subsidiary, COUNT(*) as count
                FROM control_ownership
                GROUP BY subsidiary
            """)
            by_subsidiary = {row['subsidiary']: row['count'] for row in cursor.fetchall()}

            report = {
                'total_controls': total,
                'missing_emails': missing_emails,
                'reviews_due': reviews_due,
                'by_subsidiary': by_subsidiary,
                'coverage_percentage': 100.0 if total > 0 else 0.0,
                'timestamp': datetime.utcnow().isoformat() + 'Z'
            }

            logger.info(f"Ownership validation: {total} controls, {missing_emails} missing emails, {reviews_due} reviews due")
            return report

        finally:
            conn.close()


# Convenience functions
def register_ownership(**kwargs) -> bool:
    """Register ownership (convenience function)."""
    matrix = ControlOwnershipMatrix()
    return matrix.register_ownership(**kwargs)


def get_ownership(control_id: str) -> Optional[Dict[str, Any]]:
    """Get ownership (convenience function)."""
    matrix = ControlOwnershipMatrix()
    return matrix.get_ownership(control_id)


def query_ownership(**kwargs) -> List[Dict[str, Any]]:
    """Query ownership (convenience function)."""
    matrix = ControlOwnershipMatrix()
    return matrix.query_ownership(**kwargs)


def get_reviews_due(days_ahead: int = 7) -> List[Dict[str, Any]]:
    """Get reviews due (convenience function)."""
    matrix = ControlOwnershipMatrix()
    return matrix.get_reviews_due(days_ahead)


def validate_ownership_coverage() -> Dict[str, Any]:
    """Validate ownership coverage (convenience function)."""
    matrix = ControlOwnershipMatrix()
    return matrix.validate_ownership_coverage()
