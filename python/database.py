
import sqlite3
from pathlib import Path

# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Database file location
DATABASE_PATH = BASE_DIR / "leadflow.db"


def get_connection():
    """Create and return a database connection."""

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    return connection


def create_tables():
    """Create all required database tables."""

    connection = get_connection()
    cursor = connection.cursor()

    # Create leads table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS leads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            business TEXT NOT NULL,
            budget REAL NOT NULL,
            requirement TEXT NOT NULL,
            ai_analysis TEXT,
            buying_intent TEXT,
            lead_score INTEGER DEFAULT 0,
            lead_status TEXT DEFAULT 'Pending',
            follow_up_message TEXT,
            follow_up_sent_at TIMESTAMP,
            internal_notes TEXT DEFAULT '',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Check existing columns
    cursor.execute("PRAGMA table_info(leads)")
    columns = [column["name"] for column in cursor.fetchall()]

    # Add missing columns to existing database
    if "follow_up_sent_at" not in columns:
        cursor.execute("""
            ALTER TABLE leads
            ADD COLUMN follow_up_sent_at TIMESTAMP
        """)

    if "internal_notes" not in columns:
        cursor.execute("""
            ALTER TABLE leads
            ADD COLUMN internal_notes TEXT DEFAULT ''
        """)

    # Create lead activity history table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS lead_activities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            lead_id INTEGER NOT NULL,
            action TEXT NOT NULL,
            details TEXT DEFAULT '',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (lead_id) REFERENCES leads(id)
        )
    """)

    # Create indexes
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_leads_email
        ON leads(email)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_leads_status
        ON leads(lead_status)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_activities_lead_id
        ON lead_activities(lead_id)
    """)

    connection.commit()
    connection.close()


def log_activity(lead_id, action, details=""):
    """Save an activity for a lead."""

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO lead_activities (lead_id, action, details)
        VALUES (?, ?, ?)
    """, (lead_id, action, details))

    connection.commit()
    connection.close()


def get_lead_activities(lead_id):
    """Retrieve activity history for a lead."""

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, lead_id, action, details, created_at
        FROM lead_activities
        WHERE lead_id = ?
        ORDER BY created_at DESC, id DESC
    """, (lead_id,))

    activities = [dict(row) for row in cursor.fetchall()]

    connection.close()

    return activities


if __name__ == "__main__":
    create_tables()
    print("LeadFlow AI database initialized successfully.")
