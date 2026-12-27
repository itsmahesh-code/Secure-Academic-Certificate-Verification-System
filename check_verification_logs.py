
from database import get_db_connection

connection = get_db_connection()

try:
    logs = connection.execute("""
        SELECT
            id,
            certificate_id,
            verification_time,
            outcome,
            method
        FROM verification_logs
        ORDER BY id DESC
    """).fetchall()

    print("\n========== VERIFICATION HISTORY ==========\n")

    if not logs:
        print("No verification records found.")

    for log in logs:
        print("Log ID:", log["id"])
        print("Certificate ID:", log["certificate_id"])
        print("Verification Time:", log["verification_time"])
        print("Outcome:", log["outcome"])
        print("Method:", log["method"])
        print("------------------------------------------")

finally:
    connection.close()
