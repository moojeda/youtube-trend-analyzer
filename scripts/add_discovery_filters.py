"""
Migration script to add discovery_filters column to categories table.
Run this script once to update the database schema.
"""
import sqlite3
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

DB_PATH = Path(__file__).parent.parent / "youtube_trends.db"


def migrate():
    """Add discovery_filters column to categories table."""
    if not DB_PATH.exists():
        print(f"Database not found at {DB_PATH}")
        return False

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    try:
        # Check if column already exists
        cursor.execute("PRAGMA table_info(categories)")
        columns = [row[1] for row in cursor.fetchall()]

        if "discovery_filters" in columns:
            print("Column 'discovery_filters' already exists. Skipping migration.")
            return True

        # Add the new column
        cursor.execute("""
            ALTER TABLE categories
            ADD COLUMN discovery_filters TEXT DEFAULT NULL
        """)

        conn.commit()
        print("Successfully added 'discovery_filters' column to categories table.")
        return True

    except Exception as e:
        print(f"Migration failed: {e}")
        conn.rollback()
        return False

    finally:
        conn.close()


if __name__ == "__main__":
    success = migrate()
    sys.exit(0 if success else 1)
