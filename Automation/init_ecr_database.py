#!/usr/bin/env python3
"""
Evidence Control Registry (ECR) Database Initialization

This script initializes the SQLite database for the Evidence Control Registry (ECR).
The ECR is the centralized evidence governance system for regulatory compliance.

Author: JARVIS Framework
Date: 2026-01-14
Compliance: NIST CSF 2.0, FFIEC, PCI DSS 4.0, OWASP Top 10:2025, NIST AI RMF
"""

import sqlite3
import sys
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Database path
JARVIS_ROOT = Path(__file__).parent.parent
DATA_DIR = JARVIS_ROOT / "data"
ECR_DB_PATH = DATA_DIR / "ecr.db"


def create_database_directory() -> None:
    """Create data directory if it doesn't exist."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    logger.info(f"Data directory ensured: {DATA_DIR}")


def initialize_ecr_database(db_path: Optional[Path] = None) -> sqlite3.Connection:
    """
    Initialize the Evidence Control Registry database.

    Args:
        db_path: Optional custom database path. Defaults to ECR_DB_PATH.

    Returns:
        sqlite3.Connection: Database connection object
    """
    if db_path is None:
        db_path = ECR_DB_PATH

    logger.info(f"Initializing ECR database at: {db_path}")

    # Create connection
    conn = sqlite3.connect(str(db_path))
    cursor = conn.cursor()

    # Enable foreign keys
    cursor.execute("PRAGMA foreign_keys = ON")

    # Create evidence_registry table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS evidence_registry (
            evidence_id TEXT PRIMARY KEY,
            control_id TEXT NOT NULL,
            framework TEXT NOT NULL,
            evidence_type TEXT NOT NULL,
            source_system TEXT NOT NULL,
            collection_method TEXT NOT NULL,
            validation_status TEXT NOT NULL,
            retention_period INTEGER NOT NULL,
            last_collected TEXT NOT NULL,
            examiner_ready INTEGER NOT NULL,
            evidence_location TEXT,
            evidence_hash TEXT,
            collected_by TEXT,
            validation_timestamp TEXT,
            related_controls TEXT,
            metadata TEXT,
            validation_notes TEXT,
            expiration_date TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            CHECK (validation_status IN ('pending', 'validated', 'invalid', 'expired', 'rejected')),
            CHECK (collection_method IN ('manual', 'automated', 'MCP', 'scheduled', 'on-demand')),
            CHECK (framework IN ('NIST-CSF-2.0', 'FFIEC', 'PCI-DSS-4.0', 'OWASP-2025', 'OWASP-ASVS', 'OWASP-MASVS', 'NIST-AI-RMF', 'SOC2', 'ISO27001')),
            CHECK (evidence_type IN ('config', 'log', 'report', 'screenshot', 'ticket', 'code', 'test_result', 'policy', 'scan_result', 'audit_trail')),
            CHECK (examiner_ready IN (0, 1))
        )
    """)

    # Create indexes for performance
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_control_id
        ON evidence_registry(control_id)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_framework
        ON evidence_registry(framework)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_validation_status
        ON evidence_registry(validation_status)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_examiner_ready
        ON evidence_registry(examiner_ready)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_last_collected
        ON evidence_registry(last_collected)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_expiration_date
        ON evidence_registry(expiration_date)
    """)

    # Create evidence_audit_log table for immutable audit trail
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS evidence_audit_log (
            audit_id INTEGER PRIMARY KEY AUTOINCREMENT,
            evidence_id TEXT NOT NULL,
            action TEXT NOT NULL,
            changed_by TEXT NOT NULL,
            change_timestamp TEXT NOT NULL,
            old_values TEXT,
            new_values TEXT,
            notes TEXT,
            CHECK (action IN ('created', 'updated', 'validated', 'invalidated', 'expired', 'deleted'))
        )
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_audit_evidence_id
        ON evidence_audit_log(evidence_id)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_audit_timestamp
        ON evidence_audit_log(change_timestamp)
    """)

    # Create control_ownership table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS control_ownership (
            control_id TEXT PRIMARY KEY,
            control_owner_role TEXT NOT NULL,
            control_owner_name TEXT NOT NULL,
            control_owner_email TEXT,
            reviewer_role TEXT NOT NULL,
            reviewer_name TEXT NOT NULL,
            reviewer_email TEXT,
            evidence_owner TEXT NOT NULL,
            evidence_owner_email TEXT,
            escalation_owner TEXT NOT NULL,
            escalation_owner_email TEXT,
            subsidiary TEXT NOT NULL,
            last_reviewed TEXT NOT NULL,
            review_frequency TEXT NOT NULL,
            next_review_date TEXT,
            delegation TEXT,
            backup_owner TEXT,
            notes TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            CHECK (subsidiary IN ('Candescent', 'CSP', 'D3', 'DI', 'Terafina', 'Corporate', 'All')),
            CHECK (review_frequency IN ('daily', 'weekly', 'monthly', 'quarterly', 'semi-annually', 'annually'))
        )
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_ownership_subsidiary
        ON control_ownership(subsidiary)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_ownership_next_review
        ON control_ownership(next_review_date)
    """)

    # Create database metadata table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS database_metadata (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
    """)

    # Insert database version and initialization metadata
    now = datetime.utcnow().isoformat() + 'Z'
    cursor.execute("""
        INSERT OR REPLACE INTO database_metadata (key, value, updated_at)
        VALUES (?, ?, ?)
    """, ('version', '1.0.0', now))

    cursor.execute("""
        INSERT OR REPLACE INTO database_metadata (key, value, updated_at)
        VALUES (?, ?, ?)
    """, ('initialized_at', now, now))

    cursor.execute("""
        INSERT OR REPLACE INTO database_metadata (key, value, updated_at)
        VALUES (?, ?, ?)
    """, ('schema_version', '1.0.0', now))

    # Commit changes
    conn.commit()

    logger.info("ECR database initialized successfully")
    logger.info("Tables created: evidence_registry, evidence_audit_log, control_ownership, database_metadata")
    logger.info("Indexes created for performance optimization")

    return conn


def verify_database(conn: sqlite3.Connection) -> bool:
    """
    Verify database schema and integrity.

    Args:
        conn: Database connection

    Returns:
        bool: True if database is valid, False otherwise
    """
    cursor = conn.cursor()

    try:
        # Check tables exist
        cursor.execute("""
            SELECT name FROM sqlite_master
            WHERE type='table'
            ORDER BY name
        """)
        tables = [row[0] for row in cursor.fetchall()]

        required_tables = [
            'evidence_registry',
            'evidence_audit_log',
            'control_ownership',
            'database_metadata'
        ]

        for table in required_tables:
            if table not in tables:
                logger.error(f"Required table missing: {table}")
                return False

        logger.info(f"All required tables present: {', '.join(required_tables)}")

        # Check indexes exist
        cursor.execute("""
            SELECT name FROM sqlite_master
            WHERE type='index'
            ORDER BY name
        """)
        indexes = [row[0] for row in cursor.fetchall()]
        logger.info(f"Indexes created: {len(indexes)}")

        # Verify database metadata
        cursor.execute("SELECT key, value FROM database_metadata")
        metadata = dict(cursor.fetchall())
        logger.info(f"Database metadata: {json.dumps(metadata, indent=2)}")

        # Run integrity check
        cursor.execute("PRAGMA integrity_check")
        integrity = cursor.fetchone()[0]

        if integrity != 'ok':
            logger.error(f"Database integrity check failed: {integrity}")
            return False

        logger.info("Database integrity check passed")
        return True

    except Exception as e:
        logger.error(f"Database verification failed: {e}")
        return False


def main():
    """Main function to initialize ECR database."""
    try:
        # Create data directory
        create_database_directory()

        # Check if database already exists
        if ECR_DB_PATH.exists():
            logger.warning(f"Database already exists at: {ECR_DB_PATH}")
            response = input("Do you want to reinitialize? This will NOT delete existing data. (y/N): ")
            if response.lower() != 'y':
                logger.info("Database initialization cancelled")
                return 0

        # Initialize database
        conn = initialize_ecr_database()

        # Verify database
        if verify_database(conn):
            logger.info("✅ ECR database initialization complete and verified")
            logger.info(f"📁 Database location: {ECR_DB_PATH}")
            logger.info(f"📊 Database size: {ECR_DB_PATH.stat().st_size} bytes")
            return 0
        else:
            logger.error("❌ Database verification failed")
            return 1

    except Exception as e:
        logger.error(f"❌ Database initialization failed: {e}", exc_info=True)
        return 1
    finally:
        if 'conn' in locals():
            conn.close()


if __name__ == "__main__":
    sys.exit(main())
