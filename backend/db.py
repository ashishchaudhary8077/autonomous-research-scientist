import sqlite3
import os

DB_PATH = "research_sessions.db"

def upgrade_db():
    if not os.path.exists(DB_PATH):
        return

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Check if table exists
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='research_sessions'")
    if cursor.fetchone():
        # Check columns
        cursor.execute("PRAGMA table_info(research_sessions)")
        columns = [column[1] for column in cursor.fetchall()]

        # Add missing columns
        if 'evidence' not in columns:
            cursor.execute("ALTER TABLE research_sessions ADD COLUMN evidence JSON")
        if 'final_report' not in columns:
            cursor.execute("ALTER TABLE research_sessions ADD COLUMN final_report TEXT")
        if 'updated_at' not in columns:
            cursor.execute("ALTER TABLE research_sessions ADD COLUMN updated_at DATETIME")

        conn.commit()
    conn.close()
