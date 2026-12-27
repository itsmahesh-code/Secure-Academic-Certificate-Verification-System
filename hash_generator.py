
import hashlib
from pathlib import Path


def generate_file_hash(file_path):
    """
    Generate SHA-256 hash of a file.
    Reads the file in chunks to support large PDFs.
    """

    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(
            f"File not found: {file_path}"
        )

    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:

        while True:
            chunk = file.read(4096)

            if not chunk:
                break

            sha256.update(chunk)

    return sha256.hexdigest()


if __name__ == "__main__":

    print("SHA-256 Hash Generator")
    print("----------------------")

    file_path = input("Enter PDF file path: ").strip().strip('"')

    try:
        file_hash = generate_file_hash(file_path)

        print("\nFile:", file_path)
        print("SHA-256:", file_hash)

    except FileNotFoundError as error:
        print("Error:", error)

    except OSError as error:
        print("Unable to read file:", error)
