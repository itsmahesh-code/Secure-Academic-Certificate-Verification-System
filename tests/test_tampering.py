
import sqlite3
import shutil
from pathlib import Path

from blockchain import verify_blockchain

BASE_DIR = Path(__file__).resolve().parent

DATABASE_PATH = BASE_DIR / "instance" / "certificates.db"
BACKUP_PATH = BASE_DIR / "instance" / "certificates_backup.db"

print("\n========== LEDGER TAMPERING TEST ==========\n")

if not BACKUP_PATH.is_file():
    raise FileNotFoundError("Database backup not found!")

try:
    # Temporarily modify the first block hash
    connection = sqlite3.connect(DATABASE_PATH)

    cursor = connection.cursor()

    cursor.execute("""
        UPDATE ledger
        SET current_hash = ?
        WHERE block_index = 1
    """, ("0" * 64,))

    if cursor.rowcount != 1:
        raise RuntimeError("First ledger block not found!")

    connection.commit()
    connection.close()

    print("Test modification applied.")

    # Check whether tampering is detected
    result = verify_blockchain()

    if result is False:
        print("\nRESULT: PASS")
        print("Ledger tampering detected successfully.")
    else:
        print("\nRESULT: FAIL")
        print("Ledger tampering was not detected.")

finally:
    # Restore the original database automatically
    if 'connection' in locals():
        connection.close()

    shutil.copy2(BACKUP_PATH, DATABASE_PATH)

    print("\nOriginal database restored from backup.")
