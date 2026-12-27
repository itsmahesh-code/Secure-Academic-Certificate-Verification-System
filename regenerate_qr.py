
from qr_generator import generate_certificate_qr

certificate_id = input("Enter Certificate ID: ").strip().upper()

qr_path = generate_certificate_qr(certificate_id)

print("\nQR Code regenerated successfully!")
print("QR Code location:", qr_path)
