
import sys
from pathlib import Path

# Add the main project folder to Python's import path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from blockchain import verify_blockchain

print("\n========== BLOCKCHAIN INTEGRITY TEST ==========\n")

result = verify_blockchain()

if result:
    print("\nRESULT: PASS")
    print("Ledger integrity is valid.")
else:
    print("\nRESULT: FAIL")
    print("Ledger integrity check failed.")
