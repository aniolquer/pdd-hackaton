# src/database.py
import sqlite3
import os
import json
from datetime import datetime
from typing import List, Dict, Any, Optional, Union

# Configuration
DB_FOLDER = "data"
DB_FILE = "applications.db"
DB_PATH = os.path.join(DB_FOLDER, DB_FILE)

def get_connection() -> sqlite3.Connection:
    """
    Establishes a connection to the SQLite database.
    Sets the row_factory to sqlite3.Row for dict-like access.
    """
    # Ensure the data directory exists
    if not os.path.exists(DB_FOLDER):
        os.makedirs(DB_FOLDER)
        
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    # Enable foreign key constraints
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def init_db() -> None:
    """
    Initializes the database with required tables and indexes.
    Uses CREATE TABLE IF NOT EXISTS for idempotency.
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        
        # Create Applicants Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS applicants (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                unit_number TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'PENDING',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)
        
        # Create Logs Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT NOT NULL,
                action TEXT NOT NULL,
                metadata TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (email) REFERENCES applicants(email)
            );
        """)
        
        # Create Indexes for performance
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_applicants_email ON applicants(email);")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_logs_email ON logs(email);")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_logs_timestamp ON logs(timestamp);")
        
        conn.commit()
    except sqlite3.Error as e:
        conn.rollback()
        raise RuntimeError(f"Failed to initialize database: {e}")
    finally:
        conn.close()

def execute_query(query: str, params: tuple = ()) -> List[sqlite3.Row]:
    """
    Executes a raw SQL query safely using parameters.
    Returns a list of Row objects for SELECT queries.
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(query, params)
        
        if query.strip().upper().startswith("SELECT"):
            results = cursor.fetchall()
            return results
        else:
            conn.commit()
            return []
    except sqlite3.Error as e:
        conn.rollback()
        raise RuntimeError(f"Database query failed: {e}")
    finally:
        conn.close()

def insert_applicant(full_name: str, email: str, unit_number: str) -> int:
    """
    Inserts a new applicant into the database.
    Returns the auto-generated applicant_id.
    Raises ValueError if email already exists.
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO applicants (full_name, email, unit_number, status, created_at, updated_at)
            VALUES (?, ?, ?, 'PENDING', ?, ?)
            """,
            (full_name, email, unit_number, datetime.now(), datetime.now())
        )
        conn.commit()
        return cursor.lastrowid
    except sqlite3.IntegrityError:
        conn.rollback()
        raise ValueError(f"Applicant with email {email} already exists.")
    except sqlite3.Error as e:
        conn.rollback()
        raise RuntimeError(f"Failed to insert applicant: {e}")
    finally:
        conn.close()

def update_status(email: str, status: str) -> None:
    """
    Updates the status of an applicant identified by email.
    Also updates the updated_at timestamp.
    Valid statuses: PENDING, SOLICITED, DOCUMENT_RECEIVED, APPROVED, REJECTED
    """
    valid_statuses = {'PENDING', 'SOLICITED', 'DOCUMENT_RECEIVED', 'APPROVED', 'REJECTED'}
    if status not in valid_statuses:
        raise ValueError(f"Invalid status: {status}. Must be one of {valid_statuses}")

    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE applicants 
            SET status = ?, updated_at = ?
            WHERE email = ?
            """,
            (status, datetime.now(), email)
        )
        if cursor.rowcount == 0:
            raise ValueError(f"No applicant found with email {email}")
        conn.commit()
    except sqlite3.Error as e:
        conn.rollback()
        raise RuntimeError(f"Failed to update status: {e}")
    finally:
        conn.close()

def log_action(email: str, action: str, metadata: Dict[str, Any]) -> None:
    """
    Logs an action performed on or by an applicant.
    Metadata is serialized to JSON.
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        json_metadata = json.dumps(metadata)
        cursor.execute(
            """
            INSERT INTO logs (email, action, metadata, timestamp)
            VALUES (?, ?, ?, ?)
            """,
            (email, action, json_metadata, datetime.now())
        )
        conn.commit()
    except sqlite3.Error as e:
        conn.rollback()
        raise RuntimeError(f"Failed to log action: {e}")
    finally:
        conn.close()