
import hashlib
import json
from datetime import datetime, timezone

from database import get_db_connection


# First block previous hash
GENESIS_HASH = "0" * 64


def calculate_block_hash(block_index, timestamp,
                         certificate_id, certificate_hash,
                         previous_hash):
    """
    Generate SHA-256 hash for a ledger block.
    """

    block_data = {
        "block_index": block_index,
        "timestamp": timestamp,
        "certificate_id": certificate_id,
        "certificate_hash": certificate_hash,
        "previous_hash": previous_hash
    }

    # Convert block data into consistent JSON
    encoded_data = json.dumps(
        block_data,
        sort_keys=True,
        separators=(",", ":")
    ).encode("utf-8")

    return hashlib.sha256(encoded_data).hexdigest()


def add_block(certificate_id):
    """
    Add a new certificate record to the linked ledger.
    The certificate must already exist in the database.
    """

    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        # Get certificate details
        certificate = cursor.execute(
            """
            SELECT certificate_id, certificate_hash
            FROM certificates
            WHERE certificate_id = ?
              AND status = 'active'
            """,
            (certificate_id,)
        ).fetchone()

        if certificate is None:
            raise ValueError(
                "Active certificate not found."
            )

        # Get previous block
        previous_block = cursor.execute(
            """
            SELECT block_index, current_hash
            FROM ledger
            ORDER BY block_index DESC
            LIMIT 1
            """
        ).fetchone()

        if previous_block:
            block_index = previous_block["block_index"] + 1
            previous_hash = previous_block["current_hash"]
        else:
            block_index = 1
            previous_hash = GENESIS_HASH

        timestamp = datetime.now(
            timezone.utc
        ).isoformat()

        certificate_hash = certificate["certificate_hash"]

        # Calculate current block hash
        current_hash = calculate_block_hash(
            block_index,
            timestamp,
            certificate_id,
            certificate_hash,
            previous_hash
        )

        # Insert new block
        cursor.execute(
            """
            INSERT INTO ledger (
                block_index,
                timestamp,
                certificate_id,
                certificate_hash,
                previous_hash,
                current_hash
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                block_index,
                timestamp,
                certificate_id,
                certificate_hash,
                previous_hash,
                current_hash
            )
        )

        connection.commit()

        print("Block added successfully!")
        print("Block Index:", block_index)
        print("Certificate ID:", certificate_id)
        print("Current Hash:", current_hash)

        return current_hash

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def verify_blockchain():
    """
    Validate all ledger blocks and their hash connections.
    """

    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        blocks = cursor.execute(
            """
            SELECT *
            FROM ledger
            ORDER BY block_index ASC
            """
        ).fetchall()

        expected_previous_hash = GENESIS_HASH
        expected_index = 1

        if not blocks:
            print("Ledger is empty. No blocks to verify.")
            return True

        for block in blocks:

            # Check block sequence
            if block["block_index"] != expected_index:
                print("Invalid block sequence!")
                return False

            # Check previous hash
            if block["previous_hash"] != expected_previous_hash:
                print(
                    "Previous hash mismatch at block:",
                    block["block_index"]
                )
                return False

            # Recalculate block hash
            calculated_hash = calculate_block_hash(
                block["block_index"],
                block["timestamp"],
                block["certificate_id"],
                block["certificate_hash"],
                block["previous_hash"]
            )

            # Compare stored and calculated hash
            if calculated_hash != block["current_hash"]:
                print(
                    "Tampering detected at block:",
                    block["block_index"]
                )
                return False

            # Check certificate hash against database
            certificate = cursor.execute(
                """
                SELECT certificate_hash
                FROM certificates
                WHERE certificate_id = ?
                """,
                (block["certificate_id"],)
            ).fetchone()

            if certificate is None:
                print("Certificate record missing!")
                return False

            if certificate["certificate_hash"] != block["certificate_hash"]:
                print(
                    "Certificate hash mismatch at block:",
                    block["block_index"]
                )
                return False

            expected_previous_hash = block["current_hash"]
            expected_index += 1

        print("Blockchain ledger verified successfully!")
        print("Total blocks verified:", len(blocks))

        return True

    finally:
        connection.close()
