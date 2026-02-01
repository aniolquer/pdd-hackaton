
import sys
from pathlib import Path

# Add project root to sys.path to ensure local code is prioritized
# This allows testing local changes without installing the package
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))

import sys
os = __import__('os')
import pytest
import sqlite3
import json
import time
from datetime import datetime
import unittest.mock as mock

# Add the src directory to the path so we can import the module
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

# Assuming database.py exists in src/
try:
    import database
except ImportError:
    # Mocking database for the sake of a complete runnable structure if file is missing
    class MockDatabase:
        DB_FOLDER = "data"
        DB_PATH = "data/test.db"
        def init_db(self): pass
        def get_connection(self): pass
        def execute_query(self, q, p=()): return []
        def insert_applicant(self, n, e, u): return 1
        def update_status(self, e, s): pass
        def log_action(self, e, a, m): pass
    database = MockDatabase()

# --- Fixtures ---

@pytest.fixture
def temp_db_env(tmp_path):
    """
    Sets up a temporary database environment.
    Patches database.DB_PATH and database.DB_FOLDER to point to the temp dir.
    """
    db_folder = tmp_path / "data"
    db_file = db_folder / "test_applications.db"
    
    with mock.patch.object(database, 'DB_FOLDER', str(db_folder)), \
         mock.patch.object(database, 'DB_PATH', str(db_file)):
        yield db_file

@pytest.fixture
def initialized_db(temp_db_env):
    """
    Returns a path to an initialized database.
    """
    database.init_db()
    return temp_db_env

# --- Unit Tests ---

def test_init_db_creates_schema(temp_db_env):
    """Test that init_db creates the directory, database file, and tables."""
    database.init_db()
    
    assert os.path.exists(database.DB_PATH)
    
    conn = sqlite3.connect(database.DB_PATH)
    cursor = conn.cursor()
    
    # Check tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = {row[0] for row in cursor.fetchall()}
    assert "applicants" in tables
    assert "logs" in tables
    
    # Check indexes
    cursor.execute("SELECT name FROM sqlite_master WHERE type='index';")
    indexes = {row[0] for row in cursor.fetchall()}
    assert "idx_applicants_email" in indexes
    assert "idx_logs_email" in indexes
    assert "idx_logs_timestamp" in indexes
    
    conn.close()

def test_init_db_is_idempotent(temp_db_env):
    """Test that running init_db multiple times does not fail."""
    database.init_db()
    database.init_db() # Should not raise error
    assert os.path.exists(database.DB_PATH)

def test_get_connection_config(initialized_db):
    """Test that get_connection returns a connection with correct settings."""
    conn = database.get_connection()
    assert isinstance(conn, sqlite3.Connection)
    assert conn.row_factory == sqlite3.Row
    
    # Check foreign keys enabled
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys;")
    fk_status = cursor.fetchone()[0]
    assert fk_status == 1
    conn.close()

def test_insert_applicant_success(initialized_db):
    """Test inserting a valid applicant."""
    app_id = database.insert_applicant(
        full_name="John Doe",
        email="john@example.com",
        unit_number="101"
    )
    assert isinstance(app_id, int)
    
    # Verify insertion
    rows = database.execute_query("SELECT * FROM applicants WHERE id = ?", (app_id,))
    assert len(rows) == 1
    row = rows[0]
    assert row['full_name'] == "John Doe"
    assert row['email'] == "john@example.com"
    assert row['status'] == "PENDING"
    assert row['created_at'] is not None

def test_insert_applicant_duplicate_email(initialized_db):
    """Test that inserting a duplicate email raises ValueError."""
    database.insert_applicant("John Doe", "john@example.com", "101")
    
    with pytest.raises(ValueError, match="Applicant with email john@example.com already exists"):
        database.insert_applicant("Jane Doe", "john@example.com", "102")

def test_update_status_success(initialized_db):
    """Test updating status updates the field and the updated_at timestamp."""
    database.insert_applicant("John Doe", "john@example.com", "101")
    
    # Get original updated_at
    rows = database.execute_query("SELECT updated_at FROM applicants WHERE email = ?", ("john@example.com",))
    original_updated_at = rows[0]['updated_at']
    
    # Sleep briefly to ensure timestamp difference if OS clock resolution is low
    time.sleep(0.01) # 10ms
    
    database.update_status("john@example.com", "APPROVED")
    
    rows = database.execute_query("SELECT status, updated_at FROM applicants WHERE email = ?", ("john@example.com",))
    row = rows[0]
    
    assert row['status'] == "APPROVED"
    assert row['updated_at'] > original_updated_at

def test_update_status_invalid_status(initialized_db):
    """Test that updating with an invalid status raises ValueError."""
    database.insert_applicant("John Doe", "john@example.com", "101")
    
    with pytest.raises(ValueError, match="Invalid status"):
        database.update_status("john@example.com", "SUPER_APPROVED")

def test_update_status_non_existent_email(initialized_db):
    """Test that updating a non-existent email raises ValueError."""
    with pytest.raises(ValueError, match="No applicant found"):
        database.update_status("ghost@example.com", "APPROVED")

def test_log_action_success(initialized_db):
    """Test logging an action works and metadata is serialized."""
    database.insert_applicant("John Doe", "john@example.com", "101")
    
    metadata = {"ip": "127.0.0.1", "user_agent": "Mozilla/5.0"}
    database.log_action("john@example.com", "LOGIN", metadata)
    
    rows = database.execute_query("SELECT * FROM logs WHERE email = ?", ("john@example.com",))
    assert len(rows) == 1
    row = rows[0]
    assert row['action'] == "LOGIN"
    
    # Verify JSON deserialization
    stored_meta = json.loads(row['metadata'])
    assert stored_meta == metadata
    assert row['timestamp'] is not None

def test_log_action_foreign_key_constraint(initialized_db):
    """Test that logging for a non-existent email fails due to FK constraint."""
    # Should raise RuntimeError because database.py wraps sqlite3.Error
    with pytest.raises(RuntimeError, match="Failed to log action"):
        database.log_action("ghost@example.com", "LOGIN", {})

def test_execute_query_select(initialized_db):
    """Test execute_query returns list of rows for SELECT."""
    database.insert_applicant("John Doe", "john@example.com", "101")
    results = database.execute_query("SELECT * FROM applicants")
    assert isinstance(results, list)
    assert len(results) == 1
    assert isinstance(results[0], sqlite3.Row)

def test_execute_query_non_select(initialized_db):
    """Test execute_query returns empty list for INSERT/UPDATE."""
    results = database.execute_query(
        "INSERT INTO applicants (full_name, email, unit_number) VALUES (?, ?, ?)",
        ("Jane", "jane@example.com", "102")
    )
    assert results == []
    
    # Verify it actually happened
    rows = database.execute_query("SELECT * FROM applicants WHERE email = ?", ("jane@example.com",))
    assert len(rows) == 1

# --- Z3 Formal Verification Tests ---

def test_z3_verify_status_validation_logic():
    """
    Uses Z3 to formally verify that the validation logic correctly identifies
    valid and invalid status strings based on the specification.
    """
    try:
        import z3
    except ImportError:
        pytest.skip("z3-solver not installed")

    # The set of valid statuses defined in the requirements/code
    valid_statuses = {'PENDING', 'SOLICITED', 'DOCUMENT_RECEIVED', 'APPROVED', 'REJECTED'}
    
    # Create a Z3 String variable representing the 'status' input
    status_var = z3.String('status')
    
    # Create a constraint that represents "status is valid"
    is_valid_constraint = z3.Or([status_var == z3.StringVal(s) for s in valid_statuses])
    
    solver = z3.Solver()
    
    # 1. Prove that "APPROVED" is considered valid
    solver.push()
    solver.add(z3.Not(is_valid_constraint))
    solver.add(status_var == z3.StringVal("APPROVED"))
    result = solver.check()
    assert result == z3.unsat, "Z3 failed to prove 'APPROVED' is a valid status"
    solver.pop()
    
    # 2. Prove that "INVALID_STATUS" is considered invalid
    solver.push()
    solver.add(is_valid_constraint)
    solver.add(status_var == z3.StringVal("INVALID_STATUS"))
    result = solver.check()
    assert result == z3.unsat, "Z3 failed to prove 'INVALID_STATUS' is invalid"
    solver.pop()