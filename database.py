
import sqlite3
from pathlib import Path

# Project database location
BASE_DIR = Path(__file__).resolve().parent
INSTANCE_DIR = BASE_DIR / "instance"
DATABASE_PATH = INSTANCE_DIR / "certificates.db"


def get_db_connection():
    """Create and return a SQLite database connection."""

    INSTANCE_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    # Enable foreign key relationships
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def initialize_database():
    """Create all required database tables."""

    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        # 1. Admin Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS admins (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # 2. Certificates Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS certificates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                certificate_id TEXT NOT NULL UNIQUE,
                student_name TEXT NOT NULL,
                register_number TEXT NOT NULL,
                department TEXT NOT NULL,
                institution_name TEXT NOT NULL,
                course_name TEXT NOT NULL,
                certificate_name TEXT NOT NULL,
                issue_date TEXT NOT NULL,
                file_path TEXT NOT NULL,
                certificate_hash TEXT NOT NULL,
                qr_path TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                status TEXT NOT NULL DEFAULT 'active'
                    CHECK (status IN ('active', 'revoked'))
            )
        """)

        # 3. Blockchain-Inspired Ledger Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS ledger (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                block_index INTEGER NOT NULL UNIQUE,
                timestamp TEXT NOT NULL,
                certificate_id TEXT NOT NULL UNIQUE,
                certificate_hash TEXT NOT NULL,
                previous_hash TEXT NOT NULL,
                current_hash TEXT NOT NULL,

                FOREIGN KEY (certificate_id)
                    REFERENCES certificates(certificate_id)
                    ON DELETE RESTRICT
            )
        """)

        # 4. Verification Logs Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS verification_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                certificate_id TEXT NOT NULL,
                verification_time TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                outcome TEXT NOT NULL,
                method TEXT NOT NULL,

                FOREIGN KEY (certificate_id)
                    REFERENCES certificates(certificate_id)
                    ON DELETE RESTRICT
            )
        """)

        # Create indexes for faster searches
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_student_name
            ON certificates(student_name)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_register_number
            ON certificates(register_number)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_certificate_hash
            ON certificates(certificate_hash)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_verification_certificate
            ON verification_logs(certificate_id)
        """)

        connection.commit()

        print("Database initialized successfully!")
        print("All four tables created successfully.")
        print(f"Database location: {DATABASE_PATH}")

    except sqlite3.Error as error:
        connection.rollback()
        print("Database initialization failed!")
        print("Error:", error)
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    initialize_database()
