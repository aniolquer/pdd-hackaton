import sys
import os
import json

# Ensure the src directory is in the python path so we can import the module
# This assumes the example script is run from the project root or a sibling directory
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), 'src')))

try:
    import database
except ImportError:
    # Fallback if running directly inside src/ or similar structure
    import database

def main():
    print("--- 1. Initialize Database ---")
    # Creates 'data/applications.db' and tables if they don't exist
    database.init_db()
    print("Database initialized successfully.")

    print("\n--- 2. Insert a New Applicant ---")
    email = "jane.doe@example.com"
    try:
        # Returns the new row ID
        applicant_id = database.insert_applicant(
            full_name="Jane Doe",
            email=email,
            unit_number="101-B"
        )
        print(f"Applicant inserted with ID: {applicant_id}")
    except ValueError as e:
        print(f"Skipping insert: {e}")

    print("\n--- 3. Log an Action ---")
    # Log an event related to the applicant
    metadata = {
        "ip_address": "192.168.1.50",
        "browser": "Chrome",
        "source": "web_form"
    }
    database.log_action(email, "APPLICATION_SUBMITTED", metadata)
    print(f"Action logged for {email}")

    print("\n--- 4. Update Applicant Status ---")
    # Update status to one of the allowed values
    try:
        database.update_status(email, "DOCUMENT_RECEIVED")
        print(f"Status updated for {email}")
    except ValueError as e:
        print(f"Error updating status: {e}")

    print("\n--- 5. Query Data (Using execute_query) ---")
    # Fetch the applicant to verify changes
    rows = database.execute_query("SELECT * FROM applicants WHERE email = ?", (email,))
    
    if rows:
        applicant = rows[0]
        # Rows are dict-like objects thanks to sqlite3.Row factory
        print(f"Found Applicant: {applicant['full_name']}")
        print(f"Current Status:  {applicant['status']}")
        print(f"Unit Number:     {applicant['unit_number']}")
    
    # Fetch logs
    log_rows = database.execute_query("SELECT * FROM logs WHERE email = ?", (email,))
    print(f"\nFound {len(log_rows)} log entries:")
    for log in log_rows:
        meta = json.loads(log['metadata']) # Parse JSON string back to dict
        print(f"- [{log['timestamp']}] {log['action']}: Source={meta.get('source')}")

    print("\n--- 6. Clean up (Optional) ---")
    # Example of raw connection usage for cleanup
    conn = database.get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM logs WHERE email = ?", (email,))
    cursor.execute("DELETE FROM applicants WHERE email = ?", (email,))
    conn.commit()
    conn.close()
    print("Test data cleaned up.")

if __name__ == "__main__":
    main()