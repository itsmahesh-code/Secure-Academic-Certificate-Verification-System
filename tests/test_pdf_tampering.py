
import sqlite3
import shutil
from pathlib import Path

from app import app

BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "instance" / "certificates.db"

CERTIFICATE_ID = "CERT-9EB68D2D6B6C"

connection = sqlite3.connect(DATABASE_PATH)
connection.row_factory = sqlite3.Row

certificate = connection.execute(
    """
    SELECT file_path, status
    FROM certificates
    WHERE certificate_id = ?
    """,
    (CERTIFICATE_ID,)
).fetchone()

connection.close()

if certificate is None:
    raise RuntimeError("Certificate record not found!")

if certificate["status"] != "active":
    raise RuntimeError("Test certificate is not active!")

pdf_path = (BASE_DIR / certificate["file_path"]).resolve()
backup_path = pdf_path.with_name(
    pdf_path.stem + "_backup" + pdf_path.suffix
)

if not backup_path.is_file():
    raise FileNotFoundError("PDF backup not found!")

# Ensure the PDF belongs to the uploads folder
pdf_path.relative_to((BASE_DIR / "uploads").resolve())

print("\n========== PDF TAMPERING TEST ==========\n")

try:
    # Modify the original PDF temporarily
    with open(pdf_path, "ab") as file:
        file.write(b"\nTAMPERING TEST DATA")

    print("Temporary PDF modification applied.")

    # Test the public verification route
    with app.test_client() as client:
        response = client.get(
            f"/verify/{CERTIFICATE_ID}"
        )

        page = response.get_data(as_text=True)

        if (
            response.status_code == 200
            and "CERTIFICATE FILE HAS BEEN MODIFIED" in page
        ):
            print("\nRESULT: PASS")
            print("PDF tampering detected successfully!")
        else:
            print("\nRESULT: FAIL")
            print("Expected tampering warning was not found.")
            print("HTTP Status:", response.status_code)

finally:
    # Restore the original PDF
    shutil.copy2(backup_path, pdf_path)

    print("\nOriginal PDF restored successfully.")
