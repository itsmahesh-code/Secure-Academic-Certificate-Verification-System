
from getpass import getpass
from werkzeug.security import generate_password_hash
from database import get_db_connection


def create_admin():
    print("=== Create Admin Account ===")

    username = input("Enter admin username: ").strip()

    if not username:
        print("Username cannot be empty.")
        return

    password = getpass("Enter admin password: ")
    confirm_password = getpass("Confirm admin password: ")

    if len(password) < 8:
        print("Password must contain at least 8 characters.")
        return

    if password != confirm_password:
        print("Passwords do not match.")
        return

    connection = get_db_connection()

    try:
        existing_admin = connection.execute(
            "SELECT id FROM admins WHERE username = ?",
            (username,)
        ).fetchone()

        if existing_admin:
            print("This admin username already exists.")
            return

        password_hash = generate_password_hash(password)

        connection.execute(
            """
            INSERT INTO admins (username, password_hash)
            VALUES (?, ?)
            """,
            (username, password_hash)
        )

        connection.commit()

        print("\nAdmin account created successfully!")
        print("Username:", username)
        print("Password: Stored securely as a hash.")

    finally:
        connection.close()


if __name__ == "__main__":
    create_admin()
