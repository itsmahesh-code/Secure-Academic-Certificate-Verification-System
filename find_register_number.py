
from database import get_db_connection

certificate_id = "CERT-9EB68D2D6B6C"

connection = get_db_connection()

try:
    cursor = connection.cursor()

    cursor.execute("""
        SELECT certificate_id, student_name, register_number
        FROM certificates
        WHERE certificate_id = ?
    """, (certificate_id,))

    result = cursor.fetchone()

    if result:
        print("\nCertificate Found!")
        print("Certificate ID:", result["certificate_id"])
        print("Student Name:", result["student_name"])
        print("Register Number:", result["register_number"])
    else:
        print("Certificate not found.")

finally:
    connection.close()
