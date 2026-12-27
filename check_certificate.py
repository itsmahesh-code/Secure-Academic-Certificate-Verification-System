
from database import get_db_connection
from hash_generator import generate_file_hash
from blockchain import verify_blockchain
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

connection = get_db_connection()

try:
    certificates = connection.execute(
        """
        SELECT certificate_id, student_name, register_number,
               certificate_name, file_path, certificate_hash, status
        FROM certificates
        ORDER BY rowid DESC
        LIMIT 1
        """
    ).fetchall()

    if not certificates:
        print("No certificate found!")
    else:
        for certificate in certificates:
            print("\n=== CERTIFICATE DATABASE RECORD ===")
            print("Certificate ID:", certificate["certificate_id"])
            print("Student Name:", certificate["student_name"])
            print("Register Number:", certificate["register_number"])
            print("Certificate Name:", certificate["certificate_name"])
            print("Stored File Path:", certificate["file_path"])
            print("Database SHA-256:", certificate["certificate_hash"])
            print("Status:", certificate["status"])

            file_path = BASE_DIR / certificate["file_path"]

            if file_path.exists():
                actual_hash = generate_file_hash(file_path)
                print("\n=== PDF HASH CHECK ===")
                print("PDF exists: YES")
                print("Hash matches database:",
                      actual_hash == certificate["certificate_hash"])
            else:
                print("\nPDF exists: NO")

    print("\n=== LEDGER CHECK ===")
    verify_blockchain()

    ledger_records = connection.execute(
        """
        SELECT block_index, certificate_id, previous_hash, current_hash
        FROM ledger
        ORDER BY block_index DESC
        LIMIT 1
        """
    ).fetchall()

    for block in ledger_records:
        print("Block Index:", block["block_index"])
        print("Certificate ID:", block["certificate_id"])
        print("Previous Hash:", block["previous_hash"])
        print("Current Hash:", block["current_hash"])

finally:
    connection.close()

